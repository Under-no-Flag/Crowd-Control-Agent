"""Public inputs and shared decision rules (Paper B equations 3.12–3.13)."""

from collections.abc import Iterable, Mapping
from dataclasses import dataclass, field
from math import isfinite
from numbers import Real
from types import MappingProxyType
from typing import Protocol, runtime_checkable


BASELINE = "u0"
REGIMES = ("0", "I", "II", "III", "IV-a", "IV-b")
WorldID = str | int


def finite(value, *, nonnegative=False):
    return (isinstance(value, Real) and not isinstance(value, bool)
            and isfinite(value) and (not nonnegative or value >= 0))


def _name(value):
    return isinstance(value, str) and bool(value.strip())


def _freeze(value):
    """Copy mutable containers so a frozen contract cannot be changed by its caller."""
    if isinstance(value, Mapping):
        return MappingProxyType({k: _freeze(v) for k, v in value.items()})
    if isinstance(value, (list, tuple)):
        return tuple(_freeze(v) for v in value)
    if isinstance(value, (set, frozenset)):
        return frozenset(_freeze(v) for v in value)
    return value


def validate_menu(actions, hurdles):
    actions = tuple(actions)
    if (not actions or actions[0] != BASELINE or any(not _name(a) for a in actions)
            or len(set(actions)) != len(actions) or set(actions) != set(hurdles)
            or any(not finite(h, nonnegative=True) for h in hurdles.values())
            or hurdles[BASELINE] != 0):
        raise ValueError("Require unique actions starting with u0 and nonnegative hurdles with u0 = 0")
    return actions


@dataclass(frozen=True, slots=True)
class WorldState:
    world_id: WorldID
    features: Mapping[str, float]
    feature_vector: tuple[float, ...]
    distance: float
    support: str | None = None

    def __post_init__(self):
        vector = tuple(self.feature_vector)
        features = dict(self.features)
        if not (_name(self.world_id) or type(self.world_id) is int and self.world_id >= 0):
            raise ValueError("Invalid world ID")
        if (not features or any(not _name(k) for k in features)
                or not all(finite(v) for v in (*features.values(), *vector))
                or vector != tuple(features.values()) or not finite(self.distance, nonnegative=True)
                or self.support is not None and not _name(self.support)):
            raise ValueError("Invalid ordered feature vector, support or Mahalanobis distance")
        object.__setattr__(self, "features", _freeze(features))
        object.__setattr__(self, "feature_vector", vector)


def map_centre(pool: Iterable[WorldState]) -> WorldState:
    """Select the smallest Mahalanobis distance, breaking ties by registered pool order."""
    return min(pool, key=lambda world: world.distance)


@dataclass(frozen=True, slots=True)
class ObservationPacket:
    issue_s: float
    readings: tuple[Mapping, ...]
    feature_names: tuple[str, ...]
    feature_bounds: Mapping[str, tuple[float, float]]

    def __post_init__(self):
        names = tuple(self.feature_names)
        if (not finite(self.issue_s) or not names or any(not _name(k) for k in names)
                or len(set(names)) != len(names) or set(names) != set(self.feature_bounds)):
            raise ValueError("Invalid issue time or feature names/bounds")
        bounds = {name: tuple(self.feature_bounds[name]) for name in names}
        if any(len(pair) != 2 or not all(finite(x) for x in pair) or pair[0] >= pair[1]
               for pair in bounds.values()):
            raise ValueError("Each physical feature needs a finite nondegenerate interval")
        visible, seen = [], set()
        for row in self.readings:
            observed, available = row.get("observed_at"), row.get("available_at")
            if not finite(observed) or not finite(available) or observed > available:
                raise ValueError("Require observed_at <= available_at for every reading")
            if available > self.issue_s:
                continue
            channel = row.get("channel", row.get("camera"))
            if not _name(channel) or (channel, observed) in seen:
                raise ValueError("Missing or duplicate released observation channel/time")
            values = (v for k, v in row.items() if k not in
                      ("channel", "camera", "observed_at", "available_at"))
            if any(v is not None and not finite(v) for v in values):
                raise ValueError("Released observation payload must be numeric or missing")
            seen.add((channel, observed))
            visible.append(_freeze(row))
        object.__setattr__(self, "readings", tuple(visible))
        object.__setattr__(self, "feature_names", names)
        object.__setattr__(self, "feature_bounds", _freeze(bounds))


