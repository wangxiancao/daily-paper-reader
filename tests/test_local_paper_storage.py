import importlib.util
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
SPEC = importlib.util.spec_from_file_location(
    "local_debug_server_storage_test",
    ROOT / "src" / "local_debug_server.py",
)
MODULE = importlib.util.module_from_spec(SPEC)
assert SPEC and SPEC.loader
SPEC.loader.exec_module(MODULE)


def test_daily_paper_text_is_saved_under_report(tmp_path):
    target, relative = MODULE.resolve_paper_text_path(
        "202607/30/paper-a",
        root_dir=tmp_path,
    )

    assert target == tmp_path / "report" / "202607" / "30" / "paper-a.txt"
    assert relative == "report/202607/30/paper-a.txt"


def test_range_paper_text_is_saved_under_report(tmp_path):
    target, relative = MODULE.resolve_paper_text_path(
        "20260701-20260730/paper-a",
        root_dir=tmp_path,
    )

    assert target == tmp_path / "report" / "20260701-20260730" / "paper-a.txt"
    assert relative == "report/20260701-20260730/paper-a.txt"


def test_conference_paper_text_stays_under_docs(tmp_path):
    target, relative = MODULE.resolve_paper_text_path(
        "conference/iclr-2026/paper-a",
        root_dir=tmp_path,
    )

    assert target == tmp_path / "docs" / "conference" / "iclr-2026" / "paper-a.txt"
    assert relative == "docs/conference/iclr-2026/paper-a.txt"
