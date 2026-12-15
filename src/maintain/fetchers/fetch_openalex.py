#!/usr/bin/env python

from __future__ import annotations

import argparse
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
    from source_config import load_config_with_source_migration
except Exception:  # pragma: no cover
    from src.source_config import load_config_with_source_migration

try:
    import yaml  # type: ignore
except Exception:  # pragma: no cover
    yaml = None


ROOT_DIR = os.path.abspath(os.path.join(SRC_DIR, ".."))
DEFAULT_CONFIG_FILE = os.path.join(ROOT_DIR, "config.yaml")
SEEN_IDS_FILE = os.path.join(ROOT_DIR, "archive", "openalex_seen.json")
OPENALEX_WORKS_URL = "https://api.openalex.org/works"
USER_AGENT = "daily-paper-reader-openalex/1.0"
MAX_SEEN_IDS = 50000
DEFAULT_MAX_PAGES = 25
DEFAULT_PER_PAGE = 100
DATE_RE = re.compile(r"^\d{4}-\d{2}-\d{2}$")
WORK_SELECT_FIELDS = (
    "id,doi,title,publication_date,publication_date_precision,"
    "abstract_inverted_index,authorships,primary_location,"
    "best_oa_location,primary_topic,topics"
)

DEFAULT_JOURNALS: List[Dict[str, Any]] = [
    {"name": "Nature", "issns": ["0028-0836", "1476-4687"]},
    {"name": "Science", "issns": ["0036-8075", "1095-9203"]},
    {"name": "Journal of the American Chemical Society", "issns": ["0002-7863", "1520-5126"]},
    {"name": "Journal of Chemical Theory and Computation", "issns": ["1549-9618", "1549-9626"]},
    {"name": "Journal of Chemical Information and Modeling", "issns": ["1549-9596", "1549-960X"]},
    {"name": "Nature Chemistry", "issns": ["1755-4330", "1755-4349"]},
    {"name": "Nature Communications", "issns": ["2041-1723"]},
    {"name": "Nature Machine Intelligence", "issns": ["2522-5839"]},
    {"name": "Physical Chemistry Chemical Physics", "issns": ["1463-9076", "1463-9084"]},
    {"name": "The Journal of Physical Chemistry Letters", "issns": ["1948-7185"]},
    {"name": "Chemical Science", "issns": ["2041-6520", "2041-6539"]},
]


def log(message: str) -> None:
    ts = datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M:%S")
    print(f"[{ts}] {message}", flush=True)


def group_start(title: str) -> None:
    print(f"::group::{title}", flush=True)


def group_end() -> None:
    print("::endgroup::", flush=True)


def _norm(value: Any) -> str:
    return str(value or "").strip()


def load_openalex_config(config_file: str | None = None) -> Dict[str, Any]:
    path = _norm(config_file) or os.getenv("DPR_CONFIG_FILE") or DEFAULT_CONFIG_FILE
    if not os.path.exists(path):
        return {}
    try:
        if yaml is not None:
            with open(path, "r", encoding="utf-8") as f:
                cfg = yaml.safe_load(f) or {}
        else:
            cfg = load_config_with_source_migration(path, write_back=False)
        section = (cfg or {}).get("openalex") or {}
        return section if isinstance(section, dict) else {}
    except Exception as exc:
        log(f"[WARN] 读取 OpenAlex 配置失败：{exc}")
        return {}


def resolve_journals(config_section: Dict[str, Any], issns_override: str = "") -> List[Dict[str, Any]]:
    raw_journals = config_section.get("journals")
    journals = raw_journals if isinstance(raw_journals, list) and raw_journals else DEFAULT_JOURNALS
    override = [item.strip() for item in _norm(issns_override).split(",") if item.strip()]
    out: List[Dict[str, Any]] = []
    for item in journals:
        if not isinstance(item, dict):
            continue
        name = _norm(item.get("name")) or "Unknown Journal"
        issns = override or [_norm(x) for x in (item.get("issns") or []) if _norm(x)]
        if issns:
            out.append({"name": name, "issns": issns})
    return out


