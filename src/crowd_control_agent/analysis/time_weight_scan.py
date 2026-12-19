"""Qualification, preference and action comparisons on paired Fuzimiao histories."""

from collections import Counter, defaultdict
import csv
from dataclasses import replace
from io import TextIOWrapper
from statistics import mean
from zipfile import ZipFile

from .qualification_structure import diagnose, holm, paired_test, ranking, single_axis, summarize, wilson
from .time_cost_projection import per_person, price
from .v4_diagnostics import pair_order
from .v4_panels import restore_history
from ..evaluation.open_scene_metrics_v3 import Rule, pair_panel, soft_metrics
from ..experiments.time_weight_scan import fold_id

ACTIVE = tuple(f"u{i}" for i in range(1, 6))


def aggregate_components(items, orders):
    """Average per-person components over native orders, not populations."""
    groups = defaultdict(list)
    for (seed, row), item in zip(items, orders, strict=True):
        if item["seed"] != seed:
            raise ValueError("Mispaired seed")
        for i, v in enumerate(row):
            a = f"u{i}"
            groups[a].append(per_person(v, item["actions"][a][0]))
    return {a: tuple(map(mean, zip(*group, strict=True))) for a, group in groups.items()}


def repriced(pairs, components, alpha, *, nominal=False):
    if alpha == 1:
        return pairs
    base = replace(pairs["u1"].baseline, cost=price(components["u0"], alpha))
    return {
        k: replace(
            p,
            baseline=base,
            action=replace(p.action, cost=price(components[k], alpha)),
            hurdle=p.hurdle / alpha if nominal else p.hurdle,
        )
        for k, p in pairs.items()
    }


def physical_choice(pairs, labels):
    """Two ex-post comparisons. Let C1/C2 compete on price, or prioritize C1."""
    eligible = [a for a, (g, _) in labels.items() if g in ("C1", "C2")]
    c1 = [a for a in eligible if labels[a][0] == "C1"]

    def best(arms):
        return min(arms, key=lambda a: (pairs[a].action.cost, a)) if arms else "u0"

    return best(eligible), best(c1 or eligible)


def execution(pairs, parts, action, rule):
    p = pairs["u1" if action == "u0" else action]
    b = p.baseline
    y = b if action == "u0" else p.action
    g = "fallback" if action == "u0" else p.classify(rule)[0]
    t, e, pen = parts["u0"]
    ta, ea, pa = parts[action]
    if b.wes is None or y.wes is None or g == "?" or (action != "u0" and p.harm is None):
        raise ValueError("Unresolved decision in Fuzimiao")
    return dict(
        action=action,
        grade=g,
        harm=action != "u0" and p.harm,
        baseline=b.cost,
        actual=y.cost,
        extra_T=ta - t,
        saved_E=e - ea,
        extra_P=pa - pen,
        WES_before=b.wes,
        WES_after=y.wes,
        event=y.violated,
        baseline_event=b.violated,
        longest_before=max((v[1] for v in b.events.values()), default=0.0),
        longest_after=max((v[1] for v in y.events.values()), default=0.0),
    )


def metrics(records, alpha):
    rs = list(records)
    n = len(rs)
    grades = Counter(r["grade"] for r in rs)
    hits = grades["C1"] + grades["C2"]
    harms = sum(r["harm"] for r in rs)

    def pct(num):
        return 100 * num / n

    def avg(k):
        return mean(r[k] for r in rs)

    before = avg("baseline")
    save = before - avg("actual")
    if abs(alpha * save - (avg("saved_E") - alpha * avg("extra_T") - avg("extra_P"))) > 1.0e-7:
        raise ValueError("Inconsistent weighted score")
    return dict(
        n=n,
        acted=n - grades["fallback"],
        c1=grades["C1"],
        c2=grades["C2"],
        qualified=hits,
        eir=pct(hits),
        harm=harms,
        hair=pct(harms),
        svr=100 * avg("event"),
        gain=100 * (avg("WES_before") - avg("WES_after")),
        duration=avg("longest_before") - avg("longest_after"),
        extra_T=avg("extra_T"),
        saved_E=avg("saved_E"),
        extra_P=avg("extra_P"),
        saved_weighted=alpha * save,
        saving_pct=100 * save / before,
        break_even=(avg("saved_E") - avg("extra_P")) / avg("extra_T") if avg("extra_T") > 0 else None,
    )


def summarize_cross(pool, labels):
    crossings = []
    for g in ("C1", "C2"):
        crossings.extend(ranking(pool, labels, ACTIVE, g)[2])
    return bool(crossings)


