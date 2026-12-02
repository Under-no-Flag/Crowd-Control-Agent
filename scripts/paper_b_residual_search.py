"""Budgeted paired microscopic sampling for Paper B, equations B17–B21.

The searcher only obtains microscopic output by purchasing an individual run
through query(world, action, seed). An action and the incumbent share the
same (world, seed), with each distinct baseline charged once. Posterior output
is for sampling guidance; it carries no microscopic safety certificate.
"""

from dataclasses import asdict, dataclass
from math import isfinite
from numbers import Integral

import numpy as np


@dataclass(frozen=True)
class SearchSettings:
    min_reps: int = 3
    beta: float = 2.0
    z: float = 1.96
    length_scale: float = 0.45
    g_prior_sd: float = 60.0
    dJ_prior_sd: float = 2000.0
    epsilon_g: float = 1.0
    epsilon_J: float = 1.0
    epsilon_loss: float = 1400.0
    acquisition: str = "straddle"

    def __post_init__(self):
        if type(self.min_reps) is not int or self.min_reps < 2:
            raise ValueError("min_reps must be an integer >= 2 to estimate sampling variance")
        for name in ("beta", "z", "length_scale", "g_prior_sd", "dJ_prior_sd", "epsilon_g", "epsilon_J"):
            value = getattr(self, name)
            if not isfinite(value) or value <= 0:
                raise ValueError(f"{name} must be finite and positive")
        if not isfinite(self.epsilon_loss) or self.epsilon_loss < 0:
            raise ValueError("epsilon_loss must be finite and nonnegative")
        if self.acquisition not in ("ucb", "straddle"):
            raise ValueError("acquisition must be ucb or straddle")


def _values(cell, regions=None):
    g = np.asarray(cell["g"], dtype=float)
    J = float(cell["J"])
    if g.ndim != 1 or not len(g) or not np.isfinite(g).all() or not isfinite(J):
        raise ValueError("each cell needs finite region margins and a finite service cost")
    if regions is not None and len(g) != regions:
        raise ValueError("inconsistent number of regions")
    return g, J


def _length_scaled_kernel(features, worlds, length_scale):
    x = np.asarray([features[w] for w in worlds], dtype=float)
    if x.ndim != 2 or not x.shape[1] or not np.isfinite(x).all():
        raise ValueError("scenario features must be finite vectors of the same nonzero length")
    extent = np.ptp(x, axis=0)
    x = (x - np.min(x, axis=0)) / np.where(extent > 0, extent, 1.0)
    distances = np.sum(np.square(x[:, None, :] - x[None, :, :]), axis=2)
    return np.exp(-distances / (2 * length_scale ** 2))


def _posterior_output(kernel, indices, observed, sample_se, trend, amplitude, beta):
    """Fixed-hyperparameter stochastic kriging for a mean response.

    Dimensionless covariance C + diag(SE_of_mean^2 / amplitude^2) uses B17
    per site. For weights w, the posterior variance of the latent mean is
    split into Var(f* - w'f_train) and Var(w' observation_noise). A future
    individual simulation's run-to-run variance is not added to this UCB.
    """
    indices = np.asarray(indices, dtype=int)
    trend = np.asarray(trend, dtype=float)
    means = trend.copy()
    spatial = np.ones(len(trend)) * amplitude**2
    noise = np.zeros(len(trend))
    if len(indices):
        measured_kernel = kernel[np.ix_(indices, indices)]
        cross_kernel = kernel[indices, :]
        relative_noise = np.square(np.asarray(sample_se) / amplitude)
        # Dimensionless diagonal jitter handles coincident features and zero
        # empirical noise without pretending to have sampled another seed.
        covariance = measured_kernel + np.diag(relative_noise + 1e-10)
        weights = np.linalg.solve(covariance, cross_kernel)
        means += weights.T @ (np.asarray(observed) - trend[indices])
        spatial = amplitude**2 * np.maximum(
            0., 1. - 2 * np.sum(weights * cross_kernel, axis=0)
            + np.sum(weights * (measured_kernel @ weights), axis=0))
        noise = np.sum(np.square(weights) * np.square(sample_se)[:, None], axis=0)
    se = np.sqrt(spatial + noise)
    return means, se, means + beta*se, np.sqrt(spatial), np.sqrt(noise)


