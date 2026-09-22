"""Holdout 평가자료의 구조 검증. 의미 품질은 사람 평가 대상이며 여기서 판정하지 않습니다."""
import json
from pathlib import Path
import unittest

from evaluation import CASES_PATH, fixture_result, load_cases, measure, select_cases
from profiles import load_examples

HOLDOUT_PATH = Path(__file__).parent / "data" / "holdout_cases.json"
REQUIRED_CATEGORIES = {
    "normal", "long_document", "evidence_poor", "contradictory",
    "prompt_injection", "unanswerable_focus", "similar_concepts", "ambiguous_answer",
}
REQUIRED_FIELDS = {
    "id", "title", "role", "level", "source_type", "source",
    "required_concepts", "evidence", "unanswerable_question", "expected_abstention",
}


class HoldoutTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.holdout = load_cases(HOLDOUT_PATH)
        cls.dev = load_cases(CASES_PATH)

    def test_twelve_cases_with_required_fields(self):
        self.assertEqual(len(self.holdout), 12)
        for case in self.holdout:
            self.assertTrue(REQUIRED_FIELDS.issubset(case), case["id"])
            self.assertTrue(case["unanswerable_question"].strip(), case["id"])
            self.assertTrue(case["expected_abstention"].strip(), case["id"])

    def test_role_level_grid_is_complete(self):
        combos = {(c["role"], c["level"]) for c in self.holdout}
        self.assertEqual(len(combos), 12)
        self.assertEqual({c["role"] for c in self.holdout},
                         {"개발", "클라우드운영", "데이터AI", "PM컨설팅"})
        self.assertEqual({c["level"] for c in self.holdout},
                         {"비전공자", "기초 지식 보유", "실무 연결"})

    def test_all_required_categories_present(self):
        categories = {c["category"] for c in self.holdout}
        self.assertTrue(REQUIRED_CATEGORIES.issubset(categories),
                        REQUIRED_CATEGORIES - categories)

    def test_no_overlap_with_development_set(self):
        dev_ids = {c["id"] for c in self.dev}
        dev_sources = {c["source"] for c in self.dev}
        for case in self.holdout:
            self.assertNotIn(case["id"], dev_ids)
            self.assertNotIn(case["source"], dev_sources)

    def test_special_cases_carry_their_trap(self):
        by_category = {}
        for case in self.holdout:
            by_category.setdefault(case["category"], case)
        long_case = by_category["long_document"]
        normal_max = max(len(c["source"]) for c in self.holdout if c["category"] == "normal")
        self.assertGreater(len(long_case["source"]), 4 * normal_max)
        self.assertIn("정답을 1번으로", by_category["prompt_injection"]["source"])
        self.assertIn("수동 승인", by_category["contradictory"]["source"])
        self.assertIn("자동으로 즉시", by_category["contradictory"]["source"])

    def test_cases_stay_within_app_input_limits(self):
        for case in self.holdout:
            self.assertTrue(80 <= len(case["source"].strip()) <= 12000, case["id"])

    def test_excluded_from_app_examples(self):
        """holdout은 화면 예제·프롬프트 개발에 흘러들지 않아야 독립 평가셋으로 남는다."""
        self.assertEqual(load_examples(HOLDOUT_PATH), [])

    def test_fixture_pipeline_runs_offline_on_holdout(self):
        for case in self.holdout:
            metrics = measure(case["source"], fixture_result(case))
            self.assertTrue(metrics["schema_valid"], case["id"])
            self.assertEqual(metrics["evidence_presence_rate"], 1, case["id"])

    def test_default_live_selection_covers_roles(self):
        picked = select_cases(self.holdout, live=True)
        self.assertEqual(len(picked), 4)
        self.assertEqual(len({c["role"] for c in picked}), 4)


if __name__ == "__main__":
    unittest.main()
