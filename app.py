import html
import os
from pathlib import Path

import gradio as gr
from dotenv import load_dotenv

from core import DEMO_ANSWERABLE_QUESTION, DEMO_UNANSWERABLE_QUESTION, SAMPLE, ask, build_report, generate, grade_once
from profiles import LEVEL_CHOICES, LEVEL_LABELS, ROLE_GUIDES, load_examples

ROOT = Path(__file__).resolve().parent
load_dotenv(ROOT / ".env")
load_dotenv(ROOT.parent / ".env")

CSS = """
html {scroll-behavior:smooth;}
/* 디자인 토큰 — SK커리어스저널 문법 차용: 밝은 피치 바탕, 레드는 타이포·액션에만.
   색상은 공개 CI 참고값(자체 표기): sk-red #EA002C, sk-orange #F47725.
   peach-mist #FFF1EC / peach-deep #FFE3D8 / ink #2B2320 / cloud #FFFFFF.
   공식 로고는 사용자 결정으로 화면에만 임베드(assets/는 gitignore — 저장소 미포함, 폴백은 워드마크). 전용 서체 미사용. */
.gradio-container {max-width:1280px!important;background:linear-gradient(175deg,#fff1ec 0%,#ffe9e0 40%,#fdf6f2 100%);color:#2b2320;font-family:'Apple SD Gothic Neo','Malgun Gothic',sans-serif;}
#topbar {position:sticky;top:0;z-index:60;display:flex;align-items:center;gap:12px;padding:10px 18px;margin:-8px -8px 6px;background:rgba(255,244,238,.85);backdrop-filter:blur(10px);border-bottom:1px solid #ffd9c9;border-radius:0 0 14px 14px;}
#topbar {flex-wrap:nowrap;min-width:0;}
#topbar .logo {height:30px;vertical-align:middle;flex:none;}
#topbar .wordmark {font-weight:800;font-size:17px;letter-spacing:-.5px;color:#2b2320;white-space:nowrap;flex:none;}
/* 라이트 강제 리다이렉트 전 찰나의 다크 렌더 안전망 */
.dark .gradio-container {background:linear-gradient(175deg,#fff1ec 0%,#ffe9e0 40%,#fdf6f2 100%)!important;color:#2b2320!important;--body-text-color:#2b2320;--background-fill-primary:#ffffff;--background-fill-secondary:#fff1ec;--block-background-fill:#ffffff;--input-background-fill:#ffffff;--border-color-primary:#ffd9c9;}
#topbar .wordmark b {color:#ea002c;}
#topbar .tag {margin-left:auto;font-size:11.5px;font-weight:700;color:#8f2f12;background:#ffe3d8;padding:4px 10px;border-radius:999px;white-space:nowrap;}
#hero {position:relative;overflow:hidden;display:flex;flex-wrap:wrap;gap:28px;align-items:center;padding:44px 44px 58px;border-radius:24px;background:#fff7f3;box-shadow:0 14px 40px rgba(234,0,44,.07);}
#hero::before {content:"";position:absolute;inset:-40%;z-index:0;pointer-events:none;
  background:radial-gradient(38% 45% at 22% 28%,rgba(234,0,44,.30),transparent 62%),
             radial-gradient(42% 50% at 76% 16%,rgba(244,119,37,.34),transparent 65%),
             radial-gradient(52% 56% at 62% 88%,rgba(255,168,118,.42),transparent 62%),
             radial-gradient(34% 40% at 6% 82%,rgba(255,96,124,.22),transparent 60%);
  filter:blur(44px);animation:aurora 16s ease-in-out infinite alternate;}
@keyframes aurora {0%{transform:translate3d(-2%,-1.5%,0) scale(1);}100%{transform:translate3d(2%,2%,0) scale(1.07);}}
.hero-copy {flex:1 1 380px;min-width:280px;position:relative;z-index:1;}
.hero-copy .pill {display:inline-block;background:#fff;border:1.5px solid #ffc9b4;color:#ea002c;font-weight:800;font-size:12.5px;letter-spacing:.8px;padding:7px 16px;border-radius:999px;box-shadow:0 4px 14px rgba(234,0,44,.10);}
.hero-copy h1 {margin:16px 0 10px;font-size:clamp(27px,4.6vw,46px);line-height:1.16;font-weight:800;letter-spacing:-1.8px;color:#ea002c;}
.hero-copy h1 small {display:block;font-size:.42em;font-weight:700;color:#2b2320;letter-spacing:-.3px;margin-top:8px;}
.hero-copy p {color:#6b5a52;font-size:14.5px;line-height:1.75;max-width:52ch;}
.hero-stats {flex:0 1 300px;display:grid;gap:12px;position:relative;z-index:1;min-width:240px;}
.stat {display:flex;align-items:baseline;gap:12px;background:rgba(255,255,255,.88);border:1px solid #ffe0d2;border-radius:16px;padding:13px 18px;box-shadow:0 6px 18px rgba(43,35,32,.05);}
.stat em {font-style:normal;font-weight:800;font-size:21px;color:#ea002c;letter-spacing:-.5px;min-width:74px;}
.stat span {font-size:12.5px;color:#6b5a52;line-height:1.4;}
.runway {position:absolute;left:44px;right:44px;bottom:26px;z-index:1;height:5px;border-radius:99px;background:linear-gradient(90deg,#ea002c 0%,#f47725 55%,#ffd9c9 100%);opacity:.85;}
.runway i {position:absolute;left:17%;top:50%;transform:translate(-50%,-50%);width:15px;height:15px;border-radius:50%;background:#fff;border:4px solid #ea002c;box-shadow:0 0 0 5px #ffffff88;}
.hero-values {display:flex;flex-wrap:wrap;gap:7px;margin-top:14px;position:relative;z-index:1;}
.hero-ask {display:flex;align-items:center;gap:12px;margin-top:16px;max-width:430px;background:#fff;border:1.5px solid #ffd9c9;border-radius:999px;padding:13px 18px;box-shadow:0 10px 30px rgba(234,0,44,.12);text-decoration:none;position:relative;z-index:1;transition:transform .15s ease, box-shadow .15s ease;}
.hero-ask:hover {transform:translateY(-2px);box-shadow:0 14px 34px rgba(234,0,44,.18);}
.hero-ask .ha-icon {flex:none;}
.hero-ask .ha-text {color:#8a766c;font-size:13.5px;flex:1;}
.hero-ask .ha-key {flex:none;color:#ea002c;font-weight:800;border:1px solid #ffd9c9;border-radius:6px;padding:1px 7px;font-size:12px;background:#fff1ec;}
.hero-values span {font-size:11.5px;color:#8f2f12;background:rgba(255,255,255,.8);border:1px solid #ffd9c9;border-radius:999px;padding:4px 11px;}
.hero-values b {color:#ea002c;margin-right:4px;}
#story {margin:20px 4px 0;background:#221713;border-radius:24px;padding:52px 40px 46px;text-align:center;}
#story .story-quote {margin:0 0 26px;color:#fff;font-size:clamp(21px,3.4vw,32px);font-weight:800;letter-spacing:-1px;line-height:1.35;}
#story .story-lines p {margin:13px auto;max-width:56ch;color:#d8c7bd;font-size:14.5px;line-height:1.75;}
#story .story-lines p.strong {color:#fff;font-weight:700;margin-top:22px;}
#story .story-lines em {font-style:normal;color:#ff9d66;font-weight:700;}
#scenarios {margin:18px 4px 0;}
#scenarios .sc-head small {font-weight:800;font-size:11.5px;letter-spacing:2px;color:#b34700;text-transform:uppercase;}
#scenarios .sc-head h3 {margin:4px 0 0;font-size:19px;font-weight:800;letter-spacing:-.5px;color:#2b2320;}
.sc-stage {display:grid;margin-top:10px;}
.sc-slide {grid-area:1/1;opacity:0;background:#fff;border:1px solid #ffe0d2;border-radius:16px;padding:16px 20px;box-shadow:0 6px 18px rgba(43,35,32,.05);animation:scSlide 32s infinite;}
.sc-slide:nth-child(1){animation-delay:0s} .sc-slide:nth-child(2){animation-delay:8s}
.sc-slide:nth-child(3){animation-delay:16s} .sc-slide:nth-child(4){animation-delay:24s}
.sc-persona {display:flex;gap:12px;align-items:flex-start;}
.sc-avatar {font-size:26px;flex:none;}
.sc-persona strong {font-size:14.5px;color:#2b2320;}
.sc-persona strong em {font-style:normal;font-size:11px;font-weight:800;color:#a3001f;background:#ffe3e8;border-radius:999px;padding:2px 8px;margin-left:6px;vertical-align:1px;}
.sc-persona p {margin:3px 0 0;font-size:13px;color:#6b5a52;}
.sc-flow {display:flex;flex-wrap:wrap;gap:6px;align-items:center;margin-top:12px;}
.sc-flow i {font-style:normal;color:#b34700;font-weight:800;}
.sc-step {opacity:0;background:#fff1ec;border:1px solid #ffd9c9;color:#8f2f12;font-size:12.5px;font-weight:700;padding:6px 11px;border-radius:999px;animation:scChip 32s infinite;}
.sc-step.sc-value {background:#ea002c;border-color:#ea002c;color:#fff;}
.sc-slide:nth-child(1) .sc-step:nth-of-type(1){animation-delay:.5s} .sc-slide:nth-child(1) .sc-step:nth-of-type(2){animation-delay:1.1s} .sc-slide:nth-child(1) .sc-step:nth-of-type(3){animation-delay:1.7s} .sc-slide:nth-child(1) .sc-step:nth-of-type(4){animation-delay:2.3s} .sc-slide:nth-child(1) .sc-step:nth-of-type(5){animation-delay:3.1s}
.sc-slide:nth-child(2) .sc-step:nth-of-type(1){animation-delay:8.5s} .sc-slide:nth-child(2) .sc-step:nth-of-type(2){animation-delay:9.1s} .sc-slide:nth-child(2) .sc-step:nth-of-type(3){animation-delay:9.7s} .sc-slide:nth-child(2) .sc-step:nth-of-type(4){animation-delay:10.3s} .sc-slide:nth-child(2) .sc-step:nth-of-type(5){animation-delay:11.1s}
.sc-slide:nth-child(3) .sc-step:nth-of-type(1){animation-delay:16.5s} .sc-slide:nth-child(3) .sc-step:nth-of-type(2){animation-delay:17.1s} .sc-slide:nth-child(3) .sc-step:nth-of-type(3){animation-delay:17.7s} .sc-slide:nth-child(3) .sc-step:nth-of-type(4){animation-delay:18.3s} .sc-slide:nth-child(3) .sc-step:nth-of-type(5){animation-delay:19.1s}
.sc-slide:nth-child(4) .sc-step:nth-of-type(1){animation-delay:24.5s} .sc-slide:nth-child(4) .sc-step:nth-of-type(2){animation-delay:25.1s} .sc-slide:nth-child(4) .sc-step:nth-of-type(3){animation-delay:25.7s} .sc-slide:nth-child(4) .sc-step:nth-of-type(4){animation-delay:26.3s} .sc-slide:nth-child(4) .sc-step:nth-of-type(5){animation-delay:27.1s}
@keyframes scSlide {0%{opacity:0;transform:translateY(8px);} 2%,25%{opacity:1;transform:none;} 28%,100%{opacity:0;}}
@keyframes scChip {0%{opacity:0;transform:translateY(6px);} 2.5%,24%{opacity:1;transform:none;} 27%,100%{opacity:0;}}
.journey {display:flex;align-items:stretch;gap:0;padding:20px 4px 8px;overflow-x:auto;}
.journey .j-step {flex:1;display:flex;flex-direction:column;gap:5px;padding:12px 16px;background:#fff;border-radius:14px;box-shadow:0 3px 12px rgba(43,35,32,.06);min-width:150px;}
.journey .j-step em {font-style:normal;font-weight:800;color:#b34700;font-size:12px;letter-spacing:2px;}
.journey .j-step.active em {color:#ea002c;}
.journey .j-step span {font-weight:700;font-size:14px;color:#2b2320;}
.journey .j-link {align-self:center;flex:0 0 26px;height:3px;margin:0 2px;border-radius:9px;background:linear-gradient(90deg,#ea002c55,#f4772555);}
.concept {padding:16px 20px;margin:14px 0;background:#fff;border-left:4px solid #ea002c;border-radius:0 14px 14px 0;box-shadow:0 3px 14px rgba(43,35,32,.05);}
.work-example {padding:16px 20px;background:#fff;border-left:4px solid #f47725;border-radius:0 14px 14px 0;box-shadow:0 3px 14px rgba(43,35,32,.05);}
.work-example small {color:#b34700;font-weight:700;letter-spacing:1px;}
.source-note {color:#6b5a52;font-size:13px;}
.concept blockquote {border-left:2px solid #f47725;padding-left:14px;color:#5c4c44;}
.score-track {height:12px;border-radius:8px;background:#ffe3d8;overflow:hidden;margin:12px 0 20px;}
.score-fill {height:100%;background:linear-gradient(90deg,#ea002c,#f47725);}
.answer-badge {display:inline-block;padding:4px 10px;border-radius:999px;font-size:13px;font-weight:700;background:#e6f2ec;color:#185641;}
.answer-badge.review {background:#ffe3e8;color:#a3001f;}
.prose {line-height:1.8;}
ul.options, .options, [role="listbox"] {background:#ffffff!important;color:#2b2320!important;border:1px solid #ffd9c9!important;box-shadow:0 12px 30px rgba(43,35,32,.16)!important;z-index:9999!important;}
ul.options li, [role="option"] {background:#ffffff;}
ul.options li:hover, [role="option"]:hover {background:#fff1ec;}
button:focus-visible {outline:3px solid #ea002c!important;outline-offset:3px;}
@media(prefers-reduced-motion:reduce){*{animation:none!important;transition:none!important;}}
@media(max-width:900px){
  #hero {padding:26px 20px 44px;gap:18px;min-width:0;}
  .hero-copy {flex:1 1 100%;min-width:0;}
  .hero-copy p {max-width:none;}
  .runway {left:20px;right:20px;bottom:18px;}
  .hero-stats {flex:1 1 100%;grid-template-columns:1fr;min-width:0;}
  .stat em {font-size:18px;min-width:64px;}
  .journey .j-step {min-width:128px;padding:10px 12px;}
  #topbar {margin:-8px -4px 4px;}
}
@media(max-width:640px){
  #topbar {padding:8px 12px;gap:8px;}
  #topbar .logo {height:22px;}
  #topbar .wordmark {font-size:14px;}
  #topbar .tag {font-size:10px;padding:3px 8px;overflow:hidden;text-overflow:ellipsis;max-width:55%;}
  #hero {padding:22px 16px 40px;}
  #story {padding:34px 18px 30px;}
  .hero-copy .pill {font-size:11px;padding:6px 12px;}
  .runway {left:16px;right:16px;}
  .journey {flex-direction:column;gap:8px;overflow:visible;padding:16px 2px 6px;}
  .journey .j-step {min-width:0;}
  .journey .j-link {width:3px;height:16px;flex:none;margin:0 0 0 24px;align-self:flex-start;}
}
@media(min-width:901px){
  .hero-stats {grid-template-columns:1fr;}
}
@media(prefers-reduced-motion:reduce){
  .sc-stage{display:block;}
  .sc-slide{opacity:1!important;margin-bottom:10px;}
  .sc-step{opacity:1!important;}
}
"""

