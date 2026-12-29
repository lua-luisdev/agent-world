"""Offline research only. No account/venue client, order interface or fill claims."""
import argparse,hashlib,json,time
from pathlib import Path
import numpy as np
import pandas as pd
import pyarrow.parquet as pq
from sklearn.linear_model import LogisticRegression,Ridge
from sklearn.preprocessing import StandardScaler
from sklearn.ensemble import HistGradientBoostingClassifier,HistGradientBoostingRegressor
ROOT=Path(__file__).parent
ASSETS=['@107','@142'];LEADS=[0,1,3,5,15];HOLDS=[5,15];COSTS=[0,7,14,21];MODELS=['unconditional','linear','boosted']
FEATURES=['r1','r3','r5','r15','vol15','spread','imbalance'];SEED=20261226

def parse_book(levels,bid):
    if levels is None or len(levels)==0:return (np.nan,np.nan)
    try:
        px=np.array([float(l['px']) for l in levels]);sz=np.array([float(l['sz']) for l in levels])
        if not np.isfinite(px).all() or not np.isfinite(sz).all() or (px<=0).any() or (sz<=0).any():return (np.nan,np.nan)
        if (bid and not np.all(np.diff(px)<0)) or (not bid and not np.all(np.diff(px)>0)):return (np.nan,np.nan)
        return (px[0],sz[0])
    except (TypeError,ValueError,KeyError):return (np.nan,np.nan)

def read_period(phase):
    m=json.loads((ROOT/'manifest.json').read_text())['periods'][phase]
    raw=[];meta=[]
    for row in m:
        p=ROOT/'data'/f"{row['date']}.parquet";sha=hashlib.sha256(p.read_bytes()).hexdigest()
        if sha!=row['sha256']:raise ValueError('bad file checksum')
        q=pq.read_table(p,filters=[('coin','in',ASSETS)],columns=['coin','dex','time','block_time_ms','block_number','bids','asks']).to_pandas()
        if not (q.dex=='hyperliquid').all():raise ValueError('venue')
        event=pd.to_datetime(q.time,utc=True);block=pd.to_datetime(q.block_time_ms,unit='ms',utc=True)
        if (event.dt.floor('ms')!=block).any():raise ValueError('block time mismatch')
        q['minute']=event.dt.floor('min')
        date=pd.Timestamp(row['date'],tz='UTC')
        if not q.minute.between(date,date+pd.Timedelta(minutes=1439)).all():raise ValueError('outside day')
        if q.duplicated(['coin','minute']).any():raise ValueError('duplicate coin minute')
        b=[parse_book(x,True) for x in q.bids];a=[parse_book(x,False) for x in q.asks]
        q[['bid','bid_size']]=np.array(b);q[['ask','ask_size']]=np.array(a)
        invalid=(~np.isfinite(q[['bid','ask','bid_size','ask_size']]).all(axis=1))|(q.ask<q.bid)
        q.loc[invalid,['bid','ask','bid_size','ask_size']]=np.nan
        q=q.sort_values(['coin','minute'])
        if any((v.block_number.diff().dropna()<=0).any() for _,v in q.groupby('coin')):raise ValueError('block order')
        meta.append(dict(date=row['date'],rows=len(q),invalid=int(invalid.sum()),sha256=sha,by_coin=q.groupby('coin').size().to_dict()))
        raw.append(q[['coin','minute','bid','ask','bid_size','ask_size']])
    r=pd.concat(raw);start=pd.Timestamp(m[0]['date'],tz='UTC');end=pd.Timestamp(m[-1]['date'],tz='UTC')+pd.Timedelta(minutes=1439)
    index=pd.date_range(start,end,freq='min')
    out={a:r[r.coin==a].set_index('minute').drop(columns='coin').reindex(index) for a in ASSETS}
    return out,meta

