#!/usr/bin/env python

from __future__ import annotations

import argparse
import html
import json
import os
import re
import sys
import time
from datetime import date, datetime, timedelta, timezone
from typing import Any, Dict, Iterable, List

import requests

SRC_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
if SRC_DIR not in sys.path:
    sys.path.insert(0, SRC_DIR)

try:
    from local_env import load_local_env
except Exception:  # pragma: no cover
    try:
        from src.local_env import load_local_env
    except Exception:  # pragma: no cover
        load_local_env = None  # type: ignore[assignment]

if load_local_env is not None:
    load_local_env()


ROOT_DIR = os.path.abspath(os.path.join(SRC_DIR, ".."))
DEFAULT_CONFIG_FILE = os.path.join(ROOT_DIR, "config.yaml")
SEEN_IDS_FILE = os.path.join(ROOT_DIR, "archive", "chemrxiv_seen.json")
CROSSREF_WORKS_URL = "https://api.crossref.org/prefixes/10.26434/works"
USER_AGENT = "daily-paper-reader-chemrxiv/1.0"
MAX_SEEN_IDS = 50000
DEFAULT_MAX_PAGES = 50
DEFAULT_PER_PAGE = 100
DATE_RE = re.compile(r"^\d{4}-\d{2}-\d{2}$")
DATE_TOKEN_RE = re.compile(r"^\d{8}$")
RANGE_TOKEN_RE = re.compile(r"^\d{8}-\d{8}$")
WORK_SELECT_FIELDS = (
    "DOI,title,abstract,author,posted,created,published,link,URL,subject,type"
)


def log(message: str) -> None:
    ts = datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M:%S")
    print(f"[{ts}] {message}", flush=True)


def group_start(title: str) -> None:
    print(f"::group::{title}", flush=True)


def group_end() -> None:
    print("::endgroup::", flush=True)


def _norm(value: Any) -> str:
    return str(value or "").strip()


def get_run_date_token(end_date: datetime) -> str:
    token = str(os.getenv("DPR_RUN_DATE") or "").strip()
    if DATE_TOKEN_RE.match(token) or RANGE_TOKEN_RE.match(token):
        return token
    return end_date.strftime("%Y%m%d")


def load_chemrxiv_config(config_file: str | None = None) -> Dict[str, Any]:
    path = _norm(config_file) or os.getenv("DPR_CONFIG_FILE") or DEFAULT_CONFIG_FILE
    if not os.path.exists(path):
        return {}
    try:
        import yaml  # type: ignore

        with open(path, "r", encoding="utf-8") as f:
            cfg = yaml.safe_load(f) or {}
        return cfg if isinstance(cfg, dict) else {}
    except Exception as exc:
        log(f"[WARN] 读取 ChemRxiv 配置失败：{exc}")
        return {}


def resolve_mailto(config: Dict[str, Any], mailto: str = "") -> str:
    section = config.get("chemrxiv") if isinstance(config.get("chemrxiv"), dict) else {}
    oa_section = config.get("openalex") if isinstance(config.get("openalex"), dict) else {}
    return (
        _norm(mailto)
        or _norm(os.getenv("CHEMRXIV_MAILTO"))
        or _norm(os.getenv("OPENALEX_MAILTO"))
        or _norm(section.get("mailto"))
        or _norm(oa_section.get("mailto"))
    )


def strip_jats_abstract(value: Any) -> str:
    """清洗 Crossref 的 JATS XML 摘要（去除 <jats:title>、<jats:p>、内联格式标签）。"""
    text = _norm(value)
    if not text:
        return ""
    text = re.sub(
        r"<(?:jats:)?title\b[^>]*>.*?</(?:jats:)?title\s*>",
        " ",
        text,
        flags=re.IGNORECASE | re.DOTALL,
    )
    text = re.sub(r"</(?:jats:)?p\s*>", " ", text, flags=re.IGNORECASE)
    text = re.sub(r"<[^>]+>", "", text)
    text = html.unescape(text)
    return re.sub(r"\s+", " ", text).strip()


def normalize_doi(raw_doi: Any) -> str:
    text = _norm(raw_doi)
    text = re.sub(r"^https?://(dx\.)?doi\.org/", "", text, flags=re.IGNORECASE)
    return text.strip().lower()


