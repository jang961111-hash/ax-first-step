# Claude Fable 인수인계

이 저장소는 `AX 첫걸음`이라는 독립적인 교육 복습 시제품입니다. 실제 SK AX 공식 서비스·내부 조직도·내부 교육자료가 아닙니다. 공개 출처·가상 자료·실제 회사 정책을 섞어 표현하지 마세요.

## 시작 순서

```bash
cd /Users/jangbyeongheon/skala-langchain-practice/ax-first-step
git status --short --branch
git log -1 --oneline
../.venv/bin/python -m unittest discover -v
../.venv/bin/python scripts/check_publication.py
```

앱은 기본적으로 로컬 데모 모드입니다.

```bash
PORT=7861 ../.venv/bin/python app.py
```

브라우저에서 `http://127.0.0.1:7861`을 열고, 기본 예제 → 복습 자료 만들기 → 문제 선택 → 채점을 확인합니다. 기존 7860 포트가 사용 중이면 다른 PORT를 사용합니다.

## 중요한 파일

- `core.py`: LangChain 체인, 구조화 출력, 원문 근거 검사, 직군·수준 개인화, 비용 한도
- `app.py`: Gradio 화면, 직군·수준·예제 선택, 인증·호스트 설정
- `data/evaluation_cases.json`: 회사 사실이 아닌 synthetic 교육자료 12개
- `data/sources.json`: 공개 출처 10개 메타데이터
- `evaluation.py`: 기본 offline 평가, 명시적 `--live` 유료 평가
- `docs/PRODUCT_PLAN.md`: 현업 진행 순서와 통과 기준
- `docs/RESEARCH.md`: 확인 사실·비교 사례·미확인·가정
- `docs/DATA_POLICY.md`: 출처·사용권·수집 정책
- `docs/EVALUATION.md`: 자동 평가와 사람 평가의 경계
- `docs/DEPLOYMENT.md`: GitHub·컨테이너·호스팅 배포 원칙
- `reports/baseline-v0.2.0.json`: 직군별 실제 API 4건의 기준선. 의미 정확성은 미평가

## 다음 작업 우선순위

1. 새 holdout 평가자료 12개를 기존 개발자료와 겹치지 않게 작성한다.
2. 직군별·학습단계별 사람 평가표를 만들고 2명이 정답 유일성·근거·쉬운 설명을 검토한다.
3. 답할 수 없는 질문에 대한 거부 응답을 실제 기능으로 추가하고 거부율을 측정한다.
4. 기준선 결과의 실패 예시를 재현한 회귀 테스트를 추가한다.
5. 그 후 제한된 파일럿을 진행한다. 공개 배포는 인증·rate limit·비용 경보·자료 사용권 확인 뒤 한다.

## API 사용 규칙

`.env`는 절대 출력·커밋·복사하지 않습니다. 실제 호출은 사용자 승인 후 공개·가상 자료로만 합니다.

```bash
# 유료 호출이 발생합니다. 직군별 1개씩 최대 4개
../.venv/bin/python evaluation.py --live --max-cases 4 --output /private/tmp/ax-evaluation-live.json

# 특정 사례만 유료 호출
../.venv/bin/python evaluation.py --live --case-ids ai-rag cloud-iam --max-cases 2 --output /private/tmp/ax-evaluation-targeted.json
```

기본 `evaluation.py` 실행은 API를 호출하지 않는 offline fixture입니다. 실제 조직명·내부 규정·개인정보를 교육자료에 넣지 않습니다.

## 작업 규칙

- 현재 Git 상태를 먼저 확인하고 기존 변경을 덮어쓰지 않습니다.
- 공식 사실, 비교 기업 사례, 가상 교육자료, 미확인을 문서에서 분리합니다.
- 의미 정확성은 자동 검사 통과로 주장하지 않습니다.
- SK 공식 로고·전용 폰트는 사용권 확인 전 추가하지 않습니다.
- 변경 후 `python -m unittest discover -v`와 `scripts/check_publication.py`를 실행하고, 변경 이유·검증 결과·남은 한계를 `PROGRESS.md`에 기록합니다.
