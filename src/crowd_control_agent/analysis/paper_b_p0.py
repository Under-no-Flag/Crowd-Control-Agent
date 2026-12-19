"""Offline trade-offs on fixed action rules. Nothing in this module calls a controller."""

from collections import defaultdict
import csv
import io
from statistics import mean
from zipfile import ZipFile

from ..provenance import read

EPS = 1e-10
BASE = "u0"
GRADES = ("C1", "C2")


def partition(rows, key):
    groups = defaultdict(list)
    for row in rows:
        groups[key(row)].append(row)
    return groups


def expand(folds, methods, tables):
    cells = []
    for f in folds:
        group = f"{f['bank']}|n={f['n']}|c={f['confirm']}"
        ids = dict(group=group, track=f["track"], history=f["history"], search=f["search"])
        decisions = f["decisions"]
        if list(decisions) != methods or len(f["options"]) != f["n"]:
            raise ValueError("Unpaired panel")
        actions = {}
        for m, d in decisions.items():
            worlds = set(map(str, d["ids"]))
            if len(worlds) != len(d["ids"]) or not worlds <= f["options"].keys():
                raise ValueError("IDs lost in serialization")
            actions[m] = {w: d["action"] for w in worlds}
            tables["deliveries"].append(
                dict(
                    **ids,
                    method=m,
                    action=d["action"],
                    proposal_grade=d["grade"],
                    conditional=d["conditional"],
                    covered=len(worlds),
                    worlds=d["ids"],
                    review=f["review_orders"],
                    test=f["eval_orders"],
                    search_q=d["search_q"],
                    confirm_q=d["confirm_q"],
                    eval_leaks=d["eval_leaks"],
                )
            )
        for w, options in f["options"].items():
            selected = {m: actions[m].get(w, BASE) for m in methods}
            complete = all(options[a]["WES"] is not None for a in {BASE, *selected.values()})
            cell = dict(
                **ids, world=w, complete=complete, decisions=decisions, options=options, selected=selected
            )
            cells.append(cell)
            b = options[BASE]
            for m, a in selected.items():
                y = options[a]
                tables["executions"].append(
                    dict(
                        **ids,
                        world=w,
                        paired=complete,
                        method=m,
                        action=a,
                        proposal_grade=decisions[m]["grade"],
                        observed_grade=y["grade"],
                        harm=y["harm"],
                        J0=b["J"],
                        J=y["J"],
                        WES0=b["WES"],
                        WES=y["WES"],
                        duration0=b["duration"],
                        duration=y["duration"],
                        events0=b["events"],
                        events=y["events"],
                        reasons=y["reasons"],
                    )
                )
    return cells


def performance(cells, m, withdraw=False):
    """Equal mass for paired state-rotation cells, never conditioned on success."""

    def decision(x):
        if m == BASE or (withdraw and x["decisions"][m]["grade"] == "C2"):
            return BASE
        return x["selected"][m]

    all_pairs = [(x["options"][BASE], x["options"][decision(x)]) for x in cells]
    pairs = [p for x, p in zip(cells, all_pairs, strict=True) if x["complete"]]
    counts = {g: sum(y["grade"] == g for b, y in all_pairs) for g in GRADES}
    raw = dict(
        cells=len(cells),
        paired=len(pairs),
        covered=sum(y["grade"] != BASE for b, y in all_pairs),
        qualified=sum(counts.values()),
        c1=counts["C1"],
        c2=counts["C2"],
        harm=sum(y["harm"] is True for b, y in all_pairs),
        harm_unknown=sum(y["harm"] is None for b, y in all_pairs),
        grade_unknown=sum(y["grade"] == "?" for b, y in all_pairs),
        cost_full=100 * sum(y["J"] - b["J"] for b, y in all_pairs) / sum(b["J"] for b, y in all_pairs),
    )
    if not pairs:
        return raw
    total = sum(b["J"] for b, y in pairs)
    delta = [y["J"] - b["J"] for b, y in pairs]
    risk = [100 * (b["WES"] - y["WES"]) for b, y in pairs]
    if total <= 0 or any(y["harm"] is None for b, y in pairs):
        raise ValueError("Incomplete safety or zero cost on paired support")
    return dict(
        **raw,
        base_J=total / len(pairs),
        base_WES=100 * mean(b["WES"] for b, y in pairs),
        cost=100 * sum(delta) / total,
        gross=100 * sum(max(0, x) for x in delta) / total,
        delta_J=mean(delta),
        gain=mean(risk),
        duration=mean(b["duration"] - y["duration"] for b, y in pairs),
        event_drop=100 * mean(int(bool(b["events"])) - int(bool(y["events"])) for b, y in pairs),
        coverage=100 * mean(y["grade"] != BASE for b, y in pairs),
        hair=100 * mean(y["harm"] for b, y in pairs),
        eir=100 * mean(y["grade"] in GRADES for b, y in pairs),
        guarded_gain=mean(min(0, g) if y["harm"] else g for g, (b, y) in zip(risk, pairs, strict=True)),
        qualified_gain=mean(
            g if y["grade"] in GRADES else min(0, g) for g, (b, y) in zip(risk, pairs, strict=True)
        ),
    )


