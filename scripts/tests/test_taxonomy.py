import json
from collections import Counter
from pathlib import Path
import unittest

from scripts.site_generation.generate_hierarchy_pages import heading_anchor
from scripts.site_generation.taxonomy import (
    APPLICATION_CATEGORIES,
    METHOD_CATEGORIES,
    TASK_CATEGORIES,
    classify_applications,
    classify_methods,
    classify_task,
)


PROJECT_ROOT = Path(__file__).resolve().parents[2]


class TaxonomyTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        data = json.loads(
            (PROJECT_ROOT / "_data" / "papers.json").read_text(encoding="utf-8")
        )
        cls.papers = data["papers"]
        cls.by_arxiv = {paper["arxiv"]: paper for paper in cls.papers}

    def test_task_categories_are_an_exhaustive_partition(self):
        known_keys = {category.key for category in TASK_CATEGORIES}
        assignments = [classify_task(paper).key for paper in self.papers]

        self.assertEqual(len(assignments), len(self.papers))
        self.assertTrue(set(assignments) <= known_keys)
        self.assertEqual(sum(Counter(assignments).values()), len(self.papers))
        self.assertTrue(known_keys <= set(assignments))

    def test_method_and_application_categories_cover_every_paper(self):
        known_method_keys = {category.key for category in METHOD_CATEGORIES}
        known_application_keys = {category.key for category in APPLICATION_CATEGORIES}
        assigned_method_keys = set()
        assigned_application_keys = set()

        for paper in self.papers:
            with self.subTest(arxiv=paper["arxiv"]):
                methods = classify_methods(paper)
                applications = classify_applications(paper)
                self.assertGreaterEqual(len(methods), 1)
                self.assertGreaterEqual(len(applications), 1)
                method_keys = {category.key for category in methods}
                application_keys = {category.key for category in applications}
                assigned_method_keys.update(method_keys)
                assigned_application_keys.update(application_keys)
                self.assertTrue(method_keys <= known_method_keys)
                self.assertTrue(
                    application_keys <= known_application_keys
                )

        self.assertEqual(assigned_method_keys, known_method_keys)
        self.assertEqual(assigned_application_keys, known_application_keys)

    def test_task_classifier_uses_research_goal_instead_of_method_name(self):
        expected = {
            "2503.19160": "assimilation",
            "2510.17756": "forecast",
            "2603.14115": "assimilation-forecast",
            "2201.05624": "foundations",
        }

        for arxiv_id, task_key in expected.items():
            with self.subTest(arxiv=arxiv_id):
                self.assertEqual(classify_task(self.by_arxiv[arxiv_id]).key, task_key)

    def test_generated_indexes_match_taxonomy_membership(self):
        task_index = (PROJECT_ROOT / "papers" / "by-task.md").read_text(
            encoding="utf-8"
        )
        method_index = (PROJECT_ROOT / "papers" / "by-method.md").read_text(
            encoding="utf-8"
        )
        application_index = (
            PROJECT_ROOT / "papers" / "by-application.md"
        ).read_text(encoding="utf-8")

        for paper in self.papers:
            relative_path = paper["path"].removeprefix("papers/")
            note_link = f"./{relative_path}/abstract.md"
            with self.subTest(arxiv=paper["arxiv"]):
                self.assertEqual(task_index.count(note_link), 1)
                self.assertEqual(
                    method_index.count(note_link),
                    len(classify_methods(paper)),
                )
                self.assertEqual(
                    application_index.count(note_link),
                    len(classify_applications(paper)),
                )

    def test_generated_heading_anchors_remove_punctuation(self):
        self.assertEqual(heading_anchor("环流、流场与涡旋"), "环流流场与涡旋")
        self.assertEqual(heading_anchor("ENSO 与气候变率"), "enso-与气候变率")


if __name__ == "__main__":
    unittest.main()
