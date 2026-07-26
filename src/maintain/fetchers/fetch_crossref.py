#!/usr/bin/env python

from __future__ import annotations

import argparse
import json
import os
import re
import sys
import time
from datetime import datetime, timedelta, timezone
from typing import Any, Dict, List, Tuple

import requests

SRC_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
if SRC_DIR not in sys.path:
    sys.path.insert(0, SRC_DIR)

try:
    from source_config import load_config_with_source_migration
except Exception:  # pragma: no cover - 兼容 package 导入路径
    from src.source_config import load_config_with_source_migration


SCRIPT_DIR = os.path.dirname(__file__)
ROOT_DIR = os.path.abspath(os.path.join(SCRIPT_DIR, "..", "..", ".."))
CONFIG_FILE = os.path.join(ROOT_DIR, "config.yaml")
CRAWL_STATE_FILE = os.path.join(ROOT_DIR, "archive", "crossref_crawl_state.json")
SEEN_IDS_FILE = os.path.join(ROOT_DIR, "archive", "crossref_seen.json")
DATE_TOKEN_RE = re.compile(r"^\d{8}$")
RANGE_TOKEN_RE = re.compile(r"^\d{8}-\d{8}$")
API_BASE = "https://api.crossref.org/works"

# Compact whitespace (multiple spaces/newlines -> single space)
_WS_RE = re.compile(r"\s+")


def _strip_jats(xml_or_text: str) -> str:
    """Strip JATS XML tags from abstract text while preserving inner content.

    Handles:
    - Paired tags: <jats:p>, </jats:p>
    - Self-closing tags: <jats:p/>
    - CDATA sections (preserve their content, strip the wrapper)
    - Nested tags: inner text is preserved

    Malformed JATS must not crash; returns best-effort cleaned text.
    """
    if not xml_or_text:
        return ""
    # Remove CDATA wrappers: <![CDATA[...]]> -> ...
    text = re.sub(r"<!\[CDATA\[(.*?)\]\]>", r"\1", xml_or_text, flags=re.DOTALL)
    # Replace all XML/HTML-like tags with a space to preserve word boundaries
    text = re.sub(r"<[^>]+>", " ", text)
    # Compact whitespace
    text = _WS_RE.sub(" ", text).strip()
    return text


def _extract_doi_from_record(raw: Dict[str, Any]) -> str:
    """Extract and normalize DOI from a Crossref record.

    Returns lowercased DOI stripped of URL prefix, or empty string.
    """
    doi = str(raw.get("DOI") or "").strip().lower()
    for prefix in ("https://doi.org/", "http://doi.org/", "doi.org/"):
        if doi.startswith(prefix):
            doi = doi[len(prefix) :]
            break
    return doi.strip()


def _parse_crossref_date(date_obj: Any) -> str | None:
    """Parse a Crossref date-parts object into ISO YYYY-MM-DD.

    Accepts structures like:
        {"date-parts": [[2024, 1, 15]]}
        {"date-parts": [[2024, 1]]}
        {"date-parts": [[2024]]}

    Tries ``published``, then ``published-online``, then ``published-print``.
    Returns ``None`` if no parseable date is found.
    """
    if not isinstance(date_obj, dict):
        return None
    date_parts = date_obj.get("date-parts")
    if not isinstance(date_parts, list) or not date_parts:
        return None
    parts = date_parts[0]
    if not isinstance(parts, list) or not parts:
        return None
    try:
        year = int(parts[0])
        month = int(parts[1]) if len(parts) > 1 else 1
        day = int(parts[2]) if len(parts) > 2 else 1
        return f"{year:04d}-{month:02d}-{day:02d}"
    except (ValueError, IndexError):
        return None


def _extract_published(raw: Dict[str, Any]) -> str | None:
    """Extract best available publication date from Crossref record.

    Priority: ``published`` > ``published-online`` > ``published-print``.
    """
    for key in ("published", "published-online", "published-print"):
        val = raw.get(key)
        if val:
            result = _parse_crossref_date(val)
            if result:
                return result
    return None


