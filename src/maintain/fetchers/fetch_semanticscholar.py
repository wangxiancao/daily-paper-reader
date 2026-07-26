#!/usr/bin/env python

from __future__ import annotations

import argparse
import json
import os
import random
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
CRAWL_STATE_FILE = os.path.join(ROOT_DIR, "archive", "semanticscholar_crawl_state.json")
SEEN_IDS_FILE = os.path.join(ROOT_DIR, "archive", "semanticscholar_seen.json")
DATE_TOKEN_RE = re.compile(r"^\d{8}$")
RANGE_TOKEN_RE = re.compile(r"^\d{8}-\d{8}$")
API_BASE = "https://api.semanticscholar.org/graph/v1/paper/search/bulk"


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


def _request_with_retry(
    url: str,
    headers: Dict[str, str],
    *,
    timeout: int = 120,
    max_retries: int = 4,
) -> requests.Response:
    """HTTP GET with exponential backoff on 429/5xx, mirroring sync.py pattern.

    Retries on 429 (rate-limited), 502, 503, 504 (transient server errors).
    Other 4xx (e.g. 400) are not retried — they indicate a request error.
    """
    last_error: Exception | None = None
    for attempt in range(1, max_retries + 1):
        try:
            resp = requests.get(url, headers=headers, timeout=timeout)
            if resp.status_code in (429, 502, 503, 504):
                raise RuntimeError(f"HTTP {resp.status_code}")
            resp.raise_for_status()
            return resp
        except Exception as e:
            last_error = e
            if attempt >= max_retries:
                break
            wait_s = min(2**attempt + random.uniform(0, 1), 60)
            log(
                f"[WARN] S2 API request failed (attempt {attempt}/{max_retries}, "
                f"wait={wait_s:.1f}s): {e}"
            )
            time.sleep(wait_s)
    if last_error is not None:
        raise last_error
    # unreachable
    raise RuntimeError("Unexpected: _request_with_retry exhausted without raising")


def normalize_semanticscholar_record(raw: Dict[str, Any]) -> Dict[str, Any] | None:
    """Normalize a raw Semantic Scholar API record into the canonical paper dict.

    Stashes ``externalIds.ArXiv`` as ``arxiv_id`` on the row — consumed by
    ``cross_source_dedup.filter_duplicates`` (T6) for S2-vs-arXiv dedup.
    """
    if not isinstance(raw, dict):
        return None
    paper_id = raw.get("paperId")
    if not paper_id:
        return None

    external_ids = raw.get("externalIds") or {}
    if not isinstance(external_ids, dict):
        external_ids = {}

    oa_pdf = raw.get("openAccessPdf") or {}
    if not isinstance(oa_pdf, dict):
        oa_pdf = {}

    authors: List[str] = []
    for author in raw.get("authors") or []:
        if isinstance(author, dict):
            name = _norm(author.get("name"))
            if name:
                authors.append(name)

    fields_of_study = raw.get("fieldsOfStudy") or []
    if not isinstance(fields_of_study, list):
        fields_of_study = []

    published = _norm(raw.get("publicationDate"))
    if published and re.fullmatch(r"\d{4}-\d{2}-\d{2}", published):
        published = f"{published}T00:00:00+00:00"

    doi = _norm(external_ids.get("DOI"))
    arxiv_id = _norm(external_ids.get("ArXiv"))
    pdf_url = _norm(oa_pdf.get("url")) if isinstance(oa_pdf, dict) else ""

    return {
        "id": f"semanticscholar-{paper_id}",
        "source": "semanticscholar",
        "source_paper_id": paper_id,
        "doi": doi,
        "arxiv_id": arxiv_id,
        "title": _norm(raw.get("title")),
        "abstract": _norm(raw.get("abstract")),
        "authors": authors,
        "primary_category": fields_of_study[0] if fields_of_study else None,
        "categories": fields_of_study,
        "published": published or None,
        "updated_at": datetime.now(timezone.utc).isoformat(),
        "link": _norm(raw.get("url")),
        "pdf_url": pdf_url,
    }


