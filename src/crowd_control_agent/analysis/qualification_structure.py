"""Within-history qualification changes, same-grade cost crossings and regret."""

from collections import Counter
from itertools import combinations
from math import comb, sqrt
from statistics import NormalDist


def label(choices):
    if not any(choices):
        return "A"
    if not all(choices):
        return "B"
    return "D" if set.intersection(*choices) else "C"


def subtype(pool, category):
    if category != "A":
        return ""
    unsafe = [r for r in pool if next(iter(r.values())).baseline.violated]
    if not unsafe:
        return "A0"
    physical = [p.physical for r in unsafe for p in r.values()]
    if any(physical):
        return "A3"
    if None in physical:
        return "?"
    return "A1" if len(unsafe) == len(pool) else "A2"


def classify_pool(pool, rule):
    labels = [{a: p.classify(rule) for a, p in w.items()} for w in pool]
    if any(g == "?" for w in labels for g, _ in w.values()):
        raise ValueError(
            "Unresolved eligibility; report separately before computing a point estimate"
        )
    choices = [{a for a, (g, _) in w.items() if g in ("C1", "C2")} for w in labels]
    return labels, choices


def ranking(pool, labels, actions, grade):
    """A pair must share the same grade at BOTH witnesses. Ties count in neither direction."""
    sets = [{a for a in actions if w[a][0] == grade} for w in labels]
    common = set.intersection(*sets)
    costs = [{a: w[a].action.cost for a in s} for w, s in zip(pool, sets)]
    crosses = []
    comparisons = 0
    for a, b in combinations(sorted(set.union(*sets)), 2):
        indices = [i for i, s in enumerate(sets) if {a, b} <= s]
        if len(indices) < 2:
            continue
        comparisons += 1
        gaps = {i: costs[i][a] - costs[i][b] for i in indices}
        low, high = min(gaps, key=gaps.get), max(gaps, key=gaps.get)
        if gaps[low] < 0 < gaps[high]:
            rel = [
                gaps[i] / pool[i][a].baseline.cost
                for i in indices
                if pool[i][a].baseline.cost
            ]
            winners = [
                i
                for i in indices
                if min(costs[i].values()) == min(costs[i][a], costs[i][b])
            ]
            top = any(gaps[i] > 0 for i in winners) and any(
                gaps[i] < 0 for i in winners
            )
            crosses.append(
                dict(
                    grade=grade,
                    a=a,
                    b=b,
                    overlap=len(indices),
                    universal=len(indices) == len(pool),
                    top_switch=top,
                    both_common=all(v[a][0] != "-" and v[b][0] != "-" for v in labels),
                    w_min=low,
                    min_gap=gaps[low],
                    w_max=high,
                    max_gap=gaps[high],
                    relative_min=min(rel) if rel else None,
                    relative_max=max(rel) if rel else None,
                )
            )
    regret, best = None, None
    if common:
        worst = {a: max(w[a] - min(w.values()) for w in costs) for a in sorted(common)}
        best = min(worst, key=worst.get)
        regret = worst[best]
    return common, comparisons, crosses, best, regret