@dataclass(frozen=True, slots=True)
class BranchOutcome:
    margin: float
    J: float
    effective: bool
    facility_margins: Mapping[str, float] = field(default_factory=dict)
    facility_summaries: tuple[Mapping, ...] | None = None
    # Optional one-sided physical proof supplied by predict_macro. An
    # estimated margin (including its facility values) is NOT such a proof.
    conservation_margin_lower_bound: float | None = None

    def __post_init__(self):
        if (not finite(self.margin) or not finite(self.J, nonnegative=True)
                or type(self.effective) is not bool
                or (self.conservation_margin_lower_bound is not None
                    and not finite(self.conservation_margin_lower_bound))
                or any(not _name(k) or not finite(v) for k, v in self.facility_margins.items())):
            raise ValueError("Require finite margins, nonnegative cost and boolean physical effect")
        if self.facility_summaries is not None:
            records = tuple(self.facility_summaries)
            if any(not isinstance(record, Mapping) for record in records):
                raise ValueError("Facility summaries must be a sequence of records")
            object.__setattr__(self, "facility_summaries", _freeze(records))
        object.__setattr__(self, "facility_margins", _freeze(self.facility_margins))

    @property
    def safe(self):
        return self.margin <= 0


@dataclass(frozen=True, slots=True)
class BenchmarkTask:
    scene_id: str
    history_id: str
    actions: tuple[str, ...]
    hurdles: Mapping[str, float]
    epsilon_loss: float
    tau_cond: float
    observation: ObservationPacket
    pool: tuple[WorldState, ...]
    search_seeds: tuple[int, ...]
    certification_seeds: tuple[int, ...]
    budget: int = 32
    metadata: Mapping = field(default_factory=dict)

    def __post_init__(self):
        actions = validate_menu(self.actions, self.hurdles)
        pool = tuple(self.pool)
        search, cert = tuple(self.search_seeds), tuple(self.certification_seeds)
        if (not _name(self.scene_id) or not _name(self.history_id)
                or not finite(self.epsilon_loss, nonnegative=True)
                or not finite(self.tau_cond) or not 0 < self.tau_cond <= 1
                or type(self.budget) is not int or self.budget < 0
                or not isinstance(self.observation, ObservationPacket)):
            raise ValueError("Invalid task metadata, budget or thresholds")
        if (not pool or any(not isinstance(w, WorldState) for w in pool)
                or len({w.world_id for w in pool}) != len(pool)):
            raise ValueError("Require a nonempty pool with unique world IDs")
        bounds = self.observation.feature_bounds
        for w in pool:
            if (tuple(w.features) != self.observation.feature_names
                    or any(not lo - 1e-9 <= w.features[k] <= hi + 1e-9 for k, (lo, hi) in bounds.items())):
                raise ValueError("World feature order or physical bounds disagree with observation contract")
        if (any(type(s) is not int or s < 0 for s in (*search, *cert))
                or len(set((*search, *cert))) != len(search) + len(cert)):
            raise ValueError("Search and label-certification seeds must be unique and disjoint")
        for key, value in (("actions", actions), ("pool", pool), ("search_seeds", search),
                           ("certification_seeds", cert), ("hurdles", _freeze(self.hurdles)),
                           ("metadata", _freeze(self.metadata))):
            object.__setattr__(self, key, value)

    @property
    def centre(self):
        return map_centre(self.pool)