class _Search:
    def __init__(self, features, coarse, actions, seeds, budget, query, initial_worlds, method, settings,
                 partial_initial=False, early_veto=False):
        self.worlds = list(features)
        self.actions = list(actions)
        self.seeds = list(seeds)
        self.initial = list(initial_worlds)
        self.cfg = settings
        self.budget = budget
        self.query = query
        self.method = method
        self.partial_initial = partial_initial
        self.early_veto = early_veto
        if method not in ("residual", "blackbox", "ocba", "uniform"):
            raise ValueError("unknown search method")
        for name, values in (("worlds", self.worlds), ("actions", self.actions), ("seeds", self.seeds),
                             ("initial_worlds", self.initial)):
            if not values or len(set(values)) != len(values):
                raise ValueError(f"{name} must be nonempty and unique")
        if not set(self.initial) <= set(self.worlds):
            raise ValueError("unknown initial world")
        if len(self.seeds) < settings.min_reps:
            raise ValueError("not enough paired seeds")
        if isinstance(budget, bool) or not isinstance(budget, Integral) or budget < 0:
            raise ValueError("budget must count nonnegative integer native runs")
        if budget < (settings.min_reps if partial_initial else len(self.initial)*len(self.actions)*settings.min_reps):
            raise ValueError("budget cannot fund the common initial design")
        self.base = self.actions[0]
        self.kernel = _length_scaled_kernel(features, self.worlds, settings.length_scale)
        self.regions = None
        self.coarse = {}
        if method != "blackbox":
            if set(coarse) != set(self.worlds):
                raise ValueError("coarse grid differs from the public scenario pool")
            for w in self.worlds:
                if set(coarse[w]) != set(self.actions):
                    raise ValueError("coarse action grid differs from the permitted actions")
                for a in self.actions:
                    g, J = _values(coarse[w][a], self.regions)
                    self.regions = len(g)
                    self.coarse[w, a] = (g, J)
        self.records = {(w,a): {} for w in self.worlds for a in self.actions}
        self.trace = []
        self.history = []

    def purchase(self, w, a, seed, trigger):
        samples = self.records[w,a]
        if seed in samples:
            return
        if len(self.trace) >= self.budget:
            raise RuntimeError("microscopic budget exhausted")
        g, J = _values(self.query(w, a, seed), self.regions)
        self.regions = len(g)
        J0 = J if a == self.base else self.records[w,self.base][seed][1]
        delta = J-J0
        samples[seed] = (g, J, delta)
        row = dict(world=w, action=a, seed=seed, reason=trigger, g=g.tolist(), J=J, dJ=delta)
        if self.coarse:
            cg, cJ = self.coarse[w,a]
            cdelta = cJ-self.coarse[w,self.base][1]
            row.update(coarse_g=cg.tolist(), coarse_J=cJ, coarse_dJ=cdelta,
                       residual_g=(g-cg).tolist(), residual_dJ=delta-cdelta)
        self.trace.append(row)

    def extra_seeds(self, w, a, n):
        return [s for s in self.seeds if s not in self.records[w,a]][:n]

    def cost(self, w, a, seeds):
        return len(seeds) + (sum(s not in self.records[w,self.base] for s in seeds) if a != self.base else 0)

    def take(self, w, a, seeds, reason, score=None, before_forecast=None):
        before = len(self.trace)
        for s in seeds:
            self.purchase(w, self.base, s, reason)
            self.purchase(w, a, s, reason)
        self.history.append(dict(world=w, action=a, seeds=list(seeds), reason=reason, score=score,
                                 cost=len(self.trace)-before, spent=len(self.trace),
                                 forecast_before_purchase=before_forecast))

    def summarize(self):
        cells = {w: {} for w in self.worlds}
        for (w,a), samples in self.records.items():
            if not samples:
                continue
            g, J, delta = zip(*samples.values())
            n = len(samples)
            if n < self.cfg.min_reps:
                raise RuntimeError("incomplete paired replicate group")
            gm = np.mean(g, axis=0)
            dm = float(np.mean(delta))
            c = dict(n=n, seeds=list(samples), g=gm.tolist(), g_se=(np.std(g, axis=0, ddof=1)/np.sqrt(n)).tolist(),
                     J=float(np.mean(J)), dJ=dm, dJ_se=float(np.std(delta, ddof=1)/np.sqrt(n)))
            if self.coarse:
                cg, cJ = self.coarse[w,a]
                cdelta = cJ-self.coarse[w,self.base][1]
                c.update(coarse_g=cg.tolist(), coarse_J=cJ, coarse_dJ=cdelta,
                         residual_g=(gm-cg).tolist(), residual_dJ=dm-cdelta)
            cells[w][a] = c
        return cells

    def rejected(self, cells):
        rejected = {}
        if self.method == "blackbox":
            return rejected
        for w in self.worlds:
            for a, c in cells[w].items():
                for j, (mu,se) in enumerate(zip(c["g"], c["g_se"])):
                    lower = mu-self.cfg.z*se
                    if lower > 0 and (a not in rejected or lower > rejected[a]["lower"]):
                        rejected[a] = dict(world=w, region=j, n=c["n"], lower=lower)
        return rejected

    def posterior(self, cells):
        output = {w: {} for w in self.worlds}
        for a in self.actions:
            idx = [i for i,w in enumerate(self.worlds) if a in cells[w]]
            sampled = [cells[self.worlds[i]][a] for i in idx]
            cols = []
            for j in range(self.regions):
                trend = [self.coarse[w,a][0][j] if self.method == "residual" else 0. for w in self.worlds]
                cols.append(_posterior_output(self.kernel, idx, [c["g"][j] for c in sampled],
                            [c["g_se"][j] for c in sampled], trend, self.cfg.g_prior_sd, self.cfg.beta))
            if a == self.base:
                service = (np.zeros(len(self.worlds)),)*5
            else:
                trend = [(self.coarse[w,a][1]-self.coarse[w,self.base][1]) if self.method == "residual" else 0.
                         for w in self.worlds]
                service = _posterior_output(self.kernel, idx, [c["dJ"] for c in sampled],
                          [c["dJ_se"] for c in sampled], trend, self.cfg.dJ_prior_sd, self.cfg.beta)
            for i,w in enumerate(self.worlds):
                result = {}
                for k,suffix in enumerate(("", "_se", "_ucb", "_spatial_se", "_noise_se")):
                    result["g"+suffix] = [float(col[k][i]) for col in cols]
                    result["dJ"+suffix] = float(service[k][i])
                output[w][a] = result
        return output

    def ocba(self, c):
        ratios = [se/max(abs(mu), self.cfg.epsilon_g) for mu,se in zip(c["g"], c["g_se"])]
        ratios.append(c["dJ_se"]/max(abs(c["dJ"]-self.cfg.epsilon_loss), self.cfg.epsilon_J))
        return max(ratios)

    def next_design(self, cells, rejected, turn):
        remaining = self.budget-len(self.trace)
        new, repeat, uniform = [], [], []
        for w in self.worlds if self.method != "ocba" else self.initial:
            for a in self.actions:
                if self.method in ("residual", "ocba") and a in rejected:
                    continue
                c = cells[w].get(a)
                n = c["n"] if c else 0
                seeds = self.extra_seeds(w, a, 1 if c else self.cfg.min_reps)
                if not seeds or self.cost(w, a, seeds) > remaining:
                    continue
                option = (w,a,seeds)
                if self.method in ("uniform", "blackbox"):
                    uniform.append((-n, option))
                elif c:
                    repeat.append((self.ocba(c), option))
                else:
                    new.append(option)
        if uniform:
            _, option = max(uniform, key=lambda row: row[0])
            return (*option, "uniform", None)
        if new and (turn % 2 == 0 or not repeat or max(v for v,_ in repeat) == 0):
            post = self.posterior(cells)
            def criterion(option):
                w,a,_ = option
                p = post[w][a]
                if self.cfg.acquisition == "ucb":
                    return max(p["g_ucb"])
                return max(self.cfg.beta*se-abs(mu) for se,mu in zip(p["g_se"], p["g"]))
            opt = max(new, key=criterion)
            return (*opt, "new_"+self.cfg.acquisition, criterion(opt), post[opt[0]][opt[1]])
        if repeat:
            # No sampled stochastic variability gives B21 all zero weights.
            # Once new cells are exhausted, a balanced tie break keeps measuring.
            score, opt = max(repeat, key=lambda row: (row[0], -cells[row[1][0]][row[1][1]]["n"]))
            return (*opt, "repeat_ocba", score)
        return None

    def run(self):
        for w in self.initial:
            for a in self.actions:
                seeds=self.seeds[:self.cfg.min_reps]
                if not self.partial_initial or self.cost(w,a,seeds)<=self.budget-len(self.trace):
                    self.take(w, a, seeds, "initial")
        turn = 0
        while len(self.trace) < self.budget:
            cells = self.summarize()
            rejected=self.rejected(cells)
            if self.early_veto and all(a in rejected for a in self.actions[1:]):
                break
            selected = self.next_design(cells, rejected, turn)
            if selected is None:
                break
            self.take(*selected)
            turn += 1
        cells = self.summarize()
        return dict(method=self.method, settings=asdict(self.cfg), used=len(self.trace), budget=self.budget,
                    cells=cells, posterior=self.posterior(cells), rejected=self.rejected(cells),
                    trace=self.trace, allocations=self.history)


def run_search(features, coarse, actions, seeds, budget, query, *, initial_worlds, method="residual", settings=None,
               partial_initial=False, early_veto=False):
    """Run B17–B21 on a finite public scenario pool, without evaluator access.

    features[world] is a vector. coarse[world][action] and the on-demand
    query(world,action,seed) return {"g": [peak - limit by region], "J": cost}.
    The first action is the incumbent. Settings and reported uncertainties are
    for the mean of micro realizations. Each seed identifies a shared draw,
    not an independent observation across actions. Seeds from a held-out
    evaluator and final confirmation runs belong outside this interface.

    residual alternates B20 and B21 after a common initial design. ocba only
    revisits initial_worlds. uniform balances counts across the full grid.
    blackbox uses the same balanced samples with a zero-trend kernel regressor;
    it does not access coarse, or use microscopic vetoes to guide selection.
    """
    cfg = settings if isinstance(settings, SearchSettings) else SearchSettings(**(settings or {}))
    return _Search(features, coarse, actions, seeds, budget, query, initial_worlds, method, cfg,
                   partial_initial, early_veto).run()
