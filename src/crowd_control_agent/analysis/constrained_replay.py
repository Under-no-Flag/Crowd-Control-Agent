"""Evaluate frozen policies using independent orders. Never pass these panels to search."""

from collections import defaultdict
from itertools import combinations
from statistics import mean
from zipfile import ZipFile
import math

from ..evaluation.open_scene_metrics_v3 import Rule, pair_panel, soft_metrics
from ..experiments.constrained_replay import passes
from ..experiments.time_weight_scan import fold_id
from .time_cost_projection import per_person
from .time_weight_scan import aggregate_components, archived, repriced
from .v4_diagnostics import pair_order
from .v4_panels import restore_history


def outcomes(pairs, components, rule, alphas):
    """Physical grade ignores rescue and mitigation prices, but retains every safety gate."""
    by_weight = {a: repriced(pairs, components, a) for a in alphas}
    t0, e0, p0 = components["u0"]
    result = {}
    for arm in components:
        pair = pairs["u1" if arm == "u0" else arm]
        b, y = pair.baseline, pair.baseline if arm == "u0" else pair.action
        t, e, p = components[arm]
        if b.wes is None or y.wes is None or pair.physical is None:
            raise ValueError("Incomplete evaluation")
        grade, reasons = pair.classify(rule)
        if grade == "?" or abs(t + e + p - y.cost) > 1e-8:
            raise ValueError("Unresolved qualification or inconsistent components")
        physical = arm != "u0" and not (set(reasons) - {"rescue_cost", "mitigation_cost"})
        grades = {}
        for a, q in by_weight.items():
            if arm == "u0":
                grades[a] = ("fallback", False)
            else:
                grades[a] = (q[arm].classify(rule)[0], q[arm].harm)
        harm = arm != "u0" and (not pair.physical or (not b.violated and t > t0 + 1e-9))
        result[arm] = dict(
            action=arm,
            T0=t0,
            E0=e0,
            P0=p0,
            extra_T=t - t0,
            saved_E=e0 - e,
            extra_P=p - p0,
            phys=physical,
            hard=arm != "u0" and bool(pair.hard),
            harm=harm,
            gain=100 * (b.wes - y.wes),
            wes0=b.wes,
            wes=y.wes,
            duration=max((x[1] for x in b.events.values()), default=0.0)
            - max((x[1] for x in y.events.values()), default=0.0),
            event=bool(y.violated),
            base_event=bool(b.violated),
            grades=grades,
        )
    return result


def make_panel(history, raw, row, cfg, rule, alphas):
    orders = row["eval_orders"]
    held = [history.outcomes[i] for i in orders]
    panel = {}
    for j, world in enumerate(history.task.pool[: row["n"]]):
        w = world.world_id
        comp = {}
        for i, arm in enumerate(history.task.actions):
            values = [per_person(raw[f"{o}/{j}"][1][i], history.outcomes[o][w][arm].J) for o in orders]
            comp[arm] = tuple(map(mean, zip(*values, strict=True)))
        pairs = {a: pair_order(history.task, w, a, held, cfg["soft"]) for a in history.task.actions[1:]}
        panel[w] = outcomes(pairs, comp, rule, alphas)
    return panel


def score(x, axis, level, tol):
    active = x["action"] != "u0"
    t, e = x["extra_T"], x["saved_E"]
    if axis == "weighted":
        grade, harm = x["grades"][level]
        valid = grade in ("C1", "C2")
        met = True
    else:
        eligible = x["phys"]
        harm = x["harm"]
        met = passes(axis, level, t, e, tol)
        valid = eligible and met
    return dict(
        acted=active,
        ok=valid,
        failed=active and not valid,
        physical_fail=active and not x["phys"],
        missed_contract=active and not met,
        over=active and axis == "time_cap" and t > level + tol,
        short=active and axis == "exposure_floor" and e + tol < level,
        zero_gain=active and e <= tol,
        harm=harm,
        hard=x["hard"],
        extra_T=t,
        saved_E=e,
        extra_P=x["extra_P"],
        gain=x["gain"],
        duration=x["duration"],
        event=x["event"],
        base_cost=level * x["T0"] + x["E0"] + x["P0"] if axis == "weighted" else 0.0,
        credit=e if valid else 0.0,
        success_T=t if valid else 0.0,
    )


