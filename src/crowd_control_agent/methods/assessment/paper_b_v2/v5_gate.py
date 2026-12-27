"""Cache-only dynamic checkpoints over the frozen V4 acquisition and model.

The selected champion V5 (m=7) combines feasibility-preserving, closed-loop
RKHS assimilation of confirmations, anytime checkpoints and data-driven
dead-arm deprioritization.
"""

from copy import copy
from dataclasses import dataclass, replace

from . import physres_v4 as v4
from .rkhs_socp_v4 import LayeredModel
from .step0_sandbox import cache_replay, deliver, failures


@dataclass(frozen=True)
class Gate:
    min_box_support: int = 5
    retry_guard: bool = False
    coverage_first: bool = False
    dead_arm: bool = False
    fwer_guard: bool = False
    lock_c1: str = "none"

    def __post_init__(self):
        if self.lock_c1 not in ("none", "regime1_only", "stop"):
            raise ValueError("Invalid lock_c1")


VARIANTS = {
    "V5a": Gate(7),
    "V5b": Gate(),
    "V5c": Gate(retry_guard=True),
    "V5d": Gate(coverage_first=True),
    "V5e": Gate(dead_arm=True),
    "V5f": Gate(7, dead_arm=True, fwer_guard=True, lock_c1="regime1_only"),
    "V5g": Gate(7, dead_arm=True, fwer_guard=True, lock_c1="stop"),
    "V5h": Gate(7, fwer_guard=True, lock_c1="regime1_only"),
    "V5": Gate(min_box_support=7, dead_arm=True, fwer_guard=False, lock_c1="none"),
}


def replay(task, adapter, tag, load, settings, policy):
    from ....experiments.track_a.phase3_core import BUDGETS

    seeds = task.search_seeds[:3]
    if (
        task.budget not in BUDGETS
        or len(set(seeds)) != 3
        or set(seeds).intersection(task.certification_seeds)
        or policy not in VARIANTS.values()
    ):
        raise ValueError("Invalid gate budget, policy or seed streams")
    public = replace(
        task,
        certification_seeds=(),
        search_seeds=seeds,
        tau_cond=min(1.0, policy.min_box_support / len(task.pool)),
    )
    return cache_replay(public, adapter, tag, load, settings, policy, decide)


def assimilate(model, new):
    """Condition on compatible confirmations without discarding verification evidence."""
    if not new:
        return model
    actions = sorted({a for _, a, _ in new})

    def compatible(current, batch):
        cand = current.hypothetical_update(batch)
        # A baseline can also complete a same-seed delta on another arm.
        for a in actions:
            for g in ("H", "S"):
                if current.safety_model(g, a)[0].feasible and not cand.safety_model(
                    g, a
                )[0].feasible:
                    return None
            for g in ("J", "delta"):
                if current.model(g, a).feasible and not cand.model(g, a).feasible:
                    return None
        return cand

    cand = compatible(model, new)
    if cand is not None:
        return cand

    observed = {(w, a) for w, a, _ in model.observations}
    for key in sorted(new, key=lambda k: (k[:2] in observed, k)):
        cand = compatible(model, {key: new[key]})
        if cand is not None:
            model = cand
    return model


def posterior(model, rule, forbidden):
    # V4 pair_at indexes seed zero for every observed action. Keep the full
    # conditioned samples but expose only actual search purchases to that loop.
    search = copy(model)
    search.observations = {
        k: y
        for k, y in model.observations.items()
        if k[2] == model.task.search_seeds[0]
    }
    view, labels, paid, visited, rejected = v4.posterior(search, rule)
    masked = {model.index[key] for key in forbidden}
    masked.update(i for i, invalid in enumerate(view.invalid) if invalid)
    for i in masked:
        labels[i] = "-"
        paid.pop(i, None)
        rejected.add(i)
    return view, labels, paid, visited, rejected


def acquire(model, info, obs, memo, left, limit, settings, policy):
    rule = settings["rule"]
    dead = set()
    if policy.dead_arm:
        # Count only seed-zero purchases, independently of confirmation vetoes.
        for a in model.task.actions[1:]:
            grades = [
                v4.pair_at(model, w, a, model.soft).classify(rule)[0]
                for w, arm, s in model.observations
                if arm == a and s == model.task.search_seeds[0]
            ]
            if grades.count("-") >= 2 and not set(grades).intersection(("C1", "C2")):
                dead.add(a)
    # V4 reduction is arm-local. Compare the two class maxima at their
    # respective prices without changing the kernel or pruning either class.
    choices = []
    for penalized in [False, True] if dead else [False]:
        excluded = {
            i for i, (_, a) in enumerate(model.cells) if (a in dead) != penalized
        }
        nxt = v4.next_query(
            model,
            (*info[:4], info[4] | excluded),
            rule,
            obs,
            memo,
            left,
            limit,
            retain=rule.allow_relief,
            early=False,
            focus_after=settings["focus_after"],
            focus_share=settings["focus_share"],
        )
        if nxt:
            keys, _, gain = nxt
            choices.append((gain * (0.25 if penalized else 1), keys))
    return max(choices, key=lambda x: x[0])[1] if choices else None