def diagnose(pool, rule, *, details=False):
    labels, choices = classify_pool(pool, rule)
    category = label(choices)
    common = set.intersection(*choices)
    varying = sorted(set.union(*choices) - common)
    result = dict(
        category=category,
        switch=bool(varying),
        varying=" ".join(varying),
        common=" ".join(sorted(common)),
        opportunities=sum(map(bool, choices)),
        eligible=sum(map(len, choices)),
        relief=sum(g == "C2" for w in labels for g, _ in w.values()),
    )
    crosses = []
    for grade in ("C1", "C2"):
        same, n, items, best, loss = ranking(pool, labels, pool[0], grade)
        crosses.extend(items)
        result.update(
            {
                grade + "_common": " ".join(sorted(same)),
                grade + "_choices": len(same),
                grade + "_comparable_pairs": n,
                grade + "_minimax": best,
                grade + "_regret": loss,
            }
        )
    result.update(
        universal_cross=any(x["universal"] for x in crosses),
        overlap_cross=bool(crosses),
        common_cross=any(x["both_common"] for x in crosses),
        top_switch=any(x["top_switch"] for x in crosses),
        comparable=any(result[g + "_comparable_pairs"] for g in ("C1", "C2")),
        comparable_all=any(result[g + "_choices"] >= 2 for g in ("C1", "C2")),
    )
    if details:
        result["subtype"] = subtype(pool, category)
        result["baseline_safe"] = sum(
            next(iter(w.values())).baseline.violated is False for w in pool
        )
        bad = {
            i: {a for a, p in w.items() if p.harm is True} for i, w in enumerate(pool)
        }
        result["harm_switch"] = any(any(a in b for b in bad.values()) for a in varying)
        result["hard_switch"] = any(any(w[a].hard for w in pool) for a in varying)
        result["physical_switch"] = any(
            any(w[a].physical is False for w in pool) for a in varying
        )
        result["eligible_max"] = max(sum(a in s for s in choices) for a in pool[0])
        result["eligible_minority_3"] = any(
            3 <= sum(a in s for s in choices) <= len(pool) - 3 for a in varying
        )
        result["baseline_violation_all_actions"] = sum(
            all(p.action.violated for p in w.values())
            and next(iter(w.values())).baseline.violated
            for w in pool
        )
        result["grade_switch"] = any(
            {w[a][0] for w in labels} >= {"C1", "C2"} for a in pool[0]
        )
        mixed = [a for a in common if {w[a][0] for w in labels} == {"C1", "C2"}]
        result["mixed_common"] = " ".join(sorted(mixed))
        result["no_common_best"] = any(
            len(s) >= 2
            and not set.intersection(
                *[
                    {
                        a
                        for a in s
                        if w[a].action.cost == min(w[b].action.cost for b in s)
                    }
                    for w in pool
                ]
            )
            for s in (set(result[g + "_common"].split()) for g in ("C1", "C2"))
        )
    return result, crosses, labels


def summarize(rows):
    counts = Counter(r["category"] for r in rows)
    return dict(
        n=len(rows),
        **{k: counts[k] for k in "ABCD"},
        **{
            k: sum(row[k] for row in rows)
            for k in (
                "switch",
                "eligible",
                "opportunities",
                "relief",
                "comparable_all",
                "universal_cross",
                "comparable",
                "overlap_cross",
                "common_cross",
                "top_switch",
            )
        },
    )


def single_axis(worlds, pool, labels):
    """Do not use a tolerance or a nearest-neighbor match for the four fixed inputs."""
    for i, j in combinations(range(len(worlds)), 2):
        x, y = worlds[i]["features"], worlds[j]["features"]
        if x.keys() != y.keys() or worlds[i]["seed"] != worlds[j]["seed"]:
            raise ValueError("Unmatched axes or seeds")
        axes = [k for k in x if x[k] != y[k]]
        if len(axes) != 1:
            continue
        (axis,) = axes
        arms = [{a for a, (g, _) in labels[t].items() if g != "-"} for t in (i, j)]
        common = arms[0] & arms[1]
        eligible = [
            (a, b)
            for a, b in combinations(sorted(common), 2)
            if labels[i][a][0] == labels[i][b][0] == labels[j][a][0] == labels[j][b][0]
        ]
        crossing = [
            (a, b)
            for a, b in eligible
            if (pool[i][a].action.cost - pool[i][b].action.cost)
            * (pool[j][a].action.cost - pool[j][b].action.cost)
            < 0
        ]
        yield dict(
            axis=axis,
            w1=i,
            w2=j,
            x=x[axis],
            y=y[axis],
            seed=worlds[i]["seed"],
            options1=" ".join(sorted(arms[0])),
            options2=" ".join(sorted(arms[1])),
            changed=arms[0] != arms[1],
            any_solution=bool(arms[0]) != bool(arms[1]),
            comparable=bool(eligible),
            reversal=bool(crossing),
        )


def wilson(hits, n):
    """Two-sided 95% history-level Wilson interval (descriptive for fixed strata)."""
    if n <= 0:
        return None, None
    z = NormalDist().inv_cdf(0.975)
    center = (hits + z * z / 2) / (n + z * z)
    radius = z * sqrt(hits * (1 - hits / n) + z * z / 4) / (n + z * z)
    return max(0.0, center - radius), min(1.0, center + radius)


def paired_test(before, after):
    """Two-sided conditional exact McNemar, including no discordant histories."""
    pairs = Counter(zip(before, after, strict=True))
    added, lost = pairs[False, True], pairs[True, False]
    m = added + lost
    p = min(1.0, 2 * sum(comb(m, k) for k in range(min(added, lost) + 1)) / (2**m))
    return dict(
        added=added, lost=lost, both=pairs[True, True], neither=pairs[False, False], p=p
    )


def holm(records):
    value = 0.0
    for i, r in enumerate(sorted(records, key=lambda x: x["p"])):
        value = max(value, min(1.0, (len(records) - i) * r["p"]))
        r["holm"] = value
