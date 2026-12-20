"""Online V4 controls. Each invocation owns its model, ledger and random stream."""

from dataclasses import dataclass, replace
from random import Random

import numpy as np

from ....evaluation.open_scene_metrics_v3 import Rule
from .contracts import BASELINE, BranchOutcome
from .decision import decision
from .physres_v4 import (
    ACTIVE, ObservationModel, PhysResActiveV4, _tails, affordable, confirm_keys,
    confirmation, designs, feature_hints, next_query, posterior,
)
from .rkhs_socp import RkhsSocpUncertaintySet, compress
from .rkhs_socp_v4 import LayeredModel, compare, split_margin
from .sampling import maximin_latin_hypercube_worlds
from .selective import FIXED_ID, FixedThreshold, threshold

NO_PRIOR_ID = "ours_v4_no_prior"
FLAT_ID = "ours_v4_flat"
FIXED_ARM_ID = "ours_v4_fixed_arm"
FIXED_PAIRS_ID = "fixed_arm_lhs_pairs"


class _ZeroPriorAdapter:
    def __init__(self, adapter, soft):
        self._adapter = adapter
        self._neutral = BranchOutcome(
            J=0.0, margin=0.0, effective=True, conservation_margin_lower_bound=None,
            facility_margins={"__neutral_hard__::hard": 0.0, f"__neutral_soft__::{soft[0]}": 0.0},
        )

    def __getattr__(self, name):
        return getattr(self._adapter, name)

    def predict_macro(self, task, world, action):
        return self._neutral


def _active(p):
    return PhysResActiveV4(p.variant, p.soft, p.rule, p.calibrated, p.focus_after,
                           p.focus_share, p.direct_only, p.uniform_seed)


@dataclass(frozen=True)
class A5oNoPrior(PhysResActiveV4):
    def __call__(self, task, adapter, ledger):
        result = _active(self)(task, _ZeroPriorAdapter(adapter, self.soft), ledger)
        return replace(result, method_id=NO_PRIOR_ID, diagnostics=dict(result.diagnostics, zero_prior=True))


class FlatLayeredModel(LayeredModel):
    """Use the same two physical channels without per-arm safety relaxation."""

    def __init__(self, task, macro, *, soft, all_cost=True, uncap=True, **options):
        self.soft = tuple(soft)
        self.all_cost = all_cost
        self.uncap = uncap
        RkhsSocpUncertaintySet.__init__(self, task, macro, hierarchical_relaxation=False, **options)
        priors = np.asarray([split_margin(macro[w][a], soft, macro=True) for w, a in self.cells]).T
        for g, raw in zip(("H", "S"), priors):
            self.prior[g] = compress(raw)
            if g == "H" or not uncap:
                self.prior[g] = np.minimum(self.prior[g], 0.35)
            self.noise[g] = self.noise["margin"]
            self.kernels[g] = self.kernels["margin"]


