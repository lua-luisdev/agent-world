#!/usr/bin/env python3
"""Prospective, indicative-quote paper comparator; never an execution signal."""
import argparse
from datetime import datetime
from decimal import Decimal as D, ROUND_HALF_UP
import json
import sqlite3
from pathlib import Path

from scheduled_virtuals_risk_review import connect, DEFAULT_DB, start, observe, reconcile, report, outcome, timestamp

STAKES = [10000, 30000, 100000, 500000]  # kobo, four alternative scenarios
MARKETS = [('over_under_1_5','over_1_5'), ('over_under_2_5','over_2_5'),
           ('over_under_3_5','under_3_5'), ('over_under_4_5','under_4_5')]
POLICY = dict(version='accuracy-first-paper-comparator-v1', mode='indicative_paper_only',
              blend_market='0.75', minimum_probability='0.75', max_per_round=3,
              markets=MARKETS, stake_kobo=STAKES, cost_stress='0.02',
              qualification='unpromoted benchmark; no executable fill assumed; no real bets',
              tie_break='descending blended estimate, then event ID and market; distinct fixtures')
SCHEMA = """
CREATE TABLE IF NOT EXISTS paper_benchmark_runs (
 run_id TEXT PRIMARY KEY REFERENCES risk_review_runs(id), policy TEXT NOT NULL);
CREATE TABLE IF NOT EXISTS paper_benchmark_tickets (
 run_id TEXT NOT NULL REFERENCES paper_benchmark_runs(run_id),
 round_id TEXT NOT NULL, event_id TEXT NOT NULL, market TEXT NOT NULL,
 selection TEXT NOT NULL, odds TEXT NOT NULL, probability TEXT NOT NULL, committed_at TEXT NOT NULL,
 PRIMARY KEY(run_id,event_id),
 FOREIGN KEY(run_id,round_id) REFERENCES risk_review_rounds(run_id,round_id));
CREATE TABLE IF NOT EXISTS paper_benchmark_wagers (
 run_id TEXT NOT NULL, event_id TEXT NOT NULL, stake_kobo INTEGER NOT NULL,
 PRIMARY KEY(run_id,event_id,stake_kobo),
 FOREIGN KEY(run_id,event_id) REFERENCES paper_benchmark_tickets(run_id,event_id));
CREATE TABLE IF NOT EXISTS paper_benchmark_batches (
 run_id TEXT NOT NULL REFERENCES paper_benchmark_runs(run_id), round_id TEXT NOT NULL,
 committed_at TEXT NOT NULL, tickets INTEGER NOT NULL, PRIMARY KEY(run_id,round_id));
"""

def now():
    return datetime.now().astimezone().isoformat(timespec='seconds')

def initialize(db, run_id, at, minutes):
    db.executescript(SCHEMA)
    result=start(db,run_id,at,minutes)
    with db:
        db.execute('INSERT INTO paper_benchmark_runs VALUES(?,?)',(run_id,json.dumps(POLICY)))
    return dict(result, paper_benchmark=POLICY)

def commit(db,run_id,snap):
    # Capture time is wall-clock, never backdated. Register tickets only on a fresh, complete round.
    at=timestamp(now())
    close=timestamp(snap['closes_at'])
    if (close-at).total_seconds()<30:
        raise ValueError('less than 30 seconds remain for paper commitment')
    p=db.execute('SELECT policy FROM paper_benchmark_runs WHERE run_id=?',(run_id,)).fetchone()
    if not p: raise ValueError('paper comparator not pre-registered')
    policy=json.loads(p[0])
    record=observe(db,run_id,snap)
    candidates=[]
    for eid,m,s,o,league,proxy in db.execute('''SELECT event_id,market,selection,odds,probability,price_proxy
      FROM risk_review_forecasts WHERE run_id=? AND round_id=?''',(run_id,record['round_id'])):
        if [m,s] not in policy['markets']: continue
        a,b=D(league),D(proxy)
        w=D(policy['blend_market']); blend=w*b+(1-w)*a
        if min(a,b,blend)>=D(policy['minimum_probability']):
            candidates.append((blend,eid,m,s,o))
    seen=set(); selected=[]
    for prob,eid,m,s,o in sorted(candidates,key=lambda v:(-v[0],v[1],v[2])):
        if eid in seen: continue
        seen.add(eid);selected.append((run_id,record['round_id'],eid,m,s,o,str(prob)))
        if len(selected)==policy['max_per_round']: break
    committed=timestamp(now())
    if (close-committed).total_seconds()<30:
        raise ValueError('paper commitment window closed; forecasts only retained')
    with db:
        for row in selected:
            db.execute('INSERT INTO paper_benchmark_tickets VALUES(?,?,?,?,?,?,?,?)',(*row,committed.isoformat()))
            db.executemany('INSERT INTO paper_benchmark_wagers VALUES(?,?,?)',[(run_id,row[2],stake) for stake in policy['stake_kobo']])
        db.execute('INSERT INTO paper_benchmark_batches VALUES(?,?,?,?)',(run_id,record['round_id'],committed.isoformat(),len(selected)))
    return dict(record, indicative_paper_tickets=len(selected), alternative_wagers=len(selected)*len(policy['stake_kobo']),
                committed_at=committed.isoformat())

