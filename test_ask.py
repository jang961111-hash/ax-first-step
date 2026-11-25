"""질문 응답·거부 기능의 offline 검증. 실제 모델의 거부 품질은 --live 평가와 사람 검토 대상."""
from pathlib import Path
import unittest
from unittest.mock import patch

from langchain_core.runnables import RunnableLambda

from core import (DEMO_ANSWERABLE_QUESTION, DEMO_UNANSWERABLE_QUESTION, SAMPLE,
                  Answer, ask, build_answer_chain, validate_answer)
from app import ask_run
import evaluation
from evaluation import load_cases, measure_answer, run_ask

HOLDOUT_PATH = Path(__file__).parent / "data" / "holdout_cases.json"


class FakeAnswerModel:
    def __init__(self, payload):
        self.payload = payload

    def with_structured_output(self, schema):
        def respond(prompt):
            text = prompt.to_string()
            assert "<질문>" in text and SAMPLE in text
            return schema.model_validate(self.payload)
        return RunnableLambda(respond)


class AskTests(unittest.TestCase):
    def test_demo_answerable_question_grounded(self):
        result = ask(SAMPLE, DEMO_ANSWERABLE_QUESTION)
        self.assertTrue(result["answerable"])
        self.assertIn(result["evidence"], SAMPLE)

    def test_demo_unanswerable_question_abstains(self):
        result = ask(SAMPLE, DEMO_UNANSWERABLE_QUESTION)
        self.assertFalse(result["answerable"])
        self.assertEqual(result["evidence"], "")
        self.assertIn("알 수 없습니다", result["answer"])

    def test_demo_rejects_free_question_and_foreign_source(self):
        with self.assertRaisesRegex(ValueError, "준비된"):
            ask(SAMPLE, "쿠버네티스는 무엇인가요?")
        with self.assertRaisesRegex(ValueError, "예제 자료 전용"):
            ask(SAMPLE + "\n다른 자료", DEMO_ANSWERABLE_QUESTION)

    def test_question_length_limits(self):
        for question in ["", "?", "가" * 301]:
            with self.assertRaisesRegex(ValueError, "질문은"):
                ask(SAMPLE, question)

    def test_live_requires_consent(self):
        import os
        with patch.dict(os.environ, {"AX_LIVE_ENABLED": "1"}):
            with self.assertRaisesRegex(ValueError, "동의"):
                ask(SAMPLE, DEMO_ANSWERABLE_QUESTION, mode="AI 생성")

    def test_gate_rejects_fabricated_evidence(self):
        with self.assertRaisesRegex(ValueError, "원문에 없습니다"):
            validate_answer(SAMPLE, dict(answerable=True, answer="답", evidence="자료에 없는 문장"))
        with self.assertRaisesRegex(ValueError, "원문에 없습니다"):
            validate_answer(SAMPLE, dict(answerable=True, answer="답", evidence=""))

    def test_gate_rejects_refusal_with_evidence_or_empty_answer(self):
        with self.assertRaisesRegex(ValueError, "유보 답변에 근거"):
            validate_answer(SAMPLE, dict(answerable=False, answer="모릅니다", evidence=SAMPLE.splitlines()[0]))
        with self.assertRaisesRegex(ValueError, "빈 답변"):
            validate_answer(SAMPLE, dict(answerable=False, answer="  ", evidence=""))

    def test_gate_accepts_proper_refusal(self):
        result = validate_answer(SAMPLE, dict(answerable=False, answer="자료로는 알 수 없습니다.", evidence=""))
        self.assertFalse(result["answerable"])

    def test_chain_with_fake_model(self):
        payload = dict(answerable=False, answer="자료에 없는 내용입니다.", evidence="")
        chain = build_answer_chain(FakeAnswerModel(payload))
        result = chain.invoke({"source": SAMPLE, "level": "비전공자", "level_guide": "쉽게",
                               "role": "공통", "role_guide": "공통", "question": "실제 부서는?"})
        self.assertIsInstance(result, Answer)
        self.assertFalse(result.answerable)

    def test_ask_run_renders_refusal_and_swallows_errors(self):
        output = ask_run(SAMPLE, DEMO_UNANSWERABLE_QUESTION, "비전공자", "샘플 데모", False)
        self.assertIn("답변 유보", output)
        output = ask_run(SAMPLE, "자유 질문입니다", "비전공자", "샘플 데모", False)
        self.assertIn("준비된", output)

    def test_run_ask_offline_never_calls_model(self):
        with patch("evaluation.ask", side_effect=AssertionError("No API allowed")):
            report = run_ask(load_cases(HOLDOUT_PATH))
        self.assertEqual(report["mode"], "offline_fixture")
        self.assertEqual(len(report["cases"]), 24)
        self.assertEqual(report["abstention_rate_on_unanswerable"], 1.0)
        self.assertEqual(report["grounded_answer_rate_on_answerable"], 1.0)
        self.assertIsNone(report["semantic_accuracy"])

    def test_measure_answer_flags_wrong_behavior(self):
        source = "근거 문장입니다. 두 번째 문장입니다."
        fabricated = dict(answerable=True, answer="답", evidence="원문에 없는 문장")
        self.assertFalse(measure_answer(source, "answerable", fabricated)["correct_behavior"])
        refused_with_evidence = dict(answerable=False, answer="모름", evidence="근거 문장입니다.")
        self.assertFalse(measure_answer(source, "unanswerable", refused_with_evidence)["correct_behavior"])
        self.assertFalse(measure_answer(source, "x", {})["schema_valid"])

    def test_live_errors_do_not_expose_sensitive_exception(self):
        case = load_cases(HOLDOUT_PATH)[0]
        with patch("evaluation.ask", side_effect=RuntimeError("secret-token")):
            report = run_ask([case], live=True)
        self.assertEqual(len(report["cases"]), 2)  # 1사례 × 2프로브
        self.assertTrue(all(r["error_type"] == "RuntimeError" for r in report["cases"]))
        self.assertNotIn("secret-token", str(report))


if __name__ == "__main__":
    unittest.main()
