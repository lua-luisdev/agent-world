"""ECB reference-fixing conditional volatility benchmark; not execution or trading advice."""
from pathlib import Path
import argparse,json,hashlib
import pandas as pd
import numpy as np
from scipy.optimize import minimize
from scipy.special import gammaln
from scipy.stats import norm,t
from dateutil.easter import easter
ROOT=Path(__file__).parent
ASSETS=['USD','GBP','JPY']
MODELS=['unconditional','ewma','garch_normal','garch_t']
EVENTS=['touch_up','touch_down','terminal_up','terminal_down']
H=5;N=4096;SEED=20261226
def sha(path):return hashlib.sha256(path.read_bytes()).hexdigest()
def expected(start,end):
 days=pd.date_range(start,end,freq='B')
 holidays=set()
 for y in range(days[0].year,days[-1].year+1):
  holidays.update(pd.Timestamp(f'{y}-{m}-{d}') for m,d in [(1,1),(5,1),(12,25),(12,26)])
  e=pd.Timestamp(easter(y));holidays.update([e-pd.Timedelta(days=2),e+pd.Timedelta(days=1)])
 return days[~days.isin(holidays)]
def read_one(a,phase):
 p=ROOT/'data'/f'{a}-{phase}.csv';d=pd.read_csv(p)
 assert (d['KEY']==f'EXR.D.{a}.EUR.SP00.A').all()
 assert (d['FREQ']=='D').all() and (d['CURRENCY']==a).all() and (d['CURRENCY_DENOM']=='EUR').all()
 idx=pd.to_datetime(d.TIME_PERIOD)
 assert idx.is_unique and idx.is_monotonic_increasing
 start,end=('2010-01-01','2018-12-31') if phase=='dev' else ('2019-01-01','2021-11-30')
 exp=expected(start,end)
 holiday=(d.OBS_STATUS=='H')&d.OBS_VALUE.isna()&~idx.isin(exp)
 n_holiday=int(holiday.sum());n_raw=len(d);d=d.loc[~holiday].copy();idx=pd.to_datetime(d.TIME_PERIOD)
 if not pd.DatetimeIndex(idx).equals(exp):
  raise ValueError(f'{a} {phase} date-grid discrepancy: missing {exp.difference(idx).tolist()}, extra {pd.DatetimeIndex(idx).difference(exp).tolist()}')
 v=d.OBS_VALUE.to_numpy(float)
 assert np.isfinite(v).all() and (v>0).all() and (d.OBS_STATUS=='A').all()
 return pd.Series(v,index=idx,name=a),dict(asset=a,phase=phase,sha256=sha(p),rows=len(d),raw_rows=n_raw,holiday_placeholders=n_holiday,first=str(idx.min().date()),last=str(idx.max().date()))
def read(phase):
 data={};manifest=[]
 for a in ASSETS:
  x,m=read_one(a,'dev');manifest.append(m)
  if phase=='holdout':
   y,m=read_one(a,'holdout');manifest.append(m);x=pd.concat([x,y])
  data[a]=x
 f=pd.DataFrame(data);assert f.notna().all().all()
 return f,manifest
# Percent log-return units improve numerical conditioning; threshold = 1 log percent.
def varseq(r,omega,alpha,beta,vinit):
 v=np.empty(len(r)+1);v[0]=vinit
 for i,z in enumerate(r):v[i+1]=max(omega+alpha*z*z+beta*v[i],1e-10)
 return v
def fit(r,heavy):
 v0=np.var(r[:20]);assert v0>0
 def unpack(x):
  omega,alpha,f=x[:3];beta=.998-alpha;beta*=f
  return omega,alpha,beta
 def objective(x):
  w,a,b=unpack(x);v=varseq(r,w,a,b,v0)[:-1]
  if not heavy:return .5*np.mean(np.log(v)+r*r/v)
  df=x[3]
  # Student-t standardized to unit variance
  nll=-gammaln((df+1)/2)+gammaln(df/2)+.5*np.log(np.pi*(df-2)*v)+((df+1)/2)*np.log1p(r*r/(v*(df-2)))
  return nll.mean()
 x=[max(np.var(r)*.03,1e-5),.08,.9]+([8.] if heavy else [])
 bounds=[(1e-7,10.),(0,.997),(0,1)]+([(2.05,50.)] if heavy else [])
 opt=minimize(objective,x,method='L-BFGS-B',bounds=bounds,options={'maxiter':1000,'ftol':1e-12})
 assert opt.success,opt.message
 w,a,b=unpack(opt.x);return (w,a,b,float(opt.x[3]) if heavy else None,v0)
