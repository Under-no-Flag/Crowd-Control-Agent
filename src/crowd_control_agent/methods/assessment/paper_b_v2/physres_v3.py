"""Priced finite-pool certificate search with independent, frozen confirmation."""
from dataclasses import dataclass, field
from itertools import combinations
from math import ceil

import numpy as np

from .adaptive import _Measurements
from .contracts import BASELINE
from .decision import decision
from .interfaces import (Bounds, CertificateState, ConfirmationPlan, ObservationModel,
                         ObservablePolicy, QueryBlock, REASONS, feature_hints, solve_observable_rectangle)
from .physres_v22 import PhysResActiveV22, _block, _reason, interval_regret
from .rkhs_socp import RkhsSocpUncertaintySet, physical, physical_cost, validate_relaxation
from .sampling import OnlineSplit, crn_keys

METHOD_ID = "ours_physres_active_v3"
UNRESOLVED_CAUSES = (
    "physically_infeasible",
    "no_admissible_policy",
    "model_incompatible",
    "budget_exhausted",
)
RESOLUTION_STATUSES = ("resolved", *UNRESOLVED_CAUSES)


def _active_actions(model, state):
    return tuple(a for a in model.task.actions if a == BASELINE or state.status.get(a) != "D")


def _surviving_actions(model, state):
    return [a for a in model.task.actions if a != BASELINE and state.status.get(a) != "D"]


def _is_spatially_infeasible(model, state) -> bool:
    """Only spatial witnesses can rule out the required coverage for every action."""
    candidates = model.task.actions[1:]
    n = len(model.macro)
    return bool(candidates) and n > 0 and all(
        (n - len(state.failures.get(a, frozenset()))) / n < model.task.tau_cond
        for a in candidates
    )


def _classify_resolution(model, state, stop, checks, *, resolved: bool) -> tuple[str, str | None]:
    if resolved:
        return "resolved", None
    all_candidates_eliminated = bool(state.status) and all(s == "D" for s in state.status.values())
    baseline_failed = bool(state.failures.get(BASELINE)) or any(c.get("baseline_violated") for c in checks)
    if baseline_failed and _is_spatially_infeasible(model, state):
        return "physically_infeasible", "physically_infeasible"
    if all_candidates_eliminated and (stop in ("overload", "no_admissible_policy") or baseline_failed):
        return "no_admissible_policy", "no_admissible_policy"
    if not model.feasible:
        return "model_incompatible", "model_incompatible"
    if model.hierarchical_relaxation:
        surviving = _surviving_actions(model, state)
        baseline_incompatible = not baseline_failed and model.relaxation_summary((BASELINE,))[1] > model.radius_cap
        all_surviving_incompatible = bool(surviving) and all(
            model.relaxation_summary((a,))[1] > model.radius_cap for a in surviving)
        if baseline_incompatible or all_surviving_incompatible:
            return "model_incompatible", "model_incompatible"
    return "budget_exhausted", "budget_exhausted"


def _ineligible(model, a, bad):
    """Only a paid baseline on the same search seed can refute the saving."""
    excluded = set(bad)
    for (w, arm, seed), y in model.observations.items():
        if arm != a:
            continue
        base = model.observations.get((w, BASELINE, seed))
        if not y.effective or (base is not None and base.safe and y.J + model.task.hurdles[a] >= base.J):
            excluded.add(w)
    return frozenset(excluded)


def _elimination_causes(model, state, obs, *, cond_coverage_rank: bool) -> dict[str, str]:
    """Distinguish world-count shortfalls from limits of observable rectangles."""
    n, tau = len(model.macro), model.task.tau_cond
    causes = {}
    for a in model.task.actions[1:]:
        if state.status.get(a) != "D":
            continue
        bad = state.failures.get(a, frozenset())
        if (n - len(bad)) / n < tau:
            causes[a] = "spatial_safety"
            continue
        inel = _ineligible(model, a, bad) if cond_coverage_rank else bad
        if (n - len(inel)) / n < tau:
            causes[a] = "eligibility"
            continue
        rect_bad = solve_observable_rectangle(
            model.task.pool, set(model.macro) - bad, obs.verifiable_features, tau, obs
        )
        cov_bad = len(obs.guaranteed_triggers(model.task.pool, rect_bad)) / n if rect_bad else 0.0
        causes[a] = ("spatial_and_observable_rectangle" if cov_bad < tau
                     else "eligibility_and_observable_rectangle")
    return causes


def _state(model, obs, cache, rectangles=None):
    task = model.task
    status, coverage, failures, unresolved = {}, {}, {}, set()
    for a in task.actions:
        bad = model.counterexamples(a) | frozenset(
            w for w in model.macro if model.floor[model.index[w, a]] > 0)
        failures[a] = bad
        # The caller supplies a rectangle cache only for conditional coverage ranking.
        ineligible = bad
        if a != BASELINE:
            if rectangles is not None:
                ineligible = _ineligible(model, a, bad)
            if ineligible not in cache:
                rect = solve_observable_rectangle(task.pool, set(model.macro)-ineligible,
                                                  obs.verifiable_features, task.tau_cond, obs)
                if rectangles is not None:
                    rectangles[ineligible] = rect
                cache[ineligible] = len(obs.guaranteed_triggers(task.pool, rect))/len(task.pool) if rect else 0.
            coverage[a] = cache[ineligible]
            status[a] = "D" if coverage[a] < task.tau_cond else "C" if ineligible else "U"
        if status.get(a) != "D":
            for w in model.macro.keys()-ineligible:
                unresolved.add((w, a, "margin"))
    return CertificateState(status, failures, coverage, frozenset(unresolved))


