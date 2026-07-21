"""Tests for ``maintain.unpaywall_enrich``.

All HTTP calls are mocked — no live network traffic.
"""

from __future__ import annotations

from unittest.mock import Mock, patch

import pytest

from src.maintain.unpaywall_enrich import (
    _extract_pdf_url,
    _normalize_doi,
    enrich_rows,
)


# ===================================================================
# _normalize_doi
# ===================================================================


class TestNormalizeDoi:
    def test_lowercases(self) -> None:
        assert _normalize_doi("10.1234/ABC") == "10.1234/abc"

    def test_strips_doi_org_prefix(self) -> None:
        assert _normalize_doi("doi.org/10.1234/abc") == "10.1234/abc"

    def test_strips_https_doi_org(self) -> None:
        assert _normalize_doi("https://doi.org/10.1234/abc") == "10.1234/abc"

    def test_strips_http_doi_org(self) -> None:
        assert _normalize_doi("http://doi.org/10.1234/abc") == "10.1234/abc"

    def test_strips_dx_doi_org(self) -> None:
        assert _normalize_doi("https://dx.doi.org/10.1234/abc") == "10.1234/abc"

    def test_keeps_plain_doi(self) -> None:
        assert _normalize_doi("10.1234/abc") == "10.1234/abc"

    def test_strips_whitespace(self) -> None:
        assert _normalize_doi("  10.1234/abc  ") == "10.1234/abc"


# ===================================================================
# _extract_pdf_url
# ===================================================================


class TestExtractPdfUrl:
    def test_happy_path(self) -> None:
        resp = {
            "is_oa": True,
            "best_oa_location": {"url_for_pdf": "https://example.org/x.pdf"},
        }
        assert _extract_pdf_url(resp) == "https://example.org/x.pdf"

    def test_null_location(self) -> None:
        resp = {"is_oa": False, "best_oa_location": None}
        assert _extract_pdf_url(resp) is None

    def test_empty_url(self) -> None:
        resp = {"is_oa": True, "best_oa_location": {"url_for_pdf": ""}}
        assert _extract_pdf_url(resp) is None

    def test_non_http_url(self) -> None:
        resp = {
            "is_oa": True,
            "best_oa_location": {"url_for_pdf": "ftp://example.org/x.pdf"},
        }
        assert _extract_pdf_url(resp) is None

    def test_missing_location_key(self) -> None:
        resp = {"is_oa": True}
        assert _extract_pdf_url(resp) is None


# ===================================================================
# enrich_rows — 6 required scenarios
# ===================================================================


