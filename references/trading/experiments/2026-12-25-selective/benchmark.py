"""Research-only fixed models; no accounts/orders."""
import hashlib,json,zipfile,sys
from pathlib import Path
import numpy as np
import pandas as pd
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import log_loss
ROOT=Path(__file__).resolve().parent
MONTHS=['2021-12']+[f'2022-{i:02d}' for i in range(1,12)]
ASSETS=['BTCUSDT','ETHUSDT']
CLASSES=['DOWN','FLAT','UP']
MODELS=['prevalence','simple','rich']
H=pd.Timedelta(minutes=245)
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def read(months):
    data={};manifest=[]
    for asset in ASSETS:
        frames=[]
        for month in months:
            p=ROOT/'data'/f'{asset}-5m-{month}.zip'
            digest=sha(p);assert digest==Path(str(p)+'.CHECKSUM').read_text().split()[0]
            with zipfile.ZipFile(p) as z:
                assert len(z.namelist())==1
                f=pd.read_csv(z.open(z.namelist()[0]),header=None)
            assert f.shape[1]==12
            f.columns=['ts','open','high','low','close','volume','close_ts','quote_volume','trades','taker_base','taker_quote','ignore']
            f.index=pd.to_datetime(f.ts,unit='ms',utc=True)
            start=pd.Timestamp(month+'-01',tz='UTC')
            expected=pd.date_range(start,start+pd.offsets.MonthBegin(),freq='5min',inclusive='left')
            assert f.index.is_unique and f.index.is_monotonic_increasing and f.index.isin(expected).all()
            invalid=int((f.close_ts!=f.ts+299999).sum());f=f[f.close_ts==f.ts+299999]
            k=f[['open','high','low','close','volume','quote_volume','trades','taker_base','taker_quote']]
            assert np.isfinite(k).all().all()
            assert (k[['open','high','low','close']]>0).all().all()
            assert (k.high>=k[['open','low','close']].max(axis=1)).all() and (k.low<=k[['open','high','close']].min(axis=1)).all()
            assert (k[['volume','quote_volume','trades','taker_base','taker_quote']]>=0).all().all()
            assert (k.taker_base<=k.volume+1e-7).all() and (k.taker_quote<=k.quote_volume+1e-4).all()
            assert (k.trades==k.trades.astype(int)).all()
            frames.append(k.reindex(expected))
            manifest.append(dict(asset=asset,month=month,rows=len(f)+invalid,invalid_closes=invalid,missing=len(expected)-len(f),sha256=digest))
        data[asset]=pd.concat(frames)
    assert data[ASSETS[0]].index.equals(data[ASSETS[1]].index)
    return data,manifest
def features(data):
    out={}
    idx=data[ASSETS[0]].index
    for a in ASSETS:
        f=data[a];k=f.shift(1);l=np.log(k.close);r=l.diff()
        x=pd.DataFrame(index=idx)
        for n in (1,6,12,48,288):x[f'r{n}']=l-l.shift(n)
        x['meanrev']=(l-l.rolling(288).mean())/l.rolling(288).std()
        x['state']=(x.r6>0).astype(int)
        for n in (6,48):x[f'vol{n}']=r.rolling(n).std()
        x['range6']=np.log(k.high/k.low).rolling(6).mean()
        for n in (6,48):
            vol=k.volume.rolling(n).sum()
            x[f'flow{n}']=(2*k.taker_base.rolling(n).sum()-vol)/vol.where(vol>0)
        for n in ('quote_volume','trades'):
            v=np.log1p(k[n].rolling(6).sum())
            x[n+'z']=(v-v.rolling(2016).mean())/v.rolling(2016).std()
        h=idx.hour+idx.minute/60
        x['hsin']=np.sin(2*np.pi*h/24);x['hcos']=np.cos(2*np.pi*h/24)
        x['ret']=f.open.shift(-49)/f.open.shift(-1)-1
        # 2016-bar z-score includes initial six-bar rolling sum. Require full 2023 past bars and future complete.
        x['complete']=k.open.rolling(2023).count().eq(2023)&f.open.rolling(50).count().shift(-49).eq(50)
        out[a]=x
    for a,b in (ASSETS,ASSETS[::-1]):
        x=out[a];own=x.r6;other=out[b].r6
        slope=(own.rolling(2016).cov(other)/other.rolling(2016).var()).shift(1)
        x['othermom']=other;x['residual']=own-slope*other
    complete=out[ASSETS[0]].complete & out[ASSETS[1]].complete
    for a in ASSETS:
        x=out[a].loc[(idx.hour%4==0)&(idx.minute==0)&complete].copy()
        x['label']=np.select([x.ret<=-.005,x.ret>=.005],[0,2],default=1)
        x.replace([np.inf,-np.inf],np.nan,inplace=True)
        out[a]=x.drop(columns='complete').dropna()
    common=out[ASSETS[0]].index.intersection(out[ASSETS[1]].index)
    return {a:out[a].loc[common] for a in ASSETS}