def totals(rows, axis, level):
    n = len(rows)

    def add(k):
        return sum(r[k] for r in rows)

    def avg(k):
        return add(k) / n

    result = {
        k: add(k)
        for k in (
            "acted",
            "ok",
            "failed",
            "physical_fail",
            "missed_contract",
            "over",
            "short",
            "zero_gain",
            "harm",
            "hard",
            "possible",
        )
    }
    result.update({k: avg(k) for k in ("extra_T", "saved_E", "extra_P", "credit", "gain", "duration")})
    ok, possible = result["ok"], result["possible"]
    if ok > possible or result["acted"] != ok + result["failed"]:
        raise ValueError("Unpaired counts")
    return dict(
        n=n,
        **result,
        svr=100 * avg("event"),
        success_pct=100 * ok / n,
        hit_pct=100 * ok / possible if possible else None,
        harm_pct=100 * result["harm"] / n,
        mean_success_T=add("success_T") / ok if ok else None,
        time_per_hit=add("extra_T") / ok if ok else None,
        saving_pct=100 * (add("saved_E") - level * add("extra_T") - add("extra_P")) / add("base_cost")
        if axis == "weighted"
        else None,
    )


def overlap(a, b):
    """Directly paired on identical successful held states; abstentions reported separately."""
    both = [(x, y) for x, y in zip(a, b, strict=True) if x["ok"] and y["ok"]]

    def difference(k):
        return mean(x[k] - y[k] for x, y in both) if both else None

    return dict(
        both=len(both),
        only_left=sum(z["ok"] for z in a) - len(both),
        only_right=sum(z["ok"] for z in b) - len(both),
        same=sum(x["action"] == y["action"] for x, y in both),
        left_cheaper=sum(x["extra_T"] < y["extra_T"] - 1e-9 for x, y in both),
        right_cheaper=sum(y["extra_T"] < x["extra_T"] - 1e-9 for x, y in both),
        delta_T=difference("extra_T"),
        delta_E=difference("saved_E"),
        delta_WES=difference("gain"),
    )


def formal_reference(panel, parts, p, one, rule, tax):
    """Ex post existence test only. No re-optimization of the formal methods."""
    setting = one["panels"]["fzm"]
    data = {}
    for hid, h in sorted(panel["histories"].items()):
        pairs = pair_panel(h["truth"], setting, soft_metrics(h["menu"], setting, tax))
        comp = aggregate_components(parts["truth"][hid], h["truth"])
        data[hid] = outcomes(pairs, comp, rule, p["axes"]["weighted"])
    for axis, levels in p["axes"].items():
        for level in levels:
            possible = {}
            for hid, actions in data.items():
                possible[hid] = [a for a, x in actions.items() if score(x, axis, level, p["tolerance"])["ok"]]
            yield dict(
                axis=axis,
                level=level,
                n=len(data),
                possible=sum(bool(a) for a in possible.values()),
                options=possible,
            )


