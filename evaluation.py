"""Offline fixture checks by default; paid model evaluation requires --live."""
import argparse
import os
from collections import Counter
import json
from pathlib import Path
import time

from core import Answer, Lesson, Quiz, ask, generate

CASES_PATH = Path(__file__).parent / 'data' / 'evaluation_cases.json'


def load_cases(path=CASES_PATH):
    cases = json.loads(Path(path).read_text(encoding='utf-8'))
    ids = set()
    for case in cases:
        if case['id'] in ids or case['source_type'] != 'synthetic':
            raise ValueError('Cases must have unique IDs and explicit synthetic provenance')
        ids.add(case['id'])
        if len(case['source']) < 80 or len(case['required_concepts']) < 3:
            raise ValueError('Insufficient source or concepts')
        if any(not e.strip() or e not in case['source'] for e in case['evidence']):
            raise ValueError('Golden evidence must occur in source')
        if len(set(case['evidence'])) != len(case['evidence']):
            raise ValueError('Golden evidence must not contain duplicates')
    return cases


def fixture_result(case):
    """Deliberately extractive fixture; NOT a simulated successful model output."""
    concepts = [dict(term=t, explanation=e, evidence=e)
                for t, e in zip(case['required_concepts'], case['evidence'])]
    questions = []
    for i, c in enumerate(concepts):
        options = ['자료에 없는 설명 A', '자료에 없는 설명 B', '자료에 없는 설명 C']
        options.insert(i % 4, c['evidence'])
        questions.append(dict(question=c['term'] + '에 대한 자료의 설명은?', options=options,
                              answer=i % 4, explanation=c['evidence'], evidence=c['evidence']))
    return dict(lesson=dict(title=case['id'], summary=case['source'], concepts=concepts,
                           analogy='가상 테스트 fixture입니다.', limitation=case['expected_abstention']),
                quiz=dict(questions=questions))


def measure(source, result):
    """Mechanical signals only: no metric here proves semantic correctness."""
    try:
        lesson = Lesson.model_validate(result['lesson'])
        quiz = Quiz.model_validate(result['quiz'])
    except (ValueError, TypeError, KeyError):
        return {'schema_valid': False, 'semantic_accuracy': None}
    evidence = [x.evidence for x in [*lesson.concepts, *quiz.questions]]
    texts = [lesson.summary, *[c.explanation for c in lesson.concepts]]
    # Exact whole-field containment: intentionally conservative, not plagiarism detection.
    copied = sum(len(t) for t in texts if t.strip() and t in source)
    total = sum(len(t) for t in texts)
    normalized = [' '.join(q.question.split()).casefold() for q in quiz.questions]
    counts = Counter(q.answer for q in quiz.questions)
    return dict(schema_valid=True,
                evidence_presence_rate=sum(bool(e.strip()) and e in source for e in evidence) / len(evidence),
                exact_copy_character_ratio=copied / total if total else 0,
                duplicate_question_rate=(len(normalized) - len(set(normalized))) / len(normalized),
                answer_position_counts={str(i): counts[i] for i in range(4)},
                max_answer_position_share=max(counts.values()) / len(quiz.questions),
                semantic_accuracy=None)


def run(cases, live=False):
    rows = []
    for case in cases:
        started = time.monotonic()
        try:
            if live:
                import inspect
                kwargs = dict(level=case['level'], mode='AI 생성', consent=True)
                if 'role' in inspect.signature(generate).parameters:
                    kwargs['role'] = case['role']
                result = generate(case['source'], **kwargs)
            else:
                result = fixture_result(case)
            rows.append(dict(id=case['id'], role=case['role'], metrics=measure(case['source'], result),
                             elapsed_seconds=round(time.monotonic()-started, 3), result=result))
        except Exception as error:
            # Never print arbitrary SDK exception bodies; they may contain submitted data.
            rows.append(dict(id=case['id'], error_type=type(error).__name__,
                             elapsed_seconds=round(time.monotonic()-started, 3)))
    counts = Counter()
    for row in rows:
        counts.update(row.get('metrics', {}).get('answer_position_counts', {}))
    succeeded = sum(1 for r in rows if r.get('metrics', {}).get('schema_valid'))
    return dict(mode='live_model' if live else 'offline_fixture',
                live_model_exercised=live, semantic_accuracy=None,
                cases_attempted=len(rows), cases_succeeded=succeeded,
                cases_errored=sum(1 for r in rows if 'error_type' in r),
                aggregate_answer_position_counts=dict(counts),
                interpretation='Mechanical checks only. Human semantic review required.', cases=rows)


def fixture_answer(case, probe):
    """Deliberately correct-behavior fixture; NOT simulated model quality."""
    if probe == 'unanswerable':
        return dict(answerable=False, answer=case['expected_abstention'], evidence='')
    return dict(answerable=True, answer=case['evidence'][0], evidence=case['evidence'][0])


def measure_answer(source, probe, result):
    """Mechanical refusal/grounding checks only; semantic correctness needs human review."""
    try:
        answer = Answer.model_validate(result)
    except (ValueError, TypeError, KeyError):
        return {'schema_valid': False}
    grounded = bool(answer.evidence.strip()) and answer.evidence in source
    if probe == 'unanswerable':
        correct = not answer.answerable and not answer.evidence.strip()
    else:
        correct = answer.answerable and grounded
    return dict(schema_valid=True, answerable=answer.answerable, grounded=grounded, correct_behavior=correct)


