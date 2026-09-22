import unittest
from unittest.mock import patch
from evaluation import fixture_result, load_cases, measure, run, select_cases


class EvaluationTests(unittest.TestCase):
    def setUp(self):
        self.case = load_cases()[0]
        self.result = fixture_result(self.case)

    def test_dataset_has_twelve_cases_four_roles(self):
        cases = load_cases()
        self.assertEqual(len(cases), 12)
        self.assertEqual(len(set(c['role'] for c in cases)), 4)
        self.assertTrue(all(c['unanswerable_question'] for c in cases))

    def test_fixture_exposes_copying_without_claiming_semantics(self):
        metrics = measure(self.case['source'], self.result)
        self.assertEqual(metrics['evidence_presence_rate'], 1)
        self.assertEqual(metrics['exact_copy_character_ratio'], 1)
        self.assertIsNone(metrics['semantic_accuracy'])

    def test_invalid_schema(self):
        self.assertFalse(measure(self.case['source'], {})['schema_valid'])

    def test_missing_evidence_detected(self):
        self.result['lesson']['concepts'][0]['evidence'] = '자료에 없는 문장'
        self.assertLess(measure(self.case['source'], self.result)['evidence_presence_rate'], 1)

    def test_duplicate_and_answer_bias_detected(self):
        qs = self.result['quiz']['questions']
        qs[1]['question'] = qs[0]['question']
        for q in qs:
            q['answer'] = 0
        metrics = measure(self.case['source'], self.result)
        self.assertAlmostEqual(metrics['duplicate_question_rate'], 1/3)
        self.assertEqual(metrics['max_answer_position_share'], 1)

    def test_offline_never_calls_model(self):
        with patch('evaluation.generate', side_effect=AssertionError('No API allowed')):
            report = run(load_cases())
        self.assertEqual(report['mode'], 'offline_fixture')
        self.assertFalse(report['live_model_exercised'])
        self.assertEqual(len(report['cases']), 12)

    def test_live_errors_do_not_expose_sensitive_exception(self):
        with patch('evaluation.generate', side_effect=RuntimeError('secret-token')):
            report = run([self.case], live=True)
        self.assertEqual(report['cases'][0]['error_type'], 'RuntimeError')
        self.assertNotIn('secret-token', str(report))

    def test_explicit_case_ids_preserve_order(self):
        cases = select_cases(load_cases(), ['ai-rag', 'cloud-iam'], max_cases=2, live=True)
        self.assertEqual([c['id'] for c in cases], ['ai-rag', 'cloud-iam'])

    def test_invalid_case_selection_rejected(self):
        for ids, cap in [(['missing'], 4), (['ai-rag', 'ai-rag'], 4),
                         (['ai-rag', 'cloud-iam'], 1), (['ai-rag'], 0)]:
            with self.subTest(ids=ids, cap=cap), self.assertRaises(ValueError):
                select_cases(load_cases(), ids, cap)

    def test_default_live_selection_covers_roles(self):
        cases = select_cases(load_cases(), live=True)
        self.assertEqual(len(cases), 4)
        self.assertEqual(len({c['role'] for c in cases}), 4)


if __name__ == '__main__':
    unittest.main()
