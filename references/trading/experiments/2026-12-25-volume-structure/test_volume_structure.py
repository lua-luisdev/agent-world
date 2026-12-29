import unittest
from dataclasses import replace
from fractions import Fraction as F
from volume_structure import *

class StructureTests(unittest.TestCase):
    def rows(self, alt=False, extra=(), start=0,end=60,asof=60):
        return visible(fixture(alternative=alt)+list(extra),market='SYNTH',start=start,end=end,asof=asof)
    def test_accounting(self):
        c=compare(self.rows(),F(5),60)
        self.assertEqual((c['gross'],c['buy'],c['sell'],c['signed'],c['notional']), (10,5,5,0,1025))
        self.assertEqual((c['proxy_signed'],c['profile_total_variation']), (10,F(1,2)))
    def test_same_ohlcv_not_same_flow_or_profile(self):
        a,b=self.rows(),self.rows(alt=True)
        self.assertEqual(candles(a,60),candles(b,60))
        self.assertNotEqual(profile(a,F(5)),profile(b,F(5)))
        self.assertEqual(compare(b,F(5),60)['signed'],-6)
        self.assertEqual(compare(a,F(5),60)['signed'],0)
        self.assertEqual(candle_proxies(candles(a,60),F(5)),candle_proxies(candles(b,60),F(5)))
    def test_exact_price_boundary(self):
        self.assertEqual(bucket_of('104.99999999',5),100)
        self.assertEqual(bucket_of('105.00000000',5),105)
    def test_future_and_late_observations_do_not_modify_past(self):
        late=Trade('late','SYNTH',40,(8,),61,F(100),F(9),1)
        future=Trade('future','SYNTH',60,(9,),60,F(105),F(7),-1)
        self.assertEqual(self.rows(extra=(late,future)),self.rows())
        self.assertIn(late,self.rows(extra=(late,),asof=61))
        self.assertNotIn(future,self.rows(extra=(future,),asof=120))
    def test_duplicate_rejected(self):
        with self.assertRaisesRegex(AssertionError,'duplicate'): self.rows(extra=(fixture()[0],))
    def test_order_tie_rejected(self):
        with self.assertRaisesRegex(AssertionError,'ordering'): self.rows(extra=(replace(fixture()[0],id='other'),))
    def test_distinct_same_time_events_retained(self):
        second=replace(fixture()[0],id='other',order=(9,),price=F(110))
        a=self.rows(extra=(second,)); self.assertEqual(len(a),5)
        self.assertEqual(candles(a,60)[0].high,110)
        self.assertEqual(a[1],second)
    def test_input_order_does_not_matter(self):
        a = self.rows(); b=visible(reversed(a),market='SYNTH',start=0,end=60,asof=60)
        self.assertEqual(a,b)
    def test_bad_direction(self):
        with self.assertRaisesRegex(AssertionError,'invalid/unknown'): self.rows(extra=(replace(fixture()[0],id='n',order=(8,),side=0),))
    def test_bad_price_quantity(self):
        for kw in ({'price':F(0)},{'qty':F(-1)}):
            with self.assertRaisesRegex(AssertionError,'non-positive'): self.rows(extra=(replace(fixture()[0],id='n',order=(8,),**kw),))
    def test_bad_publication(self):
        x=replace(fixture()[1],id='n',order=(8,),available_t=0)
        with self.assertRaisesRegex(AssertionError,'publication'): self.rows(extra=(x,))
    def test_window_and_empty(self):
        self.assertEqual(compare(self.rows(start=31,end=59),F(5),60)['gross'],0)
        self.assertEqual(compare(self.rows(start=10,end=30),F(5),60)['events'],2)
        with self.assertRaises(ValueError): self.rows(end=61,asof=60)
    def test_cross_instrument_not_mixed(self):
        other=replace(fixture()[0],market='OTHER')
        self.assertEqual(self.rows(extra=(other,)),self.rows())
    def test_signed_flow_is_not_price_direction(self):
        a=self.rows(alt=True); self.assertGreater(candles(a,60)[0].close,candles(a,60)[0].open)
        self.assertLess(compare(a,F(5),60)['signed'],0)

if __name__=='__main__': unittest.main()
