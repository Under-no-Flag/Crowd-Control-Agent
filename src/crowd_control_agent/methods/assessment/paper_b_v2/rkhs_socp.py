"""Finite-pool conditional recovery. All radii are fixed before the first query."""
from __future__ import annotations

from copy import copy
from functools import lru_cache
from typing import Literal

import numpy as np
from scipy.optimize import minimize
from scipy.spatial.distance import cdist

from .contracts import BASELINE
from .interfaces import Bounds, FacilityEvidence
from .sampling import normalize_features


def compress(x):
    x = np.asarray(x)
    return np.minimum(x, 0) + .15*np.log1p(np.maximum(x, 0)/.15)


def physical(x):
    return np.minimum(x, 0) + .15*np.expm1(np.maximum(x, 0)/.15)


def compress_cost(x):
    x = np.asarray(x)
    return np.clip(x, -2., 2.) + np.sign(x)*2*np.log1p(np.maximum(abs(x)-2., 0.)/2)


def physical_cost(x):
    x = np.asarray(x)
    return np.clip(x, -2., 2.) + np.sign(x)*2*np.expm1(np.maximum(abs(x)-2., 0.)/2)


@lru_cache(maxsize=256)
def facility_alignment(public, native):
    """Prefer a unique facility match, then a unique metric. Preserve every key."""
    groups = {}
    for key in native:
        name, _, metric = key.partition("::")
        for choices in ([k for k in public if k == key],
                        [k for k in public if "::" not in k and k == name],
                        [k for k in public if "::" not in k and name.startswith(k + "_")],
                        [k for k in public if metric and k.endswith("::"+metric)]):
            if len(choices) == 1:
                groups[key] = choices[0]
                break
    return FacilityEvidence(groups, catch_all="other")


def grouped(public, outcome):
    native = outcome.facility_margins
    if not native:
        return {"margin": outcome.margin}
    return facility_alignment(tuple(public), tuple(native)).maxima(native)


def signed_kernel(x, phi, arms, enable_signed_low_rank=True):
    d = np.sqrt(3)*cdist(x, x)/np.sqrt(x.shape[1])
    def matern(r):
        return (1+r)*np.exp(-r)
    # Each signed coordinate is a tanh, so the normalized row norm is at most one.
    phi_n = phi/np.sqrt(phi.shape[1])
    shared = .20 + (.35*(phi_n @ phi_n.T) if enable_signed_low_rank else 0.)
    return shared*matern(d/.85) + .45*np.equal.outer(arms, arms)*matern(d/.55)


def _factor(k):
    try:
        return np.linalg.cholesky(k)
    except np.linalg.LinAlgError:
        v, q = np.linalg.eigh(k)
        return q*np.sqrt(v.clip(0))


