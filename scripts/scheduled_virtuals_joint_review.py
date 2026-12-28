#!/usr/bin/env python3
"""Prospective six-event joint accuracy diagnostic, not a wagering engine."""
import argparse
import json
import math
import sqlite3
from decimal import Decimal as D
from pathlib import Path
from datetime import datetime

from scheduled_virtuals_risk_review import DEFAULT_DB, connect, start, observe, reconcile, report, timestamp, outcome

POLICY = {
    'version': 'joint-accuracy-diagnostic-v1',
    'markets': 'all eleven captured outcomes, one per fixture',
    'ranking': 'descending minimum of frozen league estimate and indicative normalized market probability; decimal odds only break exact score ties',
    'lengths': [3,6],
    'target': 'unbroken six-event correctness; strict certainty gate',
    'qualification': 'forecast only; no wager or executable price; dependence unknown',
}
SCHEMA = """
CREATE TABLE IF NOT EXISTS joint_review_runs (
 run_id TEXT PRIMARY KEY REFERENCES risk_review_runs(id), policy TEXT NOT NULL
);
CREATE TABLE IF NOT EXISTS joint_review_groups (
 run_id TEXT NOT NULL REFERENCES joint_review_runs(run_id), round_id TEXT NOT NULL,
 committed_at TEXT NOT NULL, legs TEXT NOT NULL,
 PRIMARY KEY(run_id,round_id),
 FOREIGN KEY(run_id,round_id) REFERENCES risk_review_rounds(run_id,round_id)
);
"""

def now():
    return datetime.now().astimezone().isoformat(timespec='seconds')

def select_group(rows):
    # Linear pass, then sort at most ten distinct fixtures.
    best={}
    for eid,m,s,o,p,q in rows:
        score=min(D(p),D(q))
        cand=(score,D(o),eid,m,s,D(p),D(q))
        old=best.get(eid)
        if old is None or (-score,-D(o),m,s)<(-old[0],-old[1],old[3],old[4]):
            best[eid]=cand
    ranked=sorted(best.values(),key=lambda x:(-x[0],-x[1],int(x[2]),x[3],x[4]))[:6]
    if len(ranked)!=6:
        raise ValueError('six distinct fixture forecasts required')
    return [dict(id=eid,market=m,selection=s,odds=str(o),league=str(p),proxy=str(q),score=str(score))
            for score,o,eid,m,s,p,q in ranked]

def scenarios(legs):
    # Minimum of models is a diagnostic estimate, not a calibrated lower bound.
    p=[D(x['score']) for x in legs]
    return dict(independence_scenario=float(math.prod(p)),
                frechet_lower=float(max(D(0),sum(p)-len(p)+1)),
                frechet_upper=float(min(p)),
                strictly_certain=all(x==1 for x in p))

def initialize(db,rid,minutes):
    entry=start(db,rid,now(),minutes)
    with db:
        db.execute('INSERT INTO joint_review_runs VALUES(?,?)',(rid,json.dumps(POLICY)))
    return dict(entry,joint_policy=POLICY)

def capture(db,rid,snap):
    close=timestamp(snap['closes_at'])
    if (close-timestamp(now())).total_seconds()<30:
        raise ValueError('insufficient prospective capture time')
    rec=observe(db,rid,snap)
    legs=select_group(db.execute('''SELECT event_id,market,selection,odds,probability,price_proxy
        FROM risk_review_forecasts WHERE run_id=? AND round_id=?''',(rid,rec['round_id'])))
    at=timestamp(now())
    if (close-at).total_seconds()<30:
        raise ValueError('deadline passed; forecasts only retained')
    with db:
        db.execute('INSERT INTO joint_review_groups VALUES(?,?,?,?)',(rid,rec['round_id'],at.isoformat(),json.dumps(legs)))
    return dict(rec,groups=1,legs=6,qualified_wagers=0,scenario=scenarios(legs))

def summarize(db,rid):
    rows=db.execute('SELECT legs FROM joint_review_groups WHERE run_id=? ORDER BY committed_at',(rid,)).fetchall()
    results={eid:(h,a) for eid,h,a in db.execute('SELECT event_id,home_goals,away_goals FROM risk_review_results WHERE run_id=?',(rid,))}
    groups=[json.loads(row[0]) for row in rows]
    summaries=[]
    for n in POLICY['lengths']:
        wins=losses=pending=hits=resolved=0
        for group in groups:
            g=group[:n]
            y=[outcome(x['market'],x['selection'],*results[x['id']]) for x in g if x['id'] in results]
            hits+=sum(y);resolved+=len(y)
            if len(y)!=n: pending+=1
            elif all(y): wins+=1
            else: losses+=1
        summaries.append(dict(length=n,groups=len(groups),all_correct=wins,failed=losses,pending=pending,
            leg_accuracy=hits/resolved if resolved else None,whole_group_accuracy=wins/(wins+losses) if wins+losses else None,
            legs_correct=hits,legs_resolved=resolved))
    return dict(forecasts=report(db,rid),groups=summaries,qualified_wagers=0,roi=None,
                caveat='Overlapping three- and six-event groups; scenario probabilities not calibrated or established certainty. No fills or wagers.')

def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--db',type=Path,default=DEFAULT_DB)
    sub=parser.add_subparsers(dest='action',required=True)
    for cmd in ('start','observe','reconcile','report','finish'):
        p=sub.add_parser(cmd);p.add_argument('run_id')
        if cmd=='start': p.add_argument('--minutes',type=int,default=30)
        if cmd in ('observe','reconcile'):p.add_argument('input',type=Path)
    args=parser.parse_args()
    try:
        with connect(args.db) as db:
            db.executescript(SCHEMA)
            if args.action=='start': r=initialize(db,args.run_id,args.minutes)
            elif args.action=='observe':r=capture(db,args.run_id,json.loads(args.input.read_text()))
            else:
                if args.action=='reconcile':reconcile(db,args.run_id,json.loads(args.input.read_text()))
                if args.action=='finish':
                    r=report(db,args.run_id)
                    status='completed' if r['fixtures'] and r['settled_fixtures']==r['fixtures'] else 'incomplete'
                    db.execute("UPDATE risk_review_runs SET status=? WHERE id=? AND status='active'",(status,args.run_id))
                r=summarize(db,args.run_id)
        print(json.dumps(r,indent=2))
    except (ValueError,KeyError,sqlite3.Error,OSError) as e:parser.error(str(e))

if __name__=='__main__':main()