def history_row(hid, h, original, components, rule, alpha, origin, tables):
    pool = [repriced(q, c, alpha) for q, c in zip(original, components, strict=True)]
    stats, crossings, labels = diagnose(pool, rule, details=True)
    dwell = [q for q in single_axis(h["worlds"], pool, labels) if q["axis"] == "square_residual_dwell_s"]
    if len(dwell) != 1 or (dwell[0]["w1"], dwell[0]["w2"]) != (0, 5):
        raise ValueError("Unexpected hidden dwell pair")
    q = dwell[0]
    tables["dwell"].append(dict(alpha=alpha, history=hid, **q))
    stats.update(
        alpha=alpha,
        history=hid,
        any_switch=stats["category"] == "B",
        dwell_switch=q["changed"],
        dwell_any=q["any_solution"],
        dwell_cross=q["reversal"],
        dwell_comparable=q["comparable"],
        pairs_reversed=len(crossings),
    )
    strong = False
    for x in crossings:
        meaningful = x["relative_min"] <= -0.05 and x["relative_max"] >= 0.05
        strong |= meaningful
        tables["crossings"].append(dict(alpha=alpha, history=hid, strong=meaningful, **x))
    stats["strong"] = strong
    stats["cross_c1"] = any(x["grade"] == "C1" for x in crossings)
    stats["cross_c2"] = any(x["grade"] == "C2" for x in crossings)
    # Freeze all baseline grades to separate rank changes from new feasible options.
    prior = origin if origin is not None else labels
    stats["frozen_cross"] = summarize_cross(pool, prior)
    trade = [{a: ("C1" if g in ("C1", "C2") else "-", ()) for a, (g, _) in w.items()} for w in labels]
    _, n, items, _, _ = ranking(pool, trade, ACTIVE, "C1")
    stats.update(mixed_cross=bool(items), mixed_comparable=n > 0)
    nominal = [repriced(q, c, alpha, nominal=True) for q, c in zip(original, components, strict=True)]
    alternative = diagnose(nominal, rule)[0]
    stats.update(
        nominal_switch=alternative["switch"],
        nominal_cross=alternative["overlap_cross"],
        nominal_eligible=alternative["eligible"],
    )
    stats["new_eligible"] = stats["lost_eligible"] = stats["choice_changes"] = stats["price_changes"] = 0
    for w, (base, current, old, now) in enumerate(zip(original, pool, prior, labels, strict=True)):
        free, strict = physical_choice(current, now)
        prev, _ = physical_choice(base, old)
        frozen, _ = physical_choice(current, old)
        stats["choice_changes"] += free != prev
        stats["price_changes"] += frozen != prev
        for a, (grade, reason) in now.items():
            stats["new_eligible"] += old[a][0] == "-" and grade != "-"
            stats["lost_eligible"] += old[a][0] != "-" and grade == "-"
            tables["cells"].append(
                dict(
                    alpha=alpha,
                    history=hid,
                    world=w,
                    action=a,
                    grade=grade,
                    prior_grade=old[a][0],
                    reasons=reason,
                    price=current[a].action.cost,
                    base=current[a].baseline.cost,
                    physical=current[a].physical,
                    cheapest=free,
                    first_c1=strict,
                    base_cheapest=prev,
                    frozen_cheapest=frozen,
                )
            )
    tables["histories"].append(stats)
    return labels


def formal_panels(p, one, panel, parts, rule, tables):
    setting = one["panels"]["fzm"]
    truth = defaultdict(dict)
    for hid, h in sorted(panel["histories"].items()):
        soft = soft_metrics(h["menu"], setting, p["tax"])
        pool = [pair_panel([w], setting, soft) for w in h["worlds"]]
        components = [
            aggregate_components([r], [w]) for r, w in zip(parts["pool"][hid], h["worlds"], strict=True)
        ]
        base = pair_panel(h["truth"], setting, soft)
        values = aggregate_components(parts["truth"][hid], h["truth"])
        prior = None
        for a in p["weights"]:
            now = history_row(hid, h, pool, components, rule, a, prior, tables)
            if a == 1:
                prior = now
            group = repriced(base, values, a)
            labels = {k: v.classify(rule) for k, v in group.items()}
            best, first = physical_choice(group, labels)
            scores = {k: execution(group, values, k, rule) for k in ("u0", *ACTIVE)}
            for k, result in scores.items():
                t, e, pen = values[k]
                tables["truth"].append(
                    dict(
                        alpha=a,
                        history=hid,
                        **result,
                        T=t,
                        E=e,
                        P=pen,
                        cheapest=best,
                        first_c1=first,
                        reason=labels[k][1] if k != "u0" else (),
                    )
                )
            truth[a][hid] = scores, best, first
    return truth


