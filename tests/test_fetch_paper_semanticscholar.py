import importlib.util
import pathlib
import sys
import unittest


def _load_module(module_name: str, path: pathlib.Path):
    spec = importlib.util.spec_from_file_location(module_name, path)
    mod = importlib.util.module_from_spec(spec)
    assert spec and spec.loader
    spec.loader.exec_module(mod)
    return mod


class FetchSemanticScholarTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        root = pathlib.Path(__file__).resolve().parents[1]
        src_dir = root / "src"
        if str(src_dir) not in sys.path:
            sys.path.insert(0, str(src_dir))
        cls.mod = _load_module(
            "fetch_semanticscholar_mod",
            src_dir / "maintain" / "fetchers" / "fetch_semanticscholar.py",
        )

    def _make_raw(self, overrides=None):
        raw = {
            "paperId": "abc123def456",
            "externalIds": {
                "DOI": "10.1234/test.doi",
                "ArXiv": "2605.12049",
                "CorpusId": 288256262,
            },
            "openAccessPdf": {
                "url": "https://example.com/paper.pdf",
                "status": "GOLD",
                "license": None,
                "disclaimer": "...",
            },
            "title": "Test Paper Title",
            "abstract": "This is a test abstract.",
            "authors": [
                {"authorId": "123", "name": "Alice Smith"},
                {"authorId": "456", "name": "Bob Jones"},
            ],
            "fieldsOfStudy": ["Computer Science", "Artificial Intelligence"],
            "publicationDate": "2026-07-15",
            "url": "https://semanticscholar.org/paper/abc123def456",
            "year": 2026,
            "venue": "Test Venue",
        }
        if overrides:
            raw.update(overrides)
        return raw

    def test_normalize_with_all_fields(self):
        """(a) Fixture with paperId, DOI, ArXiv, openAccessPdf.url
        → id semanticscholar-<paperId>, doi set, arxiv_id set, pdf_url set"""
        raw = self._make_raw()
        norm = self.mod.normalize_semanticscholar_record(raw)
        self.assertIsNotNone(norm)
        self.assertEqual(norm["id"], "semanticscholar-abc123def456")
        self.assertEqual(norm["source"], "semanticscholar")
        self.assertEqual(norm["source_paper_id"], "abc123def456")
        self.assertEqual(norm["doi"], "10.1234/test.doi")
        self.assertEqual(norm["arxiv_id"], "2605.12049")
        self.assertEqual(norm["pdf_url"], "https://example.com/paper.pdf")
        self.assertEqual(norm["title"], "Test Paper Title")
        self.assertEqual(norm["abstract"], "This is a test abstract.")
        self.assertEqual(len(norm["authors"]), 2)
        self.assertEqual(norm["authors"][0], "Alice Smith")
        self.assertEqual(norm["authors"][1], "Bob Jones")
        self.assertEqual(norm["primary_category"], "Computer Science")
        self.assertEqual(norm["categories"], ["Computer Science", "Artificial Intelligence"])
        self.assertEqual(norm["published"], "2026-07-15T00:00:00+00:00")
        self.assertEqual(norm["link"], "https://semanticscholar.org/paper/abc123def456")

    def test_normalize_null_external_ids(self):
        """(b) Null externalIds still normalizes (doi/arxiv_id empty)"""
        raw = self._make_raw({"externalIds": None})
        norm = self.mod.normalize_semanticscholar_record(raw)
        self.assertIsNotNone(norm)
        self.assertEqual(norm["doi"], "")
        self.assertEqual(norm["arxiv_id"], "")

    def test_normalize_null_open_access_pdf(self):
        """(c) Null openAccessPdf leaves pdf_url empty"""
        raw = self._make_raw({"openAccessPdf": None})
        norm = self.mod.normalize_semanticscholar_record(raw)
        self.assertIsNotNone(norm)
        self.assertEqual(norm["pdf_url"], "")

    def test_normalize_no_paper_id_returns_none(self):
        """(d) Record with no paperId returns None"""
        raw = self._make_raw({"paperId": None})
        self.assertIsNone(self.mod.normalize_semanticscholar_record(raw))

        raw2 = self._make_raw({})
        del raw2["paperId"]
        self.assertIsNone(self.mod.normalize_semanticscholar_record(raw2))

    def test_normalize_bare_arxiv_id(self):
        """(e) externalIds.ArXiv bare (e.g. "2605.12049") sets arxiv_id to that value"""
        raw = self._make_raw({"externalIds": {"ArXiv": "2605.12049"}})
        norm = self.mod.normalize_semanticscholar_record(raw)
        self.assertIsNotNone(norm)
        self.assertEqual(norm["arxiv_id"], "2605.12049")


if __name__ == "__main__":
    unittest.main()