def fetch_window_records(
    start_dt: datetime,
    end_dt: datetime,
    *,
    timeout: int = 120,
) -> List[Dict[str, Any]]:
    """Fetch papers from the S2 bulk search endpoint for a date window.

    Uses the ``year=<start>-<end>`` query (year-level granularity).
    Paginates via the ``token`` field from the response.
    Client-side rate-limited to 1 req / 2s (S2 官方限速 1 req/sec，保守取 2s)，
    每页 limit<100 以匹配 S2 unauth tier 配额。
    """
    start_year = start_dt.year
    end_year = end_dt.year
    if start_year == end_year:
        year_param = str(start_year)
    else:
        year_param = f"{start_year}-{end_year}"

    api_key = os.getenv("SEMANTIC_SCHOLAR_API_KEY", "").strip()
    headers: Dict[str, str] = {"Accept": "application/json"}
    if api_key:
        headers["x-api-key"] = api_key

    fields = "title,abstract,authors,year,externalIds,publicationDate,openAccessPdf,venue,fieldsOfStudy,url"
    # S2 官方限速 1 req/sec；每页 <100 篇以遵守 unauth tier 配额并降低 429 概率
    params = f"fields={fields}&limit=99&year={year_param}"

    out: List[Dict[str, Any]] = []
    seen_ids: set[str] = set()
    token: str | None = None

    while True:
        url = f"{API_BASE}?{params}"
        if token:
            url += f"&token={token}"

        resp = _request_with_retry(url, headers, timeout=timeout)
        data = resp.json()

        papers = data.get("data") or []
        for raw in papers:
            normalized = normalize_semanticscholar_record(raw)
            if not normalized:
                continue
            pid = normalized.get("id")
            if not pid or pid in seen_ids:
                continue
            seen_ids.add(pid)
            out.append(normalized)

        # Stop when the response has no token (end of results)
        token = data.get("token")
        if not token:
            break

        # S2 官方限速 1 req/sec；保守取 2s/req，匹配 limit<100 的分页节奏
        time.sleep(2)

    return out


def fetch_semanticscholar_metadata(
    *,
    days: int | None = None,
    output_file: str | None = None,
    ignore_seen: bool = False,
    chunk_days: int = 7,
) -> None:
    """Orchestrate fetching Semantic Scholar papers for a rolling date window."""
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

    group_start("Step 1 - fetch Semantic Scholar")
    log(
        "🌍 [Semantic Scholar Ingest] Window: "
        f"{start_date.strftime('%Y%m%d%H%M')} TO {end_date.strftime('%Y%m%d%H%M')} "
        f"({source_desc})"
    )
    if len(windows) > 1:
        log(f"🗓️  [Semantic Scholar Ingest] 将按 {chunk_days} 天/片拆分窗口：{len(windows)} 段")

    for idx, (window_start, window_end) in enumerate(windows, start=1):
        log(
            f"[Semantic Scholar] 抓取窗口 {idx}/{len(windows)}："
            f"{window_start.date().isoformat()} ~ {(window_end - timedelta(seconds=1)).date().isoformat()}"
        )
        try:
            rows = fetch_window_records(window_start, window_end)
        except Exception as exc:
            log(f"[WARN] Semantic Scholar 窗口抓取失败，将跳过：{exc}")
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
    log(f"✅ All Done. Total unique Semantic Scholar papers fetched: {total_count}")

    if total_count > 0:
        if not output_file:
            run_token = get_run_date_token(end_date)
            archive_dir = os.path.join(ROOT_DIR, "archive", run_token)
            raw_dir = os.path.join(archive_dir, "raw")
            output_file = os.path.join(
                raw_dir, f"semanticscholar_papers_{run_token}.json"
            )

        os.makedirs(
            os.path.dirname(output_file) if os.path.dirname(output_file) else ".",
            exist_ok=True,
        )
        with open(output_file, "w", encoding="utf-8") as f:
            json.dump(list(unique_papers.values()), f, ensure_ascii=False, indent=2)
        log(f"💾 File saved to: {output_file}")
    else:
        log("⚠️ No Semantic Scholar papers found. Check your date range or network.")

    if max_published_new:
        save_seen_state(seen_ids, max_published_new)
    else:
        save_seen_state(seen_ids, latest_published_at)
    save_last_crawl_at(end_date)
    group_end()


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="抓取 Semantic Scholar 论文元数据。")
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

    fetch_semanticscholar_metadata(
        days=args.days,
        output_file=args.output,
        ignore_seen=bool(args.ignore_seen),
        chunk_days=int(args.chunk_days or 7),
    )