def collect_issns(journals: Iterable[Dict[str, Any]]) -> List[str]:
    seen = set()
    out: List[str] = []
    for journal in journals:
        for issn in journal.get("issns") or []:
            value = _norm(issn)
            if value and value not in seen:
                seen.add(value)
                out.append(value)
    return out


def reconstruct_abstract(inverted_index: Any) -> str:
    """将 OpenAlex 的 abstract_inverted_index 还原为纯文本摘要；缺失时返回空串。"""
    if not isinstance(inverted_index, dict) or not inverted_index:
        return ""
    positions: List[tuple[int, str]] = []
    for word, indexes in inverted_index.items():
        token = _norm(word)
        if not token or not isinstance(indexes, list):
            continue
        for idx in indexes:
            if isinstance(idx, int) and not isinstance(idx, bool) and idx >= 0:
                positions.append((idx, token))
    if not positions:
        return ""
    positions.sort(key=lambda pair: pair[0])
    return " ".join(token for _, token in positions)


def normalize_doi(raw_doi: Any) -> str:
    text = _norm(raw_doi)
    text = re.sub(r"^https?://(dx\.)?doi\.org/", "", text, flags=re.IGNORECASE)
    return text.strip()


def parse_authors(raw_authorships: Any) -> List[str]:
    if not isinstance(raw_authorships, list):
        return []
    out: List[str] = []
    seen = set()
    for item in raw_authorships:
        if not isinstance(item, dict):
            continue
        author = item.get("author") if isinstance(item.get("author"), dict) else {}
        name = _norm(author.get("display_name")) or _norm(item.get("raw_author_name"))
        if not name or name in seen:
            continue
        seen.add(name)
        out.append(name)
    return out


def parse_categories(raw: Dict[str, Any], journal_name: str) -> List[str]:
    out: List[str] = []
    seen = set()

    def _add(value: Any) -> None:
        text = _norm(value)
        if text and text not in seen:
            seen.add(text)
            out.append(text)

    _add(journal_name)
    primary_topic = raw.get("primary_topic") if isinstance(raw.get("primary_topic"), dict) else {}
    _add(primary_topic.get("display_name"))
    for topic in raw.get("topics") or []:
        if isinstance(topic, dict):
            _add(topic.get("display_name"))
    return out


def normalize_openalex_record(raw: Dict[str, Any]) -> Dict[str, Any] | None:
    if not isinstance(raw, dict):
        return None
    openalex_url = _norm(raw.get("id"))
    source_paper_id = openalex_url.rstrip("/").rsplit("/", 1)[-1] if openalex_url else ""
    if not source_paper_id:
        return None
    title = _norm(raw.get("title")) or _norm(raw.get("display_name"))
    if not title:
        return None

    primary_location = raw.get("primary_location") if isinstance(raw.get("primary_location"), dict) else {}
    source_info = primary_location.get("source") if isinstance(primary_location.get("source"), dict) else {}
    journal_name = _norm(source_info.get("display_name"))

    pub_date = _norm(raw.get("publication_date"))
    published = f"{pub_date}T00:00:00+00:00" if DATE_RE.match(pub_date) else None

    doi = normalize_doi(raw.get("doi"))
    link = f"https://doi.org/{doi}" if doi else openalex_url

    best_oa = raw.get("best_oa_location") if isinstance(raw.get("best_oa_location"), dict) else {}
    pdf_url = _norm(best_oa.get("pdf_url")) or _norm(primary_location.get("pdf_url"))

    return {
        "id": f"openalex-{source_paper_id}",
        "source": "openalex",
        "source_paper_id": source_paper_id,
        "doi": doi or None,
        "title": title,
        "abstract": reconstruct_abstract(raw.get("abstract_inverted_index")),
        "authors": parse_authors(raw.get("authorships")),
        "primary_category": journal_name or None,
        "categories": parse_categories(raw, journal_name),
        "published": published,
        "publication_date": pub_date or None,
        "publication_date_precision": _norm(raw.get("publication_date_precision")) or ("day" if published else "unknown"),
        "publication_date_source": "openalex",
        "link": link,
        "pdf_url": pdf_url or None,
        "updated_at": datetime.now(timezone.utc).isoformat(),
    }