SIMPLE=['r6','meanrev','state']
RICH=SIMPLE+['r1','r12','r48','r288','vol6','vol48','range6','flow6','flow48','quote_volumez','tradesz','othermom','residual','hsin','hcos']
def pred(data,phase):
    records=[]
    start,end=('2022-06-01','2022-09-01') if phase=='dev' else ('2022-09-01','2022-12-01')
    start,end=[pd.Timestamp(t,tz='UTC') for t in (start,end)]
    training_end=pd.Timestamp('2022-06-01',tz='UTC')
    for a,x in data.items():
        tr=x[x.index+H<training_end];te=x[(x.index>=start)&(x.index+H<end)]
        assert len(tr)>800 and len(te)>400
        assert tr.index.max()+H<te.index.min()
        p=(np.bincount(tr.label,minlength=3)+1)/(len(tr)+3)
        outputs={'prevalence':np.tile(p,(len(te),1))}
        for name,cols in [('simple',SIMPLE),('rich',RICH)]:
            model=make_pipeline(StandardScaler(),LogisticRegression(C=1,max_iter=2000,random_state=42))
            model.fit(tr[cols],tr.label)
            outputs[name]=model.predict_proba(te[cols])
            assert np.array_equal(model[-1].classes_,np.arange(3))
        f=te[['label','ret']].copy();f['asset']=a
        for name,values in outputs.items():
            assert np.allclose(values.sum(axis=1),1)
            for i in range(3):f[name+str(i)]=values[:,i]
        records.append(f)
    return pd.concat(records).sort_index()
def probs(f,m):return f[[m+str(i) for i in range(3)]].to_numpy()
def chosen(f,m):
    p=probs(f,m);pick=np.argmax(p,axis=1)
    return pick,p[np.arange(len(f)),pick]
def ratio_ci(f,num,den):
    temp=pd.DataFrame({'num':num,'den':den},index=f.index)
    days=temp.groupby(temp.index.floor('D')).sum()
    days=days.reindex(pd.date_range(days.index.min(),days.index.max(),freq='D'),fill_value=0)
    a,b=days.num.to_numpy(),days.den.to_numpy();n=len(a);res=[]
    for L in (1,7,14):
        rng=np.random.default_rng(20261225+L)
        ix=((rng.integers(0,n,size=(5000,int(np.ceil(n/L))))[:,:,None]+np.arange(L))%n).reshape(5000,-1)[:,:n]
        summed=b[ix].sum(1);valid=summed>0
        z=a[ix].sum(1)[valid]/summed[valid]
        res.append(dict(block_days=L,interval=np.quantile(z,[.025,.975]).tolist() if len(z)>0 else None,valid_replicates=int(valid.sum())))
    return res
def simple_metrics(f,m):
    p=probs(f,m);y=f.label.to_numpy();pick,conf=chosen(f,m);loss=((p-np.eye(3)[y])**2).sum(1)
    bins=[]
    for lo in np.arange(0,1,.1):
        i=np.minimum((conf*10).astype(int),9)==round(lo*10)
        if i.any():bins.append(dict(lower=round(float(lo),1),n=int(i.sum()),mean_conf=float(conf[i].mean()),hit_rate=float((y[i]==pick[i]).mean())))
    return dict(brier=float(loss.mean()),logloss=float(log_loss(y,p,labels=[0,1,2])),accuracy=float((y==pick).mean()),reliability=bins)
