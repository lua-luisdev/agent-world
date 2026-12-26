import hashlib, json, zipfile
from pathlib import Path
import numpy as np
import pandas as pd
from sklearn.preprocessing import StandardScaler
from sklearn.linear_model import LogisticRegression
from sklearn.pipeline import make_pipeline
from sklearn.metrics import brier_score_loss, log_loss, accuracy_score

ROOT=Path(__file__).resolve().parent
months=(ROOT/'months.txt').read_text().split()
assets=['BTCUSDT','ETHUSDT']
five=pd.Timedelta(minutes=5); thirty=pd.Timedelta(minutes=30)
data={}
manifest=[]
for asset in assets:
    frames=[]
    for month in months:
        path=ROOT/'data'/f'{asset}-5m-{month}.zip'
        digest=hashlib.sha256(path.read_bytes()).hexdigest()
        assert digest==(ROOT/'data'/(path.name+'.CHECKSUM')).read_text().split()[0]
        with zipfile.ZipFile(path) as f:
            assert len(f.namelist())==1
            frame=pd.read_csv(f.open(f.namelist()[0]),header=None)
        assert frame.shape[1]==12
        frame=frame.iloc[:,[0,1,2,3,4,5]]
        frame.columns=['ts','open','high','low','close','volume']
        unit='us' if frame.ts.iloc[0]>10**14 else 'ms'
        frame.index=pd.to_datetime(frame.ts,unit=unit,utc=True)
        start=pd.Timestamp(month+'-01',tz='UTC')
        expected=pd.date_range(start,start+pd.offsets.MonthBegin(1),freq='5min',inclusive='left')
        assert frame.index.equals(expected), (asset,month,len(frame),len(expected))
        assert np.isfinite(frame[['open','high','low','close','volume']]).all().all()
        assert (frame[['open','high','low','close']]>0).all().all()
        assert (frame.high>=frame[['open','close','low']].max(axis=1)).all()
        assert (frame.low<=frame[['open','close','high']].min(axis=1)).all()
        assert (frame.volume>=0).all()
        frames.append(frame.drop(columns='ts'))
        manifest.append({'asset':asset,'month':month,'rows':len(frame),'sha256':digest})
    data[asset]=pd.concat(frames)
    assert not data[asset].index.has_duplicates
assert data[assets[0]].index.equals(data[assets[1]].index)
idx=data[assets[0]].index
decision=idx[(idx.minute%30==0)]
features={}
for asset in assets:
    f=data[asset]
    # At decision t, bar starting t-5m is the latest completely closed bar.
    known=f.close.shift(1)
    log=np.log(known)
    r=log-log.shift(6)
    mean=log.rolling(288,min_periods=288).mean()
    std=log.rolling(288,min_periods=288).std()
    # Target obtained at t+35m, entry t+5m (one complete bar delay).
    ret=f.open.shift(-7)/f.open.shift(-1)-1
    features[asset]=pd.DataFrame({'mom':r,'meanrev':(log-mean)/std,'ret':ret,'state':(r>0).astype(int)}).loc[decision]
for a,b in [assets,assets[::-1]]:
    d=features[a]; own=d.mom; other=features[b].mom
    slope=(own.rolling(336,min_periods=336).cov(other)/other.rolling(336,min_periods=336).var()).shift(1)
    d['residual']=own-slope*other
    d['label']=(d.ret>0).astype(int)
    d.dropna(inplace=True)
    assert np.isfinite(d.to_numpy()).all()