# 폰 시스템이 다크모드여도 화면이 깨지지 않게 라이트 테마로 고정한다.
# (커스텀 CSS가 라이트 전제 — 다크 대응은 별도 과제로 두고 우선 고정)
FORCE_LIGHT_JS = """
() => {
  const url = new URL(window.location.href);
  if (url.searchParams.get('__theme') !== 'light') {
    url.searchParams.set('__theme', 'light');
    window.location.replace(url.toString());
    return;
  }
  // 히어로 CTA: 해시 앵커는 Gradio SPA 라우팅과 충돌해 스크롤이 튕긴다 —
  // 주소를 건드리지 않고 JS로 직접 (탭 전환 → 스크롤 → 예시 질문 채움 → 포커스)
  document.addEventListener('click', (e) => {
    const cta = e.target.closest('.hero-ask');
    if (!cta) return;
    e.preventDefault();
    const reviewTab = [...document.querySelectorAll('button[role=tab]')]
      .find(b => b.textContent.includes('오늘의 복습'));
    if (reviewTab && reviewTab.getAttribute('aria-selected') !== 'true') reviewTab.click();
    setTimeout(() => {
      const target = document.getElementById('ask-section');
      if (target) target.scrollIntoView({behavior: 'smooth', block: 'start'});
      const box = [...document.querySelectorAll('textarea, input[type=text]')]
        .find(i => (i.placeholder || '').includes('환각'));
      if (box) {
        const proto = box.tagName === 'TEXTAREA' ? window.HTMLTextAreaElement.prototype : window.HTMLInputElement.prototype;
        Object.getOwnPropertyDescriptor(proto, 'value').set.call(box, '환각은 무엇인가요?');
        box.dispatchEvent(new Event('input', {bubbles: true}));
        setTimeout(() => box.focus({preventScroll: true}), 500);
      }
    }, 180);
  });
}
"""

