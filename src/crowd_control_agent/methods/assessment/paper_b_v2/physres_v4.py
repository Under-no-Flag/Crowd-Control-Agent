"""Budgeted R-Screen development method. Only paid outcomes may reach candidate generation."""

from dataclasses import dataclass
from math import ceil
import numpy as np
from ....evaluation.open_scene_metrics_v3 import Rule
from .contracts import BASELINE
from .decision import decision
from .interfaces import ObservationModel, feature_hints, solve_observable_rectangle
from .physres_v3 import _tails
from .rkhs_socp import compress, physical
from .rkhs_socp_v4 import LayeredModel, compare

METHOD_ID = "ours_physres_active_v4"
ACTIVE = (
    "A3a", "A3b", "A4a", "A4a-lin", "A4a-noLR", "A4b",
    "A5", "A5-lin", "A5-noLR", "A5o", "A5o-lin", "A5o-noLR",
)


def pair_at(model, w, a, soft):
    seed = model.task.search_seeds[0]
    obs = model.observations
    return compare(model.task, a, [obs[w, BASELINE, seed]], [obs[w, a, seed]], soft)


def screen(pair, rule):
    """The screen may keep a timing increase pending; the final check uses the full rule."""
    g, reasons = pair.classify(rule)
    if g in ("C1", "C2"):
        return g
    if reasons and set(reasons) <= {"worse_longest", "worse_total", "worse_peak"}:
        return "pending"
    return "-"


def posterior(model, rule, *, retain=True):
    """Return a model screen, not a certificate over the unmeasured worlds."""
    v = model.view()
    base = model.base
    keys = model.cells
    scaled = np.maximum(1.0, v.j[base])
    relief = v.s <= compress(rule.peak)
    was_bad = (v.h[base] > 0) | (v.s[base] > 0)
    c1 = (v.s <= 0) & np.where(
        was_bad,
        v.saving >= -rule.rescue * scaled,
        v.saving > np.asarray([model.task.hurdles[a] for _, a in keys]),
    )
    projected = np.maximum(v.s[base], v.h[base])
    c2 = (
        (v.s > 0)
        & rule.allow_relief
        & relief
        & was_bad
        & (v.saving >= -rule.mitigation * scaled)
        & (v.s <= compress((1 - rule.reduction) * physical(projected.clip(max=1.5))))
    )
    possible = (v.effect > 0) & (v.h <= 0) & (model.floor <= 0) & ~v.invalid
    predicted = np.where(c1 & possible, "C1", np.where(c2 & possible, "C2", "-"))
    visited = set()
    paid = {}
    rejected = set(np.flatnonzero(model.floor > 0))
    for w, a, s in model.observations:
        i = model.index[w, a]
        visited.add(i)
        if a == BASELINE:
            continue
        pair = pair_at(model, w, a, model.soft)
        flag = screen(pair, rule)
        g = pair.classify(rule)[0]
        paid[i] = g
        predicted[i] = g if g != "?" else "-"
        if not retain:
            if (
                not pair.action.effective
                or pair.action.violated is not False
                or (pair.baseline.violated is False and pair.baseline.cost - pair.action.cost <= pair.hurdle)
            ):
                rejected.add(i)
        elif flag == "-":
            rejected.add(i)
        if i in rejected:
            predicted[i] = "-"
            paid[i] = "-"
    # Unobserved cells are screened at their centres. Width enters acquisition and witness ranking.
    return v, predicted, paid, visited, rejected


