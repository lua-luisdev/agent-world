import json
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest

from sportybet_journal import connect, ingest, summary


class SportyBetJournalTests(unittest.TestCase):
    def setUp(self):
        directory = self.enterContext(TemporaryDirectory())
        self.db = connect(Path(directory) / 'journal.sqlite3')
        self.addCleanup(self.db.close)
        self.ticket = {
            'type': 'ticket', 'id': 'ticket', 'source': 'fixture board',
            'recorded_at': '2026-12-10T12:00:00Z', 'decision': 'candidate',
            'legs': [{'event_id': 'fixture', 'market': 'total 2.5', 'selection': 'over'}],
        }
        self.wager = {
            'type': 'wager', 'id': 'wager', 'ticket_id': 'ticket', 'source': 'paper journal',
            'recorded_at': '2026-12-10T12:01:00Z', 'mode': 'paper', 'unit': 'NGN', 'stake_minor': 100,
        }

    def ingest(self, *records):
        return ingest(self.db, map(json.dumps, records))

    def test_conflicting_retry_rolls_back_earlier_records(self):
        self.ingest(self.ticket)
        with self.assertRaisesRegex(ValueError, 'different content'):
            self.ingest(self.wager, dict(self.ticket, source='changed'))
        self.assertEqual(summary(self.db)['records']['wager'], 0)
        self.assertEqual(self.ingest(self.ticket, self.wager), {'wager': 1})
        self.assertEqual(self.ingest(self.ticket, self.wager), {})

    def test_latest_settlement_applies_and_wager_modes_stay_separate(self):
        reported = dict(self.wager, id='reported', mode='reported', source='user report')
        win = {
            'type': 'settlement', 'id': 'win', 'wager_id': 'wager', 'source': 'paper payout',
            'recorded_at': '2026-12-10T15:00:00Z', 'status': 'win', 'gross_return_minor': 230,
        }
        correction = dict(win, id='void', supersedes='win', source='corrected payout',
                          recorded_at='2026-12-10T16:00:00Z', status='void', gross_return_minor=100)
        self.ingest(self.ticket, self.wager, reported, win)
        self.assertEqual(summary(self.db)['wagers'][0]['net_minor'], 130)
        self.ingest(correction)
        paper, actual = summary(self.db)['wagers']
        self.assertEqual((paper['net_minor'], paper['statuses']), (0, {'void': 1}))
        self.assertEqual((actual['settled_stake_minor'], actual['statuses']), (0, {'pending': 1}))
        self.assertEqual(summary(self.db)['records']['settlement'], 2)

    def test_invalid_forecast_batch_is_rolled_back(self):
        forecast = {
            'type': 'forecast', 'id': 'forecast', 'target_id': 'target', 'event_id': 'fixture',
            'horizon': 'full-time', 'target_kind': 'event', 'mode': 'prospective',
            'market': 'total 2.5', 'selection': 'over',
            'issued_at': '2026-12-10T11:59:00Z', 'information_cutoff': '2026-12-10T11:59:00Z',
            'model_version': 'model-1', 'rules_version': 'rules-1', 'baseline_id': 'baseline',
            'forecast': {'win': '0.6', 'loss': '0.4'}, 'baseline': {'win': '0.5', 'loss': '0.5'},
            'evidence': [{'source': 'fixture board', 'available_at': '2026-12-10T11:58:00Z'}],
        }
        linked = dict(self.ticket, legs=[dict(self.ticket['legs'][0], forecast_id='forecast')])
        with self.assertRaisesRegex(ValueError, 'probabilities'):
            self.ingest(dict(forecast, forecast={'win': '0.7', 'loss': '0.4'}), linked)
        self.assertEqual(sum(summary(self.db)['records'].values()), 0)
        with self.assertRaisesRegex(ValueError, "match the leg market and selection"):
            self.ingest(dict(forecast, selection="under"), linked)
        self.assertEqual(sum(summary(self.db)["records"].values()), 0)
        self.ingest(forecast, linked)
        self.assertEqual(self.db.execute('SELECT target_id FROM ticket_legs').fetchone(), ('target',))
