import json
from datetime import date
from pathlib import Path
import tempfile
import unittest

import yaml

from scripts.collection.review_candidate import approve_candidate, reject_candidate


def candidate_content(arxiv_id="2608.00123"):
    return f"""---
title: Candidate paper
arXiv: '{arxiv_id}'
authors:
- Example Author
year: 2026
source: arXiv
venue: arXiv
method_tags:
- GNN
application_tags:
- SST
read_status: unread
review_status: pending
discovery_source: automated_arxiv
---

# Candidate paper

## 一句话总结（TL;DR）

> 自动收集候选，尚未人工精读。原始摘要首句：Example.

## 原始摘要

Example abstract.
"""


class ReviewCandidateTests(unittest.TestCase):
    def test_approve_requires_and_applies_reviewed_summary(self):
        with tempfile.TemporaryDirectory() as temp_dir:
            path = Path(temp_dir) / "abstract.md"
            path.write_text(candidate_content(), encoding="utf-8")
            with self.assertRaises(ValueError):
                approve_candidate(
                    path,
                    reviewer="",
                    summary="已完成人工审核。",
                    apply=True,
                )
            with self.assertRaises(ValueError):
                approve_candidate(path, reviewer="reviewer", apply=True)

            approve_candidate(
                path,
                reviewer="reviewer",
                summary="该论文使用图神经网络进行海温预测。",
                apply=True,
            )
            content = path.read_text(encoding="utf-8")
            metadata = yaml.safe_load(content.split("---", 2)[1])

        self.assertEqual(metadata["review_status"], "approved")
        self.assertEqual(metadata["reviewed_by"], "reviewer")
        self.assertEqual(metadata["reviewed_at"], date.today().isoformat())
        self.assertNotIn("尚未人工精读", content)
        self.assertIn("该论文使用图神经网络进行海温预测。", content)

    def test_reject_records_decision_and_removes_candidate(self):
        with tempfile.TemporaryDirectory() as temp_dir:
            root = Path(temp_dir)
            paper_dir = root / "papers" / "2026" / "2608.00123"
            paper_dir.mkdir(parents=True)
            path = paper_dir / "abstract.md"
            path.write_text(candidate_content(), encoding="utf-8")
            decisions_path = root / "review_decisions.json"

            reject_candidate(
                path,
                decisions_path,
                reason="主题超出范围",
                reviewer="reviewer",
                apply=True,
            )
            decisions = json.loads(decisions_path.read_text(encoding="utf-8"))
            self.assertFalse(path.exists())

        self.assertEqual(decisions["rejected"][0]["arxiv_id"], "2608.00123")
        self.assertEqual(decisions["rejected"][0]["reason"], "主题超出范围")
        self.assertEqual(decisions["rejected"][0]["reviewed_by"], "reviewer")


if __name__ == "__main__":
    unittest.main()
