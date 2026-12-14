"""Finite-pool conditional recovery with optional arm-wise safety and cost relaxation."""
from __future__ import annotations

from copy import copy
from functools import cached_property, lru_cache
from itertools import combinations
from typing import Literal

import numpy as np
from scipy.optimize import minimize
from scipy.spatial.distance import cdist

from .contracts import BASELINE, finite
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


def signed_kernel(x, phi, arms, enable_signed_low_rank=True, *, match_diagonal=False):
    d = np.sqrt(3)*cdist(x, x)/np.sqrt(x.shape[1])
    def matern(r):
        return (1+r)*np.exp(-r)
    # Each signed coordinate is a tanh, so the normalized row norm is at most one.
    phi_n = phi/np.sqrt(phi.shape[1])
    same = np.equal.outer(arms, arms)
    if enable_signed_low_rank:
        shared = .20 + .35*(phi_n @ phi_n.T)
    elif match_diagonal:
        # Preserve exact cell-wise prior variance while removing all cross-action
        # signed coupling (strictly PSD Schur product of same-arm and rank-1 norms).
        norms = np.linalg.norm(phi_n, axis=1)
        shared = .20 + .35*same*np.outer(norms, norms)
    else:
        shared = .20
    return shared*matern(d/.85) + .45*same*matern(d/.55)


def _factor(k):
    try:
        return np.linalg.cholesky(k)
    except np.linalg.LinAlgError:
        v, q = np.linalg.eigh(k)
        return q*np.sqrt(v.clip(0))


class _LinearRecovery:
    """One normalized residual channel. Rows of K are indexed by pool cell."""

    def __init__(self, kernel, indices, y, noise, radius, upper_noise=None):
        self.K, self.B = kernel, radius
        self.idx = i = np.asarray(indices, dtype=int)
        self.y, self.noise = np.asarray(y, float), np.asarray(noise, float)
        self.k = k = kernel[i]
        self.gram = gram = k[:, i]
        self.upper_noise = (self.noise if upper_noise is None
                            else np.broadcast_to(upper_noise, self.y.shape))
        self.upper = ~np.isposinf(self.upper_noise)
        self.W = w = np.linalg.solve(gram + 1e-5*np.eye(len(i)), k)
        # For the linear outer bound only, close missing faces at the
        # pointwise RKHS ball bound. Never reuse a censored value as an upper.
        high = np.where(self.upper, self.upper_noise, radius*np.sqrt(kernel.diagonal()[i])-self.y)
        self.mean = (self.y + .5*(high-self.noise)) @ w
        self.power2 = (kernel.diagonal()-np.sum(w*(2*k-gram@w), axis=0)).clip(0)
        self.linear_noise = .5*(high+self.noise)
        self.width = radius*np.sqrt(self.power2) + self.linear_noise @ abs(w)

class Envelope(_LinearRecovery):
    """One RKHS ball and its paid slabs, with dual support certificates."""

    def __init__(self, kernel, indices, y, noise, radius, upper_noise=None, *,
                 known_theta=None, defer_projection=False, _joint_infeasible=False):
        super().__init__(kernel, indices, y, noise, radius, upper_noise)
        self.F = _factor(self.gram)
        self.A = np.vstack((self.F[self.upper], -self.F))
        self.b = np.r_[(self.y+self.upper_noise)[self.upper], self.noise-self.y]
        if known_theta is not None:
            theta = np.asarray(known_theta)
            if not (theta.shape == (len(self.idx),) and np.linalg.norm(theta) <= radius+1e-8
                    and np.max(self.A@theta-self.b, initial=0.) <= 1e-8):
                raise ValueError("Invalid RKHS ball or slab witness")
            self.theta, self.feasible = theta, True
        else:
            # Acquisition can still request the stacked margin design after
            # the joint ball is known empty. Only an explicit theta read
            # then needs to distinguish incompatible slabs from a tight ball.
            self.feasible = (not _joint_infeasible and self.theta is not None
                             and np.linalg.norm(self.theta) <= radius+1e-8)
        self.cache = {}
        if not defer_projection:
            _ = self.projection
        self.gaps = {}

    @cached_property
    def theta(self):
        return self._minimum()

    @cached_property
    def projection(self):
        # Most hierarchical envelopes only screen feasibility and linear bounds.
        # Solve the same full system on the first exact representer request.
        return np.linalg.lstsq(self.F, self.k, rcond=None)[0]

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