def dominates(a, b, guard):
    diff = [a["gain"] - b["gain"], b["cost"] - a["cost"]]
    if guard:
        diff.append(b["hair"] - a["hair"])
    return min(diff) >= -EPS and max(diff) > EPS


def matched(a, b, axis):
    """Compare expected effects when each entire decision rule is used with a fixed probability."""
    x, y = a[axis], b[axis]
    if axis == "hair":
        target = min(x, y)
        # Same upper limit, including 0/0. No attempt to increase harm.
        p, q = (target / v if v > EPS else 1.0 for v in (x, y))
    elif min(x, y) > EPS:
        target = min(x, y)
        p, q = target / x, target / y
    else:
        return dict(axis=axis, status="no_positive_overlap")
    row = dict(axis=axis, status="cap" if axis == "hair" else "matched", target=target, p_new=p, p_ref=q)
    for k in (
        "cost",
        "gain",
        "gross",
        "coverage",
        "hair",
        "eir",
        "duration",
        "event_drop",
        "guarded_gain",
        "qualified_gain",
        "delta_J",
    ):
        row["new_" + k] = p * a[k]
        row["ref_" + k] = q * b[k]
        row["diff_" + k] = row["new_" + k] - row["ref_" + k]
    return row


def joint(a, b):
    """Minimum expected spend for at least the reference's three gains under its harm cap."""
    axes = ("gain", "duration", "event_drop")
    if not any(b[k] > EPS for k in axes):
        return dict(status="no_positive_target")
    lower, upper, binding = 0.0, 1.0, ""
    for k in axes:
        if a[k] > EPS:
            if b[k] / a[k] > lower:
                lower, binding = b[k] / a[k], k
        elif a[k] < -EPS:
            upper = min(upper, b[k] / a[k])
        elif b[k] > EPS:
            return dict(status="insufficient_gain", binding=k)
    if lower > upper + EPS:
        return dict(status="insufficient_gain", binding=binding)
    if a["hair"] > EPS:
        upper = min(upper, b["hair"] / a["hair"])
    if lower > upper + EPS:
        return dict(status="harm_cap", binding="hair")
    p = min(1.0, max(0.0, lower if a["cost"] >= 0 else upper))
    out = dict(status="feasible", p_new=p, binding=binding if a["cost"] >= 0 else "saving")
    for k in ("cost", *axes, "hair", "eir", "delta_J"):
        out["new_" + k] = p * a[k]
        out["ref_" + k] = b[k]
        out["diff_" + k] = p * a[k] - b[k]
    return out


def overlap(cells, m, ref):
    both = []
    counts = defaultdict(int)
    for x in cells:
        if not x["complete"]:
            continue
        i, j = x["selected"][m], x["selected"][ref]
        if i != BASE and j != BASE:
            both.append((x["options"][i], x["options"][j]))
            counts["same"] += i == j
        elif i != BASE or j != BASE:
            counts["new_only" if j == BASE else "ref_only"] += 1
    out = dict(both=len(both), same=counts["same"], new_only=counts["new_only"], ref_only=counts["ref_only"])
    if both:
        out.update(
            diff_J=mean(a["J"] - b["J"] for a, b in both),
            diff_gain=100 * mean(b["WES"] - a["WES"] for a, b in both),
            diff_harm=sum(int(a["harm"]) - int(b["harm"]) for a, b in both),
        )
        for axis, stat in (("WES", "J"), ("J", "WES")):
            fixed = [a[stat] - b[stat] for a, b in both if abs(a[axis] - b[axis]) <= EPS]
            out.update(
                {
                    f"same_{axis}": len(fixed),
                    f"lower_{stat}": sum(v < -EPS for v in fixed),
                    f"higher_{stat}": sum(v > EPS for v in fixed),
                }
            )
    return out