@dataclass(frozen=True, slots=True)
class MethodDecision:
    method_id: str
    action: str
    regime_estimate: str | None
    certified_baseline: bool
    alert: bool
    conditional_thresholds: Mapping | None = None
    queries_used: int = 0
    first_counterexample: int | None = None
    wall_s: float = 0.0
    diagnostics: Mapping = field(default_factory=dict)
    ranked: bool = True

    def __post_init__(self):
        if (not _name(self.method_id) or not _name(self.action)
                or self.regime_estimate not in (*REGIMES, None)
                or type(self.certified_baseline) is not bool or type(self.alert) is not bool
                or type(self.ranked) is not bool
                or (self.alert or self.certified_baseline) and self.action != BASELINE
                or self.alert and self.certified_baseline):
            raise ValueError("Inconsistent action, baseline certificate or alert")
        if (type(self.queries_used) is not int or self.queries_used < 0
                or not finite(self.wall_s, nonnegative=True)
                or self.first_counterexample is not None
                and (type(self.first_counterexample) is not int
                     or not 1 <= self.first_counterexample <= self.queries_used)):
            raise ValueError("Invalid budget, QFC or wall time")
        if self.conditional_thresholds is not None and not isinstance(self.conditional_thresholds, Mapping):
            raise ValueError("Conditional thresholds must be a mapping or None")
        for key in ("conditional_thresholds", "diagnostics"):
            object.__setattr__(self, key, _freeze(getattr(self, key)))


@runtime_checkable
class SceneAdapter(Protocol):
    """Required adapter surface; task context is an optional extension below."""
    @property
    def scene_id(self) -> str: ...
    @property
    def actions(self) -> tuple[str, ...]: ...
    @property
    def hurdles(self) -> Mapping[str, float]: ...
    @property
    def feature_names(self) -> tuple[str, ...]: ...
    @property
    def feature_bounds(self) -> Mapping[str, tuple[float, float]]: ...
    def predict_macro(self, task: BenchmarkTask, world: WorldState, action: str) -> BranchOutcome:
        """Macro trend, optionally with a proven native-margin lower bound over random orders."""
        ...
    def extract_feedback_signals(self, task: BenchmarkTask) -> dict[str, float]: ...
    def build_verification_rule(self, task: BenchmarkTask, action: str,
                                eligible_world_ids: Iterable[WorldID]) -> dict | None: ...


class ContextualSceneAdapter(SceneAdapter, Protocol):
    @property
    def context_bounds(self) -> Mapping[str, tuple[float, float]]: ...
    def task_context_features(self, task: BenchmarkTask) -> Mapping[str, float]: ...


def scene_context_bounds(adapter: SceneAdapter):
    bounds = getattr(adapter, "context_bounds", {})
    getter = getattr(adapter, "task_context_features", None)
    if (not isinstance(bounds, Mapping) or (bounds and not callable(getter))
            or any(not _name(name) or name in adapter.feature_names
                   or not isinstance(pair, (list, tuple)) or len(pair) != 2
                   or not all(finite(x) for x in pair) or pair[0] >= pair[1]
                   for name, pair in bounds.items())):
        raise ValueError("Invalid scene-wide task context bounds")
    return bounds


def public_task_context(adapter: SceneAdapter, task: BenchmarkTask):
    getter = getattr(adapter, "task_context_features", None)
    values = getter(task) if callable(getter) else {}
    bounds = scene_context_bounds(adapter)
    if (not isinstance(values, Mapping) or set(values) != set(bounds)
            or any(not finite(values[name]) or not lo <= values[name] <= hi
                   for name, (lo, hi) in bounds.items())):
        raise ValueError("Task does not match the registered public context bounds")
    return values