def summarize(db,run_id):
    p=db.execute('SELECT policy FROM paper_benchmark_runs WHERE run_id=?',(run_id,)).fetchone()
    if not p: raise ValueError('unknown paper run')
    policy=json.loads(p[0])
    rows=db.execute('''SELECT t.event_id,t.market,t.selection,t.odds,w.stake_kobo,r.home_goals,r.away_goals,t.round_id
      FROM paper_benchmark_tickets t JOIN paper_benchmark_wagers w USING(run_id,event_id)
      LEFT JOIN risk_review_results r USING(run_id,event_id)
      WHERE t.run_id=? ORDER BY CAST(t.round_id AS INTEGER),CAST(t.event_id AS INTEGER)''',(run_id,)).fetchall()
    scenarios=[]
    for stake in policy['stake_kobo']:
        selected=[r for r in rows if r[4]==stake]
        wins=losses=staked=gross=0
        rounds={}
        for _,m,s,o,_,h,a,round_id in selected:
            period=rounds.setdefault(round_id,dict(net=0,pending=0))
            if h is None: period["pending"]+=1
            if h is None: continue
            staked+=stake
            if outcome(m,s,h,a):
                wins+=1
                payout=int((D(stake)*D(o)).quantize(D('1'),rounding=ROUND_HALF_UP))
                gross+=payout;period["net"]+=payout-stake
            else:
                losses+=1;period["net"]-=stake
        net=gross-staked
        equity=peak=drawdown=0
        # Evaluate fully settled rounds in order; stop at the first incomplete round.
        for period in rounds.values():
            if period["pending"]: break
            equity+=period["net"];peak=max(peak,equity);drawdown=max(drawdown,peak-equity)
        scenarios.append(dict(stake_kobo=stake,tickets=len(selected),wins=wins,losses=losses,
           pending=len(selected)-wins-losses,committed_stake_kobo=len(selected)*stake,
           settled_stake_kobo=staked,gross_kobo=gross,net_kobo=net,maximum_round_drawdown_kobo=drawdown,
           win_rate=wins/(wins+losses) if wins+losses else None,
           roi=net/staked if staked else None,
           stressed_roi=net/staked-float(policy['cost_stress']) if staked else None))
    return dict(forecast_review=report(db,run_id), indicative_paper_scenarios=scenarios,
                caveat='Indicative-price simulations only, no executable fill or verified edge; alternative stakes are not cumulative.')

def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('--db',type=Path,default=DEFAULT_DB)
    sub=p.add_subparsers(dest='action',required=True)
    for cmd in ('start','observe','reconcile','report','finish'):
        a=sub.add_parser(cmd);a.add_argument('run_id')
        if cmd=='start': a.add_argument('--minutes',type=int,default=30)
        if cmd in ('observe','reconcile'):a.add_argument('input',type=Path)
    args=p.parse_args()
    try:
        with connect(args.db) as db:
            db.executescript(SCHEMA)
            if args.action=='start': result=initialize(db,args.run_id,now(),args.minutes)
            elif args.action=='observe': result=commit(db,args.run_id,json.loads(args.input.read_text()))
            else:
                if args.action=='reconcile': reconcile(db,args.run_id,json.loads(args.input.read_text()))
                if args.action=='finish':
                    r=report(db,args.run_id)
                    status='completed' if r['fixtures'] and r['fixtures']==r['settled_fixtures'] else 'incomplete'
                    with db: db.execute("UPDATE risk_review_runs SET status=? WHERE id=? AND status='active'",(status,args.run_id))
                result=summarize(db,args.run_id)
        print(json.dumps(result,indent=2))
    except (ValueError, KeyError, sqlite3.Error, OSError) as e:
        p.error(str(e))

if __name__=='__main__': main()