def grade_breakdown(cells, m):
    with_c2 = performance(cells, m)
    without = performance(cells, m, True)
    selected = [(x, x["options"][x["selected"][m]]) for x in cells if x["selected"][m] != BASE]
    delivered = [y for x, y in selected if x["decisions"][m]["grade"] == "C2"]
    return dict(
        active=len(selected),
        delivered_c2=len(delivered),
        delivered_c2_hit_c1=sum(y["grade"] == "C1" for y in delivered),
        delivered_c2_hit_c2=sum(y["grade"] == "C2" for y in delivered),
        delivered_c2_harm=sum(y["harm"] is True for y in delivered),
        observed_c2=with_c2["c2"],
        observed_c2_without_c1=sum(
            y["grade"] == "C2" and not any(z["grade"] in ("C1", "?") for z in x["options"].values())
            for x, y in selected
        ),
        **{
            "contribution_" + k: with_c2[k] - without[k] for k in ("gain", "cost", "hair", "eir", "qualified")
        },
    )


def choice_value(options):
    """Full-information opportunity, never a selectable online action."""
    b = options[BASE]
    c1 = [k for k, y in options.items() if y["grade"] == "C1"]
    c2 = [k for k, y in options.items() if y["grade"] == "C2"]
    unknown = any(y["grade"] == "?" for y in options.values())
    best1 = min(c1, key=lambda k: options[k]["J"], default=None)
    best2 = min(c2, key=lambda k: (options[k]["J"], options[k]["WES"]), default=None)
    row = dict(
        c1=bool(c1),
        c2=bool(c2),
        unknown=unknown,
        both=bool(c1 and c2),
        only_c2=bool(c2 and not c1 and not unknown),
        best1=best1,
        best2=best2,
        J0=b["J"],
        WES0=b["WES"],
        cheaper=False,
        better_at_gain=False,
    )
    if best1:
        row["J1"] = options[best1]["J"]
    if best2:
        y = options[best2]
        row.update(J2=y["J"], WES2=y["WES"], gain2=100 * (b["WES"] - y["WES"]))
    if best1 and best2:
        # A C1 outcome clears all events, hence alpha*WES0 = WES0-WES2.
        def saving(k):
            alpha = 1 - options[k]["WES"] / b["WES"]
            return b["J"] + alpha * (row["J1"] - b["J"]) - options[k]["J"]

        best = max(c2, key=saving)
        row.update(
            cheaper=row["J2"] < row["J1"] - EPS,
            saving_vs_c1=row["J1"] - row["J2"],
            matched_saving_best2=saving(best2),
            best_matched=best,
            better_at_gain=saving(best) > EPS,
            max_matched_saving=saving(best),
        )
    return row


def formal(archive):
    """Read the existing Stage 1 graded choices, including incomplete evidence."""
    result = []
    with ZipFile(archive) as z:
        for name, expected in (("truth", 46), ("cells", 1472)):
            groups = defaultdict(dict)
            with z.open(name + ".csv") as f:
                for r in csv.DictReader(io.TextIOWrapper(f, encoding="utf-8-sig")):
                    if (r["tax"], r["mode"]) != ("Tax-S", "M-Mitig"):
                        continue
                    opts = groups[(r["scene"], r["history"], r.get("world", ""))]
                    b = dict(
                        grade=BASE,
                        J=float(r["baseline_J"]),
                        WES=float(r["baseline_wes"]) if r["baseline_wes"] else None,
                    )
                    if opts.setdefault(BASE, b) != b or r["action"] in opts:
                        raise ValueError("Unpaired Stage 1 controls")
                    opts[r["action"]] = dict(
                        grade=r["grade"],
                        J=float(r["action_J"]),
                        WES=float(r["action_wes"]) if r["action_wes"] else None,
                    )
            if len(groups) != expected or any(len(opts) != 6 for opts in groups.values()):
                raise ValueError("Incomplete formal choices")
            for (scene, h, w), options in groups.items():
                result.append(
                    dict(group=f"Stage1_{name}_{scene}", history=h, world=w, **choice_value(options))
                )
    return result


def summarize_choices(rows):
    for group, items in partition(rows, lambda x: x["group"]).items():
        fields = ("c1", "c2", "both", "only_c2", "cheaper", "better_at_gain", "unknown")
        yield dict(
            group=group,
            cells=len(items),
            **{k: sum(x[k] for x in items) for k in fields},
            c1_or_c2=sum(x["c1"] or x["c2"] for x in items),
        )


