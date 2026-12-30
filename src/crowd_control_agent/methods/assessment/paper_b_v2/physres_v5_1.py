"""PhysRes-Active V5.1: deliver up to two independently confirmed V5 rules."""

from dataclasses import dataclass, replace
from types import FunctionType, MappingProxyType, SimpleNamespace

from . import physres_v5 as v5, step0_sandbox, v5_gate

METHOD_ID = "ours_physres_active_v5_1"
ACTIVE = ("V5.1", "V5.1a")
BUDGETS = v5.BUDGETS
FALLBACK_RULE_LIMIT = 2
VARIANTS = MappingProxyType(
    {"V5.1": v5_gate.VARIANTS["V5"], "V5.1a": v5_gate.VARIANTS["V5a"]}
)


def _bind(fn, **bindings):
    """Keep the frozen code and closure, isolating overrides from other calls."""
    return FunctionType(
        fn.__code__,
        {**fn.__globals__, **bindings},
        fn.__name__,
        fn.__defaults__,
        fn.__closure__,
    )


def ordered_rules(confirmed):
    """A direct action supersedes the list. Reconfirmation refreshes one slot."""
    distinct = {}
    for d in reversed(confirmed):
        if not d.box:
            return (d,)
        key = d.action, tuple(sorted(d.box.items()))
        distinct.setdefault(key, d)
    return tuple(distinct.values())[:FALLBACK_RULE_LIMIT]


def deliver(task, ledger, hints, confirmed):
    rules = ordered_rules(confirmed)
    primary = step0_sandbox.deliver(task, ledger, hints, rules[0] if rules else None)
    thresholds = primary.conditional_thresholds
    if len(rules) > 1:
        fallbacks = tuple(
            step0_sandbox.deliver(task, ledger, hints, d).conditional_thresholds
            for d in rules[1:]
        )
        thresholds = {**thresholds, "fallback_rules": fallbacks}
    return replace(primary, method_id=METHOD_ID, conditional_thresholds=thresholds)


def decide(task, adapter, ledger, settings, policy, diag):
    confirmed = []

    def observe(task, d, seeds, checks, settings):
        failed = v5_gate.verify(task, d, seeds, checks, settings)
        if not failed:
            confirmed.append(d)
        return failed

    def finish(task, ledger, hints, best):
        if best is not (confirmed[-1] if confirmed else None):
            raise ValueError("V5 confirmation trace disagrees with the incumbent")
        return deliver(task, ledger, hints, confirmed)

    search = _bind(v5_gate.decide, verify=observe, deliver=finish)
    return search(task, adapter, ledger, settings, policy, diag)


# Reuse V5's settings validation, public-task projection, paid-key audit and
# diagnostics verbatim. Only the variant table, dispatch and method ID change.
@dataclass(frozen=True)
class PhysResActiveV51(v5.PhysResActiveV5):
    variant: str = "V5.1"

    __post_init__ = _bind(v5.PhysResActiveV5.__post_init__, ACTIVE=ACTIVE)
    __call__ = _bind(
        v5.PhysResActiveV5.__call__,
        _POLICIES=VARIANTS,
        v5_gate=SimpleNamespace(decide=decide),
        METHOD_ID=METHOD_ID,
    )


_cache_replay = _bind(v5_gate.replay, decide=decide)


def replay(task, adapter, tag, load, settings, policy_or_variant):
    """Replay the same decision with Step 0's first-missing-cell semantics."""
    policy = policy_or_variant
    if isinstance(policy, str):
        policy = VARIANTS.get(policy)
    if policy not in VARIANTS.values():
        raise ValueError("Invalid V5.1 policy or variant")
    if type(task.budget) is not int or task.budget not in BUDGETS or not task.pool:
        raise ValueError("Expected a registered V5.1 budget and a nonempty pool")
    return _cache_replay(task, adapter, tag, load, settings, policy)
