"""Executed-trade structure pipeline. Exact rational arithmetic, single instrument.
This is a data-structure feasibility check, never an investment signal.
"""
from collections import defaultdict
from dataclasses import dataclass
from fractions import Fraction as F
from typing import Iterable

@dataclass(frozen=True)
class Trade:
    id: str
    market: str
    event_t: int
    order: tuple[int, ...]
    available_t: int
    price: F  # quote per base, realized execution/average swap price
    qty: F  # positive base amount
    side: int  # +1 aggressor/base buyer, -1 aggressor/base seller

    def validate(self):
        assert self.id and self.market, 'missing trade identity'
        assert self.available_t >= self.event_t, 'publication precedes event'
        assert self.price > 0 and self.qty > 0, 'non-positive price/quantity'
        assert type(self.side) is int and self.side in (-1, 1), 'invalid/unknown side'
        assert self.order and all(type(x) is int and x >= 0 for x in self.order), 'invalid event sequence'

@dataclass(frozen=True)
class Bucket:
    gross: F = F(0)
    buy: F = F(0)
    sell: F = F(0)
    notional: F = F(0)
    count: int = 0

    @property
    def signed(self): return self.buy - self.sell

@dataclass(frozen=True)
class Candle:
    start: int
    open: F
    high: F
    low: F
    close: F
    volume: F


def bucket_of(price, width):
    price, width = F(price), F(width)
    if price <= 0 or width <= 0:
        raise ValueError('positive price/bucket width required')
    return (price // width) * width


def visible(trades: Iterable[Trade], *, market: str, start: int, end: int, asof: int):
    if not start < end <= asof:
        raise ValueError('require start < end <= feature cutoff')
    rows = [x for x in trades if x.market == market and start <= x.event_t < end and x.available_t <= asof]
    ids, keys = set(), set()
    for x in rows:
        x.validate()
        assert x.id not in ids, 'duplicate market event id'
        key = (x.event_t, x.order)
        assert key not in keys, 'ambiguous within-market event ordering'
        ids.add(x.id)
        keys.add(key)
    return sorted(rows, key=lambda x:(x.event_t, x.order))


def profile(ordered, width):
    if width <= 0: raise ValueError('positive bucket width required')
    out = {}
    for t in ordered:
        p = bucket_of(t.price, width)
        b = out.get(p, Bucket())
        out[p] = Bucket(b.gross+t.qty, b.buy+(t.qty if t.side==1 else 0),
                        b.sell+(t.qty if t.side==-1 else 0), b.notional+t.price*t.qty, b.count+1)
    return out


def candles(ordered, interval):
    if interval <= 0: raise ValueError('positive candle interval required')
    groups = defaultdict(list)
    for t in ordered: groups[t.event_t // interval * interval].append(t)
    return [Candle(start, x[0].price, max(t.price for t in x), min(t.price for t in x), x[-1].price,
                   sum((t.qty for t in x), F(0))) for start,x in sorted(groups.items())]


def candle_proxies(candle_rows, width):
    """Counterfactual lossy proxy only: all bar volume at close; signed flow via close-open.
    Does not infer real VAP or signed volume. Flat bars proxy to zero net.
    """
    out = defaultdict(F)
    signed = F(0)
    for c in candle_rows:
        out[bucket_of(c.close,width)] += c.volume
        signed += c.volume * ((c.close>c.open)-(c.close<c.open))
    return dict(out), signed


def compare(available_rows, width, interval):
    p = profile(available_rows, width)
    cs = candles(available_rows, interval)
    proxy, proxy_net = candle_proxies(cs,width)
    gross = sum((b.gross for b in p.values()), F(0))
    buy = sum((b.buy for b in p.values()), F(0))
    sell = sum((b.sell for b in p.values()), F(0))
    net = buy-sell
    notional = sum((b.notional for b in p.values()),F(0))
    assert gross == sum((t.qty for t in available_rows),F(0)) == sum(proxy.values(),F(0))
    assert gross == buy+sell
    assert net == sum((t.qty*t.side for t in available_rows),F(0))
    assert notional == sum((t.price*t.qty for t in available_rows),F(0))
    assert sum(b.count for b in p.values()) == len(available_rows)
    assert all(b.gross == b.buy + b.sell and abs(b.signed)<=b.gross for b in p.values())
    if not gross:
        return dict(events=0,buckets=0,candles=0,gross=F(0),buy=F(0),sell=F(0),signed=F(0),notional=F(0),
                    proxy_signed=F(0),profile_total_variation=None)
    tv = sum((abs(p.get(k,Bucket()).gross-proxy.get(k,F(0))) for k in set(p)|set(proxy)),F(0))/(2*gross)
    return dict(events=len(available_rows), buckets=len(p), candles=len(cs), gross=gross, buy=buy,sell=sell,
                signed=net, notional=notional, proxy_signed=proxy_net, profile_total_variation=tv)


def fixture(*, alternative=False):
    quantities = [1,5,1,3] if alternative else [2,1,3,4]
    return [Trade(str(i),'SYNTH',i*10,(i,),i*10,F(p),F(q),s) for i,(p,q,s) in enumerate(zip([100,105,100,105], quantities,[1,-1,1,-1]))]


if __name__ == '__main__':
    from pprint import pprint
    for variant in (False, True):
        f=visible(fixture(alternative=variant),market='SYNTH',start=0,end=60,asof=60)
        pprint(compare(f,F(5),60))
