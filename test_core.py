import unittest
from langchain_core.runnables import RunnableLambda
from core import SAMPLE, Lesson, Quiz, build_chain, demo_result, generate, grade, validate_result
from app import run, check

class FakeModel:
    def with_structured_output(self, schema):
        def respond(prompt):
            assert SAMPLE in prompt.to_string()
            assert "비전공자" in prompt.to_string()
            value = demo_result("비전공자")["lesson" if schema is Lesson else "quiz"]
            return schema.model_validate(value)
        return RunnableLambda(respond)

class CoreTests(unittest.TestCase):
    def test_demo_and_grade(self):
        result = generate(SAMPLE)
        self.assertEqual(grade(result, [0, 2, 1])["correct"], 3)
        self.assertEqual(grade(result, [1, 1, 0])["correct"], 0)

    def test_real_chain_with_fake_model(self):
        result = build_chain(FakeModel()).invoke({"source": SAMPLE, "level": "비전공자"})
        self.assertEqual(len(validate_result(SAMPLE, result)["quiz"]["questions"]), 3)

    def test_invalid_inputs(self):
        for source in ["", "짧음", "가" * 12001, SAMPLE + "새 자료"]:
            with self.assertRaises(ValueError):
                generate(source)

    def test_consent_required(self):
        import os
        from unittest.mock import patch
        with patch.dict(os.environ, {"AX_LIVE_ENABLED": "1"}):
            with self.assertRaisesRegex(ValueError, "동의"):
                generate(SAMPLE, mode="AI 생성")

    def test_evidence_rejection(self):
        result = demo_result("비전공자")
        result["quiz"]["questions"][0]["evidence"] = "원문에 없는 사실"
        with self.assertRaises(ValueError):
            validate_result(SAMPLE, result)

    def test_duplicate_options_rejected(self):
        result = demo_result("비전공자")
        result["quiz"]["questions"][0]["options"] = ["같음"] * 4
        with self.assertRaises(ValueError):
            validate_result(SAMPLE, result)

    def test_unanswered(self):
        for answers in [[None, 2, 1], [0], [True, 2, 1], [9, 2, 1]]:
            with self.assertRaises(ValueError):
                grade(generate(SAMPLE), answers)

    def test_callback_failure_clears_old_state(self):
        result = run("", "비전공자", "샘플 데모", False)
        self.assertIsNone(result[0])
        self.assertEqual(len(result), 8)

    def test_callbacks(self):
        result = run(SAMPLE, "비전공자", "샘플 데모", False)
        self.assertIn("3 / 3", check(result[0], 0, 2, 1)[0])

if __name__ == "__main__":
    unittest.main()
