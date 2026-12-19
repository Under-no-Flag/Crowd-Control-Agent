"""Offline event-based management metrics. Ratios are fractions, durations seconds."""

from dataclasses import dataclass
from math import isfinite
from statistics import mean


@dataclass(frozen=True)
class Rule:
    rescue: float | None
    mitigation: float
    reduction: float
    peak: float
    duration: float
    allow_relief: bool = True

    def __post_init__(self):
        limits = (self.mitigation, self.peak, self.duration, self.reduction)
        if self.rescue is not None:
            limits += (self.rescue,)
        if self.reduction > 1 or any(not isfinite(x) or x < 0 for x in limits):
            raise ValueError("Invalid relief rule")


@dataclass(frozen=True)
class Outcome:
    cost: float
    effective: bool
    # An event at exactly the duration limit can have zero peak excess.
    events: dict[str, tuple[float, float, float]]
    missing: frozenset[str]

    @property
    def violated(self):
        return True if self.events else (None if self.missing else False)

    @property
    def wes(self):
        if self.missing:
            return None
        return max((v[0] for v in self.events.values()), default=0.0)


def aggregate(orders):
    """Logical OR for events; per-channel component maxima, not max paired differences."""
    costs, effects, missing, events = [], [], set(), {}
    for cost, effective, rows, gaps in orders:
        if not isfinite(cost) or cost < 0 or type(effective) is not bool:
            raise ValueError("Invalid cost or effect")
        costs.append(cost)
        effects.append(effective)
        missing.update(gaps)
        seen = set()
        for key, value, t, below, longest, cumulative in rows:
            if (
                key in seen
                or type(below) is not bool
                or not 0 < longest <= cumulative
                or t <= 0
                or not all(map(isfinite, (value, t, longest, cumulative)))
            ):
                raise ValueError(f"Invalid event {key}")
            seen.add(key)
            excess = max(0.0, (t - value if below else value - t) / t)
            prev = events.get(key, (0.0, 0.0, 0.0))
            events[key] = tuple(map(max, prev, (excess, longest, cumulative)))
    if not costs:
        raise ValueError("No orders")
    return Outcome(mean(costs), all(effects), events, frozenset(missing))


def increases(base, action):
    """Compare event flags before their magnitudes. Missing evidence never certifies NLA."""
    reasons = set()
    for key, value in action.events.items():
        old = base.events.get(key)
        if old is None:
            if key not in base.missing:
                reasons.add("new_event")
        elif key not in base.missing:
            for tag, v, ref in zip(
                ("worse_peak", "worse_longest", "worse_total"), value, old
            ):
                if v > ref:
                    reasons.add(tag)
    return frozenset(reasons)


@dataclass(frozen=True)
class Pair:
    baseline: Outcome
    action: Outcome
    hurdle: float
    hard: frozenset[str]
    worse: frozenset[str]
    loss_tolerance: float

    @classmethod
    def compare(cls, base, act, hurdle, soft, loss_tolerance=0):
        if min(hurdle, loss_tolerance) < 0:
            raise ValueError("Nonnegative thresholds required")
        return cls(
            base,
            act,
            hurdle,
            frozenset(act.events.keys() - soft),
            increases(base, act),
            loss_tolerance,
        )

    @property
    def physical(self):
        if self.hard or self.worse:
            return False
        return None if self.baseline.missing or self.action.missing else True

    @property
    def harm(self):
        if self.physical is False:
            return True
        if (
            self.baseline.violated is False
            and self.action.cost > self.baseline.cost + self.loss_tolerance
        ):
            return True
        return None if self.physical is None else False

    def classify(self, rule):
        """Return grade ('C1','C2','-', '?') and non-exclusive reasons for rejection."""
        b, a = self.baseline, self.action
        fail = list(sorted(self.worse))
        if self.hard:
            fail.append("hard")
        if not a.effective:
            fail.append("ineffective")
        if a.events and not rule.allow_relief:
            fail.append("strict")
        if a.missing or b.missing:
            return ("-" if fail else "?"), (*fail, "incomplete")
        if not a.events:
            if b.events and rule.rescue is not None:
                if not b.cost:
                    return ("-" if fail else "?"), (*fail, "zero_cost")
                if (a.cost - b.cost) / b.cost > rule.rescue:
                    fail.append("rescue_cost")
            elif not b.events and b.cost - a.cost <= self.hurdle:
                fail.append("hurdle")
            return ("-" if fail else "C1"), tuple(fail)
        if not rule.allow_relief or self.hard:
            return "-", tuple(fail)
        if not b.wes or a.wes > (1 - rule.reduction) * b.wes:
            fail.append("reduction")
        if a.wes > rule.peak:
            fail.append("residual_peak")
        if any(x[1] > rule.duration for x in a.events.values()):
            fail.append("duration")
        if not b.cost:
            return ("-" if fail else "?"), (*fail, "zero_cost")
        if (a.cost - b.cost) / b.cost > rule.mitigation:
            fail.append("mitigation_cost")
        return ("-" if fail else "C2"), tuple(fail)


def soft_metrics(menu, config, tax):
    if tax not in ("Tax-S", "Tax-H"):
        raise ValueError(tax)
    keys = set()
    for key in menu:
        facility, metric = key.split("/")
        if metric in config["soft"] and not (
            tax == "Tax-H"
            and metric == "occupancy_people"
            and facility in config["bridge_occupancy"]
        ):
            keys.add(key)
    return keys


def pair_panel(orders, config, soft):
    """One state. Bind all options to the same seed set and same u0."""
    if not orders or len({r["seed"] for r in orders}) != len(orders):
        raise ValueError("Missing or repeated order")
    hurdles = config["hurdles"]
    if any(set(r["actions"]) != {"u0", *hurdles} for r in orders):
        raise ValueError("Changed action menu")
    scores = {
        a: aggregate(r["actions"][a] for r in orders) for a in orders[0]["actions"]
    }
    return {
        a: Pair.compare(scores["u0"], scores[a], hurdle, soft, config["epsilon_loss"])
        for a, hurdle in hurdles.items()
    }
