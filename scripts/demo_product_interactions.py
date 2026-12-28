#!/usr/bin/env python3
"""Finite synthetic workflow and UI interaction checks; no real application proof."""
from collections import deque
from dataclasses import dataclass, replace
from itertools import product


ACTORS = ("owner", "reviewer", "outside_tenant", "guest")
MUTATIONS = ("submit", "cancel", "approve", "reject")
VERSION_CLASSES = ("current", "stale", "future")
STATUSES = ("draft", "submitted", "approved", "rejected", "cancelled")


@dataclass(frozen=True)
class Workflow:
    status: str = "draft"
    revision: int = 0
    reviewer_active: bool = True


def server_command(state, actor, action, version, fault=None):
    """Synthetic implementation: current authorization, version, transition."""
    if action == "read":
        allowed = actor == "owner" or (actor == "reviewer" and state.reviewer_active)
        return state, "read" if allowed else "denied"
    if action in ("submit", "cancel"):
        allowed = actor == "owner"
    else:
        allowed = actor == "reviewer" and state.reviewer_active
    bypass = (state.status == "submitted" and action == "approve" and
              version == state.revision and
              ((fault == "skip_authorization" and actor == "outside_tenant") or
               (fault == "ignore_revocation" and actor == "reviewer")))
    if not allowed and not bypass:
        return state, "denied"
    if version != state.revision and fault != "ignore_stale_revision":
        return state, "stale"
    if action == "submit" and state.status == "draft":
        target = "submitted"
    elif action == "cancel" and state.status in ("draft", "submitted"):
        target = "cancelled"
    elif action == "approve" and (state.status == "submitted" or fault == "allow_invalid_transition"):
        target = "approved"
    elif action == "reject" and state.status == "submitted":
        target = "rejected"
    else:
        return state, "invalid"
    return replace(state, status=target, revision=state.revision + 1), "committed"


def workflow_oracle(before, actor, action, version, after, result):
    """Explicit expected policy, checked for each enumerated role/state/action."""
    allowed_actors = {
        "read": {"owner", "reviewer"} if before.reviewer_active else {"owner"},
        "submit": {"owner"}, "cancel": {"owner"},
        "approve": {"reviewer"} if before.reviewer_active else set(),
        "reject": {"reviewer"} if before.reviewer_active else set(),
    }
    targets = {
        ("draft", "submit"): "submitted",
        ("draft", "cancel"): "cancelled",
        ("submitted", "cancel"): "cancelled",
        ("submitted", "approve"): "approved",
        ("submitted", "reject"): "rejected",
    }
    checks = (
        (actor not in allowed_actors[action], "denied", "authorization"),
        (action == "read", "read", "read_only"),
        (version != before.revision, "stale", "revision_guard"),
        ((before.status, action) not in targets, "invalid", "transition_guard"),
    )
    for condition, expected, reason in checks:
        if condition:
            return None if (result == expected and after == before) else reason
    expected = replace(before, status=targets[before.status, action],
                       revision=before.revision + 1)
    return None if (after == expected and result == "committed") else "valid_transition"


def explore_workflow(fault=None):
    """Acyclic lifecycle; entitlement may toggle; full finite input matrix."""
    initial = Workflow()
    seen = {initial}
    queue = deque([(initial, ())])
    checked = 0
    outcomes = {}
    coverage = set()
    while queue:
        state, trace = queue.popleft()
        assert state.status in STATUSES and 0 <= state.revision <= 2
        for actor, action, version_class in product(
                ACTORS, ("read",) + MUTATIONS, VERSION_CLASSES):
            version = state.revision + {"current": 0, "stale": -1, "future": 1}[version_class]
            after, result = server_command(state, actor, action, version, fault)
            checked += 1
            outcomes[result] = outcomes.get(result, 0) + 1
            coverage.add((state.status, actor, action, version_class, state.reviewer_active))
            label = f"{state.status}/v{state.revision}, {actor} {action}/{version_class}: {result}"
            defect = workflow_oracle(state, actor, action, version, after, result)
            if defect:
                return {"status": "violation", "property": defect, "trace": trace + (label,),
                        "states": len(seen), "checks": checked}
            if after not in seen:
                seen.add(after)
                queue.append((after, trace + (label,)))
        # Synthetic administrator entitlement change (not a user-code path).
        toggled = replace(state, reviewer_active=not state.reviewer_active)
        if toggled not in seen:
            seen.add(toggled)
            queue.append((toggled, trace + ("toggle reviewer grant",)))
    return {"status": "bounded_pass", "states": len(seen), "checks": checked,
            "coverage_cells": len(coverage), "outcomes": outcomes, "trace": ()}


MAX_NAV_EPOCH = 3
MAX_SERVER_REVISION = 1
PENDING_SLOTS = 2


@dataclass(frozen=True)
class Pending:
    principal: str
    epoch: int
    revision: int


@dataclass(frozen=True)
class Client:
    principal: str = "owner"
    epoch: int = 0
    route: str = "list"
    visible_revision: int = -1  # No private data rendered.
    feedback: str = "idle"
    server_revision: int = 0
    pending: tuple[Pending | None, ...] = (None,) * PENDING_SLOTS


def change_slot(state, index, value):
    slots = list(state.pending)
    slots[index] = value
    return replace(state, pending=tuple(slots))


