#!/bin/bash
# HF Spaces 배포 번들 생성기 — dist-space/ 폴더를 통째로 Space에 업로드하면 된다.
# 기본은 교육용 데모 전용(AX_LIVE_ENABLED=0 안내 포함, API 키 불필요·비용 0원).
set -euo pipefail
cd "$(dirname "$0")/.."
rm -rf dist-space && mkdir -p dist-space/data dist-space/assets

cp app.py core.py profiles.py dist-space/
cp data/evaluation_cases.json dist-space/data/
# 로고: 로컬 assets에 있을 때만 포함 (빼고 싶으면 dist-space/assets/에서 삭제 → 워드마크 폴백)
[ -f assets/skax-logo.svg ] && cp assets/skax-logo.svg dist-space/assets/ && echo "· 로고 포함됨 (빼려면 dist-space/assets/skax-logo.svg 삭제)"

cp requirements.txt dist-space/requirements.txt

cat > dist-space/README.md << 'MD'
---
title: AX 첫걸음 — 신입사원 교육 복습 데모
emoji: 🛬
colorFrom: red
colorTo: yellow
sdk: gradio
sdk_version: 6.28.0
app_file: app.py
pinned: false
---

# AX 첫걸음 (교육용 가상 데모)

SKALA 교육생이 학습 목적으로 만든 **교육용 가상 데모 버전**입니다.
SK AX의 공식 서비스·공식 교육과정·내부 자료가 아니며, 로고·상표는 SK㈜ AX의 자산으로 교육 목적 표시로만 사용했습니다.

기본 실행은 **샘플 데모 전용**(외부 API 호출·비용 없음)입니다.

## Space 설정 (Settings → Variables 에 추가)

| Variable | Value | 이유 |
|---|---|---|
| `HOST` | `0.0.0.0` | Spaces 컨테이너 외부 바인딩 |
| `AX_LIVE_ENABLED` | `0` | 데모 전용 고정 — AI 생성(유료) 차단 |
MD
echo "· dist-space/ 생성 완료:"; find dist-space -type f | sort