def point_box(task, obs, ids):
    """Largest pure interval or rectangle for two exact sensors, including ties.

    Fix an x interval. A feasible y interval lies in a gap between successive
    excluded y levels inside it. Extending to both admissible endpoints of that
    gap can only improve the count or the normalized width.
    """
    from bisect import bisect_left, bisect_right

    names = obs.verifiable_features
    minimum = ceil(task.tau_cond * len(task.pool))
    levels = []
    forbidden = sum(1 << i for i, w in enumerate(task.pool) if w.world_id not in ids)
    for k in names:
        values = [w.features[k] for w in task.pool]
        coords = sorted(set(values))
        span = coords[-1] - coords[0] or 1.0
        prefix = [0]
        for x in coords:
            prefix.append(prefix[-1] | sum(1 << i for i, y in enumerate(values) if x == y))
        valid = sorted({coords.index(x) for x, w in zip(values, task.pool) if w.world_id in ids})
        levels.append((k, coords, span, prefix, valid, values))
    best = (minimum - 1,)
    chosen = None
    intervals = []
    for k, x, span, prefix, valid, _ in levels:
        for j, lo in enumerate(valid):
            for hi in valid[j:]:
                mask = prefix[hi + 1] ^ prefix[lo]
                n = mask.bit_count()
                if n < minimum:
                    continue
                width = (x[hi] - x[lo]) / span
                if not mask & forbidden:
                    rank = (n, -1, width)
                    if rank > best:
                        best, chosen = rank, {k: (x[lo], x[hi])}
                elif k == names[0]:
                    intervals.append((mask, mask & forbidden, width, x[lo], x[hi]))
    k, y, span, prefix, valid, values = levels[1]
    ranks = {v: i for i, v in enumerate(y)}
    cuts = {0: [-1, len(y)]}
    intervals.sort(key=lambda row: -row[0].bit_count())
    for mask, bad, width, xlo, xhi in intervals:
        if (mask ^ bad).bit_count() < best[0]:
            continue
        if bad not in cuts:
            cuts[bad] = [-1, *sorted({ranks[v] for i, v in enumerate(values) if bad & (1 << i)}), len(y)]
        stop = cuts[bad]
        for lft, rgt in zip(stop, stop[1:]):
            p, q = bisect_right(valid, lft), bisect_left(valid, rgt) - 1
            if p > q:
                continue
            lo, hi = valid[p], valid[q]
            ys = prefix[hi + 1] ^ prefix[lo]
            n = (ys & mask).bit_count()
            if n < minimum:
                continue
            rank = (n, -2, width + (y[hi] - y[lo]) / span, ys.bit_count())
            if rank > best:
                best, chosen = rank, {names[0]: (xlo, xhi), k: (y[lo], y[hi])}
    return chosen


def rectangle(task, obs, ids, memo):
    key = frozenset(ids)
    if key not in memo:
        if len(key) < ceil(task.tau_cond * len(task.pool)):
            memo[key] = None
        else:
            if len(obs.verifiable_features) == 2 and not obs.half_widths and not obs.boxes:
                r = point_box(task, obs, key)
            else:
                r = solve_observable_rectangle(task.pool, key, obs.verifiable_features, task.tau_cond, obs)
            if r:
                covered = obs.guaranteed_triggers(task.pool, r)
                if not set(obs.possible_triggers(task.pool, r)) <= key:
                    raise ValueError("Non-pure screened box")
                memo[key] = (tuple(w.world_id for w in task.pool if w.world_id in covered), dict(r))
            else:
                memo[key] = None
    return memo[key]


@dataclass(frozen=True)
class Candidate:
    action: str
    worlds: tuple
    box: dict
    grade: str
    witnesses: tuple
    priority: tuple


def designs(model, rule, info, obs, memo, *, exact=False, backup=False, direct_only=False):
    v, labels, paid, _, _ = info
    ids = tuple(model.macro)
    options = []
    for a in model.task.actions[1:]:
        hit = {w for w in ids if paid.get(model.index[w, a]) in ("C1", "C2")}
        if not hit:
            continue
        seen = set()
        for grade in ("C1", "C2"):
            good = {
                w for w in ids if labels[model.index[w, a]] in (("C1",) if grade == "C1" else ("C1", "C2"))
            }
            if not good & hit:
                continue
            if direct_only and len(good) != len(ids):
                continue
            choice = (ids, {}) if len(good) == len(ids) else rectangle(model.task, obs, good, memo)
            for attempt in range(1 + int(backup)):
                if not choice:
                    break
                covered, box = choice
                if covered in seen or not (hit & set(covered)) or len(covered) < 2:
                    break
                seen.add(covered)
                ix = [model.index[w, a] for w in covered]
                kind = "C1" if all(labels[j] == "C1" for j in ix) else "C2"
                bound = float(compress(rule.peak)) if kind == "C2" else 0.0

                # Closest to the physical boundary first. A wider interval breaks equal-distance ties.
                def distance(j):
                    return (min(abs(v.h[j]), abs(v.s[j] - bound)), -v.hw[j] - v.sw[j], j)

                edges = sorted(ix, key=distance)[:2]
                # An expensive rescue can become harmful if the baseline event disappears.
                flips = []
                for j in ix:
                    if j == edges[0]:
                        continue
                    b = model.base[j]
                    b_est = max(v.h[b], v.s[b])
                    if b_est < 0.03 and v.saving[j] < -rule.mitigation * max(1.0, v.j[b]):
                        flips.append((b_est, v.saving[j], j))
                if flips:
                    edges[1] = min(flips)[2]
                worst = max(max(v.h[j] + v.hw[j], v.s[j] + v.sw[j] - bound) for j in edges)
                if exact:
                    worst = max(
                        max(model.interval("H", j)[1], model.interval("S", j)[1] - bound) for j in edges
                    )
                priority = (bool(box), kind != "C1", -len(ix), float(worst), float(v.j[ix].mean()), a)
                witness = tuple(model.cells[j][0] for j in edges)
                options.append(Candidate(a, covered, box, kind, witness, priority))
                if direct_only or not backup or attempt:
                    break
                choice = rectangle(model.task, obs, set(covered) - {witness[0]}, memo)
    options.sort(key=lambda d: d.priority)
    if not options:
        return []
    first = options[0]
    second = next(
        (d for d in options[1:] if d.action == first.action and set(d.worlds) < set(first.worlds)), None
    )
    return [first, second] if second else [first]