def _extract_authors(raw: Dict[str, Any]) -> List[str]:
    """Extract author names from Crossref record.

    Reads the ``author`` list; for each entry joins ``given + " " + family``.
    Skips entries without at least a ``family`` name.
    """
    authors_raw = raw.get("author")
    if not isinstance(authors_raw, list):
        return []
    out: List[str] = []
    seen: set = set()
    for entry in authors_raw:
        if not isinstance(entry, dict):
            continue
        family = str(entry.get("family") or "").strip()
        if not family:
            continue
        given = str(entry.get("given") or "").strip()
        name = f"{given} {family}" if given else family
        if name not in seen:
            seen.add(name)
            out.append(name)
    return out


def _extract_categories(raw: Dict[str, Any]) -> Tuple[str, List[str]]:
    """Extract primary category and categories list from Crossref record.

    Reads the ``subject`` list (array of category strings).
    Returns ``(primary_category, categories_list)``.
    """
    subjects = raw.get("subject")
    if not isinstance(subjects, list):
        return "", []
    categories = [str(s).strip() for s in subjects if str(s).strip()]
    primary = categories[0] if categories else ""
    return primary, categories


def _extract_pdf_url(raw: Dict[str, Any]) -> str:
    """Extract first PDF URL from Crossref ``link`` array.

    Looks for the first entry in the ``link`` array whose ``URL`` looks like
    an http(s) PDF link. Returns the URL string or empty string.
    """
    links = raw.get("link")
    if not isinstance(links, list):
        return ""
    for link in links:
        if not isinstance(link, dict):
            continue
        url = str(link.get("URL") or "").strip()
        if url.lower().startswith("http") and (".pdf" in url.lower() or url.endswith("/")):
            return url
        # Accept any http(s) URL from the link array as a fallback
        if url.lower().startswith("http"):
            return url
    return ""


def log(message: str) -> None:
    ts = datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M:%S")
    try:
        print(f"[{ts}] {message}", flush=True)
    except BrokenPipeError:
        try:
            sys.stdout.close()
        except Exception:
            pass


def group_start(title: str) -> None:
    print(f"::group::{title}", flush=True)


def group_end() -> None:
    print("::endgroup::", flush=True)


def _norm(value: Any) -> str:
    return str(value or "").strip()


def load_config() -> dict:
    try:
        return load_config_with_source_migration(CONFIG_FILE, write_back=False)
    except Exception as exc:
        log(f"[WARN] 读取 config.yaml 失败：{exc}")
        return {}


def resolve_days_window(default_days: int) -> int:
    config = load_config()
    paper_setting = (config or {}).get("arxiv_paper_setting") or {}
    try:
        days = int(paper_setting.get("days_window") or default_days)
    except Exception:
        days = default_days
    return max(days, 1)


def get_run_date_token(end_date: datetime) -> str:
    token = str(os.getenv("DPR_RUN_DATE") or "").strip()
    if DATE_TOKEN_RE.match(token) or RANGE_TOKEN_RE.match(token):
        return token
    return end_date.strftime("%Y%m%d")


def load_last_crawl_at() -> datetime | None:
    if not os.path.exists(CRAWL_STATE_FILE):
        return None
    try:
        with open(CRAWL_STATE_FILE, "r", encoding="utf-8") as f:
            payload = json.load(f) or {}
    except Exception:
        return None
    raw = _norm(payload.get("last_crawl_at"))
    if not raw:
        return None
    try:
        dt = datetime.fromisoformat(raw.replace("Z", "+00:00"))
    except Exception:
        return None
    if dt.tzinfo is None:
        dt = dt.replace(tzinfo=timezone.utc)
    return dt.astimezone(timezone.utc)