def load_seen_state(path: str = SEEN_IDS_FILE) -> tuple[set[str], date | None]:
    if not os.path.exists(path):
        return set(), None
    try:
        with open(path, "r", encoding="utf-8") as f:
            payload = json.load(f) or {}
    except Exception:
        return set(), None
    raw_ids = payload.get("ids") or []
    seen_ids = {str(item).strip() for item in raw_ids if str(item).strip()} if isinstance(raw_ids, list) else set()
    latest_day = None
    raw_latest = _norm(payload.get("latest_published_date"))
    if DATE_RE.match(raw_latest):
        try:
            latest_day = date.fromisoformat(raw_latest)
        except ValueError:
            latest_day = None
    return seen_ids, latest_day


def save_seen_state(seen_ids: set[str], latest_day: date | None, path: str = SEEN_IDS_FILE) -> None:
    os.makedirs(os.path.dirname(path), exist_ok=True)
    trimmed_ids = sorted(seen_ids)[-MAX_SEEN_IDS:]
    payload = {
        "updated_at": datetime.now(timezone.utc).isoformat(),
        "latest_published_date": latest_day.isoformat() if latest_day else "",
        "ids": trimmed_ids,
    }
    with open(path, "w", encoding="utf-8") as f:
        json.dump(payload, f, ensure_ascii=False, indent=2)


