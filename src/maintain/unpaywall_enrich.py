#!/usr/bin/env python
"""Unpaywall PDF-completion enrichment layer.

For raw rows that lack ``pdf_url`` but have a ``doi``, call the Unpaywall API
to discover a free PDF location.  Never overwrites an existing ``pdf_url``,
never sets a non-http value, and never hardcodes a fallback email.
"""

from __future__ import annotations

import logging
import random
import re
import time
from concurrent.futures import ThreadPoolExecutor, as_completed
from typing import Any, Dict, List, Sequence

import requests

logger = logging.getLogger(__name__)

_UNPAYWALL_BASE = "https://api.unpaywall.org/v2"
_RETRYABLE_STATUSES = frozenset({429, 502, 503, 504})
_MAX_RETRIES = 4  # 1 initial attempt + 3 exponential-backoff retries
_MAX_BACKOFF = 60.0


# ---------------------------------------------------------------------------
# DOI helpers
# ---------------------------------------------------------------------------


def _normalize_doi(doi: str) -> str:
    """Normalize a DOI: lowercase, strip common URL prefixes."""
    doi = doi.strip().lower()
    doi = re.sub(r"^(https?://)?(dx\.)?doi\.org/", "", doi)
    return doi


# ---------------------------------------------------------------------------
# Unpaywall API call
# ---------------------------------------------------------------------------


def _call_unpaywall(doi: str, email: str) -> dict | None:
    """Call the Unpaywall API for *doi*.

    Returns the JSON response dict on success, or ``None`` on HTTP 404
    (DOI not known to Unpaywall).  Raises on non-retryable errors after
    exhausting retries.
    """
    normalized_doi = _normalize_doi(doi)
    url = f"{_UNPAYWALL_BASE}/{normalized_doi}?email={email}"
    last_error: Exception | None = None

    for attempt in range(1, _MAX_RETRIES + 1):
        try:
            resp = requests.get(url, timeout=30)

            # 404 = DOI not in Unpaywall -> not an error
            if resp.status_code == 404:
                return None

            # Retryable server-side / rate-limit status
            if resp.status_code in _RETRYABLE_STATUSES:
                if attempt < _MAX_RETRIES:
                    _backoff_sleep(attempt)
                    continue
                resp.raise_for_status()

            resp.raise_for_status()
            return resp.json()

        except Exception as exc:
            last_error = exc
            if attempt >= _MAX_RETRIES:
                break
            _backoff_sleep(attempt)

    if last_error is not None:
        raise last_error  # type: ignore[misc]
    return None  # pragma: no cover


def _backoff_sleep(attempt: int) -> None:
    """Exponential backoff with jitter, capped at *MAX_BACKOFF* seconds."""
    delay = min(_MAX_BACKOFF, (2**attempt) + random.random() * 0.5)
    time.sleep(delay)


# ---------------------------------------------------------------------------
# Response parsing
# ---------------------------------------------------------------------------


def _extract_pdf_url(response: dict) -> str | None:
    """Extract ``best_oa_location.url_for_pdf`` if it is a valid http(s) URL."""
    location = response.get("best_oa_location")
    if not isinstance(location, dict):
        return None
    url = (location.get("url_for_pdf") or "").strip()
    if url.startswith("http://") or url.startswith("https://"):
        return url
    return None


# ---------------------------------------------------------------------------
# Public API
# ---------------------------------------------------------------------------


def enrich_rows(
    rows: Sequence[Dict[str, Any]],
    *,
    email: str,
    enabled: bool = True,
    batch_concurrency: int = 4,
) -> List[Dict[str, Any]]:
    """Enrich *rows* with ``pdf_url`` from the Unpaywall API.

    Parameters
    ----------
    rows:
        Raw paper rows (fetcher output).  Each row is a dict that may
        contain ``doi`` and ``pdf_url`` keys.
    email:
        Email address for the Unpaywall polite pool.  **Required** when
        *enabled* is ``True`` — no hardcoded fallback.
    enabled:
        When ``False`` the rows are returned unchanged.
    batch_concurrency:
        Maximum number of concurrent Unpaywall API calls.

    Returns
    -------
    list[dict]
        A **new** list (input is not mutated in place).

    Raises
    ------
    RuntimeError
        If *enabled* is ``True`` and *email* is empty/falsy.

    Notes
    -----
    - A row that already has a non-empty ``pdf_url`` is left untouched.
    - A row without a ``doi`` is left untouched.
    - ``best_oa_location.url_for_pdf`` is only applied when it is a
      non-empty ``http(s)`` URL.
    - One row's failure does not abort the batch; a warning is logged
      and the row is returned unchanged.
    """
    if enabled and not email:
        raise RuntimeError(
            "UNPAYWALL_EMAIL is required when unpaywall enrichment is enabled"
        )

    if not enabled or not rows:
        return list(rows)

    # Pre-allocate result list and determine which rows need enrichment
    result: List[Dict[str, Any] | None] = [None] * len(rows)
    cache: Dict[str, str | None] = {}  # normalized DOI -> pdf_url (None = no match)

    todo: List[int] = []
    for idx, row in enumerate(rows):
        pdf_url = (row.get("pdf_url") or "").strip()
        doi = (row.get("doi") or "").strip()
        if pdf_url:
            result[idx] = dict(row)
        elif not doi:
            result[idx] = dict(row)
        else:
            todo.append(idx)

    if not todo:
        return [dict(r) for r in rows]

    # --- per-row enrichment worker ---------------------------------------
    def _enrich_one(idx: int) -> None:
        row = rows[idx]
        doi = (row.get("doi") or "").strip()
        norm_doi = _normalize_doi(doi)

        if norm_doi in cache:
            pdf_url = cache[norm_doi]
            r = dict(row)
            if pdf_url:
                r["pdf_url"] = pdf_url
            result[idx] = r
            return

        try:
            resp = _call_unpaywall(doi, email)
            pdf_url = _extract_pdf_url(resp) if resp else None
            cache[norm_doi] = pdf_url
            r = dict(row)
            if pdf_url:
                r["pdf_url"] = pdf_url
            result[idx] = r
        except Exception:
            logger.warning(
                "Unpaywall enrichment failed for doi=%s, leaving row unchanged",
                doi,
                exc_info=True,
            )
            result[idx] = dict(row)

    with ThreadPoolExecutor(max_workers=max(batch_concurrency, 1)) as pool:
        futures = {pool.submit(_enrich_one, idx): idx for idx in todo}
        for _ in as_completed(futures):
            pass

    # All result slots should be filled at this point
    return result  # type: ignore[return-value]
