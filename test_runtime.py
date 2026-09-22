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

if __name__ == "__main__":
    unittest.main()
