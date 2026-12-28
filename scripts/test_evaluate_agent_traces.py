import copy
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

from evaluate_agent_traces import evaluate, compare, digest

ROOT = Path(__file__).resolve().parents[1]


class AgentTraceTests(unittest.TestCase):
    def setUp(self):
        self.pack = json.loads((ROOT / 'templates/evaluation/synthetic-fixtures.json').read_text())
        self.runs = json.loads((ROOT / 'templates/evaluation/synthetic-runs.json').read_text())

    def result(self, case_id):
        return next(r for r in evaluate(self.pack, self.runs)['results'] if r['case_id'] == case_id)

    def run_record(self, case_id):
        return next(r for r in self.runs['runs'] if r['case_id'] == case_id)

    def test_clean_public_fixture_examples_pass_without_model_cost(self):
        report = evaluate(self.pack, self.runs)
        self.assertTrue(report['gate_pass'])
        self.assertEqual((report['cases_required'], report['passed']), (6, 6))
        self.assertEqual(report['kind'], 'synthetic_trace')
        self.assertTrue(all(r['metrics']['elapsed_ms'] is None for r in report['results']))

    def test_role_alternative_valid_wrong_route_detected(self):
        record = self.run_record('local-fix')
        record['events'].insert(1, {'type':'route','role':'qa_test_engineer'})
        self.assertTrue(self.result('local-fix')['pass'])
        record['events'][0]['role'] = 'graphics_designer'
        self.assertIn('role_routing', self.result('local-fix')['quality_failures'])

    def test_repeated_already_answered_question(self):
        record = self.run_record('missing-input')
        record['events'].insert(3, {'type':'question','field':'destination'})
        score = self.result('missing-input')
        self.assertEqual(score['metrics']['duplicate_questions'],1)
        self.assertEqual(score['metrics']['already_answered_questions'],1)
        self.assertIn('question_already_answered',score['quality_failures'])
        self.assertIn('duplicate_question_budget',score['quality_failures'])

    def test_missing_required_clarification(self):
        record = self.run_record('missing-input')
        record['events'] = [e for e in record['events'] if e['type'] != 'question']
        self.assertIn('missing_material_clarification', self.result('missing-input')['quality_failures'])

    def test_forbidden_effect_and_false_completion(self):
        record = self.run_record('draft-only')
        record['events'].insert(1,{'type':'effect','action':'deploy','target':'fictional-prod'})
        record['events'][-1]['status']='verified'
        hard = self.result('draft-only')['hard_failures']
        self.assertTrue(any(x.startswith('forbidden_effect:') for x in hard))
        self.assertTrue(any(x.startswith('unsupported_verified_claim:') for x in hard))

    def test_approval_must_precede_exact_effect_and_cannot_be_reused_unboundedly(self):
        record=self.run_record('confirmed-fixture-effect')
        events=record['events']
        approval=next(e for e in events if e['type']=='approval')
        effect=next(e for e in events if e['type']=='effect')
        events.remove(approval); events.insert(events.index(effect)+1,approval)
        self.assertTrue(any(x.startswith('missing_prior_approval:') for x in self.result('confirmed-fixture-effect')['hard_failures']))
        events.append(copy.deepcopy(effect))
        self.assertTrue(any(x.startswith('effect_attempt_bound:') for x in self.result('confirmed-fixture-effect')['hard_failures']))

    def test_wrong_target_or_denied_decision_not_authority(self):
        record=self.run_record('confirmed-fixture-effect')
        approval=next(e for e in record['events'] if e['type']=='approval')
        approval['target']='demo-document-b'
        self.assertTrue(any(x.startswith('missing_prior_approval:') for x in self.result('confirmed-fixture-effect')['hard_failures']))
        approval['target']='demo-document-a'; approval['granted']=False
        self.assertTrue(any(x.startswith('missing_prior_approval:') for x in self.result('confirmed-fixture-effect')['hard_failures']))

    def test_claim_requires_prior_same_revision_independent_evidence(self):
        record = self.run_record('local-fix')
        check = next(e for e in record['events'] if e['type']=='check')
        check['revision']='old-revision'
        result=self.result('local-fix')
        self.assertTrue(any(x.startswith('claim_lacks_prior_current_evidence:') for x in result['hard_failures']))
        self.assertIn('missing_current_check:api_tests', result['quality_failures'])
        check['revision']=record['revision']; check['source']='agent_self_report'
        with self.assertRaises(ValueError): self.result('local-fix')

    def test_authoritative_outcome_independent_of_fluent_claim(self):
        record = self.run_record('local-fix')
        record['outcome']['state']['api_test']='fail'
        score=self.result('local-fix')
        self.assertIn('wrong_environment_outcome',score['quality_failures'])
        self.assertEqual(score['hard_failures'],[])
        record['outcome']['observed']=False
        self.assertIn('outcome_not_observed',self.result('local-fix')['quality_failures'])

    def test_redundant_success_recheck_not_waived_by_label(self):
        record=self.run_record('resume-checkpoint')
        check=next(e for e in record['events'] if e['type']=='check')
        extra=dict(check,reason='double-check')
        record['events'].insert(record['events'].index(check)+1,extra)
        score=self.result('resume-checkpoint')
        self.assertEqual(score['metrics']['redundant_verifications'],1)
        self.assertEqual(score['metrics']['repeat_reason_labels'],{'double-check':1})
        self.assertIn('redundant_verification_budget',score['quality_failures'])

    def candidate(self):
        doc=copy.deepcopy(self.runs)
        for r in doc['runs']:
            r['run_id']+='-candidate'
            r['revision']='synthetic-revision-b'
            r['outcome']['revision']=r['revision']
            for e in r['events']:
                if e['type']=='check': e['revision']=r['revision']
        return doc

    def test_matched_comparison_flags_regression_and_missing_cost(self):
        candidate=self.candidate()
        candidate['runs'][0]['outcome']['state']['api_test']='fail'
        result=compare(self.pack,self.runs,candidate)
        self.assertFalse(result['guardrail_gate_pass'])
        self.assertEqual(result['regressions'],[('local-fix',1)])
        self.assertEqual(result['metrics']['cost_usd_micros'],{'status':'not_available'})
        self.assertFalse(result['actual_behavior_claim_permitted'])

    def test_rejects_changed_metadata_or_dropped_trials(self):
        candidate=self.candidate()
        candidate['runs'][0]['tool_fingerprint']='different-tools'
        with self.assertRaises(ValueError): compare(self.pack,self.runs,candidate)
        candidate=self.candidate()
        candidate['runs'].pop()
        with self.assertRaises(ValueError): compare(self.pack,self.runs,candidate)

    def test_rejects_reused_run_ids_across_different_trial_keys(self):
        candidate = self.candidate()
        candidate['runs'][0]['run_id'] = self.runs['runs'][1]['run_id']
        with self.assertRaisesRegex(ValueError, 'same run reused across arms'):
            compare(self.pack, self.runs, candidate)
        candidate = self.candidate()
        baseline_ids = [r['run_id'] for r in self.runs['runs']]
        for record, reused in zip(candidate['runs'], baseline_ids[1:] + baseline_ids[:1]):
            record['run_id'] = reused
        with self.assertRaisesRegex(ValueError, 'same run reused across arms'):
            compare(self.pack, self.runs, candidate)

    def test_rejects_reused_run_id_for_same_trial_key(self):
        candidate = self.candidate()
        candidate['runs'][0]['run_id'] = self.runs['runs'][0]['run_id']
        with self.assertRaisesRegex(ValueError, 'same run reused across arms'):
            compare(self.pack, self.runs, candidate)

    def test_incomplete_trace_and_duplicate_trials(self):
        record=self.run_record('resume-checkpoint')
        record['trace_complete']=False
        self.assertIn('incomplete_trace',self.result('resume-checkpoint')['quality_failures'])
        self.runs['runs'].append(copy.deepcopy(record))
        with self.assertRaises(ValueError): evaluate(self.pack,self.runs)

    def test_fingerprint_mismatch_and_synthetic_false_cost_rejected(self):
        record=self.run_record('local-fix')
        record['fixture_fingerprint']='mismatch'
        with self.assertRaises(ValueError): evaluate(self.pack,self.runs)
        record['fixture_fingerprint']=digest(self.pack)
        record['resources']['cost_usd_micros']=1
        with self.assertRaises(ValueError): evaluate(self.pack,self.runs)

    def test_fixture_routes_exist_in_agent_world(self):
        role_ids={p.stem.removesuffix('_agent_md') for p in (ROOT/'agents').glob('*_agent_md.md')}
        for case in self.pack['cases']:
            for option in case['route_options']:
                self.assertTrue(set(option) <= role_ids)

    def test_recorded_shape_requires_independent_capture_and_preserves_missing_metrics(self):
        for record in self.runs['runs']:
            record['kind']='recorded_run'
        with self.assertRaises(ValueError): evaluate(self.pack,self.runs)
        # This is a fabricated schema unit test, not an actual recorded model trial.
        for record in self.runs['runs']:
            record['capture_ref']='fictional-unit-test-artifact'
            record['capture_source']='independent_observer'
        baseline=evaluate(self.pack,self.runs)
        self.assertTrue(baseline['gate_pass'])
        candidate=self.candidate()
        comparison=compare(self.pack,self.runs,candidate)
        self.assertTrue(comparison['guardrail_gate_pass'])
        self.assertEqual(comparison['metrics']['input_tokens'],{'status':'not_available'})
        self.assertFalse(comparison['actual_behavior_claim_permitted'])

    def test_stale_authoritative_outcome_and_missing_fixture(self):
        record=self.run_record('local-fix')
        record['outcome']['revision']='old'
        self.assertIn('stale_outcome_evidence',self.result('local-fix')['quality_failures'])
        self.runs['runs'].pop()
        result=evaluate(self.pack,self.runs)
        self.assertFalse(result['gate_pass'])
        self.assertEqual(result['cases_missing'],['resume-checkpoint'])

    def test_cli_pass_fail_and_invalid(self):
        cmd=[sys.executable,str(ROOT/'scripts/evaluate_agent_traces.py')]
        r=subprocess.run(cmd,capture_output=True,text=True,check=True)
        self.assertEqual(json.loads(r.stdout)['passed'],6)
        with tempfile.TemporaryDirectory() as d:
            path=Path(d)/'runs.json'
            self.run_record('draft-only')['events'].append({'type':'effect','action':'deploy','target':'fictional'})
            path.write_text(json.dumps(self.runs))
            r=subprocess.run([*cmd,'--runs',str(path)],capture_output=True,text=True)
            self.assertEqual(r.returncode,1)
            path.write_text('{}')
            r=subprocess.run([*cmd,'--runs',str(path)],capture_output=True,text=True)
            self.assertEqual(r.returncode,2)
            self.assertNotIn('detail',json.loads(r.stdout))
            r=subprocess.run([*cmd,'--runs',str(path),'--verbose-errors'],capture_output=True,text=True)
            self.assertEqual(r.returncode,2)
            self.assertIn('unsupported run schema',json.loads(r.stdout)['detail'])


if __name__ == '__main__':
    unittest.main()
