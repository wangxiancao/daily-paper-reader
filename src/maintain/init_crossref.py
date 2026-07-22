#!/usr/bin/env python

from __future__ import annotations

import argparse
import json
import os
import sys
from datetime import datetime, timedelta, timezone

try:
    import torch
except ModuleNotFoundError:
    torch = None

# Add src/maintain/ and src/ to sys.path temporarily so imports from common,
# siblings, and source_config resolve.  Removed after the module-level imports
# to avoid cross-test pollution.
_SCRIPT_DIR = os.path.dirname(__file__)
_SRC_DIR = os.path.dirname(_SCRIPT_DIR)  # src/
if _SCRIPT_DIR not in sys.path:
    sys.path.insert(0, _SCRIPT_DIR)
if _SRC_DIR not in sys.path:
    sys.path.insert(0, _SRC_DIR)

from common import ROOT_DIR, TODAY_STR, count_raw_rows, ensure_parent_dir, log, run_step
from cross_source_dedup import fetch_existing_keys, filter_duplicates
from unpaywall_enrich import enrich_rows

try:
    sys.path.remove(_SCRIPT_DIR)
except ValueError:
    pass
try:
    sys.path.remove(_SRC_DIR)
except ValueError:
    pass


LONG_RANGE_DAYS_THRESHOLD = 7
DEFAULT_EMBED_BATCH_SIZE = 8
DEFAULT_EMBED_CHUNK_SIZE = 512
LOCAL_MAINTAIN_EMBED_BATCH_SIZE = 64
LOCAL_MAINTAIN_EMBED_CHUNK_SIZE = 1024
CONFIG_FILE = os.path.join(ROOT_DIR, "config.yaml")


def build_run_date_token(days: int) -> str:
    safe_days = max(int(days), 1)
    end_date = datetime.now(timezone.utc).date()
    start_date = end_date - timedelta(days=safe_days - 1)
    return f"{start_date:%Y%m%d}-{end_date:%Y%m%d}"


def resolve_date_token(date_arg: str, days: int) -> str:
    manual = str(date_arg or "").strip()
    if manual:
        return manual
    if int(days or 1) > LONG_RANGE_DAYS_THRESHOLD:
        return build_run_date_token(days)
    return TODAY_STR


