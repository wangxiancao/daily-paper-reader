from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]


def test_daily_service_runs_current_pipeline_with_report_directory():
    text = (ROOT / "scripts/systemd/dpr-daily.service").read_text(encoding="utf-8")

    assert "WorkingDirectory=/root/soft/gitlab_repository/daily-paper-reader" in text
    assert "Environment=PYTHONPATH=src" in text
    assert "Environment=REPORT_DIR=report" in text
    assert "src/main.py" in text
    assert "论文阅读页写入 docs/<日期>/" in text
    assert "report/<日期>/README.md" in text


def test_daily_timer_remains_enabled_for_0830_cst_schedule():
    text = (ROOT / "scripts/systemd/dpr-daily.timer").read_text(encoding="utf-8")

    assert "OnCalendar=*-*-* 08:30:00" in text
    assert "Persistent=true" in text
    assert "Unit=dpr-daily.service" in text
