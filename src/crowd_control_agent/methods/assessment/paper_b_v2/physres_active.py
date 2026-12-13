"""Paper B B17–B21: physics-residual active search on a public compatible pool."""

from dataclasses import dataclass, replace
from math import sqrt
from statistics import mean, pstdev, stdev

from .adaptive import _AdaptiveSettings, _Measurements, _UNKNOWN, _replicates
from .confirmation import ScreenCell, confirm_screen
from .contracts import BASELINE, finite
from .sampling import OnlineSplit, maximin_latin_hypercube_worlds, normalize_features, split_online
from .sk_search import StochasticKriging, straddle_or_ucb


METHOD_ID = "ours_physres_active"
_FLAGS = ("enable_preprune", "enable_physics_base", "enable_early_veto", "enable_active_search",
          "enable_boundary_ocba", "enable_confirmation")
_CHANNELS = ("margin", "J", "delta_J", "effect")


def _affine_trend(samples, prior_values, floor):
    """Centered ridge slope and empirical-Bayes intercept, per action/channel.

    Each distinct measured world has one vote, not each replication. The slope
    prior favours one, at a strength of two worlds with typical pool leverage.
    The offset prior favours zero with at most 1/4 world of weight; its empirical
    scale broadens for a coherent level shift so units/large offsets do not
    inflate the residual kernel. With one world the slope stays exactly one.
    """
    if not samples:
        return 0., 1.
    g, y = zip(*samples, strict=True)
    g_bar, y_bar = mean(g), mean(y)
    g_scale = max(floor, pstdev(prior_values))
    x = [(v - g_bar) / g_scale for v in g]
    rho = 1 + sum(v * ((obs - pred) - (y_bar - g_bar)) / g_scale
                  for v, obs, pred in zip(x, y, g, strict=True)) / (2 + sum(v*v for v in x))
    offset = y_bar - g_bar
    scatter = max(floor, pstdev([obs - rho*pred for obs, pred in samples]))
    weight = .25 if abs(offset) <= scatter else .25 * (scatter / abs(offset))**2
    calibrated_at_mean = g_bar + len(g) / (len(g) + weight) * offset
    return calibrated_at_mean - rho * g_bar, rho


def _fit(features, evidence, macro, arms, settings):
    fits, affine = {}, {}
    for a in arms:
        measured = {w: tuple(reps.values()) for (w, action), reps in evidence.rows.items() if action == a}
        channels = {w: dict(zip(_CHANNELS, _replicates(rows), strict=True)) for w, rows in measured.items()}
        prior = {}
        if macro is not None:
            prior = {w: {"margin": arms_row[a].margin, "J": arms_row[a].J,
                         "delta_J": arms_row[a].J - arms_row[BASELINE].J}
                     for w, arms_row in macro.items()}
        # Native margin is already the worst signed facility margin. Facility
        # channels are useful for boundary_priority, not simultaneous GP screening.
        fits[a], affine[a] = {}, {}
        for channel in _CHANNELS:
            noise_floor = {"J": .5, "delta_J": .5}.get(channel, settings.margin_floor)
            data = {w: v[channel] for w, v in channels.items()}
            g = {w: values[channel] for w, values in prior.items() if channel in values}
            if len(g) == len(features):
                alpha, rho = _affine_trend([(g[w], mean(v)) for w, v in data.items()],
                                          tuple(g.values()), noise_floor)
            else:
                g, alpha, rho = {}, 0., 0.

            def trend(w, alpha=alpha, rho=rho, g=g):
                return alpha + rho * g.get(w, 0.)

            # A removed systematic bias is not evidence of high residual variance.
            residuals = [mean(v) - trend(w) for w, v in data.items()]
            floor = settings.margin_floor if g else noise_floor
            if g:
                prior_amp = max(floor, pstdev(tuple(g.values())), .35 if channel == "margin" else floor)
            else:
                prior_amp = max(floor, sqrt(mean(r*r for r in residuals)) if residuals else .5)
            # One world can locate the trend but supplies no between-world
            # residual degrees of freedom, regardless of the number of repeats.
            nu_0 = 2.
            dof = max(0, len(residuals) - 1)
            amplitude = max(floor, sqrt((nu_0 * prior_amp**2 + sum(r*r for r in residuals))
                                        / (nu_0 + dof)))
            fits[a][channel] = StochasticKriging(
                length_scale=settings.length_scale, amplitude=amplitude, noise_floor=noise_floor,
                trend=trend).fit(((features[w], v) for w, v in data.items()), trend_inputs=data)
            affine[a][channel] = {"alpha": alpha, "rho": rho, "measured_worlds": len(data)}
    return fits, affine


