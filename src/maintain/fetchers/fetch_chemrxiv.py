#!/usr/bin/env python

from __future__ import annotations

import argparse
import bz2
import json
import os
import re
import sys
import time
from datetime import datetime, timedelta, timezone
from typing import Any, Dict, List

import requests
from bs4 import BeautifulSoup

SRC_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
if SRC_DIR not in sys.path:
    sys.path.insert(0, SRC_DIR)

try:
    from source_config import load_config_with_source_migration
except Exception:  # pragma: no cover
    from src.source_config import load_config_with_source_migration


SCRIPT_DIR = os.path.dirname(__file__)
ROOT_DIR = os.path.abspath(os.path.join(SCRIPT_DIR, "..", "..", ".."))
CONFIG_FILE = os.path.join(ROOT_DIR, "config.yaml")
CRAWL_STATE_FILE = os.path.join(ROOT_DIR, "archive", "chemrxiv_crawl_state.json")
SEEN_IDS_FILE = os.path.join(ROOT_DIR, "archive", "chemrxiv_seen.json")
DATE_TOKEN_RE = re.compile(r"^\d{8}$")
RANGE_TOKEN_RE = re.compile(r"^\d{8}-\d{8}$")
CHEMRXIV_DASHBOARD_DATA_URL = (
    "https://raw.githubusercontent.com/chemrxiv-dashboard/"
    "chemrxiv-dashboard.github.io/master/data/allchemrxiv_data.json.bz2"
)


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


def _strip_html(value: Any) -> str:
    text = _norm(value)
    if not text:
        return ""
    if "<" not in text and ">" not in text:
        return text
    return BeautifulSoup(text, "html.parser").get_text(" ", strip=True)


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


def _parse_iso_datetime(value: Any) -> datetime | None:
    text = _norm(value)
    if not text:
        return None
    for candidate in (text.replace("Z", "+00:00"), text):
        try:
            dt = datetime.fromisoformat(candidate)
        except Exception:
            continue
        if dt.tzinfo is None:
            dt = dt.replace(tzinfo=timezone.utc)
        return dt.astimezone(timezone.utc)
    return None


def parse_authors(raw_authors: Any) -> List[str]:
    if not isinstance(raw_authors, list):
        return []
    out: List[str] = []
    seen = set()
    for item in raw_authors:
        if not isinstance(item, dict):
            continue
        name = " ".join(
            part for part in (_norm(item.get("firstName")), _norm(item.get("lastName"))) if part
        ).strip()
        if not name or name in seen:
            continue
        seen.add(name)
        out.append(name)
    return out


def parse_categories(raw_categories: Any, raw_subject: Any) -> List[str]:
    out: List[str] = []
    seen = set()
    if isinstance(raw_categories, list):
        for item in raw_categories:
            if isinstance(item, dict):
                name = _norm(item.get("name"))
            else:
                name = _norm(item)
            if not name or name in seen:
                continue
            seen.add(name)
            out.append(name)
    subject = _norm(raw_subject)
    if subject and subject not in seen:
        out.append(subject)
    return out


def _strip_version_from_doi(doi: str) -> str:
    return re.sub(r"\.v\d+$", "", _norm(doi), flags=re.IGNORECASE)


def normalize_chemrxiv_record(raw: Dict[str, Any]) -> Dict[str, Any] | None:
    if not isinstance(raw, dict):
        return None
    item_id = _norm(raw.get("id"))
    doi = _norm(raw.get("doi"))
    if not item_id or not doi:
        return None
    title = _norm(raw.get("title"))
    if not title:
        return None
    categories = parse_categories(raw.get("categories"), raw.get("subject"))
    published_dt = _parse_iso_datetime(raw.get("publishedDate")) or _parse_iso_datetime(raw.get("approvedDate"))
    published = published_dt.isoformat() if published_dt else None
    version = _norm(raw.get("version"))
    article_url = f"https://chemrxiv.org/engage/chemrxiv/article-details/{item_id}"
    asset = raw.get("asset") if isinstance(raw.get("asset"), dict) else {}
    original_asset = asset.get("original") if isinstance(asset.get("original"), dict) else {}
    pdf_url = _norm(original_asset.get("url"))
    return {
        "id": f"chemrxiv-{item_id}",
        "source": "chemrxiv",
        "source_paper_id": item_id,
        "doi": doi,
        "version": version or None,
        "title": title,
        "abstract": _strip_html(raw.get("abstract")),
        "authors": parse_authors(raw.get("authors")),
        "primary_category": categories[0] if categories else (_norm(raw.get("subject")) or None),
        "categories": categories,
        "published": published,
        "updated_at": datetime.now(timezone.utc).isoformat(),
        "link": article_url,
        "pdf_url": pdf_url or None,
        "abs_url": article_url,
        "chemrxiv_status": _norm(raw.get("status")),
        "is_latest_version": bool(raw.get("isLatestVersion", False)),
        "base_doi": _strip_version_from_doi(doi),
    }