def iter_openalex_works(
    *,
    issns: List[str],
    start_day: date,
    end_day: date,
    mailto: str = "",
    api_key: str = "",
    per_page: int = DEFAULT_PER_PAGE,
    max_pages: int = DEFAULT_MAX_PAGES,
    timeout: int = 60,
    retries: int = 4,
) -> Iterable[Dict[str, Any]]:
    if not issns:
        return
    filters = [
        # OpenAlex 同一过滤器内的多值 OR 使用 "|" 分隔；"," 仅用于连接不同过滤条件。
        f"locations.source.issn:{'|'.join(issns)}",
        f"from_publication_date:{start_day.isoformat()}",
        f"to_publication_date:{end_day.isoformat()}",
    ]
    cursor = "*"
    page = 0
    headers = {"User-Agent": USER_AGENT}
    while cursor and page < max(int(max_pages or 1), 1):
        params: Dict[str, Any] = {
            "filter": ",".join(filters),
            "per-page": max(1, min(int(per_page or DEFAULT_PER_PAGE), 200)),
            "cursor": cursor,
            "select": WORK_SELECT_FIELDS,
        }
        if _norm(mailto):
            params["mailto"] = _norm(mailto)
        if _norm(api_key):
            params["api_key"] = _norm(api_key)

        payload: Dict[str, Any] | None = None
        last_error: Exception | None = None
        for attempt in range(1, max(int(retries or 1), 1) + 1):
            try:
                resp = requests.get(OPENALEX_WORKS_URL, params=params, headers=headers, timeout=max(int(timeout or 1), 1))
            except Exception as exc:
                last_error = exc
            else:
                remaining_usd = _norm(resp.headers.get("X-RateLimit-Remaining-USD"))
                if remaining_usd:
                    log(f"[OpenAlex] 今日剩余 API 额度: ${remaining_usd}")
                if 400 <= resp.status_code < 500 and resp.status_code != 429:
                    raise RuntimeError(f"OpenAlex 请求参数错误：HTTP {resp.status_code} {resp.text[:200]}")
                if resp.status_code == 429:
                    reason = ""
                    try:
                        err_body = resp.json()
                        reason = _norm((err_body.get("error") or {}).get("reason") if isinstance(err_body.get("error"), dict) else err_body.get("reason"))
                    except Exception:
                        reason = ""
                    if reason == "daily_budget" or "daily budget" in resp.text.lower():
                        raise RuntimeError(
                            "OpenAlex 今日免费 API 额度已耗尽（daily_budget）。"
                            "无 Key 按 IP 共享 $0.10/天且仅支持单页；请配置免费 OPENALEX_API_KEY "
                            "（https://openalex.org/settings/api-key）获取独立 $1/天额度。"
                        )
                    retry_after = _norm(resp.headers.get("Retry-After"))
                    wait_s = float(retry_after) if retry_after.replace(".", "", 1).isdigit() else min(2.0 * attempt, 15.0)
                    last_error = RuntimeError(f"HTTP 429 rate limited ({reason or 'per-second'}), Retry-After={wait_s}s")
                    if attempt < max(int(retries or 1), 1):
                        log(f"[OpenAlex] 触发限流，{wait_s:.1f}s 后重试 ({attempt}/{retries})")
                        time.sleep(wait_s)
                    continue
                if resp.status_code in (500, 502, 503, 504):
                    last_error = RuntimeError(f"HTTP {resp.status_code} {resp.text[:160]}")
                else:
                    try:
                        resp.raise_for_status()
                        data = resp.json()
                        if not isinstance(data, dict):
                            raise RuntimeError("OpenAlex 返回格式不是 JSON 对象")
                        payload = data
                        break
                    except Exception as exc:
                        last_error = exc
            if attempt >= max(int(retries or 1), 1):
                break
            wait_s = min(2.0 * attempt, 15.0)
            log(f"[OpenAlex] 请求失败，{wait_s:.1f}s 后重试 ({attempt}/{retries}): {last_error}")
            time.sleep(wait_s)
        if payload is None:
            raise RuntimeError(f"OpenAlex 请求失败：{last_error}")

        page += 1
        results = payload.get("results") or []
        log(f"[OpenAlex] 第 {page} 页返回 {len(results)} 条（累计总量 {((payload.get('meta') or {}).get('count'))}）")
        for item in results:
            if isinstance(item, dict):
                yield item

        next_cursor = _norm((payload.get("meta") or {}).get("next_cursor"))
        if not results or not next_cursor or next_cursor == cursor:
            break
        if page >= max(int(max_pages or 1), 1):
            break
        if not _norm(api_key):
            log("[WARN] 未配置 OPENALEX_API_KEY，OpenAlex 匿名调用可能无法翻页超过第 1 页。")
        cursor = next_cursor
        time.sleep(0.15)


