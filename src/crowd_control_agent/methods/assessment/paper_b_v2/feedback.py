"""B1: causal feedback with a calibration-only, scene-bound deadband."""

from collections.abc import Mapping
from dataclasses import dataclass
from types import MappingProxyType

from .contracts import BASELINE, BenchmarkTask, BranchOutcome, eligible_intervention, finite
from .decision import decision


@dataclass(frozen=True)
class FeedbackBand:
    # None pools all available channels by max normalized pressure.
    signal: str | None
    off: float
    on: float

    def __post_init__(self):
        if (self.signal is not None and (not isinstance(self.signal, str) or not self.signal)
                or not finite(self.off) or not finite(self.on) or self.off >= self.on):
            raise ValueError("Feedback deadband requires off < on")


@dataclass(frozen=True)
class B1Calibration:
    scene_id: str
    actions: tuple[str, ...]
    scales: Mapping[str, float]
    bands: Mapping[str, FeedbackBand]
    history_ids: tuple[str, ...]

    def __post_init__(self):
        actions, histories = tuple(self.actions), tuple(self.history_ids)
        if (not actions or actions[0] != BASELINE or len(set(actions)) != len(actions)
                or not set(self.bands) <= set(actions[1:])
                or any(not finite(s) or s <= 0 for s in self.scales.values())
                or any(not isinstance(b, FeedbackBand) or b.signal is not None and b.signal not in self.scales
                       for b in self.bands.values())):
            raise ValueError("Invalid feedback calibration")
        object.__setattr__(self, "actions", actions)
        object.__setattr__(self, "history_ids", histories)
        object.__setattr__(self, "scales", MappingProxyType(dict(self.scales)))
        object.__setattr__(self, "bands", MappingProxyType(dict(self.bands)))


@dataclass(frozen=True)
class FeedbackCalibrationRecord:
    task: BenchmarkTask
    previous_action: str
    outcomes: Mapping[str, BranchOutcome]


def _signals(adapter, task):
    signals = adapter.extract_feedback_signals(task)
    if any(not finite(v) for v in signals.values()):
        raise ValueError("Feedback signals must be finite; omit missing channels")
    return signals


def _select(actions, normalized, bands, previous):
    def pressure(b):
        return normalized.get(b.signal) if b.signal is not None else max(normalized.values(), default=None)

    # An incumbent stays active in the deadband; losing its signal does not
    # count as evidence of sustained high pressure.
    if previous in bands:
        band = bands[previous]
        value = pressure(band)
        if value is not None and value > band.off:
            return previous
    triggered = {}
    for a in actions[1:]:
        if a in bands:
            band = bands[a]
            value = pressure(band)
            if value is not None and value >= band.on:
                triggered[a] = value - band.on
    return max(triggered, key=triggered.get, default=BASELINE)


def fit_b1_calibration(adapter, records, *, grid_size=6):
    """Fit scene-specific bands on explicit calibration tasks only.

    Deterministic coordinate search over pooled/per-channel pressure thresholds
    minimizes unsafe choices, then ineligible activations, then paired regret.
    Logged previous actions are fixed inputs for evaluating the hysteresis.
    """
    records = tuple(records)
    actions = tuple(adapter.actions)
    if not records or type(grid_size) is not int or grid_size < 2:
        raise ValueError("Require calibration records and at least two grid knots")
    for row in records:
        if (row.task.metadata.get("split") != "calibration" or row.task.scene_id != adapter.scene_id
                or row.task.actions != actions or row.task.hurdles != adapter.hurdles
                or row.previous_action not in actions or set(row.outcomes) != set(actions)
                or any(not isinstance(r, BranchOutcome) for r in row.outcomes.values())):
            raise ValueError("Require complete, matched calibration-only feedback records")

    signals = [_signals(adapter, r.task) for r in records]
    names = tuple(sorted(set().union(*signals)))
    scales = {k: max(1e-9, max(abs(s[k]) for s in signals if k in s)) for k in names}
    x = [{k: v / scales[k] for k, v in s.items()} for s in signals]
    options = []
    for name in (None, *names):
        values = sorted({s[name] for s in x if name in s} if name is not None
                        else {max(s.values()) for s in x if s})
        if not values:
            continue
        if len(values) > grid_size:
            values = [values[i * (len(values) - 1) // (grid_size - 1)] for i in range(grid_size)]
        knots = (values[0] - .05, *values, values[-1] + .05)
        options.extend(FeedbackBand(name, lo, hi) for i, lo in enumerate(knots) for hi in knots[i+1:])

    losses = []
    for row in records:
        base = row.outcomes[BASELINE]
        best = min((r.J for r in row.outcomes.values() if r.safe), default=0)
        losses.append({a: (not r.safe, a != BASELINE and not eligible_intervention(
            a, chosen_safe=r.safe, effective=r.effective, baseline_violated=not base.safe,
            saving=base.J - r.J, hurdle=adapter.hurdles[a]), r.J - best if r.safe else 0)
            for a, r in row.outcomes.items()})

    def loss(bands):
        values = [q[_select(actions, s, bands, r.previous_action)]
                  for s, q, r in zip(x, losses, records, strict=True)]
        return tuple(map(sum, zip(*values)))

    bands = {}
    for _ in range(2):  # bounded deterministic coordinate sweeps
        for action in actions[1:]:
            other = {a: b for a, b in bands.items() if a != action}
            candidates = (bands, other, *({**other, action: b} for b in options))
            bands = min(candidates, key=loss)
    return B1Calibration(adapter.scene_id, actions, scales, bands,
                         tuple(dict.fromkeys(r.task.history_id for r in records)))


@dataclass(frozen=True)
class B1SmoothedFeedback:
    calibration: B1Calibration
    previous_action: str = BASELINE

    def __call__(self, task, adapter, ledger=None):
        model = self.calibration
        if (task.scene_id != model.scene_id or task.actions != model.actions
                or self.previous_action not in task.actions
                or task.history_id in model.history_ids and task.metadata.get("split") != "calibration"):
            raise ValueError("Feedback calibration or previous action does not match the online task")
        signals = _signals(adapter, task)
        normalized = {k: v / model.scales[k] for k, v in signals.items() if k in model.scales}
        action = _select(task.actions, normalized, model.bands, self.previous_action)
        return decision("b1_smoothed_feedback", action=action,
                        diagnostics={"previous_action": self.previous_action, "signals": signals,
                                     "calibration_histories": model.history_ids})


def b1_smoothed_feedback(task, adapter, *, calibration, previous_action=BASELINE):
    return B1SmoothedFeedback(calibration, previous_action)(task, adapter)

