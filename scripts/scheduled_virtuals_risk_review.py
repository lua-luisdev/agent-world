#!/usr/bin/env python3
"""Frozen, read-only decision diagnostics and prospective Scheduled Virtuals review.

No sportsbook actions or wagers; recorded quotes are observations, not fills.
"""
import argparse
from collections import defaultdict
from datetime import datetime, timedelta, timezone
from decimal import Decimal, InvalidOperation
from hashlib import sha256
import json
import math
from pathlib import Path
import sqlite3
from statistics import mean, stdev

from replay_scheduled_virtuals import timestamp, scores

ROOT = Path(__file__).resolve().parents[1]
DEFAULT_DB = ROOT / '.local/sportybet-hourly-sessions.sqlite3'
D = Decimal
MARKETS = {'match_result': ('home', 'draw', 'away')}
for line in ('1_5', '2_5', '3_5', '4_5'):
    MARKETS['over_under_' + line] = ('over_' + line, 'under_' + line)
KEYS = [(market, selection) for market, selections in MARKETS.items() for selection in selections]
VERSION = 'risk-review-v1'
SCHEMA = '''
CREATE TABLE IF NOT EXISTS risk_review_runs (
    id TEXT PRIMARY KEY, started_at TEXT NOT NULL, cutoff_at TEXT NOT NULL,
    baseline TEXT NOT NULL, policy TEXT NOT NULL, status TEXT NOT NULL
);
CREATE TABLE IF NOT EXISTS risk_review_rounds (
    run_id TEXT NOT NULL REFERENCES risk_review_runs(id), round_id TEXT NOT NULL,
    week INTEGER NOT NULL, observed_at TEXT NOT NULL, closes_at TEXT NOT NULL,
    source TEXT NOT NULL, PRIMARY KEY(run_id,round_id)
);
CREATE TABLE IF NOT EXISTS risk_review_forecasts (
    run_id TEXT NOT NULL, round_id TEXT NOT NULL, event_id TEXT NOT NULL,
    home TEXT NOT NULL, away TEXT NOT NULL, market TEXT NOT NULL, selection TEXT NOT NULL,
    odds TEXT NOT NULL, probability TEXT NOT NULL, lower_scenario TEXT NOT NULL,
    price_proxy TEXT NOT NULL, stressed_roi TEXT NOT NULL, decision TEXT NOT NULL,
    reasons TEXT NOT NULL, PRIMARY KEY(run_id,event_id,market,selection),
    FOREIGN KEY(run_id,round_id) REFERENCES risk_review_rounds(run_id,round_id)
);
CREATE TABLE IF NOT EXISTS risk_review_results (
    run_id TEXT NOT NULL REFERENCES risk_review_runs(id), event_id TEXT NOT NULL,
    home_goals INTEGER NOT NULL, away_goals INTEGER NOT NULL, observed_at TEXT NOT NULL,
    source TEXT NOT NULL, PRIMARY KEY(run_id,event_id)
);
'''


def connect(path):
    # Do not create a new empty file if the research journal was mislocated.
    if not Path(path).is_file():
        raise ValueError('existing hourly research database required')
    db = sqlite3.connect(path)
    db.execute('PRAGMA foreign_keys=ON')
    db.executescript(SCHEMA)
    return db


def outcome(market, selection, h, a):
    if market == 'match_result':
        return selection == ('home' if h > a else 'away' if a > h else 'draw')
    side, threshold = selection.split('_', 1)
    line = D(threshold.replace('_', '.'))
    return h + a > line if side == 'over' else h + a < line


