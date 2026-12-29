"""Paired daily max-statistic on fixed development forecast bank; no holdout use."""
import json
from pathlib import Path
import numpy as np
import pandas as pd
root=Path(__file__).resolve().parent
f=pd.read_csv(root/'dev-predictions.csv',parse_dates=['decision_utc'])
models=['rich_logistic','regime_logistic','boosted','blend']
days=f.decision_utc.dt.floor('D')
x=pd.DataFrame({m:((f.prior_champion-f.label)**2-(f[m]-f.label)**2).groupby(days).mean() for m in models})
assert x.shape==(92,4) and x.notna().all().all()
X=x.to_numpy();mu=X.mean(0);obs=float(mu.max());n=len(x);centered=X-mu
result={'method':'centered circular moving-block max across four pooled development Brier contrasts; no holdout','daily_improvement':dict(zip(x.columns,mu.tolist())),'observed_best':obs,'bootstrap':[]}
for L in (1,7,14):
    rng=np.random.default_rng(20261225+L);B=5000
    ix=((rng.integers(0,n,size=(B,int(np.ceil(n/L))))[:,:,None]+np.arange(L))%n).reshape(B,-1)[:,:n]
    z=centered[ix].mean(1).max(1)
    result['bootstrap'].append({'block_days':L,'replicates':B,'p_global':float((1+(z>=obs).sum())/(B+1))})
(root/'dev-selection-diagnostic.json').write_text(json.dumps(result,indent=2)+'\n')
print(result)
