"""Development-only sample adapter for datastore.sh's CC BY 4.0 V3 swap-event CSV.
One event may traverse several AMM ticks; its amount ratio is a gross swap-average
execution price, not per-marginal-tick VAP or a CEX trade. No wallets are retained.
"""
import csv, hashlib, json, re
from collections import Counter
from datetime import datetime,timezone
from pathlib import Path
from fractions import Fraction as F
from volume_structure import Trade, visible, compare, profile, candles, bucket_of

BASE='0xc02aaa39b223fe8d0a0e5c4f27ead9083c756cc2' # WETH, 18
QUOTE='0xa0b86991c6218b36c1d19d4a2e9eb0ce3606eb48' # USDC, 6
SAMPLE='sample-private.csv'
HASH='6c94373bb140a86d95ad41077ade91b753f2782432ba19239688f45c21f64d08'
START=int(datetime(2026,11,16,8,29,tzinfo=timezone.utc).timestamp())
MID=int(datetime(2026,11,16,8,30,tzinfo=timezone.utc).timestamp())
END=int(datetime(2026,11,16,8,31,tzinfo=timezone.utc).timestamp())
LAG=900 # assumed demonstration only, not an observed historical availability timestamp
WIDTH=F(5) # USDC/WETH, charge only per event-average price bucket


def epoch(text):
    d=datetime.fromisoformat(text)
    if d.tzinfo is None: d=d.replace(tzinfo=timezone.utc)
    return int(d.timestamp())


def adapt(row):
    t0,t1 = row['token0'].lower(),row['token1'].lower()
    if row['pool_type']!='v3_pool' or {t0,t1}!={BASE,QUOTE}:
        raise ValueError('not a WETH-USDC V3 event')
    try: a0,a1 = int(row['amount0']),int(row['amount1'])
    except ValueError as e: raise ValueError('non-integer signed token delta') from e
    if a0*a1>=0: raise ValueError('not a two-sided swap with nonzero opposite-sign deltas')
    base_delta,quote_delta=(a0,a1) if t0==BASE else (a1,a0)
    qty,quote=F(abs(base_delta),10**18),F(abs(quote_delta),10**6)
    market=row['pool_address'].lower()
    stamp=int(row['block_number']); txidx=int(row['transaction_index']); logidx=int(row['log_index']);
    h=row['transaction_hash'].lower()
    if not re.fullmatch(r'0x[0-9a-f]{64}', h) or not re.fullmatch(r'0x[0-9a-f]{64}',row['block_hash'].lower()) or not re.fullmatch(r'0x[0-9a-f]{40}',market):
        raise ValueError('malformed event provenance identifier')
    if row['id'].lower()!=f'{h}_{logidx}': raise ValueError('provider id not txhash_logindex')
    event=epoch(row['block_timestamp'])
    trade=Trade(f'{h}_{logidx}',market,event,(stamp,txidx,logidx),event+LAG,quote/qty,qty,1 if base_delta<0 else -1)
    trade.validate()
    return trade,base_delta,quote_delta


def structural_report(path):
    digest=hashlib.sha256(Path(path).read_bytes()).hexdigest()
    assert digest==HASH, 'sample changed; review provenance'
    with open(path) as f: raw=list(csv.DictReader(f))
    assert len(raw)==100
    unique_ids={r['id'] for r in raw}; assert len(unique_ids)==len(raw)
    assert all(START <= epoch(r['block_timestamp']) < END for r in raw)
    selected = [r for r in raw if r['pool_type']=='v3_pool' and {r['token0'].lower(),r['token1'].lower()}=={BASE,QUOTE}]
    data=[]
    for r in selected: data.append(adapt(r))
    trades=[x[0] for x in data]
    counts=Counter(x.market for x in trades)
    result={'source_sha256':digest,'sample_rows':len(raw),'sample_unique_ids':len(unique_ids),
            'range_utc':[min(r['block_timestamp'] for r in raw),max(r['block_timestamp'] for r in raw)],
            'selected_swap_events':len(trades),'distinct_v3_pools':len(counts),
            'scope':'development-only sample; no inference or completeness claims',
            'availability':'assumed 900s delay, real availability not observed',
            'by_pool':[]}
    for m,n in sorted(counts.items(),key=lambda kv:(-kv[1],kv[0])):
        rows=visible(trades,market=m,start=START,end=END,asof=END+LAG)
        assert len(rows)==n
        c=compare(rows,WIDTH,60)
        # Exact raw-pool deltas prove quantity, notional and signed flow conservation independently.
        d=[x for x in data if x[0].market==m]
        assert c['gross'] == F(sum(abs(x[1]) for x in d),10**18)
        assert c['notional'] == F(sum(abs(x[2]) for x in d),10**6)
        assert c['signed'] == F(-sum(x[1] for x in d),10**18)
        # Ignore all later event rows; appending them cannot alter a prior profile.
        prefix=visible(trades,market=m,start=START,end=MID,asof=MID+LAG)
        prefix_only=visible([t for t in trades if t.event_t<MID],market=m,start=START,end=MID,asof=MID+LAG)
        assert prefix==prefix_only and compare(prefix,WIDTH,60)==compare(prefix_only,WIDTH,60)
        # Before assumed publication time, some data must not yet be visible.
        withheld=visible(trades,market=m,start=START,end=MID,asof=MID+LAG-30)
        assert len(withheld)<=len(prefix)
        assert all(t.available_t <= MID+LAG-30 for t in withheld)
        # independently verify each bucket assignment exactly from signed token deltas
        calc={}
        for t,a,b in d:
            price=F(abs(b)*10**18,abs(a)*10**6)
            p=F(5)*(price//5);calc[p]=calc.get(p,F(0))+F(abs(a),10**18)
        assert calc=={p:v.gross for p,v in profile(rows,WIDTH).items()}
        result['by_pool'].append({'pool':m,'row_count':len(rows),'buy_events':sum(t.side==1 for t in rows),
            'sell_events':sum(t.side==-1 for t in rows),'before_midpoint':len(prefix),'late_excluded':len(prefix)-len(withheld),
            'stats':{k:(str(v) if isinstance(v,F) else v) for k,v in c.items()},
            'rounded':{k:(round(float(v),6) if isinstance(v,F) else v) for k,v in c.items()},
            'accounting_matches_integer_token_deltas':True,'prefix_invariance':True,'exact_bucket_membership':True})
    return result

if __name__=='__main__':
    print(json.dumps(structural_report(SAMPLE),indent=2))