def save_last_crawl_at(at_time: datetime) -> None:
    os.makedirs(os.path.dirname(CRAWL_STATE_FILE), exist_ok=True)
    payload = {"last_crawl_at": at_time.astimezone(timezone.utc).isoformat()}
    with open(CRAWL_STATE_FILE, "w", encoding="utf-8") as f:
        json.dump(payload, f, ensure_ascii=False, indent=2)


def load_seen_state() -> tuple[set[str], datetime | None]:
    if not os.path.exists(SEEN_IDS_FILE):
        return set(), None
    try:
        with open(SEEN_IDS_FILE, "r", encoding="utf-8") as f:
            payload = json.load(f) or {}
    except Exception:
        return set(), None

    raw_ids = payload.get("ids") or []
    if not isinstance(raw_ids, list):
        raw_ids = []
    seen_ids = {str(item).strip() for item in raw_ids if str(item).strip()}

    raw_latest = _norm(payload.get("latest_published_at"))
    latest_dt = None
    if raw_latest:
        try:
            latest_dt = datetime.fromisoformat(raw_latest.replace("Z", "+00:00"))
            if latest_dt.tzinfo is None:
                latest_dt = latest_dt.replace(tzinfo=timezone.utc)
            latest_dt = latest_dt.astimezone(timezone.utc)
        except Exception:
            latest_dt = None
    return seen_ids, latest_dt


def save_seen_state(seen_ids: set[str], latest_published_at: datetime | None) -> None:
    os.makedirs(os.path.dirname(SEEN_IDS_FILE), exist_ok=True)
    payload = {
        "updated_at": datetime.now(timezone.utc).isoformat(),
        "latest_published_at": latest_published_at.astimezone(timezone.utc).isoformat()
        if latest_published_at
        else "",
        "ids": sorted(seen_ids),
    }
    with open(SEEN_IDS_FILE, "w", encoding="utf-8") as f:
        json.dump(payload, f, ensure_ascii=False, indent=2)


def iter_time_windows(
    start_date: datetime,
    end_date: datetime,
    chunk_days: int,
) -> List[Tuple[datetime, datetime]]:
    chunk_days = max(int(chunk_days or 1), 1)
    cursor = start_date
    windows: List[Tuple[datetime, datetime]] = []
    while cursor < end_date:
        next_cursor = min(cursor + timedelta(days=chunk_days), end_date)
        windows.append((cursor, next_cursor))
        cursor = next_cursor
    return windows


def _parse_iso_datetime(value: Any) -> datetime | None:
    text = _norm(value)
    if not text:
        return None
    try:
        dt = datetime.fromisoformat(text.replace("Z", "+00:00"))
    except Exception:
        return None
    if dt.tzinfo is None:
        dt = dt.replace(tzinfo=timezone.utc)
    return dt.astimezone(timezone.utc)


def _retry_request(
    url: str,
    params: Dict[str, str],
    *,
    retries: int = 4,
    retry_wait: float = 1.0,
    timeout: int = 60,
) -> requests.Response:
    """HTTP GET with retry/backoff on 429/5xx.

    Mirrors sync.py:482-515 retry pattern:
      - Up to *retries* attempts
      - Exponential backoff (retry_wait * attempt) with jitter
      - Retry on HTTP 429 (rate limit), 502, 503, 504
      - All other HTTP errors (including 4xx) raise immediately
    """
    max_attempts = max(int(retries), 1)
    last_error: Exception | None = None

    for attempt in range(1, max_attempts + 1):
        try:
            resp = requests.get(url, params=params, timeout=timeout)
            if resp.status_code in (429, 502, 503, 504):
                wait_s = retry_wait * attempt
                log(
                    f"[Crossref] HTTP {resp.status_code} (attempt {attempt}/{max_attempts}), "
                    f"retrying in {wait_s:.1f}s"
                )
                time.sleep(wait_s)
                continue
            resp.raise_for_status()
            return resp
        except requests.RequestException as e:
            last_error = e
            if attempt >= max_attempts:
                break
            wait_s = retry_wait * attempt
            log(
                f"[Crossref] request failed (attempt {attempt}/{max_attempts}): {e}, "
                f"retrying in {wait_s:.1f}s"
            )
            time.sleep(wait_s)

    raise RuntimeError(
        f"Crossref request failed after {max_attempts} attempts: {last_error}"
    )


