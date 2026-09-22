# 작업 기록

2026-09-22: 사용자 요청에 따라 AX 첫걸음의 별도 참고 구현을 작성. 기존 submission 파일은 변경하지 않음. 원문/결과 비교 UI, LangChain 병렬 생성, 구조화 출력, 근거 검사, 세션별 퀴즈, 채점, 데모 구현. 노트북·재구현 안내·발표 구성 추가. 사용자 API 사용 허락 후 gpt-4o-mini 실제 생성 2회 확인. 자동 테스트 9개와 브라우저 샘플 흐름 통과. 상세 검증·남은 품질 한계는 LIVE_VERIFICATION.md 참조.
2026-09-22: 현업 확장 준비. 공식 공개 출처 10개와 사용 정책, 제품 계획, 평가 기준, 배포 준비물 추가. 4직군·3학습단계·가상 평가자료 12개·offline evaluator 추가. 실제 API 기준선 4개를 기록했으며 의미 정확성은 사람 검토 필요. 전체 테스트 29개 통과. Claude Fable 인수인계 절차는 FABLE_HANDOFF.md.
2026-09-22: holdout 평가자료 12개 추가(data/holdout_cases.json). 개발용 12개와 주제·원문 비중복, 4직군×3단계 조합 각 1회, 특수 유형 7종(긴 자료 2,021자·근거 부족·모순·지시문 삽입·유보 필요·유사 개념·정답 비확정) 포함. 전 사례 example_eligible=false로 화면 예제·프롬프트 개발에서 격리. evaluation.py에 --cases-file 옵션과 결과 cases_file 표기 추가. 이유: 거부 기능(P0) 구현 전에 채점 잣대를 먼저 확보(PRODUCT_PLAN 4단계 원칙). 검증: unittest 38개 전부 통과(신규 test_holdout 9개 포함), check_publication PASS, API 호출 0회. 남은 문제: holdout의 의미 품질은 사람 검토 전이며 2인 평가표 미작성. 다음 작업: 답할 수 없는 질문 거부 기능(P0) → holdout으로 거부율 측정, 사람 평가표(P1).
