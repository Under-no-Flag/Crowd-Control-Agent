"""Offline P0 controls. Each fit uses only the current paid search order."""

from dataclasses import dataclass, replace
from math import ceil

from .contracts import BASELINE
from .decision import decision
from .interfaces import feature_hints
from .rkhs_socp_v4 import compare

FIXED_ID = "fixed_arm_observable_threshold"
PASS = ("C1", "C2")


def spread(pool, names, count):
    """Maximin in public sensor coordinates. Deterministic centre then farthest."""
    lo = {k: min(w.features[k] for w in pool) for k in names}
    dx = {k: max(w.features[k] for w in pool) - lo[k] or 1.0 for k in names}
    x = {
        w.world_id: tuple((w.features[k] - lo[k]) / dx[k] for k in names) for w in pool
    }

    def distance(a, b):
        return sum((v - u) ** 2 for v, u in zip(a, b, strict=True))

    left = dict.fromkeys(x, float("inf"))
    z = min(left, key=lambda i: distance(x[i], (0.5,) * len(names)))
    picked = []
    while left and len(picked) < count:
        picked.append(z)
        del left[z]
        for i in left:
            left[i] = min(left[i], distance(x[i], x[z]))
        if left:
            z = max(left, key=left.get)
    return picked


def threshold(pool, names, grades, tau):
    """One-sided observed cut. Never split tied measurements or fit on review labels."""
    index = {w.world_id: w for w in pool}
    minimum = ceil(tau * len(pool))
    best = None
    for k in names:
        values = {i: w.features[k] for i, w in index.items()}
        for direction in (1, -1):
            order = sorted(values, key=lambda i: direction * values[i])
            for j in grades:
                if grades[j] not in PASS:
                    continue
                covered = tuple(
                    i for i in order if direction * (values[i] - values[j]) <= 0
                )
                paid = [i for i in covered if i in grades]
                if (
                    len(covered) < minimum
                    or len(paid) < 2
                    or any(grades[i] not in PASS for i in paid)
                ):
                    continue
                # Endpoint and opposite extreme, both selected before reviewing either.
                rank = (len(covered), len(paid))
                bounds = (
                    min(values[i] for i in covered),
                    max(values[i] for i in covered),
                )
                if best is None or rank > best[0]:
                    best = rank, covered, k, bounds, (paid[0], paid[-1])
    return best


@dataclass(frozen=True)
class FixedThreshold:
    action: str
    soft: tuple
    rule: object

    def __call__(self, task, adapter, ledger):
        search, *review = task.search_seeds
        hints = feature_hints(adapter, task)
        if not hints or not review or self.action not in task.actions[1:]:
            raise ValueError("Arm, sensor and independent review required")
        count = (task.budget - 4 * len(review)) // 2

        def grade(w, seeds):
            pairs = [
                (ledger.query(w, BASELINE, s), ledger.query(w, self.action, s))
                for s in seeds
            ]
            base, act = zip(*pairs, strict=True)
            return compare(task, self.action, base, act, self.soft).classify(self.rule)[
                0
            ]

        fit = {w: grade(w, (search,)) for w in spread(task.pool, tuple(hints), count)}
        best = threshold(task.pool, hints, fit, task.tau_cond)
        diag = dict(
            status="no_candidate",
            search_queries=ledger.queries_used,
            confirmation_seeds=tuple(review),
            fit=list(fit.items()),
        )

        def finish(**kw):
            return decision(FIXED_ID, ledger=ledger, diagnostics=diag, **kw)

        if best is None:
            return finish()
        _, covered, name, bounds, witnesses = best
        verified = [grade(w, review) for w in witnesses]
        diag.update(witnesses=witnesses, checks=verified, status="reject")
        if any(g not in PASS for g in verified):
            return finish()
        diag.update(status="pass", grade="C2" if "C2" in verified else "C1")
        if len(covered) == len(task.pool):
            return finish(action=self.action, regime="I")
        hint = hints.get(name, name) if hasattr(hints, "get") else name
        sensor, unit = hint if isinstance(hint, tuple) else (hint, None)
        rect = dict(
            action=self.action,
            covered_world_ids=covered,
            possible_world_ids=covered,
            coverage=len(covered) / len(task.pool),
            thresholds={
                name: dict(lower=bounds[0], upper=bounds[1], sensor=sensor, unit=unit)
            },
        )
        return finish(regime="II", thresholds=rect)


class PaidGrade:
    """Pair-level eligibility adapter for legacy single-margin search.

    A C2 success maps only the remaining soft excess to the signed feasibility
    boundary. The original margin and facility records are kept in the archive.
    No positive safety slack is invented. Original priors stay on. Independent reviewers see unprojected records.
    """

    def __init__(self, backend, task, rule, soft):
        self.backend, self.task, self.rule, self.soft = backend, task, rule, soft
        self.baselines = {}
        self.log = []

    def __call__(self, h, w, a, s):
        y = self.backend(h, w, a, s)
        if s != self.task.search_seeds[0]:
            return y
        if a == BASELINE:
            self.baselines[w, s] = y
            return y
        b = self.baselines[w, s]
        grade = compare(self.task, a, [b], [y], self.soft).classify(self.rule)[0]
        self.log.append((w, a, s, grade, y.margin, y.effective))
        if grade == "C2":
            return replace(
                y,
                margin=0.0,
                facility_margins={
                    k: min(0.0, v) for k, v in y.facility_margins.items()
                },
            )
        return y if grade == "C1" else replace(y, effective=False)


class Review:
    """Use a common graded check on the legacy method's own purchased witnesses."""

    def __call__(self, task, adapter, ledger):
        return replace(
            super().__call__(task, adapter, ledger), method_id=self.benchmark_id
        )

    def _confirm(self, task, policy, block, model, ledger, checks, role):
        a = policy.action
        if a == BASELINE:
            return super()._confirm(task, policy, block, model, ledger, checks, role)
        if not block.keys or not ledger.can_afford(block.keys):
            return False
        paid = {k: ledger.query(*k) for k in block.keys}
        passed = True
        for w in dict.fromkeys(k[0] for k in paid):
            seeds = [s for i, arm, s in paid if i == w and arm == a]
            q = compare(
                task,
                a,
                [paid[w, BASELINE, s] for s in seeds],
                [paid[w, a, s] for s in seeds],
                self.soft,
            )
            g = q.classify(self.rule)[0]
            passed &= g in PASS
            checks.append(
                dict(
                    role=role,
                    world=w,
                    action=a,
                    seeds=seeds,
                    grade=g,
                    passed=g in PASS,
                    observed_violation=q.action.violated,
                    baseline_violated=q.baseline.violated,
                )
            )
        return passed


def register_controls(registry):
    from .physres_v22 import PhysResActiveV22
    from .physres_v3 import PhysResActiveV3

    @dataclass(frozen=True, kw_only=True)
    class Graded22(Review, PhysResActiveV22):
        benchmark_id = "graded_v22"
        rule: object
        soft: tuple

    @dataclass(frozen=True, kw_only=True)
    class Graded3(Review, PhysResActiveV3):
        benchmark_id = "graded_v3"
        rule: object
        soft: tuple

    registry.register(FIXED_ID, FixedThreshold, online=True)
    for cls in (Graded22, Graded3):
        registry.register(cls.benchmark_id, cls, online=True)
