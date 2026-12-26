"""Offline research gates. No venue, order, or account interface."""
import math

def classify(confidence, gross_before, gross_after, round_trip_cost,
             *, min_confidence=.55, retention=.5, buffer=2.):
    values=(confidence,gross_before,gross_after,round_trip_cost,min_confidence,retention,buffer)
    if (not all(isinstance(v,(float,int)) and not isinstance(v,bool) and math.isfinite(v)
                for v in values)
        or not .5<=confidence<=1 or not .5<=min_confidence<=1
        or not 0<=retention<=1 or round_trip_cost<0 or buffer<0):
        return 'invalid'
    if confidence<min_confidence:
        return 'confidence'
    if gross_before<=0 or gross_after<=0 or gross_after<retention*gross_before:
        return 'decay'
    if gross_after<=round_trip_cost+buffer:
        return 'net_value'
    return 'pass'

def timed_gate(*, signal_ms, now_ms, expiry_ms, quote_ms, max_quote_age_ms,
               estimated_execution_ms, confidence, gross_before, gross_after, cost,
               min_confidence=.55, buffer=2.):
    """Times must use one nonnegative monotonic timestamp domain; integer ms only."""
    values=(signal_ms,now_ms,expiry_ms,quote_ms,max_quote_age_ms,estimated_execution_ms)
    if (not all(type(v) is int and v>=0 for v in values)
        or not signal_ms<=now_ms or not quote_ms<=now_ms
        or not signal_ms<expiry_ms):
        return 'invalid'
    if now_ms+estimated_execution_ms>=expiry_ms:
        return 'expiry'
    if now_ms-quote_ms+estimated_execution_ms>max_quote_age_ms:
        return 'stale_quote'
    return classify(confidence,gross_before,gross_after,cost,
                    min_confidence=min_confidence,buffer=buffer)
