"""명시적으로 실행할 때만 공개 샘플로 API 생성 1회(병렬 요청 2개)를 확인합니다."""
import json
import time
from dotenv import load_dotenv
from core import SAMPLE, generate, grade

load_dotenv('.env')
load_dotenv('../.env')
started = time.monotonic()
try:
    result = generate(SAMPLE, mode='AI 생성', consent=True)
    score = grade(result, [q['answer'] for q in result['quiz']['questions']])
    print(json.dumps({'status': 'PASS', 'seconds': round(time.monotonic()-started, 2), 'score': score, 'result': result}, ensure_ascii=False, indent=2))
except Exception as exc:
    # API 오류 원문에 계정 식별자 등이 포함될 수 있으므로 예외 타입만 기록합니다.
    print(json.dumps({'status': 'FAIL', 'error_type': type(exc).__name__}, ensure_ascii=False))
    raise SystemExit(1)
