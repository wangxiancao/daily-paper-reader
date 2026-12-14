import importlib.util
import json
import os
import pathlib
import sys
import tempfile
import unittest
from unittest.mock import patch


def _load_module(module_name: str, path: pathlib.Path):
    spec = importlib.util.spec_from_file_location(module_name, path)
    mod = importlib.util.module_from_spec(spec)
    assert spec and spec.loader
    spec.loader.exec_module(mod)
    return mod


class InitSupabaseFromOpenAlexTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        root = pathlib.Path(__file__).resolve().parents[1]
        src_dir = root / "src"
        if str(src_dir) not in sys.path:
            sys.path.insert(0, str(src_dir))
        if str(src_dir / "maintain") not in sys.path:
            sys.path.insert(0, str(src_dir / "maintain"))
        cls.init_mod = _load_module(
            "init_openalex_supabase_mod",
            src_dir / "maintain" / "init_openalex.py",
        )
        cls.entry_mod = _load_module(
            "maintain_openalex_mod",
            src_dir / "maintain" / "openalex.py",
        )

    def test_init_syncs_to_openalex_table_and_skips_empty(self):
        with tempfile.TemporaryDirectory() as tmp:
            raw_path = pathlib.Path(tmp) / "raw.json"
            raw_path.write_text(
                json.dumps([{"id": "openalex-W1", "title": "Test", "abstract": ""}]),
                encoding="utf-8",
            )
            calls = []
            argv = [
                "init_openalex.py",
                "--days", "3",
                "--date", "20261214",
                "--raw-input", str(raw_path),
                "--skip-fetch",
                "--no-embeddings",
            ]
            with patch.dict(os.environ, {"SUPABASE_SERVICE_KEY": "test-service-key"}), patch.object(
                sys, "argv", argv
            ), patch.object(
                self.init_mod, "run_step", side_effect=lambda label, cmd: calls.append((label, cmd))
            ):
                self.init_mod.main()

            self.assertEqual(len(calls), 1)
            label, cmd = calls[0]
            self.assertIn("sync.py", cmd[1])
            self.assertEqual(cmd[cmd.index("--backend-key") + 1], "openalex")
            self.assertEqual(cmd[cmd.index("--papers-table") + 1], "openalex_papers")
            self.assertIn("--no-embeddings", cmd)

            # 0 篇新增时不调用 sync
            raw_path.write_text("[]", encoding="utf-8")
            calls.clear()
            with patch.dict(os.environ, {"SUPABASE_SERVICE_KEY": "test-service-key"}), patch.object(
                sys, "argv", argv
            ), patch.object(
                self.init_mod, "run_step", side_effect=lambda label, cmd: calls.append((label, cmd))
            ):
                self.init_mod.main()
            self.assertEqual(calls, [])

    def test_entry_runs_init_before_cleanup(self):
        events = []
        argv = ["openalex.py", "--fetch-days", "5", "--run-date", "20261214"]
        with patch.object(sys, "argv", argv), patch.object(
            self.entry_mod, "run_step", side_effect=lambda label, cmd: events.append(("init", cmd))
        ), patch.object(
            self.entry_mod,
            "cleanup_backend",
            side_effect=lambda **kw: events.append(("cleanup", kw)),
        ):
            self.entry_mod.main()

        self.assertEqual(len(events), 2)
        self.assertEqual(events[0][0], "init")
        self.assertEqual(events[0][1][events[0][1].index("--days") + 1], "5")
        self.assertEqual(events[1][0], "cleanup")
        self.assertEqual(events[1][1]["backend_key"], "openalex")
        self.assertEqual(events[1][1]["retention_days"], 365)


    def test_entry_maps_openalex_service_key_env(self):
        argv = ["openalex.py", "--fetch-days", "3", "--run-date", "20261214"]
        with patch.dict(os.environ, {"DPR_OPENALEX_SUPABASE_SERVICE_KEY": "sb_secret_test"}, clear=True), patch.object(
            sys, "argv", argv
        ), patch.object(self.entry_mod, "run_step"), patch.object(self.entry_mod, "cleanup_backend"):
            self.entry_mod.main()
            self.assertEqual(os.environ.get("SUPABASE_SERVICE_KEY"), "sb_secret_test")

    def test_init_fails_loudly_when_rows_exist_without_service_key(self):
        with tempfile.TemporaryDirectory() as tmp:
            raw_path = pathlib.Path(tmp) / "raw.json"
            raw_path.write_text(
                json.dumps([{"id": "openalex-W1", "title": "Test"}]),
                encoding="utf-8",
            )
            argv = [
                "init_openalex.py", "--days", "3", "--date", "20261214",
                "--raw-input", str(raw_path), "--skip-fetch",
            ]
            with patch.dict(os.environ, {}, clear=True), patch.object(sys, "argv", argv):
                with self.assertRaisesRegex(RuntimeError, "缺少 SUPABASE_SERVICE_KEY"):
                    self.init_mod.main()


if __name__ == "__main__":
    unittest.main()