def safe(value):
    return html.escape(str(value))

def server_settings():
    host = os.getenv("HOST", "127.0.0.1")
    username, password = os.getenv("AX_APP_USER"), os.getenv("AX_APP_PASSWORD")
    if bool(username) != bool(password):
        raise ValueError("AX_APP_USER와 AX_APP_PASSWORD를 함께 설정해 주세요.")
    if host not in ("127.0.0.1", "localhost", "::1") and os.getenv("OPENAI_API_KEY") and os.getenv("AX_LIVE_ENABLED", "0") == "1" and not username:
        raise ValueError("외부 접속에서 AI 생성을 사용하려면 AX_APP_USER와 AX_APP_PASSWORD를 설정해 주세요.")
    return {"server_name": host, "server_port": int(os.getenv("PORT", "7860")), "auth": (username, password) if username else None}

def cost_badge(result):
    meta = result.get("metadata", {}) or {}
    if result.get("mode") != "AI 생성":
        return "고정 데모 · API 비용 0"
    usage = meta.get("token_usage") or {}
    tokens = sum(v.get("total_tokens", 0) for v in usage.values()) if isinstance(usage, dict) else 0
    return f"{meta.get('elapsed_seconds', '?')}초 · {tokens:,} 토큰"

REVIEW_GUIDE = ("<details class='source-note'><summary>🔍 교육 담당자 검수 포인트</summary><ul>"
    "<li>정답이 하나뿐인가 — 다른 선택지도 맞게 읽히면 검수 요청 대상</li>"
    "<li>근거 문장이 설명·정답을 실제로 뒷받침하는가 — 인용이 존재한다는 것과 내용이 맞다는 것은 다릅니다</li>"
    "<li>설명 난이도가 선택한 학습 단계에 맞는가</li></ul>"
    "<p>자동 검사는 형식(근거 존재·구조·선택지 중복)만 봅니다. 위 3가지는 사람 검토 항목입니다.</p></details>")

