import datetime
import importlib.util
import json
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


class FetchOpenAlexTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        root = pathlib.Path(__file__).resolve().parents[1]
        src_dir = root / "src"
        if str(src_dir) not in sys.path:
            sys.path.insert(0, str(src_dir))
        cls.mod = _load_module(
            "fetch_openalex_mod",
            src_dir / "maintain" / "fetchers" / "fetch_openalex.py",
        )

    def test_reconstruct_abstract_orders_positions_and_handles_missing(self):
        inverted = {
            "catalysis": [3],
            "For": [0],
            "efficient": [2],
            "water": [4],
            "splitting": [5],
            "is": [1],
        }
        self.assertEqual(
            self.mod.reconstruct_abstract(inverted),
            "For is efficient catalysis water splitting",
        )
        self.assertEqual(self.mod.reconstruct_abstract(None), "")
        self.assertEqual(self.mod.reconstruct_abstract({}), "")
        self.assertEqual(self.mod.reconstruct_abstract({"bad": "not-a-list"}), "")

    def test_normalize_openalex_record_full(self):
        raw = {
            "id": "https://openalex.org/W7240071559",
            "doi": "https://doi.org/10.1021/jacs.6c19718",
            "title": "A Test JACS Paper",
            "publication_date": "2026-12-08",
            "abstract_inverted_index": {"Hello": [0], "world": [1]},
            "authorships": [
                {"author": {"display_name": "Ada Lovelace"}},
                {"author": {"display_name": "Alan Turing"}},
                {"author": {"display_name": "Ada Lovelace"}},
            ],
            "primary_location": {
                "source": {"display_name": "Journal of the American Chemical Society"},
            },
            "primary_topic": {"display_name": "Catalysis"},
            "topics": [{"display_name": "Catalysis"}, {"display_name": "Electrochemistry"}],
            "best_oa_location": {"pdf_url": "https://example.org/oa.pdf"},
        }
        rec = self.mod.normalize_openalex_record(raw)
        self.assertIsNotNone(rec)
        self.assertEqual(rec["id"], "openalex-W7240071559")
        self.assertEqual(rec["source"], "openalex")
        self.assertEqual(rec["source_paper_id"], "W7240071559")
        self.assertEqual(rec["doi"], "10.1021/jacs.6c19718")
        self.assertEqual(rec["link"], "https://doi.org/10.1021/jacs.6c19718")
        self.assertEqual(rec["abstract"], "Hello world")
        self.assertEqual(rec["authors"], ["Ada Lovelace", "Alan Turing"])
        self.assertEqual(rec["primary_category"], "Journal of the American Chemical Society")
        self.assertEqual(
            rec["categories"],
            ["Journal of the American Chemical Society", "Catalysis", "Electrochemistry"],
        )
        self.assertEqual(rec["published"], "2026-12-08T00:00:00+00:00")
        self.assertEqual(rec["pdf_url"], "https://example.org/oa.pdf")

    def test_normalize_openalex_record_allows_missing_abstract_and_doi(self):
        raw = {
            "id": "https://openalex.org/W123",
            "title": "Title Only Science Paper",
            "publication_date": "2026-12-01",
            "abstract_inverted_index": None,
            "primary_location": {"source": {"display_name": "Science"}},
        }
        rec = self.mod.normalize_openalex_record(raw)
        self.assertIsNotNone(rec)
        self.assertEqual(rec["abstract"], "")
        self.assertIsNone(rec["doi"])
        self.assertIsNone(rec["pdf_url"])
        self.assertEqual(rec["link"], "https://openalex.org/W123")

        # 无标题或缺 ID 的记录应被丢弃
        self.assertIsNone(self.mod.normalize_openalex_record({"id": "https://openalex.org/W1"}))
        self.assertIsNone(self.mod.normalize_openalex_record({"title": "No ID"}))

    def test_resolve_journals_defaults_and_override(self):
        journals = self.mod.resolve_journals({})
        self.assertEqual(len(journals), 11)
        self.assertEqual(journals[0]["name"], "Nature")
        by_name = {j["name"]: j["issns"] for j in journals}
        self.assertEqual(
            by_name["Journal of Chemical Information and Modeling"],
            ["1549-9596", "1549-960X"],
        )
        self.assertEqual(by_name["Nature Communications"], ["2041-1723"])
        self.assertEqual(by_name["Physical Chemistry Chemical Physics"], ["1463-9076", "1463-9084"])

        overridden = self.mod.resolve_journals({}, issns_override="0028-0836, 0002-7863")
        self.assertEqual(self.mod.collect_issns(overridden), ["0028-0836", "0002-7863"])

    def test_iter_openalex_works_uses_or_pipe_and_paginates(self):
        from unittest.mock import MagicMock

        page1 = MagicMock(status_code=200)
        page1.json.return_value = {
            "meta": {"count": 2, "next_cursor": "CURSOR2"},
            "results": [{"id": "https://openalex.org/W1"}],
        }
        page2 = MagicMock(status_code=200)
        page2.json.return_value = {
            "meta": {"count": 2, "next_cursor": None},
            "results": [{"id": "https://openalex.org/W2"}],
        }
        with patch.object(self.mod.requests, "get", side_effect=[page1, page2]) as mock_get:
            items = list(self.mod.iter_openalex_works(
                issns=["0028-0836", "1476-4687"],
                start_day=datetime.date(2026, 12, 1),
                end_day=datetime.date(2026, 12, 14),
            ))
        self.assertEqual([x["id"] for x in items], ["https://openalex.org/W1", "https://openalex.org/W2"])
        first_filter = mock_get.call_args_list[0].kwargs["params"]["filter"]
        self.assertEqual(
            first_filter,
            "locations.source.issn:0028-0836|1476-4687,from_publication_date:2026-12-01,to_publication_date:2026-12-14",
        )
        self.assertEqual(mock_get.call_args_list[1].kwargs["params"]["cursor"], "CURSOR2")

    def test_iter_openalex_works_sends_api_key_and_select(self):
        from unittest.mock import MagicMock

        ok = MagicMock(status_code=200, headers={"X-RateLimit-Remaining-USD": "0.99"})
        ok.json.return_value = {"meta": {"count": 0, "next_cursor": None}, "results": []}
        with patch.object(self.mod.requests, "get", return_value=ok) as mock_get:
            list(self.mod.iter_openalex_works(
                issns=["0028-0836"],
                start_day=datetime.date(2026, 12, 1),
                end_day=datetime.date(2026, 12, 14),
                api_key="oa_test_key",
            ))
        params = mock_get.call_args.kwargs["params"]
        self.assertEqual(params["api_key"], "oa_test_key")
        self.assertIn("abstract_inverted_index", params["select"])
        self.assertNotIn("referenced_works", params["select"])
        self.assertEqual(params["per-page"], 100)

    def test_iter_openalex_works_daily_budget_fails_fast(self):
        from unittest.mock import MagicMock

        limited = MagicMock(status_code=429, headers={}, text='{"reason":"daily_budget"}')
        limited.json.return_value = {"reason": "daily_budget"}
        with patch.object(self.mod.requests, "get", return_value=limited) as mock_get:
            with self.assertRaisesRegex(RuntimeError, "daily_budget"):
                list(self.mod.iter_openalex_works(
                    issns=["0028-0836"],
                    start_day=datetime.date(2026, 12, 1),
                    end_day=datetime.date(2026, 12, 14),
                ))
        self.assertEqual(mock_get.call_count, 1)

    def test_iter_openalex_works_honors_retry_after_on_429(self):
        from unittest.mock import MagicMock

        limited = MagicMock(status_code=429, headers={"Retry-After": "2"}, text="rate limited")
        limited.json.return_value = {"reason": "requests_per_second"}
        ok = MagicMock(status_code=200, headers={})
        ok.json.return_value = {"meta": {"count": 1}, "results": [{"id": "https://openalex.org/W9"}]}
        with patch.object(self.mod.requests, "get", side_effect=[limited, ok]), patch.object(
            self.mod.time, "sleep"
        ) as mock_sleep:
            items = list(self.mod.iter_openalex_works(
                issns=["0028-0836"],
                start_day=datetime.date(2026, 12, 1),
                end_day=datetime.date(2026, 12, 14),
            ))
        self.assertEqual(len(items), 1)
        mock_sleep.assert_called_with(2.0)

    def test_iter_openalex_works_fails_fast_on_400(self):
        from unittest.mock import MagicMock

        bad = MagicMock(status_code=400, text="invalid filter")
        with patch.object(self.mod.requests, "get", return_value=bad) as mock_get:
            with self.assertRaisesRegex(RuntimeError, "参数错误"):
                list(self.mod.iter_openalex_works(
                    issns=["bad"],
                    start_day=datetime.date(2026, 12, 1),
                    end_day=datetime.date(2026, 12, 14),
                ))
        self.assertEqual(mock_get.call_count, 1)

    def test_fetch_openalex_metadata_incremental_dedup_and_state(self):
        today = datetime.datetime.now(datetime.timezone.utc).date()
        day1 = (today - datetime.timedelta(days=1)).isoformat()
        day2 = today.isoformat()
        records = [
            {
                "id": "https://openalex.org/W1",
                "title": "Paper One",
                "publication_date": day1,
                "doi": "https://doi.org/10.1021/one",
            },
            {
                "id": "https://openalex.org/W2",
                "title": "Paper Two Without Abstract",
                "publication_date": day2,
                "abstract_inverted_index": None,
            },
        ]
        with tempfile.TemporaryDirectory() as tmp:
            state_file = str(pathlib.Path(tmp) / "openalex_seen.json")
            out1 = str(pathlib.Path(tmp) / "run1.json")
            out2 = str(pathlib.Path(tmp) / "run2.json")

            with patch.object(self.mod, "iter_openalex_works", return_value=iter(records)):
                count1 = self.mod.fetch_openalex_metadata(
                    days=3, output_file=out1, state_file=state_file
                )
            self.assertEqual(count1, 2)
            saved = json.loads(pathlib.Path(state_file).read_text(encoding="utf-8"))
            self.assertEqual(saved["latest_published_date"], day2)
            self.assertEqual(saved["ids"], ["openalex-W1", "openalex-W2"])

            # 第二次运行：相同记录被 seen_ids 去重，无新增
            with patch.object(self.mod, "iter_openalex_works", return_value=iter(records)):
                count2 = self.mod.fetch_openalex_metadata(
                    days=3, output_file=out2, state_file=state_file
                )
            self.assertEqual(count2, 0)
            self.assertEqual(json.loads(pathlib.Path(out2).read_text(encoding="utf-8")), [])

            # 强制回溯：忽略 seen 状态，重新拿到 2 篇
            with patch.object(self.mod, "iter_openalex_works", return_value=iter(records)):
                count3 = self.mod.fetch_openalex_metadata(
                    days=3, output_file=out2, ignore_seen=True, state_file=state_file
                )
            self.assertEqual(count3, 2)


if __name__ == "__main__":
    unittest.main()