def parse_crossref_authors(raw_authors: Any) -> List[str]:
    if not isinstance(raw_authors, list):
        return []
    out: List[str] = []
    seen = set()
    for item in raw_authors:
        if not isinstance(item, dict):
            continue
        given = _norm(item.get("given"))
        family = _norm(item.get("family"))
        name = " ".join(part for part in (given, family) if part).strip() or _norm(item.get("name"))
        if not name or name in seen:
            continue
        seen.add(name)
        out.append(name)
    return out


def parse_date_parts(raw: Any) -> str | None:
    if not isinstance(raw, dict):
        return None
    parts = raw.get("date-parts")
    if not isinstance(parts, list) or not parts or not isinstance(parts[0], list) or not parts[0]:
        return None
    try:
        year = int(parts[0][0])
        month = int(parts[0][1]) if len(parts[0]) > 1 else 1
        day = int(parts[0][2]) if len(parts[0]) > 2 else 1
        return date(year, month, day).isoformat()
    except Exception:
        return None


def parse_iso_datetime(value: Any) -> datetime | None:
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


def normalize_chemrxiv_record(raw: Dict[str, Any]) -> Dict[str, Any] | None:
    if not isinstance(raw, dict):
        return None
    doi = normalize_doi(raw.get("DOI") or raw.get("doi"))
    if not doi.startswith("10.26434/"):
        return None

    raw_title = raw.get("title")
    if isinstance(raw_title, list):
        title = _norm(raw_title[0]) if raw_title else ""
    else:
        title = _norm(raw_title)
    if not title:
        return None

    posted_day = (
        parse_date_parts(raw.get("posted"))
        or parse_date_parts(raw.get("published"))
        or parse_date_parts(raw.get("created"))
    )
    if not posted_day:
        return None

    tail = doi.split("/", 1)[1]
    tail = re.sub(r"^chemrxiv[.-]?", "", tail, flags=re.IGNORECASE)
    source_paper_id = re.sub(r"[^a-z0-9]+", "-", tail.lower()).strip("-")
    if not source_paper_id:
        return None

    version_match = re.search(r"/v(\d+)$", doi, flags=re.IGNORECASE)
    version = f"v{version_match.group(1)}" if version_match else "v1"
    base_doi = re.sub(r"/v\d+$", "", doi, flags=re.IGNORECASE)

    categories: List[str] = []
    for item in raw.get("subject") or []:
        name = _norm(item)
        if name and name not in categories:
            categories.append(name)
    if "ChemRxiv" not in categories:
        categories.insert(0, "ChemRxiv")

    pdf_url = ""
    for link in raw.get("link") or []:
        if not isinstance(link, dict):
            continue
        url = _norm(link.get("URL"))
        if not url:
            continue
        if "/doi/pdf/" in url or _norm(link.get("content-type")).lower() == "application/pdf":
            pdf_url = url
            break
        if not pdf_url:
            pdf_url = url

    created_dt = parse_iso_datetime((raw.get("created") or {}).get("date-time"))

    return {
        "id": f"chemrxiv-{source_paper_id}",
        "source": "chemrxiv",
        "source_paper_id": source_paper_id,
        "doi": doi,
        "base_doi": base_doi,
        "version": version,
        "title": title,
        "abstract": strip_jats_abstract(raw.get("abstract")),
        "authors": parse_crossref_authors(raw.get("author")),
        "primary_category": "ChemRxiv",
        "categories": categories,
        "published": f"{posted_day}T00:00:00+00:00",
        "publication_date": posted_day,
        "publication_date_precision": "day",
        "publication_date_source": "crossref_posted",
        "link": f"https://doi.org/{doi}",
        "pdf_url": pdf_url or None,
        "abs_url": f"https://doi.org/{doi}",
        "crossref_created_at": created_dt.isoformat() if created_dt else None,
        "updated_at": datetime.now(timezone.utc).isoformat(),
    }


def load_seen_state(path: str = SEEN_IDS_FILE) -> tuple[set[str], datetime | None]:
    if not os.path.exists(path):
        return set(), None
    try:
        with open(path, "r", encoding="utf-8") as f:
            payload = json.load(f) or {}
    except Exception:
        return set(), None
    raw_ids = payload.get("ids") or []
    seen_ids = {str(item).strip() for item in raw_ids if str(item).strip()} if isinstance(raw_ids, list) else set()
    latest_created = parse_iso_datetime(payload.get("latest_created_at"))
    return seen_ids, latest_created


