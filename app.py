import html
import os
from pathlib import Path

import gradio as gr
from dotenv import load_dotenv

from core import DEMO_ANSWERABLE_QUESTION, DEMO_UNANSWERABLE_QUESTION, SAMPLE, ask, generate, grade
from profiles import LEVEL_CHOICES, ROLE_GUIDES, load_examples

ROOT = Path(__file__).resolve().parent
load_dotenv(ROOT / ".env")
load_dotenv(ROOT.parent / ".env")

CSS = """
.gradio-container {max-width:1180px!important;background:#f4f7fb;color:#172b45;font-family:'Apple SD Gothic Neo','Malgun Gothic',sans-serif;}
#masthead {background:#172b45;color:white;padding:28px 32px;border-radius:16px;border-left:8px solid #e84663;}
#masthead h1 {color:white;font-family:'Arial Rounded MT Bold','Apple SD Gothic Neo',sans-serif;font-size:36px;letter-spacing:-1.5px;}
#masthead p {color:#e1eaf6;}
.learning-path {display:flex;gap:12px;align-items:center;padding:18px 8px;color:#172b45;font-size:14px;flex-wrap:wrap;}
.learning-path strong {background:#fff;padding:10px 14px;border-bottom:3px solid #e84663;}
.concept {padding:16px 20px;margin:14px 0;background:#fff;border-left:4px solid #c4d1e3;border-radius:0 12px 12px 0;}
.work-example {padding:16px 20px;background:#fbe8ed;border-radius:12px;color:#172b45;}
.source-note {color:#52647a;font-size:13px;}
.concept blockquote {border-left:2px solid #e84663;padding-left:14px;}
.score-track {height:12px;border-radius:8px;background:#dbe3ee;overflow:hidden;margin:12px 0 20px;}
.score-fill {height:100%;background:#276957;}
.answer-badge {display:inline-block;padding:4px 10px;border-radius:6px;font-size:13px;font-weight:700;background:#e6f2ec;color:#185641;}
.answer-badge.review {background:#fbe8ed;color:#922b43;}
.prose {line-height:1.8;}
ul.options, .options, [role="listbox"] {background:#ffffff!important;border:1px solid #c4d1e3!important;box-shadow:0 10px 28px rgba(23,43,69,.18)!important;}
ul.options li, [role="option"] {background:#ffffff;}
ul.options li:hover, [role="option"]:hover {background:#f4f7fb;}
button:focus-visible {outline:3px solid #265fc4!important;outline-offset:3px;}
@media(prefers-reduced-motion:reduce){*{animation:none!important;transition:none!important;}}
@media(max-width:640px){#masthead{padding:20px;}#masthead h1{font-size:28px;}}
"""

def safe(value):
    return html.escape(str(value))

def server_settings():
    host = os.getenv("HOST", "127.0.0.1")
    username, password = os.getenv("AX_APP_USER"), os.getenv("AX_APP_PASSWORD")
    if bool(username) != bool(password):
        raise ValueError("AX_APP_USER와 AX_APP_PASSWORD를 함께 설정해 주세요.")
    if host not in ("127.0.0.1", "localhost", "::1") and os.getenv("OPENAI_API_KEY") and os.getenv("AX_LIVE_ENABLED", "1") != "0" and not username:
        raise ValueError("외부 접속에서 AI 생성을 사용하려면 AX_APP_USER와 AX_APP_PASSWORD를 설정해 주세요.")
    return {"server_name": host, "server_port": int(os.getenv("PORT", "7860")), "auth": (username, password) if username else None}

def render_lesson(result):
    lesson = result["lesson"]
    blocks = [f"<small>{safe(result['mode'])} · {safe(result['level'])} · {safe(result.get('role', '공통'))}</small>", f"<h2>{safe(lesson['title'])}</h2>", f"<p>{safe(lesson['summary'])}</p>"]
    for c in lesson["concepts"]:
        blocks.append(f"<section class='concept'><h3>{safe(c['term'])}</h3><p>{safe(c['explanation'])}</p><details><summary>교육자료에서 근거 확인</summary><blockquote>{safe(c['evidence'])}</blockquote></details></section>")
    blocks.append(f"<section class='work-example'><small>직무에 연결하기 · 가상 사례</small><h3>업무에서는 어떻게 쓰일까요?</h3><p>{safe(lesson['analogy'])}</p></section><h3>이 자료로 알 수 없는 것</h3><p>{safe(lesson['limitation'])}</p>")
    return "".join(blocks)