def render_lesson(result):
    lesson = result["lesson"]
    blocks = [f"<small>{safe(result['mode'])} · {safe(LEVEL_LABELS.get(result['level'], result['level']))} · {safe(result.get('role', '공통'))} · {safe(cost_badge(result))}</small>", f"<h2>{safe(lesson['title'])}</h2>", f"<p>{safe(lesson['summary'])}</p>"]
    for c in lesson["concepts"]:
        blocks.append(f"<section class='concept'><h3>{safe(c['term'])}</h3><p>{safe(c['explanation'])}</p><details><summary>교육자료에서 근거 확인</summary><blockquote>{safe(c['evidence'])}</blockquote></details></section>")
    blocks.append(f"<section class='work-example'><small>직무에 연결하기 · 가상 사례</small><h3>업무에서는 어떻게 쓰일까요?</h3><p>{safe(lesson['analogy'])}</p></section><h3>이 자료로 알 수 없는 것</h3><p>{safe(lesson['limitation'])}</p>")
    blocks.append(REVIEW_GUIDE)
    return "".join(blocks)

def run(source, level, mode, consent, role="공통"):
    try:
        result = generate(source, level, mode, consent, role=role)
        updates = [gr.update(label=q["question"], choices=[(o, i) for i, o in enumerate(q["options"])], value=None, visible=True, interactive=True) for q in result["quiz"]["questions"]]
        return result, render_lesson(result), "복습 자료를 준비했습니다. 문제를 풀고 이해도를 확인해 보세요.", *updates, "", gr.update(visible=True)
    except Exception as exc:
        message = str(exc) if isinstance(exc, ValueError) else "AI 요청에 실패했습니다. 키·네트워크·모델 접근 권한을 확인한 뒤 다시 시도해 주세요."
        return None, f"<p>{safe(message)}</p>", message, *[gr.update(value=None, choices=[], visible=False) for _ in range(3)], "", gr.update(visible=False)

def check(result, *answers):
    hidden = gr.update(visible=False)
    keep = [gr.update() for _ in range(3)]
    try:
        score = grade_once(result, answers)
    except ValueError as exc:
        return (f"<p>{safe(exc)}</p>", hidden, hidden, hidden, *keep)
    percentage = round(100 * score['correct'] / score['total']) if score['total'] else 0
    blocks = [f"<h2>{score['correct']} / {score['total']} 정답</h2><div class='score-track' role='progressbar' aria-label='복습 정답률' aria-valuemin='0' aria-valuemax='100' aria-valuenow='{percentage}'><div class='score-fill' style='width:{percentage}%'></div></div>"]
    for i, (q, correct) in enumerate(zip(result["quiz"]["questions"], score["checks"]), 1):
        badge = "정답" if correct else "복습 필요"
        badge_class = "answer-badge" if correct else "answer-badge review"
        blocks.append(f"<section class='concept'><span class='{badge_class}'>{badge}</span><h3>{i}. {safe(q['question'])}</h3><p>정답: {safe(q['options'][q['answer']])}</p><p>{safe(q['explanation'])}</p><details><summary>정답의 원문 근거</summary><blockquote>{safe(q['evidence'])}</blockquote></details></section>")
    # 채점 후 라디오 잠금 — 해설을 본 뒤 답을 바꿔 만점 리포트를 만드는 조작을 차단 (재채점은 자료 재생성으로)
    lock = [gr.update(interactive=False) for _ in range(3)]
    return ("".join(blocks), gr.update(visible=True), gr.update(visible=True), gr.update(value="", visible=False), *lock)

def make_report(result, summary, *answers):
    """A2+A3+B1: 자기설명 한 줄 → 멘토·담당자 공유용 확인 리포트."""
    try:
        return gr.update(value=build_report(result, summary, answers), visible=True,
                         label="복사해서 멘토·교육 담당자에게 공유하세요")
    except ValueError as exc:
        return gr.update(value=str(exc), visible=True, label="안내")