def better(d, best, policy):
    if best is None:
        return True
    gap = len(d.worlds) - len(best.worlds)
    if policy.coverage_first and d.box and best.box and abs(gap) >= 8:
        return gap > 0
    return d.priority < best.priority


def plans(model, info, rule, obs, memo, policy):
    view, labels, paid, visited, rejected = info
    for action in model.task.actions[1:]:
        hits = {
            i: g
            for i, g in paid.items()
            if model.cells[i][1] == action and g in ("C1", "C2")
        }
        if not hits:
            continue

        def options(screen):
            return v4.designs(
                model,
                rule,
                (view, screen, hits, visited, rejected),
                obs,
                memo,
                exact=True,
                backup=True,
            )

        yield from options(labels)
        if policy.coverage_first:
            # Expose a larger mixed-grade box hidden by a smaller C1 winner.
            mixed = labels.copy()
            mixed[mixed == "C1"] = "C2"
            for d in options(mixed):
                if any(labels[model.index[w, action]] == "C2" for w in d.worlds):
                    yield d


def orders(d, policy, unsafe, safety_rejections=0, budget=0):
    if policy.fwer_guard and safety_rejections >= (1 if budget >= 48 else 2):
        return 2
    return (
        2
        if (d.box and len(d.worlds) < 7) or (policy.retry_guard and d.action in unsafe)
        else 1
    )


def verify(task, d, seeds, checks, settings):
    def assess(stream):
        return failures(task, d, stream, checks, settings["soft"], settings["rule"])

    bad = assess(seeds)
    if len(seeds) == 2:
        for seed in seeds:
            for w, reason in assess((seed,)).items():
                if reason != "hurdle" and bad.get(w) != "safety":
                    bad[w] = reason
    return bad


def decide(task, adapter, ledger, settings, policy, diag):
    rule = settings["rule"]
    hints = v4.feature_hints(adapter, task)
    obs = v4.ObservationModel(tuple(hints))
    macro = {
        w.world_id: {a: adapter.predict_macro(task, w, a) for a in task.actions}
        for w in task.pool
    }
    model = LayeredModel(
        task,
        macro,
        soft=settings["soft"],
        radius=settings["calibrated"],
        solver_mode="socp",
        enable_signed_low_rank=True,
    )
    memo, checks = {}, {}
    forbidden, unsafe, tried = set(), set(), set()
    safety_rejections = 0
    best = None
    seed = task.search_seeds[0]
    block = [(w, "u0", seed) for w in v4._tails(model)]
    checkpoints = iter(
        (24, 36, 48, 60, 76) if task.budget > 32 else (24,) if task.budget == 32 else ()
    )
    checkpoint = next(checkpoints, task.budget)
    while True:
        if block:
            if any(k[2] != seed for k in block) or not ledger.can_afford(
                block, ceiling=task.budget - 4
            ):
                raise ValueError("Invalid search purchase")
            model = model.hypothetical_update({k: ledger.query(*k) for k in block})
        info = posterior(model, rule, forbidden)
        searched = ledger.queries_used - len(checks)
        left = ledger.remaining - 4
        block = None
        if searched < checkpoint and left > 0:
            block = acquire(
                model, info, obs, memo, left, searched + left, settings, policy
            )
            if block:
                continue
        final = left <= 0 or searched < checkpoint
        checkpoint = next(checkpoints, task.budget)
        for _ in range(2):
            choice = None
            for d in plans(model, info, rule, obs, memo, policy):
                if (
                    policy.lock_c1 == "regime1_only"
                    and best is not None
                    and best.grade == "C1"
                    and d.box
                ):
                    continue
                key = (d.action, frozenset(d.worlds), d.grade)
                if key in tried or not better(d, best, policy):
                    continue
                count = orders(d, policy, unsafe, safety_rejections, task.budget)
                stream = task.search_seeds[1 : 1 + count]
                if ledger.can_afford(v4.confirm_keys(d, stream)) and better(
                    d, choice, policy
                ):
                    choice, seeds = d, stream
            if choice is None:
                break
            d = choice
            tried.add((d.action, frozenset(d.worlds), d.grade))
            entry = dict(
                search_queries=searched,
                action=d.action,
                witnesses=d.witnesses,
                grade=d.grade,
                support=len(d.worlds),
                orders=len(seeds),
                status="missing",
            )
            diag["attempts"].append(entry)
            new = {
                k: ledger.query(*k)
                for k in v4.confirm_keys(d, seeds)
                if k not in checks
            }
            checks.update(new)
            model = assimilate(model, new)
            bad = verify(task, d, seeds, checks, settings)
            entry.update(failed=bad, status="reject" if bad else "pass")
            if not bad:
                best = d
                if d.grade == "C1" and (not d.box or policy.lock_c1 == "stop"):
                    return deliver(task, ledger, hints, best)
                if ledger.remaining > 4:
                    break
                info = posterior(model, rule, forbidden)
                continue
            forbidden.update((w, d.action) for w in bad)
            if "safety" in bad.values():
                safety_rejections += 1
                unsafe.add(d.action)
            info = posterior(model, rule, forbidden)
        if final or ledger.remaining <= 4:
            break
    return deliver(task, ledger, hints, best)
