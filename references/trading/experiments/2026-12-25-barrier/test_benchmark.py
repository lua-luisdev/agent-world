import unittest
import numpy as np
import pandas as pd
from benchmark import *
class Tests(unittest.TestCase):
 def test_path_returns_and_order(self):
  lp=np.array([0,1.1,-1.1,0,0,.2])
  v,y=outcome(lp,[0])
  self.assertTrue(np.allclose(v,[sum(np.diff(lp)**2)]))
  self.assertEqual(y.tolist(),[[1,1,0,0]])
 def test_future_invariance(self):
  r=np.random.default_rng(3).normal(size=40)
  changed=r.copy();changed[20:]=100
  p=(.02,.1,.8,None,.8)
  a,z=model_forecast(r,[20],p,'garch_normal')
  b,w=model_forecast(changed,[20],p,'garch_normal')
  np.testing.assert_array_equal(a,b);np.testing.assert_array_equal(z,w)
 def test_split_end(self):
  ix=pd.date_range('2020-01-01',periods=30)
  j=index_origins(ix,'2020-01-05','2020-01-20')
  self.assertEqual(j.tolist(),[4,9,14]);self.assertLessEqual(ix[j[-1]+5],pd.Timestamp('2020-01-20'))
 def test_expected_closures(self):
  d=expected('2020-04-09','2020-04-15')
  self.assertEqual([x.day for x in d],[9,14,15])
if __name__=='__main__':unittest.main()