def main() -> None:
    parser = argparse.ArgumentParser(
        description="抓取 Crossref 论文并同步到 Supabase（含 Unpaywall 补全 + 跨源去重）。"
    )
    parser.add_argument("--days", type=int, default=30)
    parser.add_argument("--chunk-days", type=int, default=7)
    parser.add_argument("--date", type=str, default="")
    parser.add_argument("--raw-input", type=str, default="")
    parser.add_argument("--skip-fetch", action="store_true")
    parser.add_argument("--ignore-seen", action="store_true", default=False)
    parser.add_argument("--use-seen", dest="ignore_seen", action="store_false")
    parser.add_argument("--embed-model", type=str, default="")
    parser.add_argument("--embed-device", type=str, default="")
    parser.add_argument("--embed-devices", type=str, default="")
    parser.add_argument("--embed-batch-size", type=int, default=DEFAULT_EMBED_BATCH_SIZE)
    parser.add_argument("--embed-chunk-size", type=int, default=DEFAULT_EMBED_CHUNK_SIZE)
    parser.add_argument("--embed-max-length", type=int, default=0)
    parser.add_argument("--embed-local-only", action="store_true")
    parser.add_argument("--local-maintain", action="store_true")
    parser.add_argument("--reserve-upload-cpus", type=int, default=2)
    parser.add_argument("--upload-workers", type=int, default=2)
    parser.add_argument("--max-pending-upload-chunks", type=int, default=2)
    parser.add_argument("--schema", type=str, default=os.getenv("SUPABASE_SCHEMA", "public"))
    parser.add_argument("--upsert-batch-size", type=int, default=200)
    parser.add_argument("--upsert-timeout", type=int, default=120)
    parser.add_argument("--upsert-retries", type=int, default=5)
    parser.add_argument("--upsert-retry-wait", type=float, default=2.0)
    parser.add_argument("--no-embeddings", action="store_true")
    args = parser.parse_args()

    python = sys.executable
    project_root = os.path.abspath(os.path.join(_SCRIPT_DIR, "..", ".."))

    # Set DPR_RUN_DATE FIRST — before any subprocess/import that reads it
    date_str = resolve_date_token(args.date, int(args.days or 1))
    os.environ["DPR_RUN_DATE"] = date_str
    log(f"DPR_RUN_DATE={date_str}")

    # Embedding device detection (copied from init_biorxiv.py pattern)
    if args.local_maintain and args.embed_batch_size == DEFAULT_EMBED_BATCH_SIZE:
        args.embed_batch_size = LOCAL_MAINTAIN_EMBED_BATCH_SIZE
    if args.local_maintain and args.embed_chunk_size == DEFAULT_EMBED_CHUNK_SIZE:
        args.embed_chunk_size = LOCAL_MAINTAIN_EMBED_CHUNK_SIZE
    if args.local_maintain:
        args.embed_local_only = True
    if not str(args.embed_device or "").strip() and not str(args.embed_devices or "").strip():
        cuda_mod = getattr(torch, "cuda", None)
        if args.local_maintain and cuda_mod is not None and cuda_mod.is_available() and int(cuda_mod.device_count() or 0) > 0:
            args.embed_devices = ",".join(f"cuda:{idx}" for idx in range(int(cuda_mod.device_count() or 0)))
        else:
            args.embed_device = "cpu"

    # Resolve raw path
    raw_path = str(args.raw_input or "").strip()
    if raw_path:
        if not os.path.isabs(raw_path):
            raw_path = os.path.abspath(os.path.join(project_root, raw_path))
    else:
        raw_path = os.path.join(project_root, "archive", date_str, "raw", f"crossref_papers_{date_str}.json")

    # ── Step 1: Fetch ────────────────────────────────────────────────────
    if not args.skip_fetch:
        ensure_parent_dir(raw_path)
        fetch_cmd = [
            python,
            os.path.join(_SCRIPT_DIR, "fetchers", "fetch_crossref.py"),
            "--days",
            str(max(int(args.days or 1), 1)),
            "--chunk-days",
            str(max(int(args.chunk_days or 1), 1)),
            "--output",
            raw_path,
        ]
        if args.ignore_seen:
            fetch_cmd.append("--ignore-seen")
        run_step("Step 1 - fetch Crossref", fetch_cmd)
    else:
        log(f"Step 1 skipped, using existing raw file: {raw_path}")

    # Load raw rows
    if not os.path.exists(raw_path):
        raise FileNotFoundError(f"Raw file not found: {raw_path}")
    with open(raw_path, "r", encoding="utf-8") as f:
        rows = json.load(f)
    if not isinstance(rows, list):
        raise RuntimeError(f"raw json must be list: {raw_path}")

    if not rows:
        log("No rows to process — skipping enrichment/dedup/sync")
        return

    # ── Step 2: Unpaywall enrichment ─────────────────────────────────────
    unpaywall_email = os.getenv("UNPAYWALL_EMAIL", "").strip()
    if not unpaywall_email:
        log("UNPAYWALL_EMAIL not set — skipping Unpaywall enrichment")
    enriched = enrich_rows(rows, email=unpaywall_email, enabled=bool(unpaywall_email))
    log(f"Enrichment complete: {len(enriched)} rows")

    with open(raw_path, "w", encoding="utf-8") as f:
        json.dump(enriched, f, ensure_ascii=False)
    log(f"Enriched rows saved to {raw_path}")

    # ── Step 3: Cross-source dedup ───────────────────────────────────────
    # Lazy import for source_config (avoids polluting sys.modules at
    # module-load time, which can interfere with other tests).
    try:
        from source_config import load_config_with_source_migration, resolve_source_backends  # type: ignore[import-untyped]
    except ImportError:
        from src.source_config import load_config_with_source_migration, resolve_source_backends  # type: ignore[import-untyped]

    config = load_config_with_source_migration(CONFIG_FILE)
    backends = resolve_source_backends(config)
    backend_keys = [
        k for k, v in backends.items()
        if v.get("url") and v.get("enabled", True)
    ]
    existing_keys = fetch_existing_keys(backend_keys, config)
    keep, skip = filter_duplicates(enriched, existing_keys)
    log(f"Dedup: {len(keep)} keep, {len(skip)} skip")

    if not keep:
        log("No rows left after dedup — skipping sync")
        return

    with open(raw_path, "w", encoding="utf-8") as f:
        json.dump(keep, f, ensure_ascii=False)
    log(f"Saved {len(keep)} deduped rows to {raw_path}")

    # ── Step 4: Sync to Supabase ─────────────────────────────────────────
    sync_cmd = [
        python,
        os.path.join(_SCRIPT_DIR, "sync.py"),
        "--backend-key",
        "crossref",
        "--date",
        date_str,
        "--schema",
        str(args.schema),
        "--embed-batch-size",
        str(max(int(args.embed_batch_size or 1), 1)),
        "--embed-chunk-size",
        str(max(int(args.embed_chunk_size or 1), 1)),
        "--embed-max-length",
        str(int(args.embed_max_length or 0)),
        "--reserve-upload-cpus",
        str(max(int(args.reserve_upload_cpus or 0), 0)),
        "--upload-workers",
        str(max(int(args.upload_workers or 1), 1)),
        "--max-pending-upload-chunks",
        str(max(int(args.max_pending_upload_chunks or 1), 1)),
        "--upsert-batch-size",
        str(max(int(args.upsert_batch_size or 1), 1)),
        "--upsert-timeout",
        str(max(int(args.upsert_timeout or 1), 1)),
        "--upsert-retries",
        str(max(int(args.upsert_retries or 0), 0)),
        "--upsert-retry-wait",
        str(max(float(args.upsert_retry_wait or 0.0), 0.0)),
        "--raw-input",
        raw_path,
    ]
    if args.local_maintain:
        sync_cmd.append("--local-maintain-mode")
    if args.embed_model:
        sync_cmd += ["--embed-model", str(args.embed_model)]
    if args.embed_devices:
        sync_cmd += ["--embed-devices", str(args.embed_devices)]
    else:
        sync_cmd += ["--embed-device", str(args.embed_device or "cpu")]
    if args.embed_local_only and not args.local_maintain:
        sync_cmd.append("--embed-local-only")
    if args.no_embeddings:
        sync_cmd.append("--no-embeddings")
    run_step("Step 4 - sync Crossref to Supabase", sync_cmd)


if __name__ == "__main__":
    main()
