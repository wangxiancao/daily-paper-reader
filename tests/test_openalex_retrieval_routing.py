import importlib.util
import pathlib
import sys
import unittest
from unittest.mock import patch

ROOT = pathlib.Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "src"))

from src.source_config import get_source_backend, list_known_source_keys


def _load_module(module_name: str, path: pathlib.Path):
    spec = importlib.util.spec_from_file_location(module_name, path)
    mod = importlib.util.module_from_spec(spec)
    assert spec and spec.loader
    spec.loader.exec_module(mod)
    return mod


class OpenAlexRetrievalRoutingTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        src_dir = ROOT / "src"
        cls.bm25_mod = _load_module(
            "bm25_openalex_guard_mod", src_dir / "2.1.retrieval_papers_bm25.py"
        )
        cls.vec_mod = _load_module(
            "vec_openalex_guard_mod", src_dir / "2.2.retrieval_papers_embedding.py"
        )

    def _config(self):
        shared = {
            "enabled": True,
            "url": "https://public.supabase.co",
            "anon_key": "public-key",
            "schema": "public",
        }
        return {
            "supabase": dict(shared, papers_table="arxiv_papers"),
            "source_backends": {
                "arxiv": {**shared, "papers_table": "arxiv_papers", "use_bm25_rpc": True, "use_vector_rpc": True},
                "biorxiv": {**shared, "papers_table": "biorxiv_papers", "use_bm25_rpc": True, "use_vector_rpc": True},
                "chemrxiv": {**shared, "papers_table": "chemrxiv_papers", "use_bm25_rpc": True, "use_vector_rpc": True},
                "openalex": {
                    "enabled": True,
                    "url": "https://personal.supabase.co",
                    "anon_key": "personal-key",
                    "schema": "public",
                    "papers_table": "openalex_papers",
                    "use_bm25_rpc": True,
                    "use_vector_rpc": True,
                    "vector_rpc": "match_openalex_papers_exact",
                    "vector_rpc_exact": "match_openalex_papers_exact",
                    "bm25_rpc": "match_openalex_papers_bm25",
                },
            },
        }

    def test_openalex_is_known_source_and_resolves_personal_backend(self):
        cfg = self._config()
        with patch.dict("os.environ", {}, clear=True):
            self.assertIn("openalex", list_known_source_keys(cfg))
            backend = get_source_backend(cfg, "openalex")
        self.assertEqual(backend["url"], "https://personal.supabase.co")
        self.assertEqual(backend["anon_key"], "personal-key")
        self.assertEqual(backend["papers_table"], "openalex_papers")
        self.assertEqual(backend["vector_rpc_exact"], "match_openalex_papers_exact")
        self.assertEqual(backend["bm25_rpc"], "match_openalex_papers_bm25")

    def test_repo_config_declares_chemrxiv_and_openalex(self):
        import yaml

        with open(ROOT / "config.yaml", "r", encoding="utf-8") as f:
            cfg = yaml.safe_load(f)
        with patch.dict("os.environ", {}, clear=True):
            chemrxiv = get_source_backend(cfg, "chemrxiv")
            openalex = get_source_backend(cfg, "openalex")
        self.assertTrue(chemrxiv["enabled"])
        self.assertEqual(chemrxiv["papers_table"], "chemrxiv_papers")
        self.assertEqual(chemrxiv["vector_rpc_exact"], "match_chemrxiv_papers_exact")
        # enabled 由部署方 config.yaml 决定（上游默认关闭，个人 Fork 配置后可开启）
        self.assertIsInstance(openalex["enabled"], bool)
        self.assertEqual(openalex["papers_table"], "openalex_papers")
        self.assertEqual(openalex["vector_rpc_exact"], "match_openalex_papers_exact")
        self.assertEqual(openalex["bm25_rpc"], "match_openalex_papers_bm25")

    def test_multi_source_view_guard_falls_back_for_chemrxiv_and_openalex(self):
        cfg = self._config()
        with patch.dict("os.environ", {}, clear=True):
            # arxiv + biorxiv 同库且在 multi_source_papers 视图中，可走联合 RPC
            ab_queries = [{"paper_sources": ["arxiv", "biorxiv"]}]
            self.assertIsNotNone(self.bm25_mod.resolve_multi_source_bm25_backend(cfg, ab_queries))
            self.assertIsNotNone(self.vec_mod.resolve_multi_source_vector_backend(cfg, ab_queries))

            # 含 chemrxiv / openalex 时必须返回 None，交给按源独立 RPC 召回
            for sources in (["arxiv", "chemrxiv"], ["arxiv", "openalex"], ["biorxiv", "openalex"]):
                queries = [{"paper_sources": sources}]
                self.assertIsNone(self.bm25_mod.resolve_multi_source_bm25_backend(cfg, queries))
                self.assertIsNone(self.vec_mod.resolve_multi_source_vector_backend(cfg, queries))


if __name__ == "__main__":
    unittest.main()
