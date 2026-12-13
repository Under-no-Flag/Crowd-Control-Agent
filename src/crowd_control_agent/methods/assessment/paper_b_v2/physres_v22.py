"""PhysRes-Active v2.2. Only search observations enter the SK or policy design."""
from dataclasses import dataclass, replace
from itertools import combinations
from math import dist, sqrt
from statistics import mean

from .adaptive import _Measurements, _replicates
from .contracts import BASELINE, eligible_intervention, finite
from .decision import decision
from .interfaces import (
    Bounds, CertificateState, ConfirmationPlan, FacilityEvidence, ObservablePolicy, REASONS,
    ObservationModel, QueryBlock, feature_hints, solve_observable_rectangle,
)
from .physres_active import _affine_trend
from .sampling import OnlineSplit, buy_block, crn_keys, normalize_features
from .sk_search import StochasticKriging

METHOD_ID = "ours_physres_active_v2_2"


def interval_regret(panel, actions, paired=None):
    """Compare against every possibly safe competitor, including status quo."""
    def upper(w, row, a, b):
        if a == b:
            return 0.
        bound = row[a].cost[1] - row[b].cost[0]
        if paired and (w, a, b) in paired:
            bound = min(bound, paired[w, a, b])
        # The shared u0 cancels, so the paired delta intervals give a
        # second valid difference bound even between two interventions.
        if b == BASELINE:
            bound = min(bound, row[a].delta[1])
        elif a != BASELINE:
            bound = min(bound, row[a].delta[1]-row[b].delta[0])
        return max(0., bound)
    return {a: max((upper(w, row, a, b) for w, row in panel.items()
                    for b in row if row[b].safety[0] <= 0), default=0.) for a in actions}


def _centre(interval):
    return mean(interval)


class ResidualSK:
    """Immutable-by-construction search snapshot. Bands are empirical screens."""
    feasible = True

    def __init__(self, features, macro, rows, settings):
        self.features, self.macro, self.settings = features, macro, settings
        self.rows = {k: dict(v) for k, v in rows.items()}
        self.panel = {w: {} for w in features}
        self.trends = {}
        for a in next(iter(macro.values())):
            data = {w: _replicates(tuple(reps.values())) for (w, arm), reps in self.rows.items() if arm == a}
            prior = {w: (r[a].margin, r[a].J, r[a].J - r[BASELINE].J,
                         1. if r[a].effective else -1.) for w, r in macro.items()}
            models = []
            self.trends[a] = {}
            for i, (channel, noise, scale) in enumerate((
                    ("margin", .012, .045), ("J", .5, 1.), ("delta_J", .5, 1.), ("effect", .02, .15))):
                g = {w: p[i] for w, p in prior.items()}
                samples = [(g[w], mean(y[i])) for w, y in data.items()]
                alpha, rho = _affine_trend(samples, tuple(g.values()), noise)
                self.trends[a][channel] = dict(alpha=alpha, rho=rho, measured_worlds=len(data))
                residual = sum((y-alpha-rho*x)**2 for x, y in samples)
                amp = sqrt((2*scale**2 + residual)/(2+max(0, len(data)-1)))
                models.append(StochasticKriging(
                    amplitude=amp, length_scale=settings.length_scale, noise_floor=noise,
                    trend=lambda w, g=g, alpha=alpha, rho=rho: alpha + rho*g[w]
                ).fit(((features[w], y[i]) for w, y in data.items()), trend_inputs=data))
            for w, x in features.items():
                bands = []
                for i, model in enumerate(models):
                    p = model.predict(x, trend_input=w)
                    radius = settings.beta * p.sd
                    lo, hi = p.mean-radius, p.mean+radius
                    if w in data:
                        lo, hi = min(lo, min(data[w][i])), max(hi, max(data[w][i]))
                    if i == 1:
                        lo, hi = max(0., lo), max(0., hi)
                    bands.append((lo, hi))
                self.panel[w][a] = Bounds(*bands)

    @property
    def assumption_provenance(self):
        return dict(model="affine_macro_residual_sk", beta=self.settings.beta, trends=self.trends)

    def bounds(self, world_id, action):
        return self.panel[world_id][action]

    def counterexamples(self, action):
        return frozenset(w for (w, a), reps in self.rows.items() if a == action
                         and any(not r.safe for r, _ in reps.values()))

    def hypothetical_update(self, observations):
        rows = {k: dict(v) for k, v in self.rows.items()}
        for (w, a, s), y in observations.items():
            base = observations.get((w, BASELINE, s))
            if base is None:
                base = rows[w, BASELINE][s][0]
            rows.setdefault((w, a), {})[s] = y, base
        return ResidualSK(self.features, self.macro, rows, self.settings)