def inference(p, tables, truth):
    before = sorted((x for x in tables["histories"] if x["alpha"] == 1), key=lambda x: x["history"])
    for alpha in p["weights"]:
        rows = sorted((x for x in tables["histories"] if x["alpha"] == alpha), key=lambda x: x["history"])
        if len(rows) != 24 or [x["history"] for x in rows] != [x["history"] for x in before]:
            raise ValueError("Unpaired history scan")
        stats = summarize(rows)
        for k in (
            "any_switch",
            "physical_switch",
            "hard_switch",
            "eligible_minority_3",
            "strong",
            "cross_c1",
            "cross_c2",
            "pairs_reversed",
            "dwell_switch",
            "dwell_any",
            "dwell_cross",
            "dwell_comparable",
            "mixed_cross",
            "mixed_comparable",
            "frozen_cross",
            "nominal_switch",
            "nominal_cross",
            "nominal_eligible",
            "new_eligible",
            "lost_eligible",
            "choice_changes",
            "price_changes",
            "grade_switch",
        ):
            stats[k] = sum(r[k] for r in rows)
        stats.update(
            truth_any=sum(b != "u0" for _, b, _ in truth[alpha].values()),
            truth_c2_best=sum(y[b]["grade"] == "C2" for y, b, _ in truth[alpha].values()),
        )
        tables["summary"].append(dict(alpha=alpha, **stats))
        for k in p["paired_family"]:
            x = [r[k] for r in rows]
            lo, hi = wilson(sum(x), len(x))
            rec = dict(alpha=alpha, metric=k, hits=sum(x), n=len(x), low=lo, high=hi)
            if alpha != 1:
                rec.update(paired_test([r[k] for r in before], x))
                tables["tests"].append(rec)
            tables["intervals"].append(rec.copy())
    holm(tables["tests"])


def read_csv(path):
    with path.open(encoding="utf-8-sig") as f:
        return list(csv.DictReader(f))


def archived(z, k):
    with z.open(k + ".csv") as f:
        return list(csv.DictReader(TextIOWrapper(f, encoding="utf-8-sig")))


def formal_methods(root, p, one, truth, tables):
    candidates = read_csv(root / one["decision_ledger"])
    candidates += [
        r
        for r in read_csv(next(root / k for k in p["files"] if "B5与" in k))
        if r["设施分级"] == p["tax"] and r["评价规则"] == p["mode"]
    ]
    plans = {}
    checks = {}
    for r in candidates:
        if r["场景"] != "夫子庙":
            continue
        key = (r["噪声"], int(r.get("预算上限", r.get("预算"))), r.get("口径", r.get("下发口径")), r["方法"])
        if key in plans:
            raise ValueError("Repeated decision")
        actions = {}
        for s in filter(None, r["执行清单(星号为条件触发)"].split("、")):
            i, arm = s.split()
            actions["fzm1-v" + i] = arm.rstrip("*")
        if len(actions) != int(r.get("执行段数", r.get("总执行"))) or not set(actions) <= truth[1].keys():
            raise ValueError("Incomplete fixed decisions")
        plans[key] = actions
        if "有效治理段数" in r:
            checks[key] = (int(r["有效治理段数"]), int(r["有害干预段数"]), float(r["代价削减率总量比(%)↑"]))
    with ZipFile(
        next(root / k for k in p["files"] if "_P0" in k).parent / "2026-12-18_Stage1双场景评分与核验数据.zip"
    ) as z:
        for r in archived(z, "methods"):
            if r["scene"] == "fzm" and r["tax"] == p["tax"] and r["mode"] == p["mode"]:
                checks[r["noise"], int(r["budget"]), r["delivery"], r["method"]] = (
                    int(r["EIR"]),
                    int(r["HAIR"]),
                    float(r["net"]) * 100,
                )
        data = {
            r["history"]: r
            for r in archived(z, "history")
            if r["scene"] == "fzm" and r["tax"] == p["tax"] and r["mode"] == p["mode"]
        }
        for row in tables["histories"]:
            if row["alpha"] != 1:
                continue
            d = data.pop(row["history"])
            for k in (
                "category",
                "switch",
                "comparable",
                "overlap_cross",
                "universal_cross",
                "common_cross",
                "top_switch",
                "eligible",
                "opportunities",
                "dwell_cross",
                "dwell_switch",
            ):
                if str(row[k]) != d[k]:
                    raise ValueError(f"Stage 1 mismatch {row['history']} {k}")
    if data or len(plans) != 392 or plans.keys() != checks.keys():
        raise ValueError("Missing formal histories or methods")
    for alpha, records in truth.items():
        for (noise, budget, delivery, m), plan in plans.items():
            samples = [ys[plan.get(h, "u0")] for h, (ys, _, _) in records.items()]
            result = metrics(samples, alpha)
            if alpha == 1:
                q, bad, net = checks[noise, budget, delivery, m]
                if (
                    result["qualified"] != q
                    or result["harm"] != bad
                    or abs(result["saving_pct"] - net) > 1e-4
                ):
                    raise ValueError(
                        f"Fixed decision mismatch {noise} {budget} {delivery} {m} {net} {result}"
                    )
            tables["methods"].append(
                dict(alpha=alpha, noise=noise, budget=budget, delivery=delivery, method=m, **result)
            )
        for name, i in (("min_price", 1), ("C1_first", 2)):
            samples = [part[0][part[i]] for part in records.values()]
            tables["opportunities"].append(dict(alpha=alpha, mode=name, **metrics(samples, alpha)))