def model_forecast(r,origins,pars,model):
 w,a,b,df,v0=pars
 # origins indexes refer to fixing prices; r[i] is return ending at price i+1. At origin j, past r[:j].
 seq=varseq(r,w,a,b,v0);vstart=seq[origins]
 if model=='ewma':
  vhat=H*vstart
 else:
  expectation=vstart.copy();vhat=expectation.copy()
  for _ in range(H-1):
   expectation=w+(a+b)*expectation;vhat+=expectation
 # Independent seeded path draws common to each origin; Monte Carlo integration only.
 rng=np.random.default_rng(SEED)
 u=np.clip(rng.random((H,N)),1e-12,1-1e-12)
 shocks=(t.ppf(u,df)*np.sqrt((df-2)/df)) if df is not None else norm.ppf(u)
 pr=[]
 for v in vstart:
  variance=np.full(N,v);p=np.zeros(N);mx=np.zeros(N);mn=np.zeros(N)
  for z in shocks:
   dr=np.sqrt(variance)*z;p+=dr;mx=np.maximum(mx,p);mn=np.minimum(mn,p)
   variance=w+a*dr*dr+b*variance
  pr.append([(np.sum(e)+.5)/(N+1) for e in (mx>=1,mn<=-1,p>=1,p<=-1)])
  assert pr[-1][0]>=pr[-1][2] and pr[-1][1]>=pr[-1][3]
 return vhat,np.array(pr)
def outcome(logp,origins):
 rr=np.array([np.diff(logp[j:j+H+1]) for j in origins])
 path=np.cumsum(rr,axis=1);v=(rr**2).sum(1)
 labels=np.column_stack([path.max(1)>=1,path.min(1)<=-1,path[:,-1]>=1,path[:,-1]<=-1]).astype(int)
 assert ((labels[:,2]<=labels[:,0])&(labels[:,3]<=labels[:,1])).all()
 return v,labels
def index_origins(index,start,end):
 within=np.flatnonzero((index>=start)&(index<=end))
 return within[:-H:H]
def calc(data,phase):
 start,end=('2017-01-01','2018-12-31') if phase=='dev' else ('2019-01-01','2021-11-30')
 origins=index_origins(data.index,start,end);train=index_origins(data.index,'2010-01-01','2016-12-31')
 records=[]
 for asset in ASSETS:
  lp=np.log(data[asset].to_numpy())*100;r=np.diff(lp)
  stop=np.flatnonzero(data.index<='2016-12-31')[-1];tr=r[:stop]
  assert origins.min()>stop and train.max()+H<=stop
  actual,ys=outcome(lp,origins);trainvar,trainys=outcome(lp,train)
  f=pd.DataFrame({'asset':asset,'var':actual},index=data.index[origins])
  for i,event in enumerate(EVENTS):f[event]=ys[:,i]
  f['unconditional_var']=trainvar.mean()
  base=(trainys.sum(0)+.5)/(len(trainys)+1)
  for i,event in enumerate(EVENTS):f[f'unconditional_{event}']=base[i]
  for name,p in [('ewma',(0,.06,.94,None,np.var(tr[:20]))),('garch_normal',fit(tr,False)),('garch_t',fit(tr,True))]:
   vh,probs=model_forecast(r,origins,p,name)
   f[name+'_var']=vh
   for i,event in enumerate(EVENTS):f[f'{name}_{event}']=probs[:,i]
  records.append(f)
 return pd.concat(records).sort_index()
