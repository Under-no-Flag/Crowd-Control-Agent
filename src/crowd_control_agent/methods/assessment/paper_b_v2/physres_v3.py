"""Priced finite-pool certificate search with independent, frozen confirmation."""
from dataclasses import dataclass
from itertools import combinations

import numpy as np

from .adaptive import _Measurements
from .contracts import BASELINE
from .decision import decision
from .interfaces import (Bounds, CertificateState, ConfirmationPlan, ObservationModel,
                         ObservablePolicy, QueryBlock, REASONS, feature_hints, solve_observable_rectangle)
from .physres_v22 import PhysResActiveV22, _block, _reason, interval_regret
from .rkhs_socp import RkhsSocpUncertaintySet, physical, physical_cost
from .sampling import OnlineSplit, crn_keys

METHOD_ID = "ours_physres_active_v3"


def _state(model, obs, cache):
    task = model.task
    status, coverage, failures, unresolved = {}, {}, {}, set()
    for a in task.actions:
        bad = model.counterexamples(a) | frozenset(
            w for w in model.macro if model.floor[model.index[w, a]] > 0)
        failures[a] = bad
        if a != BASELINE:
            if bad not in cache:
                rect = solve_observable_rectangle(task.pool, set(model.macro)-bad,
                                                  obs.verifiable_features, task.tau_cond, obs)
                cache[bad] = len(obs.guaranteed_triggers(task.pool, rect))/len(task.pool) if rect else 0.
            coverage[a] = cache[bad]
            status[a] = "D" if coverage[a] < task.tau_cond else "C" if bad else "U"
        if status.get(a) != "D":
            for w in model.macro.keys()-bad:
                unresolved.add((w, a, "margin"))
    return CertificateState(status, failures, coverage, frozenset(unresolved))


class _Ambiguity:
    """Freeze the active requirements and possible competitors for one acquisition."""

    def __init__(self, model, state, centre, width):
        self.h = np.array([model.task.hurdles[a] for a in model.arms])/model.delta_scale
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
        low, high = rival(j), rival(J)
        # No potentially safe competitor means no regret comparison.
        comparable = np.isfinite(low)
        gap = psi(j-np.where(comparable, high, j), J-np.where(comparable, low, J), 1.)
        conditional = np.maximum(safety, np.maximum(hurdle, psi(-Effect, -effect, 2.)))
        values = np.stack((safety, hurdle, gap, safety, conditional), axis=1)*self.mask
        return .35*values.max(axis=(1, 2))+.65*values.sum(axis=(1, 2))/self.count, values.sum(axis=1)


