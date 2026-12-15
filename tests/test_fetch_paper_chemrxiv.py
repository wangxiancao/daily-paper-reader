import datetime
import importlib.util
import json
import pathlib
import sys
import tempfile
import unittest
from unittest.mock import MagicMock, patch


def _load_module(module_name: str, path: pathlib.Path):
    spec = importlib.util.spec_from_file_location(module_name, path)
    mod = importlib.util.module_from_spec(spec)
    assert spec and spec.loader
    spec.loader.exec_module(mod)
    return mod


def _crossref_item(doi="10.26434/chemrxiv.15013898/v1", posted=(2026, 12, 14), created="2026-12-15T07:43:37Z"):
    return {
        "DOI": doi,
        "type": "posted-content",
        "title": ["Electrophotocatalytic depolymerization of PMMA"],
        "abstract": "<jats:title>Abstract</jats:title><jats:p>Plastic waste is <b>urgent</b>.</jats:p>",
        "author": [
            {"given": "Ada", "family": "Lovelace"},
            {"given": "Alan", "family": "Turing"},
            {"given": "Ada", "family": "Lovelace"},
        ],
        "posted": {"date-parts": [list(posted)]},
        "created": {"date-time": created, "date-parts": [[2026, 12, 15]]},
        "link": [
            {
                "URL": f"https://chemrxiv.org/doi/pdf/{doi}",
                "content-type": "unspecified",
                "intended-application": "similarity-checking",
            }
        ],
        "subject": None,
    }


class FetchChemRxivTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        root = pathlib.Path(__file__).resolve().parents[1]
        src_dir = root / "src"
        if str(src_dir) not in sys.path:
            sys.path.insert(0, str(src_dir))
        cls.mod = _load_module(
            "fetch_chemrxiv_mod",
            src_dir / "maintain" / "fetchers" / "fetch_chemrxiv.py",
        )

    def test_strip_jats_abstract_removes_tags_and_title(self):
        raw = "<jats:title>Abstract</jats:title><jats:p>First <i>paragraph</i>.</jats:p>\n<jats:p>Second.</jats:p>"
        self.assertEqual(self.mod.strip_jats_abstract(raw), "First paragraph. Second.")
        self.assertEqual(self.mod.strip_jats_abstract(""), "")
        self.assertEqual(self.mod.strip_jats_abstract(None), "")

    def test_normalize_chemrxiv_record_from_crossref(self):
        rec = self.mod.normalize_chemrxiv_record(_crossref_item())
        self.assertIsNotNone(rec)
        self.assertEqual(rec["id"], "chemrxiv-15013898-v1")
        self.assertEqual(rec["source"], "chemrxiv")
        self.assertEqual(rec["source_paper_id"], "15013898-v1")
        self.assertEqual(rec["doi"], "10.26434/chemrxiv.15013898/v1")
        self.assertEqual(rec["base_doi"], "10.26434/chemrxiv.15013898")
        self.assertEqual(rec["version"], "v1")
        self.assertEqual(rec["title"], "Electrophotocatalytic depolymerization of PMMA")
        self.assertEqual(rec["abstract"], "Plastic waste is urgent.")
        self.assertEqual(rec["authors"], ["Ada Lovelace", "Alan Turing"])
        self.assertEqual(rec["primary_category"], "ChemRxiv")
        self.assertEqual(rec["categories"], ["ChemRxiv"])
        self.assertEqual(rec["published"], "2026-12-14T00:00:00+00:00")
        self.assertEqual(rec["publication_date"], "2026-12-14")
        self.assertEqual(rec["link"], "https://doi.org/10.26434/chemrxiv.15013898/v1")
        self.assertEqual(rec["pdf_url"], "https://chemrxiv.org/doi/pdf/10.26434/chemrxiv.15013898/v1")
        self.assertEqual(rec["crossref_created_at"], "2026-12-15T07:43:37+00:00")

    def test_normalize_chemrxiv_record_v2_and_missing_fields(self):
        item = _crossref_item(doi="10.26434/chemrxiv.15013863/v2")
        item["abstract"] = None
        item["link"] = []
        rec = self.mod.normalize_chemrxiv_record(item)
        self.assertEqual(rec["id"], "chemrxiv-15013863-v2")
        self.assertEqual(rec["version"], "v2")
        self.assertEqual(rec["base_doi"], "10.26434/chemrxiv.15013863")
        self.assertEqual(rec["abstract"], "")
        self.assertIsNone(rec["pdf_url"])

        # 缺 DOI、非 ChemRxiv DOI 或无标题应丢弃
        self.assertIsNone(self.mod.normalize_chemrxiv_record({"DOI": "10.26434/chemrxiv.1/v1"}))
        self.assertIsNone(self.mod.normalize_chemrxiv_record({"DOI": "10.1021/jacs.6c00001", "title": ["X"]}))
        self.assertIsNone(self.mod.normalize_chemrxiv_record({"title": ["No DOI"]}))

    def test_iter_crossref_works_paginates_with_next_cursor(self):
        page1 = MagicMock(status_code=200, headers={})
        page1.json.return_value = {
            "message": {
                "total-results": 3,
                "next-cursor": "CURSOR-2",
                "items": [{"DOI": "10.26434/chemrxiv.1/v1"}],
            }
        }
        page2 = MagicMock(status_code=200, headers={})
        page2.json.return_value = {
            "message": {
                "total-results": 3,
                "items": [{"DOI": "10.26434/chemrxiv.2/v1"}, {"DOI": "10.26434/chemrxiv.3/v1"}],
            }
        }
        with patch.object(self.mod.requests, "get", side_effect=[page1, page2]) as mock_get:
            items = list(self.mod.iter_crossref_works(
                start_day=datetime.date(2026, 12, 14),
                end_day=datetime.date(2026, 12, 15),
                mailto="user@example.com",
            ))
        self.assertEqual(len(items), 3)
        p1 = mock_get.call_args_list[0].kwargs["params"]
        self.assertEqual(
            p1["filter"],
            "from-created-date:2026-12-14,until-created-date:2026-12-15,type:posted-content",
        )
        self.assertEqual(p1["cursor"], "*")
        self.assertEqual(p1["sort"], "created")
        self.assertEqual(p1["order"], "asc")
        self.assertEqual(p1["mailto"], "user@example.com")
        p2 = mock_get.call_args_list[1].kwargs["params"]
        self.assertEqual(p2["cursor"], "CURSOR-2")

    def test_iter_crossref_works_honors_retry_after_on_429(self):
        limited = MagicMock(status_code=429, headers={"Retry-After": "3"}, text="rate limited")
        ok = MagicMock(status_code=200, headers={})
        ok.json.return_value = {"message": {"total-results": 0, "items": []}}
        with patch.object(self.mod.requests, "get", side_effect=[limited, ok]), patch.object(
            self.mod.time, "sleep"
        ) as mock_sleep:
            items = list(self.mod.iter_crossref_works(
                start_day=datetime.date(2026, 12, 14),
                end_day=datetime.date(2026, 12, 15),
            ))
        self.assertEqual(items, [])
        mock_sleep.assert_called_with(3.0)

    def test_iter_crossref_works_fails_fast_on_400(self):
        bad = MagicMock(status_code=400, text="invalid filter")
        with patch.object(self.mod.requests, "get", return_value=bad) as mock_get:
            with self.assertRaisesRegex(RuntimeError, "参数错误"):
                list(self.mod.iter_crossref_works(
                    start_day=datetime.date(2026, 12, 14),
                    end_day=datetime.date(2026, 12, 15),
                ))
        self.assertEqual(mock_get.call_count, 1)

    def test_fetch_chemrxiv_metadata_incremental_lookback_and_dedup(self):
        today = datetime.datetime.now(datetime.timezone.utc).date()
        created_day = today.isoformat()
        items = [
            _crossref_item(doi="10.26434/chemrxiv.100/v1", created=f"{created_day}T01:00:00Z"),
            _crossref_item(doi="10.26434/chemrxiv.101/v1", created=f"{created_day}T02:00:00Z"),
        ]
        with tempfile.TemporaryDirectory() as tmp:
            state_file = str(pathlib.Path(tmp) / "chemrxiv_seen.json")
            out1 = str(pathlib.Path(tmp) / "run1.json")
            out2 = str(pathlib.Path(tmp) / "run2.json")

            with patch.object(self.mod, "iter_crossref_works", return_value=iter(items)) as mock_iter:
                count1 = self.mod.fetch_chemrxiv_metadata(
                    days=9, output_file=out1, state_file=state_file, mailto="user@example.com"
                )
            self.assertEqual(count1, 2)
            self.assertEqual(mock_iter.call_args.kwargs["mailto"], "user@example.com")
            saved = json.loads(pathlib.Path(state_file).read_text(encoding="utf-8"))
            self.assertEqual(saved["latest_created_at"], f"{created_day}T02:00:00+00:00")
            self.assertEqual(saved["ids"], ["chemrxiv-100-v1", "chemrxiv-101-v1"])

            # 第二次运行：相同记录被 seen_ids 去重，且游标起点回看 1 天防漏
            with patch.object(self.mod, "iter_crossref_works", return_value=iter(items)) as mock_iter2:
                count2 = self.mod.fetch_chemrxiv_metadata(
                    days=9, output_file=out2, state_file=state_file
                )
            self.assertEqual(count2, 0)
            expected_start = today - datetime.timedelta(days=1)
            self.assertEqual(mock_iter2.call_args.kwargs["start_day"], expected_start)
            self.assertEqual(json.loads(pathlib.Path(out2).read_text(encoding="utf-8")), [])

            # 强制全量回补：忽略 seen 状态，重新拿到 2 篇
            with patch.object(self.mod, "iter_crossref_works", return_value=iter(items)):
                count3 = self.mod.fetch_chemrxiv_metadata(
                    days=9, output_file=out2, ignore_seen=True, state_file=state_file
                )
            self.assertEqual(count3, 2)


if __name__ == "__main__":
    unittest.main()
