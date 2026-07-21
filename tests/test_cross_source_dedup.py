"""Tests for ``maintain.cross_source_dedup``.

All PostgREST / HTTP calls are mocked — no live network traffic.
"""

from __future__ import annotations

from unittest.mock import Mock, patch

import pytest

from src.maintain.cross_source_dedup import (
    _ARXIV_VERSION_RE,
    fetch_existing_keys,
    filter_duplicates,
    make_dedup_key,
    normalize_arxiv_id,
    normalize_doi,
)


# ===================================================================
# (a)  normalize_arxiv_id
# ===================================================================


class TestNormalizeArxivId:
    def test_strips_version_suffix(self) -> None:
        """``2107.05580v1`` → ``2107.05580``"""
        assert normalize_arxiv_id("2107.05580v1") == "2107.05580"

    def test_strips_url_prefix_and_version(self) -> None:
        """``http://arxiv.org/abs/2401.00001v2`` → ``2401.00001``"""
        assert normalize_arxiv_id("http://arxiv.org/abs/2401.00001v2") == "2401.00001"

    def test_strips_https_url_prefix(self) -> None:
        assert normalize_arxiv_id("https://arxiv.org/abs/2401.00001v2") == "2401.00001"

    def test_strips_arxiv_prefix(self) -> None:
        assert normalize_arxiv_id("arxiv:2107.05580v1") == "2107.05580"

    def test_strips_arxiv_capitalised(self) -> None:
        assert normalize_arxiv_id("ArXiv:2107.05580v1") == "2107.05580"

    def test_strips_oai_prefix(self) -> None:
        assert (
            normalize_arxiv_id("oai:arXiv.org:2107.05580v1") == "2107.05580"
        )

    def test_strips_mixed_oai_arxiv(self) -> None:
        result = normalize_arxiv_id("oai:arXiv.org:2401.00001v2")
        assert result == "2401.00001"

    def test_handles_quant_ph(self) -> None:
        """``http://arxiv.org/abs/quant-ph/0201082v3`` → ``quant-ph/0201082``"""
        assert (
            normalize_arxiv_id("http://arxiv.org/abs/quant-ph/0201082v3")
            == "quant-ph/0201082"
        )

    def test_bare_id_no_version(self) -> None:
        """S2 bare id passes through unchanged."""
        assert normalize_arxiv_id("2605.12049") == "2605.12049"

    def test_none_returns_empty(self) -> None:
        assert normalize_arxiv_id(None) == ""

    def test_empty_string_returns_empty(self) -> None:
        assert normalize_arxiv_id("") == ""


# ===================================================================
# (a)  normalize_doi
# ===================================================================


class TestNormalizeDoi:
    def test_lowercases(self) -> None:
        assert normalize_doi("10.1234/ABC") == "10.1234/abc"

    def test_strips_https_doi_org(self) -> None:
        assert normalize_doi("https://doi.org/10.48550/arXiv.2605.12049") == (
            "10.48550/arxiv.2605.12049"
        )

    def test_strips_http_doi_org(self) -> None:
        assert normalize_doi("http://doi.org/10.48550/arXiv.2605.12049") == (
            "10.48550/arxiv.2605.12049"
        )

    def test_strips_doi_org_prefix(self) -> None:
        assert normalize_doi("doi.org/10.1038/s41586-023-06748-2") == (
            "10.1038/s41586-023-06748-2"
        )

    def test_keeps_plain_doi(self) -> None:
        assert normalize_doi("10.1109/CVPR.2020.00001") == "10.1109/cvpr.2020.00001"

    def test_strips_whitespace(self) -> None:
        assert normalize_doi("  10.1234/abc  ") == "10.1234/abc"

    def test_none_returns_empty(self) -> None:
        assert normalize_doi(None) == ""

    def test_empty_string_returns_empty(self) -> None:
        assert normalize_doi("") == ""


# ===================================================================
# (b)  make_dedup_key
# ===================================================================