def validate_relaxation(enabled, radius, nugget, inflate_alpha, radius_cap):
    if (type(enabled) is not bool or not finite(radius, nonnegative=True)
            or not finite(nugget) or not 0 <= nugget < .25
            or not finite(inflate_alpha) or inflate_alpha < 1
            or not finite(radius_cap) or radius_cap < radius):
        raise ValueError("Invalid hierarchical relaxation settings")


class RkhsSocpUncertaintySet:
    """Public macro prior plus bounded residuals. 'margin' also models the scalar maximum."""

    def __init__(self, task, macro, observations=None, *, radius=2., cost_radius=2., enable_signed_low_rank=True,
                 match_low_rank_diagonal=True, solver_mode: Literal["socp", "linear"]="socp",
                 hierarchical_relaxation: bool = False, nugget: float = 0.,
                 inflate_alpha: float = 1.15, radius_cap: float = 4.):
        validate_relaxation(hierarchical_relaxation, radius, nugget, inflate_alpha, radius_cap)
        self.hierarchical_relaxation = hierarchical_relaxation
        self.nugget, self.inflate_alpha, self.radius_cap = nugget, inflate_alpha, radius_cap
        if solver_mode not in ("linear", "socp") or any(not np.isfinite(r) or r < 0 for r in (radius, cost_radius)):
            raise ValueError("Invalid recovery settings")
        self.cost_radius = cost_radius
        self.task, self.radius = task, radius
        self.macro = {w.world_id: macro[w.world_id] for w in task.pool}
        self.solver_mode, self.signed = solver_mode, enable_signed_low_rank
        self.match_low_rank_diagonal = bool(match_low_rank_diagonal)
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
        matrix = costs.reshape(len(task.pool), -1)
        self.arm_cost_scale = {}
        self.arm_delta_scale = {}
        for k, a in enumerate(task.actions):
            floor = max(1., task.hurdles[a])
            self.arm_cost_scale[a] = max(floor, float(np.median(abs(matrix[:, k]))))
            self.arm_delta_scale[a] = max(floor, float(np.median(abs(matrix[:, k]-matrix[:, 0]))))
        self.cost_units = np.array([self.arm_cost_scale[a] for a in arms])
        self.delta_units = np.array([self.arm_delta_scale[a] for a in arms])
        self.prior = {"margin": compress(m), "J": compress_cost(costs/self.cost_units),
                      "delta": compress_cost((costs-costs[base])/self.delta_units),
                      "effect": np.array([1. if p.effective else -1. for p in preds])}
        self.util = util = np.clip((m+.25)/.35, 0, 1)
        self.noise = {"J": .02+.06*util, "delta": self._pair_noise(util, util[base]),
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
            self.kernels[g] = signed_kernel(
                x, phi, arms, self.signed, match_diagonal=self.match_low_rank_diagonal
            )
        self.kernels["effect"] = self.kernels["margin"]
        # Independent world kernels. The block matrix is used only for
        # vectorized linear acquisition, never for a shared norm constraint.
        same = np.equal.outer(arms, arms)
        self.kernels["J"] = self.kernels["margin"]*same
        if hierarchical_relaxation:
            # Effect and cost retain their original kernels and scales.
            for g in ("margin", *self.public, "other"):
                self.prior[g] = np.minimum(self.prior[g], .35)
                if nugget:
                    self.kernels[g] = (1-nugget)*self.kernels[g] + nugget*np.eye(len(arms))
            self.prior["other"] = np.full(len(arms), -.5)
            self.noise["other"] = .05 + .015*.5*(arms != BASELINE)
        # Nearby worlds borrow strength only when the public normalized
        # change is similar as well. Each arm has its own unit and ball.
        z = np.column_stack((x/np.sqrt(x.shape[1]), .5*self.prior["delta"]))
        r = np.sqrt(3)*cdist(z, z)
        self.kernels["delta"] = same*(1+r)*np.exp(-r)
        self._condition(dict(observations or {}))

    @staticmethod
    def _pair_noise(left, right):
        return np.minimum(.025, .015+.04*np.maximum(left, right))

    def _condition(self, observations):
        self.observations = observations
        self.models = {}
        self._joint_infeasible = frozenset()
        self._safety_models = {}
        self.pairs = {}
        self.linear_diffs = {}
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
                values["J"] = compress_cost(y.J/self.cost_units[i])
            base = self.observations.get((w, BASELINE, s))
            if a != BASELINE and y.safe and base and base.safe:
                values["delta"] = compress_cost((y.J-base.J)/self.delta_units[i])
            for g, v in values.items():
                self.samples.setdefault(g, []).append((i, v-self.prior[g][i], g in censored))

    def channel_radius(self, g):
        return self.cost_radius if g in ("J", "delta") else self.radius

    def _inflate(self, env):
        """Enlarge only the ball, retaining every slab and its verified witness."""
        if env.feasible or env.theta is None:
            return env
        radius = max(env.B, self.inflate_alpha * float(np.linalg.norm(env.theta)))
        return Envelope(env.K, env.idx, env.y, env.noise, radius, env.upper_noise,
                        known_theta=env.theta, defer_projection=True)

    def _stack_cost_radii(self, g, design):
        # Acquisition uses the stacked widths for focus and B for fantasy
        # widths. Only inflated blocks change; there is no joint cost ball.
        for a in {self.cells[i][1] for i in design.idx}:
            arm = self.model(g, a)
            if arm.B > self.cost_radius:
                if np.isscalar(design.B):
                    design.B = np.full(len(self.cells), self.cost_radius, dtype=float)
                mask = self.arms == a
                design.B[mask] = arm.B
                design.mean[mask], design.width[mask] = arm.mean[mask], arm.width[mask]

    def model(self, g, action=None):
        key = g, action
        if key not in self.models:
            data = self.samples.get(g, ())
            if action is not None:
                data = [r for r in data if self.cells[r[0]][1] == action]
            idx = [i for i, _, _ in data]
            noise = self.noise[g][idx]
            upper = np.where([c for _, _, c in data], np.inf, noise)
            args = self.kernels[g], idx, [v for _, v, _ in data], noise, self.channel_radius(g), upper
            if action is None and g in ("J", "delta"):
                env = _LinearRecovery(*args)
                if self.hierarchical_relaxation:
                    self._stack_cost_radii(g, env)
            else:
                env = Envelope(*args, defer_projection=self.hierarchical_relaxation,
                               _joint_infeasible=action is None and g in self._joint_infeasible)
                if self.hierarchical_relaxation and g in ("J", "delta"):
                    env = self._inflate(env)
                elif self.hierarchical_relaxation and action is None and g != "effect" and not env.feasible:
                    self._joint_infeasible |= {g}
            self.models[key] = env
        return self.models[key]

    def _joint_safety(self, g):
        if g in self._joint_infeasible:
            return None
        joint = self.model(g)
        return joint if not self.hierarchical_relaxation or joint.feasible else None

    def safety_model(self, g, action) -> tuple[Envelope, int, float]:
        """Restrict the RKHS to an arm before relaxing its norm, never its slabs."""
        key = g, action
        if key not in self._safety_models:
            env, tier = self._joint_safety(g), 0
            if env is None:
                env, tier = self.model(g, action), 1
                if not env.feasible:
                    env, tier = self._inflate(env), 2
            self._safety_models[key] = env, tier, env.B
        return self._safety_models[key]

    def safety_linear_arrays(self, g) -> tuple[np.ndarray, np.ndarray]:
        joint = self._joint_safety(g)
        if joint is not None:
            return joint.mean, joint.width
        mean, width = np.empty(len(self.cells)), np.empty(len(self.cells))
        for a in self.task.actions:
            env = self.safety_model(g, a)[0]
            mask = self.arms == a
            mean[mask], width[mask] = env.mean[mask], env.width[mask]
        return mean, width

    def relaxation_summary(self, active_actions=None):
        actions = self.task.actions if active_actions is None else tuple(active_actions)
        tiers, maximum = {}, self.radius
        for g in self.samples:
            if g in ("effect", "J", "delta"):
                continue
            tiers[g] = {}
            for a in actions:
                _, tiers[g][a], radius = self.safety_model(g, a)
                maximum = max(maximum, radius)
        return tiers, maximum

    @property
    def violating_groups(self):
        bad = [g for g in self.samples if g not in ("effect", "J", "delta")
               and any(not self.safety_model(g, a)[0].feasible for a in self.task.actions)]
        if any(y.margin < self.floor[self.index[w, a]]-1e-9
               for (w, a, _), y in self.observations.items()):
            bad.append("conservation")
        return tuple(bad)

    @property
    def feasible(self):
        return not self.violating_groups

    @property
    def assumption_provenance(self):
        tiers, maximum = self.relaxation_summary()
        costs = {f"{g}:{a}": self.model(g, a) for g in ("J", "delta") for a in self.task.actions}
        for a, b in combinations(sorted(self.task.actions[1:]), 2):
            pair = self._pair(a, b)
            if pair:
                costs[f"pair:{a}:{b}"] = pair[0]
        bad = tuple(name for name, env in costs.items() if not env.feasible)
        extra = {}
        if self.hierarchical_relaxation:
            extra["cost_relaxation_radii"] = {name: env.B for name, env in costs.items()
                                               if env.B > self.cost_radius}
        return dict(radius=self.radius, cost_radius=self.cost_radius, cost_knee=2., solver_mode=self.solver_mode, signed=self.signed,
                    hierarchical_relaxation=self.hierarchical_relaxation, nugget=self.nugget,
                    inflate_alpha=self.inflate_alpha, radius_cap=self.radius_cap,
                    relaxation_tiers=tiers, active_max_radius=maximum,
                    match_low_rank_diagonal=self.match_low_rank_diagonal,
                    violating_groups=self.violating_groups, channels=tuple(self.samples),
                    arm_cost_scale=self.arm_cost_scale, arm_delta_scale=self.arm_delta_scale,
                    cost_violating_channels=bad, delta_noise=(.015, .04, .025),
                    compression=.15, post_jam_lower_cap=.35, cost_noise=(.02, .06),
                    disturbance=(.035, .09, .015), **extra)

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
            # Adding slabs cannot restore an empty joint ball. Its arm-wise
            # replacements depend only on observations for the corresponding arm.
            changed = {a for _, a, _ in new}
            out._safety_models = {key: value for key, value in self._safety_models.items()
                                  if key[0] in self._joint_infeasible and key[1] not in changed}
            out.models = {key: value for key, value in self.models.items()
                          if key[1] is not None and key[1] not in changed}
            out.pairs = {}
            out.linear_diffs = {}
            out.samples = {g: list(rows) for g, rows in self.samples.items()}
            out._append(new)
        return out

    def counterexamples(self, action):
        return frozenset(w for (w, a, _), y in self.observations.items() if a == action and not y.safe)

    def kernel_power(self, group, world_id, action):
        return self._cell_model(group, action).power(self.index[world_id, action])

    def _cell_model(self, g, action):
        if g in ("J", "delta", "effect"):
            return self.model(g, None if g == "effect" else action)
        return self.safety_model(g, action)[0]

    def interval(self, g, j, exact=True):
        e = self._cell_model(g, self.cells[j][1])
        if not e.feasible:
            if g in ("J", "delta", "effect"):
                return -np.inf, np.inf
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
        cost = np.maximum(0., physical_cost(self.interval("J", j, exact))*self.cost_units[j])
        delta = (0., 0.) if action == BASELINE else physical_cost(self.interval("delta", j, exact))*self.delta_units[j]
        return Bounds((float(lo), float(hi)), tuple(map(float, cost)), tuple(map(float, delta)),
                      tuple(map(float, self.interval("effect", j, exact))))

    def _pair(self, a, b):
        if (a, b) in self.pairs:
            return self.pairs[a, b]
        rows = [(self.index[w, a]//len(self.task.actions), y.J-z.J)
                for (w, arm, seed), y in self.observations.items()
                if arm == a and y.safe and (z := self.observations.get((w, b, seed))) and z.safe]
        if not rows:
            self.pairs[a, b] = None
            return None
        diff = np.array([r[a].J-r[b].J for r in self.macro.values()])
        scale = max(1., np.median(abs(diff)), .1*min(self.arm_delta_scale[a], self.arm_delta_scale[b]))
        prior = compress_cost(diff/scale)
        left, right = (np.flatnonzero(self.arms == arm) for arm in (a, b))
        noise = self._pair_noise(self.util[left], self.util[right])
        K = self.kernels["J"]
        kernel = .5*(K[np.ix_(left, left)]+K[np.ix_(right, right)])
        idx, values = map(np.asarray, zip(*rows))
        e = Envelope(kernel, idx, compress_cost(values/scale)-prior[idx], noise[idx], self.cost_radius,
                     defer_projection=self.hierarchical_relaxation)
        if self.hierarchical_relaxation:
            e = self._inflate(e)
        self.pairs[a, b] = e, prior, noise, scale
        return self.pairs[a, b]

    def _difference(self, a, b, world=None):
        """Use independent endpoints in physical units, plus any direct CRN slab."""
        def endpoint(g, arm, sign):
            if g == "delta" and arm == BASELINE:
                return 0.
            e = self.model(g, arm)
            if not e.feasible:
                return np.inf
            units = self.arm_delta_scale if g == "delta" else self.arm_cost_scale
            if world is None:
                mask = self.arms == arm
                upper = sign*(self.prior[g][mask]+e.mean[mask])+e.width[mask]+self.noise[g][mask]
            else:
                i = self.index[world, arm]
                upper = sign*self.prior[g][i]+e.support(i, sign)+self.noise[g][i]
            return physical_cost(upper)*units[arm]

        best = np.minimum(endpoint("J", a, 1)+endpoint("J", b, -1),
                          endpoint("delta", a, 1)+endpoint("delta", b, -1))
        if BASELINE not in (a, b):
            pair = self._pair(*sorted((a, b)))
            if pair and pair[0].feasible:
                e, prior, noise, scale = pair
                sign = 1 if a < b else -1
                if world is None:
                    upper = sign*(prior+e.mean)+e.width+noise
                else:
                    k = self.index[world, a]//len(self.task.actions)
                    upper = sign*prior[k]+e.support(k, sign)+noise[k]
                best = np.minimum(best, physical_cost(upper)*scale)
        return best

    def linear_cost_diff(self, a, b):
        """Vectorized outer bounds for screening the worst world."""
        if (a, b) not in self.linear_diffs:
            value = self._difference(a, b) if a != b else 0.
            self.linear_diffs[a, b] = np.broadcast_to(value, (len(self.macro),))
        return self.linear_diffs[a, b]

    def paired_cost_diff_upper(self, world_id, a, b):
        if a == b:
            return 0.
        if self.solver_mode == "linear":
            k = self.index[world_id, a]//len(self.task.actions)
            return float(self.linear_cost_diff(a, b)[k])
        return float(self._difference(a, b, world_id))
