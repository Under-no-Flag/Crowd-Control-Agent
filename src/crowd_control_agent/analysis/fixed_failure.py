"""Post-decision comparisons on matched assessment states, never on training rows."""

from collections import Counter, defaultdict
from itertools import combinations

OK = {"C1", "C2"}
BASE = "u0"
GROUP = ("sample", "scene", "size", "track", "tax", "axis", "level", "budget")


def grouped(rows, fields):
    groups = defaultdict(list)
    for r in rows:
        groups[tuple(r[k] for k in fields)].append(r)
    for k, items in groups.items():
        yield dict(zip(fields, k, strict=True)), items


def match(options, arm, fixed, dynamic, gate):
    """Separate physical ineligibility, a lost activation and a bad execution.

    dynamic and fixed are actual actions, after any instantaneous check. The
    counterfactual keeps A5o's realized activation and changes only its action.
    """
    if arm not in options or fixed not in (BASE, arm):
        raise ValueError("Wrong fixed-arm assignment")
    quiet = dict(grade="idle", harm=False, reason="", gain=0.0)
    fx = options[arm]
    f = fx if fixed != BASE else quiet
    a = options[dynamic] if dynamic != BASE else quiet
    swap = fx if dynamic != BASE else quiet
    allowed = sorted(k for k, v in options.items() if v["grade"] in OK)
    unknown = sorted(k for k, v in options.items() if v["grade"] == "?")
    if not allowed:
        scope = "unknown" if unknown else "none"
    elif fx["grade"] in OK:
        scope = "fixed_valid"
    elif fx["grade"] == "?":
        scope = "fixed_unknown"
    else:
        scope = "switch_required"
    f_ok = f["grade"] in OK
    a_ok = a["grade"] in OK
    if (f_ok or a_ok) and not allowed:
        raise ValueError("Missing opportunity")
    if f_ok:
        failure = "hit"
    elif f["grade"] == "?":
        failure = "execution_unknown"
    elif fixed != BASE:
        failure = (
            "bad_action"
            if allowed
            else "false_activation"
            if not unknown
            else "unknown_opportunity"
        )
    elif scope == "fixed_valid":
        failure = gate
    else:
        failure = {
            "none": "correct_hold",
            "unknown": "unknown_opportunity",
            "fixed_unknown": "unknown_arm",
            "switch_required": "unavailable_arm",
        }[scope]
    fh, ah = f["harm"], a["harm"]
    avoided = fh is True and ah is False
    return dict(
        scope=scope,
        allowed=" ".join(allowed),
        unknown=" ".join(unknown),
        arm=arm,
        fixed=fixed,
        dynamic=dynamic,
        fixed_grade=f["grade"],
        dynamic_grade=a["grade"],
        arm_grade=fx["grade"],
        arm_reason=fx["reason"],
        dynamic_reason=a["reason"],
        fixed_gate=gate,
        failure=failure,
        f_hit=int(f_ok),
        a_hit=int(a_ok),
        f_harm=int(fh is True),
        a_harm=int(ah is True),
        f_unknown_harm=int(fh is None),
        a_unknown_harm=int(ah is None),
        f_only=int(f_ok and not a_ok),
        a_only=int(a_ok and not f_ok),
        joint=int(f_ok and a_ok),
        missed_by_both=int(bool(allowed) and not (a_ok or f_ok)),
        necessary_hit=int(a_ok and scope == "switch_required"),
        gate_hit=int(a_ok and not f_ok and scope == "fixed_valid"),
        would_hit=int(swap["grade"] in OK),
        would_harm=int(swap["harm"] is True),
        would_unknown=int(swap["grade"] == "?"),
        would_unknown_harm=int(swap["harm"] is None),
        lost_by_switch=int(swap["grade"] in OK and a["grade"] == "-"),
        harm_avoided_hold=int(avoided and dynamic == BASE),
        harm_avoided_hit=int(avoided and a_ok),
        harm_avoided_other=int(avoided and dynamic != BASE and not a_ok),
        harm_added=int(ah is True and fh is False),
        harm_both=int(ah is True and fh is True),
        f_act=int(fixed != BASE),
        a_act=int(dynamic != BASE),
        f_gain=f["gain"],
        a_gain=a["gain"],
        arm_gain=fx["gain"],
        arm_extra_T=fx.get("dt"),
        arm_saved_E=fx.get("de"),
        dynamic_extra_T=a.get("dt"),
        dynamic_saved_E=a.get("de"),
    )


COUNTS = (
    "f_hit",
    "a_hit",
    "f_harm",
    "a_harm",
    "f_unknown_harm",
    "a_unknown_harm",
    "f_only",
    "a_only",
    "joint",
    "missed_by_both",
    "necessary_hit",
    "gate_hit",
    "would_hit",
    "would_harm",
    "would_unknown",
    "would_unknown_harm",
    "lost_by_switch",
    "harm_avoided_hold",
    "harm_avoided_hit",
    "harm_avoided_other",
    "harm_added",
    "harm_both",
    "f_act",
    "a_act",
)


