#!/usr/bin/env python
"""Cross-source dedup: DOI and ArXiv ID normalization + PostgREST-backed dedup check.

Public API:
    normalize_arxiv_id(value: str | None) -> str
    normalize_doi(value: str | None) -> str
    make_dedup_key(doi: str | None, arxiv_id: str | None) -> str
    fetch_existing_keys(backend_keys, supabase_config, *, batch_size=200) -> dict
    filter_duplicates(candidates, existing_keys) -> tuple[list, list]
"""

from __future__ import annotations

import re
import sys
import time
from typing import Any, Dict, List, Set, Tuple

import requests

try:
    from source_config import get_source_backend  # type: ignore[import-untyped]
except ImportError:
    from src.source_config import get_source_backend  # type: ignore[import-untyped]

SRC_DIR = __file__

# ---- normalize ----

_ARXIV_URL_RE = re.compile(r"^https?://arxiv\.org/abs/")
_ARXIV_VERSION_RE = re.compile(r"v\d+$")


def normalize_arxiv_id(value: str | None) -> str:
    """Normalize an ArXiv ID to its bare form (no version, no prefix).

    Strips leading ``http(s)://arxiv.org/abs/``, ``oai:arXiv.org:``,
    ``arxiv:``/``ArXiv:`` (case-insensitive), and trailing ``v\\d+$`` version suffix.

    Returns bare id like ``"2401.00001"`` or ``"quant-ph/0201082"``, or ``""``.
    """
    if not value:
        return ""
    s = str(value).strip()
    # Strip http(s)://arxiv.org/abs/
    s = _ARXIV_URL_RE.sub("", s)
    # Strip oai:arXiv.org: prefix
    if s.startswith("oai:arXiv.org:"):
        s = s[len("oai:arXiv.org:") :]
    # Strip arxiv:/ArXiv: prefix (case-insensitive)
    lowered = s.lower()
    for prefix in ("arxiv:", "arxiv%3a"):
        if lowered.startswith(prefix):
            s = s[len(prefix) :]
            break
    # Strip version suffix
    s = _ARXIV_VERSION_RE.sub("", s)
    return s.strip()


def normalize_doi(value: str | None) -> str:
    """Normalize a DOI: lowercase, strip URL prefix, strip whitespace.

    Strips ``https://doi.org/``, ``http://doi.org/``, ``doi.org/`` prefix.
    Returns lowercased doi or ``""``.
    """
    if not value:
        return ""
    doi = str(value).strip().lower()
    for prefix in ("https://doi.org/", "http://doi.org/", "doi.org/"):
        if doi.startswith(prefix):
            doi = doi[len(prefix) :]
            break
    return doi.strip()


def make_dedup_key(doi: str | None, arxiv_id: str | None) -> str:
    """Build a cross-source dedup key preferring DOI over ArXiv ID.

    Priority: normalized doi if non-empty, else ``"arxiv:<bare_arxiv_id>"``, else ``""``.
    """
    ndoi = normalize_doi(doi)
    if ndoi:
        return ndoi
    narxiv = normalize_arxiv_id(arxiv_id)
    if narxiv:
        return f"arxiv:{narxiv}"
    return ""


# ---- PostgREST query helpers (mirroring sync.py pattern) ----


def _base_rest(url: str) -> str:
    return str(url or "").strip().rstrip("/") + "/rest/v1"


def _headers(anon_key: str, schema: str = "public") -> Dict[str, str]:
    h: Dict[str, str] = {
        "apikey": anon_key,
        "Authorization": f"Bearer {anon_key}",
        "Accept": "application/json",
        "Content-Type": "application/json",
    }
    if schema:
        h["Accept-Profile"] = schema
        h["Content-Profile"] = schema
    return h


def _query_page(
    base_url: str,
    table: str,
    anon_key: str,
    schema: str,
    limit: int,
    offset: int,
    retries: int = 3,
    retry_wait: float = 1.0,
) -> Tuple[List[Dict[str, Any]], int]:
    """Query one page of rows from a PostgREST table.

    Returns ``(rows, total_count)`` where *total_count* is parsed from
    Content-Range header (0 if unavailable).  Raises on non-transient HTTP
    errors or after exhausting retries.
    """
    rest = _base_rest(base_url)
    endpoint = (
        f"{rest}/{table}?select=id,doi,source_paper_id&limit={limit}&offset={offset}"
    )
    last_error: Exception | None = None

    for attempt in range(1, retries + 1):
        try:
            resp = requests.get(
                endpoint,
                headers=_headers(anon_key, schema),
                timeout=30,
            )
            if resp.status_code >= 300:
                raise RuntimeError(
                    f"PostgREST GET {table} returned HTTP {resp.status_code}: "
                    f"{resp.text[:200]}"
                )
            rows: List[Dict[str, Any]] = resp.json() if resp.text else []
            total_count = 0
            content_range = resp.headers.get("content-range", "")
            if content_range:
                parts = content_range.split("/")
                if len(parts) == 2:
                    try:
                        total_count = int(parts[1])
                    except (ValueError, IndexError):
                        pass
            return rows, total_count
        except Exception as e:
            last_error = e
            if attempt >= retries:
                break
            wait_s = retry_wait * attempt
            time.sleep(wait_s)

    raise RuntimeError(
        f"PostgREST query failed after {retries} retries: {last_error}"
    )