def _run_v4_with_model(params, task, adapter, ledger, *, model_cls, method_id, extra_diag):
    """Mirror the frozen V4 search and confirmation order with local model injection."""
    if (params.variant not in ACTIVE or len(task.search_seeds) not in (2, 3)
            or type(task.budget) is not int or task.budget < 12):
        raise ValueError("Expected registered budget and search/confirmation streams")
    retain = params.variant != "A3a"
    rng = None if params.uniform_seed is None else Random(params.uniform_seed)
    dynamic = params.variant not in ("A3a", "A3b")
    early = params.variant in ("A4b", "A5", "A5-lin", "A5-noLR")
    radius = params.calibrated if params.variant.startswith("A5") else 2.0
    search, *seeds = task.search_seeds
    hints = feature_hints(adapter, task)
    obs = ObservationModel(tuple(hints))
    macro = {w.world_id: {a: adapter.predict_macro(task, w, a) for a in task.actions} for w in task.pool}
    model = model_cls(
        task,
        macro,
        soft=params.soft,
        radius=radius,
        solver_mode="linear" if params.variant.endswith("-lin") else "socp",
        enable_signed_low_rank=not params.variant.endswith("-noLR"),
    )
    memo = {}
    queries = {}
    trace = []
    tails = _tails(model)
    init_reserve = 4 * len(seeds) if dynamic else 8
    if len(tails) + init_reserve > task.budget:
        raise ValueError("Insufficient budget for tails and confirmation reserve")
    for w in tails:
        key = (w, BASELINE, search)
        queries[key] = ledger.query(*key)
    model = model.hypothetical_update(queries)
    while True:
        if isinstance(model, FlatLayeredModel) and any(not model.model(g).feasible for g in ("H", "S")):
            return decision(method_id, ledger=ledger, diagnostics=dict(
                status="no_candidate", reason="infeasible_joint_ball", trace=trace,
                search_queries=ledger.queries_used, confirmation_seeds=tuple(seeds), **extra_diag))
        info = posterior(model, params.rule, retain=retain)
        plans = designs(model, params.rule, info, obs, memo, direct_only=params.direct_only)
        required = len(set(confirm_keys(plans[0], seeds))) if plans else 4 * len(seeds)
        reserve = required if dynamic else 8
        limit = task.budget - reserve
        if ledger.queries_used >= limit:
            break
        nxt = next_query(
            model,
            info,
            params.rule,
            obs,
            memo,
            limit - ledger.queries_used,
            limit,
            retain=retain and params.rule.allow_relief,
            direct_only=params.direct_only,
            rng=rng,
            early=early,
            focus_after=params.focus_after,
            focus_share=params.focus_share,
        )
        if not nxt:
            break
        block, focused, gain = nxt
        if not affordable(ledger.queries_used, len(block), reserve, task.budget):
            raise ValueError("Budget invariant")
        trace.append((ledger.queries_used, reserve, block, focused, gain))
        model = model.hypothetical_update({k: ledger.query(*k) for k in block})
    n = ledger.queries_used
    plans = designs(model, params.rule, info, obs, memo, exact=True, backup=True, direct_only=params.direct_only)
    checks = {}
    log = []
    choice = None
    union = set()
    for d in plans:
        needed = confirm_keys(d, seeds)
        if len(union | set(needed)) + n > task.budget:
            log.append("late_candidate_unconfirmed")
            continue
        union.update(needed)
        for k in needed:
            if k not in checks:
                checks[k] = ledger.query(*k)
        verdict = confirmation(task, d, seeds, checks, params.soft, params.rule)
        log.append(verdict)
        if verdict == "pass":
            choice = d
            break
    # Diagnostics are separate from the execution fields; an absent confirmation never acts.
    diag = dict(
        search_queries=n,
        confirmation_seeds=tuple(seeds),
        status="pass" if choice else (log[0] if log else "no_candidate"),
        trace=trace,
        attempts=log,
        proposals=plans,
        grade=choice.grade if choice else None,
        focused=sum(i[3] for i in trace),
        radius=radius,
    )
    diag.update(extra_diag)
    if not choice:
        return decision(method_id, ledger=ledger, diagnostics=diag)
    if not choice.box:
        return decision(method_id, ledger=ledger, action=choice.action, regime="I", diagnostics=diag)
    thresholds = {}
    for k, (lo, hi) in choice.box.items():
        hint = hints.get(k, k) if hasattr(hints, "get") else k
        sensor, unit = hint if isinstance(hint, tuple) else (hint, None)
        thresholds[k] = dict(lower=lo, upper=hi, sensor=sensor, unit=unit)
    return decision(
        method_id,
        ledger=ledger,
        regime="II",
        diagnostics=diag,
        thresholds=dict(
            action=choice.action,
            thresholds=thresholds,
            covered_world_ids=choice.worlds,
            possible_world_ids=choice.worlds,
            coverage=len(choice.worlds) / len(task.pool),
            require_all=True,
            requires_fresh_field_verification=True,
        ),
    )


@dataclass(frozen=True)
class A5oFlat(PhysResActiveV4):
    def __call__(self, task, adapter, ledger):
        return _run_v4_with_model(self, task, adapter, ledger, model_cls=FlatLayeredModel,
                                  method_id=FLAT_ID, extra_diag={"hierarchical_relaxation": False})


