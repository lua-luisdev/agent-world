import unittest
from execution_filter import classify,timed_gate
class GateTest(unittest.TestCase):
    def valid(self,**kw):
        a=dict(signal_ms=100,now_ms=110,expiry_ms=500,quote_ms=105,
        max_quote_age_ms=100,estimated_execution_ms=50,confidence=.8,
        gross_before=30.,gross_after=20.,cost=10.)
        a.update(kw);return timed_gate(**a)
    def test_accept(self): self.assertEqual(self.valid(),'pass')
    def test_expiry_exact(self): self.assertEqual(self.valid(expiry_ms=160),'expiry')
    def test_expiry_late(self): self.assertEqual(self.valid(estimated_execution_ms=400),'expiry')
    def test_near_execution_stale(self): self.assertEqual(self.valid(max_quote_age_ms=54),'stale_quote')
    def test_valid_quote_boundary(self): self.assertEqual(self.valid(max_quote_age_ms=55),'pass')
    def test_future_quote(self): self.assertEqual(self.valid(quote_ms=120),'invalid')
    def test_future_signal(self): self.assertEqual(self.valid(signal_ms=120),'invalid')
    def test_negative_latency(self): self.assertEqual(self.valid(estimated_execution_ms=-1),'invalid')
    def test_missing_latency(self): self.assertEqual(self.valid(estimated_execution_ms=None),'invalid')
    def test_bool_time(self): self.assertEqual(self.valid(estimated_execution_ms=True),'invalid')
    def test_confidence(self): self.assertEqual(self.valid(confidence=.54),'confidence')
    def test_nan(self): self.assertEqual(self.valid(gross_after=float('nan')),'invalid')
    def test_unknown_cost(self): self.assertEqual(self.valid(cost=None),'invalid')
    def test_negative_cost(self): self.assertEqual(self.valid(cost=-1),'invalid')
    def test_signal_retention(self): self.assertEqual(self.valid(gross_after=14.),'decay')
    def test_zero_gross(self): self.assertEqual(self.valid(gross_before=0),'decay')
    def test_net_equality(self): self.assertEqual(self.valid(gross_before=20.,gross_after=12.),'net_value')
    def test_net_negative_despite_accuracy(self):
        self.assertEqual(self.valid(confidence=.99,gross_before=30.,gross_after=18.,cost=20.),'net_value')
    def test_negative_gross(self): self.assertEqual(classify(.99,-2.,-1.,0.),'decay')
    def test_invalid_confidence(self): self.assertEqual(classify(1.1,20.,20.,1.),'invalid')
if __name__=='__main__': unittest.main()