def metrics(f,m):
 v=f[m+'_var'].to_numpy();a=f['var'].to_numpy()
 qlike=np.log(v)+a/v
 res={'qlike':float(qlike.mean()),'mean_pred_var':float(v.mean()),'mean_actual_var':float(a.mean()),'events':{}}
 bs=[]
 for e in EVENTS:
  p=f[m+'_'+e].to_numpy();y=f[e].to_numpy();err=(p-y)**2;bs.append(err)
  bins=[]
  bi=np.minimum((10*p).astype(int),9)
  for k in np.unique(bi):
   mask=bi==k;bins.append({'bin':int(k),'n':int(mask.sum()),'avg_p':float(p[mask].mean()),'observed':float(y[mask].mean())})
  res['events'][e]={'brier':float(err.mean()),'logloss':float(-np.mean(y*np.log(p)+(1-y)*np.log1p(-p))),'calibration':bins}
 res['macro_brier']=float(np.array(bs).mean())
 return res,qlike,np.array(bs).mean(0)
def ci(f,delta):
 block=pd.Series(delta,index=f.index).groupby(level=0).mean().to_numpy();n=len(block)
 result=[]
 for L in (1,4,12):
  rng=np.random.default_rng(SEED+L)
  ix=((rng.integers(0,n,(5000,int(np.ceil(n/L))))[:,:,None]+np.arange(L))%n).reshape(5000,-1)[:,:n]
  result.append({'block_origins':L,'ci':np.quantile(block[ix].mean(1),[.025,.975]).tolist()})
 return result
def report(f):
 res={'n':len(f),'n_origins':len(f.index.unique()),'events':{e:int(f[e].sum()) for e in EVENTS},'both_touch':int((f.touch_up&f.touch_down).sum()),'models':{}}
 scores={}
 for m in MODELS:
  met,q,b=metrics(f,m);res['models'][m]=met;scores[m]=(q,b)
 res['paired']={}
 for model in ('garch_normal','garch_t'):
  for control in ('unconditional','ewma'):
   q=scores[control][0]-scores[model][0];b=scores[control][1]-scores[model][1]
   pair={'qlike_delta':float(q.mean()),'qlike_ci':ci(f,q),'macro_brier_delta':float(b.mean()),'macro_brier_ci':ci(f,b),'per_event':{}}
   for e in EVENTS:
    y=f[e].to_numpy();pm=f[model+'_'+e].to_numpy();pc=f[control+'_'+e].to_numpy()
    bd=(pc-y)**2-(pm-y)**2
    ld=(-y*np.log(pc)-(1-y)*np.log1p(-pc))-(-y*np.log(pm)-(1-y)*np.log1p(-pm))
    pair['per_event'][e]={'brier_delta':float(bd.mean()),'brier_ci':ci(f,bd),'logloss_delta':float(ld.mean()),'logloss_ci':ci(f,ld)}
   res['paired'][model+'_vs_'+control]=pair
 return res
def main():
 p=argparse.ArgumentParser();p.add_argument('phase',choices=['dev','holdout']);phase=p.parse_args().phase
 lock=ROOT/'lock.json';hashes={k:sha(ROOT/k) for k in ['protocol.md','benchmark.py','download.py']}
 if phase=='holdout':
  cfg=json.loads(lock.read_text());assert cfg['hashes']==hashes
 else:assert not lock.exists()
 data,manifest=read(phase)
 if phase=='holdout':assert [x for x in manifest if x['phase']=='dev']==cfg['manifest_dev']
 f=calc(data,phase)
 res={'phase':phase,'manifest':manifest,'metrics':{k:report(x) for k,x in [('pooled',f)]+[(a,f[f.asset==a]) for a in ASSETS]}}
 if phase=='dev':lock.write_text(json.dumps({'hashes':hashes,'manifest_dev':manifest},indent=2)+'\n')
 (ROOT/f'{phase}-results.json').write_text(json.dumps(res,indent=2,allow_nan=False)+'\n')
 for name,q in res['metrics'].items():
  print(name,q['n'],q['events'],q['both_touch'])
  for m,x in q['models'].items():print(m,'QLIKE',round(x['qlike'],5),'macro Brier',round(x['macro_brier'],5))
if __name__=='__main__':main()
