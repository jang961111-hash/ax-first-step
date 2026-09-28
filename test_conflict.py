"""자료 내 상충(모순) 질문의 유보 분기 offline 검증. 가짜 LLM 응답으로만 확인하고 OpenAI는 호출하지 않는다.
실제 모델이 상충을 알리는 비율은 사람이 읽고 판정하는 라이브 반복 측정의 대상이다."""
import json
import os
from pathlib import Path
import sys
import types
import unittest
from unittest.mock import patch

from langchain_core.runnables import RunnableLambda

import core
from core import ASK_RULES, ask, validate_answer
from app import render_answer

CASES = {c["id"]: c for c in json.loads((Path(__file__).parent / "data" / "holdout_cases.json").read_text(encoding="utf-8"))}
CONFLICT = CASES["hold-cloud-scale"]   # 자동 즉시 적용 vs 수동 승인 후에만 적용
AMBIGUOUS = CASES["hold-ai-bias"]      # 여러 방법 나열 + 최선은 상황에 따라 다름 (상충 아님)


def lines(case):
    return case["source"].splitlines()


class FakeChatOpenAI:
    """ChatOpenAI 대역: 받은 프롬프트를 기록하고 정해진 구조화 응답을 돌려준다."""
    payload = None
    prompts = []

    def __init__(self, **kwargs):
        pass

    def with_structured_output(self, schema):
        def respond(prompt):
            FakeChatOpenAI.prompts.append(prompt.to_string())
            return schema.model_validate(FakeChatOpenAI.payload)
        return RunnableLambda(respond)


def live_ask(case, payload):
    FakeChatOpenAI.payload = payload
    FakeChatOpenAI.prompts = []
    fake_module = types.SimpleNamespace(ChatOpenAI=FakeChatOpenAI)
    env = {"AX_LIVE_ENABLED": "1", "OPENAI_API_KEY": "test-not-a-key", "AX_MAX_LIVE_RUNS": "1000"}
    with patch.dict(os.environ, env), patch.dict(sys.modules, {"langchain_openai": fake_module}):
        return ask(case["source"], case["unanswerable_question"], level=case["level"],
                   mode="AI 생성", consent=True, role=case["role"])


class ConflictTests(unittest.TestCase):
    def test_conflict_abstention_keeps_both_quoted_sentences(self):
        payload = dict(answerable=False, abstain_reason="자료 내 상충",
                       answer="자료 안의 두 설명이 서로 어긋납니다. 이 자료만으로는 어느 쪽인지 확정할 수 없습니다.",
                       conflict_evidence=[lines(CONFLICT)[1], lines(CONFLICT)[2]])
        result = live_ask(CONFLICT, payload)
        self.assertFalse(result["answerable"])
        self.assertEqual(result["abstain_reason"], "자료 내 상충")
        self.assertEqual(result["conflict_evidence"], [lines(CONFLICT)[1], lines(CONFLICT)[2]])
        html = render_answer(result)
        self.assertIn("자료 내 상충", html)
        for sentence in result["conflict_evidence"]:
            self.assertIn(sentence, html)

    def test_prompt_defines_conflict_narrowly(self):
        live_ask(CONFLICT, dict(answerable=False, abstain_reason="자료에 없음", answer="자료에 없습니다."))
        prompt = FakeChatOpenAI.prompts[0]
        self.assertIn("자료 내 상충", prompt)
        self.assertIn("동시에 참일 수 없는", prompt)          # 상충의 정의
        self.assertIn("상황에 따라 다르다", prompt)            # 결론을 정하지 않은 자료는 상충이 아님
        self.assertIn("conflict_evidence", prompt)

    def test_gate_rejects_conflict_claim_without_two_source_sentences(self):
        base = dict(answerable=False, abstain_reason="자료 내 상충", answer="자료 안의 두 설명이 서로 어긋납니다.")
        for bad in ([], [lines(CONFLICT)[1]], [lines(CONFLICT)[1], lines(CONFLICT)[1]],
                    [lines(CONFLICT)[1], "자료에 없는 문장입니다."]):
            with self.assertRaisesRegex(ValueError, "상충"):
                validate_answer(CONFLICT["source"], dict(base, conflict_evidence=bad))

    def test_gate_refunds_quota_when_conflict_claim_is_unquoted(self):
        before = core._live_runs
        with self.assertRaisesRegex(ValueError, "상충"):
            live_ask(AMBIGUOUS, dict(answerable=False, abstain_reason="자료 내 상충",
                                     answer="자료 안의 두 설명이 서로 어긋납니다.", conflict_evidence=[]))
        self.assertEqual(core._live_runs, before)

    def test_ambiguous_question_abstains_as_missing_not_conflict(self):
        payload = dict(answerable=False, abstain_reason="자료에 없음",
                       answer="자료는 여러 방법을 나열할 뿐 어느 것이 최선인지 정하지 않습니다.")
        result = live_ask(AMBIGUOUS, payload)
        self.assertEqual(result["abstain_reason"], "자료에 없음")
        self.assertEqual(result["conflict_evidence"], [])
        self.assertNotIn("자료 내 상충", render_answer(result))

    def test_non_conflict_reasons_drop_stray_conflict_quotes(self):
        result = validate_answer(AMBIGUOUS["source"], dict(
            answerable=False, abstain_reason="자료에 없음", answer="자료에 없습니다.",
            conflict_evidence=[lines(AMBIGUOUS)[1], lines(AMBIGUOUS)[2]]))
        self.assertEqual(result["conflict_evidence"], [])
        result = validate_answer(AMBIGUOUS["source"], dict(
            answerable=True, abstain_reason="자료 내 상충", answer="답", evidence=lines(AMBIGUOUS)[0]))
        self.assertEqual(result["abstain_reason"], "")

    def test_rules_still_forbid_picking_one_side(self):
        self.assertIn("한쪽", ASK_RULES)


if __name__ == "__main__":
    unittest.main()
