from datetime import datetime, timedelta, timezone
import json
from pathlib import Path
from types import SimpleNamespace
import tempfile
import unittest
from unittest.mock import patch

import yaml

from scripts.collection.collect_papers import (
    CollectionError,
    PaperCollector,
    main,
    score_relevance,
    write_report,
)
from scripts.search_strategy import SearchTopic


NOW = datetime(2026, 8, 4, 12, 0, tzinfo=timezone.utc)


class FakeBackend:
    def __init__(self, results=None, failures=None):
        self.results = results or {}
        self.failures = failures or {}
        self.calls = []

    def search(self, topic, max_results):
        self.calls.append((topic.name, max_results))
        if topic.name in self.failures:
            raise RuntimeError(self.failures[topic.name])
        return self.results.get(topic.name, [])[:max_results]


def fake_result(
    arxiv_id,
    title,
    summary,
    *,
    days_old=1,
    categories=None,
    version=1,
    journal_ref=None,
):
    published = NOW - timedelta(days=days_old)
    return SimpleNamespace(
        entry_id=f"https://arxiv.org/abs/{arxiv_id}v{version}",
        pdf_url=f"https://arxiv.org/pdf/{arxiv_id}v{version}",
        title=title,
        summary=summary,
        authors=["Ada Ocean", "Lin Current"],
        categories=categories or ["physics.ao-ph", "cs.LG"],
        primary_category=(categories or ["physics.ao-ph"])[0],
        published=published,
        updated=published + timedelta(hours=3),
        journal_ref=journal_ref,
        doi=None,
    )


class RelevanceScoringTests(unittest.TestCase):
    def test_accepts_ocean_ai_forecast(self):
        decision = score_relevance(
            "Ocean forecasting with graph neural networks",
            "A deep learning model predicts sea surface temperature.",
            ["cs.LG"],
        )
        self.assertTrue(decision.accepted)
        self.assertGreaterEqual(decision.score, 8)
        self.assertTrue(any(reason.startswith("ocean:") for reason in decision.reasons))

    def test_rejects_non_ocean_assimilation(self):
        decision = score_relevance(
            "Deep learning data assimilation for atmospheric forecasts",
            "An ensemble Kalman method for weather prediction.",
            ["physics.ao-ph"],
        )
        self.assertFalse(decision.accepted)
        self.assertEqual(decision.rejection, "missing-strong-ocean-signal")

    def test_rejects_marine_biology_but_keeps_ocean_radar(self):
        biology = score_relevance(
            "Deep learning for marine fish classification",
            "Marine biology and fish species monitoring with neural networks.",
        )
        radar = score_relevance(
            "X-band radar reconstruction of ocean waves",
            "A neural network predicts coastal ocean wave height from radar observations.",
            ["physics.ao-ph"],
        )
        self.assertFalse(biology.accepted)
        self.assertTrue(radar.accepted)