@dataclass
class CertificateCompletionAcquisition:
    ledger: object
    top_k: int = 8
    blend: float = .3

    def __post_init__(self):
        if not 0 <= self.blend <= 1 or not 8 <= self.top_k <= 12:
            raise ValueError("Invalid fantasy screen")

    @staticmethod
    def _focus(model, state, blocks, preferred, focus, centre, width):
        probes = {q.keys[-1][0]: q for q, _ in blocks if q.keys[-1][1] == BASELINE}
        # Rank on public predictions, vetoing paid failures. Do not mix
        # observed absolute costs and macro costs on different scales.
        observed = {(w, a): y for (w, a, _), y in model.observations.items()}
        def rank(a):
            misses, regret, costs = 0, 0., 0.
            blocked = False
            for w, row in model.macro.items():
                y, base = row[a], row[BASELINE]
                if (w, a) in observed:
                    y, base = observed[w, a], observed[w, BASELINE]
                    # With one search seed this cell cannot be remeasured.
                    # Give a viable rival priority if even its paid pair
                    # has insufficient slack for the two noise terms.
                    if base.safe:
                        i = model.index[w, a]
                        slack = base.J-y.J-model.task.hurdles[a]
                        blocked |= slack <= 2*model.noise["delta"][i]*model.delta_scale
                misses += int(not y.safe or not y.effective or
                              (base.safe and y.J+model.task.hurdles[a] >= base.J))
                best = min((p.J for p in row.values() if p.safe), default=row[a].J)
                regret = max(regret, row[a].J-best)
                costs += row[a].J
            # A public safety warning is still testable. Prefer a predicted
            # saving over repeatedly probing an already blocked contender.
            saves = all(row[a].J+model.task.hurdles[a] < row[BASELINE].J for row in model.macro.values())
            return blocked or not saves, misses, blocked, regret, costs, a
        arms = sorted({q.keys[-1][1] for q, _ in preferred}, key=rank)
        rescue = np.array([w in state.failures[BASELINE] for w in model.macro])
        for a in arms:
            mask = model.arms == a
            safety = ((centre[0, mask]+width[0, mask] > 0)
                      | (centre[3, mask]-width[3, mask] <= 0))
            hurdle = ~rescue & (centre[1, mask]+width[1, mask] >= -model.task.hurdles[a]/model.delta_scale)
            todo = {w for w, need in zip(model.macro, safety | hurdle) if need}
            pending = [(q, price) for q, price in preferred
                       if q.keys[-1][1] == a and q.keys[-1][0] in todo]
            if pending:
                # If an unsafe baseline is the likely reason to intervene,
                # buy its missing witnesses without unnecessary companions.
                if state.failures[BASELINE] and sum(b == a for _, b in observed) >= 2:
                    for w, q in probes.items():
                        row = model.macro[w]
                        if (w in todo and not row[BASELINE].safe and row[a].safe
                                and row[a].J+model.task.hurdles[a] >= row[BASELINE].J):
                            return [(q, 1)]
                # For a saving-led intervention, sample the weakest relative
                # hurdle first. The margin kernel alone misses large delta
                # uncertainty when the paired baseline was unsafe.
                h = model.task.hurdles[a]/model.delta_scale
                saving = [(q, price) for q, price in pending
                          if model.prior["delta"][model.index[q.keys[-1][:2]]] < -h
                          and q.keys[-1][0] not in state.failures[BASELINE]]
                if saving:
                    def risk(item):
                        i = model.index[item[0].keys[-1][:2]]
                        return (centre[1, i]+width[1, i]+h)/(-model.prior["delta"][i]-h)
                    if max(map(risk, saving)) > 0:
                        return [max(saving, key=risk)]
                return pending
            if focus == "U" and len(arms) >= 2 and a == arms[0] and not todo:
                break
        # Resolve the largest remaining pairwise regret uncertainty.
        if len(arms) >= 2:
            left, right = [model.arms == a for a in arms[:2]]
            # Use paired changes when a baseline is safe and absolute
            # costs for rescues, where no paired change is fitted.
            gap = np.where(rescue, abs(centre[2, left]-centre[2, right])
                           +width[2, left]+width[2, right],
                           abs(centre[1, left]-centre[1, right])
                           +width[1, left]+width[1, right])
            weights = dict(zip(model.macro, gap))
            return [max((item for item in preferred if item[0].keys[-1][1] in arms[:2]),
                        key=lambda item: weights[item[0].keys[-1][0]])]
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
        if preferred:
            blocks = self._focus(model, state, blocks, preferred, focus, centre, width)
        if len(blocks) == 1:
            return blocks[0][0]
        e = envelopes[0]
        ambiguity = _Ambiguity(model, state, centre, width)
        before, importance = ambiguity(centre[None], width)
        before, importance = before[0], importance[0]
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
            for k, (g, old) in enumerate(zip(channels, envelopes)):
                rows = fantasy.samples.get(g, ())[len(old.idx):]
                if not rows or any(censored for _, _, censored in rows):
                    continue
                added = [i for i, _, _ in rows]
                cross = old.K[added]-old.k[:, added].T@old.W
                gram = cross[:, added]+1e-5*np.eye(len(added))
                new = np.linalg.solve(gram, cross)
                weights = old.W-old.W[:, added]@new
                power = (old.K.diagonal()-(old.k*old.W).sum(axis=0)-(new*cross).sum(axis=0)
                         -1e-5*((weights**2).sum(axis=0)+(new**2).sum(axis=0))).clip(0)
                half[k] = (old.B*np.sqrt(power)+old.linear_noise@abs(weights)
                           +noise[k, added]@abs(new)+noise[k])
                expanded[k] = half[k]+width[k, added]@abs(new)
                shifts[[idx.index(i) for i in added], k] = np.sqrt(price)*np.linalg.cholesky(gram).T@new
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


