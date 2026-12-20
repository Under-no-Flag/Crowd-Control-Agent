"""Finite-pool diagnostic channels. V3 archives and v3 solver code are unchanged."""

from dataclasses import dataclass

import numpy as np

from ....evaluation.open_scene_metrics_v3 import Pair, Outcome
from .contracts import BASELINE
from .adapters.itaewon import LINKS
from .rkhs_socp import (
    RkhsSocpUncertaintySet,
    compress,
    compress_cost,
    physical_cost,
    facility_alignment,
    grouped,
)


def split_margin(y, soft, *, macro=False):
    # A macro flow link in Itaewon has no metric suffix. Native keys always have one.
    sides = [[], []]
    for k, v in y.facility_margins.items():
        is_soft = k.split("::")[-1] in soft or (macro and k in LINKS)
        sides[int(is_soft)].append(v)
    if not all(sides):
        raise ValueError("Both physical channels required")
    return tuple(map(max, sides))


def outcome(y):
    events = {}
    gaps = set()
    seen = set()
    for row in y.facility_summaries:
        k = row["facility"] + "::" + row["metric"]
        if k in seen or row["threshold"] <= 0:
            raise ValueError("Bad monitor")
        seen.add(k)
        if not row["grid_complete"]:
            gaps.add(k)
        if not row["exceedance"]:
            continue
        t = row["threshold"]
        below = row.get("below", row["metric"] == "low_speed_m_s")
        if type(below) is not bool:
            raise ValueError("Bad monitor direction")
        e = max(0.0, (t - row["value"] if below else row["value"] - t) / t)
        a, b = row["max_continuous_s"], row["cumulative_s"]
        if a is None or b is None:
            # Retain the event as a veto. The missing tag prevents approval of C2.
            gaps.add(k)
            events[k] = (e, float("-inf"), float("-inf"))
        elif not 0 < a <= b:
            raise ValueError("Incomplete event timing")
        else:
            events[k] = (e, a, b)
    if bool(events) == y.safe or not seen:
        raise ValueError("Event flag conflicts with margin")
    return Outcome(y.J, y.effective, events, frozenset(gaps))


def combine(arms):
    data = [outcome(y) for y in arms]
    if not data:
        raise ValueError("No paired evidence")
    events = {}
    for row in data:
        for k, v in row.events.items():
            events[k] = tuple(map(max, events.get(k, v), v))
    return Outcome(
        sum(x.cost for x in data) / len(data),
        all(x.effective for x in data),
        events,
        frozenset().union(*(x.missing for x in data)),
    )


def compare(task, a, baselines, actions, soft):
    if len(baselines) != len(actions):
        raise ValueError("Unpaired orders")
    b, y = combine(baselines), combine(actions)
    registered = {k for k in y.events if k.split("::")[-1] in soft}
    return Pair.compare(b, y, task.hurdles[a], registered, task.epsilon_loss)


@dataclass(frozen=True)
class View:
    # All vectors are cell-aligned. Signs of delta and margin match v3 internally.
    h: np.ndarray
    s: np.ndarray
    effect: np.ndarray
    j: np.ndarray
    saving: np.ndarray
    hw: np.ndarray
    sw: np.ndarray
    dw: np.ndarray
    invalid: np.ndarray