def normalize_crossref_record(raw: Dict[str, Any]) -> Dict[str, Any] | None:
    """Normalize a raw Crossref API record into the internal unified format.

    Returns ``None`` if the record has no DOI (cannot be identified).
    """
    if not isinstance(raw, dict):
        return None
    doi = _extract_doi_from_record(raw)
    if not doi:
        return None

    # Build the crossref-specific id
    safe_id = f"crossref-{doi}"

    # Title: first element of the title list
    title_list = raw.get("title")
    title = ""
    if isinstance(title_list, list) and title_list:
        title = str(title_list[0]).strip() if title_list[0] else ""

    # Abstract: strip JATS tags
    abstract_raw = _norm(raw.get("abstract"))
    abstract = _strip_jats(abstract_raw) if abstract_raw else ""

    # Authors
    authors = _extract_authors(raw)

    # Categories
    primary_category, categories = _extract_categories(raw)

    # Published date
    published = _extract_published(raw)

    # PDF URL from link array
    pdf_url = _extract_pdf_url(raw)

    # Container-title (journal name) for reference
    container_title_list = raw.get("container-title")
    container_title = ""
    if isinstance(container_title_list, list) and container_title_list:
        container_title = str(container_title_list[0]).strip()

    # Type
    paper_type = _norm(raw.get("type"))

    return {
        "id": safe_id,
        "source": "crossref",
        "source_paper_id": doi,
        "doi": doi,
        "title": title,
        "abstract": abstract,
        "authors": authors,
        "primary_category": primary_category or None,
        "categories": categories,
        "published": published or None,
        "pdf_url": pdf_url,
        "link": pdf_url,
        "container_title": container_title,
        "type": paper_type,
        "updated_at": datetime.now(timezone.utc).isoformat(),
    }


def fetch_window_records(
    start_dt: datetime, end_dt: datetime, *, timeout: int = 60
) -> List[Dict[str, Any]]:
    """Fetch records for a date window from Crossref.

    If CROSSREF_JOURNAL_ISSNS env var is set, fetches only from the
    specified journals (per-ISSN requests merged + deduped).
    Otherwise, falls back to broad CS keyword query (original behavior).
    """
    issns_raw = str(os.environ.get("CROSSREF_JOURNAL_ISSNS") or "").strip()
    if issns_raw:
        issns = [s.strip() for s in issns_raw.split(",") if s.strip()]
        if issns:
            return fetch_window_records_by_issn(start_dt, end_dt, issns, timeout=timeout)
    return fetch_window_records_broad(start_dt, end_dt, timeout=timeout)


