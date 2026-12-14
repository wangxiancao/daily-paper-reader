#!/usr/bin/env python

from __future__ import annotations

import argparse
import os
import sys

from common import TODAY_STR, cleanup_backend, default_raw_path, ensure_parent_dir, run_step


def main() -> None:
    parser = argparse.ArgumentParser(description="维护入口：OpenAlex 期刊源抓取 + 个人 Supabase 同步。")
    parser.add_argument("--fetch-days", type=int, default=9)
    parser.add_argument("--run-date", type=str, default=TODAY_STR)
    parser.add_argument("--retention-days", type=int, default=365)
    parser.add_argument("--raw-input", type=str, default="")
    parser.add_argument("--issns", type=str, default="")
    parser.add_argument("--mailto", type=str, default="")
    parser.add_argument("--max-pages", type=int, default=25)
    parser.add_argument("--skip-cleanup", action="store_true")
    parser.add_argument("--skip-fetch", action="store_true")
    parser.add_argument("--force-full-window", action="store_true")
    parser.add_argument("--local-maintain", action="store_true")
    parser.add_argument("--no-embeddings", action="store_true")
    parser.add_argument("--embed-model", type=str, default="")
    args = parser.parse_args()

    run_date = str(args.run_date or TODAY_STR).strip() or TODAY_STR
    os.environ["DPR_RUN_DATE"] = run_date

    # 本地运行时兼容 .env 中的 DPR_OPENALEX_* 变量名（GitHub Actions 中已显式映射为 SUPABASE_*）。
    if not str(os.getenv("SUPABASE_SERVICE_KEY") or "").strip():
        fallback_service_key = str(os.getenv("DPR_OPENALEX_SUPABASE_SERVICE_KEY") or "").strip()
        if fallback_service_key:
            os.environ["SUPABASE_SERVICE_KEY"] = fallback_service_key
    if not str(os.getenv("SUPABASE_URL") or "").strip():
        fallback_url = str(os.getenv("DPR_OPENALEX_SUPABASE_URL") or "").strip()
        if fallback_url:
            os.environ["SUPABASE_URL"] = fallback_url

    raw_path = str(args.raw_input or "").strip() or default_raw_path("openalex_papers", run_date)
    if not os.path.isabs(raw_path):
        raw_path = os.path.abspath(raw_path)
    ensure_parent_dir(raw_path)

    init_cmd = [
        sys.executable,
        os.path.join(os.path.dirname(__file__), "init_openalex.py"),
        "--days",
        str(max(int(args.fetch_days or 1), 1)),
        "--date",
        run_date,
        "--raw-input",
        raw_path,
        "--max-pages",
        str(max(int(args.max_pages or 1), 1)),
    ]
    if args.skip_fetch:
        init_cmd.append("--skip-fetch")
    if args.force_full_window:
        init_cmd.append("--ignore-seen")
    if args.local_maintain:
        init_cmd.append("--local-maintain")
    if args.no_embeddings:
        init_cmd.append("--no-embeddings")
    if str(args.issns or "").strip():
        init_cmd += ["--issns", str(args.issns).strip()]
    if str(args.mailto or "").strip():
        init_cmd += ["--mailto", str(args.mailto).strip()]
    if str(args.embed_model or "").strip():
        init_cmd += ["--embed-model", str(args.embed_model).strip()]
    run_step("Maintain OpenAlex", init_cmd)

    # 清理必须在同步成功之后执行；个人库默认保留 365 天（可用 --skip-cleanup 关闭）。
    cleanup_backend(backend_key="openalex", retention_days=args.retention_days, skip_cleanup=args.skip_cleanup)


if __name__ == "__main__":
    main()
