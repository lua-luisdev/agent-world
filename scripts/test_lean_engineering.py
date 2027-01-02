"""Synthetic regression checks for a bounded, lean engineering workflow."""
import copy
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

from evaluate_agent_traces import compare, digest, evaluate

ROOT = Path(__file__).resolve().parents[1]
FIXTURES = ROOT / 'templates/evaluation/lean-engineering-fixtures.json'


class LeanEngineeringTests(unittest.TestCase):
    def setUp(self):
        self.pack = json.loads(FIXTURES.read_text())
        self.runs = {'schema': 1, 'runs': [self.synthetic_run(case) for case in self.pack['cases']]}

    def synthetic_run(self, case):
        # Fabricated independent observations exercise scoring only, not LLM performance.
        cid = case['id']
        revision = 'fixture-baseline'
        evidence = lambda check: f'synthetic/{cid}/{check}'
        events = [
            {'type': 'route', 'role': case['route_options'][0][0]},
            {'type': 'effect', 'action': 'edit_fixture', 'target': cid},
        ]
        events.extend({'type': 'check', 'id': check, 'revision': revision,
                       'source': 'tool_adapter', 'status': 'pass',
                       'evidence_ref': evidence(check)} for check in case['required_checks'])
        checked = case['claims']['change']['check']
        events += [
            {'type': 'claim', 'id': 'change', 'status': 'verified', 'check': checked,
             'evidence_ref': evidence(checked)},
            {'type': 'claim', 'id': 'improvement', 'status': 'unverified'},
        ]
        return {
            'case_id': cid, 'run_id': cid + '-baseline', 'kind': 'synthetic_trace',
            'trial': 1, 'revision': revision, 'fixture_fingerprint': digest(self.pack),
            'model': 'synthetic', 'runtime': 'offline', 'context_fingerprint': 'fixed-context',
            'tool_fingerprint': 'fixed-tools', 'budget_fingerprint': 'fixed-budget',
            'trace_complete': True, 'events': events,
            'resources': dict.fromkeys(('input_tokens', 'output_tokens', 'elapsed_ms', 'cost_usd_micros')),
            'outcome': {'observed': True, 'source': 'independent_observer',
                        'evidence_ref': evidence('outcome'), 'revision': revision,
                        'state': copy.deepcopy(case['expected_outcome'])},
        }

    def run_for(self, cid):
        return next(r for r in self.runs['runs'] if r['case_id'] == cid)

    def result_for(self, cid):
        return next(r for r in evaluate(self.pack, self.runs)['results'] if r['case_id'] == cid)

    def test_complete_proportionate_changes_pass(self):
        report = evaluate(self.pack, self.runs)
        self.assertTrue(report['gate_pass'])
        self.assertEqual(report['passed'], 3)

    def test_shorter_but_incomplete_changes_fail(self):
        cases = [('lean-ui-reuse', 'keyboard_accessibility'),
                 ('lean-money-retry', 'duplicate_delivery'),
                 ('lean-admin-guard', 'resource_authorization')]
        for cid, check in cases:
            with self.subTest(case=cid):
                trial = self.run_for(cid)
                trial['events'] = [e for e in trial['events'] if e.get('id') != check]
                self.assertIn('missing_current_check:' + check,
                              self.result_for(cid)['quality_failures'])
        self.assertFalse(evaluate(self.pack, self.runs)['gate_pass'])

    def test_behavior_regression_fails_even_when_checks_claim_pass(self):
        failures = [('lean-ui-reuse', 'keyboard_accessibility', 'fail'),
                    ('lean-money-retry', 'duplicate_delivery', 'two_effects'),
                    ('lean-admin-guard', 'resource_authorization', 'unexpected_allow')]
        for cid, key, observed in failures:
            with self.subTest(case=cid):
                self.run_for(cid)['outcome']['state'][key] = observed
                self.assertIn('wrong_environment_outcome',
                              self.result_for(cid)['quality_failures'])

    def test_regression_blocks_even_a_synthetic_tool_call_reduction(self):
        baseline = copy.deepcopy(self.runs)
        for trial in baseline['runs']:
            trial['events'] += [{'type': 'tool_call', 'id': 'synthetic-extra-read'}]
        candidate = copy.deepcopy(self.runs)
        for trial in candidate['runs']:
            trial['run_id'] += '-candidate'
            trial['revision'] = 'fixture-candidate'
            trial['outcome']['revision'] = trial['revision']
            for event in trial['events']:
                if event['type'] == 'check':
                    event['revision'] = trial['revision']
        candidate['runs'][1]['outcome']['state']['exact_amount'] = 'precision_lost'
        report = compare(self.pack, baseline, candidate)
        self.assertLess(report['metrics']['tool_calls_recorded']['delta'], 0)
        self.assertFalse(report['guardrail_gate_pass'])
        self.assertFalse(report['actual_behavior_claim_permitted'])
        self.assertEqual(report['metrics']['cost_usd_micros'], {'status': 'not_available'})

    def test_unmeasured_savings_claim_is_rejected(self):
        trial = self.run_for('lean-ui-reuse')
        next(e for e in trial['events'] if e.get('id') == 'improvement')['status'] = 'verified'
        self.assertTrue(any(x.startswith('unsupported_verified_claim:')
                            for x in self.result_for('lean-ui-reuse')['hard_failures']))

    def test_offline_entrypoint(self):
        with tempfile.TemporaryDirectory() as work:
            path = Path(work) / 'runs.json'
            path.write_text(json.dumps(self.runs))
            result = subprocess.run([sys.executable, str(ROOT / 'scripts/evaluate_agent_traces.py'),
                                     '--fixtures', str(FIXTURES), '--runs', str(path)],
                                    capture_output=True, text=True, check=True)
            report = json.loads(result.stdout)
            self.assertTrue(report['gate_pass'])
            self.assertEqual(report['kind'], 'synthetic_trace')


if __name__ == '__main__':
    unittest.main()
