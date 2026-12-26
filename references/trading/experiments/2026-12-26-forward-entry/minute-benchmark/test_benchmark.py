import unittest
import numpy as np
import pandas as pd
from benchmark import make_frame,parse_book,FEATURES,eval_rows
class Test(unittest.TestCase):
    def data(self):
        x=pd.date_range('2026-01-01',periods=100,freq='min',tz='UTC')
        p=np.linspace(100,120,100)
        return pd.DataFrame({'bid':p-.03,'ask':p+.03,'bid_size':100,'ask_size':100},index=x)
    def test_target_is_post_entry(self):
        q=self.data();f=make_frame(q,3,5);i=40
        self.assertAlmostEqual(f.iloc[i].gross,(q.iloc[i+6].bid/q.iloc[i+1].ask-1)*10000)
    def test_prefix_invariance(self):
        q=self.data();a=make_frame(q,3,5);q.iloc[36:,:2]*=2;b=make_frame(q,3,5)
        np.testing.assert_equal(a.loc[a.index[39],FEATURES].to_numpy(float),b.loc[b.index[39],FEATURES].to_numpy(float))
    def test_no_future_input(self):
        q=self.data();a=make_frame(q,0,5);q.iloc[40:,:2]*=3;b=make_frame(q,0,5)
        np.testing.assert_equal(a.loc[a.index[40],FEATURES].to_numpy(float),b.loc[b.index[40],FEATURES].to_numpy(float))
    def test_missing(self):
        q=self.data();q.iloc[35,:]=np.nan;f=make_frame(q,3,5);self.assertTrue(np.isnan(f.iloc[40].vol15))
    def test_book(self):
        self.assertEqual(parse_book([{'px':'10','sz':'5'},{'px':'9','sz':'3'}],True),(10.,5.))
        self.assertTrue(np.isnan(parse_book([{'px':'9','sz':'5'},{'px':'10','sz':'3'}],True)[0]))
    def test_recheck_is_not_future_fill(self):
        f=pd.DataFrame({'entry_depth_ok':[True,False],'exit_depth_ok':[True,False],'check_ask':[100,100],
        'check_spread':[1,1],'check_depth':[500,500]});p=pd.DataFrame({'prob':[.9,.9],'pred_gross':[25,25],
        'forecast_entry':[100,100],'low':[99,99],'high':[101,101]})
        a,b,r=eval_rows(f,p,14);np.testing.assert_equal(a,[True,True]);np.testing.assert_equal(b,[True,True]);np.testing.assert_equal(r,[True,False])
if __name__=='__main__':unittest.main()