def selection(f,m,t):
    pick,conf=chosen(f,m);y=f.label.to_numpy();mask=(pick!=1)&(conf>=t)
    hit=mask&(pick==y);n=int(mask.sum())
    r={'threshold':float(t),'n':n,'coverage':float(mask.mean()),'hits':int(hit.sum()),'accuracy':float(hit.sum()/n) if n else None,
       'accuracy_ci':ratio_ci(f,hit.astype(int),mask.astype(int)) if n else None,'directions':{}}
    for d in (0,2):
        sub=mask&(pick==d);count=int(sub.sum())
        r['directions'][CLASSES[d]]={'n':count,'hits':int((sub&hit).sum()),'accuracy':float((sub&hit).sum()/count) if count else None}
    r['matched_controls']={k:float((chosen(f,k)[0][mask]==y[mask]).mean()) if n else None for k in MODELS}
    take=mask&(pick==2);ret=f.ret.to_numpy()
    r['up_only_count']=int(take.sum());r['mean_net_bp_all_events']={}
    for cost in (.001,.002):
        net=np.where(take,ret-cost,0)*10000
        r['mean_net_bp_all_events'][str(round(cost*10000))]={'mean':float(net.mean()),'ci':ratio_ci(f,net,np.ones(len(f)))}
    return r
def report(f,cutoffs):
    y=f.label.to_numpy()
    res={'n':len(f),'class_counts':dict(zip(CLASSES,np.bincount(y,minlength=3).astype(int).tolist())),'models':{}}
    for m in MODELS:
        res['models'][m]=simple_metrics(f,m)
        if m in cutoffs:
            res['models'][m]['selections']={str(t):selection(f,m,t) for t in (.6,.7,.8,.9)}
            res['models'][m]['selections']['dev_top_decile']=selection(f,m,cutoffs[m])
    delta=((probs(f,'simple')-np.eye(3)[y])**2).sum(1)-((probs(f,'rich')-np.eye(3)[y])**2).sum(1)
    res['relative_brier_gain_vs_simple']=float(delta.mean()/res['models']['simple']['brier'])
    res['paired_brier_delta_ci']=ratio_ci(f,delta,np.ones(len(f)))
    return res
def main():
    phase=sys.argv[1];assert phase in ('dev','holdout')
    lock=ROOT/'lock.json';hashes={k:sha(ROOT/k) for k in ['benchmark.py','protocol.md','download.py']}
    if phase=='holdout':
        config=json.loads(lock.read_text());assert config['hashes']==hashes
    else:assert not lock.exists()
    months=MONTHS[:9] if phase=='dev' else MONTHS
    data,manifest=read(months);f=pred(features(data),phase)
    if phase=='dev':
        cuts={}
        for m in ('simple','rich'):
            pick,confidence=chosen(f,m)
            cuts[m]=float(np.quantile(confidence[pick!=1],.9)) if (pick!=1).any() else 1.0
        config={'hashes':hashes,'cutoffs':cuts,'dev_manifest':manifest}
        lock.write_text(json.dumps(config,indent=2)+'\n')
    else:assert manifest[:9]==config['dev_manifest'][:9] and [x for x in manifest if x['month'] in MONTHS[:9]]==config['dev_manifest']
    result={'phase':phase,'manifest':manifest,'cutoffs':config['cutoffs'],'metrics':{k:report(x,config['cutoffs']) for k,x in [('pooled',f)]+[(a,f[f.asset==a]) for a in ASSETS]}}
    (ROOT/f'{phase}-results.json').write_text(json.dumps(result,indent=2,allow_nan=False)+'\n')
    for k,v in result['metrics'].items():
        print(k,v['n'],v['class_counts'],v['relative_brier_gain_vs_simple'])
        for m in MODELS:
            a=v['models'][m];print(m,a['brier'],a['accuracy'])
            for t,s in a.get('selections',{}).items():print(t,s['n'],s['accuracy'],s['coverage'])
if __name__=='__main__':main()
