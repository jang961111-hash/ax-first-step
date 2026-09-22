# 저장소와 배포

## 현재 배포 (2026-09-22)

- **라이브**: https://ax-first-step.onrender.com — Render 무료 티어(Blueprint: render.yaml), 데모 전용(AX_LIVE_ENABLED=0, API 키 미탑재, 비용 0원)
- **저장소**: GitHub private `jang961111-hash/ax-first-step`. `main`은 로고 제외(클린), `deploy`는 로고 포함 — **Render는 deploy 브랜치만 감시**
- **재배포**: main에서 작업·커밋 후 `git checkout deploy && git merge main && git push` (브랜치 전환 후 로컬 로고는 `git restore --source=deploy --worktree -- assets/skax-logo.svg`로 복원)
- **무료 티어 특성**: 15분 미접속 시 슬립, 첫 접속 ~30초. 시연 전 미리 한 번 열어둘 것
- HF Spaces는 2026년 기준 Gradio 호스팅이 PRO 유료화되어 미채택(번들 생성기 scripts/build_space.sh는 유지)

## 추천 경로

개인 GitHub 저장소에서 이력·검증을 관리하고, 처음에는 Gradio를 실행할 수 있는 Python/컨테이너 호스팅에 인증된 파일럿을 올립니다. 정적 소개 페이지가 필요하면 GitHub Pages, React 중심 UI로 확장할 때 Vercel 프런트엔드+Python API를 검토합니다.

GitHub 저장소에 코드를 올리는 일과 웹 서비스를 배포하는 일은 별개입니다. GitHub Pages는 정적 호스팅이므로 현재의 Python/Gradio 서버를 그대로 실행할 수 없습니다. [GitHub 공식 설명](https://docs.github.com/en/pages/getting-started-with-github-pages/what-is-github-pages)

Vercel은 Python ASGI/WSGI 앱을 지원합니다. 다만 현재 코드는 장기 실행 Gradio 서버와 메모리 세션·프로세스 한도를 전제로 하므로, 그대로 호환된다고 약속하지 않습니다. 도입 시 FastAPI 경로·외부 세션/사용량 저장·런타임 제한을 확인해야 합니다. [Vercel Python 문서](https://vercel.com/docs/functions/runtimes/python)

Hugging Face Spaces는 Gradio SDK와 Secrets를 제공하므로 학습용 배포 후보입니다. 실제 업로드와 키 등록, 과금 플랜 선택은 아직 수행하지 않았습니다. [Spaces 문서](https://huggingface.co/docs/hub/spaces-overview)

## 로컬

```bash
python app.py
```

기본 localhost:7860. `.env`는 파일에 직접 저장하고 커밋하지 않습니다. 실행 중인 구버전 서버를 먼저 종료하거나 PORT를 바꿉니다.

## 컨테이너 파일럿

```bash
docker build -t ax-onboarding-lab .
docker run --rm -p 127.0.0.1:7860:7860 ax-onboarding-lab
```

기본 컨테이너는 `AX_LIVE_ENABLED=0`인 데모 전용입니다. 실제 API가 필요하면 호스팅 플랫폼의 비밀값 저장소에서 다음을 등록합니다. 키·비밀번호를 Dockerfile·GitHub·브라우저 코드에 넣지 않습니다.

- OPENAI_API_KEY: 개인 프로젝트용 키(공용 수업 키를 공개 서비스에 연결하지 않음)
- AX_MODEL: gpt-4o-mini
- AX_LIVE_ENABLED: 1
- AX_APP_USER / AX_APP_PASSWORD: 제한된 파일럿 접속 계정
- AX_MAX_LIVE_RUNS: 기본20, 한 프로세스에서 시작한 AI 생성 횟수 제한
- HOST: 0.0.0.0 / PORT: 호스팅 지정 포트

외부 바인딩에서 키를 사용하며 인증을 설정하지 않으면 시작을 차단합니다. 다만 공유 비밀번호는 기업 SSO가 아니며 HTTPS 종료는 호스팅이 담당해야 합니다. 프로세스 한도는 재시작 시 초기화되고 다중 인스턴스에 공유되지 않습니다. 외부 공개 서비스에는 영구 사용자별 quota·rate limit·비용 경보가 추가로 필요합니다. 현재 기본 자료당 모델 요청 2개, 재시도 0, 출력 토큰 제한을 둡니다.

## GitHub 공개 전

`python scripts/check_publication.py`는 알려진 비밀 패턴과 환경 파일·원문/압축파일 포함 여부를 검사합니다. 모든 비밀이나 사용권 문제를 탐지하는 도구는 아니므로 변경 내용을 검토합니다.

회사 공식 GitHub 조직에 올리려면 해당 조직의 권한과 승인이 필요합니다. 개인 프로젝트에는 비공식·가상 도입임을 표시합니다. 외부 자료는 링크/자체 요약만 포함하고, 포괄 사용권이 확인되지 않은 원문·로고·폰트를 배포하지 않습니다. 코드와 자료의 오픈소스 라이선스 선택은 권리 확인 후 별도로 결정합니다.

현재 제공한 Dockerfile과 CI 설정은 배포 준비물입니다. 원격 CI 성공 또는 클라우드 배포 완료를 의미하지 않습니다.
