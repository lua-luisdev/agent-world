"""Synthetic reporting tests: no external quotes or actual wagers."""
import json
import sqlite3
import unittest

from scheduled_virtuals_paper_benchmark import SCHEMA, POLICY, summarize
from scheduled_virtuals_risk_review import SCHEMA as RISK_SCHEMA

class PaperBenchmarkReportingTest(unittest.TestCase):
    def setUp(self):
        self.db = sqlite3.connect(':memory:')
        self.addCleanup(self.db.close)
        self.db.execute('PRAGMA foreign_keys=ON')
        self.db.executescript(RISK_SCHEMA + SCHEMA)
        self.db.execute('INSERT INTO risk_review_runs VALUES (?,?,?,?,?,?)',
                        ('r', 'start', 'cutoff', '{}', '{}', 'active'))
        self.db.execute('INSERT INTO paper_benchmark_runs VALUES (?,?)',
                        ('r', json.dumps(POLICY)))

    def test_empty_run_does_not_have_roi(self):
        result = summarize(self.db, 'r')
        self.assertTrue(all(s['roi'] is None for s in result['indicative_paper_scenarios']))
        self.assertEqual(result['forecast_review']['real_entries_by_agent'], 0)

    def test_pending_stake_is_not_a_settled_loss(self):
        self.db.execute('INSERT INTO risk_review_rounds VALUES (?,?,?,?,?,?)',
                        ('r', '1', 1, 'observed', 'closed', 'synthetic'))
        self.db.execute('INSERT INTO paper_benchmark_tickets VALUES (?,?,?,?,?,?,?,?)',
                        ('r', '1', '1', 'match_result', 'home', '2', '0.5', 'committed'))
        for stake in POLICY['stake_kobo']:
            self.db.execute('INSERT INTO paper_benchmark_wagers VALUES (?,?,?)',
                            ('r', '1', stake))
        for scenario in summarize(self.db, 'r')['indicative_paper_scenarios']:
            self.assertEqual(scenario['pending'], 1)
            self.assertEqual(scenario['settled_stake_kobo'], 0)
            self.assertIsNone(scenario['roi'])
        self.db.execute('INSERT INTO risk_review_results VALUES (?,?,?,?,?,?)',
                        ('r', '1', 1, 0, 'observed', 'synthetic'))
        for scenario in summarize(self.db, 'r')['indicative_paper_scenarios']:
            self.assertEqual(scenario['pending'], 0)
            self.assertEqual(scenario['net_kobo'], scenario['stake_kobo'])
            self.assertEqual(scenario['roi'], 1)

if __name__ == '__main__':
    unittest.main()