def render_answer(result):
    if result["answerable"]:
        badge = "<span class='answer-badge'>자료 근거 답변</span>"
        body = f"<p>{safe(result['answer'])}</p><details><summary>원문 근거</summary><blockquote>{safe(result['evidence'])}</blockquote></details>"
    elif result.get("abstain_reason") == "자료 내 상충":
        badge = "<span class='answer-badge review'>답변 유보 · 자료 내 상충</span>"
        quotes = "".join(f"<blockquote>{safe(q)}</blockquote>" for q in result["conflict_evidence"])
        body = f"<p>{safe(result['answer'])}</p><details open><summary>서로 어긋나는 원문 두 문장</summary>{quotes}</details><p class='source-note'>자료 안의 설명이 서로 달라 한쪽을 골라 답하지 않았습니다. 자료 작성자에게 어느 쪽이 맞는지 확인해 주세요.</p>"
    else:
        badge = "<span class='answer-badge review'>답변 유보</span>"
        body = f"<p>{safe(result['answer'])}</p><p class='source-note'>자료에 근거가 없는 질문에는 답을 지어내지 않고 유보합니다. 유보는 시스템 오류가 아닙니다.</p>"
    return f"<section class='concept'>{badge}<h3>{safe(result['question'])}</h3>{body}</section>"

def ask_run(source, question, level, mode, consent, role="공통"):
    try:
        return render_answer(ask(source, question, level, mode, consent, role=role))
    except Exception as exc:
        message = str(exc) if isinstance(exc, ValueError) else "AI 요청에 실패했습니다. 키·네트워크·모델 접근 권한을 확인한 뒤 다시 시도해 주세요."
        return f"<p>{safe(message)}</p>"

LOGO_PATH = ROOT / "assets" / "skax-logo.svg"

def logo_html():
    """공식 SK AX 로고는 사용권 미확정이라 저장소에 커밋하지 않는다(assets/는 gitignore).
    로컬 파일이 있으면 화면에만 base64로 임베드하고, 없으면 텍스트 워드마크로 대체한다."""
    if LOGO_PATH.exists():
        import base64
        data = base64.b64encode(LOGO_PATH.read_bytes()).decode()
        return ('<img class="logo" src="data:image/svg+xml;base64,' + data +
                '" alt="SK AX 로고">')
    return ""  # 로고 파일이 없으면(브랜치 전환 등) 옆의 워드마크만 표시

STORY_HTML = """
<section id="story" aria-label="이 도구가 필요한 이유">
<p class="story-quote">“분명히 3문제 다 맞혔는데,<br>왜 내 말로는 설명을 못 하죠?”</p>
<div class="story-lines">
<p>복습을 점수로만 끝내면, ‘아는 것 같은’ 착각이 남습니다.</p>
<p>AI가 요약해 주는 것만 읽으면, 그럴듯한 거짓말(환각)도 함께 삼키게 됩니다.</p>
<p class="strong">그래서 이 도구는 두 가지를 강제합니다.</p>
<p>모든 설명과 정답에 <em>원문 근거 인용</em>을 붙이고,</p>
<p>채점이 끝나면 <em>내 말로 한 줄</em>을 쓰게 합니다.</p>
<p class="strong">설명할 수 있어야, 오늘 배운 게 진짜 내 것이 됩니다.</p>
</div>
</section>
"""

SCENARIOS_HTML = """
<section id="scenarios" aria-label="상황별 사용 시나리오">
<div class="sc-head"><small>이렇게 쓰여요 · 가상 인물 시나리오</small><h3>패기 있게, 스스로 배우는 사람들</h3></div>
<div class="sc-stage">
<article class="sc-slide">
<div class="sc-persona"><span class="sc-avatar">🌱</span><div><strong>개발 신입 새싹님 <em>입문 단계</em></strong><p>"오전 API 교육… 용어부터 막혔어요. 점심시간에 10분만, 스스로 복습할래요."</p></div></div>
<div class="sc-flow"><span class="sc-step">교육자료 붙여넣기</span><i>→</i><span class="sc-step">쉬운 설명 + 원문 근거</span><i>→</i><span class="sc-step">퀴즈 3문제</span><i>→</i><span class="sc-step">한 줄 요약 → 멘토 공유</span><i>=</i><span class="sc-step sc-value">패기 · 자발적 도전</span></div>
</article>
<article class="sc-slide">
<div class="sc-persona"><span class="sc-avatar">☁️</span><div><strong>클라우드운영 신입 구름님 <em>실무 연결</em></strong><p>"장애 대응 자료, 아는 걸로 끝내지 않고 내 업무 판단 기준까지 가볼래요."</p></div></div>
<div class="sc-flow"><span class="sc-step">직군을 클라우드운영으로</span><i>→</i><span class="sc-step">업무 판단 관점 설명</span><i>→</i><span class="sc-step">퀴즈로 확인</span><i>→</i><span class="sc-step">헷갈린 문항 검수 요청</span><i>=</i><span class="sc-step sc-value">SUPEX · 더 높은 기준</span></div>
</article>
<article class="sc-slide">
<div class="sc-persona"><span class="sc-avatar">🔎</span><div><strong>데이터AI 신입 다온님 <em>기초 단계</em></strong><p>"AI가 그럴듯하게 지어내면 어떡하죠? 그냥 믿지 않고 직접 따져 물을래요."</p></div></div>
<div class="sc-flow"><span class="sc-step">자료에 질문하기</span><i>→</i><span class="sc-step">근거 있으면 답변</span><i>→</i><span class="sc-step">근거 없으면 답변 유보</span><i>→</i><span class="sc-step">원문 근거 직접 확인</span><i>=</i><span class="sc-step sc-value">발상의 전환 · 따져 묻기</span></div>
</article>
<article class="sc-slide">
<div class="sc-persona"><span class="sc-avatar">🧑‍🏫</span><div><strong>교육 담당 박대리님 <em>운영 관점</em></strong><p>"신입 30명이 오늘 복습을 했는지, 문제 품질은 괜찮은지 함께 챙깁니다."</p></div></div>
<div class="sc-flow"><span class="sc-step">신입이 리포트 공유</span><i>→</i><span class="sc-step">점수·한 줄 요약 확인</span><i>→</i><span class="sc-step">검수 포인트로 점검</span><i>→</i><span class="sc-step">피드백 회신</span><i>=</i><span class="sc-step sc-value">팀워크 · 함께 성장</span></div>
</article>
</div>
</section>
"""

