import os
import unittest
from unittest.mock import patch
import core

class RuntimeTests(unittest.TestCase):
    def test_role_and_level(self):
        result = core.prepare({"source": core.SAMPLE, "role": "클라우드운영", "level": "실무 연결"})
        self.assertIn("장애", result["role_guide"])
        self.assertIn("판단", result["level_guide"])

    def test_unknown_role(self):
        with self.assertRaises(ValueError):
            core.prepare({"source": core.SAMPLE, "role": "실제인사팀"})

    def test_demo_metadata(self):
        result = core.generate(core.SAMPLE, role="개발")
        self.assertFalse(result["metadata"]["role_personalization"])
        self.assertEqual(result["metadata"]["token_usage"], {})

    def test_disabled_live(self):
        with patch.dict(os.environ, {"AX_LIVE_ENABLED": "0"}):
            with self.assertRaisesRegex(ValueError, "데모 전용"):
                core.reserve_live_run()

    def test_live_quota(self):
        with patch.object(core, "_live_runs", 1), patch.dict(os.environ, {"AX_LIVE_ENABLED": "1", "AX_MAX_LIVE_RUNS": "1"}):
            with self.assertRaisesRegex(ValueError, "한도"):
                core.reserve_live_run()

    def test_live_disabled_message_wins_over_key_message(self):
        """공개 데모(키 없음·LIVE=0)에서는 개발자용 .env 메시지가 아니라 데모 전용 안내가 나와야 한다."""
        env = {k: v for k, v in os.environ.items() if k != "OPENAI_API_KEY"}
        env["AX_LIVE_ENABLED"] = "0"
        with patch.dict(os.environ, env, clear=True):
            with self.assertRaisesRegex(ValueError, "데모 전용"):
                core.generate(core.SAMPLE, mode="AI 생성", consent=True)
            with self.assertRaisesRegex(ValueError, "데모 전용"):
                core.ask(core.SAMPLE, core.DEMO_ANSWERABLE_QUESTION, mode="AI 생성", consent=True)

    def test_failed_live_call_refunds_quota(self):
        with patch.object(core, "_live_runs", 0), \
             patch.dict(os.environ, {"AX_LIVE_ENABLED": "1", "OPENAI_API_KEY": "test-key"}), \
             patch.object(core, "build_chain", side_effect=RuntimeError("boom")):
            with self.assertRaises(RuntimeError):
                core.generate(core.SAMPLE, mode="AI 생성", consent=True)
            self.assertEqual(core._live_runs, 0)

    def test_live_default_is_off(self):
        env = {k: v for k, v in os.environ.items() if k != "AX_LIVE_ENABLED"}
        with patch.dict(os.environ, env, clear=True):
            with self.assertRaisesRegex(ValueError, "데모 전용"):
                core.ensure_live_enabled()

    def test_shuffle_preserves_correct_answer(self):
        for _ in range(30):
            quiz = core.demo_result("비전공자")["quiz"]
            originals = [q["options"][q["answer"]] for q in quiz["questions"]]
            option_sets = [sorted(q["options"]) for q in quiz["questions"]]
            shuffled = core.shuffle_answers(quiz)
            for q, correct, opts in zip(shuffled["questions"], originals, option_sets):
                self.assertEqual(q["options"][q["answer"]], correct)
                self.assertEqual(sorted(q["options"]), opts)
            positions = [q["answer"] for q in shuffled["questions"]]
            self.assertGreater(len(set(positions)), 1)

if __name__ == "__main__":
    unittest.main()