# ChemRxiv 论文 DOI 前缀（Cambridge Open Engage 平台的 ChemRxiv 论文 DOI 都以此开头）。
# chemrxiv-dashboard 数据镜像已停止更新（数据停留在 2019-2021），Open Engage API 被 Cloudflare
# 严格保护（服务器直连 403）。改用 CrossRef 按 DOI 前缀 10.26434 查询——无 Cloudflare、实时数据。
CHEMRXIV_DOI_PREFIX = "10.26434"
CROSSREF_API_BASE = "https://api.crossref.org/works"


def _crossref_to_chemrxiv_raw(item: Dict[str, Any]) -> Dict[str, Any] | None:
    """把 CrossRef item 转成 normalize_chemrxiv_record 期望的 chemrxiv 格式 dict。"""
    doi = _norm(item.get("DOI"))
    if not doi:
        return None
    # item_id：从 DOI 提取 chemrxiv 内部 id（如 10.26434/chemrxiv.15002696/v1 → 15002696）
    m = re.search(r"chemrxiv\.([A-Za-z0-9]+)", doi, flags=re.IGNORECASE)
    item_id = m.group(1) if m else doi
    title_list = item.get("title") or []
    title = _norm(title_list[0]) if title_list else ""
    if not title:
        return None
    # publishedDate：CrossRef date-parts [Y,M,D,...] → ISO 字符串
    pub = item.get("published") or item.get("published-online") or item.get("published-print") or {}
    parts = (pub.get("date-parts") or [[None]])[0]
    published_date = None
    if parts and parts[0]:
        try:
            y = int(parts[0])
            mo = int(parts[1]) if len(parts) > 1 and parts[1] else 1
            d = int(parts[2]) if len(parts) > 2 and parts[2] else 1
            published_date = f"{y:04d}-{mo:02d}-{d:02d}T00:00:00.000Z"
        except Exception:
            published_date = None
    # authors：CrossRef {given,family} → chemrxiv {firstName,lastName}
    authors = []
    for a in (item.get("author") or []):
        if isinstance(a, dict):
            authors.append({"firstName": _norm(a.get("given")), "lastName": _norm(a.get("family"))})
    # version：从 DOI 的 /vN 提取
    vm = re.search(r"/v(\d+)$", doi, flags=re.IGNORECASE)
    version = vm.group(1) if vm else None
    subjects = item.get("subject") or []
    return {
        "id": item_id,
        "doi": doi,
        "title": title,
        "abstract": _norm(item.get("abstract")) or "",
        "authors": authors,
        "publishedDate": published_date,
        "approvedDate": published_date,
        "subject": _norm(subjects[0]) if subjects else None,
        "categories": subjects,  # list of str，parse_categories 能处理
        "version": version,
    }


