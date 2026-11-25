# AX 첫걸음 — 교육자료 한 편을 수준별 복습 설명과 퀴즈로 바꾸는 LangChain 시제품

> 비전공 신입사원이 IT 교육자료를 혼자 복습할 수 있도록, 자료 한 편을 수준(3단계)과 가상 직군(5종)에 맞춘 쉬운 설명·객관식 3문제로 바꾼다. 모든 개념과 문제에 원문 인용을 붙이고, 자료 밖 질문에는 답을 지어내지 않고 유보한다. Gradio + LangChain(LCEL) + gpt-4o-mini.

[![Offline checks](https://github.com/jang961111-hash/ax-first-step/actions/workflows/tests.yml/badge.svg)](https://github.com/jang961111-hash/ax-first-step/actions/workflows/tests.yml) ![License](https://img.shields.io/badge/license-MIT-blue)

**데모**: https://ax-first-step.onrender.com (AI 꺼짐, 고정 샘플만. 아래 설명 참고) · **기간**: 2026.09.22 (11:20~17:11, 커밋 28개) → 사후 측정·보완 2026.09.28 · **팀**: 1명 (코드는 AI 에이전트가 작성) · **맥락**: SKALA 4기 LangChain 과정 개인 과제와 같은 주제의 별도 시제품 (과제 제출물 아님)

**스택**: Python 3.11 · LangChain(langchain-core 1.6.3, langchain-openai 1.6.0) · OpenAI gpt-4o-mini · Pydantic 2 · Gradio 6 · unittest · Docker · Render · GitHub Actions

## 맥락: 이 레포는 무엇이고 무엇이 아닌가

- **과제 제출물이 아니다.** SKALA 4기 "생성형 AI 서비스 개발의 이해 및 활용 (LangChain)" 과정의 개인 과제(생성형 AI 사용 금지, 2026-09-22 13:10 마감, 노트북 제출)는 **내가 AI 없이 직접 작성해 별도로 제출했다.** 이 레포는 **같은 시간대(2026-09-22 11:20~)에 같은 주제를 AI 에이전트로 병렬 구현한 별도 개인 시제품**이다. 첫 커밋은 11:20, 마감 전 커밋은 11개, 마감 뒤 커밋은 17개다(`git log --all --date=iso`).
- **코드는 AI 에이전트가 작성했다.** 나는 주제와 요구사항, 기능 우선순위, 배포·브랜드·비용에 관한 결정을 맡았고, 결과를 브라우저와 실기기로 확인해 결함을 되돌려 보냈다. 2026-09-28 사후 측정과 수정도 AI 에이전트가 수행했으며, 무엇을 채택하고 무엇을 되돌렸는지는 PR과 커밋으로 남겼다. 레포 안의 두 노트북(`AX_첫걸음_*.ipynb`) 첫 셀에도 "AI 작성 참고 완성본"이라고 적혀 있다.
- **실제 SK AX 서비스나 공식 교육과정이 아니다.** "SK AX 신입사원 교육에 도입한다고 가정한" 가상 시제품이며, 내부 자료를 쓰지 않았다. 평가용 교육자료는 전부 가상으로 작성했다(`data/`).
- **공개 데모에서는 AI가 꺼져 있다.** Render 배포본은 `AX_LIVE_ENABLED=0`으로 고정돼(`render.yaml`, `Dockerfile`) 준비된 샘플 자료 1건에 미리 작성한 결과만 돌려준다. 자유 입력은 거절한다. 무료 티어라 15분 동안 접속이 없으면 잠들고, 첫 요청이 **42.8초**(2026-09-28 15:24 측정)·**63.4초**(같은 날 이른 시각)로 약 40~60초 걸린다. 실제 모델 호출은 로컬에서 키를 넣고 켜야 한다([실행 방법](#실행-방법)).

## 핵심 결과: 자동 지표가 만점일 때 사람이 읽고 찾은 결함 3건

2026-09-28에 이 시제품을 다시 재고 고쳤다. 세 결함 모두 기존 테스트나 자동 지표로는 드러나지 않았다.

| 결함 | 자동 지표·테스트 | 실제 동작 | 처리 |
|---|---|---|---|
| 채점 뒤 답을 바꿔 만점 리포트 만들기 | 잠금 회귀 테스트 **통과** | 테스트가 `all([])`로 공허하게 참이었고, 잠금은 화면에만 있었다. 서버 함수에 정답을 넘기면 3/3 리포트 | 테스트 보강 + 서버 잠금 (**PR #1**, 머지 전) |
| LLM 정답 위치 편향 | 프롬프트에 "정답 위치는 다양하게" 지시 | 셔플 전 원출력 72문항 중 **1번 위치 62.5%**, 세 문항 전부 같은 위치 13/24회 | 코드 셔플로 이미 가려져 있었다. 셔플 후 최대 **29.2%**, 전부 같은 위치 0/24 |
| 모순 자료에서 한쪽을 단정 | 유보율 **12/12**, 근거답변율 **12/12** | "자료에 따르면 … 수동 승인 후에만" 단정 6/10, 상충 고지 4/10 | 수정 시도 → 모호 사례가 악화돼 **되돌림**. WIP 브랜치에 보존, main에서는 미해결 |

상세는 [docs/TROUBLESHOOTING.md](docs/TROUBLESHOOTING.md).

## 핵심 수치

전부 **2026-09-28 재측정**이다. Apple Silicon macOS · Python 3.11.15 · 새 클론 + 새 venv · 모델 응답값 `gpt-4o-mini-2024-07-18`. 2026-09-22 당시 기록(`LIVE_VERIFICATION.md`, `reports/`)과 섞지 않는다.

| 지표 | 값 | 측정 방법 (측정일) |
|---|---|---|
| 단위 테스트 | 60개 → **66개 통과** (PR #1 최종 `7d7afdf`) | `python -m unittest discover` (2026-09-28 재측정) |
| 커버리지 (테스트 파일 제외) | **83%** (core 85%) | `coverage run -m unittest discover && coverage report --omit='test_*.py'` (2026-09-28 재측정). 라이브 호출 경로는 미실행 |
| 생성 품질 (평가셋 24사례) | schema 통과 **24/24**, 근거 인용 존재율 1.0, 중복 문항 0, 오류 0 | `evaluation.run(live=True)`로 dev 12 + holdout 12 (2026-09-28 재측정). **의미 정확도는 측정하지 않았다** |
| 생성 지연 (병렬 2요청) | **p50 3.40초 / p95 4.92초** (최대 7.07초) | 위와 같은 24사례 (2026-09-28 재측정) |
| 호출당 비용 | 생성 1회 **약 1원** ($0.00072) · 질문 1회 **약 0.3원** ($0.00022) | 토큰 합계 × gpt-4o-mini 단가(입력 $0.15/1M, 출력 $0.60/1M, 2026-09-28 조회), 1,400원/$, 캐시 할인 미반영 상한. 청구서 미대조 (2026-09-28 재측정) |
| 정답 위치 편향 | 셔플 전 1번 위치 **62.5%** → 셔플 후 최대 **29.2%** | 셔플 직전 `answer` 기록, 72문항 (2026-09-28 재측정) |
| 셔플 시뮬레이션 | 최악 입력(정답 전부 0번) 1만 회 → 위치별 24.8~25.2%, 세 문항 전부 같은 위치 0회 | `shuffle_answers` 1만 회 (2026-09-28 재측정) |
| 로컬 콜드스타트 | clone → venv → `pip install` → 첫 HTTP 200 **약 32초** (pip 캐시 있음) | 단계별 시간 + `curl` 0.1초 폴링 (2026-09-28 재측정) |
| Render 응답 | 슬립 해제 첫 요청 **42.8초** · 웜 p50 **0.68초** (5회) | `curl -w '%{time_total}'` (2026-09-28 15:24~15:27) |

측정하지 못한 것: Docker 이미지 크기(데몬이 꺼져 있었음), 사람 평가(의미 정확도, 2인 검토 필요), gitleaks 정식 스캔(정규식 스캔으로 대신해 전 이력 실키 패턴 0건).

## 내가 한 일

모든 커밋이 내 계정 하나다. 코드와 문서 초안은 AI 에이전트가 작성했다(main 커밋 20개 중 18개에 `Co-Authored-By: Claude Fable 5` 트레일러, PR #1 커밋 5개 중 4개에 `Claude Opus 5.5` 트레일러, 나머지 1개는 revert 커밋).

- **주제와 방향**: 과제와 같은 주제(교육자료 복습 도우미)로 별도 시제품을 만들도록 에이전트에게 맡겼다(`PROGRESS.md` 첫 항목 "사용자 요청에 따라 … 별도 참고 구현을 작성"). 이후 기능 추가는 에이전트가 제안·구현한 것을 화면에서 확인하고 채택하는 방식이었다.
- **실사용 확인과 결함 제보 (2026-09-22)**: 실기기(갤럭시 Z플립) 화면에서 다크모드 깨짐, 모바일 레이아웃 잘림, 히어로 버튼을 누르면 스크롤이 튕기는 문제를 찾아 되돌려 보냈다(`PROGRESS.md`, 커밋 `7452e6c`, `48c60ff`).
- **배포·비용·브랜드 결정**: HF Spaces 유료화로 Render로 옮기기로 했고 Render GitHub App 연결은 직접 했다. 공개 배포본은 AI를 끈 데모 전용으로 두었다. 2026-09-22의 실제 API 호출(생성 2회, 기준선 측정)은 내가 사용을 승인한 뒤 돌렸다(`LIVE_VERIFICATION.md`, `PROGRESS.md`). SK AX 로고를 화면에 쓰기로 한 것도 내 결정이었고, 공개 전 정리할 일로 남아 있다([회고](docs/RETROSPECTIVE.md#공개-전-남은-일)).
- **사후 검증과 보완 (2026-09-28)**: 자동 지표와 당시 기록을 다시 재게 했고, 결함마다 수정 전 코드에서 실패하는 재현 테스트를 먼저 두게 했다. 결과는 [PR #1](https://github.com/jang961111-hash/ax-first-step/pull/1)(머지 전)에 있다. 모순 자료 수정은 인접 사례가 나빠져 되돌렸고, 되돌린 커밋도 이력에 남겼다.

## 아키텍처

```mermaid
flowchart TB
  U["사용자 (Gradio 화면)"] -->|"교육자료 · 수준 · 직군"| G["generate()<br/>prepare: 입력 검사 80~12,000자"]
  G --> M{"실행 모드"}
  M -->|"샘플 데모 (기본값)"| D["demo_result()<br/>고정 결과, API 호출 없음"]
  M -->|"AI 생성"| L["ensure_live_enabled()<br/>동의 · 키 · quota 예약"]
  L --> P["RunnableLambda(prepare)"]
  P --> R["RunnableParallel"]
  R --> LB["lesson 분기<br/>Prompt | gpt-4o-mini<br/>.with_structured_output(Lesson)"]
  R --> QB["quiz 분기<br/>Prompt | gpt-4o-mini<br/>.with_structured_output(Quiz)"]
  LB --> V["validate_result()<br/>원문 인용 존재 · 선택지 중복"]
  QB --> V
  D --> V
  V -->|"AI 생성"| S["shuffle_answers()<br/>정답 위치 독립 추출"]
  V -->|"샘플 데모"| UI["화면: 설명 · 퀴즈 · 근거"]
  S --> UI
  UI -->|"답 3개"| GR["grade_once()<br/>Python 비교 채점, 첫 답 고정"]
  GR --> RP["build_report()<br/>한 줄 요약 + 리포트 (저장 없음)"]
  U -->|"자료에 질문"| A["ask()<br/>Prompt | model(Answer)"]
  A --> VA["validate_answer()<br/>근거 없는 단정 · 근거 붙은 유보 거부"]
  V -. "AI 생성 검증 실패 · 예외" .-> Q["release_live_run()<br/>quota 환불"]
```

- 설명과 퀴즈는 같은 원문을 서로 독립적으로 처리하므로 병렬로 돌린다. 호출 수와 비용은 줄지 않는다(자료당 2요청).
- 채점은 LLM이 아니라 정답 인덱스를 비교하는 Python 코드다. 재채점 결과가 매번 같다.
- 상태는 사용자별 `gr.State`(프로세스 메모리)에만 있다. DB·계정·학습 이력은 없다.

| 파일 | 역할 |
|---|---|
| `core.py` | 스키마·프롬프트·체인·검증 게이트·셔플·데모·채점·질문 유보·리포트 |
| `app.py` | Gradio 화면·이벤트·상태·오류 안내 (CSS·JS 인라인) |
| `profiles.py` | 가상 직군 5종·학습 단계 3종 정의, 예제 로더 |
| `evaluation.py` + `data/` | 오프라인·라이브 평가 하네스, 개발용 12 + holdout 12 사례, 출처 대장 |
| `scripts/check_publication.py` | 비밀정보 패턴 검사 (CI에서 실행) |

## 기술적 결정

| 결정 | 대안 | 선택 이유 | 대가(trade-off) |
|---|---|---|---|
| 설명·퀴즈를 `RunnableParallel` 두 분기로 | 설명 → 퀴즈 순차 체인 | 둘 다 원문만 보면 되므로 지연을 줄인다 | 요청 수·비용은 그대로 2배. 퀴즈가 설명과 어긋날 수 있다 |
| 정답 위치를 코드로 셔플 | 프롬프트 지시만 | 지시가 있어도 원출력 62.5%가 1번 위치였다 | 위치 편향은 숨기지만 오답 선택지의 의미 품질은 해결하지 못한다 |
| 원문 인용 게이트 (`validate_result`) | 출력만 스키마 검사 | 근거 없는 설명을 화면에 올리지 않기 위해 | 인용이 원문에 있다는 것이 인용이 주장을 뒷받침한다는 뜻은 아니다 |
| 채점은 Python, LLM 채점 없음 | LLM 채점 | 결정적이고 비용 0 | 서술형 채점은 할 수 없다 |
| 라이브 기본값 꺼짐 + `max_retries=0` + 실패 시 quota 환불 | 기본값 켜짐, 자동 재시도 | 공개 배포에서 비용이 새지 않게 | quota가 프로세스 메모리라 재시작하면 초기화된다 |
| 채점 잠금을 `grade_once()`로 분리 (PR #1) | `grade()` 안에서 잠금 | `grade()`를 순수 함수로 둔 기존 테스트 60개를 그대로 유지 | 잠금 상태가 결과 dict(세션 state)에 섞인다 |

## 트러블슈팅 (요약 → 상세는 [docs/TROUBLESHOOTING.md](docs/TROUBLESHOOTING.md))

- **잠금 회귀 테스트가 잠금 없는 코드에서도 통과** → `check()` 반환값이 4개라 `radio_upds=[]`, `all([])`가 참 → 개수 단언 추가 (수정 전 코드에서 `0 != 3`으로 실패 확인, `ff594d5`)
- **채점 잠금이 화면에서만 동작** → 서버 함수는 매번 새로 채점 → `grade_once()`로 첫 답 고정 (서버 직접 호출 3/3 리포트 → 거부, `989e351`·`7d7afdf`)
- **LLM이 정답을 한 위치에 몰아 둠** → 프롬프트 지시로는 보장되지 않음 → 코드 셔플, 독립 추출 (최대 점유 62.5% → 29.2%)
- **모순 자료에서 한쪽을 단정, 고치려다 모호 사례가 악화** → 고정 시작 문구가 새어 나온 것으로 추정 → 되돌리고 WIP 브랜치에 보존 (모순 사례 4/10 → 10/10이었지만 모호 사례 10/10이 "상충" 문장으로 시작)
- **문서의 콜드스타트 "~30초"가 실측과 다름** → 측정 기록 없이 적힌 값 → 42.8초·63.4초 실측값으로 교체

## 실행 방법

사전 요구: Python 3.11. 샘플 데모는 키 없이 돈다.

```bash
git clone https://github.com/jang961111-hash/ax-first-step.git
cd ax-first-step
python3.11 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
python app.py   # http://127.0.0.1:7860 → 예제 불러오기 → 복습 자료 만들기 → 세 문제 채점
```

테스트 (OpenAI를 호출하지 않는다. CI와 같은 순서):

```bash
python -m unittest discover -v          # 66건
python scripts/check_publication.py     # 비밀정보 패턴 검사
python evaluation.py                    # 오프라인 평가 배선 확인 (fixture라 1.0이 정상, 품질 수치 아님)
```

실제 AI 생성 (유료, 생성 1회 약 1원):

```bash
# .env.example을 참고해 레포 폴더에 .env를 만들고 OPENAI_API_KEY를 넣는다
AX_LIVE_ENABLED=1 python app.py         # 화면에서 "AI 생성" + 외부 전송 동의 선택
AX_LIVE_ENABLED=1 python evaluation.py --live --max-cases 4   # 평가셋 라이브 측정
```

| 환경변수 | 기본값 | 역할 |
|---|---|---|
| `OPENAI_API_KEY` | 없음 | AI 생성·질문에 필요 |
| `AX_LIVE_ENABLED` | `0` | `1`일 때만 실제 모델 호출 허용 |
| `AX_MODEL` | `gpt-4o-mini` | 모델 변경 |
| `AX_MAX_LIVE_RUNS` | `20` | 프로세스당 라이브 호출 한도 (실패하면 환불) |
| `HOST` / `PORT` | `127.0.0.1` / `7860` | 외부 바인딩에서 AI를 켜려면 `AX_APP_USER`·`AX_APP_PASSWORD`가 있어야 기동한다 |

- `app.py`는 레포 폴더의 `.env`와 **부모 폴더의 `.env`도** 읽는다(`app.py:12-13`). 값은 출력하지 않는다.
- Docker: `docker build -t ax-first-step . && docker run --rm -p 127.0.0.1:7860:7860 ax-first-step` (`AX_LIVE_ENABLED=0` 고정 이미지).

## 알려진 한계

- 인용이 원문에 있다는 것과 그 인용이 답을 뒷받침한다는 것은 다르다. 기계 검사는 형식(근거 유무·인용 존재)만 본다. 의미 정확도는 측정하지 않았다.
- 모순 자료 질문에서 한쪽을 단정하는 문제는 main에서 **미해결**이다([트러블슈팅 4](docs/TROUBLESHOOTING.md#4-모순-자료에서-한쪽을-단정했고-고치려다-인접-사례를-악화시켜-되돌렸다)).
- 프롬프트는 자료 안의 지시를 무시하라고 하지만 인젝션 방어를 보장하지 않는다.
- 인증·권한·감사 로그·학습 이력·파일 업로드·사내 검색(RAG)은 범위 밖이다. quota와 상태는 프로세스 메모리에만 있다.
- 평가 사례는 직접 만든 가상 자료이고 표본이 작다(생성 24사례, 반복 측정 n=10).

## 문서

| 문서 | 내용 |
|---|---|
| [docs/TROUBLESHOOTING.md](docs/TROUBLESHOOTING.md) | 트러블슈팅 5건 상세 |
| [docs/RETROSPECTIVE.md](docs/RETROSPECTIVE.md) | 회고 (KPT, 다시 만든다면, 사후 보완 내역, 공개 전 남은 일) |
| [docs/EVALUATION.md](docs/EVALUATION.md) | 평가 지표와 holdout 설계 |
| [docs/DATA_POLICY.md](docs/DATA_POLICY.md) · [docs/DEPLOYMENT.md](docs/DEPLOYMENT.md) | 출처·데이터 정책, 배포 원칙 |
| `LIVE_VERIFICATION.md`, `reports/` | 2026-09-22 당시 실제 API 기록 |
| `PROGRESS.md` | 2026-09-22 작업 기록 |

## 회고

- 하루 만에 기능은 다 갖췄지만, 사후에 다시 재 보니 테스트·자동 지표가 통과한 자리에 결함이 셋 있었다.
- 가장 크게 배운 것은 "테스트가 통과했다"와 "테스트가 버그를 잡을 수 있다"가 다른 말이라는 점이다. 새 테스트는 수정 전 코드에서 실패하는지까지 확인한다.
- 모순 자료 수정은 목표 사례만 보면 성공이었지만 옆 사례를 나쁘게 만들어 되돌렸다. 상세는 [docs/RETROSPECTIVE.md](docs/RETROSPECTIVE.md).

## 라이선스

[MIT](LICENSE) © 2026 Byeongheon Jang