class _SubtaskAdapter:
    """Keep the scene's full menu while the search considers only two actions."""

    def __init__(self, adapter, full_task):
        self._adapter = adapter
        self._full_task = full_task

    def __getattr__(self, name):
        value = getattr(self._adapter, name)
        if name in ("verifiable_feature_hints", "verifiable_features") and callable(value):
            return lambda task: value(self._full_task)
        return value

    def predict_macro(self, task, world, action):
        return self._adapter.predict_macro(self._full_task, world, action)

    def build_verification_rule(self, task, action, eligible_world_ids):
        return self._adapter.build_verification_rule(self._full_task, action, eligible_world_ids)

    def extract_feedback_signals(self, task):
        return self._adapter.extract_feedback_signals(self._full_task)

    def task_context_features(self, task):
        return self._adapter.task_context_features(self._full_task)


@dataclass(frozen=True)
class A5oFixedArm:
    action: str
    variant: str
    soft: tuple
    rule: Rule
    calibrated: float
    focus_after: tuple
    focus_share: tuple
    direct_only: bool = False
    uniform_seed: int | None = None

    def __call__(self, task, adapter, ledger):
        if self.action not in task.actions[1:]:
            raise ValueError("Invalid fixed arm")
        actions = (BASELINE, self.action)
        subtask = replace(task, actions=actions, hurdles={a: task.hurdles[a] for a in actions})
        result = _active(self)(subtask, _SubtaskAdapter(adapter, task), ledger)
        return replace(result, method_id=FIXED_ARM_ID, diagnostics=dict(result.diagnostics, fixed_arm=self.action))


@dataclass(frozen=True)
class FixedPairsThreshold:
    action: str
    soft: tuple
    rule: Rule

    def __call__(self, task, adapter, ledger):
        hints = feature_hints(adapter, task)
        if self.action not in task.actions[1:] or not hints or not task.search_seeds or task.budget < 2:
            raise ValueError("Require a fixed arm, sensor, search order and at least one pair")
        seed = task.search_seeds[0]
        design = maximin_latin_hypercube_worlds(task, min(len(task.pool), task.budget // 2))
        grades = {}
        for w in design:
            base = ledger.query(w.world_id, BASELINE, seed)
            act = ledger.query(w.world_id, self.action, seed)
            grades[w.world_id] = compare(task, self.action, [base], [act], self.soft).classify(self.rule)[0]
        best = threshold(task.pool, hints, grades, task.tau_cond)
        diag = dict(status="pass" if best else "no_candidate", search_queries=ledger.queries_used,
                    confirmation_seeds=(), fit=list(grades.items()))
        if best is None:
            return decision(FIXED_PAIRS_ID, ledger=ledger, diagnostics=diag)
        _, covered, name, bounds, _ = best
        if len(covered) == len(task.pool):
            return decision(FIXED_PAIRS_ID, ledger=ledger, action=self.action, regime="I", diagnostics=diag)
        hint = hints.get(name, name) if hasattr(hints, "get") else name
        sensor, unit = hint if isinstance(hint, tuple) else (hint, None)
        rect = dict(action=self.action, covered_world_ids=covered, possible_world_ids=covered,
                    coverage=len(covered) / len(task.pool),
                    thresholds={name: dict(lower=bounds[0], upper=bounds[1], sensor=sensor, unit=unit)})
        return decision(FIXED_PAIRS_ID, ledger=ledger, regime="II", thresholds=rect, diagnostics=diag)


def register_v4_campaign_methods(registry):
    for mid, factory in ((NO_PRIOR_ID, A5oNoPrior), (FLAT_ID, A5oFlat), (FIXED_ARM_ID, A5oFixedArm),
                         (FIXED_PAIRS_ID, FixedPairsThreshold), (FIXED_ID, FixedThreshold)):
        if mid not in registry.method_ids:
            registry.register(mid, factory, online=True)
    return registry
