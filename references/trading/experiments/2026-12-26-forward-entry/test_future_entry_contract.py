import unittest
from dataclasses import replace
from future_entry_contract import Plan,valid_plan,check,post_entry_markout
class FutureEntryTest(unittest.TestCase):
    def setUp(self):
        self.p=Plan(0,0,120_000,180_000,480_000,5_000,99.,101.,200,150)
    def gate(self,p=None,**kw):
        a=dict(check_ms=180_000,quote_event_ms=179_990,quote_ready_ms=179_995,
            arrival_delay_ms=50,entry_price=100.,residual_net=0.002,conditions_ok=True)
        a.update(kw);return check(p or self.p,**a)
    def test_valid(self):self.assertEqual(self.gate(),'eligible_proxy_only')
    def test_future_input(self):self.assertFalse(valid_plan(replace(self.p,max_input_ready_ms=1)))
    def test_late_analysis(self):self.assertFalse(valid_plan(replace(self.p,completed_ms=176_000)))
    def test_invalid_time(self):self.assertFalse(valid_plan(replace(self.p,entry_ms=0)))
    def test_window_in_exit(self):self.assertFalse(valid_plan(replace(self.p,entry_window_ms=300_000)))
    def test_before_entry(self):self.assertEqual(self.gate(check_ms=179_999),'outside_entry_window')
    def test_late_arrival(self):self.assertEqual(self.gate(arrival_delay_ms=151),'outside_entry_window')
    def test_stale_at_arrival(self):self.assertEqual(self.gate(quote_event_ms=179_840),'stale_quote')
    def test_future_quote(self):self.assertEqual(self.gate(quote_ready_ms=180_001),'invalid_check')
    def test_unavailable_delay(self):self.assertEqual(self.gate(arrival_delay_ms=None),'invalid_check')
    def test_move_before_entry(self):self.assertEqual(self.gate(entry_price=102.),'entry_invalidated')
    def test_unclear_conditions(self):self.assertEqual(self.gate(conditions_ok=None),'conditions_or_net_invalidated')
    def test_cost_gate(self):self.assertEqual(self.gate(residual_net=0),'conditions_or_net_invalidated')
    def test_unknown_net(self):self.assertEqual(self.gate(residual_net=None),'conditions_or_net_invalidated')
    def test_nonfinite(self):self.assertEqual(self.gate(entry_price=float('nan')),'entry_invalidated')
    def test_post_entry_not_prior_move(self):
        # Origin 90, entry 100, exit 99: pre-entry rise cannot be booked.
        self.assertAlmostEqual(post_entry_markout(100.,99.),-.01)
    def test_missing_quote(self):
        with self.assertRaises(ValueError):post_entry_markout(None,99.)
if __name__=='__main__': unittest.main()