def _panel(task, features, evidence, fits, pruned, beta):
    measured_arms = {a for _, a in evidence.rows}
    panel = {}
    for w, x in features.items():
        row = panel[w] = {}
        for a in task.actions:
            if a in pruned:
                row[a] = replace(_UNKNOWN, margin_lower=pruned[a][w])
                continue
            if a not in measured_arms:
                # A prior can buy information, but cannot itself issue a decision.
                row[a] = _UNKNOWN
                continue
            models = fits[a]
            m, j, delta, eff = [models[k].predict(x, trend_input=w) for k in _CHANNELS]
            observed = [r for r, _ in evidence.rows.get((w, a), {}).values()]
            row[a] = ScreenCell(
                max((m.mean + beta*m.sd, *(y.margin for y in observed))),
                m.mean - beta*m.sd,
                max(0., j.mean + beta*j.sd),
                delta.mean + beta*delta.sd if a != BASELINE else 0.,
                eff.mean - beta*eff.sd > 0 and all(y.effective for y in observed),
                any(not y.safe for y in observed))
    return panel


def _near_decision_boundary(task, action, rows, beta):
    margins, _, deltas, _ = _replicates(rows)
    n = len(rows)
    if n > 1 and max(margins) == min(margins) and max(deltas) == min(deltas):
        return False  # no observed variation in either decision channel
    if abs(mean(margins)) <= .35:
        return True
    if action == BASELINE:
        return False
    # The same 1 person-second cost floor used by boundary_priority is a
    # provisional scale for a single measurement; do not invent spread for repeats.
    radius = beta * (stdev(deltas) / sqrt(n) if n > 1 else 1.)
    delta = mean(deltas)
    return min(abs(delta + task.hurdles[action]), abs(delta - task.epsilon_loss)) <= radius


