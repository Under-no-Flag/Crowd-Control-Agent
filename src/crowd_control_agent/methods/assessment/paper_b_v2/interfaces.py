"""Scene-independent contracts for finite-pool search and frozen field policies."""
from __future__ import annotations

from collections.abc import Mapping, Sequence
from dataclasses import dataclass, field, fields
from itertools import combinations
from math import ceil
from typing import Literal, Protocol, runtime_checkable

from .contracts import BASELINE, BranchOutcome, WorldID, _freeze, finite
from .query_ledger import QueryKey, QueryRecord

REASONS = ("margin", "effectiveness", "hurdle", "baseline_rescue_uncertain", "observability", "confirmation")
Interval = tuple[float, float]
Rectangle = Mapping[str, Interval]


def _snapshot(obj):
    for f in fields(obj):
        object.__setattr__(obj, f.name, _freeze(getattr(obj, f.name)))


def _interval(bounds):
    lo, hi = (bounds["lower"], bounds["upper"]) if isinstance(bounds, Mapping) else bounds
    if not finite(lo) or not finite(hi) or lo > hi:
        raise ValueError("Invalid closed interval")
    return lo, hi


def feature_hints(adapter, task):
    hints = getattr(adapter, "verifiable_feature_hints", None)
    declared = hints or getattr(adapter, "verifiable_features", ())
    return declared(task) if callable(declared) else declared


@dataclass(frozen=True)
class ObservationModel:
    verifiable_features: tuple[str, ...]
    half_widths: Mapping[str, float] = field(default_factory=dict)
    boxes: Mapping[WorldID, Rectangle] = field(default_factory=dict)

    def __post_init__(self):
        object.__setattr__(self, "verifiable_features", tuple(self.verifiable_features))
        _snapshot(self)
        if (not set(self.half_widths) <= set(self.verifiable_features)
                or any(not finite(v, nonnegative=True) for v in self.half_widths.values())):
            raise ValueError("Invalid sensor half-width")
        for box in self.boxes.values():
            if not set(box) <= set(self.verifiable_features):
                raise ValueError("Unknown sensor")
            for bounds in box.values():
                _interval(bounds)

    def interval(self, world, name):
        if name not in self.verifiable_features:
            raise ValueError(f"Unverifiable feature {name}")
        box = self.boxes.get(world.world_id, {})
        if name in box:
            return _interval(box[name])
        x, e = world.features[name], self.half_widths.get(name, 0.)
        return x - e, x + e

    def _triggers(self, pool, rect, guaranteed):
        if not 1 <= len(rect) <= 2:
            raise ValueError("Require one or two sensors")
        def match(x, y):
            l, h = x
            a, b = _interval(y)
            return a <= l and h <= b if guaranteed else a <= h and l <= b
        return frozenset(w.world_id for w in pool if all(
            match(self.interval(w, k), v) for k, v in rect.items()))

    def possible_triggers(self, pool, rect):
        return self._triggers(pool, rect, False)

    def guaranteed_triggers(self, pool, rect):
        return self._triggers(pool, rect, True)


def solve_observable_rectangle(pool, eligible_ids, verifiable_features, tau_cond, obs_model=None, margins=None):
    """Return closed bounds or None. Larger margins denote more eligibility slack.

    Any feasible box can shrink to the hull of its guaranteed sensor boxes
    without losing guaranteed worlds or adding possible ones. Enumerate those
    endpoint ranks with bit masks, breaking width ties in normalized units.
    """
    names = tuple(dict.fromkeys(verifiable_features))
    model = obs_model or ObservationModel(names)
    ids = tuple(w.world_id for w in pool)
    eligible = set(eligible_ids)
    if not eligible <= set(ids) or not 0 <= tau_cond <= 1:
        raise ValueError("Invalid eligible set or coverage")
    minimum = max(1, ceil(tau_cond * len(ids)))
    if len(eligible) < minimum:
        return None
    forbidden = sum(1 << i for i, w in enumerate(ids) if w not in eligible)
    slack = sorted(((margins[w], 1 << i) for i, w in enumerate(ids) if w in eligible)) if margins else ()
    best, result = (minimum - 1,), None

    def consider(mask, width, *axes):
        nonlocal best, result
        n = mask.bit_count()
        if n < minimum or n < best[0]:
            return
        weakest = next((v for v, bit in slack if mask & bit), 0.)
        score = n, weakest, -len(axes), width
        if score > best:
            best, result = score, dict(axes)

    candidates = {}
    for name in names:
        intervals = [model.interval(w, name) for w in pool]
        span = max(h for l, h in intervals) - min(l for l, h in intervals)
        left = sorted({l for w, (l, h) in zip(ids, intervals) if w in eligible})
        right = sorted({h for w, (l, h) in zip(ids, intervals) if w in eligible})
        options = candidates[name] = []
        for lo in left:
            for hi in right:
                if lo > hi:
                    continue
                g = p = 0
                for i, (l, h) in enumerate(intervals):
                    if lo <= l and h <= hi:
                        g |= 1 << i
                    if lo <= h and l <= hi:
                        p |= 1 << i
                if g.bit_count() < minimum:
                    continue
                width = (hi-lo)/(span or 1.)
                axis = name, (lo, hi)
                if not p & forbidden:
                    consider(g, width, axis)
                options.append((g, p & forbidden, width, axis))
        options.sort(key=lambda x: -x[0].bit_count())
    for a, b in combinations(names, 2):
        for g, bad, width, axis in candidates[a]:
            if g.bit_count() < best[0]:
                break
            for other, blocked, size, second in candidates[b]:
                if other.bit_count() < best[0]:
                    break
                if not bad & blocked:
                    consider(g & other, width + size, axis, second)
    return _freeze(result)


