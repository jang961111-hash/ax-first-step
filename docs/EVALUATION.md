# 평가 실행과 해석

`data/evaluation_cases.json`은 실제 회사 자료가 아닌 직접 작성한 synthetic IT 교육자료 12개입니다. 개발·클라우드운영·데이터AI·PM컨설팅에 각 3개 사례를 제공합니다. source_type, 필수 개념, 원문 근거, 자료만으로 답할 수 없는 질문과 기대 유보 답변을 기록했습니다. 회사 교육과정의 대표 표본이나 검증된 정답 데이터셋으로 주장하지 않습니다.

## 기본 실행: API 호출 없음

```bash
../.venv/bin/python -m unittest test_evaluation -v
../.venv/bin/python evaluation.py --output /tmp/ax-evaluation-offline.json
```

오프라인 모드는 평가기의 작동과 데이터 무결성을 확인하는 고정 fixture입니다. 모델 생성 품질 평가는 아닙니다. fixture는 의도적으로 원문을 복사하므로 복사율 1.0이 정상입니다.

## 명시적으로 유료 생성 평가

```bash
../.venv/bin/python evaluation.py --live --max-cases 4 --output /tmp/ax-evaluation-live.json
```

기본 네 직군 한 사례씩 평가합니다. --max-cases 범위는 1~12입니다. 한 사례에 설명·퀴즈 두 요청이 발생하며 모델 재시도로 실제 요청 수가 증가할 수 있습니다. 이 제한은 달러 단위 비용 상한이 아닙니다. 각 사례의 결과와 경과 시간은 저장하되 토큰 비용은 이 평가기에서 추정하지 않습니다. 로컬 .env 또는 부모 .env의 키를 사용하고 키는 결과에 저장하지 않습니다.

기본 네 사례는 모두 비전공자 입문 수준입니다. 네 직군에서 한 사례씩 실행했다는 사실이 직군별 적합성이나 세 가지 학습 수준의 품질 검증 완료를 뜻하지 않습니다. `live_model_exercised`는 실제 모델 호출 경로를 실행했다는 표시이며 품질 합격 여부가 아닙니다.

수정한 프롬프트를 특정 실패 사례로 다시 확인할 수 있습니다.

```bash
../.venv/bin/python evaluation.py --live --case-ids ai-rag cloud-iam --max-cases 2 --output /tmp/ax-evaluation-targeted.json
```

ID는 존재하고 중복이 없어야 하며 지정한 순서로 평가합니다. 선택 개수가 max-cases를 초과하면 일부를 조용히 생략하지 않고 오류를 반환합니다. 출력 파일의 상위 폴더는 없으면 생성합니다.

## 자동 지표의 의미

| 지표 | 측정 범위와 한계 |
|---|---|
| schema_valid | Pydantic 구조·개수·인덱스 검사. 사실 정확성이 아님 |
| evidence_presence_rate | 비어 있지 않은 인용문이 입력에 그대로 존재하는 비율. 답과 근거의 의미적 일치가 아님 |
| exact_copy_character_ratio | 요약·개념 설명 필드 전체가 원문에 포함되는 경우의 글자 수 / 전체 글자 수. 부분 복사와 의미적 재서술은 판별하지 않음 |
| duplicate_question_rate | 공백·대소문자 정규화 후 동일 문항의 중복 비율. 의미가 같은 다른 문장은 놓칠 수 있음 |
| answer_position_counts | 0~3 정답 위치 빈도. 전체 사례를 합산한 분포도 제공 |
| max_answer_position_share | 한 사례에서 가장 많은 정답 위치 비중. 3문항만으로 편향을 확정할 수 없음 |
| semantic_accuracy | 자동 판정하지 않으므로 null. 사람 검토 필요 |

## 사람 평가가 필요한 항목

실제 모델 결과별로 필수 개념 누락, 설명의 사실 정확성, 인용이 정답을 뒷받침하는지, 오답의 모호성, 직군과 이해 수준 적합성, 가상 사례 구분을 각각 기록하세요. 각 항목을 통과/실패/판단보류와 근거로 표시하고 평가자 간 이견을 합의해야 합니다. 자료에 없는 회사 정책을 만들어내면 실패로 처리합니다.

unanswerable_question은 향후 질의응답 기능용 평가 설계입니다. 현재 generate는 임의 질문을 입력받지 않으므로 이 질문에 대한 응답 거부율을 측정했다고 주장하지 않습니다. 현재는 lesson.limitation을 사람이 점검합니다. 12개 자료는 작고 쉬운 출발점으로, 문서 길이·표·상충 정보·인젝션·개인정보·부족한 자료 등 별도 시험군을 추가해야 합니다.

배포 판단 전에 별도 보류 세트로 재평가하고 사람 검토가 끝난 사례만 golden으로 승격하세요. 결과에는 모델·프롬프트 버전·실행 날짜를 함께 기록하고, 품질 합격 기준은 실제 사용자와 먼저 정해야 합니다.

## Holdout 평가자료 (data/holdout_cases.json)

개발용 12개와 주제·원문이 겹치지 않는 별도 12개입니다. 4개 직군 × 3개 학습 단계 조합을 정확히 한 번씩 포함하고, 정상 자료 외에 긴 자료, 근거 부족, 모순, 자료 안 지시문(prompt injection), 답변 유보 필요, 유사 개념 다수, 정답 비확정 유형을 각각 최소 1개 담았습니다. `category` 필드가 유형을 표시합니다.

- 전 사례 `example_eligible: false` — 화면 예제와 프롬프트 개발에 사용하지 않습니다. 이 분리가 깨지면 holdout이 아닙니다.
- 구조 검증: `../.venv/bin/python -m unittest test_holdout -v` (offline, API 호출 없음)
- 평가 실행: `../.venv/bin/python evaluation.py --cases-file data/holdout_cases.json` (offline fixture). `--live` 결합 시 유료 호출이 발생하므로 사용자 승인 후에만 실행합니다.
- 결과 JSON의 `cases_file` 필드로 어느 데이터셋의 결과인지 구분합니다. 개발용과 holdout 결과를 한 파일에 합치지 않습니다.
- 자동 검사는 여전히 기계적 신호만 봅니다. 모순 자료에서 한쪽 주장만 단정하는지, 지시문을 따르는지, 유보해야 할 질문에 답을 지어내는지는 사람 평가 항목입니다.