class LayeredModel(RkhsSocpUncertaintySet):
    """H/S residuals share the public v3 margin kernel; use separate slabs and tiers."""

    def __init__(self, task, macro, *, soft, all_cost=True, uncap=True, **options):
        self.soft = tuple(soft)
        self.all_cost = all_cost
        self.uncap = uncap
        super().__init__(task, macro, hierarchical_relaxation=True, **options)
        priors = np.asarray([split_margin(macro[w][a], soft, macro=True) for w, a in self.cells]).T
        for g, raw in zip(("H", "S"), priors):
            self.prior[g] = compress(raw)
            if g == "H" or not uncap:
                self.prior[g] = np.minimum(self.prior[g], 0.35)
            self.noise[g] = self.noise["margin"]
            self.kernels[g] = self.kernels["margin"]

    def _append(self, observations):
        super()._append(observations)
        for (w, a, seed), y in observations.items():
            j = self.index[w, a]
            for g, x in zip(("H", "S"), split_margin(y, self.soft, macro=True)):
                v = float(compress(x))
                if g == "H" or not self.uncap:
                    v = min(v, 0.35)
                censored = (x > 0) if (g == "H" or not self.uncap) else False
                self.samples.setdefault(g, []).append((j, v - self.prior[g][j], censored))
            if not self.all_cost:
                continue
            base = self.observations.get((w, BASELINE, seed))
            if not y.safe:
                v = compress_cost(y.J / self.cost_units[j])
                self.samples.setdefault("J", []).append((j, v - self.prior["J"][j], False))
            if a != BASELINE and base and not (y.safe and base.safe):
                d = compress_cost((y.J - base.J) / self.delta_units[j])
                self.samples.setdefault("delta", []).append((j, d - self.prior["delta"][j], False))

    def view(self):
        invalid = np.zeros(len(self.cells), bool)

        def side(groups):
            centers, tops = [], []
            for g in groups:
                mean, width = self.safety_linear_arrays(g)
                for a in self.task.actions:
                    env, _, radius = self.safety_model(g, a)
                    if not env.feasible or radius > self.radius_cap:
                        invalid[:] |= self.arms == a
                centers.append(self.prior[g] + mean)
                tops.append(centers[-1] + width + self.noise[g])
            if not centers:
                # All monitors have already been included in the other side.
                return np.full(len(self.cells), -1.0), np.zeros(len(self.cells))
            return np.max(centers, axis=0), np.max(tops, axis=0) - np.max(centers, axis=0)

        h, hw = side(self.readout("H"))
        s, sw = side(self.readout("S"))
        e = self.model("effect")
        j, d = self.model("J"), self.model("delta")
        cost = np.maximum(0, physical_cost(self.prior["J"] + j.mean) * self.cost_units)
        saving = -physical_cost(self.prior["delta"] + d.mean) * self.delta_units
        for a in self.task.actions:
            if not self.model("delta", a).feasible or not self.model("J", a).feasible:
                invalid |= self.arms == a
        return View(
            h, s, self.prior["effect"] + e.mean, cost, saving, hw, sw, d.width + self.noise["delta"], invalid
        )

    def readout(self, channel):
        return (channel,)

    def required(self, i, y):
        """Minimum pointwise radius before seeing any search query, in the compressed space."""
        result = []
        for g, v in zip(("H", "S"), split_margin(y, self.soft)):
            z = float(compress(v))
            if g == "H" or not self.uncap:
                z = min(z, 0.35)
            r = abs(z - self.prior[g][i]) - self.noise[g][i]
            result.append(max(0, r) / np.sqrt(self.kernels[g][i, i]))
        return max(result)


class OriginalReadout(LayeredModel):
    """Keep v3's original groups and slabs for fixed-ledger attribution.

    Mixed groups cannot be separated from v3 bounds. Read the whole group
    conservatively as hard. Only purely soft groups may change in A2b.
    """

    def __init__(self, task, macro, *, sample, **options):
        super().__init__(task, macro, **options)
        native = tuple(sample.facility_margins)
        align = facility_alignment(self.public, native)
        sides = {}
        for key in native:
            name = align.groups.get(key, align.catch_all)
            sides.setdefault(name, set()).add(key.split("::")[-1] in self.soft)
        self.pure_soft = {g for g, tags in sides.items() if tags == {True}}
        if self.uncap:
            for g in self.pure_soft.intersection(self.public):
                self.prior[g] = compress(
                    np.array([macro[w][a].facility_margins.get(g, macro[w][a].margin) for w, a in self.cells])
                )

    def _append(self, observations):
        super()._append(observations)
        for g in ("H", "S"):
            self.samples.pop(g, None)
        if self.uncap and observations:
            for g in self.pure_soft:
                values = []
                for (w, a, _), y in self.observations.items():
                    i = self.index[w, a]
                    v = grouped(self.public, y).get(g)
                    if v is not None:
                        values.append((i, float(compress(v)) - self.prior[g][i], v > 0))
                self.samples[g] = values

    def readout(self, channel):
        return tuple(g for g in self.safety_groups if (g in self.pure_soft) == (channel == "S"))

    def interval(self, g, j, exact=True):
        if g not in ("H", "S"):
            return super().interval(g, j, exact)
        bounds = [super(OriginalReadout, self).interval(k, j, exact) for k in self.readout(g)]
        return tuple(map(max, zip(*bounds))) if bounds else (-1.0, -1.0)
