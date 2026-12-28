#!/usr/bin/env python3
"""Store SportyBet research decisions and wager history in a private SQLite journal."""
import argparse
from collections import Counter
from contextlib import closing
from datetime import datetime, timezone
from decimal import Decimal
import json
import os
from pathlib import Path
import sqlite3
import sys

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'agents-skills/skills/forecast-journal-and-calibration/scripts'))
from score_journal import label, read_journal, timestamp

DEFAULT_DB = ROOT / '.local/sportybet-journal.sqlite3'
TYPES = ('forecast', 'outcome', 'ticket', 'wager', 'settlement')
SCHEMA = """
CREATE TABLE IF NOT EXISTS records (
    sequence INTEGER PRIMARY KEY,
    id TEXT NOT NULL UNIQUE,
    kind TEXT NOT NULL CHECK (kind IN ('forecast','outcome','ticket','wager','settlement')),
    target_id TEXT,
    parent_id TEXT REFERENCES records(id),
    payload TEXT NOT NULL
);
CREATE INDEX IF NOT EXISTS records_target ON records(target_id, sequence);
CREATE INDEX IF NOT EXISTS records_kind ON records(kind, sequence);
CREATE INDEX IF NOT EXISTS records_parent ON records(parent_id, kind, sequence);
CREATE TABLE IF NOT EXISTS ticket_legs (
    ticket_id TEXT NOT NULL REFERENCES records(id),
    position INTEGER NOT NULL,
    event_id TEXT NOT NULL,
    market TEXT NOT NULL,
    selection TEXT NOT NULL,
    decimal_odds TEXT,
    forecast_id TEXT REFERENCES records(id),
    target_id TEXT,
    PRIMARY KEY (ticket_id, position)
);
CREATE INDEX IF NOT EXISTS legs_event ON ticket_legs(event_id);
"""


def connect(path):
    path.parent.mkdir(mode=0o700, parents=True, exist_ok=True)
    try:
        os.close(os.open(path, os.O_CREAT | os.O_EXCL | os.O_WRONLY, 0o600))
    except FileExistsError:
        pass
    db = sqlite3.connect(path)
    try:
        db.execute('PRAGMA foreign_keys = ON')
        db.executescript(SCHEMA)
    except sqlite3.Error:
        db.close()
        raise
    return db


def encode(record):
    return json.dumps(record, sort_keys=True, separators=(',', ':'), allow_nan=False)


def decode(payload):
    # Keep fractional literals exact so a replay can detect precision changes.
    def reject_constant(value):
        raise ValueError(f'invalid JSON numeric constant {value}')

    return json.loads(payload, parse_float=Decimal, parse_constant=reject_constant)


def lookup(db, record_id, kind):
    row = db.execute('SELECT payload FROM records WHERE id = ? AND kind = ?',
                     (label(record_id), kind)).fetchone()
    if row is None:
        raise ValueError(f'unknown {kind} reference')
    return json.loads(row[0])


def amount(record, field, minimum=0):
    value = record[field]
    if type(value) is not int or not minimum <= value <= 2**63 - 1:
        raise ValueError(f'{field} must be a signed 64-bit integer from {minimum} upward')
    return value


def check_odds(value):
    odds = Decimal(label(value))
    if not odds.is_finite() or odds <= 1:
        raise ValueError('decimal odds must be a string greater than 1')