# ---- public query / filter ----


def fetch_existing_keys(
    backend_keys: List[str],
    config: Dict[str, Any],
    *,
    batch_size: int = 200,
) -> Dict[str, Set[str]]:
    """Query enabled Supabase tables for existing DOIs and ArXiv IDs.

    For each enabled source table, fetches ``id, doi, source_paper_id`` in
    paginated batches (size *batch_size*).  Collects non-empty normalized DOIs
    into ``dois`` and (for the arxiv table) bare arxiv IDs from the ``id``
    column into ``arxiv_ids``.

    Args:
        backend_keys: Source keys e.g. ``["arxiv", "crossref", "semanticscholar"]``.
        config:       Backend configuration dict (from ``load_config()`` /
                      ``config.yaml``).
        batch_size:   Rows per paginated request.

    Returns:
        ``{"dois": set[str], "arxiv_ids": set[str]}``

    Raises:
        RuntimeError: if a requested backend key has no valid Supabase config.
    """
    dois: Set[str] = set()
    arxiv_ids: Set[str] = set()

    for source_key in backend_keys:
        if not source_key:
            continue

        backend = get_source_backend(config, source_key)
        if not backend or not backend.get("url"):
            raise RuntimeError(
                f"cross_source_dedup: missing Supabase config "
                f"for source key '{source_key}'"
            )
        if not backend.get("enabled", True):
            continue

        url: str = str(backend.get("url", "") or "")
        anon_key: str = str(backend.get("anon_key", "") or "")
        table: str = str(backend.get("papers_table", "") or "")
        schema: str = str(backend.get("schema", "public") or "public")

        if not url or not table:
            raise RuntimeError(
                f"cross_source_dedup: source key '{source_key}' has "
                f"incomplete Supabase config (url={url!r}, table={table!r})"
            )

        offset = 0
        while True:
            rows, _total = _query_page(url, table, anon_key, schema, batch_size, offset)

            for row in rows:
                doi_val = normalize_doi(row.get("doi"))
                if doi_val:
                    dois.add(doi_val)

                # For arxiv backend: table.id is the arxiv ID (with version)
                if source_key == "arxiv":
                    raw_id = str(row.get("id") or "").strip()
                    if raw_id:
                        bare = _ARXIV_VERSION_RE.sub("", raw_id)
                        if bare:
                            arxiv_ids.add(bare)

                # Any source's source_paper_id may contain an arxiv ID
                spid = str(row.get("source_paper_id") or "").strip()
                if spid:
                    narxiv = normalize_arxiv_id(spid)
                    if narxiv:
                        arxiv_ids.add(narxiv)

            if len(rows) < batch_size:
                break
            offset += batch_size

    return {"dois": dois, "arxiv_ids": arxiv_ids}


def filter_duplicates(
    candidates: List[Dict[str, Any]],
    existing_keys: Dict[str, Set[str]],
) -> Tuple[List[Dict[str, Any]], List[Dict[str, Any]]]:
    """Split *candidates* into ``(keep, skip)`` based on *existing_keys*.

    For each candidate, computes ``make_dedup_key(candidate['doi'], candidate['arxiv_id'])``.
    If the key is non-empty **and** found in *existing_keys*, the candidate is
    classified as ``skip``.  Otherwise it's a ``keep``.

    Does **not** mutate the input list.
    """
    keep: List[Dict[str, Any]] = []
    skip: List[Dict[str, Any]] = []

    existing_dois = existing_keys.get("dois", set())
    existing_arxiv = existing_keys.get("arxiv_ids", set())

    for candidate in candidates:
        doi = candidate.get("doi")
        arxiv_id = candidate.get("arxiv_id")
        key = make_dedup_key(doi, arxiv_id)

        if not key:
            keep.append(candidate)
            continue

        if key in existing_dois:
            skip.append(candidate)
        elif key.startswith("arxiv:") and key[6:] in existing_arxiv:
            skip.append(candidate)
        else:
            keep.append(candidate)

    return keep, skip