def _reason(cell, base, hurdle, rescue):
    if cell.safety[1] > 0:
        return "margin"
    if cell.effect[0] <= 0:
        return "effectiveness"
    if not rescue and base.safety[0] <= 0 and cell.delta[1] >= -hurdle:
        return "baseline_rescue_uncertain" if base.safety[1] > 0 else "hurdle"
    return None


def _screen(task, model, obs, pruned):
    status, failures, upper, eligible, unresolved = {}, {}, {}, {}, set()
    rejects = dict.fromkeys(REASONS, 0)
    baseline = model.counterexamples(BASELINE)
    failures[BASELINE] = baseline
    for w in model.panel:
        if model.bounds(w, BASELINE).safety[1] > 0:
            unresolved.add((w, BASELINE, "margin"))
    for a in task.actions[1:]:
        failed = failures[a] = model.counterexamples(a)
        if a in pruned:
            upper[a] = 0.
        elif not failed:
            upper[a] = 1.
        else:
            rect = solve_observable_rectangle(task.pool, set(model.panel)-failed, obs.verifiable_features, 0, obs)
            upper[a] = len(obs.guaranteed_triggers(task.pool, rect))/len(task.pool) if rect else 0.
        status[a] = "D" if upper[a] < task.tau_cond else "C" if failed else "U"
        eligible[a] = []
        for w, row in model.panel.items():
            reason = "margin" if a in pruned else _reason(row[a], row[BASELINE], task.hurdles[a], w in baseline)
            if reason:
                rejects[reason] += 1
                unresolved.add((w, a, reason))
            elif any(arm == a for _, arm in model.rows):
                eligible[a].append(w)
    return CertificateState(status, failures, upper, frozenset(unresolved)), eligible, rejects


def _signature(task, obs, macro):
    bounds = task.observation.feature_bounds
    signatures = {}
    for a in task.actions:
        keys = sorted(set().union(*(r[a].facility_margins for r in macro.values())))
        for w in task.pool:
            pred = macro[w.world_id][a]
            public = tuple(.5*(w.features[k]-bounds[k][0])/(bounds[k][1]-bounds[k][0])
                           for k in obs.verifiable_features)
            signatures[w.world_id, a] = (pred.margin, *(pred.facility_margins.get(k, 0.) for k in keys), *public)
    return signatures


@dataclass(frozen=True)
class CriticalAcquisition:
    task: object
    signatures: dict
    rows: dict
    ledger: object

    def distance(self, w, a):
        return min((dist(self.signatures[w, a], self.signatures[v, a]) for v, arm in self.rows if arm == a),
                   default=1.)

    def select(self, state, uncertainty, candidates):
        def score(block):
            w, a, _ = block.keys[-1]
            c = uncertainty.bounds(w, a)
            def boundary(interval, target=0.):
                radius = (interval[1]-interval[0])/2
                return radius/(1e-9 + radius + abs(_centre(interval)-target))
            coverage = self.distance(w, a)/(.05 + abs(_centre(c.safety)))
            priority = boundary(c.safety) + max(-1., min(1., c.safety[1])) + .35*coverage
            if a != BASELINE:
                priority += boundary(c.delta, -self.task.hurdles[a]) + int(c.effect[0] <= 0)
                others = [uncertainty.bounds(w, b) for b, s in state.status.items() if b != a and s == "U"]
                if others:
                    rival = min(others, key=lambda x: x.cost[1])
                    priority += boundary((c.cost[0]-rival.cost[1], c.cost[1]-rival.cost[0]))
            return (1 + priority)/block.cost(self.ledger)
        return max(candidates, key=score, default=None)