def ticket_legs(db, record):
    decision, legs = record['decision'], record['legs']
    if decision not in ('candidate', 'pass') or not isinstance(legs, list):
        raise ValueError('ticket requires a candidate or pass decision and a legs list')
    if decision == 'candidate' and not legs:
        raise ValueError('candidate tickets require legs')
    if decision == 'pass':
        label(record['reason'])
    if 'decimal_odds' in record:
        check_odds(record['decimal_odds'])
    for position, leg in enumerate(legs, 1):
        event, market, selection = (label(leg[key]) for key in ('event_id', 'market', 'selection'))
        odds, forecast_id = leg.get('decimal_odds'), leg.get('forecast_id')
        if odds is not None:
            check_odds(odds)
        target_id = leg.get('target_id')
        if target_id is not None:
            label(target_id)
        if forecast_id is not None:
            forecast = lookup(db, forecast_id, 'forecast')
            if forecast['event_id'] != event or target_id not in (None, forecast['target_id']):
                raise ValueError('ticket leg and linked forecast must refer to the same event and target')
            if forecast.get('market') != market or forecast.get('selection') != selection:
                raise ValueError('linked forecast must explicitly match the leg market and selection')
            if timestamp(forecast['issued_at']) > timestamp(record['recorded_at']):
                raise ValueError('linked forecast must exist before the ticket')
            target_id = forecast['target_id']
        yield (record['id'], position, event, market, selection, odds, forecast_id, target_id)


def validate_wager(db, record, recorded):
    ticket = lookup(db, record['ticket_id'], 'ticket')
    if ticket['decision'] != 'candidate' or recorded < timestamp(ticket['recorded_at']):
        raise ValueError('wager must follow a candidate ticket')
    if record['mode'] not in ('paper', 'reported'):
        raise ValueError('wager mode must be paper or reported')
    if record['unit'] not in ('PAPER', 'NGN') or (record['mode'] == 'reported' and record['unit'] != 'NGN'):
        raise ValueError('paper wagers use PAPER or NGN and reported wagers use NGN')
    amount(record, 'stake_minor', 1)
    if 'decimal_odds' in record:
        check_odds(record['decimal_odds'])
    return ticket['id']


def validate_settlement(db, record, recorded):
    wager = lookup(db, record['wager_id'], 'wager')
    previous_row = db.execute(
        "SELECT payload FROM records WHERE parent_id = ? AND kind = 'settlement' ORDER BY sequence DESC LIMIT 1",
        (wager['id'],),
    ).fetchone()
    previous = json.loads(previous_row[0]) if previous_row else None
    if record.get('supersedes') != (previous['id'] if previous else None):
        raise ValueError('settlement revision must link to the latest settlement')
    if recorded < timestamp(wager['recorded_at']) or (previous and recorded <= timestamp(previous['recorded_at'])):
        raise ValueError('settlement timestamps must follow the wager and advance on revision')
    status = record['status']
    if status in ('pending', 'disputed'):
        if 'gross_return_minor' in record:
            raise ValueError('pending or disputed settlement cannot carry a return')
    elif status in ('win', 'loss', 'void', 'adjusted', 'cashout'):
        gross = amount(record, 'gross_return_minor')
        stake = wager['stake_minor']
        if (status == 'loss' and gross != 0 or status == 'void' and gross != stake
                or status == 'win' and gross <= stake):
            raise ValueError('gross return is inconsistent with the settlement status')
    else:
        raise ValueError('unknown settlement status')
    return wager['id']


def ingest(db, lines):
    added = Counter()
    affected_targets = set()
    with db:
        db.execute('BEGIN IMMEDIATE')
        for number, line in enumerate(lines, 1):
            if not line.strip():
                continue
            try:
                payload = line.strip()
                record = decode(payload)
                kind, record_id = record['type'], label(record['id'])
                existing = db.execute('SELECT payload FROM records WHERE id = ?', (record_id,)).fetchone()
                if existing:
                    if decode(existing[0]) != record:
                        raise ValueError('record ID already exists with different content')
                    continue
                target = parent = None
                if kind in ('forecast', 'outcome'):
                    target = label(record['target_id'])
                    affected_targets.add(target)
                elif kind in ('ticket', 'wager', 'settlement'):
                    recorded = timestamp(record['recorded_at'])
                    label(record['source'])
                    if kind == 'wager':
                        parent = validate_wager(db, record, recorded)
                    elif kind == 'settlement':
                        parent = validate_settlement(db, record, recorded)
                else:
                    raise ValueError('unknown record type')
                db.execute('INSERT INTO records(id, kind, target_id, parent_id, payload) VALUES (?,?,?,?,?)',
                           (record_id, kind, target, parent, payload))
                if kind == 'ticket':
                    db.executemany('INSERT INTO ticket_legs VALUES (?,?,?,?,?,?,?,?)', ticket_legs(db, record))
                added[kind] += 1
            except (ValueError, KeyError, TypeError, AttributeError, ArithmeticError) as error:
                raise ValueError(f'input line {number}: {error}') from error
        for target in sorted(affected_targets):
            history = db.execute('SELECT payload FROM records WHERE target_id = ? ORDER BY sequence', (target,))
            try:
                read_journal((row[0] for row in history), datetime.max.replace(tzinfo=timezone.utc))
            except ValueError as error:
                raise ValueError(f'forecast target {target}: {error}') from error
    return dict(added)