def save_seen_state(seen_ids: set[str], latest_created_at: datetime | None, path: str = SEEN_IDS_FILE) -> None:
    os.makedirs(os.path.dirname(path), exist_ok=True)
    trimmed_ids = sorted(seen_ids)[-MAX_SEEN_IDS:]
    payload = {
        "updated_at": datetime.now(timezone.utc).isoformat(),
        "latest_created_at": latest_created_at.astimezone(timezone.utc).isoformat() if latest_created_at else "",
        "ids": trimmed_ids,
    }
    with open(path, "w", encoding="utf-8") as f:
        json.dump(payload, f, ensure_ascii=False, indent=2)


def iter_crossref_works(
    *,
    start_day: date,
    end_day: date,
    mailto: str = "",
    per_page: int = DEFAULT_PER_PAGE,
    max_pages: int = DEFAULT_MAX_PAGES,
    timeout: int = 60,
    retries: int = 4,
) -> Iterable[Dict[str, Any]]:
    filters = [
        f"from-created-date:{start_day.isoformat()}",
        f"until-created-date:{end_day.isoformat()}",
        "type:posted-content",
    ]
    cursor = "*"
    page = 0
    headers = {"User-Agent": USER_AGENT}
    max_retry = max(int(retries or 1), 1)

    while cursor and page < max(int(max_pages or 1), 1):
        params: Dict[str, Any] = {
            "filter": ",".join(filters),
            "rows": max(1, min(int(per_page or DEFAULT_PER_PAGE), 1000)),
            "cursor": cursor,
            "sort": "created",
            "order": "asc",
            "select": WORK_SELECT_FIELDS,
        }
        if _norm(mailto):
            params["mailto"] = _norm(mailto)

        payload: Dict[str, Any] | None = None
        last_error: Exception | None = None
        for attempt in range(1, max_retry + 1):
            try:
                resp = requests.get(
                    CROSSREF_WORKS_URL,
                    params=params,
                    headers=headers,
                    timeout=max(int(timeout or 1), 1),
                )
            except Exception as exc:
                last_error = exc
            else:
                if 400 <= resp.status_code < 500 and resp.status_code != 429:
                    raise RuntimeError(f"Crossref 请求参数错误：HTTP {resp.status_code} {resp.text[:200]}")
                if resp.status_code == 429 or resp.status_code in (500, 502, 503, 504):
                    retry_after = _norm(resp.headers.get("Retry-After"))
                    wait_s = (
                        float(retry_after)
                        if retry_after.replace(".", "", 1).isdigit()
                        else min(2.0 * attempt, 20.0)
                    )
                    last_error = RuntimeError(f"HTTP {resp.status_code} {resp.text[:160]}")
                    if attempt < max_retry:
                        log(f"[Crossref] HTTP {resp.status_code}，{wait_s:.1f}s 后重试 ({attempt}/{max_retry})")
                        time.sleep(wait_s)
                    continue
                try:
                    resp.raise_for_status()
                    data = resp.json()
                    if not isinstance(data, dict) or not isinstance(data.get("message"), dict):
                        raise RuntimeError("Crossref 返回格式不是预期的 JSON 对象")
                    payload = data
                    break
                except Exception as exc:
                    last_error = exc
            if attempt >= max_retry:
                break
            wait_s = min(2.0 * attempt, 20.0)
            log(f"[Crossref] 请求失败，{wait_s:.1f}s 后重试 ({attempt}/{max_retry}): {last_error}")
            time.sleep(wait_s)

        if payload is None:
            raise RuntimeError(f"Crossref 请求失败：{last_error}")

        page += 1
        message = payload["message"]
        items = message.get("items") or []
        log(f"[Crossref] 第 {page} 页返回 {len(items)} 条（累计总量 {message.get('total-results')}）")
        for item in items:
            if isinstance(item, dict):
                yield item

        next_cursor = _norm(message.get("next-cursor") or message.get("next_cursor"))
        if not items or not next_cursor or next_cursor == cursor:
            break
        cursor = next_cursor
        time.sleep(0.1)