@dataclass(frozen=True)
class PhysResActive(_AdaptiveSettings):
    enable_preprune: bool = True
    enable_physics_base: bool = True
    enable_early_veto: bool = True
    enable_active_search: bool = True
    enable_boundary_ocba: bool = True
    enable_confirmation: bool = True
    preprune_margin: float = .1
    length_scale: float = .35

    def __post_init__(self):
        if (any(type(getattr(self, k)) is not bool for k in _FLAGS)
                or any(not finite(x) or x <= 0 for x in (self.preprune_margin, self.length_scale, self.margin_floor))
                or not finite(self.beta, nonnegative=True) or type(self.k_cert) is not int or self.k_cert not in (2, 3)
                or not finite(self.reserve_fraction) or not 0 < self.reserve_fraction < 1
                or type(self.confirmation_reps) is not int or self.confirmation_reps < 1):
            raise ValueError("Invalid PhysRes-Active settings")

    def __call__(self, task, adapter, ledger):
        split = (split_online(task, reserve_fraction=self.reserve_fraction,
                              confirmation_reps=self.confirmation_reps, k=self.k_cert, baseline_fallback=True)
                 if self.enable_confirmation else OnlineSplit(task.search_seeds, (), task.budget, 0))
        evidence = _Measurements(ledger, split, early_veto=self.enable_early_veto)
        features = {w.world_id: normalize_features(w.features, task.observation.feature_bounds)
                    for w in task.pool}
        needs_macro = self.enable_preprune or self.enable_physics_base or self.enable_active_search
        macro = ({w.world_id: {a: adapter.predict_macro(task, w, a) for a in task.actions}
                  for w in task.pool} if needs_macro else None)
        pruned = {}
        if self.enable_preprune:
            for a in task.actions[1:]:
                bounds = {w: row[a].conservation_margin_lower_bound for w, row in macro.items()}
                if all(v is not None and v > self.preprune_margin for v in bounds.values()):
                    pruned[a] = bounds
        arms = tuple(a for a in task.actions if a not in pruned)
        if self.enable_active_search:
            # A high consensus-risk row, not one action-specific extreme per arm.
            shared = max(task.pool, key=lambda w: (
                mean(macro[w.world_id][a].margin for a in arms), -w.distance)).world_id
            searchable = tuple(features)
        else:
            shared = task.centre.world_id
            count = max(1, split.search_budget // (2 * len(arms)))
            fixed = tuple(w.world_id for w in maximin_latin_hypercube_worlds(task, count))
            searchable = tuple(dict.fromkeys((shared, *fixed)))[:count]

        evidence.initialize((shared,), arms)
        explore_count, replicate_next = 0, False
        while True:
            options = list(evidence.choices(searchable, arms))
            if not options:
                break
            unseen = [k for k in options if k[:2] not in evidence.rows]
            repeat = [k for k in options if k[:2] in evidence.rows]
            covered = dict.fromkeys((a for a in arms if a not in evidence.vetoed), 0)
            for _, a in evidence.rows:
                if a in covered:
                    covered[a] += 1
            exhausted = all(n == len(searchable) for n in covered.values())
            may_replicate = exhausted or (min(covered.values()) >= 2 and (replicate_next or not unseen))
            boundary = [key for key in repeat
                        if _near_decision_boundary(task, key[1], tuple(evidence.rows[key[:2]].values()), self.beta)
                        ] if self.enable_boundary_ocba and may_replicate else []
            if boundary:
                phase, options = "boundary_replication", boundary

                def score(key):
                    return self._boundary(task, evidence, *key[:2])

                replicate_next = False
            elif unseen:
                fits, _ = _fit(features, evidence, macro if self.enable_physics_base else None, arms, self)
                straddle = explore_count % 2 == 0
                phase = "straddle" if straddle else "ucb"

                def score(key):
                    w, a, _ = key
                    m = fits[a]["margin"].predict(features[w], trend_input=w)
                    return straddle_or_ucb(m, self.beta, straddle=straddle)

                options = [key for key in unseen if covered[key[1]] < 2] or unseen
                explore_count += 1
                replicate_next = True
            elif not self.enable_boundary_ocba:
                phase, options = "uniform_replication", repeat

                def score(key):
                    return -len(evidence.rows[key[:2]])

            else:
                break
            key = max(options, key=lambda row: (score(row), row[1] != BASELINE))
            evidence.buy(*key, phase, acquisition=score(key))

        fits, affine = _fit(features, evidence, macro if self.enable_physics_base else None, arms, self)
        panel = _panel(task, features, evidence, fits, pruned, self.beta)
        return confirm_screen(
            METHOD_ID, task, adapter, ledger, panel,
            replace(split, confirmation_budget=ledger.remaining if split.confirmation else 0),
            vetoed=evidence.vetoed, k=self.k_cert, beta=self.beta, export_thresholds=True,
            baseline_fallback=self.enable_confirmation, predictive_only=not self.enable_confirmation,
            validate_baseline_extrapolation=affine[BASELINE]["margin"]["measured_worlds"] == 1,
            diagnostics={**evidence.audit(), "flags": {k: getattr(self, k) for k in _FLAGS},
                         "initial_worlds_by_action": {a: (shared,) for a in arms},
                         "searchable_worlds": searchable,
                         "trend": "shrinkage_affine_macro" if self.enable_physics_base else "zero",
                         "affine_trends": affine, "preprune_margin": self.preprune_margin,
                         "pruned_actions": {a: {"min_lower_bound": min(bounds.values()), "world_bounds": bounds}
                                            for a, bounds in pruned.items()},
                         "actions_with_complete_conservation_bounds": tuple(
                             a for a in task.actions[1:] if macro is not None and all(
                                 row[a].conservation_margin_lower_bound is not None for row in macro.values())),
                         "macro_evaluations": len(features) * len(task.actions) if macro is not None else 0})


def ours_physres_active(task, adapter, ledger, **settings):
    return PhysResActive(**settings)(task, adapter, ledger)
