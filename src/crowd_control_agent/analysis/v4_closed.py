"""Stage 2 fixed-query feasibility test. Freeze the two screens before reading a review order."""

from collections import Counter
from math import isfinite
import numpy as np

from ..methods.assessment.paper_b_v2.rkhs_socp_v4 import LayeredModel, outcome, compare
from ..methods.assessment.paper_b_v2.physres_v4 import posterior, BASELINE


def groups(y, soft):
    b = outcome(y)
    keys = {k for k in y.facility_margins if k.split("::")[-1] in soft}
    if not keys or keys.intersection(b.missing):
        return None
    plus = keys.intersection(b.events)
    return keys - plus, plus


def targets(base, active, split, floors):
    """Return signed margins for K0 and changes in event severity for K+."""
    empty, plus = split
    b, a = outcome(base), outcome(active)
    if any(x <= 0 for x in floors):
        raise ValueError("Positive denominators required")
    if (empty | plus).intersection(b.missing | a.missing):
        return {}
    values = {}
    if empty:
        values["m0"] = max(active.facility_margins[k] for k in empty)
    if plus:
        values["psi"] = max(
            (y - x) / max(x, f)
            for k in plus
            for x, y, f in zip(b.events[k], a.events.get(k, (0.0, 0.0, 0.0)), floors, strict=True)
        )
    return values


def predict(task, macro, paid, rule, radius, cfg):
    """Add two signed targets only to the shadow model. No hidden baseline is filled."""
    model = LayeredModel(task, macro, soft=cfg["soft"], radius=radius).hypothetical_update(paid)
    _, label, _, visited, _ = posterior(model, rule)
    seed = task.search_seeds[0]
    floors = (cfg["epsilon_e"], cfg["epsilon_seconds"], cfg["epsilon_seconds"])
    known = {w: groups(y, cfg["soft"]) for (w, a, s), y in paid.items() if a == BASELINE}
    for g in ("m0", "psi"):
        model.kernels[g] = model.kernels["H"]
        model.noise[g] = model.noise["H"]
        model.prior[g] = np.zeros(len(model.cells))
        model.samples[g] = []
    for (w, a, s), y in paid.items():
        if a == BASELINE or not known[w]:
            continue
        z = targets(paid[w, BASELINE, seed], y, known[w], floors)
        for g, val in z.items():
            model.samples[g].append((model.index[w, a], val, False))

    def bound(g, i, a):
        if not model.samples[g]:
            return None
        env, _, r = model.safety_model(g, a)
        if not env.feasible or r > model.radius_cap or not len(env.idx):
            return None
        u = float(model.interval(g, i)[1])
        return u if isfinite(u) else None

    output = {}
    for i, (w, a) in enumerate(model.cells):
        if a == BASELINE or i in visited:
            continue
        split = known.get(w)
        upper = {}
        if split:
            for g, ks in zip(("m0", "psi"), split):
                if ks:
                    upper[g] = bound(g, i, a)
        screen = label[i] in ("C1", "C2")
        closed = screen and bool(upper) and all(x is not None and x <= 0 for x in upper.values())
        output[w, a] = (split, upper, screen, closed)
    return output


def audit(task, predictions, held, cfg, rule):
    """Evaluate only already-frozen screens, retaining unknowns and change-of-group losses."""
    counts = Counter()
    soft = cfg["soft"]
    for (w, a), (split, upper, screen, closed) in predictions.items():
        pair = compare(task, a, [o[w][BASELINE] for o in held], [o[w][a] for o in held], soft)
        grade = pair.classify(rule)[0]
        good = grade in ("C1", "C2")
        counts["unqueried"] += 1
        counts["screen"] += screen
        counts["closed"] += closed
        counts["unsupported"] += not split
        counts["unsupported_good_screen"] += not split and screen and good
        if split:
            counts["known"] += 1
            if split[1]:
                counts["positive"] += 1
                counts["psi_bound"] += upper["psi"] is not None
                counts["psi_le0"] += upper["psi"] is not None and upper["psi"] <= 0
            if split[0]:
                counts["zero"] += 1
                counts["m0_le0"] += upper["m0"] is not None and upper["m0"] <= 0
        if pair.action.missing or pair.baseline.missing:
            counts["incomplete"] += 1
            continue
        plus = {k for k in pair.baseline.events if k.split("::")[-1] in soft}
        # Count changes between two existing events. Brand new events are separate NLA failures.
        worse = any(
            any(y > x for x, y in zip(pair.baseline.events[k][1:], pair.action.events[k][1:]))
            for k in plus.intersection(pair.action.events)
        )
        counts["duration"] += worse
        counts["good"] += good
        counts["miss_screen"] += worse and screen
        counts["miss_closed"] += worse and closed
        counts["good_screen"] += good and screen
        counts["good_closed"] += good and closed
        if split:
            changed = plus != split[1]
            counts["comparable"] += 1
            counts["changed"] += changed
            counts["duration_known"] += worse
            counts["miss_known"] += worse and screen
            counts["lost_changed"] += changed and screen and good and not closed
            counts["lost_same"] += not changed and screen and good and not closed
            counts["screen_changed"] += changed and screen and good
    return {
        k: counts[k]
        for k in (
            "unqueried screen closed unsupported unsupported_good_screen known positive psi_bound psi_le0 "
            "zero m0_le0 incomplete duration good miss_screen miss_closed good_screen good_closed comparable "
            "changed duration_known miss_known lost_changed lost_same screen_changed"
        ).split()
    }