def fetch_window_records_by_issn(
    start_dt: datetime, end_dt: datetime, issns: List[str], *, timeout: int = 60
) -> List[Dict[str, Any]]:
    """Fetch records from specific journals by ISSN.

    Makes one request per ISSN to /journals/{ISSN}/works, paginates
    via cursor, and merges + dedupes results across journals.
    """
    mailto = str(os.environ.get("CROSSREF_MAILTO") or "").strip()
    if not mailto:
        raise RuntimeError(
            "CROSSREF_MAILTO environment variable is required "
            "(set to your email for Crossref polite pool access)"
        )

    start_text = start_dt.date().isoformat()
    end_text = (end_dt - timedelta(seconds=1)).date().isoformat()

    out: List[Dict[str, Any]] = []
    seen_ids: set = set()

    journal_base = "https://api.crossref.org/journals"

    for idx, issn in enumerate(issns, start=1):
        log(f"[Crossref] 期刊 {idx}/{len(issns)}: ISSN {issn}")
        cursor = "*"

        while cursor:
            url = f"{journal_base}/{issn}/works"
            params: Dict[str, str] = {
                "filter": (
                    f"from-pub-date:{start_text},"
                    f"until-pub-date:{end_text}"
                ),
                "select": "DOI,title,abstract,author,published,type,subject,link,container-title",
                "rows": "200",
                "cursor": cursor,
                "mailto": mailto,
            }

            resp = _retry_request(url, params=params, timeout=timeout)
            data = resp.json() if resp.text else {}
            message = data.get("message") or {}

            items = message.get("items") or []
            if not isinstance(items, list) or not items:
                break

            for raw in items:
                normalized = normalize_crossref_record(raw)
                if not normalized:
                    continue
                pid = _norm(normalized.get("id"))
                if not pid or pid in seen_ids:
                    continue
                seen_ids.add(pid)
                out.append(normalized)

            cursor = str(message.get("next-cursor") or "").strip()
            time.sleep(0.15)

        # Polite rate-limit between journals
        if idx < len(issns):
            time.sleep(1)

    log(f"[Crossref] 期刊抓取完成：{len(issns)} 个 ISSN，去重后 {len(out)} 篇")
    return out


def fetch_window_records_broad(
    start_dt: datetime, end_dt: datetime, *, timeout: int = 60
) -> List[Dict[str, Any]]:
    """Fetch records for a date window from Crossref using cursor pagination.

    Uses ``cursor=*`` for the first page and ``cursor=<next-cursor>`` for
    subsequent pages. Throttles to ≤10 req/s.
    """
    mailto = str(os.environ.get("CROSSREF_MAILTO") or "").strip()
    if not mailto:
        raise RuntimeError(
            "CROSSREF_MAILTO environment variable is required "
            "(set to your email for Crossref polite pool access)"
        )

    start_text = start_dt.date().isoformat()
    end_text = (end_dt - timedelta(seconds=1)).date().isoformat()

    base_params: Dict[str, str] = {
        "query": "computer science artificial intelligence machine learning",
        "filter": (
            f"type:journal-article,"
            f"from-pub-date:{start_text},"
            f"until-pub-date:{end_text}"
        ),
        "select": "DOI,title,abstract,author,published,type,subject,link,container-title",
        "rows": "200",
        "mailto": mailto,
    }

    out: List[Dict[str, Any]] = []
    seen_ids: set = set()
    cursor = "*"

    while cursor:
        params = dict(base_params)
        params["cursor"] = cursor

        resp = _retry_request(API_BASE, params=params, timeout=timeout)
        data = resp.json() if resp.text else {}
        message = data.get("message") or {}

        items = message.get("items") or []
        if not isinstance(items, list) or not items:
            break

        for raw in items:
            normalized = normalize_crossref_record(raw)
            if not normalized:
                continue
            pid = _norm(normalized.get("id"))
            if not pid or pid in seen_ids:
                continue
            seen_ids.add(pid)
            out.append(normalized)

        # Next cursor
        cursor = str(message.get("next-cursor") or "").strip()

        # Throttle: ≤10 req/s
        time.sleep(0.15)

    return out