def summary(db):
    counts = dict(db.execute('SELECT kind, COUNT(*) FROM records GROUP BY kind'))
    rows = db.execute("""
        SELECT wager.payload, settlement.payload FROM records AS wager
        LEFT JOIN records AS settlement ON settlement.sequence = (
            SELECT sequence FROM records WHERE parent_id = wager.id AND kind = 'settlement'
            ORDER BY sequence DESC LIMIT 1
        )
        WHERE wager.kind = 'wager'
    """)
    groups = {}
    for wager_payload, settlement_payload in rows:
        wager = json.loads(wager_payload)
        settlement = json.loads(settlement_payload) if settlement_payload else {}
        group = groups.setdefault((wager['mode'], wager['unit']), {
            'wagers': 0, 'stake_minor': 0, 'settled_stake_minor': 0,
            'gross_return_minor': 0, 'net_minor': 0, 'statuses': Counter(),
        })
        stake = wager['stake_minor']
        group['wagers'] += 1
        group['stake_minor'] += stake
        group['statuses'][settlement.get('status', 'pending')] += 1
        if 'gross_return_minor' in settlement:
            gross = settlement['gross_return_minor']
            group['settled_stake_minor'] += stake
            group['gross_return_minor'] += gross
            group['net_minor'] += gross - stake
    return {
        'records': {kind: counts.get(kind, 0) for kind in TYPES},
        'wagers': [dict(group, mode=mode, unit=unit) for (mode, unit), group in sorted(groups.items())],
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--db', type=Path, default=DEFAULT_DB)
    subcommands = parser.add_subparsers(dest='command', required=True)
    load = subcommands.add_parser('ingest', help='append JSONL records atomically')
    load.add_argument('source', help='JSONL path or - for stdin')
    subcommands.add_parser('summary', help='show counts and settled totals by wager mode and unit')
    export = subcommands.add_parser('export', help='print original JSONL records in append order')
    export.add_argument('--type', choices=(*TYPES, 'forecast-journal'))
    args = parser.parse_args()
    try:
        with closing(connect(args.db)) as db:
            if args.command == 'ingest':
                if args.source == '-':
                    added = ingest(db, sys.stdin)
                else:
                    with Path(args.source).open(encoding='utf-8') as source:
                        added = ingest(db, source)
                print(encode({'added': added}))
            elif args.command == 'summary':
                print(json.dumps(summary(db), indent=2))
            else:
                if args.type == 'forecast-journal':
                    rows = db.execute("SELECT payload FROM records WHERE kind IN ('forecast','outcome') ORDER BY sequence")
                elif args.type:
                    rows = db.execute('SELECT payload FROM records WHERE kind = ? ORDER BY sequence', (args.type,))
                else:
                    rows = db.execute('SELECT payload FROM records ORDER BY sequence')
                for (payload,) in rows:
                    print(payload)
    except (OSError, sqlite3.Error, ValueError) as error:
        parser.exit(1, f'{error}\n')


if __name__ == '__main__':
    main()