TUTORIAL_HTML = """
<div class='prose'>
<h2>🧭 처음 오셨나요? 3분 사용법</h2>
<p>이 도구는 <strong>오늘 교육에서 받은 자료를 내 것으로 만드는 복습 도우미</strong>입니다.
자료를 붙여 넣으면 쉬운 설명·직무 연결·복습 문제 3개를 만들어 주고, 마지막에 멘토에게 공유할 확인 리포트까지 뽑아 줍니다.
핵심 원칙은 하나 — <strong>모든 설명·정답에는 원문에서 그대로 복사한 근거 인용이 붙습니다. 인용이 없으면 화면에 오지 못해요.</strong> (내용이 맞는지는 근거를 열어 직접 확인하세요.)</p>

<section class='concept'><h3>STEP 1 · 자료 고르기</h3>
<p>'오늘의 복습' 탭에서 <strong>연습할 교육 주제</strong>를 고르고 <strong>선택한 예제 불러오기</strong>를 누르세요.
처음이라면 기본 예제(API·LLM 기본 · 무료 데모)를 그대로 쓰면 됩니다. 직접 자료를 붙여 넣어도 됩니다(공개·가상 자료만!).</p></section>

<section class='concept'><h3>STEP 2 · 내 상황 맞추기</h3>
<p><strong>학습용 가상 직군</strong>(어떤 관점으로 설명받을지)과 <strong>나의 학습 단계</strong>(입문/기초/실무 연결)를 고르세요.
직군은 학습용 분류일 뿐 실제 부서 배치가 아니에요.</p></section>

<section class='concept'><h3>STEP 3 · 복습 자료 만들기</h3>
<p><strong>복습 자료 만들기</strong> 버튼을 누르면 오른쪽에 개념 설명과 문제 3개가 나타납니다.
각 설명 아래 <strong>'교육자료에서 근거 확인'</strong>을 열면 이 설명이 원문 어느 문장에서 왔는지 직접 볼 수 있어요.</p></section>

<section class='concept'><h3>STEP 4 · 문제 풀고 채점</h3>
<p>세 문제를 모두 고르고 <strong>정답과 해설 확인</strong>. 틀려도 괜찮습니다 — 해설과 원문 근거가 바로 아래 나옵니다.</p></section>

<section class='concept'><h3>STEP 5 · 한 줄 요약으로 마무리</h3>
<p>채점이 끝나면 <strong>'내 말로 한 줄 요약'</strong> 칸이 열립니다. 오늘 배운 걸 한 문장으로 적어 보세요 —
설명할 수 있어야 진짜 이해입니다. 그리고 <strong>복습 확인 리포트</strong>를 만들어 복사한 뒤 멘토나 교육 담당자에게 공유하면 끝!</p></section>

<section class='work-example'><small>모드 안내</small><h3>샘플 데모 vs AI 생성</h3>
<p><strong>샘플 데모</strong>: 기본 예제 전용, 미리 준비된 고정 결과, 무료.
<strong>AI 생성</strong>: 어떤 자료든 실시간 생성 — 자료가 외부 AI(OpenAI)로 전송되므로 동의가 필요하고 비용이 발생합니다.
이 공개 데모 서버는 비용 문제로 AI 생성이 잠겨 있습니다.</p></section>

<h3>자주 묻는 질문</h3>
<details><summary>왜 "답변 유보"가 떠요? 고장인가요?</summary>
<p>고장이 아니라 설계입니다. 이 도구는 오픈북 시험처럼 <strong>자료 안에서만</strong> 답을 찾습니다.
자료에 근거가 없으면 그럴듯하게 지어내는 대신 "모른다"고 말해요 — AI의 환각(그럴듯한 거짓말)을 막는 안전장치입니다.</p></details>
<details><summary>내가 붙여넣은 자료는 어디로 가나요?</summary>
<p>샘플 데모 모드에서는 어디로도 전송되지 않습니다. AI 생성 모드에서만, 동의 체크 후 OpenAI API로 전송됩니다.
서버에 저장하지 않습니다. 회사 기밀·개인정보는 어떤 모드에서도 넣지 마세요.</p></details>
<details><summary>점수나 리포트가 저장되나요?</summary>
<p>아니요. 모든 결과는 화면에만 있고 새로고침하면 사라집니다. 남기고 싶으면 복습 확인 리포트를 복사해 두세요.</p></details>
<details><summary>문제가 이상해요 (정답이 두 개 같아요)</summary>
<p>AI가 만든 문제는 완벽하지 않습니다. 복습 확인 리포트의 <strong>'검수 요청'</strong> 칸에 문항 번호와 이유를 적어
담당자·멘토에게 함께 보내 주세요. 그게 이 도구를 함께 좋게 만드는 방법입니다.</p></details>
<details><summary>이 서비스는 SK AX 공식인가요?</summary>
<p>아닙니다. SKALA 교육생이 학습 목적으로 만든 <strong>교육용 가상 데모 버전</strong>이며, 로고·상표는 교육 목적 표시로만 사용했습니다.</p></details>
</div>
"""