def fetch_chemrxiv_dataset(
    *,
    start_date: datetime | None = None,
    end_date: datetime | None = None,
    timeout: int = 60,
    retries: int = 4,
) -> Dict[str, Dict[str, Any]]:
    """从 CrossRef 按 ChemRxiv DOI 前缀 10.26434 抓取。

    返回 {item_id: chemrxiv格式dict}，与原镜像格式兼容，供 normalize_chemrxiv_record 处理。
    支持 start_date/end_date 时间窗口过滤（按 published 日期）。
    """
    mailto = _norm(os.environ.get("CROSSREF_MAILTO"))
    filter_parts = [f"prefix:{CHEMRXIV_DOI_PREFIX}"]
    if start_date:
        filter_parts.append(f"from-pub-date:{start_date.date().isoformat()}")
    if end_date:
        filter_parts.append(f"until-pub-date:{end_date.date().isoformat()}")
    base_params: Dict[str, str] = {
        "filter": ",".join(filter_parts),
        "select": "DOI,title,abstract,author,published,published-online,published-print,type,subject,link",
        "rows": "200",
    }
    if mailto:
        base_params["mailto"] = mailto

    dataset: Dict[str, Dict[str, Any]] = {}
    cursor = "*"
    page = 0
    while cursor:
        params = dict(base_params)
        params["cursor"] = cursor
        resp = None
        for attempt in range(1, max(int(retries), 1) + 1):
            try:
                resp = requests.get(CROSSREF_API_BASE, params=params, timeout=max(int(timeout), 1))
                if resp.status_code in (429, 502, 503, 504):
                    wait = float(attempt)
                    log(f"[ChemRxiv] CrossRef HTTP {resp.status_code} (attempt {attempt}/{retries}), retry in {wait:.1f}s")
                    time.sleep(wait)
                    resp = None
                    continue
                resp.raise_for_status()
                break
            except Exception as exc:
                resp = None
                if attempt >= max(int(retries), 1):
                    log(f"[ChemRxiv] CrossRef 请求失败（已重试 {attempt} 次）：{exc}")
                    break
                time.sleep(float(attempt))
        if resp is None:
            break
        data = resp.json() if resp.text else {}
        message = data.get("message") or {}
        items = message.get("items") or []
        if not items:
            break
        for raw in items:
            converted = _crossref_to_chemrxiv_raw(raw)
            if not converted:
                continue
            cid = _norm(converted.get("id"))
            if cid and cid not in dataset:
                dataset[cid] = converted
        page += 1
        if page % 5 == 0:
            log(f"[ChemRxiv] CrossRef 分页 {page}，累计 {len(dataset)} 篇")
        cursor = _norm(message.get("next-cursor"))
        time.sleep(1.0)  # polite pool throttle
    log(f"[ChemRxiv] CrossRef 抓取完成：{len(dataset)} 篇（prefix={CHEMRXIV_DOI_PREFIX}）")
    return dataset


def fetch_chemrxiv_metadata(
    *,
    days: int | None = None,
    output_file: str | None = None,
    ignore_seen: bool = False,
) -> None:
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

    group_start("Step 1 - fetch ChemRxiv")
    log(
        "🌍 [ChemRxiv Ingest] Window: "
        f"{start_date.strftime('%Y%m%d%H%M')} TO {end_date.strftime('%Y%m%d%H%M')} "
        f"({source_desc})"
    )
    dataset = fetch_chemrxiv_dataset(start_date=start_date, end_date=end_date)

    unique_papers: Dict[str, Dict[str, Any]] = {}
    max_published_new: datetime | None = None
    for raw in dataset.values():
        normalized = normalize_chemrxiv_record(raw)
        if not normalized:
            continue
        published_dt = _parse_iso_datetime(normalized.get("published"))
        if not published_dt:
            continue
        if published_dt < start_date or published_dt >= end_date:
            continue
        pid = _norm(normalized.get("id"))
        if not pid or pid in seen_ids:
            continue
        seen_ids.add(pid)
        if pid not in unique_papers:
            unique_papers[pid] = normalized
        if max_published_new is None or published_dt > max_published_new:
            max_published_new = published_dt

    total_count = len(unique_papers)
    log(f"✅ All Done. Total unique ChemRxiv papers fetched: {total_count}")

    if total_count > 0:
        if not output_file:
            run_token = get_run_date_token(end_date)
            archive_dir = os.path.join(ROOT_DIR, "archive", run_token)
            raw_dir = os.path.join(archive_dir, "raw")
            output_file = os.path.join(raw_dir, f"chemrxiv_papers_{run_token}.json")
        os.makedirs(os.path.dirname(output_file) if os.path.dirname(output_file) else ".", exist_ok=True)
        with open(output_file, "w", encoding="utf-8") as f:
            json.dump(list(unique_papers.values()), f, ensure_ascii=False, indent=2)
        log(f"💾 File saved to: {output_file}")
    else:
        log("⚠️ No ChemRxiv papers found. Check your date range or upstream dataset.")

    if max_published_new:
        save_seen_state(seen_ids, max_published_new)
    else:
        save_seen_state(seen_ids, latest_published_at)
    save_last_crawl_at(end_date)
    group_end()


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="抓取 ChemRxiv 论文元数据（基于公开 dashboard 数据镜像）。")
    parser.add_argument("--days", type=int, default=None, help="抓取窗口天数。")
    parser.add_argument("--output", type=str, default=None, help="输出 JSON 文件路径。")
    parser.add_argument("--ignore-seen", action="store_true", help="忽略已见状态，严格按 days_window 回溯。")
    args = parser.parse_args()

    fetch_chemrxiv_metadata(
        days=args.days,
        output_file=args.output,
        ignore_seen=bool(args.ignore_seen),
    )