class SceneAdapterRegistry:
    """Register adapters by scene ID, not by benchmark method."""

    def __init__(self, adapters: Iterable[SceneAdapter] = ()):
        self._adapters: dict[str, SceneAdapter] = {}
        for adapter in adapters:
            self.register(adapter)

    def register(self, adapter: SceneAdapter):
        if (not isinstance(adapter, SceneAdapter) or not _name(adapter.scene_id)
                or not all(callable(getattr(adapter, k)) for k in
                           ("predict_macro", "extract_feedback_signals", "build_verification_rule"))):
            raise ValueError("Invalid scene adapter")
        validate_menu(adapter.actions, adapter.hurdles)
        names = tuple(adapter.feature_names)
        if not names or any(not _name(k) for k in names) or len(names) != len(set(names)):
            raise ValueError("Require unique registered scene feature names")
        bounds = adapter.feature_bounds
        if (set(bounds) != set(names) or any(
                len(pair) != 2 or not all(finite(v) for v in pair) or pair[0] >= pair[1]
                for pair in bounds.values())):
            raise ValueError("Invalid scene-wide feature bounds")
        scene_context_bounds(adapter)
        if adapter.scene_id in self._adapters:
            raise ValueError(f"Duplicate scene adapter: {adapter.scene_id}")
        self._adapters[adapter.scene_id] = adapter

    def get(self, scene_id: str) -> SceneAdapter:
        return self._adapters[scene_id]

    def for_task(self, task: BenchmarkTask) -> SceneAdapter:
        adapter = self.get(task.scene_id)
        if (tuple(adapter.actions) != task.actions or adapter.hurdles != task.hurdles
                or tuple(adapter.feature_names) != task.observation.feature_names):
            raise ValueError("Task does not match the registered scene adapter")
        if scene_context_bounds(adapter):
            public_task_context(adapter, task)
        return adapter


def eligible_intervention(action, *, chosen_safe, effective, baseline_violated, saving, hurdle):
    """Equation 3.12, retaining unknowns for independently scored outcomes."""
    if action == BASELINE or chosen_safe is False or effective is False:
        return False
    crosses = (saving > hurdle) if saving is not None else None
    benefit = True if baseline_violated is True or crosses is True else (
        False if baseline_violated is False and crosses is False else None)
    if benefit is False:
        return False
    return True if chosen_safe is True and effective is True and benefit is True else None


@dataclass(frozen=True, slots=True)
class EligibilityResult:
    feasible: Mapping[WorldID, tuple[str, ...]]
    eligible_worlds: Mapping[str, tuple[WorldID, ...]]
    universal_actions: tuple[str, ...]
    worst_regret: Mapping[str, float]
    minimax_action: str | None
    baseline_safe_everywhere: bool


def select_minimax_regret(task: BenchmarkTask,
                          panel: Mapping[WorldID, Mapping[str, BranchOutcome]]) -> EligibilityResult:
    """Apply 3.12–3.13 over the explicitly supplied worlds (full pool or MAP).

    A supplied world must have a complete action row: an unevaluated action
    cannot be assumed unsafe or removed from the feasible hindsight comparator.
    No selection here certifies safety beyond the supplied scenario set.
    """
    if not panel or not set(panel) <= {w.world_id for w in task.pool}:
        raise ValueError("Require nonempty panel over registered worlds")
    feasible, eligible, best = {}, {a: [] for a in task.actions[1:]}, {}
    for w, arms in panel.items():
        if set(arms) != set(task.actions) or any(not isinstance(row, BranchOutcome) for row in arms.values()):
            raise ValueError(f"Incomplete outcome panel for world {w!r}")
        baseline = arms[BASELINE]
        feasible[w] = tuple(a for a in task.actions if arms[a].safe)
        best[w] = min((arms[a].J for a in feasible[w]), default=None)
        for a in eligible:
            row = arms[a]
            if eligible_intervention(a, chosen_safe=row.safe, effective=row.effective,
                                     baseline_violated=not baseline.safe, saving=baseline.J - row.J,
                                     hurdle=task.hurdles[a]):
                eligible[a].append(w)
    universal = tuple(a for a, subset in eligible.items() if len(subset) == len(panel))
    regret = {a: max(arms[a].J - best[w] for w, arms in panel.items()) for a in universal}
    return EligibilityResult(_freeze(feasible), _freeze(eligible), universal, _freeze(regret),
                             min(universal, key=regret.get, default=None),
                             all(BASELINE in row for row in feasible.values()))
