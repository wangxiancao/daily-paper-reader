import importlib.util
import os
import pathlib
import sys
import unittest
import unittest.mock
from unittest.mock import patch


def _load_module(module_name: str, path: pathlib.Path):
    spec = importlib.util.spec_from_file_location(module_name, path)
    mod = importlib.util.module_from_spec(spec)
    assert spec and spec.loader
    spec.loader.exec_module(mod)
    return mod


class InitSupabaseFromSemanticScholarTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        root = pathlib.Path(__file__).resolve().parents[1]
        src_dir = root / "src"
        # NOTE: src/ is deliberately NOT added to sys.path here.
        # init_semanticscholar.py handles its own sys.path internally; adding src/
        # would pollute other tests that depend on bare "source_config"
        # import failing (like cross_source_dedup mock tests).
        cls.mod = _load_module(
            "init_semanticscholar_supabase_mod",
            src_dir / "maintain" / "init_semanticscholar.py",
        )
        # init_semanticscholar.py inserts src/ into sys.path at import time
        # (line ~20). Strip it back out so downstream tests stay isolated.
        while str(src_dir) in sys.path:
            sys.path.remove(str(src_dir))

    def test_resolve_date_token_long_range(self):
        token = self.mod.resolve_date_token("", 30)
        self.assertRegex(token, r"^\d{8}-\d{8}$")

    def test_resolve_date_token_short_range(self):
        token = self.mod.resolve_date_token("", 1)
        self.assertRegex(token, r"^\d{8}$")

    def test_resolve_date_token_manual(self):
        token = self.mod.resolve_date_token("20260301-20260310", 30)
        self.assertEqual(token, "20260301-20260310")

    def test_init_semanticscholar_import_does_not_require_torch(self):
        root = pathlib.Path(__file__).resolve().parents[1]
        real_import = __import__

        def guarded_import(name, globals=None, locals=None, fromlist=(), level=0):
            if name == "torch":
                raise ModuleNotFoundError("No module named 'torch'")
            return real_import(name, globals, locals, fromlist, level)

        with patch("builtins.__import__", side_effect=guarded_import):
            mod = _load_module(
                "init_semanticscholar_without_torch_mod",
                root / "src" / "maintain" / "init_semanticscholar.py",
            )

        self.assertIsNone(mod.torch)

    def test_dpr_run_date_propagation(self):
        """Verify DPR_RUN_DATE is set by main() before any subprocess calls."""
        root = pathlib.Path(__file__).resolve().parents[1]
        src_dir = root / "src"

        # Import fresh to avoid side effects from setUpClass
        mod = _load_module(
            "init_semanticscholar_env_mod",
            src_dir / "maintain" / "init_semanticscholar.py",
        )
        # Strip src/ leak from init_semanticscholar.py module-level insert.
        while str(src_dir) in sys.path:
            sys.path.remove(str(src_dir))

        with patch.dict(os.environ, {}, clear=True):
            with patch.object(
                sys,
                "argv",
                ["init_semanticscholar.py", "--date", "20260721", "--skip-fetch"],
            ):
                # Prevent subprocess calls
                with patch("src.maintain.init_semanticscholar.run_step"):
                    # Prevent file-not-found on raw_path
                    with patch("os.path.exists", return_value=True):
                        with patch(
                            "builtins.open",
                            unittest.mock.mock_open(read_data="[]"),
                        ):
                            # Empty JSON returns 0 rows → main() returns early
                            # before enrichment/dedup/sync. DPR_RUN_DATE is
                            # already set before that point.
                            with patch("json.load", return_value=[]):
                                mod.main()
                                self.assertEqual(
                                    os.environ.get("DPR_RUN_DATE"), "20260721"
                                )


if __name__ == "__main__":
    unittest.main()