def make_frame(q,lead,hold):
    mid=(q.bid+q.ask)*.5;log=np.log(mid)*1e4
    f=pd.DataFrame({f'r{k}':log.diff(k) for k in [1,3,5,15]},index=q.index)
    f['vol15']=log.diff().rolling(15,min_periods=15).std()
    f['spread']=(q.ask-q.bid)/mid*1e4
    f['imbalance']=(q.bid_size-q.ask_size)/(q.bid_size+q.ask_size)
    f=f.shift(lead+1)
    f['feature_mid']=mid.shift(lead+1)
    entry=q.ask.shift(-1);exit=q.bid.shift(-(hold+1))
    f['entry_return']=np.log(entry/f.feature_mid)*1e4
    f['gross']=(exit/entry-1)*1e4
    f['mid_return']=((mid.shift(-(hold+1))/mid.shift(-1))-1)*1e4
    f['pre_move']=((mid.shift(-1)/f.feature_mid)-1)*1e4
    f['check_ask']=q.ask;f['check_spread']=(q.ask-q.bid)/mid*1e4;f['check_depth']=q.ask*q.ask_size
    f['entry_depth_ok']=(entry*q.ask_size.shift(-1)>=100);f['exit_depth_ok']=(q.bid_size.shift(-(hold+1))>=100/entry)
    # Labels and check data are NEVER in FEATURES.
    return f.replace([np.inf,-np.inf],np.nan)

def fit(f,kind):
    y=f.gross.to_numpy();c=(y>14).astype(int);e=f.entry_return.to_numpy();x=f[FEATURES].to_numpy()
    if kind=='unconditional':
        return (float(c.mean()),float(y.mean()),float(e.mean()),float(np.quantile(np.abs(e-e.mean()),.9)))
    scaler=StandardScaler().fit(x);x=scaler.transform(x)
    if kind=='linear':
        clf=LogisticRegression(C=.1,max_iter=500).fit(x,c)
        reg=Ridge(alpha=10.).fit(x,y);ent=Ridge(alpha=10.).fit(x,e)
    else:
        opts=dict(max_iter=100,max_leaf_nodes=15,min_samples_leaf=50,l2_regularization=1.,random_state=SEED,early_stopping=False)
        clf=HistGradientBoostingClassifier(**opts).fit(x,c)
        reg=HistGradientBoostingRegressor(**opts).fit(x,y);ent=HistGradientBoostingRegressor(**opts).fit(x,e)
    width=float(np.quantile(np.abs(e-ent.predict(x)),.9));return scaler,clf,reg,ent,width

def forecast(f,m,kind):
    n=len(f)
    if kind=='unconditional':
        p,g,e,width=m;p=np.full(n,p);g=np.full(n,g);e=np.full(n,e)
    else:
        scaler,clf,reg,ent,width=m;x=scaler.transform(f[FEATURES].to_numpy())
        p=clf.predict_proba(x)[:,1];g=reg.predict(x);e=ent.predict(x)
    price=f.feature_mid.to_numpy()*np.exp(e/10000)
    return pd.DataFrame(dict(prob=p,pred_gross=g,forecast_entry=price,
           low=price*np.exp(-width/10000),high=price*np.exp(width/10000)),index=f.index)

def eval_rows(f,p,cost):
    initial=(p.prob.to_numpy()>=.55)&(p.pred_gross.to_numpy()>cost+2)
    ask=f.check_ask.to_numpy();entry=p.forecast_entry.to_numpy()
    residual=p.pred_gross.to_numpy()-np.maximum(0,(ask/entry-1)*1e4)
    check=(ask>=p.low.to_numpy())&(ask<=p.high.to_numpy())&(f.check_spread.to_numpy()<=10)&(f.check_depth.to_numpy()>=100)&(residual>cost+2)
    resolved=f.entry_depth_ok.to_numpy()&f.exit_depth_ok.to_numpy()
    return initial,initial&check,resolved
def stats(f,p,selected,resolved,cost):
    valid=selected&resolved;n=int(valid.sum());y=f.gross.to_numpy()-cost;miss=int((selected&~resolved).sum())
    return dict(eligible=len(f),selected=int(selected.sum()),resolved=n,unresolved=miss,
        coverage=float(selected.mean()),
        net_bps_per_resolved=float(y[valid].mean()) if n else None,
        net_bps_per_opportunity=float(y[valid].sum()/len(f)), # unknown contributions not estimated
        positive_fraction=float((y[valid]>0).mean()) if n else None)