def analyze(rows, p, one, cfg, panel, parts, banks, root):
    tables = defaultdict(list)
    rule = Rule(**cfg["thresholds"])
    tables["formal_opportunities"] = list(formal_reference(panel, parts, p, one, rule, cfg["tax"]))
    with ZipFile(root / p["reference_zip"]) as z:
        ref = {
            (r["bank"], int(r["pool"]), int(r["confirm"]), float(r["alpha"]), r["method"]): r
            for r in archived(z, "scored/development")
            if r["mode"] == "replay"
        }
    refdec = {fold_id(r): r for r in rows if r["axis"] == "weighted" and r["level"] == 1}
    hist = {}
    for bank, archive in banks.items():
        for part in archive:
            h = restore_history(bank, part)
            hist[bank, h.task.history_id] = h
    held = {}
    groups = defaultdict(dict)
    unadapted = defaultdict(list)
    logs = defaultdict(list)
    for row in rows:
        key = fold_id(row)
        bank, hid, n, r, s = key
        axis, level = row["axis"], row["level"]
        tag = dict(bank=bank, pool=n, confirm=r, axis=axis, level=level)
        fold = dict(history=hid, search=s)
        if key not in held:
            held[key] = make_panel(hist[bank, hid], parts[bank][hid], row, cfg, rule, p["axes"]["weighted"])
            for w, opts in held[key].items():
                for opt in opts.values():
                    tables["panel"].append(
                        dict(
                            bank=bank,
                            pool=n,
                            confirm=r,
                            **fold,
                            eval_orders=row["eval_orders"],
                            world=w,
                            **opt,
                        )
                    )
        marks = {}
        for w, opts in held[key].items():
            local = {a: score(y, axis, level, p["tolerance"]) for a, y in opts.items()}
            possible = any(y["ok"] for y in local.values())
            marks[w] = {a: dict(possible=possible, action=a, **y) for a, y in local.items()}
        for m, dec in row["decisions"].items():
            origin = refdec[key]["decisions"][m]
            ids = set(dec["ids"])
            if not ids <= marks.keys():
                raise ValueError("Decision outside pool")
            results = [opt[dec["action"] if w in ids else "u0"] for w, opt in marks.items()]
            if sum(y["acted"] for y in results) != len(ids):
                raise ValueError("Action set does not match coverage")
            step = dict(
                action=dec["action"],
                ids=dec["ids"],
                queries=len(dec["calls"]),
                search_q=dec["search_q"],
                confirm_q=dec["confirm_q"],
                changed=int(dec["action"] != origin["action"] or ids != set(origin["ids"])),
                queries_changed=int(dec["calls"] != origin["calls"]),
                conditional=int(dec["conditional"]),
            )
            tables["folds"].append(dict(**tag, **fold, method=m, **step, **totals(results, axis, level)))
            group = bank, n, r, axis, level
            groups[group].setdefault(m, []).extend(results)
            if axis != "weighted":
                initial_ids = set(origin["ids"])
                unadapted[group, m].extend(
                    opts[origin["action"] if w in initial_ids else "u0"] for w, opts in marks.items()
                )
                # Attribute misses to an unmeasured cell versus changes across seeds.
                paid = {(w, a) for w, a, _ in dec["calls"]}
                for w, y in zip(marks, results, strict=True):
                    if y["failed"]:
                        tables["exceptions"].append(
                            dict(
                                **tag,
                                **fold,
                                method=m,
                                world=w,
                                measured=(w, y["action"]) in paid,
                                excess_s=max(0.0, y["extra_T"] - level)
                                if axis == "time_cap"
                                else max(0.0, level - y["saved_E"]),
                                **y,
                            )
                        )
            logs[group, m].append(step)
    for group, d in groups.items():
        bank, n, r, axis, level = group
        tag = dict(bank=bank, pool=n, confirm=r, axis=axis, level=level)
        for m, xs in d.items():
            steps = logs[group, m]
            k = len(steps)
            if k != (6 if n != 12 else 30) or len(xs) != n * k:
                raise ValueError("Incomplete assessment")
            result = totals(xs, axis, level)
            if axis != "weighted":
                # A diagnostic only. The main comparison uses fresh searches exclusively.
                tables["original_rescored"].append(
                    dict(**tag, method=m, **totals(unadapted[group, m], axis, level))
                )
            if axis == "weighted":
                old = ref.pop((bank, n, r, level, m))
                for new, prior in (
                    ("ok", "qualified"),
                    ("harm", "harm"),
                    ("acted", "acted"),
                    ("saving_pct", "saving_pct"),
                    ("extra_T", "extra_T"),
                    ("gain", "gain"),
                    ("saved_E", "saved_E"),
                    ("duration", "duration"),
                    ("svr", "svr"),
                ):
                    if not math.isclose(result[new], float(old[prior]), abs_tol=1e-7):
                        raise ValueError(f"Mismatch with reference: {group} {m} {new}")
            aggr = {
                field: sum(step[field] for step in steps)
                for field in ("changed", "queries_changed", "conditional")
            }
            tables["results"].append(
                dict(
                    **tag, method=m, folds=k, **aggr, mean_queries=mean(z["queries"] for z in steps), **result
                )
            )
        for m, b in combinations(p["methods"], 2):
            tables["matched"].append(dict(**tag, left=m, right=b, **overlap(d[m], d[b])))
    if ref:
        raise ValueError("Missing weight setting")
    return tables
