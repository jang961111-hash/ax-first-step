import os
import unittest
from unittest.mock import patch

from app import build_app, render_lesson, server_settings
from core import demo_result
from profiles import load_examples


class ProfileTests(unittest.TestCase):
    def test_missing_example_file_falls_back(self):
        self.assertEqual(load_examples("/nonexistent/ax-evaluation.json"), [])

    def test_public_api_requires_auth(self):
        with patch.dict(os.environ, {"HOST": "0.0.0.0", "OPENAI_API_KEY": "test-placeholder", "AX_LIVE_ENABLED": "1"}, clear=True):
            with self.assertRaisesRegex(ValueError, "외부 접속"):
                server_settings()
        with patch.dict(os.environ, {"HOST": "0.0.0.0", "OPENAI_API_KEY": "test-placeholder", "AX_LIVE_ENABLED": "0"}, clear=True):
            self.assertIsNone(server_settings()["auth"])

    def test_incomplete_auth_rejected(self):
        with patch.dict(os.environ, {"AX_APP_USER": "learner"}, clear=True):
            with self.assertRaises(ValueError):
                server_settings()

    def test_model_html_is_escaped(self):
        result = demo_result("비전공자")
        result.update(mode="샘플 데모", level="비전공자", role="공통")
        result["lesson"]["summary"] = "<script>alert(1)</script>"
        output = render_lesson(result)
        self.assertNotIn("<script>", output)
        self.assertIn("&lt;script&gt;", output)

    def test_build_app_does_not_call_model(self):
        with patch("app.generate", side_effect=AssertionError("API must not run")):
            app = build_app()
            self.assertTrue(app.config)


if __name__ == "__main__":
    unittest.main()