def _rule(task, obs, model, a, ids):
    slack = {w: -model.bounds(w, a).safety[1] for w in ids}
    rect = solve_observable_rectangle(task.pool, ids, obs.verifiable_features, task.tau_cond, obs, slack)
    return ObservablePolicy(a, rect) if rect else None


def _witnesses(model, policy, task, obs, signatures):
    a = policy.action
    _, possible = policy.trigger_sets(task.pool, obs)
    worlds = [w for w in model.panel if w in possible]
    def risk(w):
        return model.bounds(w, a).safety[1], model.macro[w][a].margin, model.bounds(w, a).delta[1]
    worlds.sort(key=risk, reverse=True)
    if a == BASELINE and len(worlds) > 2:
        first = worlds[0]
        second = max(worlds[1:], key=lambda w: dist(signatures[first, a], signatures[w, a])
                     / (.05 + abs(_centre(model.bounds(w, a).safety))))
        return first, second
    return tuple(worlds[:2])


def _block(policy, worlds, seeds):
    return QueryBlock(tuple(key for s in seeds for w in worlds for key in crn_keys(w, policy.action, s)))


def _design(task, obs, model, state, eligible, signatures, seeds, ledger, rejects):
    """Freeze all witnesses, including any second-order escalation, before purchase."""
    universal = [a for a, ids in eligible.items() if len(ids) == len(task.pool) and state.status[a] == "U"]
    regret = interval_regret(model.panel, universal)
    baseline = not state.failures[BASELINE] and all(r[BASELINE].safety[1] <= 0 for r in model.panel.values())
    base = ObservablePolicy(BASELINE)
    empty = QueryBlock()

    depth = model.settings.confirmation_mode == "depth" and len(seeds) >= 2

    def checks(policy):
        ids = _witnesses(model, policy, task, obs, signatures)
        if depth:
            full = _block(policy, ids[:2], seeds[:2])
            return full if ledger.can_afford(full.keys) else _block(policy, ids[:1], seeds[:2])
        q = _block(policy, ids, seeds[:1])
        if model.settings.enable_sign_conflict_guard and len(seeds) > 1:
            conflict = [w for w in ids if model.macro[w][policy.action].margin > 0]
            extra = _block(policy, conflict, seeds[1:2])
            if ledger.can_afford(q.keys + extra.keys):
                q = QueryBlock(q.keys + extra.keys)
        return q

    def best_rule(exclude=()):
        choices = []
        for a, ids in eligible.items():
            if state.status[a] == "D" or len(ids) < task.tau_cond*len(task.pool):
                continue
            allowed = [w for w in ids if w not in exclude and
                       (not exclude or model.macro[w][a].margin <= 0)]
            policy = _rule(task, obs, model, a, allowed)
            if policy:
                g, _ = policy.trigger_sets(task.pool, obs)
                choices.append(((len(g), -max(model.bounds(w, a).safety[1] for w in g)), policy))
            elif not exclude:
                rejects["observability"] += 1
        return max(choices, key=lambda x: x[0])[1] if choices else None

    primary = ObservablePolicy(min(regret, key=regret.get)) if universal else base if baseline else best_rule()
    q1 = checks(primary) if primary else empty
    backup, q2 = None, empty
    if primary and (not q1.keys or not ledger.can_afford(q1.keys)):
        rejects["confirmation"] += 1
        return ConfirmationPlan(None, None, empty), empty, regret
    if universal and not depth and ledger.remaining > len(q1.keys):
        backup = best_rule({w for w, _, _ in q1.keys})
        if backup:
            q2 = checks(backup)
            if not ledger.can_afford(q1.keys + q2.keys):
                backup, q2 = None, empty
    plan = ConfirmationPlan(primary, backup, q1, q2)
    base_check = checks(base) if baseline and universal else empty
    if not ledger.can_afford(plan.union.keys + base_check.keys):
        base_check = empty
    return plan, base_check, regret