def fetch_crossref_metadata(
    *,
    days: int | None = None,
    output_file: str | None = None,
    ignore_seen: bool = False,
    chunk_days: int = 7,
) -> None:
    """Main entry point: fetch Crossref metadata for papers in a date range."""
    # Verify CROSSREF_MAILTO early
    mailto = str(os.environ.get("CROSSREF_MAILTO") or "").strip()
    if not mailto:
        raise RuntimeError(
            "CROSSREF_MAILTO environment variable is required "
            "(set to your email for Crossref polite pool access)"
        )

    end_date = datetime.now(timezone.utc)
    if days is None:
        days = resolve_days_window(1)
    days = max(int(days or 1), 1)

    if ignore_seen:
        seen_ids, latest_published_at = set(), None
        start_date = end_date - timedelta(days=days)
        source_desc = f"days_window={days} (ignore_seen)"
    else:
        seen_ids, latest_published_at = load_seen_state()
        if latest_published_at:
            start_date = latest_published_at
            source_desc = "latest_published_at"
        else:
            last_crawl_at = load_last_crawl_at()
            if last_crawl_at:
                start_date = last_crawl_at
                source_desc = "last_crawl_at"
            else:
                start_date = end_date - timedelta(days=days)
                source_desc = f"days_window={days}"

    start_date = max(start_date, end_date - timedelta(days=days))
    if start_date >= end_date:
        start_date = end_date - timedelta(minutes=1)

    windows = iter_time_windows(start_date, end_date, chunk_days=chunk_days)
    unique_papers: Dict[str, Dict[str, Any]] = {}
    max_published_new: datetime | None = None

    group_start("Step 1 - fetch Crossref")
    log(
        "🌍 [Crossref Ingest] Window: "
        f"{start_date.strftime('%Y%m%d%H%M')} TO {end_date.strftime('%Y%m%d%H%M')} "
        f"({source_desc})"
    )
    if len(windows) > 1:
        log(f"🗓️  [Crossref Ingest] 将按 {chunk_days} 天/片拆分窗口：{len(windows)} 段")

    for idx, (window_start, window_end) in enumerate(windows, start=1):
        log(
            f"[Crossref] 抓取窗口 {idx}/{len(windows)}："
            f"{window_start.date().isoformat()} ~ {(window_end - timedelta(seconds=1)).date().isoformat()}"
        )
        try:
            rows = fetch_window_records(window_start, window_end)
        except Exception as exc:
            log(f"[WARN] Crossref 窗口抓取失败，将跳过：{exc}")
            continue

        for paper in rows:
            pid = _norm(paper.get("id"))
            if not pid or pid in seen_ids:
                continue
            if pid not in unique_papers:
                unique_papers[pid] = paper
            published_dt = _parse_iso_datetime(paper.get("published"))
            if published_dt and (
                max_published_new is None or published_dt > max_published_new
            ):
                max_published_new = published_dt
            seen_ids.add(pid)

    total_count = len(unique_papers)
    log(f"✅ All Done. Total unique Crossref papers fetched: {total_count}")

    if total_count > 0:
        if not output_file:
            run_token = get_run_date_token(end_date)
            archive_dir = os.path.join(ROOT_DIR, "archive", run_token)
            raw_dir = os.path.join(archive_dir, "raw")
            output_file = os.path.join(raw_dir, f"crossref_papers_{run_token}.json")

        os.makedirs(
            os.path.dirname(output_file) if os.path.dirname(output_file) else ".",
            exist_ok=True,
        )
        with open(output_file, "w", encoding="utf-8") as f:
            json.dump(list(unique_papers.values()), f, ensure_ascii=False, indent=2)
        log(f"💾 File saved to: {output_file}")
    else:
        log("⚠️ No Crossref papers found. Check your date range or network.")

    if max_published_new:
        save_seen_state(seen_ids, max_published_new)
    else:
        save_seen_state(seen_ids, latest_published_at)
    save_last_crawl_at(end_date)
    group_end()


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="抓取 Crossref 论文元数据。")
    parser.add_argument("--days", type=int, default=None, help="抓取窗口天数。")
    parser.add_argument("--output", type=str, default=None, help="输出 JSON 文件路径。")
    parser.add_argument(
        "--ignore-seen", action="store_true", help="忽略已见状态，严格按 days_window 回溯。"
    )
    parser.add_argument(
        "--chunk-days",
        type=int,
        default=7,
        help="将时间窗口拆分为若干段（默认 7 天）。",
    )
    args = parser.parse_args()

    fetch_crossref_metadata(
        days=args.days,
        output_file=args.output,
        ignore_seen=bool(args.ignore_seen),
        chunk_days=int(args.chunk_days or 7),
    )
