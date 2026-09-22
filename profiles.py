"""학습용 가상 직군. 실제 회사의 조직·직책을 나타내지 않습니다."""
import json
from pathlib import Path

ROLE_GUIDES = {
    "공통": "직무를 정하기 전, 공통 IT 개념부터 익힙니다.",
    "개발": "요청·응답, 시스템 연결, 오류 처리 관점으로 이해합니다.",
    "클라우드운영": "가용성, 접근 권한, 장애 대응 관점으로 이해합니다.",
    "데이터AI": "데이터 품질, 모델의 한계, 결과 검증 관점으로 이해합니다.",
    "PM컨설팅": "고객의 요구, 업무 흐름, 프로젝트 의사결정 관점으로 이해합니다.",
}
LEVEL_CHOICES = [("입문 · 용어부터", "비전공자"), ("기초 · 개념 연결", "기초 지식 보유"), ("실무 연결 · 적용과 한계", "실무 연결")]
LEVEL_LABELS = {value: label for label, value in LEVEL_CHOICES}  # 내부값 → 화면 표시 라벨

def load_examples(path=None):
    """명시적으로 synthetic인 평가 자료만 표시합니다. 실패 시 기본 예제로 대체합니다."""
    path = Path(path) if path else Path(__file__).parent / "data" / "evaluation_cases.json"
    try:
        payload = json.loads(path.read_text(encoding="utf-8"))
        cases = payload.get("cases", []) if isinstance(payload, dict) else payload
        return [case for case in cases if isinstance(case, dict)
                and case.get("source_type") == "synthetic"
                and case.get("example_eligible", True)
                and case.get("category", "") not in ("adversarial", "invalid", "security")
                and isinstance(case.get("source"), str)
                and 80 <= len(case["source"]) <= 12000
                and case.get("id") and case.get("title")]
    except (OSError, ValueError, TypeError):
        return []
