"""Retrospective fixed-forecast, family-wise max-statistic null diagnostic."""
import hashlib, json
from pathlib import Path
import numpy as np
import pandas as pd
ROOT=Path(__file__).resolve().parent
src=ROOT/'predictions.csv'
expected='bcf68a0495980171799ad4a0f36d13f6bb811a48d815e1e6dccd90c452d92457'
assert hashlib.sha256(src.read_bytes()).hexdigest()==expected, 'different predictions'
d=pd.read_csv(src,parse_dates=['decision_utc'])
mods=['markov','momentum','mean_reversion','residual','combined']
cols={}
for asset in ['BTCUSDT','ETHUSDT']:
    s=d[d.asset==asset].copy()
    assert len(s)==8778 and not s.decision_utc.duplicated().any()
    days=s.decision_utc.dt.floor('D')
    for m in mods:
        v=(s.prevalence-s.label)**2-(s[m]-s.label)**2
        cols[asset+'_'+m]=v.groupby(days).mean()
x=pd.DataFrame(cols)
assert x.shape==(183,10) and x.notna().all().all()
X=x.to_numpy()
mu=X.mean(0)
obs=float(mu.max())
n=len(x)
centered=X-mu
res={'method':'paired daily equal-weight Brier loss improvement; circular moving-block centered max across 10 model-asset contrasts; retrospective; White-inspired, not exact published stationary bootstrap','forecast_csv_sha256':expected,'days':n,'comparisons':dict(zip(x.columns,mu.tolist())),'observed_max':obs,'best_descriptive':x.columns[int(mu.argmax())],'bootstrap':[]}
for L in (1,7,14):
    rng=np.random.default_rng(20261225+L)
    B=5000
    starts=rng.integers(0,n,size=(B,int(np.ceil(n/L))))
    idx=((starts[:,:,None]+np.arange(L))%n).reshape(B,-1)[:,:n]
    maxima=centered[idx].mean(1).max(1)
    res['bootstrap'].append({'block_days':L,'replicates':B,'p_global_add_one':float((1+(maxima>=obs).sum())/(B+1)),'null_max_95th_percentile':float(np.quantile(maxima,.95))})
(ROOT/'selection_diagnostic.json').write_text(json.dumps(res,indent=2)+'\n')
print(json.dumps(res,indent=2))