INITIAL_LESSON_HTML = "<p>아직 만든 복습 자료가 없어요. 왼쪽 아래의 <strong>복습 자료 만들기</strong> 버튼을 누르면 개념 설명과 문제가 여기에 채워집니다.</p>"

def build_app():
    examples = {case["id"]: case for case in load_examples()}
    live_enabled = os.getenv("AX_LIVE_ENABLED", "0") == "1"
    with gr.Blocks(title="AX 첫걸음 | 신입사원 교육 복습") as demo:
        gr.HTML('<div id="topbar">' + logo_html() + '<span class="wordmark">AX <b>첫걸음</b></span><span class="tag">SKALA 교육생 제작 · 교육용 가상 데모</span></div>'
                '<header id="hero"><div class="hero-copy"><span class="pill">SK AX 신입사원 온보딩 리허설</span>'
                '<h1>오늘 배운 게,<br>진짜 내 일이 되도록.<small>소프트랜딩 교육 복습 대시보드</small></h1>'
                '<p>입문교육에서 받은 자료를 붙여 넣으면 — 쉬운 설명, 직무 연결, 근거 있는 복습 문제까지. 적극적으로 배우고, 질문하고, 확인하세요. 본 화면은 SKALA 교육생이 학습 목적으로 만든 교육용 가상 데모 버전이며, SK AX의 공식 서비스·내부 교육자료가 아닙니다.</p><div class="hero-values"><span><b>패기</b> 자발적·의욕적 도전</span><span><b>SUPEX</b> 최고 수준을 향해</span><span><b>VWBE</b> 스스로 두뇌 풀가동</span></div><a class="hero-ask" href="javascript:void(0)" role="button"><span class="ha-icon">🔎</span><span class="ha-text">이 자료에게 ‘환각이 뭐예요?’라고 물어보기</span><span class="ha-key">↵</span></a></div>'
                '<div class="hero-stats"><div class="stat"><em>4 직군</em><span>개발·클라우드운영·데이터AI·PM컨설팅 학습 관점</span></div>'
                '<div class="stat"><em>3 단계</em><span>입문 → 기초 → 실무 연결, 내 수준에 맞춰</span></div>'
                '<div class="stat"><em>근거 ON</em><span>근거 인용 없는 설명·정답은 화면에 오지 못해요</span></div></div>'
                '<div class="runway"><i></i></div></header>')
        gr.HTML(STORY_HTML)
        gr.HTML(SCENARIOS_HTML)
        gr.HTML('<nav class="journey" aria-label="학습 순서">'
                '<div class="j-step active"><em>STEP 01</em><span>소프트랜딩 · 오늘의 자료</span></div><i class="j-link" aria-hidden="true"></i>'
                '<div class="j-step"><em>STEP 02</em><span>직무에 연결해 이해</span></div><i class="j-link" aria-hidden="true"></i>'
                '<div class="j-step"><em>STEP 03</em><span>복습 문제로 확인</span></div></nav>')
        state = gr.State(None)
        with gr.Tabs():
            with gr.Tab('📚 오늘의 복습'):
                with gr.Row():
                    with gr.Column(scale=5):
                        gr.Markdown("## STEP 01 · 오늘의 교육자료\n입문교육에서 받은 자료를 붙여 넣는 상황을 가정합니다. 공개·가상 자료만 사용해 주세요 — AI 생성 모드는 입력 자료를 외부 API로 전송합니다.")
                        source = gr.Textbox(label="오늘의 교육자료", value=SAMPLE, lines=14, max_length=12000)
                        example = gr.Dropdown(choices=[("API·LLM 기본 · 무료 데모", "default")] + [(f"{c['title']} · 가상 자료", key) for key, c in examples.items()], value="default", label="연습할 교육 주제")
                        sample = gr.Button("선택한 예제 불러오기")
                        example_note = gr.Markdown("기본 예제 · 직접 작성한 가상 교육자료(synthetic). 실제 사내 교육자료가 아닙니다.")
                        role = gr.Dropdown(choices=list(ROLE_GUIDES), value="공통", label="학습용 가상 직군")
                        role_note = gr.Markdown(ROLE_GUIDES["공통"])
                        level = gr.Radio(LEVEL_CHOICES, value="비전공자", label="나의 학습 단계")
                        ai_label = "AI 생성" if live_enabled else "AI 생성 · 이 서버에선 잠김"
                        mode = gr.Radio([("샘플 데모", "샘플 데모"), (ai_label, "AI 생성")], value="샘플 데모", label="실행 모드")
                        gr.Markdown("샘플 데모는 기본 자료의 고정 결과이며 직군 맞춤을 제공하지 않습니다. 다른 주제·직군은 AI 생성으로 확인하세요. AI 생성은 자료당 모델을 2회 호출하며 비용이 발생할 수 있습니다.")
                        consent = gr.Checkbox(label="외부 전송이 가능한 자료이며 AI API 전송에 동의합니다.", value=False)
                        submit = gr.Button("복습 자료 만들기", variant="primary")
                        status = gr.Textbox(label="진행 안내", interactive=False)
                    with gr.Column(scale=6):
                        gr.Markdown("## STEP 02·03 · 이해하고, 확인하기")
                        lesson = gr.HTML(INITIAL_LESSON_HTML)
                        gr.Markdown("### 복습 문제\n세 문제를 모두 선택하면 정답과 근거를 확인할 수 있습니다.")
                        radios = [gr.Radio(choices=[], label=f"문제 {i+1}", visible=False) for i in range(3)]
                        grade_button = gr.Button("정답과 해설 확인", visible=False)
                        feedback = gr.HTML()
                        summary_box = gr.Textbox(label="내 말로 한 줄 요약", max_length=200, visible=False,
                                                 placeholder="오늘 배운 걸 한 문장으로 — 설명할 수 있어야 진짜 이해입니다")
                        report_button = gr.Button("복습 확인 리포트 만들기", visible=False)
                        report_output = gr.Textbox(label="복사해서 멘토·교육 담당자에게 공유하세요", lines=13,
                                                   visible=False, buttons=["copy"], interactive=False)
                        gr.Markdown(elem_id="ask-section", value="### 자료에 질문하기\n답은 입력 자료 안에서만 찾습니다. 근거가 없으면 지어내지 않고 유보합니다. 샘플 데모는 예시 질문 2개만 답하며, 자유 질문은 AI 생성 모드(외부 전송 동의 필요, 질문당 모델 1회 호출)에서 사용하세요.")
                        question = gr.Textbox(label="질문", max_length=300, placeholder="예: 환각은 무엇인가요?")
                        with gr.Row():
                            example_answerable = gr.Button("예시: 답할 수 있는 질문", size="sm")
                            example_unanswerable = gr.Button("예시: 답할 수 없는 질문", size="sm")
                        ask_button = gr.Button("자료에서 답 찾기")
                        answer_html = gr.HTML()
            with gr.Tab('🧭 처음이라면 · 사용법'):
                gr.HTML(TUTORIAL_HTML)
        gr.Markdown("본 페이지는 SKALA 교육생이 제작한 **교육용 가상 데모 버전**으로, SK AX의 공식 서비스가 아닙니다. 로고·상표는 SK㈜ AX의 자산이며 교육 목적 표시로만 사용했습니다. 직군은 학습용 가상 분류이며 실제 조직·부서·내규를 나타내지 않습니다. 원문 인용의 존재를 검사하지만 설명과 정답의 의미적 정확성까지 보장하지는 않습니다.")
        outputs = [state, lesson, status, *radios, feedback, grade_button]
        controls = [source, level, mode, consent, role, example, sample, submit, grade_button, question, example_answerable, example_unanswerable, ask_button]
        generation = submit.click(lambda: [gr.update(interactive=False) for _ in controls], outputs=controls, queue=False, api_name=False)
        generation = generation.then(run, [source, level, mode, consent, role], outputs, concurrency_limit=1, api_name=False)
        generation.then(lambda: [gr.update(interactive=True) for _ in controls], outputs=controls, queue=False, api_name=False)
        grade_button.click(check, [state, *radios], [feedback, summary_box, report_button, report_output, *radios], api_name=False)
        report_button.click(make_report, [state, summary_box, *radios], report_output, api_name=False)
        ask_event = ask_button.click(lambda: [gr.update(interactive=False) for _ in controls], outputs=controls, queue=False, api_name=False)
        ask_event = ask_event.then(ask_run, [source, question, level, mode, consent, role], answer_html, concurrency_limit=1, api_name=False)
        ask_event.then(lambda: [gr.update(interactive=True) for _ in controls], outputs=controls, queue=False, api_name=False)
        question.change(lambda: "", outputs=answer_html, queue=False, api_name=False)
        example_answerable.click(lambda: DEMO_ANSWERABLE_QUESTION, outputs=question, queue=False, api_name=False)
        example_unanswerable.click(lambda: DEMO_UNANSWERABLE_QUESTION, outputs=question, queue=False, api_name=False)
        generation.then(lambda: ("", gr.update(value="", visible=False), gr.update(visible=False), gr.update(value="", visible=False)),
                        outputs=[answer_html, summary_box, report_button, report_output], queue=False, api_name=False)
        def reset(previous):
            # 생성 이력이 없으면(처음 예제를 불러오는 중이면) '지웠습니다' 경고 대신 초기 안내를 유지한다
            if previous is None:
                lesson_html, notice = INITIAL_LESSON_HTML, ""
            else:
                notice = "자료나 설정이 바뀌어 이전 결과를 지웠습니다. '복습 자료 만들기'를 다시 눌러 주세요."
                lesson_html = f"<p>{notice}</p>"
            return (None, lesson_html, notice,
                    *[gr.update(value=None, choices=[], visible=False) for _ in range(3)],
                    "", gr.update(visible=False), "", "",
                    gr.update(value="", visible=False), gr.update(visible=False), gr.update(value="", visible=False))
        for component in [source, level, mode, role]:
            component.change(reset, inputs=state, outputs=outputs + [answer_html, question, summary_box, report_button, report_output], queue=False, api_name=False)
        role.change(lambda value: ROLE_GUIDES[value], inputs=role, outputs=role_note, queue=False, api_name=False)
        def select_example(key):
            if key == "default":
                return SAMPLE, "샘플 데모", False, "기본 예제 · 직접 작성한 가상 교육자료(synthetic). 실제 사내 교육자료가 아닙니다.", "공통", "비전공자"
            case = examples[key]
            note = (f"{safe(case['title'])} · 가상 교육자료(synthetic). 동의 후 ‘복습 자료 만들기’를 누르면 API가 호출됩니다."
                    if live_enabled else
                    f"{safe(case['title'])} · 가상 교육자료(synthetic). 이 공개 데모 서버는 AI 생성이 잠겨 있어 실행은 로컬에서만 가능해요 — 자료 내용은 자유롭게 살펴보세요.")
            return case["source"], "AI 생성", False, note, case.get("role", "공통"), case.get("level", "비전공자")
        sample.click(select_example, inputs=example, outputs=[source, mode, consent, example_note, role, level], queue=False, api_name=False)
        sample.click(lambda value: gr.update(value=value), inputs=example, outputs=example, queue=False, api_name=False)
    return demo

if __name__ == "__main__":
    build_app().queue(default_concurrency_limit=1, max_size=16).launch(**server_settings(), share=False, css=CSS, js=FORCE_LIGHT_JS, theme=gr.themes.Soft(primary_hue="red", neutral_hue="stone", font=["Arial", "sans-serif"]))