models={'momentum':['mom'],'mean_reversion':['meanrev'],'residual':['residual'],'combined':['mom','meanrev','residual','state']}
names=['prevalence','markov']+list(models)
predictions=[]
for asset in assets:
    d=features[asset]
    for month in months[6:]:
        start=pd.Timestamp(month+'-01',tz='UTC')
        end=start+pd.offsets.MonthBegin()
        left=start-pd.offsets.MonthBegin(6)
        train=d[(d.index>=left)&(d.index+pd.Timedelta(minutes=35)<start)]
        test=d[(d.index>=start)&(d.index<end)&(d.index+pd.Timedelta(minutes=35)<end)]
        assert len(train)>1000 and len(test)>1000
        assert train.index.max()+pd.Timedelta(minutes=35)<test.index.min()
        y=train.label.astype(int); base=(y.sum()+1)/(len(y)+2)
        probs={'prevalence':np.full(len(test),base)}
        counts=train.groupby('state').label.agg(['sum','count'])
        transition=(counts['sum']+1)/(counts['count']+2)
        probs['markov']=test.state.map(transition).fillna(base).to_numpy()
        for name,cols in models.items():
            clf=make_pipeline(StandardScaler(),LogisticRegression(C=1,max_iter=2000,random_state=42))
            clf.fit(train[cols],y)
            probs[name]=clf.predict_proba(test[cols])[:,1]
        f=test[['label','ret']].copy()
        f['asset']=asset;f['month']=month
        for k,v in probs.items():f[k]=v
        predictions.append(f)
allpred=pd.concat(predictions).sort_index()
allpred.to_csv(ROOT/'predictions.csv',index_label='decision_utc')
def ci_blocks(d,model):
    delta=(d[model]-d.label)**2-(d.prevalence-d.label)**2
    daily=pd.DataFrame({'delta':delta}).groupby(delta.index.floor('D')).delta.agg(['sum','count'])
    rng=np.random.default_rng(20261225)
    ids=rng.integers(0,len(daily),(2000,len(daily)))
    rates=daily['sum'].to_numpy()[ids].sum(1)/daily['count'].to_numpy()[ids].sum(1)
    return [float(x) for x in np.quantile(rates,[.025,.975])]
def economic(ret,take,cost):
    net=np.where(take,ret-cost,0.)
    curve=np.r_[1,np.cumprod(1+net)]
    return {'trades':int(take.sum()),'gross_compound':float(np.prod(1+np.where(take,ret,0.))-1),'net_compound':float(curve[-1]-1),'max_drawdown':float((curve/np.maximum.accumulate(curve)-1).min())}
def scoring(d,model,ci=True):
    y=d.label.to_numpy();p=d[model].to_numpy()
    s={'n':len(y),'accuracy':float(accuracy_score(y,p>=.5)),'brier':float(brier_score_loss(y,p)),'logloss':float(log_loss(y,p,labels=[0,1])),'delta_brier':float(np.mean((p-y)**2-(d.prevalence.to_numpy()-y)**2))}
    if ci:s['day_block_ci']=ci_blocks(d,model)
    s['sim_10bp']=economic(d.ret.to_numpy(),p>=.55,.001)
    s['sim_20bp']=economic(d.ret.to_numpy(),p>=.55,.002)
    return s
results={'months':months,'manifest':manifest,'raw_rows':{a:len(data[a]) for a in assets},'assets':{},'monthly':{}}
for a in assets:
    f=allpred[allpred.asset==a]
    results['assets'][a]={n:scoring(f,n) for n in names}
    results['assets'][a]['no_action']=economic(f.ret.to_numpy(),np.zeros(len(f),dtype=bool),.001)
    start=f.index.min()+five;end=f.index.max()+five+thirty
    ff=data[a]; bhret=ff.open.loc[end]/ff.open.loc[start]-1
    prices=ff.open.loc[start:end].to_numpy(); bhcurve=prices/prices[0]*(1-.001); bhcurve=np.r_[1,bhcurve]
    results['assets'][a]['buy_hold']={'gross':float(bhret),'net_10bp_approx':float(bhcurve[-1]-1),'max_drawdown_approx':float((bhcurve/np.maximum.accumulate(bhcurve)-1).min())}
    results['monthly'][a]={m:{n:scoring(g,n,False) for n in names} for m,g in f.groupby('month')}
(ROOT/'results.json').write_text(json.dumps(results,indent=2))
for a,rs in results['assets'].items():
    print(a,results['raw_rows'][a])
    for name in names:
        v=rs[name]; e=v['sim_10bp'];print(name,'n',v['n'],'acc',round(v['accuracy'],4),'brier',round(v['brier'],5),'delta',round(v['delta_brier'],5),'CI',v['day_block_ci'],'trades',e['trades'],'net10',round(e['net_compound'],4),'dd',round(e['max_drawdown'],4),'net20',round(v['sim_20bp']['net_compound'],4))
    print('buy-hold',rs['buy_hold'])