class CollectorTests(unittest.TestCase):
    def test_query_offset_and_limit_select_a_batch(self):
        topics = [
            SearchTopic("one", "all:ocean"),
            SearchTopic("two", "all:forecast"),
            SearchTopic("three", "all:neural"),
        ]
        backend = FakeBackend()
        with tempfile.TemporaryDirectory() as temp_dir:
            collector = PaperCollector(
                papers_dir=Path(temp_dir) / "papers",
                search_backend=backend,
                now=NOW,
            )
            result = collector.run(
                dry_run=True,
                topics=topics,
                query_offset=1,
                query_limit=1,
            )

        self.assertEqual(backend.calls, [("two", 25)])
        self.assertEqual(result.configuration["query_offset"], 1)
        self.assertEqual(result.configuration["query_limit"], 1)

    def test_empty_query_window_is_fatal(self):
        backend = FakeBackend()
        with tempfile.TemporaryDirectory() as temp_dir:
            collector = PaperCollector(
                papers_dir=Path(temp_dir) / "papers",
                search_backend=backend,
                now=NOW,
            )
            with self.assertRaises(CollectionError) as raised:
                collector.run(
                    dry_run=True,
                    topics=[SearchTopic("only", "all:ocean")],
                    query_offset=1,
                )

        self.assertIn("查询范围为空", str(raised.exception))
        self.assertFalse(backend.calls)

    def test_aggregates_all_topics_and_deduplicates_versions(self):
        topics = [
            SearchTopic("core", 'all:"ocean"', priority=2),
            SearchTopic("forecast", 'all:"forecast"', priority=1),
        ]
        shared_v1 = fake_result(
            "2608.00001",
            "Neural ocean state estimation",
            "Deep learning data assimilation reconstructs ocean circulation.",
            version=1,
        )
        shared_v3 = fake_result(
            "2608.00001",
            "Neural ocean state estimation",
            "Deep learning data assimilation reconstructs ocean circulation.",
            version=3,
        )
        second = fake_result(
            "2608.00002",
            "Graph neural ocean forecast",
            "A graph neural network predicts sea surface height.",
        )
        irrelevant = fake_result(
            "2608.00003",
            "Marine fish recognition",
            "Marine biology fish species classification with deep learning.",
        )
        old = fake_result(
            "2501.00004",
            "Deep learning ocean forecast",
            "A neural network forecasts ocean circulation.",
            days_old=300,
        )
        backend = FakeBackend(
            {
                "core": [shared_v1, irrelevant],
                "forecast": [shared_v3, second, old],
            }
        )

        with tempfile.TemporaryDirectory() as temp_dir:
            papers_dir = Path(temp_dir) / "papers"
            collector = PaperCollector(
                max_results=2,
                min_score=8,
                lookback_days=30,
                papers_dir=papers_dir,
                search_backend=backend,
                now=NOW,
            )
            result = collector.run(dry_run=True, topics=topics, max_per_query=10)

            self.assertEqual(result.candidate_count, 2)
            self.assertEqual(len(result.selected), 2)
            shared = next(item for item in result.selected if item.paper.arxiv_id == "2608.00001")
            self.assertEqual(shared.matched_queries, {"core", "forecast"})
            self.assertEqual(result.query_stats[0].rejected, 1)
            self.assertEqual(
                result.query_stats[0].rejection_reasons,
                {"excluded:marine biology": 1},
            )
            self.assertEqual(result.query_stats[1].outside_lookback, 1)
            self.assertEqual(result.query_stats[1].duplicate_candidates, 1)
            self.assertFalse(papers_dir.exists())
            self.assertEqual(backend.calls, [("core", 10), ("forecast", 10)])

    def test_saves_complete_auditable_candidate(self):
        topic = SearchTopic("core", 'all:"ocean"', priority=2)
        long_abstract = (
            "Deep learning data assimilation forecasts ocean circulation and sea surface height. "
            + "Complete abstract content " * 40
        )
        backend = FakeBackend(
            {
                "core": [
                    fake_result(
                        "2608.00123",
                        "Auditable neural ocean forecast",
                        long_abstract,
                    )
                ]
            }
        )

        with tempfile.TemporaryDirectory() as temp_dir:
            root = Path(temp_dir)
            collector = PaperCollector(
                max_results=1,
                papers_dir=root / "papers",
                search_backend=backend,
                now=NOW,
            )
            result = collector.run(dry_run=False, topics=[topic])
            abstract_path = root / "papers" / "2026" / "2608.00123" / "abstract.md"
            content = abstract_path.read_text(encoding="utf-8")
            metadata = yaml.safe_load(content.split("---", 2)[1])

            self.assertEqual(result.saved, 1)
            self.assertEqual(metadata["venue"], "arXiv")
            self.assertEqual(metadata["read_status"], "unread")
            self.assertEqual(metadata["review_status"], "pending")
            self.assertEqual(metadata["discovery_source"], "automated_arxiv")
            self.assertIn(metadata["task"], {"assimilation", "forecast", "assimilation-forecast"})
            self.assertTrue(metadata["method_categories"])
            self.assertTrue(metadata["application_categories"])
            self.assertTrue(metadata["method_tags"])
            self.assertTrue(metadata["application_tags"])
            self.assertIn("relevance_score", metadata)
            self.assertIn(long_abstract.strip(), content)
            self.assertGreater(len(content.split("## 原始摘要\n\n", 1)[1].split("\n\n##", 1)[0]), 500)
            self.assertIn("尚未人工精读", content)

            report_path = root / "collection-report.json"
            write_report(result, report_path)
            report = json.loads(report_path.read_text(encoding="utf-8"))
            self.assertEqual(report["selected_count"], 1)
            self.assertEqual(report["saved"], 1)

    def test_skips_candidates_rejected_by_human_review(self):
        topic = SearchTopic("core", 'all:"ocean"')
        rejected = fake_result(
            "2608.00999",
            "Rejected neural ocean forecast",
            "Deep learning predicts ocean circulation.",
        )
        backend = FakeBackend({"core": [rejected]})

        with tempfile.TemporaryDirectory() as temp_dir:
            root = Path(temp_dir)
            decisions = root / "review_decisions.json"
            decisions.write_text(
                json.dumps(
                    {
                        "version": 1,
                        "rejected": [
                            {
                                "arxiv_id": "2608.00999",
                                "reason": "out of scope",
                                "decided_at": "2026-08-04",
                            }
                        ],
                    }
                ),
                encoding="utf-8",
            )
            collector = PaperCollector(
                papers_dir=root / "papers",
                review_decisions_file=decisions,
                search_backend=backend,
                now=NOW,
            )
            result = collector.run(dry_run=True, topics=[topic])

        self.assertEqual(result.candidate_count, 0)
        self.assertEqual(result.query_stats[0].review_rejected, 1)
        self.assertEqual(result.to_dict()["query_totals"]["review_rejected"], 1)

    def test_all_query_failures_are_fatal(self):
        topics = [
            SearchTopic("one", "all:ocean"),
            SearchTopic("two", "all:forecast"),
        ]
        backend = FakeBackend(failures={"one": "timeout", "two": "service unavailable"})
        with tempfile.TemporaryDirectory() as temp_dir:
            collector = PaperCollector(
                papers_dir=Path(temp_dir) / "papers",
                search_backend=backend,
                now=NOW,
            )
            with self.assertRaises(CollectionError) as raised:
                collector.run(dry_run=True, topics=topics)

        self.assertIn("全部 arXiv 查询失败", str(raised.exception))
        self.assertTrue(raised.exception.result.fatal_error)

    def test_partial_query_failure_keeps_successful_results(self):
        topics = [SearchTopic("good", "all:ocean"), SearchTopic("bad", "all:forecast")]
        backend = FakeBackend(
            results={
                "good": [
                    fake_result(
                        "2608.00456",
                        "Neural ocean forecast",
                        "Deep learning predicts ocean circulation.",
                    )
                ]
            },
            failures={"bad": "rate limited"},
        )
        with tempfile.TemporaryDirectory() as temp_dir:
            collector = PaperCollector(
                max_results=1,
                papers_dir=Path(temp_dir) / "papers",
                search_backend=backend,
                now=NOW,
            )
            result = collector.run(dry_run=True, topics=topics)

        self.assertEqual(len(result.selected), 1)
        self.assertEqual(result.query_stats[1].status, "error")
        self.assertFalse(result.fatal_error)

    def test_dependency_failure_still_writes_report(self):
        with tempfile.TemporaryDirectory() as temp_dir:
            report_path = Path(temp_dir) / "report.json"
            with patch(
                "scripts.collection.collect_papers.ArxivSearchBackend",
                side_effect=RuntimeError("dependency unavailable"),
            ):
                exit_code = main(["--dry-run", "--report", str(report_path)])

            report = json.loads(report_path.read_text(encoding="utf-8"))
            self.assertEqual(exit_code, 2)
            self.assertEqual(report["fatal_error"], "dependency unavailable")


if __name__ == "__main__":
    unittest.main()
