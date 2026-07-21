"""Tests for the Crossref fetcher (NO network)."""

import importlib.util
import pathlib
import sys
import unittest
from datetime import datetime, timezone


def _load_module(module_name: str, path: pathlib.Path):
    spec = importlib.util.spec_from_file_location(module_name, path)
    mod = importlib.util.module_from_spec(spec)
    assert spec and spec.loader
    spec.loader.exec_module(mod)
    return mod


class FetchCrossrefTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        root = pathlib.Path(__file__).resolve().parents[1]
        src_dir = root / "src"
        if str(src_dir) not in sys.path:
            sys.path.insert(0, str(src_dir))
        cls.mod = _load_module(
            "fetch_crossref_mod",
            src_dir / "maintain" / "fetchers" / "fetch_crossref.py",
        )

    # ---- scenario (a): DOI + JATS abstract produces clean record ----

    def test_normalize_with_doi_and_jats_abstract(self):
        raw = {
            "DOI": "10.1234/example.2024.56789",
            "title": ["Deep Learning in Computer Vision: A Survey"],
            "abstract": (
                "<jats:sec>"
                "<jats:title>Background:</jats:title>"
                "<jats:p>This paper surveys deep learning methods for computer vision.</jats:p>"
                "</jats:sec>"
            ),
            "author": [
                {"given": "Alice", "family": "Zhang"},
                {"given": "Bob", "family": "Chen"},
            ],
            "subject": ["Computer Vision", "Deep Learning", "Artificial Intelligence"],
            "type": "journal-article",
            "published": {"date-parts": [[2024, 6, 15]]},
            "link": [
                {"URL": "https://example.com/article.pdf", "content-type": "application/pdf"}
            ],
            "container-title": ["Journal of AI Research"],
        }
        normalized = self.mod.normalize_crossref_record(raw)
        self.assertIsNotNone(normalized)

        # id = crossref-<lowercased-doi>
        self.assertEqual(normalized["id"], "crossref-10.1234/example.2024.56789")
        self.assertEqual(normalized["source"], "crossref")
        self.assertEqual(normalized["source_paper_id"], "10.1234/example.2024.56789")
        self.assertEqual(normalized["doi"], "10.1234/example.2024.56789")
        self.assertEqual(
            normalized["title"], "Deep Learning in Computer Vision: A Survey"
        )

        # Abstract must be plain text with no HTML/XML tags
        abstract = normalized["abstract"]
        self.assertNotIn("<", abstract)
        self.assertIn("This paper surveys deep learning methods", abstract)
        self.assertIn("Background:", abstract)

        # Authors
        self.assertEqual(len(normalized["authors"]), 2)
        self.assertIn("Alice Zhang", normalized["authors"])
        self.assertIn("Bob Chen", normalized["authors"])

        # Categories
        self.assertEqual(normalized["primary_category"], "Computer Vision")
        self.assertEqual(
            normalized["categories"],
            ["Computer Vision", "Deep Learning", "Artificial Intelligence"],
        )

        # Published date
        self.assertEqual(normalized["published"], "2024-06-15")

        # PDF URL
        self.assertEqual(normalized["pdf_url"], "https://example.com/article.pdf")

        # Container title
        self.assertEqual(normalized["container_title"], "Journal of AI Research")

        # Type
        self.assertEqual(normalized["type"], "journal-article")

        # updated_at is set
        self.assertIsNotNone(normalized.get("updated_at"))

    # ---- scenario (b): empty abstract still normalizes ----

    def test_normalize_with_empty_abstract(self):
        raw = {
            "DOI": "10.5678/empty.2024.12345",
            "title": ["A Paper Without Abstract"],
            "author": [{"given": "Carol", "family": "Li"}],
            "subject": ["Computer Science"],
            "type": "journal-article",
            "published": {"date-parts": [[2024, 3]]},
        }
        normalized = self.mod.normalize_crossref_record(raw)
        self.assertIsNotNone(normalized)
        self.assertEqual(normalized["doi"], "10.5678/empty.2024.12345")
        self.assertEqual(normalized["abstract"], "")
        self.assertEqual(len(normalized["authors"]), 1)
        self.assertEqual(normalized["authors"][0], "Carol Li")

    # ---- scenario (c): no DOI returns None ----

    def test_normalize_without_doi_returns_none(self):
        raw = {
            "title": ["Paper Without DOI"],
            "author": [{"given": "Dave", "family": "Wang"}],
        }
        normalized = self.mod.normalize_crossref_record(raw)
        self.assertIsNone(normalized)

    def test_normalize_with_empty_doi_returns_none(self):
        raw = {
            "DOI": "",
            "title": ["Paper With Empty DOI"],
            "author": [{"given": "Eve", "family": "Xu"}],
        }
        normalized = self.mod.normalize_crossref_record(raw)
        self.assertIsNone(normalized)

    # ---- scenario (d): _strip_jats with nested tags ----

    def test_strip_jats_nested_tags(self):
        xml = "<jats:p><jats:title>x</jats:title>y</jats:p>"
        result = self.mod._strip_jats(xml)
        self.assertEqual(result, "x y")

    def test_strip_jats_multiple_paragraphs(self):
        xml = (
            "<jats:sec>"
            "<jats:title>Methods:</jats:title>"
            "<jats:p>We used a transformer-based approach.</jats:p>"
            "<jats:p>Training was done on ImageNet.</jats:p>"
            "</jats:sec>"
        )
        result = self.mod._strip_jats(xml)
        self.assertNotIn("<", result)
        self.assertIn("Methods:", result)
        self.assertIn("We used a transformer-based approach", result)
        self.assertIn("Training was done on ImageNet", result)

    # ---- scenario (e): _strip_jats with CDATA does not crash ----

    def test_strip_jats_with_cdata(self):
        xml = (
            "<jats:sec>"
            "<jats:title>Results:</jats:title>"
            "<jats:p><![CDATA[The accuracy improved by 5.2% over baseline.]]></jats:p>"
            "</jats:sec>"
        )
        result = self.mod._strip_jats(xml)
        self.assertNotIn("<", result)
        self.assertIn("The accuracy improved by 5.2% over baseline", result)
        self.assertNotIn("CDATA", result)
        self.assertNotIn("<![CDATA[", result)

    def test_strip_jats_with_empty_string(self):
        self.assertEqual(self.mod._strip_jats(""), "")
        self.assertEqual(self.mod._strip_jats(None), "")

    def test_strip_jats_with_plain_text(self):
        text = "This is plain text without any XML tags."
        self.assertEqual(self.mod._strip_jats(text), text)

    # ---- normalize_doi: uppercase DOI gets lowercased ----

    def test_normalize_uppercase_doi(self):
        raw = {
            "DOI": "10.1234/ABC-DEF.2024.001",
            "title": ["Uppercase DOI Test"],
            "type": "journal-article",
        }
        normalized = self.mod.normalize_crossref_record(raw)
        self.assertIsNotNone(normalized)
        self.assertEqual(normalized["doi"], "10.1234/abc-def.2024.001")
        self.assertEqual(normalized["id"], "crossref-10.1234/abc-def.2024.001")

    # ---- partial date (only year) is handled ----

    def test_extract_published_year_only(self):
        raw = {
            "DOI": "10.9999/year.only.2024",
            "title": ["Year Only Date"],
            "published": {"date-parts": [[2024]]},
            "type": "journal-article",
        }
        normalized = self.mod.normalize_crossref_record(raw)
        self.assertIsNotNone(normalized)
        self.assertEqual(normalized["published"], "2024-01-01")

    # ---- no authors: empty list ----

    def test_normalize_no_authors(self):
        raw = {
            "DOI": "10.7777/no.authors.2024",
            "title": ["No Authors"],
            "type": "journal-article",
        }
        normalized = self.mod.normalize_crossref_record(raw)
        self.assertIsNotNone(normalized)
        self.assertEqual(normalized["authors"], [])

    # ---- no subject: empty categories ----

    def test_normalize_no_subject(self):
        raw = {
            "DOI": "10.8888/no.subject.2024",
            "title": ["No Subject"],
            "type": "journal-article",
        }
        normalized = self.mod.normalize_crossref_record(raw)
        self.assertIsNotNone(normalized)
        self.assertEqual(normalized["primary_category"], None)
        self.assertEqual(normalized["categories"], [])

    # ---- CROSSREF_MAILTO requirement ----

    def test_fetch_window_records_raises_without_mailto(self):
        """fetch_window_records must raise if CROSSREF_MAILTO is not set."""
        # Temporarily remove the env var if present
        old_val = self.mod.os.environ.pop("CROSSREF_MAILTO", None)
        try:
            with self.assertRaises(RuntimeError) as ctx:
                self.mod.fetch_window_records(
                    datetime.now(timezone.utc),
                    datetime.now(timezone.utc),
                )
            msg = str(ctx.exception)
            self.assertIn("CROSSREF_MAILTO", msg)
        finally:
            if old_val is not None:
                self.mod.os.environ["CROSSREF_MAILTO"] = old_val


if __name__ == "__main__":
    unittest.main()