def summarize(rows):
    n = len(rows)
    counts = {k: sum(r[k] for r in rows) for k in COUNTS}
    scopes = Counter(r["scope"] for r in rows)
    possible = n - scopes["unknown"] - scopes["none"]
    if counts["a_hit"] + counts["f_only"] + counts["missed_by_both"] != possible:
        raise ValueError("Opportunity partition error")
    if counts["a_only"] - counts["f_only"] != counts["a_hit"] - counts["f_hit"]:
        raise ValueError("Paired difference error")
    if not counts["a_unknown_harm"] + counts["f_unknown_harm"]:
        if (
            counts["f_harm"] - counts["a_harm"]
            != sum(
                counts[k]
                for k in ("harm_avoided_hold", "harm_avoided_hit", "harm_avoided_other")
            )
            - counts["harm_added"]
        ):
            raise ValueError("Harm partition error")
    return dict(
        n=n,
        opportunities=possible,
        no_option=scopes["none"],
        unknown=scopes["unknown"],
        switch_required=scopes["switch_required"],
        fixed_valid=scopes["fixed_valid"],
        fixed_unknown=scopes["fixed_unknown"],
        **counts,
        net_hits=counts["a_hit"] - counts["f_hit"],
        net_harm=counts["a_harm"] - counts["f_harm"],
        histories=len({r["history"] for r in rows}),
    )


def min_cover(arms, eligible):
    """Smallest menu intersecting every nonempty set of eligible actions."""
    return next(
        k
        for k in range(len(arms) + 1)
        if any(
            all(not g or g.intersection(subset) for g in eligible)
            for subset in combinations(arms, k)
        )
    )


def coverage(options, arms, dynamic, decisions):
    """Hindsight only. Separate site, history, decision and state action choices.

    Input has one row per evaluated state, not one row per comparator. Restrict
    the upper sensitivity calculation to *known* opportunities.
    """
    valid = [{k for k, x in row.items() if x["grade"] in OK} for row in options]
    unknown = [{k for k, x in row.items() if x["grade"] == "?"} for row in options]
    if not arms or not all(set(row) == set(arms) for row in options):
        raise ValueError("Inconsistent action menu")
    if len(dynamic) != len(valid) or not set(dynamic) <= set(arms) | {BASE}:
        raise ValueError("Inconsistent action assignments")
    acted = [i for i, a in enumerate(dynamic) if a != BASE]
    hits = [i for i in acted if dynamic[i] in valid[i]]
    n = sum(bool(z) for z in valid)
    result = dict(
        n=len(valid),
        opportunities=n,
        unresolved=sum(not g and bool(u) for g, u in zip(valid, unknown, strict=True)),
    )
    arms = sorted(arms)

    def cover(groups):
        return sum(max(v.values(), default=0) for v in groups.values())

    for suffix, possible in [
        ("", valid),
        (
            "_optimistic",
            [g | u if g else set() for g, u in zip(valid, unknown, strict=True)],
        ),
    ]:
        cnt = Counter()
        by_history = defaultdict(Counter)
        by_decision = defaultdict(Counter)
        for aset, (h, j) in zip(possible, decisions, strict=True):
            cnt.update(aset)
            by_history[h].update(aset)
            by_decision[h, j].update(aset)
        best = max(cnt.values(), default=0)
        on_hits = [possible[i] for i in hits]
        result.update(
            {
                "best_single" + suffix: best,
                "best_arms" + suffix: " ".join(a for a in arms if cnt[a] == best),
                "min_arms" + suffix: min_cover(arms, possible),
                "A5o_hits_min_arms" + suffix: min_cover(arms, on_hits),
                "A5o_hits_best_retained" + suffix: max(
                    sum(a in g for g in on_hits) for a in arms
                ),
                "history_ceiling" + suffix: cover(by_history),
                "decision_ceiling" + suffix: cover(by_decision),
            }
        )
    comparison = []
    for arm in arms:
        comparison.append(
            dict(
                arm=arm,
                eligible=sum(arm in g for g in valid),
                eligible_on_A5o=sum(arm in valid[i] for i in acted),
                retained_A5o_hits=sum(arm in valid[i] for i in hits),
                unknown_on_A5o=sum(arm in unknown[i] for i in acted),
                harmful_on_A5o=sum(options[i][arm]["harm"] is True for i in acted),
                harm_unknown_on_A5o=sum(options[i][arm]["harm"] is None for i in acted),
            )
        )
    result["A5o_acted"] = len(acted)
    result["A5o_hits"] = len(hits)
    result["A5o_harm"] = sum(options[i][dynamic[i]]["harm"] is True for i in acted)
    result["A5o_unknown_harm"] = sum(
        options[i][dynamic[i]]["harm"] is None for i in acted
    )
    result["A5o_best_static_at_same_triggers"] = max(
        r["eligible_on_A5o"] for r in comparison
    )
    return result, comparison


def support(task, cells, names):
    """Largest *pure* one-sided interval per action under complete hindsight.

    Tied sensor values cannot be split. This capacity is only a diagnostic.
    """
    bounds = {}
    for a in task.actions[1:]:
        pure = optimistic = 0
        for name in names:
            strata = defaultdict(list)
            for w in task.pool:
                strata[w.features[name]].append(cells[w.world_id][a]["grade"])
            for reverse in (False, True):
                count = 0
                uncertain = False
                for val in sorted(strata, reverse=reverse):
                    labels = strata[val]
                    if "-" in labels:
                        break
                    uncertain |= "?" in labels
                    count += len(labels)
                    optimistic = max(optimistic, count)
                    if not uncertain:
                        pure = max(pure, count)
        bounds[a] = (pure, optimistic)
    return bounds