class TestEnrichRows:
    """Scenario (a): Happy path — OA paper gains pdf_url."""

    def test_oa_paper_gains_pdf_url(self) -> None:
        rows = [{"doi": "10.48550/arXiv.1706.03762", "title": "t"}]
        fake_response = {
            "is_oa": True,
            "best_oa_location": {"url_for_pdf": "https://example.org/x.pdf"},
        }

        with patch("src.maintain.unpaywall_enrich.requests.get") as mock_get:
            mock_get.return_value = Mock(status_code=200, json=lambda: fake_response)
            result = enrich_rows(rows, email="test@example.org", enabled=True)

        assert len(result) == 1
        assert result[0]["pdf_url"] == "https://example.org/x.pdf"
        assert result[0]["title"] == "t"

    """Scenario (b): Row with existing pdf_url is unchanged — no HTTP call."""

    def test_existing_pdf_url_not_overwritten(self) -> None:
        rows = [
            {
                "doi": "10.48550/arXiv.1706.03762",
                "pdf_url": "https://existing.org/p.pdf",
            }
        ]

        with patch("src.maintain.unpaywall_enrich.requests.get") as mock_get:
            result = enrich_rows(rows, email="test@example.org", enabled=True)

        assert result[0]["pdf_url"] == "https://existing.org/p.pdf"
        mock_get.assert_not_called()

    """Scenario (c): Row without doi is unchanged — no HTTP call."""

    def test_no_doi_unchanged(self) -> None:
        rows = [{"pdf_url": "", "title": "t"}]

        with patch("src.maintain.unpaywall_enrich.requests.get") as mock_get:
            result = enrich_rows(rows, email="test@example.org", enabled=True)

        assert not result[0].get("pdf_url")
        mock_get.assert_not_called()

    """Scenario (d): best_oa_location.url_for_pdf is null — pdf_url stays unset."""

    def test_null_url_for_pdf(self) -> None:
        rows = [{"doi": "10.1234/xyz", "title": "t"}]
        fake_response = {"is_oa": False, "best_oa_location": None}

        with patch("src.maintain.unpaywall_enrich.requests.get") as mock_get:
            mock_get.return_value = Mock(status_code=200, json=lambda: fake_response)
            result = enrich_rows(rows, email="test@example.org", enabled=True)

        assert len(result) == 1
        assert not result[0].get("pdf_url")

    def test_empty_url_for_pdf(self) -> None:
        """Sub-case of (d): url_for_pdf is an empty string."""
        rows = [{"doi": "10.1234/xyz", "title": "t"}]
        fake_response = {
            "is_oa": True,
            "best_oa_location": {"url_for_pdf": ""},
        }

        with patch("src.maintain.unpaywall_enrich.requests.get") as mock_get:
            mock_get.return_value = Mock(status_code=200, json=lambda: fake_response)
            result = enrich_rows(rows, email="test@example.org", enabled=True)

        assert len(result) == 1
        assert not result[0].get("pdf_url")

    """Scenario (e): enabled=True with empty email raises RuntimeError."""

    def test_missing_email_raises(self) -> None:
        rows = [{"doi": "10.1234/abc"}]
        with pytest.raises(RuntimeError, match="UNPAYWALL_EMAIL"):
            enrich_rows(rows, email="", enabled=True)

    """Scenario (f): One row's failure does not crash the batch."""

    def test_partial_failure(self) -> None:
        rows = [
            {"doi": "10.48550/arXiv.1706.03762", "title": "good"},
            {"doi": "10.9999/oops", "title": "bad"},
        ]
        fake_good = {
            "is_oa": True,
            "best_oa_location": {"url_for_pdf": "https://example.org/good.pdf"},
        }

        call_count = 0

        def mock_get(url: str, **kwargs: object) -> Mock:
            nonlocal call_count
            call_count += 1
            if "10.9999/oops" in url:
                raise RuntimeError("Network error")
            return Mock(status_code=200, json=lambda: fake_good)

        with patch(
            "src.maintain.unpaywall_enrich.requests.get", side_effect=mock_get
        ):
            result = enrich_rows(rows, email="test@example.org", enabled=True)

        assert len(result) == 2
        assert result[0]["pdf_url"] == "https://example.org/good.pdf"
        # Failed row unchanged
        assert not result[1].get("pdf_url")
        assert result[1]["title"] == "bad"


# ===================================================================
# Edge cases
# ===================================================================


class TestEnrichRowsDisabled:
    def test_enabled_false_returns_unchanged(self) -> None:
        rows = [{"doi": "10.1234/abc", "title": "t"}]
        with patch("src.maintain.unpaywall_enrich.requests.get") as mock_get:
            result = enrich_rows(rows, email="test@example.org", enabled=False)
        assert len(result) == 1
        assert not result[0].get("pdf_url")
        mock_get.assert_not_called()

    def test_empty_rows(self) -> None:
        result = enrich_rows([], email="test@example.org", enabled=True)
        assert result == []


class TestEnrichRowsNoMutation:
    def test_input_not_mutated(self) -> None:
        rows = [{"doi": "10.48550/arXiv.1706.03762", "title": "t"}]
        fake_response = {
            "is_oa": True,
            "best_oa_location": {"url_for_pdf": "https://example.org/x.pdf"},
        }
        with patch("src.maintain.unpaywall_enrich.requests.get") as mock_get:
            mock_get.return_value = Mock(status_code=200, json=lambda: fake_response)
            result = enrich_rows(rows, email="test@example.org", enabled=True)
        assert result[0]["pdf_url"] == "https://example.org/x.pdf"
        # Original row unchanged
        assert not rows[0].get("pdf_url")


class TestEnrichRowsCache:
    def test_same_doi_cached(self) -> None:
        rows = [
            {"doi": "10.48550/arXiv.1706.03762", "title": "a"},
            {"doi": "10.48550/arXiv.1706.03762", "title": "b"},
        ]
        call_count = 0

        def side_effect(url: str, **kwargs: object) -> Mock:
            nonlocal call_count
            call_count += 1
            return Mock(
                status_code=200,
                json=lambda: {
                    "is_oa": True,
                    "best_oa_location": {
                        "url_for_pdf": "https://example.org/x.pdf"
                    },
                },
            )

        with patch(
            "src.maintain.unpaywall_enrich.requests.get", side_effect=side_effect
        ):
            result = enrich_rows(rows, email="test@example.org", enabled=True)

        assert len(result) == 2
        assert result[0]["pdf_url"] == "https://example.org/x.pdf"
        assert result[1]["pdf_url"] == "https://example.org/x.pdf"
        # Only one HTTP call for the cached DOI
        assert call_count == 1