class TestMakeDedupKey:
    def test_doi_present_uses_normalized_doi(self) -> None:
        key = make_dedup_key(
            "https://doi.org/10.48550/arXiv.2605.12049", "2605.12049v1"
        )
        assert key == "10.48550/arxiv.2605.12049"

    def test_doi_absent_arxiv_present_uses_arxiv_prefix(self) -> None:
        key = make_dedup_key(None, "2401.00001v2")
        assert key == "arxiv:2401.00001"

    def test_doi_absent_arxiv_quant_ph_present(self) -> None:
        key = make_dedup_key(None, "quant-ph/0201082v3")
        assert key == "arxiv:quant-ph/0201082"

    def test_doi_absent_arxiv_bare_no_version(self) -> None:
        """S2 bare arxiv ids (no version) still get the ``arxiv:`` prefix."""
        key = make_dedup_key(None, "2605.12049")
        assert key == "arxiv:2605.12049"

    def test_both_absent_returns_empty(self) -> None:
        assert make_dedup_key(None, None) == ""

    def test_empty_strings_returns_empty(self) -> None:
        assert make_dedup_key("", "") == ""


# ===================================================================
# (c)  Mocked-PostgREST: known DOI skipped, unknown DOI kept
# ===================================================================


class TestFetchAndFilterDuplicates:
    """Scenario (c): fake PostgREST → known DOI → skip, unknown → keep."""

    @patch("src.maintain.cross_source_dedup.requests.get")
    @patch("src.maintain.cross_source_dedup.get_source_backend")
    def test_known_doi_skipped_and_unknown_kept(
        self,
        mock_get_backend: Mock,
        mock_requests_get: Mock,
    ) -> None:
        # Backend config
        mock_get_backend.return_value = {
            "url": "https://db.example.supabase.co",
            "anon_key": "test-anon-key",
            "papers_table": "semanticscholar_papers",
            "schema": "public",
            "enabled": True,
        }

        # PostgREST single-page response
        fake_rows = [
            {"id": "x1", "doi": "10.1/y", "source_paper_id": "S2:abc"},
            {"id": "x2", "doi": "10.2/z", "source_paper_id": "S2:def"},
        ]
        mock_resp = Mock(status_code=200)
        mock_resp.json.return_value = fake_rows
        mock_resp.headers = {"content-range": "0-1/2"}
        mock_resp.text = '...'
        mock_requests_get.return_value = mock_resp

        keys = fetch_existing_keys(
            ["semanticscholar"], {"fake": True}
        )

        assert "10.1/y" in keys["dois"]
        assert "10.2/z" in keys["dois"]

        # filter_duplicates
        candidates = [{"doi": "10.1/y"}, {"doi": "10.3/w"}]
        keep, skip = filter_duplicates(candidates, keys)

        assert len(keep) == 1
        assert keep[0]["doi"] == "10.3/w"
        assert len(skip) == 1
        assert skip[0]["doi"] == "10.1/y"


# ===================================================================
# (d)  ArXiv overlap: arxiv_id with version skipped when bare id exists
# ===================================================================


class TestArxivOverlap:
    """Scenario (d): candidate ``arxiv_id=2401.00001v2`` is skipped when
    ``existing_keys['arxiv_ids']`` contains ``2401.00001``."""

    def test_versioned_arxiv_id_matches_bare_existing(self) -> None:
        keys = {"dois": set(), "arxiv_ids": {"2401.00001", "2107.05580"}}

        candidates = [
            {"doi": None, "arxiv_id": "2401.00001v2", "title": "dup"},
            {"doi": None, "arxiv_id": "2107.05580v1", "title": "dup2"},
            {"doi": None, "arxiv_id": "9999.99999", "title": "new"},
        ]
        keep, skip = filter_duplicates(candidates, keys)

        assert len(skip) == 2
        assert skip[0]["arxiv_id"] == "2401.00001v2"
        assert skip[1]["arxiv_id"] == "2107.05580v1"
        assert len(keep) == 1
        assert keep[0]["arxiv_id"] == "9999.99999"

    def test_doi_takes_priority_over_arxiv(self) -> None:
        """If a candidate has a known DOI, it is skipped even if the arxiv_id is unknown."""
        keys = {"dois": {"10.1/y"}, "arxiv_ids": set()}

        candidates = [
            {"doi": "10.1/y", "arxiv_id": "9999.99999", "title": "t"}
        ]
        keep, skip = filter_duplicates(candidates, keys)
        assert len(skip) == 1
        assert len(keep) == 0