def _design(model, state, obs, tails, ledger, seeds, depth, rejects):
    task = model.task
    panel = {w: {} for w in model.macro}
    eligible = {a: [] for a in task.actions[1:]}
    measured = {(w, a) for w, a, _ in model.observations}
    remaining_solves = 128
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
                    upper[g] = model.prior[g][i]+model.model(g).support(i)+model.noise[g][i]
                    if upper[g] > 0:
                        break
                hi = max(float(physical(max(upper.values()))), float(model.floor[i]))
                cell = Bounds((cell.safety[0], hi), cell.cost, cell.delta, cell.effect)
            row[a] = cell
            if a == BASELINE:
                continue
            rescue = w in state.failures[BASELINE] or row[BASELINE].safety[0] > 0
            reason = _reason(cell, row[BASELINE], task.hurdles[a], rescue)
            if (model.solver_mode == "socp" and reason in ("hurdle", "baseline_rescue_uncertain")
                    and remaining_solves >= 2 and cell.delta[0] < -task.hurdles[a]
                    and state.status[a] != "D" and w not in state.failures[a]):
                remaining_solves -= 2
                hi = physical_cost(model.interval("delta", i)[1])*model.delta_scale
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
            if policy.action in universal and not depth and ledger.remaining > len(q.keys):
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
    radius: float = 2.
    cost_radius: float = 2.

    def __call__(self, task, adapter, ledger):
        hints = feature_hints(adapter, task)
        obs = self.obs_model or ObservationModel(tuple(hints))
        if not set(obs.verifiable_features) <= set(hints):
            raise ValueError("Undeclared sensors")
        macro = {w.world_id: {a: adapter.predict_macro(task, w, a) for a in task.actions} for w in task.pool}
        model = RkhsSocpUncertaintySet(task, macro, radius=self.radius, cost_radius=self.cost_radius, solver_mode=self.solver_mode,
                                       enable_signed_low_rank=self.enable_signed_low_rank)
        tails = _tails(model)
        depth = self.confirmation_mode == "depth"
        reserve = min(8 if depth or task.budget >= 32 else 4, max(0, task.budget-8))
        seeds = task.search_seeds
        split = OnlineSplit(seeds[:1], seeds[1:1+self.confirmation_reps], task.budget-reserve, reserve)
        evidence = _Measurements(ledger, split, early_veto=False)
        cache = {frozenset(): 1.}
        if split.search:
            evidence.initialize(tails, (BASELINE,))

        strategy = CertificateCompletionAcquisition(ledger)
        while True:
            model = model.hypothetical_update({r.key: r.outcome for r in ledger.call_log})
            state = _state(model, obs, cache)
            if ledger.queries_used >= split.search_budget or not split.search:
                break
            options = [QueryBlock(crn_keys(w, a, s)) for w, a, s in evidence.choices(macro, task.actions)
                       if (w, a, "margin") in state.unresolved]
            q = strategy.select(state, model, options)
            if q is None:
                break
            evidence.buy(*q.keys[-1], "certificate_completion")
        audit, checks, rejects = evidence.audit(), [], dict.fromkeys(REASONS, 0)
        if any(r.key[2] not in split.search for r in ledger.call_log):
            raise ValueError("Contaminated search")
        plan, eligible, regret = ConfirmationPlan(None, None, QueryBlock()), {}, {}
        if model.feasible:
            plan, eligible, regret, panel = _design(model, state, obs, tails, ledger, split.confirmation,
                                                     depth, rejects)

        def finish(**kwargs):
            return decision(METHOD_ID, ledger=ledger, **kwargs, diagnostics=dict(
                **audit, confirmation_queries=ledger.queries_used-audit["search_queries"],
                confirmation_checks=checks, confirmation_plan=plan, planned_confirmation_cost=len(plan.union.keys),
                action_states=state.status, coverage_upper=state.coverage, eligible_worlds=eligible,
                failure_witnesses={a: tuple(w for w in macro if w in bad) for a, bad in state.failures.items()},
                tail_worlds=tails, inference=model.assumption_provenance, model_incompatible=not model.feasible,
                rejection_counts=rejects, worst_regret=regret, settings=self))

        for role, policy, q in (("primary", plan.d1, plan.q1), ("backup", plan.d2, plan.q2)):
            if not policy:
                continue
            if policy.action == BASELINE and any(c["baseline_violated"] for c in checks):
                continue
            if not self._confirm(task, policy, q, model, ledger, checks, role):
                rejects["confirmation"] += 1
                continue
            if policy.action == BASELINE:
                return finish(regime="0", certified=True)
            if policy.rect:
                g, p = policy.trigger_sets(task.pool, obs)
                thresholds = {}
                for k, (lo, hi) in policy.rect.items():
                    hint = hints[k] if hasattr(hints, "items") else k
                    sensor, unit = hint if isinstance(hint, tuple) else (hint, None)
                    thresholds[k] = dict(lower=lo, upper=hi, sensor=sensor, unit=unit)
                return finish(regime="II", thresholds=dict(action=policy.action, thresholds=thresholds,
                    require_all=True, requires_fresh_field_verification=True, coverage=len(g)/len(macro),
                    covered_world_ids=tuple(w for w in macro if w in g),
                    possible_world_ids=tuple(w for w in macro if w in p)))
            reversal = any(min(v) < 0 < max(v) for a, b in combinations(regret, 2)
                           for v in [[sum(row[a].cost)-sum(row[b].cost) for row in panel.values()]])
            return finish(action=policy.action, regime="III" if reversal else "I")
        if not model.feasible or state.failures[BASELINE] or any(c["baseline_violated"] for c in checks):
            return finish(alert=True, regime="IV-b")
        return finish()
