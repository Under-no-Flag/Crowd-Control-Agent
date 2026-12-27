"""Offline diagnostic policies. No engine, truth reader or cache writer."""

from collections import Counter
from dataclasses import dataclass, replace

from . import physres_v4 as v4
from . import rkhs_socp_v4 as rkhs
from .v4_ablations import _SubtaskAdapter
from .query_ledger import PricedQueryLedger


@dataclass(frozen=True)
class Variant:
    feedback: bool = False
    hurdle_retry: bool = False
    min_box_support: int = 7
    sparse_orders: int = 2
    focus: bool = False

    def __post_init__(self):
        if (
            self.min_box_support not in (7, 5, 4, 3)
            or self.sparse_orders not in (1, 2)
            or any(
                type(x) is not bool
                for x in (self.feedback, self.hurdle_retry, self.focus)
            )
            or type(self.min_box_support) is not int
            or type(self.sparse_orders) is not int
        ):
            raise ValueError("Invalid Step 0 settings")

    @property
    def reserve(self):
        return (
            8
            if self.feedback
            or self.hurdle_retry
            or (self.min_box_support < 7 and self.sparse_orders == 2)
            else 4
        )


def dominated(task, macro, soft):
    """Strict Pareto dominance over both prior margins, cost, hurdle and efficacy in every world."""
    vectors = {}
    for a in task.actions[1:]:
        vectors[a] = tuple(
            x
            for arms in macro.values()
            for x in (
                *rkhs.split_margin(arms[a], soft, macro=True),
                arms[a].J,
                task.hurdles[a],
                int(not arms[a].effective),
            )
        )
    return [
        a
        for a, v in vectors.items()
        if any(
            u != v and all(i <= j for i, j in zip(u, v, strict=True))
            for u in vectors.values()
        )
    ]


def ranked(model, rule, info, obs, memo, excluded):
    # Mask both posterior labels and paid hits. A failed world must remain
    # in the pool as a forbidden point when recomputing a pure rectangle.
    view, labels, paid, visited, rejected = info
    labels, paid = labels.copy(), paid.copy()
    for key in excluded:
        idx = model.index[key]
        labels[idx] = "-"
        paid.pop(idx, None)
    plans = []
    while paid:
        ds = v4.designs(
            model, rule, (view, labels, paid, visited, rejected), obs, memo, exact=True
        )
        if not ds:
            break
        d = ds[0]
        plans.append(d)
        paid = {i: g for i, g in paid.items() if model.cells[i][1] != d.action}
    return plans


def failures(task, design, seeds, checks, soft, rule):
    from ....evaluation.paper_b_reporting import project_pair

    failed = {}
    for w in design.witnesses:
        pair = rkhs.compare(
            task,
            design.action,
            [checks[w, "u0", s] for s in seeds],
            [checks[w, design.action, s] for s in seeds],
            soft,
        )
        v = project_pair(pair, rule)
        if v.feasible and (design.grade == "C2" or v.grade == "C1"):
            continue
        if v.any_violated or v.hard_violated or v.degraded_vs_baseline:
            failed[w] = "safety"
        elif tuple(v.reasons) == ("hurdle",) and v.degraded_vs_baseline is False:
            failed[w] = "hurdle"
        else:
            failed[w] = "other"
    return failed


def confirm(task, policy, ledger, soft, rule, plans, rerank, log):
    checks, excluded = {}, set()
    seeds = task.search_seeds[1:]
    while plans:
        d = plans.pop(0)
        n = policy.sparse_orders if len(d.worlds) < 7 and d.box else 1
        if len(seeds) < n:
            raise ValueError("Missing confirmation stream")
        keys = v4.confirm_keys(d, seeds[:n])
        if not ledger.can_afford(keys):
            log.append(dict(action=d.action, status="unaffordable"))
            continue
        for key in keys:
            if key not in checks:
                checks[key] = ledger.query(*key)
        bad = failures(task, d, seeds[:n], checks, soft, rule)
        if n > 1:
            for seed in seeds[:n]:
                single = failures(task, d, (seed,), checks, soft, rule)
                bad.update({w: r for w, r in single.items() if r != "hurdle"})
        log.append(
            dict(
                action=d.action,
                witnesses=d.witnesses,
                support=len(d.worlds),
                orders=n,
                failed=bad,
                status="reject" if bad else "pass",
            )
        )
        if not bad:
            return d
        if policy.hurdle_retry and n == 1 and set(bad.values()) == {"hurdle"}:
            extra = v4.confirm_keys(d, seeds[:2])
            if len(seeds) >= 2 and ledger.can_afford(extra):
                for key in extra:
                    if key not in checks:
                        checks[key] = ledger.query(*key)
                pooled = failures(task, d, seeds[:2], checks, soft, rule)
                # Never average away a safety failure on the second draw.
                pooled.update(
                    {
                        w: r
                        for w, r in failures(
                            task, d, seeds[1:2], checks, soft, rule
                        ).items()
                        if r != "hurdle"
                    }
                )
                log.append(
                    dict(
                        action=d.action,
                        orders=2,
                        failed=pooled,
                        status="retry_reject" if pooled else "retry_pass",
                    )
                )
                if not pooled:
                    return d
                bad = pooled
        if policy.feedback:
            excluded.update((w, d.action) for w in bad)
            new = rerank(excluded)
            plans = [p for p in new if p.action == d.action] + [
                p for p in new if p.action != d.action
            ]
    return None