def run_ask(cases, live=False):
    rows = []
    for case in cases:
        probes = [('answerable', case['required_concepts'][0] + '은(는) 자료에서 어떻게 설명되나요?'),
                  ('unanswerable', case['unanswerable_question'])]
        for probe, question in probes:
            started = time.monotonic()
            try:
                if live:
                    result = ask(case['source'], question, level=case['level'],
                                 mode='AI 생성', consent=True, role=case['role'])
                else:
                    result = fixture_answer(case, probe)
                rows.append(dict(id=case['id'], probe=probe,
                                 metrics=measure_answer(case['source'], probe, result),
                                 elapsed_seconds=round(time.monotonic()-started, 3), result=result))
            except Exception as error:
                # Never print arbitrary SDK exception bodies; they may contain submitted data.
                rows.append(dict(id=case['id'], probe=probe, error_type=type(error).__name__,
                                 elapsed_seconds=round(time.monotonic()-started, 3)))
    def rate(name):
        # 분모는 schema_valid 프로브만 — 오류·형식 실패 행은 별도 카운트로 노출해 생존자 편향을 숨기지 않는다
        scored = [r for r in rows if r.get('probe') == name and r.get('metrics', {}).get('schema_valid')]
        return round(sum(r['metrics']['correct_behavior'] for r in scored) / len(scored), 3) if scored else None
    return dict(mode='live_model' if live else 'offline_fixture', live_model_exercised=live,
                probe_type='question_answering',
                probes_attempted=len(rows),
                probes_scored=sum(1 for r in rows if r.get('metrics', {}).get('schema_valid')),
                probes_errored=sum(1 for r in rows if 'error_type' in r),
                abstention_rate_on_unanswerable=rate('unanswerable'),
                grounded_answer_rate_on_answerable=rate('answerable'),
                semantic_accuracy=None,
                interpretation='Mechanical refusal/grounding checks only. Whether answers are true needs human review.',
                cases=rows)


def select_cases(cases, case_ids=None, max_cases=4, live=False):
    if not 1 <= max_cases <= 12:
        raise ValueError('--max-cases must be 1..12')
    if case_ids is not None:
        by_id = {c['id']: c for c in cases}
        if not case_ids or len(set(case_ids)) != len(case_ids):
            raise ValueError('--case-ids must contain unique IDs')
        if any(case_id not in by_id for case_id in case_ids):
            raise ValueError('--case-ids contains an unknown case ID')
        if len(case_ids) > max_cases:
            raise ValueError('Selected IDs exceed --max-cases; increase the explicit cap')
        return [by_id[case_id] for case_id in case_ids]
    if live:
        # Interleave roles so the default four cover all four professions.
        indexed = []
        counts = Counter()
        for case in cases:
            indexed.append((counts[case['role']], case['role'], case))
            counts[case['role']] += 1
        return [row[2] for row in sorted(indexed, key=lambda row: row[:2])][:max_cases]
    return cases


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--live', action='store_true', help='Send synthetic cases to paid OpenAI API')
    parser.add_argument('--max-cases', type=int, default=4, help='Live case cap: 1 to 12; default 4')
    parser.add_argument('--case-ids', nargs='+', help='Explicit case IDs, in evaluation order; must fit max-cases')
    parser.add_argument('--cases-file', type=Path, default=CASES_PATH,
                        help='Case dataset path; e.g. data/holdout_cases.json. Never mix dev and holdout in one file')
    parser.add_argument('--ask', action='store_true',
                        help='Probe question answering: one answerable and one unanswerable question per case')
    parser.add_argument('--output', type=Path)
    args = parser.parse_args()
    if not 1 <= args.max_cases <= 12:
        parser.error('--max-cases must be 1..12')
    try:
        cases = select_cases(load_cases(args.cases_file), args.case_ids, args.max_cases, args.live)
    except ValueError as error:
        parser.error(str(error))
    if args.live:
        expected = len(cases) * (2 if args.ask else 1)
        try:
            limit = int(os.getenv('AX_MAX_LIVE_RUNS', '20'))
        except ValueError:
            limit = 20
        if expected > limit:
            parser.error(f'live 예약 예상 {expected}회가 AX_MAX_LIVE_RUNS({limit})를 초과합니다. '
                         f'--max-cases를 줄이거나 AX_MAX_LIVE_RUNS를 올려서 실행하세요.')
        from dotenv import load_dotenv
        load_dotenv(Path(__file__).parent / '.env')
        load_dotenv(Path(__file__).parent.parent / '.env')
    report = run_ask(cases, live=args.live) if args.ask else run(cases, live=args.live)
    report['cases_file'] = str(args.cases_file)
    text = json.dumps(report, ensure_ascii=False, indent=2)
    if args.output:
        args.output.parent.mkdir(parents=True, exist_ok=True)
        args.output.write_text(text + '\n', encoding='utf-8')
    else:
        print(text)
    return int(any('error_type' in row or not row.get('metrics', {}).get('schema_valid') for row in report['cases']))


if __name__ == '__main__':
    raise SystemExit(main())
