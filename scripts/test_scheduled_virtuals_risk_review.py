import sqlite3
from decimal import Decimal
import unittest
from scheduled_virtuals_risk_review import (
    SCHEMA, KEYS, evaluate_quote, freeze_baseline, start, observe, reconcile, report, policy, outcome, timestamp,
)

START='2026-12-20T01:40:00+01:00'


class RiskReviewTest(unittest.TestCase):
    def setUp(self):
        self.db=sqlite3.connect(':memory:')
        self.db.execute('PRAGMA foreign_keys=ON')
        self.db.executescript(SCHEMA+'''
          CREATE TABLE sessions(id TEXT, status TEXT, mode TEXT, league TEXT);
          CREATE TABLE fixtures(session_id TEXT,event_id TEXT,week INTEGER);
          CREATE TABLE results(session_id TEXT,event_id TEXT,home_goals INTEGER,away_goals INTEGER,recorded_at TEXT);
          INSERT INTO sessions VALUES('historical','completed','paper','England');
        ''')
        for i in range(10):
            self.db.execute('INSERT INTO fixtures VALUES(?,?,?)',('historical',str(i+1),1))
            self.db.execute('INSERT INTO results VALUES(?,?,?,?,?)',('historical',str(i+1),i%4,1,'2026-12-19T18:00:00+01:00'))
        self.db.commit()

    def tearDown(self):
        self.db.close()

    def snapshot(self):
        return {'week':2,'observed_at':'2026-12-20T01:41:00+01:00','closes_at':'2026-12-20T01:43:00+01:00',
            'source':'test capture','fixtures':[{'id':str(11+i),'home':'H'+str(i),'away':'A'+str(i),'odds':['2.0']*len(KEYS)} for i in range(10)]}

    def test_conservative_gate_never_creates_wager(self):
        stress, decision, reasons=evaluate_quote('0.95','0.80','1.10',policy())
        self.assertEqual(Decimal(stress), Decimal('-0.140'))
        self.assertEqual(decision,'pass')
        self.assertIn('no_independently_promoted_model',reasons)
        self.assertIn('insufficient_stressed_return',reasons)
        self.assertEqual(evaluate_quote('0.95','0.95','2',policy(),True)[1],'pass')

    def test_frozen_baseline_excludes_future_results(self):
        self.db.execute('UPDATE results SET recorded_at=? WHERE event_id=?',('2026-12-20T01:41:00+01:00','10'))
        with self.assertRaisesRegex(ValueError,'no complete'):
            freeze_baseline(self.db,START)

    def test_complete_round_reconciles_and_scores_matched_predictions(self):
        start(self.db,'s',START,15,received_at=timestamp(START))
        self.assertEqual(observe(self.db,'s',self.snapshot(),received_at=timestamp(self.snapshot()['observed_at']))['forecasts'],110)
        self.assertEqual(report(self.db,'s')['settled_fixtures'],0)
        results={'observed_at':'2026-12-20T01:44:00+01:00','source':'test full-time',
            'results':[{'id':str(11+i),'home':'H'+str(i),'away':'A'+str(i),'home_goals':1,'away_goals':0} for i in range(10)]}
        reconcile(self.db,'s',results)
        reconcile(self.db,'s',results)
        result=report(self.db,'s')
        self.assertEqual(result['passes'],110)
        self.assertEqual(result['settled_fixtures'],10)
        self.assertEqual(result['by_market']['match_result']['league']['n'],30)
        self.assertEqual(result['paper_entries'],0)
        self.assertIsNone(result['paper_roi'])
        results['results'][0]['away_goals']=2
        with self.assertRaisesRegex(ValueError,'conflicting'):
            reconcile(self.db,'s',results)

    def test_rejects_incomplete_and_late_snapshots(self):
        start(self.db,'s',START,15,received_at=timestamp(START))
        snap=self.snapshot(); snap['fixtures'].pop()
        with self.assertRaisesRegex(ValueError,'complete'):
            observe(self.db,'s',snap,received_at=timestamp(snap['observed_at']))
        snap=self.snapshot();snap['closes_at']='2026-12-20T01:56:00+01:00'
        with self.assertRaisesRegex(ValueError,'outside'):
            observe(self.db,'s',snap,received_at=timestamp(snap['observed_at']))
        self.assertEqual(report(self.db,'s')['forecasts'],0)

    def test_prospective_clock_rejects_backdating_and_future_observations(self):
        late = timestamp('2026-12-20T01:50:00+01:00')
        with self.assertRaisesRegex(ValueError, 'start must be current'):
            start(self.db, 'late', START, 15, received_at=late)
        start(self.db, 's', START, 15, received_at=timestamp(START))
        snap = self.snapshot()
        with self.assertRaisesRegex(ValueError, 'stale or future'):
            observe(self.db, 's', snap, received_at=late)
        with self.assertRaisesRegex(ValueError, 'stale or future'):
            observe(self.db, 's', snap, received_at=timestamp(START))
        with self.assertRaisesRegex(ValueError, 'insufficient time'):
            observe(self.db, 's', snap, received_at=timestamp('2026-12-20T01:42:45+01:00'))
        self.assertEqual(report(self.db, 's')['forecasts'], 0)

    def test_half_line_settlement(self):
        self.assertTrue(outcome('over_under_4_5','under_4_5',2,2))
        self.assertFalse(outcome('over_under_4_5','under_4_5',2,3))
        self.assertTrue(outcome('match_result','draw',0,0))

if __name__=='__main__': unittest.main()