def ci(x):
    r=np.random.default_rng(SEED);n=len(x)
    return np.quantile(x[r.integers(0,n,size=(5000,n))].mean(axis=1),[.025,.975]).tolist()
def evaluate_phase(train,test,phase):
    results={};detail={};coverage={};runtime={}
    combined={}
    for coin in ASSETS:
        q=train[coin];qq=test[coin]
        fs={(l,h):make_frame(qq,l,h) for l in LEADS for h in HOLDS}
        # Fix selection independently of comparison performance. Ex-post matched availability,
        # never use future outcome magnitude to gate. Report requested and matched sizes.
        requested=qq.index[(qq.index.minute%20)==0];valid=requested
        for f in fs.values():
            valid=valid.intersection(f.dropna().index)
        coverage[coin]={'requested':len(requested),'matched':len(valid),'missing':len(requested)-len(valid)}
        results[coin]={}
        for l in LEADS:
            for h in HOLDS:
                f=fs[l,h].loc[valid];t=make_frame(q,l,h).dropna()
                key=f'L{l}H{h}';results[coin][key]={}
                for kind in MODELS:
                    tic=time.perf_counter();model=fit(t,kind);p=forecast(f,model,kind)
                    runtime[f'{coin}:{key}:{kind}']=round(time.perf_counter()-tic,4)
                    y=f.gross.to_numpy()>14
                    row={'train_rows':len(t),'brier':float(np.mean((p.prob.to_numpy()-y)**2)),
                         'accuracy':float(np.mean((p.prob.to_numpy()>=.5)==y)),
                         'prevalence':float(y.mean()),'confidence90':int((p.prob>=.9).sum()),
                         'entry_check_range_coverage':float(((f.check_ask>=p.low)&(f.check_ask<=p.high)).mean()),
                         'costs':{}}
                    for cost in COSTS:
                        a,b,rv=eval_rows(f,p,cost)
                        row['costs'][str(cost)]={'early':stats(f,p,a,rv,cost),'revalidated':stats(f,p,b,rv,cost)}
                        if cost==14:
                            for arm,mask in [('early',a),('revalidated',b)]:
                                val=np.where(mask&rv,f.gross.to_numpy()-cost,0.)
                                combined.setdefault((key,kind,arm),[]).append(pd.DataFrame({'val':val,'selected':mask,'resolved':mask&rv,'unresolved':mask&~rv,'win':mask&rv&(f.gross.to_numpy()>cost)},index=f.index))
                    results[coin][key][kind]=row
    for (key,kind,arm),rows in combined.items():
        z=pd.concat(rows).sort_index();s=int(z.selected.sum());n=int(z.resolved.sum())
        detail.setdefault(key,{}).setdefault(kind,{})[arm]=dict(
            eligible=len(z),selected=s,resolved=n,unresolved=int(z.unresolved.sum()),net_per_opportunity=float(z.val.mean()),
            net_per_resolved=float(z.val.sum()/n) if n else None,positive_fraction=float(z.win.sum()/n) if n else None,
            daily={str(k.date()):float(v) for k,v in z.val.groupby(z.index.floor('D')).mean().items()})
    for key,kinds in detail.items():
        for kind,arms in kinds.items():
            for arm,row in arms.items():
                base=detail['L0'+key[key.index('H'):]][kind]['early']['daily']
                ids=list(row['daily']);a=np.array([row['daily'][k] for k in ids]);b=np.array([base[k] for k in ids])
                row['ci_vs_no_trade']=ci(a);row['ci_vs_immediate']=ci(a-b)
    return dict(phase=phase,coverage=coverage,per_asset=results,combined_primary_cost=detail,
                batch_fit_and_forecast_wall_seconds=runtime)

def main():
    ap=argparse.ArgumentParser();ap.add_argument('--phase',choices=['dev','test_a','test_b'],required=True);a=ap.parse_args()
    train,mt=read_period('train');data,m=read_period(a.phase)
    r=evaluate_phase(train,data,a.phase);r['manifest']=dict(train=mt,evaluation=m)
    (ROOT/f'{a.phase}-results.json').write_text(json.dumps(r,indent=2,allow_nan=False)+'\n')
if __name__=='__main__':main()
