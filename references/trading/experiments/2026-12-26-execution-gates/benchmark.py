"""Offline historical reference-rate proxy; no execution, fills, or order interface."""
import argparse,hashlib,json
from pathlib import Path
import numpy as np
import pandas as pd
from dateutil.easter import easter
from sklearn.preprocessing import StandardScaler
from sklearn.linear_model import LogisticRegression,Ridge
from execution_filter import classify

ASSETS=('USD','GBP','JPY')
FEATS=['r1','r5','r20','v20']
COSTS=(0,5,10,20)
ARMS=('baseline','confidence','lifetime','value')
def expected(start,end):
    days=pd.date_range(start,end,freq='B')
    holidays=set()
    for y in range(days[0].year,days[-1].year+1):
        holidays.update(pd.Timestamp(f'{y}-{m}-{d}') for m,d in [(1,1),(5,1),(12,25),(12,26)])
        e=pd.Timestamp(easter(y));holidays.update([e-pd.Timedelta(days=2),e+pd.Timedelta(days=1)])
    return days[~days.isin(holidays)]
def read(path,asset,start,end):
    d=pd.read_csv(path);idx=pd.DatetimeIndex(pd.to_datetime(d.TIME_PERIOD))
    if not (d.KEY==f'EXR.D.{asset}.EUR.SP00.A').all() or not idx.is_unique or not idx.is_monotonic_increasing:
        raise ValueError('series identity/order')
    exp=expected(start,end)
    placeholder=(d.OBS_STATUS=='H')&d.OBS_VALUE.isna()&~idx.isin(exp)
    q=d.loc[~placeholder];idx=pd.DatetimeIndex(pd.to_datetime(q.TIME_PERIOD))
    if not idx.equals(exp):
        raise ValueError(f'{asset}: missing {exp.difference(idx).tolist()}, extra {idx.difference(exp).tolist()}')
    v=q.OBS_VALUE.to_numpy(float)
    if not np.isfinite(v).all() or (v<=0).any() or not (q.OBS_STATUS=='A').all():
        raise ValueError('invalid fixing')
    meta=dict(asset=asset,period=[start,end],rows=len(q),holiday_placeholders=int(placeholder.sum()),
              sha256=hashlib.sha256(path.read_bytes()).hexdigest())
    return pd.Series(v,index=idx),meta
def frame(s):
    p=np.log(s)*10000
    return pd.DataFrame(dict(r1=p.diff(),r5=p.diff(5),r20=p.diff(20),v20=p.diff().rolling(20).std(),
         gross=p.shift(-5)-p,delay=p.shift(-5)-p.shift(-1))).dropna()
def fit(f):
    arr=f[FEATS].to_numpy(); scaler=StandardScaler().fit(arr);x=scaler.transform(arr)
    return (scaler,LogisticRegression(C=.1,max_iter=1000).fit(x,(f.gross>0).astype(int)),
            Ridge(alpha=10.).fit(x,f.gross),Ridge(alpha=10.).fit(x,f.delay))
def predict(f,model):
    scaler,clf,immediate,delayed=model;x=scaler.transform(f[FEATS].to_numpy())
    p=clf.predict_proba(x)[:,1];sign=np.where(p>=.5,1,-1)
    return pd.DataFrame(dict(p=p,confidence=np.maximum(p,1-p),sign=sign,
          gross_before=sign*immediate.predict(x),gross_after=sign*delayed.predict(x),
          actual_immediate=sign*f.gross.to_numpy(),actual_delayed=sign*f.delay.to_numpy(),
          outcome=(f.gross.to_numpy()>0).astype(int)),index=f.index)
def reasons(f,cost):
    return np.array([classify(c,b,a,cost) for c,b,a in zip(f.confidence,f.gross_before,f.gross_after)])
def select(r):
    return dict(baseline=np.ones(len(r),dtype=bool),confidence=~np.isin(r,['confidence','invalid']),
                lifetime=np.isin(r,['net_value','pass']),value=r=='pass')
def stats(f,mask,cost):
    x=f.actual_delayed.to_numpy()[mask];g=f.actual_immediate.to_numpy()[mask];n=len(x)
    def value(v):return float(v) if n else None
    return dict(eligible=len(f),accepted=n,coverage=n/len(f),immediate_accuracy=value(np.mean(g>0)) if n else None,
        delayed_accuracy=value(np.mean(x>0)) if n else None,
        gross_bps_per_accepted=value(np.mean(x)) if n else None,
        net_bps_per_accepted=value(np.mean(x-cost)) if n else None,
        net_bps_per_opportunity=float((x-cost).sum()/len(f)),
        immediate_bps_per_accepted=value(np.mean(g)) if n else None,
        net_positive_fraction=value(np.mean(x>cost)) if n else None)
def interval(x,block):
    rng=np.random.default_rng(20261226+block);n=len(x);means=[]
    for _ in range(5000):
        starts=rng.integers(0,n,size=(n+block-1)//block)
        indices=((starts[:,None]+np.arange(block))%n).ravel()[:n]
        means.append(x[indices].mean())
    return np.quantile(means,[.025,.975]).tolist()
def evaluate(f):
    out={};allp=f.p.to_numpy();out['brier']=float(np.mean((allp-f.outcome.to_numpy())**2))
    out['confidence_90_count']=int((f.confidence>=.9).sum())
    for cost in COSTS:
        r=reasons(f,cost);m=select(r)
        row={a:stats(f,mask,cost) for a,mask in m.items()}
        row['reason_counts']={str(k):int((r==k).sum()) for k in np.unique(r)}
        if cost==10:
            base=f.actual_delayed.to_numpy()-cost
            value=np.where(m['value'],base,0)
            dd=pd.DataFrame({'value':value,'diff':value-base},index=f.index).groupby(level=0).mean()
            row['intervals']={str(b):{'vs_no_trade':interval(dd.value.to_numpy(),b),
                  'vs_baseline':interval(dd['diff'].to_numpy(),b)} for b in (4,12)}
        out[str(cost)]=row
    return out
def run(dev_path,test_path,phase):
    manifest=[];pred=[]
    for a in ASSETS:
        d,meta=read(dev_path/f'{a}-dev.csv',a,'2010-01-01','2018-12-31');manifest.append(meta)
        training=frame(d.loc[:'2016-12-31']);model=fit(training)
        # Context deliberately confined to each split; first 20 observations reserved for features.
        if phase=='dev':
            f=frame(d.loc['2017-01-01':]).iloc[::5]
        else:
            t,meta=read(test_path/f'{a}-test.csv',a,'2022-01-01','2025-12-31');manifest.append(meta)
            f=frame(t).iloc[::5]
        v=predict(f,model);v['asset']=a;pred.append(v)
    assert all(p.index.equals(pred[0].index) for p in pred)
    combined=pd.concat(pred).sort_index()
    return dict(phase=phase,source='ECB reference rates (modified into hypothetical return proxies)',
                manifest=manifest,matched_origins_per_asset=len(pred[0]),combined=evaluate(combined),
                by_asset={p.asset.iloc[0]:evaluate(p) for p in pred})
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--dev-path',type=Path,required=True);p.add_argument('--test-path',type=Path)
    p.add_argument('--phase',choices=['dev','test'],required=True);p.add_argument('--output',type=Path,required=True);a=p.parse_args()
    assert a.phase=='dev' or a.test_path is not None
    a.output.write_text(json.dumps(run(a.dev_path,a.test_path,a.phase),indent=2,allow_nan=False)+'\n')
