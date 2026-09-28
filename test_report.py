"""복습 확인 리포트(자기설명→공유 증빙) 흐름의 offline 검증."""
import unittest

from core import SAMPLE, build_report, generate
from app import check, make_report


class ReportTests(unittest.TestCase):
    def setUp(self):
        self.result = generate(SAMPLE)

    def test_report_contains_score_summary_and_disclaimer(self):
        report = build_report(self.result, "API는 프로그램끼리의 약속이고, 환각 때문에 결과를 검증해야 한다.", [0, 2, 1])
        for expected in ["3/3", "O O O", "내 말로 한 줄 요약", "공식 평가 기록이 아닙니다", "검수 요청", "샘플 데모"]:
            self.assertIn(expected, report)

    def test_report_requires_real_summary(self):
        for bad in ["", "  ", "네", "가" * 201]:
            with self.assertRaisesRegex(ValueError, "한 줄 요약"):
                build_report(self.result, bad, [0, 2, 1])

    def test_report_requires_complete_answers(self):
        with self.assertRaises(ValueError):
            build_report(self.result, "요약은 충분히 길게 썼습니다.", [0])

    def test_check_reveals_wrapup_flow_only_on_success(self):
        html, summary_upd, button_upd, report_upd, *radio_upds = check(self.result, 0, 2, 1)
        self.assertIn("3 / 3", html)
        self.assertTrue(summary_upd["visible"] and button_upd["visible"])
        self.assertFalse(report_upd["visible"])
        # 채점 성공 시 라디오 잠금 — 해설 열람 후 답 변경으로 만점 리포트를 만드는 조작 차단
        # 개수 단언이 없으면 radio_upds가 비었을 때 all([])이 True라서 잠금이 없어도 통과한다
        self.assertEqual(len(radio_upds), 3)
        self.assertTrue(all(u.get("interactive") is False for u in radio_upds))
        html, summary_upd, button_upd, report_upd, *radio_upds = check(self.result, 0)
        self.assertIn("모두 선택", html)
        self.assertFalse(summary_upd["visible"])
        self.assertEqual(len(radio_upds), 3)
        self.assertTrue(all("interactive" not in u for u in radio_upds))

    def test_server_rejects_answers_changed_after_grading(self):
        # UI 잠금을 우회해 서버 함수에 정답을 직접 넘겨도 채점 때의 답으로만 리포트가 나와야 한다
        correct = [q["answer"] for q in self.result["quiz"]["questions"]]
        wrong = [(a + 1) % 4 for a in correct]
        html, *_ = check(self.result, *wrong)
        self.assertIn("0 / 3", html)
        with self.assertRaisesRegex(ValueError, "답을 바꿀 수 없습니다"):
            build_report(self.result, "해설을 보고 답을 바꿨습니다.", correct)
        update = make_report(self.result, "해설을 보고 답을 바꿨습니다.", *correct)
        self.assertNotIn("3/3", update["value"])
        self.assertIn("답을 바꿀 수 없습니다", update["value"])
        html, *_ = check(self.result, *correct)
        self.assertNotIn("3 / 3", html)

    def test_rejected_report_request_does_not_lock_answers(self):
        # 요약 검증에서 거부된 리포트 요청의 답이 채점 답으로 고정되면 안 된다
        correct = [q["answer"] for q in self.result["quiz"]["questions"]]
        wrong = [(a + 1) % 4 for a in correct]
        with self.assertRaisesRegex(ValueError, "한 줄 요약"):
            build_report(self.result, "", wrong)
        self.assertNotIn("graded_answers", self.result)
        html, *_ = check(self.result, *correct)
        self.assertIn("3 / 3", html)

    def test_regrade_attempt_keeps_locked_explanation(self):
        correct = [q["answer"] for q in self.result["quiz"]["questions"]]
        wrong = [(a + 1) % 4 for a in correct]
        check(self.result, *wrong)
        html, summary_upd, button_upd, report_upd, *radio_upds = check(self.result, *correct)
        self.assertIn("답을 바꿀 수 없습니다", html)
        self.assertIn("0 / 3", html)                      # 처음 채점 결과와 해설을 그대로 보여준다
        self.assertIn(self.result["quiz"]["questions"][0]["explanation"], html)
        self.assertTrue(summary_upd["visible"] and button_upd["visible"])
        self.assertEqual(len(radio_upds), 3)
        self.assertTrue(all(u.get("interactive") is False for u in radio_upds))

    def test_same_answers_still_report_after_grading(self):
        check(self.result, 0, 2, 1)
        update = make_report(self.result, "오늘 배운 것을 스스로 설명해 봤습니다.", 0, 2, 1)
        self.assertIn("복습 점수: 3/3", update["value"])

    def test_incomplete_answers_do_not_lock_grading(self):
        check(self.result, 0)
        html, *_ = check(self.result, 0, 2, 1)
        self.assertIn("3 / 3", html)

    def test_new_material_starts_with_fresh_grading(self):
        check(self.result, 1, 1, 1)
        fresh = generate(SAMPLE)
        html, *_ = check(fresh, 0, 2, 1)
        self.assertIn("3 / 3", html)

    def test_make_report_guides_when_summary_missing(self):
        update = make_report(self.result, "", 0, 2, 1)
        self.assertIn("한 줄 요약", update["value"])
        update = make_report(self.result, "오늘 배운 것을 스스로 설명해 봤습니다.", 0, 2, 1)
        self.assertIn("복습 점수", update["value"])


if __name__ == "__main__":
    unittest.main()