def freeze_baseline(db, started_at):
    """Only historical completed paper sessions and results available before start."""
    start = timestamp(started_at)
    rows = db.execute('''SELECT s.id,f.event_id,f.week,r.home_goals,r.away_goals,r.recorded_at
        FROM sessions s JOIN fixtures f ON f.session_id=s.id
        JOIN results r ON r.session_id=f.session_id AND r.event_id=f.event_id
        WHERE s.status='completed' AND s.mode='paper' AND s.league='England'
        ORDER BY s.id,f.event_id''').fetchall()
    rows = [row for row in rows if timestamp(row[-1]) < start]
    # A repeated provider event is not fresh independent training evidence.
    seen, rounds = {}, defaultdict(list)
    for sid, eid, week, h, a, recorded in rows:
        if eid in seen:
            if seen[eid] != (h, a):
                raise ValueError('conflicting historical fixture results')
            continue
        seen[eid] = (h, a)
        # Current England event IDs are numeric; blocks of ten identify the
        # captured round, including season reuse of week numbers.
        if not eid.isdecimal():
            raise ValueError('noncanonical historical fixture ID')
        rounds[(sid, week, (int(eid)-1)//10)].append((h, a))
    complete = [rs for rs in rounds.values() if len(rs) == 10]
    samples = [r for rs in complete for r in rs]
    if not samples:
        raise ValueError('no complete historical rounds before start')
    estimates = {}
    for market, selection in KEYS:
        values = [sum(outcome(market,selection,h,a) for h,a in rs)/len(rs) for rs in complete]
        prior = D(1) / len(MARKETS[market])
        prob = (D(sum(outcome(market,selection,h,a) for h,a in samples)) + prior * 2) / (len(samples)+2)
        # Approximate round-clustered sensitivity, not a certified confidence bound;
        # adjacent rounds may themselves be dependent.
        lower = max(0, mean(values) - 1.96 * stdev(values)/math.sqrt(len(values))) if len(values)>1 else 0
        estimates[market+'|'+selection] = {'probability':str(prob), 'lower_scenario':str(D(str(lower)))}
    return {'n':len(samples),'rounds':len(complete),'source_hash':sha256(json.dumps(rows).encode()).hexdigest(),
            'estimates':estimates,'method':'smoothed league frequencies; round-clustered approximate downside scenario'}


def policy():
    return {'version':VERSION,'mode':'forecast_only','promoted':False,
            'cost_stress':'0.02','minimum_stressed_roi':'0.02','minimum_rounds':100,
            'max_quote_age_seconds':120,'min_review_seconds':30,
            'paper_budget_minor':0,'selection_limit_per_fixture':1,
            'qualification':'no entry until independent prospective promotion and verified contemporaneous open quote',
            'cost_note':'illustrative 2% of stake stress, not a verified operator fee',
            'evaluation':'all eleven forecast outcomes per fixture; matched league vs indicative price proxy; no strategy ROI without precommitted paper wagers'}


def start(db, run_id, start_at, minutes, *, received_at=None):
    started = timestamp(start_at)
    if not 1 <= minutes <= 60:
        raise ValueError('duration must be 1–60 minutes')
    received = received_at if received_at is not None else datetime.now(timezone.utc)
    if not timedelta(0) <= received - started <= timedelta(seconds=policy()["max_quote_age_seconds"]):
        raise ValueError("prospective session start must be current")
    cutoff = started + timedelta(minutes=minutes)
    baseline, rules = freeze_baseline(db,start_at),policy()
    with db:
        db.execute('INSERT INTO risk_review_runs VALUES(?,?,?,?,?,?)',
                   (run_id,started.isoformat(),cutoff.isoformat(),json.dumps(baseline),json.dumps(rules),'active'))
    return {'run_id':run_id,'start':started.isoformat(),'cutoff':cutoff.isoformat(),'training_fixtures':baseline['n'],
            'training_rounds':baseline['rounds'],'policy':rules}


def evaluate_quote(probability, lower, odds, rules, verified_open=False):
    odds = D(str(odds)); p=D(probability); lo=D(lower)
    if not odds.is_finite() or odds<=1 or not 0 <= lo <= 1 or not 0 <= p <= 1:
        raise ValueError('invalid odds or probability')
    stress = min(p,lo)*odds - 1 - D(rules['cost_stress'])
    reasons=[]
    if not verified_open: reasons.append('unverified_open_quote_or_settlement_terms')
    if not rules['promoted']: reasons.append('no_independently_promoted_model')
    if stress < D(rules['minimum_stressed_roi']): reasons.append('insufficient_stressed_return')
    # This research workflow does not create or size wagers.
    reasons.append('forecast_only_policy')
    return str(stress), 'pass', reasons


def observe(db, run_id, snap, *, received_at=None):
    row=db.execute('SELECT started_at,cutoff_at,baseline,policy,status FROM risk_review_runs WHERE id=?',(run_id,)).fetchone()
    if row is None or row[-1]!='active': raise ValueError('active run required')
    start_at,cutoff,baseline,rules,_=row
    baseline=json.loads(baseline); rules=json.loads(rules)
    at=timestamp(snap['observed_at']); close=timestamp(snap['closes_at'])
    if not timestamp(start_at)<=at<close<=timestamp(cutoff):
        raise ValueError('observation outside prescribed session or closing window')
    received = received_at if received_at is not None else datetime.now(timezone.utc)
    if not timedelta(0) <= received - at <= timedelta(seconds=rules['max_quote_age_seconds']):
        raise ValueError('stale or future observation timestamp')
    if (close-received).total_seconds()<rules['min_review_seconds']:
        raise ValueError('insufficient time to review')
    if len(snap['fixtures'])!=10 or len({f['id'] for f in snap['fixtures']})!=10:
        raise ValueError('complete unique ten-fixture round required')
    if any(not str(f['id']).isdecimal() for f in snap['fixtures']):
        raise ValueError('canonical numeric fixture IDs required')
    ids=sorted(int(f['id']) for f in snap['fixtures'])
    if ids!=list(range(ids[0],ids[0]+10)):
        raise ValueError('nonconsecutive fixture IDs')
    if not isinstance(snap['week'],int) or not 1<=snap['week']<=38 or not snap['source'].strip():
        raise ValueError('invalid week or source')
    round_id=str(ids[0])
    prepared=[]
    for f in snap['fixtures']:
        if not f['home'] or not f['away'] or f['home']==f['away'] or len(f['odds'])!=len(KEYS):
            raise ValueError('invalid fixture or incomplete quote set')
        odds=[D(str(x)) for x in f['odds']]
        if any(not x.is_finite() or x<=1 for x in odds):
            raise ValueError('invalid decimal quote')
        by=defaultdict(dict)
        for (m,s),o in zip(KEYS,odds): by[m][s]=o
        for (m,s),o in zip(KEYS,odds):
            key=m+'|'+s; est=baseline['estimates'][key]
            proxy=(1/o)/sum(1/v for v in by[m].values())
            stress,verdict,reasons=evaluate_quote(est['probability'],est['lower_scenario'],o,rules)
            prepared.append((run_id,round_id,str(f['id']),f['home'],f['away'],m,s,str(o),
                est['probability'],est['lower_scenario'],str(proxy),stress,verdict,json.dumps(reasons)))
    with db:
        db.execute('INSERT INTO risk_review_rounds VALUES(?,?,?,?,?,?)',(run_id,round_id,snap['week'],at.isoformat(),close.isoformat(),snap['source']))
        db.executemany('INSERT INTO risk_review_forecasts VALUES(?,?,?,?,?,?,?,?,?,?,?,?,?,?)',prepared)
    return {'round_id':round_id,'week':snap['week'],'fixtures':10,'forecasts':len(prepared),'passes':len(prepared),'qualified':0}


def reconcile(db,run_id,snap):
    recorded=timestamp(snap['observed_at'])
    if not snap['source'].strip(): raise ValueError('result provenance required')
    prepared=[]
    for r in snap['results']:
        f=db.execute('''SELECT f.home,f.away,d.closes_at FROM risk_review_forecasts f
           JOIN risk_review_rounds d USING(run_id,round_id)
           WHERE f.run_id=? AND f.event_id=? LIMIT 1''',(run_id,str(r['id']))).fetchone()
        if not f or tuple(f[:2])!=(r['home'],r['away']) or recorded<=timestamp(f[2]):
            raise ValueError('result unmatched or observed before close')
        if any(type(r[k]) is not int or r[k]<0 for k in ('home_goals','away_goals')):
            raise ValueError('invalid final score')
        prepared.append((run_id,str(r['id']),r['home_goals'],r['away_goals'],recorded.isoformat(),snap['source']))
    with db:
        for row in prepared:
            existing=db.execute('SELECT home_goals,away_goals FROM risk_review_results WHERE run_id=? AND event_id=?',row[:2]).fetchone()
            if existing:
                if existing!=row[2:4]: raise ValueError('conflicting result requires correction review')
            else: db.execute('INSERT INTO risk_review_results VALUES(?,?,?,?,?,?)',row)
    return {'reconciled':len(prepared)}


def report(db,run_id):
    run=db.execute('SELECT started_at,cutoff_at,status,baseline FROM risk_review_runs WHERE id=?',(run_id,)).fetchone()
    if not run: raise ValueError('unknown run')
    rows=db.execute('''SELECT f.event_id,f.market,f.selection,f.odds,f.probability,f.price_proxy,
        f.decision,r.home_goals,r.away_goals FROM risk_review_forecasts f
        LEFT JOIN risk_review_results r USING(run_id,event_id) WHERE f.run_id=?''',(run_id,)).fetchall()
    matched=defaultdict(list)
    for eid,m,s,o,p,proxy,verdict,h,a in rows:
        if h is not None: matched[m].append((D(p),D(proxy),int(outcome(m,s,h,a))))
    return {'run_id':run_id,'start':run[0],'cutoff':run[1],'status':run[2],
            'fixtures':len({r[0] for r in rows}),'forecasts':len(rows),
            'settled_fixtures':len({r[0] for r in rows if r[-2] is not None}),
            'passes':sum(r[6]=='pass' for r in rows),'paper_entries':0,'real_entries_by_agent':0,
            'paper_roi':None,'maximum_paper_drawdown':0,
            'score_scope':'binary outcome-level diagnostic, complementary sides not independent; indicative price proxy, not verified no-vig',
            'by_market':{m:{'league':scores((p,y) for p,_,y in rs),'price_proxy':scores((q,y) for _,q,y in rs)} for m,rs in matched.items()}}


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--db',type=Path,default=DEFAULT_DB)
    sub=parser.add_subparsers(dest='action',required=True)
    for a in ('start','observe','reconcile','report','finish'):
        p=sub.add_parser(a);p.add_argument('run_id')
        if a=='start':p.add_argument('start_at');p.add_argument('--minutes',type=int,default=15)
        if a in ('observe','reconcile'):p.add_argument('input',type=Path)
    args=parser.parse_args()
    try:
        with connect(args.db) as db:
            if args.action=='start': result=start(db,args.run_id,args.start_at,args.minutes)
            elif args.action=='observe': result=observe(db,args.run_id,json.loads(args.input.read_text()))
            elif args.action=='reconcile': result=reconcile(db,args.run_id,json.loads(args.input.read_text()))
            elif args.action=='finish':
                result=report(db,args.run_id)
                status='completed' if result['settled_fixtures']==result['fixtures'] and result['fixtures'] else 'incomplete'
                with db: db.execute('UPDATE risk_review_runs SET status=? WHERE id=? AND status=\'active\'',(status,args.run_id))
                result=report(db,args.run_id)
            else: result=report(db,args.run_id)
        print(json.dumps(result,indent=2))
    except (ValueError,KeyError,TypeError,InvalidOperation,sqlite3.Error,OSError) as exc:
        parser.error(str(exc))


if __name__=='__main__': main()
