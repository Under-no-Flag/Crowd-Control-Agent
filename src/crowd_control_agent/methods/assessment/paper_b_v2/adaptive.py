"""B6 full-pool SK active search and B7 fixed-design constrained OCBA."""

from collections import defaultdict
from dataclasses import dataclass
from math import fsum, sqrt
from statistics import mean, stdev

from .confirmation import ScreenCell, confirm_screen
from .contracts import BASELINE, finite
from .sampling import buy_block, crn_keys, maximin_worlds, normalize_features, split_online
from .sk_search import StochasticKriging, straddle_or_ucb


_UNKNOWN = ScreenCell(float("inf"), -float("inf"), float("inf"), float("inf"), False)


class _Measurements:
    def __init__(self, ledger, split, *, early_veto=True):
        self.ledger = ledger
        self.split = split
        self.rows = defaultdict(dict)
        self.vetoed = {}
        self.trace = []
        self.early_veto = early_veto

    def choices(self, worlds, actions):
        for w in worlds:
            for a in actions:
                if a in self.vetoed:
                    continue
                seeds = sorted(self.split.search, key=lambda s: s not in self.rows.get((w, BASELINE), ()))
                for s in seeds:
                    if s in self.rows.get((w, a), ()):
                        continue
                    if self.ledger.can_afford(crn_keys(w, a, s), ceiling=self.split.search_budget):
                        yield w, a, s
                        # Within a cell prefer another action's already paid baseline.
                        break

    def buy(self, w, a, s, phase, *, acquisition=None, ceiling=None):
        block = buy_block(self.ledger, crn_keys(w, a, s), ceiling=(
            self.split.search_budget if ceiling is None else min(ceiling, self.split.search_budget)))
        if block is None:
            return False
        base = block[w, BASELINE, s]
        self.rows[w, BASELINE][s] = (base, base)
        arm = block[w, a, s]
        self.rows[w, a][s] = (arm, base)
        if self.early_veto and a != BASELINE and not arm.safe:
            self.vetoed[a] = (w, s)
        self.trace.append({"phase": phase, "world": w, "action": a, "seed": s,
                           "acquisition": acquisition})
        return True

    def initialize(self, worlds, actions):
        if self.split.search:
            seed = self.split.search[0]
            for w in worlds:
                for a in actions:
                    if a not in self.vetoed:
                        self.buy(w, a, seed, "initial")

    def audit(self):
        return {"search_trace": self.trace, "early_vetoes": self.vetoed,
                "search_queries": self.ledger.queries_used,
                "search_seeds": self.split.search, "confirmation_seeds": self.split.confirmation,
                "search_budget": self.split.search_budget,
                "confirmation_budget": self.split.confirmation_budget}


def _replicates(rows):
    return ([a.margin for a, _ in rows], [a.J for a, _ in rows],
            [a.J - b.J for a, b in rows], [1. if a.effective else -1. for a, _ in rows])


def _sd(values, floor):
    return max(floor, stdev(values)) if len(values) > 1 else floor


def boundary_priority(rows, action, hurdle, epsilon_loss, *, margin_floor=.02,
                      cost_floor=1., epsilon=1e-9):
    """Inverse boundary SNR (B21), using paired deltas and standard errors."""
    if not rows:
        return 0.
    margins, _, delta, _ = _replicates(rows)
    channels = [margins]
    for facility in sorted(set.intersection(*(set(a.facility_margins) for a, _ in rows))):
        channels.append([a.facility_margins[facility] for a, _ in rows])
    score = max(_sd(x, margin_floor) / max(abs(mean(x)), epsilon) for x in channels)
    if action != BASELINE:
        d = mean(delta)
        distance = min(abs(d + hurdle), abs(d - epsilon_loss))
        score = max(score, _sd(delta, cost_floor) / max(distance, epsilon))
    return score / sqrt(len(rows))


def _empirical_cell(rows, beta):
    if not rows:
        return _UNKNOWN
    margins, costs, deltas, effect = _replicates(rows)

    def band(values):
        mid = mean(values)
        radius = beta * stdev(values) / sqrt(len(values)) if len(values) > 1 else 0.
        return mid - radius, mid + radius

    low, high = band(margins)
    return ScreenCell(max(high, max(margins)), low, band(costs)[1], band(deltas)[1],
                      all(e > 0 for e in effect), max(margins) > 0)


def _fit_surface(arms, features, rows, length_scale, margin_floor):
    fits = {}
    for a in arms:
        cells = {w: _replicates(tuple(reps.values())) for (w, arm), reps in rows.items() if arm == a}
        models = []
        for i in range(4):
            data = [(features[w], v[i]) for w, v in cells.items()]
            means = [mean(v) for _, v in data]
            floor = (margin_floor, .5, .5, .02)[i]
            amplitude = max(floor, sqrt(fsum(v*v for v in means) / len(means))) if means else max(floor, 1.)
            models.append(StochasticKriging(length_scale=length_scale, amplitude=amplitude,
                                            noise_floor=floor).fit(data))
        fits[a] = models
    return fits