def run(source, level, mode, consent, role="공통"):
    try:
        result = generate(source, level, mode, consent, role=role)
        updates = [gr.update(label=q["question"], choices=[(o, i) for i, o in enumerate(q["options"])], value=None, visible=True) for q in result["quiz"]["questions"]]
        return result, render_lesson(result), "복습 자료를 준비했습니다. 문제를 풀고 이해도를 확인해 보세요.", *updates, "", gr.update(visible=True)
    except Exception as exc:
        message = str(exc) if isinstance(exc, ValueError) else "AI 요청에 실패했습니다. 키·네트워크·모델 접근 권한을 확인한 뒤 다시 시도해 주세요."
        return None, f"<p>{safe(message)}</p>", message, *[gr.update(value=None, choices=[], visible=False) for _ in range(3)], "", gr.update(visible=False)

def check(result, *answers):
    try:
        score = grade(result, answers)
    except ValueError as exc:
        return f"<p>{safe(exc)}</p>"
    percentage = round(100 * score['correct'] / score['total']) if score['total'] else 0
    blocks = [f"<h2>{score['correct']} / {score['total']} 정답</h2><div class='score-track' role='progressbar' aria-label='복습 정답률' aria-valuemin='0' aria-valuemax='100' aria-valuenow='{percentage}'><div class='score-fill' style='width:{percentage}%'></div></div>"]
    for i, (q, correct) in enumerate(zip(result["quiz"]["questions"], score["checks"]), 1):
        badge = "정답" if correct else "복습 필요"
        badge_class = "answer-badge" if correct else "answer-badge review"
        blocks.append(f"<section class='concept'><span class='{badge_class}'>{badge}</span><h3>{i}. {safe(q['question'])}</h3><p>정답: {safe(q['options'][q['answer']])}</p><p>{safe(q['explanation'])}</p><details><summary>정답의 원문 근거</summary><blockquote>{safe(q['evidence'])}</blockquote></details></section>")
    return "".join(blocks)

def render_answer(result):
    if result["answerable"]:
        badge = "<span class='answer-badge'>자료 근거 답변</span>"
        body = f"<p>{safe(result['answer'])}</p><details><summary>원문 근거</summary><blockquote>{safe(result['evidence'])}</blockquote></details>"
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