class Envelope:
    """One normalized residual channel. Rows of K are indexed by pool cell."""

    def __init__(self, kernel, indices, y, noise, radius, upper_noise=None):
        self.K, self.B = kernel, radius
        self.idx = i = np.asarray(indices, dtype=int)
        self.y, self.noise = np.asarray(y, float), np.asarray(noise, float)
        self.k = k = kernel[i]
        self.gram = gram = k[:, i]
        self.F = _factor(gram)
        self.upper_noise = (self.noise if upper_noise is None
                            else np.broadcast_to(upper_noise, self.y.shape))
        self.upper = ~np.isposinf(self.upper_noise)
        self.A = np.vstack((self.F[self.upper], -self.F))
        self.b = np.r_[(self.y+self.upper_noise)[self.upper], self.noise-self.y]
        self.theta = self._minimum()
        self.feasible = self.theta is not None and np.linalg.norm(self.theta) <= radius+1e-8
        self.W = w = np.linalg.solve(gram + 1e-5*np.eye(len(i)), k)
        # For the linear outer bound only, close missing faces at the
        # pointwise RKHS ball bound. Never reuse a censored value as an upper.
        high = np.where(self.upper, self.upper_noise, radius*np.sqrt(kernel.diagonal()[i])-self.y)
        self.mean = (self.y + .5*(high-self.noise)) @ w
        self.power2 = (kernel.diagonal()-np.sum(w*(2*k-gram@w), axis=0)).clip(0)
        self.linear_noise = .5*(high+self.noise)
        self.width = radius*np.sqrt(self.power2) + self.linear_noise @ abs(w)
        self.cache = {}
        self.projection = np.linalg.lstsq(self.F, k, rcond=None)[0]
        self.gaps = {}

    def _minimum(self):
        if not len(self.idx):
            return np.empty(0)
        # An interpolant inside the ball already proves non-emptiness.
        x = np.linalg.lstsq(self.F, self.y, rcond=None)[0]
        if np.linalg.norm(x) <= self.B and np.max(self.A@x-self.b) <= 1e-9:
            return x
        result = minimize(lambda t: (.5*t@t, t), np.zeros_like(x), jac=True, method="SLSQP",
                          constraints=dict(type="ineq", fun=lambda t: self.b-self.A@t,
                                           jac=lambda t: -self.A),
                          options={"ftol": 1e-11})
        if np.max(self.A@result.x-self.b) <= 1e-8:
            return result.x
        return None

    def representer(self, j, other=None):
        proj = self.projection[:, j].copy()
        norm2 = self.K[j, j]
        if other is not None:
            proj -= self.projection[:, other]
            norm2 += self.K[other, other]-2*self.K[j, other]
        return np.r_[proj, np.sqrt(max(0., norm2-proj@proj))]

    def _active(self, c, A):
        """Solve the KKT system on a candidate face, accepting only a primal-dual match."""
        # A dense ridge solution frequently starts on incompatible faces.
        # Grow a feasible active set from the unconstrained ball instead.
        active = []
        for _ in range(2*len(c)):
            rows = A[active]
            gram = rows@rows.T
            try:
                coef = np.linalg.solve(gram, np.column_stack((self.b[active], rows@c)))
            except np.linalg.LinAlgError:
                return None
            origin = coef[:, 0]@rows
            direction = c-coef[:, 1]@rows
            remaining = self.B**2-origin@origin
            if remaining <= 0 or direction@direction < 1e-20:
                return None
            scale = np.sqrt(remaining/(direction@direction))
            mu = coef[:, 1]-coef[:, 0]/scale
            if mu.min(initial=0) < -1e-9:
                active.pop(int(mu.argmin()))
                continue
            t = origin+scale*direction
            slack = A@t-self.b
            if slack.max(initial=0.) > 1e-9:
                i = int(slack.argmax())
                if i in active:
                    return None
                active.append(i)
                continue
            mu = mu.clip(0)
            bound = self.B*np.linalg.norm(c-mu@rows)+self.b[active]@mu
            if abs(bound-c@t) < 1e-7 and np.linalg.norm(t) <= self.B+1e-8:
                return float(bound), t
            break
        return None

    def support(self, j, sign=1, other=None, *, audit=False):
        """Dual upper support, optionally with an independent primal witness."""
        if not self.feasible:
            raise ValueError("Empty version space")
        key = j, sign, other
        if not audit and key in self.cache:
            return self.cache[key]
        # An attainable slab face gives matching one-hot dual and primal.
        same = self.idx == j
        upper = self.y+self.upper_noise
        lower = self.noise-self.y
        face, reverse = (upper, lower) if sign > 0 else (lower, upper)
        if other is None and np.isfinite(face[same]).any():
            u = np.min(face[same])
            target = self.y.copy()
            target[same] = sign*u
            t = np.linalg.lstsq(self.F, target, rcond=None)[0]
            if np.linalg.norm(t) <= self.B and np.max(self.A@t-self.b) <= 1e-9:
                self.cache[key] = float(u)
                self.gaps[key] = abs(float(u-sign*self.F[same][0]@t))
                if audit:
                    return float(u), float(sign*self.F[same][0]@t), np.r_[t, 0.]
                return float(u)
        if other is not None and np.isfinite(face[same]).any() and np.isfinite(reverse[self.idx == other]).any():
            opposite = self.idx == other
            u = np.min(face[same])
            v = np.min(reverse[opposite])
            target = self.y.copy()
            target[same], target[opposite] = sign*u, -sign*v
            t = np.linalg.lstsq(self.F, target, rcond=None)[0]
            if np.linalg.norm(t) <= self.B and np.max(self.A@t-self.b) <= 1e-9:
                primal = sign*(self.F[same][0]-self.F[opposite][0])@t
                self.cache[key] = float(u+v)
                self.gaps[key] = abs(float(u+v-primal))
                if audit:
                    return float(u+v), float(primal), np.r_[t, 0.]
                return float(u+v)
        c = sign*self.representer(j, other)
        w = sign*(self.W[:, j] - (0 if other is None else self.W[:, other]))
        A = np.pad(self.A, ((0, 0), (0, 1)))
        def dual(mu):
            r = c-mu@A
            n = np.linalg.norm(r)
            return self.B*n+self.b@mu, self.b-self.B*(A@r)/max(n, 1e-14)
        start = np.r_[w[self.upper].clip(0), (-w).clip(0)]
        best = min(dual(start)[0], self.B*np.linalg.norm(c))
        match = self._active(c, A)
        if match is not None:
            bound, t = match
            best = min(best, bound)
            self.gaps[key] = abs(float(best-c@t))
        elif len(start):
            result = minimize(dual, start, jac=True, method="SLSQP",
                              bounds=[(0, None)]*len(start), options={"ftol": 1e-11, "maxiter": 150})
            # Every nonnegative iterate is an upper bound, even on early exit.
            best = min(best, dual(result.x.clip(0))[0])
            if other is None:
                same = self.idx == j
                if same.any():
                    best = min(best, np.min(face[same]))
        self.cache[key] = float(best)
        if not audit:
            return float(best)
        primal = minimize(lambda t: (-c@t, -c), np.r_[self.theta, 0.], jac=True, method="SLSQP",
                          constraints=dict(type="ineq", fun=lambda t: np.r_[self.b-A@t, self.B**2-t@t],
                                           jac=lambda t: np.vstack((-A, -2*t))),
                          options={"ftol": 1e-11, "maxiter": 300})
        t = primal.x
        if max(np.max(A@t-self.b, initial=0.), np.linalg.norm(t)-self.B) > 1e-7:
            raise ArithmeticError("Invalid primal witness")
        self.gaps[key] = abs(float(best-c@t))
        return float(best), float(c@t), t

    def power(self, j):
        return float(self.representer(j)[-1])