def _sk_panel(task, features, evidence, fits, beta):
    fitted_actions = {a for _, a in evidence.rows}
    panel = {}
    for w, x in features.items():
        row = panel[w] = {}
        for a in task.actions:
            if a not in fitted_actions:
                row[a] = _UNKNOWN
                continue
            m, j, delta, eff = [sk.predict(x) for sk in fits[a]]
            observed = [y for y, _ in evidence.rows.get((w, a), {}).values()]
            row[a] = ScreenCell(
                max((m.mean + beta*m.sd, *(y.margin for y in observed))),
                m.mean - beta*m.sd, max(0., j.mean + beta*j.sd),
                delta.mean + beta*delta.sd if a != BASELINE else 0.,
                eff.mean - beta*eff.sd > 0 and all(y.effective for y in observed),
                any(not y.safe for y in observed))
    return panel


@dataclass(frozen=True)
class _AdaptiveSettings:
    beta: float = 1.5
    k_cert: int = 2
    reserve_fraction: float = .25
    confirmation_reps: int = 1
    margin_floor: float = .02

    def _split(self, task):
        if (self.k_cert not in (2, 3) or not finite(self.beta, nonnegative=True)
                or not finite(self.margin_floor) or self.margin_floor <= 0):
            raise ValueError("Invalid adaptive search settings")
        return split_online(task, reserve_fraction=self.reserve_fraction,
                            confirmation_reps=self.confirmation_reps, k=self.k_cert)

    def _boundary(self, task, evidence, w, a):
        return boundary_priority(tuple(evidence.rows.get((w, a), {}).values()), a, task.hurdles[a],
                                 task.epsilon_loss, margin_floor=self.margin_floor)


@dataclass(frozen=True)
class B6PureCboSk(_AdaptiveSettings):
    length_scale: float = .35
    initial_worlds: int = 1

    def __call__(self, task, adapter, ledger):
        if (type(self.initial_worlds) is not int or self.initial_worlds < 1
                or not finite(self.length_scale) or self.length_scale <= 0):
            raise ValueError("Invalid initial SK design or length scale")
        split = self._split(task)
        evidence = _Measurements(ledger, split)
        features = {w.world_id: normalize_features(w.features, task.observation.feature_bounds)
                    for w in task.pool}
        initial = tuple(w.world_id for w in maximin_worlds(task, self.initial_worlds))
        evidence.initialize(initial, task.actions)
        iteration = 0
        while True:
            fits = _fit_surface(task.actions, features, evidence.rows, self.length_scale, self.margin_floor)
            options = list(evidence.choices(features, task.actions))
            if not options:
                break
            unseen = [row for row in options if row[:2] not in evidence.rows]
            repeated = [row for row in options if row[:2] in evidence.rows]
            if repeated and (not unseen or iteration % 3 == 2):
                phase = "boundary_replication"

                def score(key):
                    return self._boundary(task, evidence, *key[:2])

                options = repeated
            else:
                straddle = iteration % 2 == 0
                phase = "straddle" if straddle else "ucb"

                def score(key):
                    w, a, _ = key
                    return straddle_or_ucb(fits[a][0].predict(features[w]), self.beta, straddle=straddle)

                options = unseen
            # When scores tie within one world, prefer testing an intervention.
            key = max(options, key=lambda row: (score(row), row[1] != BASELINE))
            evidence.buy(*key, phase, acquisition=score(key))
            iteration += 1
        panel = _sk_panel(task, features, evidence, fits, self.beta)
        return confirm_screen("b6_pure_cbo_sk", task, adapter, ledger, panel, split,
                              vetoed=evidence.vetoed, k=self.k_cert, beta=self.beta, export_thresholds=True,
                              diagnostics={**evidence.audit(), "initial_worlds": initial,
                                           "trend": "zero", "physics_prescreen": False})


@dataclass(frozen=True)
class B7CocbaCrn(_AdaptiveSettings):
    initial_worlds: int | None = None

    def __call__(self, task, adapter, ledger):
        split = self._split(task)
        n = self.initial_worlds
        if n is None:
            n = max(1, split.search_budget // (2 * len(task.actions)))
        elif type(n) is not int or n < 1:
            raise ValueError("Require at least one fixed design world")
        worlds = tuple(w.world_id for w in maximin_worlds(task, n))
        evidence = _Measurements(ledger, split)
        evidence.initialize(worlds, task.actions)
        while True:
            options = list(evidence.choices(worlds, task.actions))
            if not options:
                break

            def priority(key):
                return self._boundary(task, evidence, *key[:2])

            # Complete any initially under-sampled (nonvetoed) cells before
            # allocating extra replications by inverse boundary SNR.
            key = max(options, key=lambda row: (row[:2] not in evidence.rows, priority(row),
                                               row[1] != BASELINE))
            evidence.buy(*key, "ocba", acquisition=priority(key))
        panel = {
            w: {a: _empirical_cell(tuple(evidence.rows.get((w, a), {}).values()), self.beta)
                for a in task.actions} for w in worlds
        }
        return confirm_screen("b7_cocba_crn", task, adapter, ledger, panel, split,
                              vetoed=evidence.vetoed, k=self.k_cert, beta=self.beta, export_thresholds=False,
                              diagnostics={**evidence.audit(), "initial_worlds": worlds})


def b6_pure_cbo_sk(task, adapter, ledger, **settings):
    return B6PureCboSk(**settings)(task, adapter, ledger)


def b7_cocba_crn(task, adapter, ledger, **settings):
    return B7CocbaCrn(**settings)(task, adapter, ledger)