class _Ambiguity:
    """Freeze the active requirements and possible competitors for one acquisition."""

    def __init__(self, model, state, centre, width):
        self.h = np.array([model.task.hurdles[a] for a in model.arms])/model.delta_units
        self.cost_units = model.cost_units
        self.base = model.base
        self.n = len(model.task.actions)
        base = model.arms == BASELINE
        active = np.array([(w, a, "margin") in state.unresolved for w, a in model.cells])
        if "U" in state.status.values():
            active &= np.array([a == BASELINE or state.status[a] == "U" for a in model.arms])
        self.mask = np.array([~base, ~base, ~base, base, ~base]) & active
        self.count = max(1, self.mask.sum())
        self.competitors = active & (centre[0]-width[0] <= 0)

    def __call__(self, centre, width):
        """Vectorized over the leading fantasy axis. Wider intervals cannot decrease psi."""
        def psi(lo, hi, scale):
            return ((lo <= 0) & (hi > 0))*np.minimum(1., (hi-lo)/scale)
        m, d, j, effect = (centre-width).transpose(1, 0, 2)
        M, D, J, Effect = (centre+width).transpose(1, 0, 2)
        safety = psi(m, M, .5)
        hurdle = psi(d+self.h, D+self.h, 1.)*(m[:, self.base] <= 0)
        def rival(cost):
            other = np.where(self.competitors, cost, np.inf).reshape(len(cost), -1, self.n)
            return other.min(axis=2)[:, self.base//self.n]
        j, J = physical_cost(j)*self.cost_units, physical_cost(J)*self.cost_units
        low, high = rival(j), rival(J)
        # No potentially safe competitor means no regret comparison.
        comparable = np.isfinite(low)
        gap = psi(j-np.where(comparable, high, j), J-np.where(comparable, low, J), self.cost_units)
        conditional = np.maximum(safety, np.maximum(hurdle, psi(-Effect, -effect, 2.)))
        values = np.stack((safety, hurdle, gap, safety, conditional), axis=1)*self.mask
        return .35*values.max(axis=(1, 2))+.65*values.sum(axis=(1, 2))/self.count, values.sum(axis=1)


def _slack_rectangle(model, a, allowed, centre, width, obs, rect, *, prefer_macro_safe: bool = False):
    task = model.task

    def risk(w):
        i = model.index[w, a]
        margin = model.macro[w][a].margin
        upper = centre[0, i] + width[0, i]
        return (margin > 0, upper, margin) if prefer_macro_safe else (upper, margin)

    ranked = sorted((w for w in model.macro if w in allowed), key=risk)
    # A pure box remains feasible as the prefix grows. Find the first
    # feasible prefix without enumerating every intermediate sensor grid.
    start = ceil(max(task.tau_cond, .30) * len(task.pool))
    end = len(ranked)
    size = start
    while start < end:
        candidate = solve_observable_rectangle(task.pool, ranked[:size], obs.verifiable_features,
                                               task.tau_cond, obs)
        if candidate:
            end, rect = size, candidate
        else:
            start = size + 1
        size = (start + end) // 2
    return rect


@dataclass
class CertificateCompletionAcquisition:
    ledger: object
    top_k: int = 8
    blend: float = .3
    cond_coverage_rank: bool = False
    obs_model: ObservationModel | None = None
    rectangles: dict | None = None
    search_budget: int | None = None
    single_confirm_seed: bool = False
    _targets: dict = field(default_factory=dict, init=False, repr=False)

    def __post_init__(self):
        if not 0 <= self.blend <= 1 or not 8 <= self.top_k <= 12:
            raise ValueError("Invalid fantasy screen")

    @staticmethod
    def _focus(model, state, blocks, preferred, focus, centre, width, *,
               cond_coverage_rank=False, obs_model=None, rectangles=None, remaining_search_budget=None,
               total_search_budget=None, targets=None, single_confirm_seed=False):
        prefer_macro_safe = model.hierarchical_relaxation and single_confirm_seed
        conditional = cond_coverage_rank and focus == "C"
        probes = {q.keys[-1][0]: q for q, price in blocks if q.keys[-1][1] == BASELINE and price == 1}
        # Rank on public predictions, vetoing paid failures. Do not mix
        # observed absolute costs and macro costs on different scales.
        observed = {(w, a): y for (w, a, _), y in model.observations.items()}
        def rank(a):
            misses, regret, costs = 0, 0., 0.
            blocked = not conditional and not model.model("delta", a).feasible
            for w, row in model.macro.items():
                y, base = row[a], row[BASELINE]
                if conditional:
                    y, base = observed.get((w, a), y), observed.get((w, BASELINE), base)
                elif (w, a) in observed:
                    y, base = observed[w, a], observed[w, BASELINE]
                    # With one search seed this cell cannot be remeasured.
                    # Give a viable rival priority if even its paid pair
                    # has insufficient slack for the two noise terms.
                    if base.safe:
                        i = model.index[w, a]
                        slack = base.J-y.J-model.task.hurdles[a]
                        blocked |= slack <= 2*model.noise["delta"][i]*model.arm_delta_scale[a]
                misses += int(not y.safe or not y.effective or
                              (base.safe and y.J+model.task.hurdles[a] >= base.J))
                best = min((p.J for p in row.values() if p.safe), default=row[a].J)
                regret = max(regret, row[a].J-best)
                costs += row[a].J
            if conditional:
                return -state.coverage[a], misses, costs, a
            # A public safety warning is still testable. Prefer a predicted
            # saving over repeatedly probing an already blocked contender.
            saves = all(row[a].J+model.task.hurdles[a] < row[BASELINE].J for row in model.macro.values())
            return blocked or not saves, misses, blocked, regret, costs, a
        # A lone baseline probe may still fit when a new pair costs too much.
        candidates = ({a for a, status in state.status.items() if status == "C"} if conditional
                      else {q.keys[-1][1] for q, _ in preferred})
        arms = sorted(candidates, key=rank)
        rescue = np.array([w in state.failures[BASELINE] for w in model.macro])
        if model.hierarchical_relaxation:
            base_ids = np.flatnonzero(model.arms == BASELINE)
            rescue |= centre[0, base_ids] - width[0, base_ids] > 0
            probes = {w: probes[w] for w, unsafe in zip(model.macro, rescue) if not unsafe and w in probes}
            n_u0 = sum(arm == BASELINE for _, arm, _ in model.observations)
            if total_search_budget is None:
                total_search_budget = model.task.budget
        if not conditional and not state.failures[BASELINE] and all(
                row[a].J+model.task.hurdles[a] >= row[BASELINE].J
                for a in arms for row in model.macro.values()):
            # In a no-saving panel, spread paired probes across arms that
            # can still reach conditional coverage, reusing paid baselines.
            pending = []
            for a in state.status:
                if state.status[a] == "D":
                    continue
                mask = model.arms == a
                possible = ((physical_cost(centre[1, mask]-width[1, mask])*model.arm_delta_scale[a]
                             < -model.task.hurdles[a]) & (centre[0, mask]-width[0, mask] <= 0)
                            & (centre[3, mask]+width[3, mask] > 0))
                worlds = {w for w, ok in zip(model.macro, possible) if ok} - state.failures[a]
                if len(worlds) >= model.task.tau_cond*len(model.macro):
                    pending.extend((q, price) for q, price in blocks
                                   if q.keys[-1][1] == a and q.keys[-1][0] in worlds)
            if pending:
                def info(item):
                    q, price = item
                    w, a, _ = q.keys[-1]
                    # Only a safe pair supplies a delta slab. Prefer public
                    # slack on both branches over a likely censored probe.
                    row = model.macro[w]
                    slack = max(0., -max(row[a].margin, row[BASELINE].margin))
                    return width[1, model.index[w, a]]*slack/price
                return [max(pending, key=info)]
        # Two plausible saving policies need a common stress comparison.
        # Probe each at its weakest saving and where it most increases
        # public load relative to the baseline, sharing the same seed.
        savers = [a for a in arms if all(row[a].J+model.task.hurdles[a] < row[BASELINE].J
                                        for row in model.macro.values())]
        if focus == "U" and len(savers) >= 2 and any(row[BASELINE].safe for row in model.macro.values()):
            for a in savers[:2]:
                if not model.model("delta", a).feasible:
                    continue
                pending = {q.keys[-1][0]: (q, price) for q, price in preferred if q.keys[-1][1] == a}
                weak = max(model.macro, key=lambda w: model.macro[w][a].J-model.macro[w][BASELINE].J)
                stress = max(model.macro, key=lambda w: model.macro[w][a].margin-model.macro[w][BASELINE].margin)
                for w in (weak, stress):
                    if w in pending:
                        return [pending[w]]
        # Once both saving contenders have been screened, resolve their
        # remaining requirements and regret before probing unrelated arms.
        viable = [a for a in savers if model.model("delta", a).feasible]
        if focus == "U" and len(viable) >= 2 and any(row[BASELINE].safe for row in model.macro.values()):
            arms = viable[:2]
        for a in arms:
            if focus == "U" and not model.model("delta", a).feasible and not rescue.all():
                continue
            mask = model.arms == a
            safety = ((centre[0, mask]+width[0, mask] > 0)
                      | (centre[3, mask]-width[3, mask] <= 0))
            hurdle = ~rescue & (centre[1, mask]+width[1, mask] >= -model.task.hurdles[a]/model.arm_delta_scale[a])
            todo = {w for w, need in zip(model.macro, safety | hurdle) if need}
            if model.hierarchical_relaxation:
                excluded = _ineligible(model, a, state.failures[a]) if conditional else state.failures[a]
                a_clean = sum(b == a and w not in excluded for w, b in observed)
            if conditional:
                if obs_model is None:
                    raise ValueError("Conditional coverage ranking requires an observation model")
                failed = excluded if model.hierarchical_relaxation else _ineligible(model, a, state.failures[a])
                allowed = set(model.macro) - failed
                rect = (rectangles[failed] if rectangles is not None and failed in rectangles else
                        solve_observable_rectangle(model.task.pool, allowed,
                                                   obs_model.verifiable_features, model.task.tau_cond, obs_model))
                if not rect:
                    continue
                # A rule must be safe even at the edge of the sensor error box.
                pool = model.task.pool
                todo_rect = todo & obs_model.possible_triggers(pool, rect)
                if remaining_search_budget is None:
                    remaining_search_budget = model.task.budget - len(model.observations)
                if len(pool) > 16 and len(todo_rect) > max(4, remaining_search_budget // 2):
                    # Keep one target as widths change. A new paid exclusion
                    # invalidates the box and requires a fresh purity check.
                    key = a, failed
                    if targets is not None and key in targets:
                        sub_rect = targets[key]
                    else:
                        sub_rect = _slack_rectangle(model, a, allowed, centre, width, obs_model, rect,
                                                    prefer_macro_safe=prefer_macro_safe)
                        if targets is not None:
                            targets[key] = sub_rect
                    todo_rect = todo & obs_model.possible_triggers(pool, sub_rect) or todo_rect
                todo = todo_rect
            elif (model.hierarchical_relaxation and cond_coverage_rank and focus == "U"
                  and obs_model is not None and len(model.task.pool) > 16):
                if remaining_search_budget is None:
                    remaining_search_budget = total_search_budget - len(model.observations)
                if ((a_clean >= 6 or remaining_search_budget <= total_search_budget // 2)
                        and len(todo) > max(4, remaining_search_budget)):
                    # Keep a viable conditional target while the arm is still universal.
                    key = a, state.failures[a], "U"
                    if targets is not None and key in targets:
                        sub_rect = targets[key]
                    else:
                        allowed = set(model.macro) - state.failures[a]
                        base_rect = solve_observable_rectangle(
                            model.task.pool, allowed, obs_model.verifiable_features, model.task.tau_cond, obs_model)
                        sub_rect = None
                        if base_rect:
                            sub_rect = _slack_rectangle(model, a, allowed, centre, width, obs_model, base_rect,
                                                        prefer_macro_safe=prefer_macro_safe)
                            if targets is not None:
                                targets[key] = sub_rect
                    if sub_rect:
                        todo = (todo & obs_model.possible_triggers(model.task.pool, sub_rect)) or todo
            pending = [(q, price) for q, price in preferred
                       if q.keys[-1][1] == a and q.keys[-1][0] in todo]
            probe_worlds = set()
            if model.hierarchical_relaxation and state.failures[BASELINE]:
                # Bound baseline spending by evidence for this arm, not its rivals.
                safety_todo = {w for w, need in zip(model.macro, safety) if need}
                hurdle_only = todo - safety_todo
                if not pending or (a_clean >= 1 and n_u0 <= a_clean + 6 and n_u0 < total_search_budget // 2):
                    probe_worlds = todo
                elif a_clean >= 1:
                    probe_worlds = hurdle_only
            elif not model.hierarchical_relaxation:
                if state.failures[BASELINE] and (conditional or (pending and sum(b == a for _, b in observed) >= 2)):
                    probe_worlds = todo
            if probe_worlds:
                for w, q in probes.items():
                    row = model.macro[w]
                    if (w in probe_worlds and not row[BASELINE].safe and row[a].safe
                            and row[a].J+model.task.hurdles[a] >= row[BASELINE].J):
                        return [(q, 1)]
            if pending:
                # For a saving-led intervention, sample the weakest relative
                # hurdle first. The margin kernel alone misses large delta
                # uncertainty when the paired baseline was unsafe.
                h = model.task.hurdles[a]/model.arm_delta_scale[a]
                saving = [(q, price) for q, price in pending
                          if model.prior["delta"][model.index[q.keys[-1][:2]]] < -h
                          and q.keys[-1][0] not in state.failures[BASELINE]]
                if saving and any(model.macro[q.keys[-1][0]][BASELINE].safe for q, _ in saving):
                    def risk(item):
                        i = model.index[item[0].keys[-1][:2]]
                        return (centre[1, i]+width[1, i]+h)/(-model.prior["delta"][i]-h)
                    if max(map(risk, saving)) > 0:
                        return [max(saving, key=risk)]
                if focus == "U" and len(arms) > 1 and a == arms[1] and rescue.all():
                    # With no safe baseline, choose the most uncertain
                    # regret comparison among the remaining safety probes.
                    lead = arms[0]
                    gap = np.maximum(model.linear_cost_diff(a, lead), model.linear_cost_diff(lead, a))
                    weights = dict(zip(model.macro, gap))
                    return [max(pending, key=lambda item: weights[item[0].keys[-1][0]]/item[1])]
                return pending

        if conditional:
            return []
        # Resolve the largest remaining pairwise regret uncertainty.
        if len(arms) >= 2:
            a, b = arms[:2]
            # Compare in physical units and complete shared-seed pairs at
            # the worlds with the largest plausible regret.
            if model.observations:
                gap = np.maximum(model.linear_cost_diff(a, b), model.linear_cost_diff(b, a))
            else:
                left, right = [model.arms == arm for arm in (a, b)]
                def upper(mask):
                    cost = physical_cost(centre[2, mask]+width[2, mask])*model.cost_units[mask]
                    delta = physical_cost(centre[1, mask]+width[1, mask])*model.delta_units[mask]
                    return np.where(rescue, cost, delta)
                gap = abs(upper(left)-upper(right))
            weights = dict(zip(model.macro, gap))
            return [max((item for item in preferred if item[0].keys[-1][1] in arms[:2]),
                        key=lambda item: weights[item[0].keys[-1][0]]/item[1])]
        return preferred

    def select(self, state, uncertainty, candidates):
        model = uncertainty
        paid = {r.key for r in self.ledger.call_log}
        blocks = [(q, q.cost(self.ledger)) for q in candidates]
        blocks = [(q, price) for q, price in blocks if 0 < price <= self.ledger.remaining]
        if not blocks:
            return None
        # Once all universal candidates are refuted, keep buying CRNs
        # for the surviving conditional rectangles.
        focus = "U" if "U" in state.status.values() else "C"
        preferred = [(q, price) for q, price in blocks
                     if state.status.get(q.keys[-1][1]) == focus]
        channels = ("margin", "delta", "J", "effect")
        envelopes = [model.model(g) for g in channels]
        noise = np.array([model.noise[g] for g in channels])
        centre = np.array([model.prior[g]+e.mean for g, e in zip(channels, envelopes)])
        width = np.array([e.width for e in envelopes])+noise
        if model.hierarchical_relaxation:
            mean, half = model.safety_linear_arrays("margin")
            centre[0], width[0] = model.prior["margin"]+mean, half+noise[0]
        if preferred or (self.cond_coverage_rank and focus == "C" and "C" in state.status.values()):
            blocks = self._focus(model, state, blocks, preferred, focus, centre, width,
                                 single_confirm_seed=self.single_confirm_seed,
                                 cond_coverage_rank=self.cond_coverage_rank, obs_model=self.obs_model,
                                 rectangles=self.rectangles, targets=self._targets,
                                 total_search_budget=(model.task.budget if self.search_budget is None
                                                      else self.search_budget),
                                 remaining_search_budget=(
                                     self.ledger.remaining if self.search_budget is None
                                     else self.search_budget - self.ledger.queries_used))
            if not blocks:
                return None
        if len(blocks) == 1:
            return blocks[0][0]
        e = envelopes[0]
        ambiguity = _Ambiguity(model, state, centre, width)
        before, importance = ambiguity(centre[None], width)
        before, importance = before[0], importance[0]
        # After restriction an arm's fantasy cannot shrink a different arm.
        designs = [(k, env, slice(None)) for k, env in enumerate(envelopes)]
        if model.hierarchical_relaxation and not e.feasible:
            cov = np.zeros_like(e.K)
            designs = designs[1:]
            for a in model.task.actions:
                arm = model.safety_model("margin", a)[0]
                ids = np.flatnonzero(model.arms == a)
                cov[np.ix_(ids, ids)] = arm.K[np.ix_(ids, ids)] - arm.k[:, ids].T @ arm.W[:, ids]
                designs.append((0, arm, ids))
        else:
            cov = e.K-e.k.T@e.W
        gain = (cov**2 @ (importance+.01))/np.maximum(cov.diagonal(), 1e-10)
        def screen(item):
            q, price = item
            return sum(gain[model.index[w, a]] for w, a, s in q.keys if (w, a, s) not in paid)/price

        def score(item):
            q, price = item
            # Safe-only cost channels can have different paid designs.
            # Condition a public fantasy on each channel's own observations.
            fantasy = model.hypothetical_update({k: model.macro[k[0]][k[1]] for k in q.keys if k not in paid})
            idx = [model.index[w, a] for w, a, s in q.keys if (w, a, s) not in paid]
            shifts = np.zeros((price, len(channels), len(model.cells)))
            half, expanded = width.copy(), width.copy()
            for k, old, columns in designs:
                g = channels[k]
                rows = fantasy.samples.get(g, ())[len(envelopes[k].idx):]
                if k == 0 and old is not e:
                    rows = [r for r in rows if r[0] in columns]
                if not rows or any(censored for _, _, censored in rows):
                    continue
                added = [i for i, _, _ in rows]
                cross = old.K[added]-old.k[:, added].T@old.W
                gram = cross[:, added]+1e-5*np.eye(len(added))
                new = np.linalg.solve(gram, cross)
                weights = old.W-old.W[:, added]@new
                power = (old.K.diagonal()-(old.k*old.W).sum(axis=0)-(new*cross).sum(axis=0)
                         -1e-5*((weights**2).sum(axis=0)+(new**2).sum(axis=0))).clip(0)
                half[k, columns] = (old.B*np.sqrt(power)+old.linear_noise@abs(weights)
                                    +noise[k, added]@abs(new)+noise[k])[columns]
                expanded[k, columns] = half[k, columns]+width[k, added]@abs(new[:, columns])
                shift = np.sqrt(price)*np.linalg.cholesky(gram).T@new[:, columns]
                for i, values in zip(added, shift):
                    shifts[idx.index(i), k, columns] = values
            scenarios = centre+np.concatenate((shifts, -shifts, np.zeros_like(shifts[:1])))
            widths = np.broadcast_to(half, scenarios.shape).copy()
            widths[-1] = expanded
            after, _ = ambiguity(scenarios, widths)
            expected = max(0., before-after[:-1].mean())
            robust = min(expected, max(0., before-after[-1]))
            return ((1-self.blend)*expected+self.blend*robust)/price, screen(item)
        shortlist = sorted(blocks, key=screen, reverse=True)[:self.top_k]
        return max(shortlist, key=score)[0]


def _tails(model):
    first = max(model.macro, key=lambda w: model.macro[w][BASELINE].margin)
    x = model.x[model.index[first, BASELINE]]
    far = max(model.macro, key=lambda w: np.linalg.norm(model.x[model.index[w, BASELINE]]-x))
    return tuple(dict.fromkeys((first, far)))


def _completion(model, state, tails):
    """Screen with outer intervals, then prove completion on paid evidence only."""
    task = model.task
    failed = state.failures[BASELINE]
    live = [a for a in task.actions[1:] if state.status[a] != "D"]
    if failed and not live:
        return "overload" if _is_spatially_infeasible(model, state) else "no_admissible_policy"
    if failed and "U" not in state.status.values():
        return None

    groups = model.safety_groups
    def linear(g, sign):
        mean, width = model.safety_linear_arrays(g) if g != "effect" else (
            model.model(g).mean, model.model(g).width)
        return model.prior[g]+mean+sign*(width+model.noise[g])
    lo = np.maximum(model.floor, physical(np.maximum.reduce([linear(g, -1) for g in groups])))
    hi = np.maximum(model.floor, physical(np.maximum.reduce([linear(g, 1) for g in groups])))
    if not model.model("effect").feasible:
        return None
    effective = linear("effect", -1)
    maybe = linear("effect", 1)
    base = np.flatnonzero(model.arms == BASELINE)
    rescue = (lo[base] > 0) | np.array([w in failed for w in model.macro])
    baseline = not failed and all(any((w, BASELINE, s) in model.observations
                                      for s in task.search_seeds) for w in tails)
    contenders = []
    ready = []
    for a in live:
        ids = np.flatnonzero(model.arms == a)
        e = model.model("delta", a)
        threshold = -task.hurdles[a]
        if e.feasible:
            mid = model.prior["delta"][ids]+e.mean[ids]
            half = e.width[ids]+model.noise["delta"][ids]
            lower, upper = physical_cost(np.array([mid-half, mid+half]))*model.arm_delta_scale[a]
        else:
            lower, upper = -np.inf, np.inf
        possible = (lo[ids] <= 0) & (maybe[ids] > 0) & (rescue | (lower < threshold))
        possible &= [w not in state.failures[a] for w in model.macro]
        if possible.sum() >= task.tau_cond*len(base):
            baseline = False
        if state.status[a] == "U" and possible.all():
            contenders.append(a)
            if (effective[ids] > 0).all():
                ready.append((a, ids, rescue | (upper < threshold)))

    def safe(i):
        if hi[i] <= 0:
            return True
        if model.solver_mode == "linear" or hi[i] >= 1.5:
            return False
        return all(model.interval(g, i, False)[1] <= 0 or
                   model.prior[g][i]+model.safety_model(g, model.cells[i][1])[0].support(i)+model.noise[g][i] <= 0
                   for g in groups)

    if baseline and all(safe(i) for i in base):
        return "baseline"
    for a, ids, passed in ready:
        if not all(safe(i) for i in ids):
            continue
        if any(model.solver_mode == "linear" or not model.model("delta", a).feasible or
               model.paired_cost_diff_upper(model.cells[i][0], a, BASELINE) >= -task.hurdles[a]
               for i in ids[~passed]):
            continue
        if len(contenders) == 1:
            return "universal"
        # Lower regret requires a definitely safe witness. Upper regret
        # must cover every possibly safe rival, including non-universal ones.
        def regret_bound(x, lower):
            bound = 0.
            for b in task.actions:
                if x == b:
                    continue
                if lower:
                    values = -model.linear_cost_diff(b, x)
                    mask = hi[model.arms == b] <= 0
                else:
                    values = model.linear_cost_diff(x, b)
                    mask = lo[model.arms == b] <= 0
                bound = max(bound, values[mask].max(initial=0.))
            return bound
        worst = regret_bound(a, False)
        if worst == 0 or all(regret_bound(b, True) > worst for b in contenders if b != a):
            return "universal"
    return None


def _design(model, state, obs, tails, ledger, seeds, depth, rejects, sign_conflict_guard: bool = False):
    task = model.task
    panel = {w: {} for w in model.macro}
    eligible = {a: [] for a in task.actions[1:]}
    measured = {(w, a) for w, a, _ in model.observations}
    remaining_solves = max(128, 4 * len(task.pool)) if model.hierarchical_relaxation else 128
    rescue_solves = (max(128, 2 * len(task.pool)) if model.hierarchical_relaxation
                     and model.solver_mode == "socp" and state.failures[BASELINE] else 0)
    for w, row in panel.items():
        for a in task.actions:
            i = model.index[w, a]
            cell = model.bounds(w, a, exact=False)
            # Spend dual solves on near-boundary cells. Wide unmeasured
            # intervals remain conservative, never promoted by a point estimate.
            if (model.solver_mode == "socp" and state.status.get(a) != "D"
                    and w not in state.failures[a] and cell.safety[0] <= 0
                    and 0 < cell.safety[1] < 1.5 and remaining_solves
                    and (a == BASELINE or cell.effect[0] > 0)):
                groups = model.safety_groups
                upper = {g: model.interval(g, i, False)[1] for g in groups}
                for g in sorted(groups, key=upper.get, reverse=True):
                    if upper[g] <= 0 or not remaining_solves:
                        break
                    remaining_solves -= 1
                    upper[g] = model.prior[g][i]+model.safety_model(g, a)[0].support(i)+model.noise[g][i]
                    if upper[g] > 0:
                        break
                hi = max(float(physical(max(upper.values()))), float(model.floor[i]))
                cell = Bounds((cell.safety[0], hi), cell.cost, cell.delta, cell.effect)
            row[a] = cell
            if a == BASELINE:
                if rescue_solves and w not in state.failures[a] and cell.safety[0] <= 0 < cell.safety[1]:
                    lower = {g: model.interval(g, i, False)[0] for g in model.safety_groups}
                    max_lo = max(lower.values())
                    for g in sorted(lower, key=lower.get, reverse=True):
                        if max_lo > 0 or not rescue_solves:
                            break
                        env = model.safety_model(g, a)[0]
                        rescue_solves -= 1
                        max_lo = max(max_lo, model.prior[g][i] - env.support(i, -1) - model.noise[g][i])
                    lo = max(cell.safety[0], float(physical(max_lo)), float(model.floor[i]))
                    row[a] = Bounds((lo, cell.safety[1]), cell.cost, cell.delta, cell.effect)
                continue
            rescue = w in state.failures[BASELINE] or row[BASELINE].safety[0] > 0
            reason = _reason(cell, row[BASELINE], task.hurdles[a], rescue)
            if (model.solver_mode == "socp" and reason in ("hurdle", "baseline_rescue_uncertain")
                    and model.model("delta", a).feasible and remaining_solves >= 2 and cell.delta[0] < -task.hurdles[a]
                    and state.status[a] != "D" and w not in state.failures[a]):
                remaining_solves -= 2
                hi = physical_cost(model.interval("delta", i)[1])*model.arm_delta_scale[a]
                if hi >= -task.hurdles[a]:
                    hi = min(hi, model.paired_cost_diff_upper(w, a, BASELINE))
                cell = row[a] = Bounds(cell.safety, cell.cost, (cell.delta[0], min(hi, cell.delta[1])), cell.effect)
                reason = _reason(cell, row[BASELINE], task.hurdles[a], rescue)
            if reason:
                rejects[reason] += 1
            elif w not in state.failures[a] and state.status[a] != "D":
                eligible[a].append(w)
    universal = [a for a, ids in eligible.items() if len(ids) == len(panel)]
    # Evaluate the largest conservative regret bounds first. Once a
    # tightened competitor dominates the rest, further solves cannot change
    # this action's maximum.
    regret = {}
    for a in universal:
        candidates = [(interval_regret({w: {a: row[a], b: row[b]}}, [a])[a], w, b)
                      for w, row in panel.items() for b in row if a != b and row[b].safety[0] <= 0]
        worst = 0.
        for limit, w, b in sorted(candidates, key=lambda item: -item[0]):
            if limit <= worst:
                break
            worst = max(worst, min(limit, model.paired_cost_diff_upper(w, a, b)))
        regret[a] = worst

    def rules(excluded):
        candidates = []
        for a, ids in eligible.items():
            allowed = [w for w in ids if w not in excluded]
            if model.hierarchical_relaxation and sign_conflict_guard and len(seeds) < 2:
                allowed = [w for w in allowed if model.macro[w][a].margin <= 0]
            if len(allowed) < task.tau_cond*len(panel):
                continue
            rect = solve_observable_rectangle(task.pool, allowed, obs.verifiable_features,
                                              task.tau_cond, obs,
                                              {w: -panel[w][a].safety[1] for w in allowed})
            if rect:
                candidates.append(ObservablePolicy(a, rect))
            else:
                rejects["observability"] += 1
        return sorted(candidates, key=lambda p: -len(p.trigger_sets(task.pool, obs)[0]))

    def block(policy):
        a = policy.action
        possible = policy.trigger_sets(task.pool, obs)[1]
        ids = tails if a == BASELINE else sorted((w for w in panel if w in possible),
                                                key=lambda w: -panel[w][a].safety[1])[:2]
        q = _block(policy, ids, seeds[:2 if depth else 1])
        if not depth:
            conflict = [w for w in ids if model.macro[w][a].margin > 0]
            q = QueryBlock(q.keys+_block(policy, conflict, seeds[1:2]).keys)
        return q

    choices = [ObservablePolicy(a) for a in sorted(regret, key=regret.get)] if universal else rules(set())
    if (not state.failures[BASELINE] and all((w, BASELINE) in measured for w in tails)
            and all(row[BASELINE].safety[1] <= 0 for row in panel.values())):
        choices.append(ObservablePolicy(BASELINE))
    plans = []
    for policy in choices:
        q = block(policy)
        if q.keys and ledger.can_afford(q.keys):
            plans.append((policy, q))
            conditional_backup = model.hierarchical_relaxation and policy.rect is not None
            if (policy.action in universal or conditional_backup) and not depth and ledger.remaining > len(q.keys):
                for backup in rules({w for w, _, _ in q.keys}):
                    q2 = block(backup)
                    if q2.keys and ledger.can_afford(q.keys + q2.keys):
                        plans.append((backup, q2))
                        break
            break
    plans += [(None, QueryBlock())]*2
    return ConfirmationPlan(plans[0][0], plans[1][0], plans[0][1], plans[1][1]), eligible, regret, panel


@dataclass(frozen=True)
class PhysResActiveV3(PhysResActiveV22):
    confirmation_reps: int = 2
    solver_mode: str = "socp"
    enable_signed_low_rank: bool = True
    match_low_rank_diagonal: bool = True
    radius: float = 2.
    cost_radius: float = 2.
    hierarchical_relaxation: bool = False
    nugget: float = 0.
    inflate_alpha: float = 1.15
    radius_cap: float = 4.
    cond_coverage_rank: bool = False

    def __post_init__(self):
        super().__post_init__()
        validate_relaxation(self.hierarchical_relaxation, self.radius, self.nugget,
                            self.inflate_alpha, self.radius_cap)
        if type(self.cond_coverage_rank) is not bool:
            raise ValueError("Invalid conditional coverage ranking flag")

    def __call__(self, task, adapter, ledger):
        hints = feature_hints(adapter, task)
        obs = self.obs_model or ObservationModel(tuple(hints))
        if not set(obs.verifiable_features) <= set(hints):
            raise ValueError("Undeclared sensors")
        macro = {w.world_id: {a: adapter.predict_macro(task, w, a) for a in task.actions} for w in task.pool}
        model = RkhsSocpUncertaintySet(
            task, macro, radius=self.radius, cost_radius=self.cost_radius, solver_mode=self.solver_mode,
            enable_signed_low_rank=self.enable_signed_low_rank,
            match_low_rank_diagonal=self.match_low_rank_diagonal,
            hierarchical_relaxation=self.hierarchical_relaxation, nugget=self.nugget,
            inflate_alpha=self.inflate_alpha, radius_cap=self.radius_cap,
        )
        tails = _tails(model)
        depth = self.confirmation_mode == "depth"
        reserve = min(8 if depth or task.budget >= 32 else 4, max(0, task.budget-8))
        seeds = task.search_seeds
        split = OnlineSplit(seeds[:1], seeds[1:1+self.confirmation_reps], task.budget-reserve, reserve)
        evidence = _Measurements(ledger, split, early_veto=False)
        cache = {frozenset(): 1.}
        if split.search:
            evidence.initialize(tails, (BASELINE,))

        rectangles = {} if self.cond_coverage_rank else None
        single_confirm_seed = self.enable_sign_conflict_guard and len(split.confirmation) < 2
        strategy = CertificateCompletionAcquisition(ledger, cond_coverage_rank=self.cond_coverage_rank,
                                                    single_confirm_seed=single_confirm_seed,
                                                    obs_model=obs, rectangles=rectangles,
                                                    search_budget=split.search_budget)
        design = None
        while True:
            model = model.hypothetical_update({r.key: r.outcome for r in ledger.call_log})
            state = _state(model, obs, cache, rectangles)
            stop = "incompatible" if not model.feasible else _completion(model, state, tails)
            if stop in ("baseline", "universal"):
                # The final design has a bounded dual-solve allowance and
                # must also be affordable. Never stop on a screen alone.
                rejects = dict.fromkeys(REASONS, 0)
                candidate = _design(model, state, obs, tails, ledger, split.confirmation, depth, rejects,
                                    sign_conflict_guard=self.enable_sign_conflict_guard)
                primary = candidate[0].d1
                if primary and (primary.action == BASELINE if stop == "baseline"
                                else primary.action in candidate[2]):
                    design = candidate
                    break
                stop = None
            if stop or ledger.queries_used >= split.search_budget or not split.search:
                break
            options = [QueryBlock(crn_keys(w, a, s)) for w, a, s in evidence.choices(macro, task.actions)
                       if (w, a, "margin") in state.unresolved]
            q = strategy.select(state, model, options)
            if q is None:
                break
            evidence.buy(*q.keys[-1], "certificate_completion")
        audit, checks = evidence.audit(), []
        if any(r.key[2] not in split.search for r in ledger.call_log):
            raise ValueError("Contaminated search")
        plan, eligible, regret = ConfirmationPlan(None, None, QueryBlock()), {}, {}
        if design is None:
            rejects = dict.fromkeys(REASONS, 0)
        if design is not None:
            plan, eligible, regret, panel = design
        elif model.feasible and stop not in ("overload", "no_admissible_policy"):
            plan, eligible, regret, panel = _design(model, state, obs, tails, ledger, split.confirmation,
                                                     depth, rejects, sign_conflict_guard=self.enable_sign_conflict_guard)

        def finish(*, resolved: bool, **kwargs):
            resolution_status, unresolved_cause = _classify_resolution(
                model, state, stop, checks, resolved=resolved
            )
            inference = model.assumption_provenance
            if self.hierarchical_relaxation:
                inference["active_max_radius"] = model.relaxation_summary(_active_actions(model, state))[1]
                inference["surviving_min_radius"] = min(
                    (model.relaxation_summary((a,))[1] for a in _surviving_actions(model, state)), default=None)
            return decision(METHOD_ID, ledger=ledger, **kwargs, diagnostics=dict(
                **audit, completion_stop=stop, confirmation_queries=ledger.queries_used-audit["search_queries"],
                confirmation_checks=checks, confirmation_plan=plan, planned_confirmation_cost=len(plan.union.keys),
                action_states=state.status, coverage_upper=state.coverage, eligible_worlds=eligible,
                elimination_causes=_elimination_causes(model, state, obs, cond_coverage_rank=self.cond_coverage_rank),
                failure_witnesses={a: tuple(w for w in macro if w in bad) for a, bad in state.failures.items()},
                tail_worlds=tails, inference=inference,
                model_incompatible=not model.feasible or resolution_status == "model_incompatible",
                resolution_status=resolution_status, unresolved_cause=unresolved_cause,
                rejection_counts=rejects, settings=self,
                worst_regret={a: v if np.isfinite(v) else None for a, v in regret.items()}))

        for role, policy, q in (("primary", plan.d1, plan.q1), ("backup", plan.d2, plan.q2)):
            if not policy:
                continue
            if policy.action == BASELINE and any(c["baseline_violated"] for c in checks):
                continue
            if not self._confirm(task, policy, q, model, ledger, checks, role):
                rejects["confirmation"] += 1
                continue
            if policy.action == BASELINE:
                return finish(resolved=True, regime="0", certified=True)
            if policy.rect:
                g, p = policy.trigger_sets(task.pool, obs)
                thresholds = {}
                for k, (lo, hi) in policy.rect.items():
                    hint = hints[k] if hasattr(hints, "items") else k
                    sensor, unit = hint if isinstance(hint, tuple) else (hint, None)
                    thresholds[k] = dict(lower=lo, upper=hi, sensor=sensor, unit=unit)
                return finish(resolved=True, regime="II", thresholds=dict(action=policy.action, thresholds=thresholds,
                    require_all=True, requires_fresh_field_verification=True, coverage=len(g)/len(macro),
                    covered_world_ids=tuple(w for w in macro if w in g),
                    possible_world_ids=tuple(w for w in macro if w in p)))
            reversal = any(min(v) < 0 < max(v) for a, b in combinations(regret, 2)
                           for v in [[sum(row[a].cost)-sum(row[b].cost) for row in panel.values()]])
            return finish(resolved=True, action=policy.action, regime="III" if reversal else "I")
        if stop == "overload" and all(len(bad) == len(macro) for bad in state.failures.values()):
            return finish(resolved=False, alert=True, regime="IV-a")
        if not model.feasible or state.failures[BASELINE] or any(c["baseline_violated"] for c in checks):
            return finish(resolved=False, alert=True, regime="IV-b")
        return finish(resolved=False)
