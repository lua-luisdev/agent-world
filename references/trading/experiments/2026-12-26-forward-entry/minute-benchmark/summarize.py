"""Make compact aggregate result files from frozen benchmark outputs, no market inputs."""
import csv,json
from pathlib import Path
import numpy as np
R=Path(__file__).parent
phases=['dev','test_a','test_b']
d={p:json.loads((R/f'{p}-results.json').read_text()) for p in phases}
def val(x):
    return round(x,8) if isinstance(x,float) else x
for phase,x in d.items():
    rows=[]
    for coin,entries in x['per_asset'].items():
        for key,models in entries.items():
            for model,record in models.items():
                for cost,arms in record['costs'].items():
                    for arm,res in arms.items():
                        rows.append(dict(coin=coin,window=key,model=model,cost_bps=cost,arm=arm,
                          train_rows=record['train_rows'],brier=record['brier'],accuracy=record['accuracy'],
                          prevalence=record['prevalence'],confidence90=record['confidence90'],
                          check_range_coverage=record['entry_check_range_coverage'],**res))
    with (R/f'{phase}-metrics.csv').open('w',newline='') as out:
        w=csv.DictWriter(out,fieldnames=rows[0].keys(),lineterminator='\n')
        w.writeheader();w.writerows({k:val(v) for k,v in r.items()} for r in rows)
def ci(a):
    a=np.asarray(a);rng=np.random.default_rng(20261226);n=len(a)
    return np.quantile(a[rng.integers(0,n,size=(5000,n))].mean(axis=1),[.025,.975]).tolist()
summary={}
for phase,x in d.items():
    summary[phase]=dict(coverage=x['coverage'],manifest=x['manifest'],combined=x['combined_primary_cost'])
a,b=[d[p]['combined_primary_cost'] for p in ('test_a','test_b')]
pool={}
for key,entries in a.items():
    pool[key]={}
    for kind,arms in entries.items():
        pool[key][kind]={}
        for arm,r in arms.items():
            rr=b[key][kind][arm];n=r['eligible']+rr['eligible'];sel=r['selected']+rr['selected'];res=r['resolved']+rr['resolved']
            total=r['net_per_opportunity']*r['eligible']+rr['net_per_opportunity']*rr['eligible']
            daily={**r['daily'],**rr['daily']}
            ikey='L0'+key[key.index('H'):]
            base={**a[ikey][kind]['early']['daily'],**b[ikey][kind]['early']['daily']}
            diffs=[v-base[k] for k,v in daily.items()]
            wins=sum(z['positive_fraction']*z['resolved'] for z in [r,rr] if z['resolved'])
            pool[key][kind][arm]=dict(eligible=n,selected=sel,resolved=res,unresolved=sel-res,
                 net_per_opportunity=total/n,net_per_resolved=total/res if res else None,
                 positive_fraction=wins/res if res else None,ci_vs_no_trade=ci(list(daily.values())),
                 ci_vs_immediate=ci(diffs),daily=daily)
summary['pooled_test']=pool
(R/'summary.json').write_text(json.dumps(summary,separators=(',',':'),allow_nan=False)+'\n')
print(json.dumps(pool['L3H5'],indent=2))