def confirm_keys(design, seeds):
    return tuple((w, a, s) for s in seeds for w in design.witnesses for a in (BASELINE, design.action))


def confirmation(task, design, seeds, purchased, soft, rule):
    if not seeds or any(k not in purchased for k in confirm_keys(design, seeds)):
        return "pending"
    grades = []
    for w in design.witnesses:
        pair = compare(
            task,
            design.action,
            [purchased[w, BASELINE, s] for s in seeds],
            [purchased[w, design.action, s] for s in seeds],
            soft,
        )
        grades.append(pair.classify(rule)[0])
    if "-" in grades:
        return "reject"
    if "?" in grades:
        return "pending"
    if design.grade == "C1" and "C2" in grades:
        return "reject"
    return "pass"


def affordable(used, price, required, budget):
    return used + price + required <= budget


def next_query(model, info, rule, obs, memo, budget_left, limit, *, retain, early, focus_after, focus_share,
               direct_only=False, rng=None):
    """Risk-weighted integrated posterior variance decrease per newly paid CRN key."""
    v, labels, paid, visited, rejected = info
    task = model.task
    ids = tuple(model.macro)
    seed = task.search_seeds[0]
    if rng is not None:
        # Uniform, without replacement, over affordable active cells. No posterior,
        # risk screen or focus enters the draw. Already paid u0 keys are free.
        choices = []
        for i, (w, a) in enumerate(model.cells):
            if a == BASELINE or i in visited:
                continue
            keys = tuple((w, k, seed) for k in (BASELINE, a) if model.index[w, k] not in visited)
            if len(keys) <= budget_left:
                choices.append(keys)
        return (rng.choice(choices), False, 0.0) if choices else None
    candidates = []
    for a in task.actions[1:]:
        eligible = {w for w in ids if model.index[w, a] not in rejected}
        if len(eligible) < len(ids):
            if direct_only:
                continue
            box = rectangle(task, obs, eligible, memo)
            if not box:
                continue
            allowed = box[0]
        else:
            allowed = ids
        indices = [model.index[w, a] for w in allowed]
        available = [i for i in indices if i not in visited]
        if not available:
            continue
        good = sum(paid.get(i) in ("C1", "C2") for i in indices)
        focused = False
        if (
            not direct_only and len(ids) > 16
            and len(available) > max(4, budget_left)
            and (good >= focus_after[int(early)] or limit - budget_left >= limit * focus_share[int(early)])
        ):
            # Find the smallest high-slack prefix permitting a verifiable rectangle.
            pool = sorted(
                indices, key=lambda i: (labels[i] == "-", max(v.h[i] + v.hw[i], v.s[i] + v.sw[i]), i)
            )
            lo, hi = ceil(0.30 * len(ids)), len(pool)
            best = None
            while lo <= hi:
                mid = (lo + hi) // 2
                trial = rectangle(task, obs, {model.cells[i][0] for i in pool[:mid]}, memo)
                if trial:
                    best = trial
                    hi = mid - 1
                else:
                    lo = mid + 1
            if best:
                sub = [i for i in available if model.cells[i][0] in best[0]]
                if sub:
                    focused = True
                    available = sub
        candidates.extend((i, focused) for i in available)
    if not candidates:
        return None
    ix = np.array([i for i, _ in candidates])
    b = model.base[ix]
    cost = 1 + np.array([int(j not in visited) for j in b])
    ok = cost <= budget_left
    if not ok.any():
        return None

    # Each term is a fraction of the posterior band straddling a management threshold.
    def ambiguity(x, w):
        return np.maximum(0.0, 1 - abs(x) / np.maximum(w, 1e-10))

    def plaus(slack, width):
        return np.clip(0.5 + 0.5 * slack / np.maximum(width, 1e-6), 0.0, 1.0)

    baseline_bad = np.maximum(v.h[b], v.s[b]) > 0
    fractions = np.where((v.s[ix] > 0) & retain, rule.mitigation, rule.rescue)
    hurdles = np.asarray([task.hurdles[model.cells[i][1]] for i in ix])
    need = np.where(baseline_bad, -fractions * v.j[b], hurdles)
    cost_slack = (v.saving[ix] - need) / model.delta_units[ix]
    s_cap = float(compress(rule.peak)) if retain else 0.0
    risk = ambiguity(v.h[ix], v.hw[ix]) + ambiguity(v.s[ix], v.sw[ix])
    if retain:
        risk += ambiguity(v.s[ix] - s_cap, v.sw[ix])
    gain = risk + ambiguity(cost_slack, v.dw[ix])
    gain += ambiguity(np.maximum(v.h[b], v.s[b]), np.maximum(v.hw[b], v.sw[b]))
    p_joint = (
        plaus(-v.h[ix], v.hw[ix])
        * plaus(s_cap - v.s[ix], v.sw[ix])
        * plaus(cost_slack, v.dw[ix])
    )
    gain *= 0.05 + 0.95 * p_joint
    # Arm-wise recovery prevents an incompatible arm from donating cross-arm information.
    reduction = np.zeros(len(ix))
    for channel in ("H", "S", "delta"):
        for action in task.actions[1:]:
            mask = np.flatnonzero(model.arms[ix] == action)
            if not len(mask):
                continue
            e = model._cell_model(channel, action)
            if not e.feasible:
                continue
            columns = ix[mask]
            cov = e.K[np.ix_(columns, columns)] - e.k[:, columns].T @ e.W[:, columns]
            reduction[mask] += (cov**2 @ (gain[mask] + 0.01)) / np.maximum(
                cov.diagonal() + model.noise[channel][columns] ** 2, 1e-10
            )
    rank = np.where(ok, reduction / cost, -np.inf)
    at = int(rank.argmax())
    j, focused = candidates[at]
    w, a = model.cells[j]
    keys = tuple((w, k, seed) for k in (BASELINE, a) if model.index[w, k] not in visited)
    return keys, focused, float(rank[at])


