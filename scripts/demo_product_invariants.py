#!/usr/bin/env python3
"""Explore a finite synthetic payment model; not a provider or application proof."""
from collections import deque
from dataclasses import dataclass

PURCHASES = 2
ATTEMPTS_EACH = 2
NEW, SENT, ACKNOWLEDGED, TIMED_OUT, RECONCILED = range(5)


@dataclass(frozen=True)
class State:
    attempts: tuple[int, ...] = (NEW,) * (PURCHASES * ATTEMPTS_EACH)
    captured_keys: frozenset[tuple[int, int]] = frozenset()


def capture_count(state, purchase):
    """Each distinct accepted key models one atomic provider capture."""
    return sum(p == purchase for p, _ in state.captured_keys)


def invariant(state):
    return all(capture_count(state, p) <= 1 for p in range(PURCHASES))


def replace_attempt(state, index, status, captured_keys=None):
    attempts = list(state.attempts)
    attempts[index] = status
    return State(tuple(attempts), state.captured_keys if captured_keys is None else captured_keys)


def successors(state, attempt_scoped_keys=False):
    """Two purchases, two attempts each; no real service or provider involved."""
    for index, status in enumerate(state.attempts):
        purchase, attempt = divmod(index, ATTEMPTS_EACH)
        first = state.attempts[purchase * ATTEMPTS_EACH]
        name = f"purchase={purchase}, attempt={attempt}"
        if status == NEW and (attempt == 0 or first in (SENT, TIMED_OUT)):
            # Stable key is modeled per logical purchase. Fault creates a fresh
            # key for each retry. Atomic provider dedup and retention are assumptions.
            key = (purchase, attempt if attempt_scoped_keys else 0)
            yield f"send/capture ({name}, key={key})", replace_attempt(
                state, index, SENT, state.captured_keys | {key})
        elif status == SENT:
            yield f"deliver ack ({name})", replace_attempt(state, index, ACKNOWLEDGED)
            yield f"timeout after modeled capture ({name})", replace_attempt(
                state, index, TIMED_OUT)
        elif status == TIMED_OUT:
            # Lookup is an observation, not another charge.
            yield f"reconcile captured outcome ({name})", replace_attempt(
                state, index, RECONCILED)


def explore(attempt_scoped_keys=False):
    """Breadth-first exhaustive finite-state search or first violating trace."""
    initial = State()
    queue = deque([(initial, ())])
    seen = {initial}
    while queue:
        state, trace = queue.popleft()
        if not invariant(state):
            return {
                "status": "property_violation",
                "visited": len(seen),
                "trace": trace,
                "captures": tuple(capture_count(state, p) for p in range(PURCHASES)),
            }
        for action, nxt in successors(state, attempt_scoped_keys):
            if nxt not in seen:
                seen.add(nxt)
                queue.append((nxt, trace + (action,)))
    return {"status": "bounded_model_pass", "visited": len(seen), "trace": ()}


def main():
    clean = explore()
    faulty = explore(attempt_scoped_keys=True)
    restored = explore()
    print(f"Clean: {clean['status']}; {clean['visited']} reachable states")
    print(f"Negative control: {faulty['status']}; {faulty['visited']} discovered states")
    for step in faulty["trace"]:
        print(f"  {step}")
    print(f"Duplicate capture counts: {faulty.get('captures')}")
    print(f"Restored: {restored['status']}; {restored['visited']} reachable states")
    print("Scope: 2 purchases, 2 attempts each, modeled atomic provider dedup.")
    print("No implementation, real provider, or liveness evidence.")
    return 0 if (clean["status"] == "bounded_model_pass"
                 and faulty["status"] == "property_violation"
                 and max(faulty["captures"]) > 1 and restored == clean) else 1


if __name__ == "__main__":
    raise SystemExit(main())