def fetch_chemrxiv_metadata(
    *,
    days: int = 9,
    output_file: str | None = None,
    ignore_seen: bool = False,
    config_file: str | None = None,
    mailto: str = "",
    max_pages: int = DEFAULT_MAX_PAGES,
    state_file: str = SEEN_IDS_FILE,
) -> int:
    config = load_chemrxiv_config(config_file)
    resolved_mailto = resolve_mailto(config, mailto=mailto)

    safe_days = max(int(days or 1), 1)
    end_date = datetime.now(timezone.utc)
    end_day = end_date.date()
    earliest_day = end_day - timedelta(days=safe_days)

    seen_ids, latest_created_at = (set(), None) if ignore_seen else load_seen_state(state_file)
    if not ignore_seen and latest_created_at is not None:
        # Crossref 注册时间可能晚于 ChemRxiv 实际发布日期（含时区差与新版本 /v2），
        # 从上次最新注册日期回看 1 天，并用 seen_ids 去重，确保不漏新入库 DOI。
        start_day = max(latest_created_at.date() - timedelta(days=1), earliest_day)
        source_desc = f"latest_created_at={latest_created_at.isoformat()}"
    else:
        start_day = earliest_day
        source_desc = f"days_window={safe_days}"

    group_start("Step 1 - fetch ChemRxiv (Crossref)")
    log(
        f"🧪 [ChemRxiv Ingest] Crossref created window: {start_day.isoformat()} TO {end_day.isoformat()} "
        f"({source_desc}, mailto={'set' if resolved_mailto else 'none'})"
    )

    unique_papers: Dict[str, Dict[str, Any]] = {}
    max_created_at = latest_created_at
    for raw in iter_crossref_works(
        start_day=start_day,
        end_day=end_day,
        mailto=resolved_mailto,
        max_pages=max_pages,
    ):
        normalized = normalize_chemrxiv_record(raw)
        if not normalized:
            continue
        created_dt = parse_iso_datetime(normalized.get("crossref_created_at"))
        if created_dt is not None:
            if created_dt.date() < start_day or created_dt.date() > end_day:
                continue
            if max_created_at is None or created_dt > max_created_at:
                max_created_at = created_dt
        pid = _norm(normalized.get("id"))
        if not pid or pid in seen_ids:
            continue
        seen_ids.add(pid)
        unique_papers[pid] = normalized

    total_count = len(unique_papers)
    log(f"✅ ChemRxiv 抓取完成，新增论文 {total_count} 篇。")

    # 抓取结果一律落盘（0 篇时写空数组），下游按空跑处理。
    if not output_file:
        run_token = get_run_date_token(end_date)
        output_file = os.path.join(ROOT_DIR, "archive", run_token, "raw", f"chemrxiv_papers_{run_token}.json")
    os.makedirs(os.path.dirname(output_file) if os.path.dirname(output_file) else ".", exist_ok=True)
    with open(output_file, "w", encoding="utf-8") as f:
        json.dump(list(unique_papers.values()), f, ensure_ascii=False, indent=2)
    log(f"💾 File saved to: {output_file}")

    save_seen_state(seen_ids, max_created_at, path=state_file)
    group_end()
    return total_count


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="通过 Crossref 官方注册数据抓取最新 ChemRxiv 预印本元数据。")
    parser.add_argument("--days", type=int, default=9, help="首次或强制回溯的窗口天数。")
    parser.add_argument("--output", type=str, default=None, help="输出 JSON 文件路径。")
    parser.add_argument("--ignore-seen", action="store_true", help="忽略已见状态，按 days 全量回溯。")
    parser.add_argument("--config", type=str, default=None, help="config.yaml 路径。")
    parser.add_argument("--mailto", type=str, default="", help="可选：Crossref polite pool 联系邮箱。")
    parser.add_argument("--max-pages", type=int, default=DEFAULT_MAX_PAGES, help="单次最多翻页数（每页 100 条）。")
    args = parser.parse_args()

    fetch_chemrxiv_metadata(
        days=args.days,
        output_file=args.output,
        ignore_seen=bool(args.ignore_seen),
        config_file=args.config,
        mailto=args.mailto,
        max_pages=args.max_pages,
    )
