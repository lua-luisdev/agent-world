"""Chronological earlier-history experiment. No orders or credentials."""
import argparse, hashlib, json, zipfile
from pathlib import Path
import numpy as np
import pandas as pd
from sklearn.preprocessing import StandardScaler
from sklearn.linear_model import LogisticRegression
from sklearn.ensemble import HistGradientBoostingClassifier
from sklearn.pipeline import make_pipeline
from sklearn.metrics import brier_score_loss, log_loss, accuracy_score

ROOT=Path(__file__).resolve().parent
MONTHS=['2022-12']+[f'2023-{i:02d}' for i in range(1,12)]
ASSETS=['BTCUSDT','ETHUSDT']
CANDS=['rich_logistic','regime_logistic','boosted','blend']
CONTROLS=['prevalence','markov','combined']
CHAMP={'BTCUSDT':'markov','ETHUSDT':'combined'}
HORIZON=240
FIVE=pd.Timedelta(minutes=5); EXIT=pd.Timedelta(minutes=HORIZON+5)
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def read(phase):
    months=MONTHS[:9] if phase=='dev' else MONTHS
    data={};manifest=[]
    for asset in ASSETS:
        frames=[]
        for month in months:
            p=ROOT/'data'/f'{asset}-5m-{month}.zip'
            check=sha(p);assert check==Path(str(p)+'.CHECKSUM').read_text().split()[0]
            with zipfile.ZipFile(p) as z:
                assert len(z.namelist())==1
                f=pd.read_csv(z.open(z.namelist()[0]),header=None)
            assert f.shape[1]==12
            f.columns=['ts','open','high','low','close','volume','close_ts','quote_volume','trades','taker_base','taker_quote','ignore']
            unit='us' if f.ts.iloc[0]>1e14 else 'ms'
            f.index=pd.to_datetime(f.ts,unit=unit,utc=True)
            start=pd.Timestamp(month+'-01',tz='UTC')
            expected=pd.date_range(start,start+pd.offsets.MonthBegin(),freq='5min',inclusive='left')
            assert not f.index.has_duplicates and f.index.difference(expected).empty and f.index.is_monotonic_increasing
            missing=len(expected.difference(f.index))
            features=f[['open','high','low','close','volume','quote_volume','trades','taker_base','taker_quote']]
            assert np.isfinite(features.to_numpy()).all()
            assert (features[['open','high','low','close']]>0).all().all()
            assert (features.high>=features[['open','low','close']].max(axis=1)).all()
            assert (features.low<=features[['open','high','close']].min(axis=1)).all()
            assert (features[['volume','quote_volume','trades','taker_base','taker_quote']]>=0).all().all()
            assert (features.taker_base<=features.volume+1e-7).all() and (features.taker_quote<=features.quote_volume+1e-4).all()
            assert (features.trades==features.trades.astype(int)).all()
            frames.append(features.reindex(expected));manifest.append(dict(asset=asset,month=month,rows=len(f),missing_bars=missing,sha256=check))
        data[asset]=pd.concat(frames)
        assert not data[asset].index.has_duplicates
    assert data[ASSETS[0]].index.equals(data[ASSETS[1]].index)
    return data,manifest