def decide(task, adapter, ledger, settings, policy, diag):
    rule, soft = settings["rule"], settings["soft"]
    macro = {
        w.world_id: {a: adapter.predict_macro(task, w, a) for a in task.actions}
        for w in task.pool
    }
    removed = dominated(task, macro, soft) if policy.focus else []
    diag["pruned"] = removed
    actions = tuple(a for a in task.actions if a not in removed)
    full_task = task
    task = replace(
        task,
        actions=actions,
        hurdles={a: task.hurdles[a] for a in actions},
        tau_cond=min(1.0, policy.min_box_support / len(task.pool)),
    )
    hints = v4.feature_hints(_SubtaskAdapter(adapter, full_task), task)
    obs = v4.ObservationModel(tuple(hints))
    model = rkhs.LayeredModel(
        task,
        {w: {a: m[a] for a in actions} for w, m in macro.items()},
        soft=soft,
        radius=settings["calibrated"],
        solver_mode="socp",
        enable_signed_low_rank=True,
    )
    seed = task.search_seeds[0]
    memo = {}
    block = [(w, "u0", seed) for w in v4._tails(model)]
    limit = task.budget - policy.reserve
    while True:
        if not ledger.can_afford(block, ceiling=limit) or any(
            k[2] != seed for k in block
        ):
            raise ValueError("Search phase violation")
        model = model.hypothetical_update({k: ledger.query(*k) for k in block})
        info = v4.posterior(model, rule)
        if ledger.queries_used >= limit:
            break
        nxt = v4.next_query(
            model,
            info,
            rule,
            obs,
            memo,
            limit - ledger.queries_used,
            limit,
            retain=rule.allow_relief,
            early=False,
            focus_after=settings["focus_after"],
            focus_share=settings["focus_share"],
        )
        if not nxt:
            break
        block = nxt[0]

    def rerank(excluded):
        return ranked(model, rule, info, obs, memo, excluded)

    plans = (
        rerank(set())
        if policy.feedback
        else v4.designs(model, rule, info, obs, memo, exact=True, backup=True)
    )
    d = confirm(task, policy, ledger, soft, rule, plans, rerank, diag["attempts"])
    return deliver(task, ledger, hints, d)


def deliver(task, ledger, hints, d):
    if not d:
        return v4.decision(v4.METHOD_ID, ledger=ledger)
    if not d.box:
        return v4.decision(v4.METHOD_ID, ledger=ledger, action=d.action, regime="I")
    thresholds = {}
    for k, (lo, hi) in d.box.items():
        hint = hints.get(k, k) if hasattr(hints, "get") else k
        sensor, unit = hint if isinstance(hint, tuple) else (hint, None)
        thresholds[k] = dict(lower=lo, upper=hi, sensor=sensor, unit=unit)
    return v4.decision(
        v4.METHOD_ID,
        ledger=ledger,
        regime="II",
        thresholds=dict(
            action=d.action,
            thresholds=thresholds,
            covered_world_ids=d.worlds,
            possible_world_ids=d.worlds,
            coverage=len(d.worlds) / len(task.pool),
            require_all=True,
            requires_fresh_field_verification=True,
        ),
    )


class MissingCell(Exception):
    pass


def replay(task, adapter, tag, load, settings, policy):
    public = replace(
        task, budget=32, certification_seeds=(), search_seeds=task.search_seeds[:3]
    )
    if len(public.search_seeds) != 3:
        raise ValueError("Expected separate search and confirmation streams")
    return cache_replay(public, adapter, tag, load, settings, policy, decide)


def cache_replay(public, adapter, tag, load, settings, policy, decide):
    from ....experiments.track_a.phase3_core import cache_result, plain

    counts = Counter()
    diag = dict(
        cache_misses=0,
        search_by_action=counts,
        attempts=[],
        missing_keys=[],
        confirmation_queries=0,
    )

    def query(h, w, a, s):
        key = tag, h, w, a, s
        doc = load(key)
        if doc is None:
            diag["missing_keys"].append(key)
            diag["cache_misses"] += 1
            raise MissingCell
        if s == public.search_seeds[0]:
            counts[a] += 1
        else:
            diag["confirmation_queries"] += 1
        return cache_result(doc)

    ledger = PricedQueryLedger(public, query)
    try:
        result = decide(public, adapter, ledger, settings, policy, diag)
    except MissingCell:
        return None, diag
    finally:
        diag["queries_used"] = ledger.queries_used
        diag["cache_closed"] = not diag["missing_keys"]
    return dict(decision=plain(result), queries_used=ledger.queries_used), diag
