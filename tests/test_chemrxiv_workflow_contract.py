import os
import pathlib

import yaml


ROOT = pathlib.Path(__file__).resolve().parents[1]


def test_chemrxiv_workflow_uses_personal_supabase_without_upstream_whitelist():
    wf_path = ROOT / ".github" / "workflows" / "maintain-chemrxiv.yml"
    text = wf_path.read_text(encoding="utf-8")
    data = yaml.safe_load(text)
    on_block = data.get("on") or data.get(True) or {}

    assert "schedule" not in on_block, "定时触发已迁移至外部 cron 调用 workflow_dispatch"
    assert "workflow_dispatch" in on_block
    assert "github.repository ==" not in text, "Fork 不应再被上游仓库白名单拦截"
    assert "lyucdwgefyfbmaiopjbk" not in text, "不应再硬编码上游公共 Supabase 地址"
    assert "secrets.DPR_OPENALEX_SUPABASE_SERVICE_KEY" in text
    assert "secrets.DPR_CHEMRXIV_SUPABASE_SERVICE_KEY" in text
    assert "archive/chemrxiv_seen.json" in text
    assert "check_cloud_models.py --require-lightweight" in text
    assert 'SUPABASE_PAPERS_TABLE: chemrxiv_papers' in text


def test_daily_workflows_use_external_cron_dispatch_without_native_schedule():
    scheduled_workflows = (
        "daily-paper-reader.yml",
        "maintain-openalex.yml",
        "maintain-chemrxiv.yml",
    )
    upstream_only_workflows = (
        "maintain-supabase.yml",
        "maintain-biorxiv.yml",
        "maintain-medrxiv.yml",
    )
    for name in scheduled_workflows + upstream_only_workflows:
        data = yaml.safe_load((ROOT / ".github" / "workflows" / name).read_text(encoding="utf-8"))
        on_block = data.get("on") or data.get(True) or {}
        assert "schedule" not in on_block, f"{name} 不应保留 GitHub 原生 schedule，避免与外部调度重复触发"
        assert "workflow_dispatch" in on_block, name

    scheduler_dir = ROOT / "scripts" / "external_scheduler"
    cron_template = (scheduler_dir / "dpr-daily.cron").read_text(encoding="utf-8")
    for name in scheduled_workflows:
        assert name in cron_template, f"外部定时模板缺少 {name}"
    for name in upstream_only_workflows:
        assert name not in cron_template, f"{name} 含上游白名单，个人 Fork 不执行，不应配置定时"

    cron_lines = [
        line.split()
        for line in cron_template.splitlines()
        if line.strip() and not line.startswith("#") and "__DPR_DISPATCH__" in line
    ]
    assert [(parts[0], parts[1], parts[6]) for parts in cron_lines] == [
        ("15", "3", "daily-paper-reader.yml"),
        ("30", "3", "maintain-openalex.yml"),
        ("45", "3", "maintain-chemrxiv.yml"),
    ]

    for script in ("dispatch_workflow.sh", "install_cron.sh", "uninstall_cron.sh"):
        path = scheduler_dir / script
        assert path.exists() and os.access(path, os.X_OK), f"缺少可执行脚本: {script}"


def test_chemrxiv_fetcher_uses_crossref_not_stale_dashboard_mirror():
    fetcher = (ROOT / "src" / "maintain" / "fetchers" / "fetch_chemrxiv.py").read_text(encoding="utf-8")
    assert "api.crossref.org/prefixes/10.26434/works" in fetcher
    assert "chemrxiv-dashboard" not in fetcher
    assert "allchemrxiv_data.json.bz2" not in fetcher
    assert "next-cursor" in fetcher


def test_chemrxiv_setup_sql_enforces_rls_and_readonly_anon_access():
    sql = (ROOT / "sql" / "setup_chemrxiv_papers.sql").read_text(encoding="utf-8").lower()
    assert "create table if not exists public.chemrxiv_papers" in sql
    assert "embedding vector(384)" in sql
    assert "using hnsw (embedding vector_cosine_ops)" in sql
    assert "create or replace function public.match_chemrxiv_papers_exact" in sql
    assert "create or replace function public.match_chemrxiv_papers_bm25" in sql
    assert "alter table public.chemrxiv_papers enable row level security" in sql
    assert "revoke insert, update, delete" in sql
    assert "grant select on table public.chemrxiv_papers to anon, authenticated" in sql
    assert "grant insert" not in sql


def test_repo_config_routes_chemrxiv_to_personal_supabase():
    cfg = yaml.safe_load((ROOT / "config.yaml").read_text(encoding="utf-8"))
    chemrxiv = (cfg.get("source_backends") or {}).get("chemrxiv") or {}
    openalex = (cfg.get("source_backends") or {}).get("openalex") or {}

    assert chemrxiv.get("enabled") is True
    assert chemrxiv.get("papers_table") == "chemrxiv_papers"
    assert chemrxiv.get("vector_rpc_exact") == "match_chemrxiv_papers_exact"
    assert chemrxiv.get("bm25_rpc") == "match_chemrxiv_papers_bm25"
    assert chemrxiv.get("url") == openalex.get("url")
    assert chemrxiv.get("anon_key") == openalex.get("anon_key")
    assert "lyucdwgefyfbmaiopjbk" not in str(chemrxiv.get("url"))


def test_chemrxiv_wizard_and_local_runner_are_wired():
    wizard = ROOT / "scripts" / "setup_chemrxiv_supabase.sh"
    assert wizard.exists()
    assert os.access(wizard, os.X_OK)
    text = wizard.read_text(encoding="utf-8")
    assert "TOTAL_STAGES=4" in text
    assert "DPR_OPENALEX_SUPABASE_SERVICE_KEY" in text
    assert "sql/setup_chemrxiv_papers.sql" in text

    runner = (ROOT / "app" / "workflows.runner.js").read_text(encoding="utf-8")
    assert "maintain-chemrxiv.yml" in runner

    local_server = (ROOT / "src" / "local_debug_server.py").read_text(encoding="utf-8")
    assert "maintain-chemrxiv.yml" in local_server
    assert "src/maintain/chemrxiv.py" in local_server