def build_app():
    examples = {case["id"]: case for case in load_examples()}
    with gr.Blocks(title="AX 첫걸음 | 신입사원 교육 복습") as demo:
        gr.HTML('<header id="masthead"><small>NEW JOINER LEARNING LAB · 가상 도입 시제품</small><h1>오늘의 배움, 내 말로 이해하기.</h1><p>AX 첫걸음 — SK AX 신입사원 교육을 가정한 개인 학습 프로젝트</p></header>')
        gr.HTML('<nav class="learning-path" aria-label="학습 순서"><strong>01 자료 선택</strong><span aria-hidden="true">→</span><strong>02 개념과 업무 연결</strong><span aria-hidden="true">→</span><strong>03 문제로 확인</strong></nav>')
        state = gr.State(None)
        with gr.Row():
            with gr.Column(scale=5):
                gr.Markdown("## 1. 교육자료 준비\n공개·가상 자료를 사용해 주세요. AI 생성 모드는 입력 자료를 외부 API로 전송합니다.")
                source = gr.Textbox(label="오늘의 교육자료", value=SAMPLE, lines=14, max_length=12000)
                example = gr.Dropdown(choices=[("API·LLM 기본 · 무료 데모", "default")] + [(f"{c['title']} · 가상 자료", key) for key, c in examples.items()], value="default", label="연습할 교육 주제")
                sample = gr.Button("선택한 예제 불러오기")
                example_note = gr.Markdown("기본 예제 · 직접 작성한 가상 교육자료(synthetic). 실제 사내 교육자료가 아닙니다.")
                role = gr.Dropdown(choices=list(ROLE_GUIDES), value="공통", label="학습용 가상 직군")
                role_note = gr.Markdown(ROLE_GUIDES["공통"])
                level = gr.Radio(LEVEL_CHOICES, value="비전공자", label="나의 학습 단계")
                mode = gr.Radio(["샘플 데모", "AI 생성"], value="샘플 데모", label="실행 모드")
                gr.Markdown("샘플 데모는 기본 자료의 고정 결과이며 직군 맞춤을 제공하지 않습니다. 다른 주제·직군은 AI 생성으로 확인하세요. AI 생성은 자료당 모델을 2회 호출하며 비용이 발생할 수 있습니다.")
                consent = gr.Checkbox(label="외부 전송이 가능한 자료이며 AI API 전송에 동의합니다.", value=False)
                submit = gr.Button("복습 자료 만들기", variant="primary")
                status = gr.Textbox(label="진행 안내", interactive=False)
            with gr.Column(scale=6):
                gr.Markdown("## 2. 이해하고 확인하기")
                lesson = gr.HTML("<p>아직 만든 복습 자료가 없어요. 왼쪽 아래의 <strong>복습 자료 만들기</strong> 버튼을 누르면 개념 설명과 문제가 여기에 채워집니다.</p>")
                gr.Markdown("### 복습 문제\n세 문제를 모두 선택하면 정답과 근거를 확인할 수 있습니다.")
                radios = [gr.Radio(choices=[], label=f"문제 {i+1}", visible=False) for i in range(3)]
                grade_button = gr.Button("정답과 해설 확인", visible=False)
                feedback = gr.HTML()
                gr.Markdown("### 자료에 질문하기\n답은 입력 자료 안에서만 찾습니다. 근거가 없으면 지어내지 않고 유보합니다. 샘플 데모는 예시 질문 2개만 답하며, 자유 질문은 AI 생성 모드(외부 전송 동의 필요, 질문당 모델 1회 호출)에서 사용하세요.")
                question = gr.Textbox(label="질문", max_length=300, placeholder="예: 환각은 무엇인가요?")
                with gr.Row():
                    example_answerable = gr.Button("예시: 답할 수 있는 질문", size="sm")
                    example_unanswerable = gr.Button("예시: 답할 수 없는 질문", size="sm")
                ask_button = gr.Button("자료에서 답 찾기")
                answer_html = gr.HTML()
        gr.Markdown("독립 학습 시제품 · SK AX의 공식 서비스가 아닙니다. 직군은 학습용 가상 분류이며 실제 조직·부서·내규를 나타내지 않습니다. 원문 인용의 존재를 검사하지만 설명과 정답의 의미적 정확성까지 보장하지는 않습니다.")
        outputs = [state, lesson, status, *radios, feedback, grade_button]
        controls = [source, level, mode, consent, role, example, sample, submit, grade_button]
        generation = submit.click(lambda: [gr.update(interactive=False) for _ in controls], outputs=controls, queue=False, api_name=False)
        generation = generation.then(run, [source, level, mode, consent, role], outputs, concurrency_limit=1, api_name=False)
        generation.then(lambda: [gr.update(interactive=True) for _ in controls], outputs=controls, queue=False, api_name=False)
        grade_button.click(check, [state, *radios], feedback, api_name=False)
        ask_button.click(ask_run, [source, question, level, mode, consent, role], answer_html, concurrency_limit=1, api_name=False)
        example_answerable.click(lambda: DEMO_ANSWERABLE_QUESTION, outputs=question, queue=False, api_name=False)
        example_unanswerable.click(lambda: DEMO_UNANSWERABLE_QUESTION, outputs=question, queue=False, api_name=False)
        generation.then(lambda: "", outputs=answer_html, queue=False, api_name=False)
        def reset():
            notice = "자료나 설정이 바뀌어 이전 결과를 지웠습니다. \'복습 자료 만들기\'를 다시 눌러 주세요."
            return (None, f"<p>{notice}</p>", notice,
                    *[gr.update(value=None, choices=[], visible=False) for _ in range(3)],
                    "", gr.update(visible=False), "", "")
        for component in [source, level, mode, role]:
            component.change(reset, outputs=outputs + [answer_html, question], queue=False, api_name=False)
        role.change(lambda value: ROLE_GUIDES[value], inputs=role, outputs=role_note, queue=False, api_name=False)
        def select_example(key):
            if key == "default":
                return SAMPLE, "샘플 데모", False, "기본 예제 · 직접 작성한 가상 교육자료(synthetic). 실제 사내 교육자료가 아닙니다.", "공통", "비전공자"
            case = examples[key]
            return case["source"], "AI 생성", False, f"{safe(case['title'])} · 가상 교육자료(synthetic). 동의 후 ‘복습 자료 만들기’를 누르면 API가 호출됩니다.", case.get("role", "공통"), case.get("level", "비전공자")
        sample.click(select_example, inputs=example, outputs=[source, mode, consent, example_note, role, level], queue=False, api_name=False)
        sample.click(lambda value: gr.update(value=value), inputs=example, outputs=example, queue=False, api_name=False)
    return demo

if __name__ == "__main__":
    build_app().queue(default_concurrency_limit=1, max_size=16).launch(**server_settings(), share=False, css=CSS, theme=gr.themes.Soft(primary_hue="rose", neutral_hue="slate", font=["Arial", "sans-serif"]))