@dataclass(frozen=True)
class PhysResActiveV22:
    enable_utilization_expansion: bool = True
    enable_sign_conflict_guard: bool = True
    enable_structural_risk: bool = True
    delta_min: float = .035
    beta_util: float = .09
    gamma_struct: float = .015
    tau_sub: float = .25
    tau_over: float = .1
    length_scale: float = .35
    beta: float = 1.5
    confirmation_reps: int = 1
    obs_model: ObservationModel | None = None
    facilities: FacilityEvidence = FacilityEvidence()
    confirmation_mode: str = "breadth"

    def __post_init__(self):
        if (any(type(flag) is not bool for flag in (self.enable_utilization_expansion,
                self.enable_sign_conflict_guard, self.enable_structural_risk))
                or any(not finite(x, nonnegative=True) for x in (
                    self.delta_min, self.beta_util, self.gamma_struct, self.tau_sub, self.tau_over, self.beta))
                or self.tau_sub+self.tau_over <= 0 or not finite(self.length_scale) or self.length_scale <= 0
                or self.confirmation_mode not in ("breadth", "depth")
                or type(self.confirmation_reps) is not int or self.confirmation_reps < 1):
            raise ValueError("Invalid v2.2 settings")

    def disturbance(self, p, structural=0.):
        utilization = min(1., max(0., (p+self.tau_sub)/(self.tau_sub+self.tau_over)))
        return (self.delta_min + self.enable_utilization_expansion*self.beta_util*utilization
                + self.enable_structural_risk*self.gamma_struct*max(0., structural))

    def _stress(self, pred, outcome, action):
        values = sorted(pred.facility_margins.values(), reverse=True)
        near_tie = len(values) > 1 and values[0]-values[1] < .05
        structural = .5*int(action != BASELINE) + .5*int(near_tie)
        native = self.facilities.maxima(outcome.facility_margins)
        macro = self.facilities.maxima(pred.facility_margins)
        if not native or max(native.values()) != outcome.margin:
            return outcome.margin + self.disturbance(pred.margin, structural)
        return max(y + self.disturbance(macro.get(g, pred.margin), structural) for g, y in native.items())

    def _confirm(self, task, policy, block, model, ledger, checks, role):
        if not block.keys or not ledger.can_afford(block.keys):
            return False
        a = policy.action
        outcomes = buy_block(ledger, block.keys)
        passed = True
        for w in dict.fromkeys(w for w, _, _ in block.keys):
            seeds = [s for v, arm, s in block.keys if v == w and arm == a]
            pred = model.macro[w][a]
            active = [outcomes[w, a, s] for s in seeds]
            unsafe = any(not y.safe for y in active)
            conflict = pred.margin > 0 and not unsafe
            stress = max(self._stress(pred, y, a) for y in active)
            ok = not unsafe and stress <= 0 and not (
                self.enable_sign_conflict_guard and conflict and len(seeds) < 2)
            for seed, y in zip(seeds, active, strict=True):
                base = outcomes[w, BASELINE, seed]
                if a != BASELINE:
                    ok &= eligible_intervention(a, chosen_safe=y.safe, effective=y.effective,
                                                baseline_violated=not base.safe, saving=base.J-y.J,
                                                hurdle=task.hurdles[a])
            checks.append(dict(role=role, world=w, action=a, seeds=seeds, passed=ok,
                               macro_margin=pred.margin, margin_upper=max(y.margin for y in active),
                               stressed_margin=stress, observed_violation=unsafe,
                               baseline_violated=any(not outcomes[w, BASELINE, s].safe for s in seeds),
                               positive_macro_conflict=conflict))
            passed &= ok
        return passed

    def _search(self, task, obs, macro, features, signatures, evidence, pruned):
        ledger = evidence.ledger
        arms = [a for a in task.actions if a not in pruned]
        shared = max(task.pool, key=lambda w: (
            mean(macro[w.world_id][a].margin for a in arms), -w.distance)).world_id
        evidence.initialize((shared,), arms)
        rescue_limit = 2 if task.budget >= 24 else 1
        rescues = 0
        while True:
            model = ResidualSK(features, macro, evidence.rows, self)
            state, eligible, rejects = _screen(task, model, obs, pruned)
            baseline_live = not state.failures[BASELINE]
            if baseline_live and all(s == "D" for s in state.status.values()):
                orders = 2 if self.confirmation_mode == "depth" and len(evidence.split.confirmation) >= 2 else 1
                reserve = min(evidence.split.confirmation_budget, orders * min(len(task.pool), 2))
                evidence.split = replace(evidence.split, search_budget=task.budget-reserve,
                                         confirmation_budget=reserve)
            options = [QueryBlock(crn_keys(w, a, s)) for w, a, s in evidence.choices(features, arms)
                       if (w, a) not in evidence.rows]
            if not options:
                break
            # Escrow the exact extra union only once both policies actually exist.
            if (6 <= ledger.remaining <= 13 and ledger.queries_used > len(arms)
                    and any(len(ids) == len(features) for ids in eligible.values())):
                trial, _, _ = _design(task, obs, model, state, eligible, signatures,
                                      evidence.split.confirmation, ledger, rejects.copy())
                if trial.d2:
                    escrow = trial.cost(ledger)
                    options = [b for b in options if b.cost(ledger) <= ledger.remaining - escrow]
                    if not options:
                        break
            active = [b for b in options if state.status.get(b.keys[-1][1]) == "U"]
            baseline = [b for b in options if b.keys[-1][1] == BASELINE and baseline_live]
            strategy = CriticalAcquisition(task, signatures, evidence.rows, ledger)
            phase = "decision_boundary"
            if active:
                # Cover a contrasting u0 world even when all cheap pairs share
                # the same previously purchased baseline.
                sparse = len({w for w, a in model.rows if a == BASELINE}) == 1
                fresh = [b for b in active if (b.keys[0][0], BASELINE) not in model.rows]
                candidates = (fresh or baseline) if sparse else active + baseline
                candidates = candidates or active
            else:
                candidates = []
                unresolved_universal = any(
                    state.status[a] == "U" and any((w, a) not in model.rows for w in features)
                    for a in task.actions[1:])
                if not unresolved_universal and rescues < rescue_limit:
                    by_arm = {}
                    for block in options:
                        w, a, _ = block.keys[-1]
                        if state.status.get(a) != "C":
                            continue
                        c = model.bounds(w, a)
                        # A single failed extreme can shift the entire affine trend.
                        # Keep the independent macro prediction for exploration only.
                        pred, base = macro[w][a], macro[w][BASELINE]
                        optimistic = eligible_intervention(
                            a, chosen_safe=pred.safe, effective=pred.effective,
                            baseline_violated=not base.safe, saving=base.J-pred.J, hurdle=task.hurdles[a])
                        if optimistic or (_centre(c.safety) <= 0 and _centre(c.effect) > 0 and
                            (w in state.failures[BASELINE] or _centre(model.bounds(w, BASELINE).safety) > 0
                             or _centre(c.delta) < -task.hurdles[a])):
                            by_arm.setdefault(a, []).append(block)
                    if by_arm:
                        best = max(by_arm, key=lambda a: (state.coverage[a], max(
                            -min(model.bounds(b.keys[-1][0], a).safety[1], macro[b.keys[-1][0]][a].margin)
                            for b in by_arm[a])))
                        candidates = by_arm[best]
                        phase = "conditional_rescue"
                if not candidates:
                    candidates = baseline
            block = strategy.select(state, model, candidates)
            if not block:
                break
            w, a, s = block.keys[-1]
            evidence.buy(w, a, s, phase)
            if phase == "conditional_rescue":
                rescues += 1
                y, base = evidence.rows[w, a][s]
                if not eligible_intervention(a, chosen_safe=y.safe, effective=y.effective,
                                             baseline_violated=not base.safe, saving=base.J-y.J,
                                             hurdle=task.hurdles[a]):
                    rescue_limit = rescues
        return model, state, eligible, rejects

    def __call__(self, task, adapter, ledger):
        hints = feature_hints(adapter, task)
        obs = self.obs_model or ObservationModel(tuple(hints))
        if not set(obs.verifiable_features) <= set(hints):
            raise ValueError("Observation model exceeds declared sensors")
        n = min(self.confirmation_reps, max(0, len(task.search_seeds)-1))
        cut = len(task.search_seeds)-n
        reserve = min(2*min(2, len(task.pool)), max(0, task.budget-2)) if n else 0
        features = {w.world_id: normalize_features(w.features, task.observation.feature_bounds) for w in task.pool}
        macro = {w.world_id: {a: adapter.predict_macro(task, w, a) for a in task.actions} for w in task.pool}
        if n >= 2 and self.confirmation_mode == "depth":
            reserve = min(4 * min(2, len(task.pool)), max(0, task.budget - len(task.actions)))
        elif n >= 2 and self.enable_sign_conflict_guard and any(
                row[a].margin > 0 for row in macro.values() for a in task.actions[1:]):
            reserve = min(2*reserve, max(reserve, task.budget-len(task.actions)))
        split = OnlineSplit(task.search_seeds[:cut], task.search_seeds[cut:], task.budget-reserve, reserve)
        evidence = _Measurements(ledger, split, early_veto=False)
        signatures = _signature(task, obs, macro)
        pruned = {a for a in task.actions[1:] if all(
            (row[a].conservation_margin_lower_bound or 0) > 0 for row in macro.values())}
        model, state, eligible, rejects = self._search(task, obs, macro, features, signatures, evidence, pruned)
        audit = evidence.audit()
        if any(r.key[2] not in split.search for r in ledger.call_log):
            raise ValueError("Contaminated search ledger")
        plan, base_check, regret = _design(task, obs, model, state, eligible, signatures,
                                            split.confirmation, ledger, rejects)
        checks = []

        def finish(**kwargs):
            return decision(METHOD_ID, ledger=ledger, **kwargs, diagnostics={
                **audit, "confirmation_queries": ledger.queries_used-audit["search_queries"],
                "confirmation_checks": checks, "confirmation_plan": plan, "baseline_check": base_check,
                "planned_confirmation_cost": len(plan.union.keys),
                "confirmation_reserve_extra": max(0, len(plan.union.keys)-audit["confirmation_budget"]),
                "action_states": state.status,
                "failure_witnesses": {a: tuple(w for w in features if w in ids) for a, ids in state.failures.items()},
                "coverage_upper": state.coverage, "eligible_worlds": eligible, "worst_regret": regret,
                "pruned_actions": tuple(sorted(pruned)), "rejection_counts": rejects,
                "inference": model.assumption_provenance, "settings": self,
            })

        for role, policy, block in (("primary", plan.d1, plan.q1), ("fallback", plan.d2, plan.q2),
                                    ("baseline", ObservablePolicy(BASELINE) if base_check.keys else None, base_check)):
            if policy is None:
                continue
            if policy.action == BASELINE and any(c["baseline_violated"] for c in checks):
                continue
            if not self._confirm(task, policy, block, model, ledger, checks, role):
                rejects["confirmation"] += 1
                continue
            if policy.action == BASELINE:
                measured = {w for w, a in model.rows if a == BASELINE}
                confirmed = {c["world"] for c in checks if c["action"] == BASELINE}
                extrapolated = len(measured) < 2 and len(features) > len(confirmed)
                if extrapolated and any(c["margin_upper"] > model.bounds(c["world"], BASELINE).safety[1]
                                        for c in checks if c["action"] == BASELINE):
                    rejects["confirmation"] += 1
                    continue
                return finish(regime="0", certified=True)
            if policy.rect is not None:
                g, p = policy.trigger_sets(task.pool, obs)
                thresholds = {}
                for k, (lo, hi) in policy.rect.items():
                    hint = hints[k] if hasattr(hints, "items") else k
                    sensor, unit = hint if isinstance(hint, tuple) else (hint, None)
                    thresholds[k] = dict(lower=lo, upper=hi, sensor=sensor, unit=unit)
                return finish(regime="II", thresholds=dict(
                    action=policy.action, thresholds=thresholds, require_all=True,
                    requires_fresh_field_verification=True, coverage=len(g)/len(features),
                    covered_world_ids=tuple(w for w in features if w in g),
                    possible_world_ids=tuple(w for w in features if w in p)))
            reversal = any(min(diff) < 0 < max(diff) for a, b in combinations(regret, 2)
                           for diff in [[_centre(row[a].cost)-_centre(row[b].cost) for row in model.panel.values()]])
            return finish(action=policy.action, regime="III" if reversal else "I")
        if state.failures[BASELINE] or any(c["baseline_violated"] for c in checks):
            all_failed = all(a in pruned or w in state.failures[a] or any(
                c["world"] == w and (c["observed_violation"] and c["action"] == a
                                      or a == BASELINE and c["baseline_violated"]) for c in checks)
                             for a in task.actions for w in features)
            return finish(regime="IV-a" if all_failed else "IV-b", alert=True)
        return finish()