def feature(data):
    idx=data[ASSETS[0]].index
    decision=idx[((idx.hour*60+idx.minute)%HORIZON==0)]
    out={}
    for asset in ASSETS:
        f=data[asset]
        k=f.shift(1)
        log=np.log(k.close);r5=log.diff()
        mom=log-log.shift(6)
        x=pd.DataFrame(index=idx)
        for n in (1,6,12,48,288):x[f'r{n}']=log-log.shift(n)
        x['mom']=mom
        x['meanrev']=(log-log.rolling(288,min_periods=288).mean())/log.rolling(288,min_periods=288).std()
        x['state']=(mom>0).astype(int)
        for n in (6,48):x[f'vol{n}']=r5.rolling(n,min_periods=n).std()
        x['range6']=(np.log(k.high/k.low)).rolling(6,min_periods=6).mean()
        for n in (6,12,48):
            vol=k.volume.rolling(n,min_periods=n).sum()
            buy=k.taker_base.rolling(n,min_periods=n).sum()
            x[f'flow{n}']=(2*buy-vol)/vol.where(vol>0)
        for name in ('quote_volume','trades'):
            v=np.log1p(k[name].rolling(6,min_periods=6).sum())
            x[name+'z']=(v-v.rolling(2016,min_periods=2016).mean())/v.rolling(2016,min_periods=2016).std()
        hour=idx.hour+idx.minute/60
        x['hsin']=np.sin(2*np.pi*hour/24);x['hcos']=np.cos(2*np.pi*hour/24)
        end_index=HORIZON//5+1
        complete=f.open.notna().astype(int).rolling(end_index+1,min_periods=end_index+1).sum().shift(-end_index).eq(end_index+1)
        x['ret']=(f.open.shift(-(HORIZON//5+1))/f.open.shift(-1)-1).where(complete)
        out[asset]=x.loc[decision].copy()
    for a,b in (ASSETS,ASSETS[::-1]):
        d=out[a];own=d.mom;other=out[b].mom
        slope=(own.rolling(10080//HORIZON,min_periods=10080//HORIZON).cov(other)/other.rolling(10080//HORIZON,min_periods=10080//HORIZON).var()).shift(1)
        d['residual']=own-slope*other
        d['othermom']=other
        d['label']=(d.ret>0).astype(int)
        d.replace([np.inf,-np.inf],np.nan,inplace=True);d.dropna(inplace=True)
    # Common observation set for every variant.
    keep=out[ASSETS[0]].index.intersection(out[ASSETS[1]].index)
    return {a:out[a].loc[keep].copy() for a in ASSETS}

COLS=['r1','r6','r12','r48','r288','meanrev','residual','vol6','vol48','range6','flow6','flow12','flow48','quote_volumez','tradesz','othermom','hsin','hcos']
def logistic(tr,te,cols):
    m=make_pipeline(StandardScaler(),LogisticRegression(C=1,max_iter=2000,random_state=42))
    m.fit(tr[cols],tr.label)
    return m.predict_proba(te[cols])[:,1]
def forecasts(d,phase,selected=None):
    records=[]
    for asset,df in d.items():
        for month in (MONTHS[6:9] if phase=='dev' else MONTHS[6:]):
            start=pd.Timestamp(month+'-01',tz='UTC');end=start+pd.offsets.MonthBegin();left=start-pd.offsets.MonthBegin(6)
            tr=df[(df.index>=left)&(df.index+EXIT<start)].copy()
            te=df[(df.index>=start)&(df.index<end)&(df.index+EXIT<end)].copy()
            assert len(tr)>500 and len(te)>150
            assert tr.index.max()+EXIT<te.index.min()
            base=(tr.label.sum()+1)/(len(tr)+2)
            counts=tr.groupby('state').label.agg(['sum','count'])
            transition=(counts['sum']+1)/(counts['count']+2)
            p={'prevalence':np.full(len(te),base),'markov':te.state.map(transition).fillna(base).to_numpy(),'combined':logistic(tr,te,['mom','meanrev','residual','state'])}
            needed=CANDS if phase=='dev' else [selected]
            rich=None;boost=None
            if 'rich_logistic' in needed or 'blend' in needed:
                rich=logistic(tr,te,COLS)
                if 'rich_logistic' in needed:p['rich_logistic']=rich
            if 'regime_logistic' in needed:
                cut=tr.vol48.median()
                regcols=['reg']
                for z in (tr,te):
                    z['reg']=(z.vol48>cut).astype(int)
                    for k in ['r6','r48','flow6','flow48','residual']:
                        z[k+'_reg']=z[k]*z.reg
                regcols += [k+'_reg' for k in ['r6','r48','flow6','flow48','residual']]
                p['regime_logistic']=logistic(tr,te,COLS+regcols)
            if 'boosted' in needed or 'blend' in needed:
                gb=HistGradientBoostingClassifier(max_iter=100,max_leaf_nodes=7,min_samples_leaf=100,l2_regularization=1,learning_rate=.05,early_stopping=False,random_state=42)
                gb.fit(tr[COLS],tr.label);boost=gb.predict_proba(te[COLS])[:,1]
                if 'boosted' in needed:p['boosted']=boost
            if 'blend' in needed:p['blend']=(rich+boost)/2
            a=te[['label','ret']].copy();a['asset']=asset;a['month']=month
            for k,v in p.items():a[k]=v
            a['prior_champion']=p[CHAMP[asset]]
            records.append(a)
    pred=pd.concat(records).sort_index()
    assert pred.groupby('asset').size().nunique()==1
    return pred

def economic(ret,p,cost):
    take=p>=.55
    gross=np.prod(1+np.where(take,ret,0))-1
    net=np.where(take,ret-cost,0.)
    curve=np.r_[1,np.cumprod(1+net)]
    return {'positions':int(take.sum()),'gross':float(gross),'net':float(curve[-1]-1),'max_drawdown':float((curve/np.maximum.accumulate(curve)-1).min())}
def metric(f,k):
    y=f.label.to_numpy();p=f[k].to_numpy()
    bins=np.linspace(0,1,11);bi=np.minimum(np.digitize(p,bins)-1,9)
    reliability=[{'bin':int(i),'n':int((bi==i).sum()),'mean_p':float(p[bi==i].mean()),'positive_rate':float(y[bi==i].mean())} for i in np.unique(bi)]
    return {'n':len(y),'brier':float(brier_score_loss(y,p)),'logloss':float(log_loss(y,p,labels=[0,1])),'accuracy':float(accuracy_score(y,p>=.5)),'calibration_bins':reliability,'simulation_10bp':economic(f.ret.to_numpy(),p,.001),'simulation_20bp':economic(f.ret.to_numpy(),p,.002)}
def ci(f,k):
    delta=(f.prior_champion-f.label)**2-(f[k]-f.label)**2
    block=delta.groupby(delta.index.floor('D')).agg(['sum','count'])
    a=block['sum'].to_numpy();b=block['count'].to_numpy();n=len(a)
    res=[]
    for L in (1,7,14):
        rng=np.random.default_rng(20261225+L)
        ix=((rng.integers(0,n,size=(5000,int(np.ceil(n/L))))[:,:,None]+np.arange(L))%n).reshape(5000,-1)[:,:n]
        z=a[ix].sum(1)/b[ix].sum(1)
        res.append(dict(block_days=L,improvement_ci=[float(x) for x in np.quantile(z,[.025,.975])]))
    return res

def report(pred,phase,chosen):
    names=CONTROLS+(CANDS if phase=='dev' else [chosen])+['prior_champion']
    groups={'pooled':pred,**{a:pred[pred.asset==a] for a in ASSETS}}
    res={}
    for name,s in groups.items():
        # Pooled forecasts are correlated across assets; only probability scores pooled, not account returns.
        res[name]={}
        for k in names:
            m=metric(s,k)
            if name=='pooled':
                m.pop('simulation_10bp');m.pop('simulation_20bp')
            res[name][k]=m
        if phase=='holdout':
            b=res[name]['prior_champion']['brier'];v=res[name][chosen]['brier']
            res[name]['relative_brier_improvement']=(b-v)/b
            res[name]['paired_block_ci']=ci(s,chosen)
    return res

if __name__=='__main__':
    ap=argparse.ArgumentParser();ap.add_argument('phase',choices=['dev','holdout']);args=ap.parse_args()
    phase=args.phase
    lockpath=ROOT/f'h{HORIZON}-selection-lock.json'
    algo_sha=sha(Path(__file__))
    protocol_sha=sha(ROOT/'protocol.md')
    if phase=='dev':
        if lockpath.exists():raise SystemExit('Selection lock exists; do not overwrite it.')
        selected=None
    else:
        lock=json.loads(lockpath.read_text())
        assert lock['algo_sha256']==algo_sha and lock['protocol_sha256']==protocol_sha, 'locked code/protocol changed'
        selected=lock['selected']
        assert selected in CANDS
    data,manifest=read(phase);features=feature(data)
    pred=forecasts(features,phase,selected);rep=report(pred,phase,selected)
    if phase=='dev':
        ranking={k:rep['pooled'][k]['brier'] for k in CANDS}
        selected=sorted(ranking,key=lambda k:(ranking[k],k))[0]
        lockpath.write_text(json.dumps(dict(selected=selected,ranking=ranking,algo_sha256=algo_sha,protocol_sha256=protocol_sha,dev_source_months=MONTHS[:9]),indent=2)+'\n')
    output={'horizon_minutes':HORIZON,'phase':phase,'selected':selected,'manifest':manifest,'raw_rows':{a:int(data[a].open.notna().sum()) for a in ASSETS},'metrics':rep}
    (ROOT/(f'h{HORIZON}-'+phase+'-results.json')).write_text(json.dumps(output,indent=2)+'\n')
    pred.to_csv(ROOT/(f'h{HORIZON}-'+phase+'-predictions.csv'),index_label='decision_utc')
    print('phase',phase,'selected',selected)
    for s,ms in rep.items():
        print(s)
        for k in CONTROLS+(CANDS if phase=='dev' else [selected])+['prior_champion']:
            v=ms[k];print(k,'n',v['n'],'brier',round(v['brier'],6),'acc',round(v['accuracy'],4),'logloss',round(v['logloss'],6),'net10',round(v.get('simulation_10bp',{}).get('net',0),4),'positions',v.get('simulation_10bp',{}).get('positions','-'))
        if phase=='holdout':print('RELATIVE',ms['relative_brier_improvement'],'CIs',ms['paired_block_ci'])