def score_development(root, p, one, cfg, banks, parts, replays, rule, tables):
    hist = {}
    for bank, items in banks.items():
        for part in items:
            h = restore_history(bank, part)
            hist[bank, h.task.history_id] = h
    initial = {fold_id(row): row for row in replays if row["alpha"] == 1}
    totals = defaultdict(list)
    counts = defaultdict(Counter)
    setup = one["panels"]["fzm"]
    for orig in initial.values():
        h = hist[orig["bank"], orig["history"]]
        if h.task.epsilon_loss != setup["epsilon_loss"] or any(
            h.task.hurdles[k] != v for k, v in setup["hurdles"].items()
        ):
            raise ValueError("Changed dev hurdle")
    for row in replays:
        a = row["alpha"]
        key = fold_id(row)
        bank, hid, n, r, s = key
        h = hist[bank, hid]
        held = [h.outcomes[o] for o in row["eval_orders"]]
        tested = {}
        for j, world in enumerate(h.task.pool[:n]):
            w = world.world_id
            comps = {}
            for i, arm in enumerate(("u0", *ACTIVE)):
                values = [
                    per_person(parts[bank][hid][f"{o}/{j}"][1][i], h.outcomes[o][w][arm].J)
                    for o in row["eval_orders"]
                ]
                comps[arm] = tuple(map(mean, zip(*values, strict=True)))
            paired = {arm: pair_order(h.task, w, arm, held, cfg["soft"]) for arm in ACTIVE}
            scored = repriced(paired, comps, a)
            tested[w] = {arm: execution(scored, comps, arm, rule) for arm in ("u0", *ACTIVE)}
        for m, decision in row["decisions"].items():
            baseline = initial[key]["decisions"][m]
            for mode, d in (("fixed", baseline), ("replay", decision)):
                ids = set(d["ids"])
                if not ids <= tested.keys():
                    raise ValueError("Selected unknown world")
                effects = [opts[d["action"] if w in ids else "u0"] for w, opts in tested.items()]
                changed = baseline["action"] != d["action"] or set(baseline["ids"]) != ids
                slot = (bank, n, r, a, m, mode)
                totals[slot].extend(effects)
                query = d["search_q"] + d["confirm_q"]
                counts[slot].update(
                    folds=1, changed=int(changed), queries=query, conditional=int(d["conditional"])
                )
                tables["folds"].append(
                    dict(
                        bank=bank,
                        history=hid,
                        pool=n,
                        confirm=r,
                        search=s,
                        alpha=a,
                        method=m,
                        mode=mode,
                        action=d["action"],
                        ids=d["ids"],
                        proposal=d["grade"],
                        changed=changed,
                        queries=query,
                        **metrics(effects, a),
                    )
                )
    with ZipFile(next(root / k for k in p["files"] if "_P0" in k)) as z:
        prior = {(r["group"], r["method"]): r for r in archived(z, "score/frontier")}
    for slot, values in totals.items():
        bank, n, r, a, m, mode = slot
        count = counts[slot]
        y = metrics(values, a)
        if a == 1:
            old = prior[f"{bank}|n={n}|c={r}", m]
            for new, raw, sign in (
                ("acted", "covered", 1),
                ("c1", "c1", 1),
                ("c2", "c2", 1),
                ("harm", "harm", 1),
                ("gain", "gain", 1),
                ("saving_pct", "cost", -1),
            ):
                if abs(y[new] - sign * float(old[raw])) > 1e-7:
                    raise ValueError(f"P0 replay mismatch {slot} {new}")
        tables["development"].append(
            dict(
                bank=bank,
                pool=n,
                confirm=r,
                alpha=a,
                method=m,
                mode=mode,
                folds=count["folds"],
                changed=count["changed"],
                mean_queries=count["queries"] / count["folds"],
                conditional=count["conditional"],
                **y,
            )
        )


def analyze(root, p, one, cfg, panel, parts, banks, replays):
    rule = Rule(**one["anchor"])
    if one["anchor"] != cfg["thresholds"]:
        raise ValueError("Inconsistent grade thresholds")
    tables = defaultdict(list)
    truth = formal_panels(p, one, panel, parts, rule, tables)
    inference(p, tables, truth)
    formal_methods(root, p, one, truth, tables)
    score_development(root, p, one, cfg, banks, parts, replays, rule, tables)
    return tables