def fetch_openalex_metadata(
    *,
    days: int = 9,
    output_file: str | None = None,
    ignore_seen: bool = False,
    config_file: str | None = None,
    issns_override: str = "",
    mailto: str = "",
    api_key: str = "",
    max_pages: int = DEFAULT_MAX_PAGES,
    state_file: str = SEEN_IDS_FILE,
) -> int:
    config_section = load_openalex_config(config_file)
    journals = resolve_journals(config_section, issns_override=issns_override)
    issns = collect_issns(journals)
    if not issns:
        raise RuntimeError("未配置任何 OpenAlex 期刊 ISSN。")
    resolved_mailto = _norm(mailto) or _norm(os.getenv("OPENALEX_MAILTO")) or _norm(config_section.get("mailto"))
    resolved_api_key = _norm(api_key) or _norm(os.getenv("OPENALEX_API_KEY")) or _norm(config_section.get("api_key"))

    safe_days = max(int(days or 1), 1)
    end_date = datetime.now(timezone.utc)
    end_day = end_date.date()
    earliest_day = end_day - timedelta(days=safe_days)

    seen_ids, latest_day = (set(), None) if ignore_seen else load_seen_state(state_file)
    if not ignore_seen and latest_day is not None:
        # 日期粒度只有 YYYY-MM-DD：从 latest_day 当天重新拉取并用 seen_ids 去重，
        # 避免漏掉同一天稍晚才入库的论文。
        start_day = max(latest_day, earliest_day)
        source_desc = f"latest_published_date={latest_day.isoformat()}"
    else:
        start_day = earliest_day
        source_desc = f"days_window={safe_days}"

    group_start("Step 1 - fetch OpenAlex")
    log(
        f"🌍 [OpenAlex Ingest] Window: {start_day.isoformat()} TO {end_day.isoformat()} "
        f"({source_desc}, journals={len(journals)}, issns={len(issns)})"
    )

    unique_papers: Dict[str, Dict[str, Any]] = {}
    max_seen_day = latest_day
    for raw in iter_openalex_works(
        issns=issns,
        start_day=start_day,
        end_day=end_day,
        mailto=resolved_mailto,
        api_key=resolved_api_key,
        max_pages=max_pages,
    ):
        normalized = normalize_openalex_record(raw)
        if not normalized:
            continue
        pub_text = _norm(normalized.get("publication_date"))
        if not DATE_RE.match(pub_text):
            continue
        pub_day = date.fromisoformat(pub_text)
        if pub_day < start_day or pub_day > end_day:
            continue
        if max_seen_day is None or pub_day > max_seen_day:
            max_seen_day = pub_day
        pid = _norm(normalized.get("id"))
        if not pid or pid in seen_ids:
            continue
        seen_ids.add(pid)
        unique_papers[pid] = normalized

    total_count = len(unique_papers)
    log(f"✅ OpenAlex 抓取完成，新增论文 {total_count} 篇。")

    if not output_file:
        run_token = _norm(os.getenv("DPR_RUN_DATE")) or end_date.strftime("%Y%m%d")
        output_file = os.path.join(ROOT_DIR, "archive", run_token, "raw", f"openalex_papers_{run_token}.json")
    os.makedirs(os.path.dirname(output_file) if os.path.dirname(output_file) else ".", exist_ok=True)
    with open(output_file, "w", encoding="utf-8") as f:
        json.dump(list(unique_papers.values()), f, ensure_ascii=False, indent=2)
    log(f"💾 File saved to: {output_file}")

    save_seen_state(seen_ids, max_seen_day, path=state_file)
    group_end()
    return total_count


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="抓取指定期刊的 OpenAlex 论文元数据（标题、摘要、DOI）。")
    parser.add_argument("--days", type=int, default=9, help="首次或强制回溯的窗口天数。")
    parser.add_argument("--output", type=str, default=None, help="输出 JSON 文件路径。")
    parser.add_argument("--ignore-seen", action="store_true", help="忽略已见状态，按 days 全量回溯。")
    parser.add_argument("--config", type=str, default=None, help="config.yaml 路径。")
    parser.add_argument("--issns", type=str, default="", help="可选：逗号分隔的 ISSN 覆盖列表。")
    parser.add_argument("--mailto", type=str, default="", help="可选：OpenAlex polite pool 联系邮箱。")
    parser.add_argument("--api-key", type=str, default="", help="可选：OpenAlex 免费 API Key（默认读 OPENALEX_API_KEY）。")
    parser.add_argument("--max-pages", type=int, default=DEFAULT_MAX_PAGES, help="单次最多翻页数（每页 100 条）。")
    args = parser.parse_args()

    fetch_openalex_metadata(
        days=args.days,
        output_file=args.output,
        ignore_seen=bool(args.ignore_seen),
        config_file=args.config,
        issns_override=args.issns,
        mailto=args.mailto,
        api_key=args.api_key,
        max_pages=args.max_pages,
    )
