import importlib.util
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


class InitSupabaseFromChemRxivTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        root = pathlib.Path(__file__).resolve().parents[1]
        for sub in ("src", "src/maintain"):
            p = str(root / sub)
            if p not in sys.path:
                sys.path.insert(0, p)
        cls.root = root
        cls.mod = _load_module(
            "init_chemrxiv_supabase_mod",
            root / "src" / "maintain" / "init_chemrxiv.py",
        )

    def test_default_date_token_uses_today(self):
        self.assertRegex(self.mod.TODAY_STR, r"^\d{8}$")

    def test_missing_service_key_raises_instead_of_silent_skip(self):
        with tempfile.TemporaryDirectory() as tmp:
            raw_path = pathlib.Path(tmp) / "chemrxiv_papers.json"
            raw_path.write_text('[{"id": "chemrxiv-1-v1", "title": "Paper"}]', encoding="utf-8")
            argv = [
                "init_chemrxiv.py",
                "--skip-fetch",
                "--raw-input",
                str(raw_path),
            ]
            env = {"PATH": "/usr/bin:/bin"}
            with patch.object(sys, "argv", argv), patch.dict("os.environ", env, clear=True):
                with self.assertRaisesRegex(RuntimeError, "setup_chemrxiv_supabase.sh"):
                    self.mod.main()


if __name__ == "__main__":
    unittest.main()
