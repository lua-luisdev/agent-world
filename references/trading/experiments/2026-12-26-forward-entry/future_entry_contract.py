"""Pure synthetic chronology contract, no venue, account, order, or network."""
from dataclasses import dataclass
from math import isfinite
from typing import Optional

@dataclass(frozen=True)
class Plan:
    origin_ms:int
    max_input_ready_ms:int
    completed_ms:int
    entry_ms:int
    exit_ms:int
    prep_reserve_ms:int
    entry_low:float
    entry_high:float
    max_quote_age_ms:int
    entry_window_ms:int

def _nonnegative_times(*values):
    return all(type(v) is int and v>=0 for v in values)

def valid_plan(p):
    if not _nonnegative_times(p.origin_ms,p.max_input_ready_ms,p.completed_ms,p.entry_ms,
                              p.exit_ms,p.prep_reserve_ms,p.max_quote_age_ms,p.entry_window_ms):
        return False
    if not (p.max_input_ready_ms<=p.origin_ms<=p.completed_ms<p.entry_ms<p.exit_ms
            and p.completed_ms+p.prep_reserve_ms<=p.entry_ms
            and p.prep_reserve_ms>0 and p.entry_ms+p.entry_window_ms<p.exit_ms):
        return False
    return (_number(p.entry_low) and _number(p.entry_high)
            and 0<p.entry_low<=p.entry_high)

def _number(x):
    return isinstance(x,(int,float)) and not isinstance(x,bool) and isfinite(x)

def check(p,*,check_ms,quote_ready_ms,quote_event_ms,arrival_delay_ms,
          entry_price,residual_net:Optional[float],conditions_ok):
    if not valid_plan(p):
        return 'invalid_plan'
    if not _nonnegative_times(check_ms,quote_ready_ms,quote_event_ms,arrival_delay_ms):
        return 'invalid_check'
    if not quote_event_ms<=quote_ready_ms<=check_ms or check_ms<p.completed_ms:
        return 'invalid_check'
    arrival=check_ms+arrival_delay_ms
    if check_ms<p.entry_ms or arrival>p.entry_ms+p.entry_window_ms:
        return 'outside_entry_window'
    if arrival-quote_event_ms>p.max_quote_age_ms:
        return 'stale_quote'
    if not _number(entry_price) or not p.entry_low<=entry_price<=p.entry_high:
        return 'entry_invalidated'
    if conditions_ok is not True or not _number(residual_net) or residual_net<=0:
        return 'conditions_or_net_invalidated'
    return 'eligible_proxy_only'

def post_entry_markout(entry_price,exit_price):
    """Simple synthetic arithmetic; intentionally excludes the origin price."""
    if not (_number(entry_price) and _number(exit_price) and entry_price>0 and exit_price>0):
        raise ValueError('missing or invalid price')
    return (exit_price/entry_price)-1.