# ===================================================================
# (e)  Batch chunking: 500 existing DOIs → ≥3 paginated requests
# ===================================================================


class TestBatchChunking:
    """Scenario (e): a backend with 500 existing rows triggers ≥3 paginated
    requests when batch_size=200."""

    @patch("src.maintain.cross_source_dedup.requests.get")
    @patch("src.maintain.cross_source_dedup.get_source_backend")
    def test_500_rows_splits_into_at_least_3_requests(
        self,
        mock_get_backend: Mock,
        mock_requests_get: Mock,
    ) -> None:
        mock_get_backend.return_value = {
            "url": "https://db.example.supabase.co",
            "anon_key": "test-anon-key",
            "papers_table": "semanticscholar_papers",
            "schema": "public",
            "enabled": True,
        }

        call_count = 0

        def side_effect(url: str, **kwargs: object) -> Mock:
            nonlocal call_count
            call_count += 1
            offset = 0
            # Parse offset from the URL
            if "&offset=" in url:
                offset_str = url.split("&offset=")[1].split("&")[0]
                try:
                    offset = int(offset_str)
                except ValueError:
                    pass
            # Return 200 rows per page, last page returns 100
            page_size = 200 if offset < 400 else 100
            rows = [
                {
                    "id": f"id_{offset + i}",
                    "doi": f"10.1000/test.{offset + i}",
                    "source_paper_id": "",
                }
                for i in range(page_size)
            ]
            resp = Mock(status_code=200)
            resp.json.return_value = rows
            resp.headers = {"content-range": f"{offset}-{offset + page_size - 1}/500"}
            resp.text = "..."
            return resp

        mock_requests_get.side_effect = side_effect

        fetch_existing_keys(
            ["semanticscholar"], {"fake": True}, batch_size=200
        )

        # ceil(500/200) = 3 requests
        assert call_count >= 3, (
            f"Expected at least 3 requests for 500 rows, got {call_count}"
        )


# ===================================================================
# (f)  Missing Supabase config raises
# ===================================================================


class TestMissingConfigRaises:
    """Scenario (f): a backend key with no Supabase config raises RuntimeError."""

    @patch("src.maintain.cross_source_dedup.get_source_backend")
    def test_missing_config_raises(self, mock_get_backend: Mock) -> None:
        # Return empty dict — no url, no anon_key, no papers_table
        mock_get_backend.return_value = {}

        with pytest.raises(RuntimeError, match="missing Supabase config"):
            fetch_existing_keys(["crossref"], {"fake": True})


class TestDisabledBackendSkipped:
    """An explicitly disabled backend is skipped (not raised)."""

    @patch("src.maintain.cross_source_dedup.requests.get")
    @patch("src.maintain.cross_source_dedup.get_source_backend")
    def test_disabled_backend_no_error(
        self,
        mock_get_backend: Mock,
        mock_requests_get: Mock,
    ) -> None:
        mock_get_backend.return_value = {
            "url": "https://db.example.supabase.co",
            "anon_key": "test-anon-key",
            "papers_table": "semanticscholar_papers",
            "schema": "public",
            "enabled": False,
        }

        keys = fetch_existing_keys(["semanticscholar"], {"fake": True})
        assert keys == {"dois": set(), "arxiv_ids": set()}
        mock_requests_get.assert_not_called()


# ===================================================================
#  Edge cases
# ===================================================================


class TestFilterDuplicatesNoMutation:
    def test_input_list_not_mutated(self) -> None:
        candidates = [{"doi": "10.1/x", "title": "t"}]
        keys = {"dois": set(), "arxiv_ids": set()}
        keep, skip = filter_duplicates(candidates, keys)
        assert len(keep) == 1
        assert len(skip) == 0
        # Original unchanged
        assert candidates == [{"doi": "10.1/x", "title": "t"}]


class TestFilterDuplicatesEmptyExisting:
    def test_no_existing_keys_all_kept(self) -> None:
        candidates = [
            {"doi": "10.1/x", "arxiv_id": "2401.00001v2"},
            {"arxiv_id": "2401.00002v1"},
            {"doi": ""},
        ]
        keep, skip = filter_duplicates(
            candidates, {"dois": set(), "arxiv_ids": set()}
        )
        assert len(keep) == 3
        assert len(skip) == 0