def deliver(state, index, success, fault=None):
    req = state.pending[index]
    assert req is not None
    after = change_slot(state, index, None)
    current_scope = (state.principal == req.principal == "owner"
                     and state.epoch == req.epoch and state.route == "detail")
    bypass = (fault == "accept_wrong_scope" or
              (fault == "accept_wrong_principal" and state.principal == "outsider"))
    if not current_scope and not bypass:
        return after
    if not success:
        if fault == "erase_on_failure" and current_scope:
            return replace(after, visible_revision=-1, feedback="error")
        # Failure may create feedback but cannot discard a newer result.
        if after.visible_revision == -1:
            return replace(after, feedback="error")
        return after
    if req.revision < after.visible_revision and fault != "accept_older_revision":
        return after
    return replace(after, visible_revision=req.revision, feedback="ready")


def client_successors(state, fault=None):
    if state.server_revision < MAX_SERVER_REVISION:
        yield "server commits newer revision", replace(state, server_revision=state.server_revision + 1), None
    if state.epoch < MAX_NAV_EPOCH:
        epoch = state.epoch + 1
        route = "detail" if state.principal == "owner" else "blocked"
        yield "open deep link", replace(state, epoch=epoch, route=route,
                                      visible_revision=-1,
                                      feedback="idle" if route == "detail" else "blocked"), None
        yield "back to list", replace(state, epoch=epoch, route="list",
                                     visible_revision=-1, feedback="idle"), None
        refreshed = state.route if state.route != "detail" or state.principal == "owner" else "blocked"
        yield "refresh current route", replace(
            state, epoch=epoch, route=refreshed, visible_revision=-1,
            feedback="blocked" if refreshed == "blocked" else "idle"), None
        yield "switch account", replace(
            state, epoch=epoch, principal="outsider" if state.principal == "owner" else "owner",
            route="list", visible_revision=-1, feedback="idle"), None
    for index, req in enumerate(state.pending):
        if req is None:
            if state.principal == "owner" and state.route == "detail":
                nxt = change_slot(state, index, Pending(state.principal, state.epoch,
                                                        state.server_revision))
                # Do not hide a currently valid response just because refresh is pending.
                yield f"request slot {index} at v{state.server_revision}", replace(
                    nxt, feedback="pending"), None
        else:
            for success in (True, False):
                kind = "success" if success else "failure"
                label = f"deliver {kind} slot {index} (epoch={req.epoch}, v={req.revision})"
                yield label, deliver(state, index, success, fault), (index, success)


def client_oracle(before, after, delivery=None):
    if after.route == "detail" and after.principal != "owner":
        return "unauthorized_route"
    if after.visible_revision != -1 and (after.principal != "owner" or after.route != "detail"):
        return "private_data_scope"
    if after.visible_revision > after.server_revision:
        return "future_revision"
    if delivery is None:
        return None
    index, success = delivery
    req = before.pending[index]
    scope = (before.principal == req.principal == "owner" and
             before.epoch == req.epoch and before.route == "detail")
    if not scope:
        # Old route/account replies can only clear their own request slot.
        if after != change_slot(before, index, None):
            return "stale_navigation_or_account_response"
    elif not success and before.visible_revision >= 0 and after.visible_revision != before.visible_revision:
        return "failure_erases_valid_data"
    elif after.visible_revision < before.visible_revision:
        return "out_of_order_revision_regression"
    elif success and req.revision >= before.visible_revision:
        if after.visible_revision != req.revision or after.feedback != "ready":
            return "valid_reply_not_rendered"
    elif not success and before.visible_revision == -1 and after.feedback != "error":
        return "unreported_current_failure"
    return None


def explore_client(fault=None):
    initial = Client()
    seen = {initial}
    queue = deque([(initial, ())])
    checked = 0
    while queue:
        before, trace = queue.popleft()
        for label, after, delivery in client_successors(before, fault):
            checked += 1
            defect = client_oracle(before, after, delivery)
            if defect:
                return {"status": "violation", "property": defect,
                        "trace": trace + (label,), "states": len(seen), "checks": checked}
            if after not in seen:
                seen.add(after)
                queue.append((after, trace + (label,)))
    return {"status": "bounded_pass", "states": len(seen), "checks": checked,
            "trace": ()}


def main():
    all_ok = True
    for name, explorer, faults in (
        ("approval", explore_workflow,
         {"skip_authorization": "authorization", "ignore_revocation": "authorization",
          "ignore_stale_revision": "revision_guard",
          "allow_invalid_transition": "transition_guard"}),
        ("navigation", explore_client,
         {"accept_wrong_scope": "stale_navigation_or_account_response",
          "accept_wrong_principal": "private_data_scope",
          "accept_older_revision": "out_of_order_revision_regression",
          "erase_on_failure": "failure_erases_valid_data"}),
    ):
        clean = explorer()
        print(f"{name}: {clean}")
        all_ok &= clean["status"] == "bounded_pass"
        for fault, expected in faults.items():
            result = explorer(fault)
            # The scope mutant may first hit either route/account leak or stale epoch.
            acceptable = {expected}
            if fault == "accept_wrong_scope":
                acceptable.add("stale_navigation_or_account_response")
            print(f"{name}/{fault}: {result}")
            all_ok &= result["status"] == "violation" and result["property"] in acceptable
        restored = explorer()
        all_ok &= restored == clean
        print(f"{name} restored: {restored['status']}")
    print("Synthetic bounded models: no real app, browser, device, permissions service or live data.")
    return 0 if all_ok else 1


if __name__ == "__main__":
    raise SystemExit(main())