@dataclass(frozen=True)
class FacilityEvidence:
    groups: Mapping[str, str] = field(default_factory=dict)
    catch_all: str = "other"

    def __post_init__(self):
        _snapshot(self)

    def maxima(self, margins):
        result = {}
        for key, margin in margins.items():
            group = self.groups.get(key, self.catch_all)
            result[group] = max(result.get(group, margin), margin)
        return result


@dataclass(frozen=True)
class Bounds:
    safety: Interval
    cost: Interval
    delta: Interval
    effect: Interval


@runtime_checkable
class UncertaintySet(Protocol):
    @property
    def feasible(self) -> bool: ...
    @property
    def assumption_provenance(self) -> Mapping: ...
    def bounds(self, world_id: WorldID, action: str) -> Bounds: ...
    def hypothetical_update(self, observations: Mapping[QueryKey, BranchOutcome]) -> UncertaintySet: ...
    def counterexamples(self, action: str) -> frozenset[WorldID]: ...


@dataclass(frozen=True)
class CertificateState:
    status: Mapping[str, Literal["U", "C", "D"]]
    failures: Mapping[str, frozenset[WorldID]]
    coverage: Mapping[str, float]
    unresolved: frozenset[tuple[WorldID, str, str]]

    def __post_init__(self):
        _snapshot(self)
        if any(s not in ("U", "C", "D") for s in self.status.values()):
            raise ValueError("Unknown certificate state")


@dataclass(frozen=True)
class ObservablePolicy:
    action: str
    rect: Rectangle | None = None
    fallback: ObservablePolicy | None = None

    def __post_init__(self):
        if self.rect is not None:
            if not 1 <= len(self.rect) <= 2:
                raise ValueError("Require one or two sensors")
            object.__setattr__(self, "rect", _freeze({k: _interval(v) for k, v in self.rect.items()}))

    def decide(self, world):
        if self.rect is None or all(l <= world.features[k] <= h for k, (l, h) in self.rect.items()):
            return self.action
        return BASELINE

    def trigger_sets(self, pool, obs_model):
        if self.rect is None:
            ids = frozenset(w.world_id for w in pool)
            return ids, ids
        return obs_model.guaranteed_triggers(pool, self.rect), obs_model.possible_triggers(pool, self.rect)


@runtime_checkable
class PricedLedger(Protocol):
    @property
    def call_log(self) -> tuple[QueryRecord, ...]: ...
    @property
    def queries_used(self) -> int: ...
    @property
    def remaining(self) -> int: ...
    @property
    def first_counterexample(self) -> int | None: ...
    @property
    def budget(self) -> int: ...
    def can_afford(self, keys, *, ceiling=None) -> bool: ...
    def query(self, world_id: WorldID, action: str, seed: int) -> BranchOutcome: ...


@dataclass(frozen=True)
class QueryBlock:
    keys: tuple[QueryKey, ...] = ()

    def __post_init__(self):
        object.__setattr__(self, "keys", tuple(dict.fromkeys(self.keys)))

    def cost(self, ledger: PricedLedger):
        return len(set(self.keys).difference(r.key for r in ledger.call_log))


@runtime_checkable
class AcquisitionStrategy(Protocol):
    def select(self, state: CertificateState, uncertainty: UncertaintySet,
               candidates: Sequence[QueryBlock]) -> QueryBlock | None: ...


@dataclass(frozen=True)
class ConfirmationPlan:
    d1: ObservablePolicy | None
    d2: ObservablePolicy | None
    q1: QueryBlock
    q2: QueryBlock = QueryBlock()

    @property
    def union(self):
        return QueryBlock(self.q1.keys + self.q2.keys)

    def cost(self, ledger: PricedLedger):
        return self.union.cost(ledger)


@runtime_checkable
class ExecutedPolicyEvaluator(Protocol):
    def evaluate(self, history, eval_order_idx, fold_label, result=None, replay_audit=None) -> dict: ...
    def summarize(self, rows: Sequence[Mapping]) -> dict: ...