def compare_scope(tables, group, cells, methods, scope, history="", search=""):
    if not any(x["complete"] for x in cells):
        return
    tag = dict(group=group, scope=scope, history=history, search=search)
    results = {m: performance(cells, m) for m in [BASE, *methods]}
    if scope == "group":
        folds = partition(cells, lambda x: (x["history"], x["search"]))
        for m, a in results.items():
            parts = [performance(sub, m) for sub in folds.values()]
            a["mean_fold_cost_full"] = mean(p["cost_full"] for p in parts)
            a["mean_fold_cost"] = mean(p["cost"] for p in parts if p["paired"])
    for m, a in results.items():
        if scope == "group":
            flags = {}
            for label, guard in (("pareto", False), ("pareto_with_harm", True)):
                flags[label] = not any(dominates(b, a, guard) for b in results.values())
            tables["frontier"].append(dict(group=group, method=m, **a, **flags))
            if m not in (BASE, *methods[:2]):
                tables["grade_breakdown"].append(dict(group=group, method=m, **grade_breakdown(cells, m)))
        elif m != BASE:
            tables["subgroups"].append(dict(**tag, method=m, **a))
    for m in methods[2:]:
        for ref in methods[:2]:
            head = dict(**tag, method=m, ref=ref)
            a, b = results[m], results[ref]
            if scope == "group":
                tables["common_triggers"].append(dict(**head, **overlap(cells, m, ref)))
                sensitivity = joint(dict(a, cost=a["mean_fold_cost"]), dict(b, cost=b["mean_fold_cost"]))
                tables["joint"].append(
                    dict(**head, **joint(a, b), diff_mean_fold_cost=sensitivity.get("diff_cost"))
                )
            axes = (
                (
                    "cost",
                    "gain",
                    "gross",
                    "coverage",
                    "hair",
                    "duration",
                    "event_drop",
                    "guarded_gain",
                    "qualified_gain",
                )
                if scope == "group"
                else ("cost", "gain")
            )
            for axis in axes:
                tables["matched" if scope == "group" else "matched_strata"].append(
                    dict(**head, **matched(a, b, axis))
                )
    if scope == "group":
        # Same target for all five only when reachable for every policy.
        for axis in ("cost", "gain", "coverage"):
            minimum = min(results[m][axis] for m in methods)
            for m in methods:
                row = dict(group=group, axis=axis, method=m, status="no_positive_overlap")
                if minimum > EPS:
                    a = results[m]
                    p = minimum / a[axis]
                    row.update(
                        status="matched",
                        target=minimum,
                        p=p,
                        **{
                            k: p * a[k]
                            for k in (
                                "cost",
                                "gain",
                                "gross",
                                "coverage",
                                "hair",
                                "eir",
                                "duration",
                                "event_drop",
                                "delta_J",
                            )
                        },
                    )
                tables["matched_five"].append(row)


def audit_v41(tables, source, methods):
    expected = read(source)
    for m in methods[2:]:
        groups = expected[m]["groups"]
        for row in tables["frontier"]:
            if row["method"] != m:
                continue
            g = row["group"]
            deliveries = [x for x in tables["deliveries"] if x["method"] == m and x["group"] == g]
            stats = dict(
                folds=len(deliveries),
                approved=sum(x["covered"] > 0 for x in deliveries),
                conditional=sum(x["conditional"] for x in deliveries),
                search_q=sum(x["search_q"] for x in deliveries),
                confirm_q=sum(x["confirm_q"] for x in deliveries),
                **{k: row[k] for k in ("covered", "qualified", "c1", "c2", "harm")},
            )
            for k, v in stats.items():
                if groups[g][k] != v:
                    raise ValueError(f"{g} {m} {k}: {v} vs {groups[g][k]}")
            tables["verified_v41"].append(dict(group=g, method=m, **stats))
    if len(tables["verified_v41"]) != 30:
        raise ValueError("Missing development strata")


def analyze(folds, preset, workspace):
    methods = preset["methods"]
    tables = defaultdict(list)
    cells = expand(folds, methods, tables)
    for group, items in partition(cells, lambda x: x["group"]).items():
        compare_scope(tables, group, items, methods, "group")
        for history, part in partition(items, lambda x: x["history"]).items():
            compare_scope(tables, group, part, methods, "history", history)
            for search, fold in partition(part, lambda x: x["search"]).items():
                compare_scope(tables, group, fold, methods, "fold", history, search)
        for x in items:
            tables["choices"].append(
                dict(
                    group=group,
                    history=x["history"],
                    search=x["search"],
                    world=x["world"],
                    **choice_value(x["options"]),
                )
            )
    archive = next(workspace / k for k in preset["inputs"] if k.endswith(".zip"))
    stage2 = next(workspace / k for k in preset["inputs"] if "_v41" in k)
    audit_v41(tables, stage2, methods)
    tables["choices"].extend(formal(archive))
    tables["opportunity"] = list(summarize_choices(tables["choices"]))
    return tables
