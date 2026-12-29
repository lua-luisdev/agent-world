import unittest
from pathlib import Path
from fractions import Fraction as F
from sample_structure import adapt,BASE,QUOTE,SAMPLE,structural_report

def row():
    return dict(token0=BASE,token1=QUOTE,amount0='-1000000000000000000',amount1='1000000000',
                pool_type='v3_pool',pool_address='0x'+'a'*40,block_hash='0x'+'b'*64,
                transaction_hash='0x'+'c'*64,id='0x'+'c'*64+'_3',block_number='10',transaction_index='2',log_index='3',
                block_timestamp='2026-11-16 08:30:00')

class AdapterTests(unittest.TestCase):
    def test_base_bought(self):
        t,base,quote=adapt(row())
        self.assertEqual((t.qty,t.price,t.side),(F(1),F(1000),1))
        self.assertEqual((base,quote),(-10**18,10**9))
    def test_base_sold(self):
        r=row();r.update(amount0='1000000000000000000',amount1='-1000000000')
        t,*_=adapt(r); self.assertEqual((t.qty,t.price,t.side),(F(1),F(1000),-1))
    def test_token_order_reversed(self):
        r=row();r.update(token0=QUOTE,token1=BASE,amount0='1000000000',amount1='-1000000000000000000')
        self.assertEqual(adapt(r),adapt(row()))
    def test_reject_malformed_deltas(self):
        for bad in ('0','-2','0.1'):
            r=row();r['amount1']=bad
            with self.assertRaises(ValueError): adapt(r)
    def test_id_must_match_log_index(self):
        r=row();r['log_index']='4'
        with self.assertRaisesRegex(ValueError,'id not'): adapt(r)
    @unittest.skipUnless(Path(SAMPLE).is_file(), "optional local licensed development sample absent")
    def test_real_sample_invariants(self):
        s=structural_report(SAMPLE)
        self.assertEqual(s['sample_rows'],100)
        self.assertEqual(s['selected_swap_events'],31)
        self.assertEqual(s['distinct_v3_pools'],3)
        self.assertTrue(all(x['accounting_matches_integer_token_deltas'] and x['prefix_invariance'] and x['exact_bucket_membership'] for x in s['by_pool']))
        self.assertEqual(sum(x['row_count'] for x in s['by_pool']),31)

if __name__=='__main__':unittest.main()