@dataclass(frozen=True)
class PhysResActiveV4:
    """R-Screen prototype for registered search and confirmation streams."""

    variant: str
    soft: tuple
    rule: Rule
    calibrated: float
    focus_after: tuple
    focus_share: tuple
    direct_only: bool = False
    uniform_seed: int | None = None

    def __call__(self, task, adapter, ledger):
        if (self.variant not in ACTIVE or len(task.search_seeds) not in (2, 3)
                or type(task.budget) is not int or task.budget < 12):
            raise ValueError("Expected registered budget and search/confirmation streams")
        retain = self.variant != "A3a"
        from random import Random
        rng = None if self.uniform_seed is None else Random(self.uniform_seed)
        dynamic = self.variant not in ("A3a", "A3b")
        early = self.variant in ("A4b", "A5", "A5-lin", "A5-noLR")
        radius = self.calibrated if self.variant.startswith("A5") else 2.0
        search, *seeds = task.search_seeds
        hints = feature_hints(adapter, task)
        obs = ObservationModel(tuple(hints))
        macro = {w.world_id: {a: adapter.predict_macro(task, w, a) for a in task.actions} for w in task.pool}
        model = LayeredModel(
            task,
            macro,
            soft=self.soft,
            radius=radius,
            solver_mode="linear" if self.variant.endswith("-lin") else "socp",
            enable_signed_low_rank=not self.variant.endswith("-noLR"),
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
            info = posterior(model, self.rule, retain=retain)
            plans = designs(model, self.rule, info, obs, memo, direct_only=self.direct_only)
            required = len(set(confirm_keys(plans[0], seeds))) if plans else 4 * len(seeds)
            reserve = required if dynamic else 8
            limit = task.budget - reserve
            if ledger.queries_used >= limit:
                break
            nxt = next_query(
                model,
                info,
                self.rule,
                obs,
                memo,
                limit - ledger.queries_used,
                limit,
                retain=retain and self.rule.allow_relief,
                direct_only=self.direct_only,
                rng=rng,
                early=early,
                focus_after=self.focus_after,
                focus_share=self.focus_share,
            )
            if not nxt:
                break
            block, focused, gain = nxt
            if not affordable(ledger.queries_used, len(block), reserve, task.budget):
                raise ValueError("Budget invariant")
            trace.append((ledger.queries_used, reserve, block, focused, gain))
            model = model.hypothetical_update({k: ledger.query(*k) for k in block})
        n = ledger.queries_used
        plans = designs(model, self.rule, info, obs, memo, exact=True, backup=True, direct_only=self.direct_only)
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
            verdict = confirmation(task, d, seeds, checks, self.soft, self.rule)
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
        if not choice:
            return decision(METHOD_ID, ledger=ledger, diagnostics=diag)
        if not choice.box:
            return decision(METHOD_ID, ledger=ledger, action=choice.action, regime="I", diagnostics=diag)
        thresholds = {}
        for k, (lo, hi) in choice.box.items():
            hint = hints.get(k, k) if hasattr(hints, "get") else k
            sensor, unit = hint if isinstance(hint, tuple) else (hint, None)
            thresholds[k] = dict(lower=lo, upper=hi, sensor=sensor, unit=unit)
        return decision(
            METHOD_ID,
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