class RkhsSocpUncertaintySet:
    """Public macro prior plus bounded residuals. 'margin' also models the scalar maximum."""

    def __init__(self, task, macro, observations=None, *, radius=2., cost_radius=2., enable_signed_low_rank=True,
                 solver_mode: Literal["socp", "linear"]="socp"):
        if solver_mode not in ("linear", "socp") or any(not np.isfinite(r) or r < 0 for r in (radius, cost_radius)):
            raise ValueError("Invalid recovery settings")
        self.cost_radius = cost_radius
        self.task, self.macro, self.radius = task, macro, radius
        self.solver_mode, self.signed = solver_mode, enable_signed_low_rank
        self.cells = tuple((w.world_id, a) for w in task.pool for a in task.actions)
        self.index = {key: i for i, key in enumerate(self.cells)}
        self.arms = arms = np.array([a for _, a in self.cells])
        self.base = base = np.arange(len(arms))//len(task.actions)*len(task.actions)
        preds = [macro[w][a] for w, a in self.cells]
        self.public = tuple(sorted(set().union(*(p.facility_margins for p in preds))))
        self.floor = np.array([p.conservation_margin_lower_bound if p.conservation_margin_lower_bound
                               is not None else -np.inf for p in preds])
        m = np.array([p.margin for p in preds])
        costs = np.array([p.J for p in preds])
        floor = max(1., max(task.hurdles.values()))
        matrix = costs.reshape(len(task.pool), -1)
        changes = abs(matrix[:, 1:]-matrix[:, :1])
        self.scale = max(floor, np.median(np.median(matrix, axis=0)))
        self.delta_scale = max(floor, np.median(np.median(changes, axis=0)) if changes.size else 0.)
        self.prior = {"margin": compress(m), "J": compress_cost(costs/self.scale),
                      "delta": compress_cost((costs-costs[base])/self.delta_scale),
                      "effect": np.array([1. if p.effective else -1. for p in preds])}
        util = np.clip((m+.25)/.35, 0, 1)
        self.noise = {"J": .02+.06*util, "delta": .02+.06*np.maximum(util, util[base]),
                      "effect": np.full(len(m), .01)}
        features = np.array([normalize_features(w.features, task.observation.feature_bounds) for w in task.pool])
        self.x = x = np.repeat(features, len(task.actions), axis=0)
        loads = np.array([[p.facility_margins.get(g, p.margin) for g in self.public]
                          or [p.margin] for p in preds])
        diff = loads-loads[base]
        main = loads[base].argmax(axis=1)
        own = diff[np.arange(len(m)), main]
        spill = np.where(np.arange(loads.shape[1]) == main[:, None], -np.inf, diff).max(axis=1)
        spill[~np.isfinite(spill)] = 0.
        self.kernels = {}
        for g in ("margin", *self.public, "other"):
            raw = np.array([p.facility_margins.get(g, p.margin) for p in preds])
            self.prior[g] = compress(raw)
            structural = .5*(arms != BASELINE) + .5*((loads >= m[:, None]-.05).sum(axis=1)>1)
            self.noise[g] = .035+.09*np.clip((raw+.25)/.35, 0, 1)+.015*structural
            phi = np.tanh(np.column_stack((-own, spill, raw-raw[base]))/.25)
            self.kernels[g] = signed_kernel(x, phi, arms, self.signed)
        for g in ("J", "delta", "effect"):
            self.kernels[g] = self.kernels["margin"]
        self._condition(dict(observations or {}))

    def _condition(self, observations):
        self.observations = observations
        self.models = {}
        self.samples = {}
        self._append(observations)

    def _append(self, observations):
        for (w, a, s), y in observations.items():
            i = self.index[w, a]
            values = grouped(self.public, y)
            values["margin"] = y.margin
            censored = {g for g, v in values.items() if v > 0}
            values = {g: min(float(compress(v)), .35) for g, v in values.items()}
            values["effect"] = 1. if y.effective else -1.
            if y.safe:
                values["J"] = compress_cost(y.J/self.scale)
            base = self.observations.get((w, BASELINE, s))
            if y.safe and base and base.safe:
                values["delta"] = compress_cost((y.J-base.J)/self.delta_scale)
            for g, v in values.items():
                self.samples.setdefault(g, []).append((i, v-self.prior[g][i], g in censored))

    def channel_radius(self, g):
        return self.cost_radius if g in ("J", "delta") else self.radius

    def model(self, g):
        if g not in self.models:
            data = self.samples.get(g, ())
            idx = [i for i, _, _ in data]
            noise = self.noise[g][idx]
            upper = np.where([c for _, _, c in data], np.inf, noise)
            self.models[g] = Envelope(self.kernels[g], idx, [v for _, v, _ in data],
                                      noise, self.channel_radius(g), upper_noise=upper)
        return self.models[g]

    @property
    def violating_groups(self):
        bad = [g for g in self.samples if not self.model(g).feasible]
        if any(y.margin < self.floor[self.index[w, a]]-1e-9
               for (w, a, _), y in self.observations.items()):
            bad.append("conservation")
        return tuple(bad)

    @property
    def feasible(self):
        return not self.violating_groups

    @property
    def assumption_provenance(self):
        return dict(radius=self.radius, cost_radius=self.cost_radius, cost_knee=2., solver_mode=self.solver_mode, signed=self.signed,
                    violating_groups=self.violating_groups, channels=tuple(self.samples),
                    cost_scale=float(self.scale), delta_scale=float(self.delta_scale),
                    compression=.15, post_jam_lower_cap=.35, cost_noise=(.02, .06),
                    disturbance=(.035, .09, .015))

    def hypothetical_update(self, observations):
        out = copy(self)
        if any(k in self.observations and self.observations[k] != y for k, y in observations.items()):
            raise ValueError("Conflicting outcome for a paid key")
        new = {k: v for k, v in observations.items() if k not in self.observations}
        if any((w, BASELINE, s) not in self.observations and (w, BASELINE, s) in new
               for w, a, s in self.observations):
            out._condition({**self.observations, **new})
        else:
            out.observations = {**self.observations, **new}
            out.models = {}
            out.samples = {g: list(rows) for g, rows in self.samples.items()}
            out._append(new)
        return out

    def counterexamples(self, action):
        return frozenset(w for (w, a, _), y in self.observations.items() if a == action and not y.safe)

    def kernel_power(self, group, world_id, action):
        return self.model(group).power(self.index[world_id, action])

    def interval(self, g, j, exact=True):
        e = self.model(g)
        if not e.feasible:
            raise ValueError("Empty version space")
        p, d = self.prior[g][j], self.noise[g][j]
        if exact and self.solver_mode == "socp":
            return p-e.support(j, -1)-d, p+e.support(j)+d
        return p+e.mean[j]-e.width[j]-d, p+e.mean[j]+e.width[j]+d

    @property
    def safety_groups(self):
        groups = tuple(g for g in self.samples if g not in ("J", "delta", "effect", "margin"))
        if not groups or any(not y.facility_margins for y in self.observations.values()):
            return ("margin",)
        return groups

    def bounds(self, world_id, action, *, exact=True):
        j = self.index[world_id, action]
        safety = [self.interval(g, j, exact) for g in self.safety_groups]
        lo, hi = (max(v) for v in zip(*safety))
        lo, hi = np.maximum(self.floor[j], physical([lo, hi]))
        cost = np.maximum(0., physical_cost(self.interval("J", j, exact))*self.scale)
        delta = (0., 0.) if action == BASELINE else physical_cost(self.interval("delta", j, exact))*self.delta_scale
        return Bounds((float(lo), float(hi)), tuple(map(float, cost)), tuple(map(float, delta)),
                      tuple(map(float, self.interval("effect", j, exact))))

    def paired_cost_diff_upper(self, world_id, a, b):
        if a == b:
            return 0.
        i, j = self.index[world_id, a], self.index[world_id, b]
        def upper(g, scale):
            e = self.model(g)
            # A compressed difference cannot itself be inverted. Outside the
            # linear region use the difference of monotone endpoint bounds.
            left, right = self.interval(g, i, False), self.interval(g, j, False)
            if max(map(abs, (*left, *right))) > 2:
                return scale*(physical_cost(left[1])-physical_cost(right[0]))
            if self.solver_mode == "socp":
                u = e.support(i, other=j)
            else:
                w = e.W[:, i]-e.W[:, j]
                c = e.representer(i, j)
                u = w@e.y + e.B*np.linalg.norm(c-np.r_[w@e.F, 0.])+abs(w)@e.noise
            return scale*(self.prior[g][i]-self.prior[g][j]+u+self.noise[g][i]+self.noise[g][j])
        return float(min(upper("J", self.scale), upper("delta", self.delta_scale)))
