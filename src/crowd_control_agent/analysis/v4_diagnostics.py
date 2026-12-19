"""Stage 2 diagnostics. No evaluation outcomes are passed to the method."""

from collections import Counter, defaultdict
from statistics import mean

import numpy as np

from .paper_b_v2_multi_order import MultiOrderReplay
from . import v4_closed
from .v4_panels import adapter_for, blind_task, restore_history, restore_task, branch, rotations
from ..evaluation.open_scene_metrics_v3 import Rule
from ..methods.assessment.paper_b_v2.interfaces import ObservationModel, feature_hints
from ..methods.assessment.paper_b_v2.physres_v4 import (
    posterior,
    designs,
    confirmation,
    screen,
    BASELINE,
    rectangle,
)
from ..methods.assessment.paper_b_v2.rkhs_socp_v4 import (
    LayeredModel,
    OriginalReadout,
    compare,
    split_margin,
    compress,
    outcome,
)
from ..methods.assessment.paper_b_v2.registry import builtin_method_registry
from ..experiments.track_a.phase3_core import plain


class Public:
    """Expose only precomputed public predictions. Check each world identity."""

    def __init__(self, task, macro):
        self._adapter = adapter_for(task.scene_id)
        self._task = task
        self._macro = macro
        for k in (
            "scene_id",
            "feature_names",
            "feature_bounds",
            "hurdles",
            "actions",
            "extract_feedback_signals",
            "build_verification_rule",
            "verifiable_feature_hints",
        ):
            setattr(self, k, getattr(self._adapter, k))

    def predict_macro(self, t, w, a):
        if t.pool != self._task.pool or t.history_id != self._task.history_id:
            raise ValueError("Macro pool mismatch")
        return self._macro[w.world_id][a]


def rates(model, observed):
    return [
        model.required(model.index[w, a], y) for (w, a, s), y in observed.items() if not outcome(y).missing
    ]


def calibrate(banks, cache, cfg):
    from ..experiments.v4_replay import get_macro

    table = []
    fit = {}
    for name, data in banks.items():
        if not name.endswith("_cal"):
            continue
        samples = {}
        scales = {}
        for part in data["parts"]:
            h = restore_history(name, part)
            t = h.task
            model = LayeredModel(t, get_macro(part["tasks"][0], cache), soft=cfg["soft"])
            obs = {(w, a, 0): y for w, row in h.outcomes[0].items() for a, y in row.items()}
            samples[t.history_id] = np.array(rates(model, obs))
            scales[t.history_id] = np.sqrt(model.kernels["H"].diagonal()).mean()
        if len(samples) != 10:
            raise ValueError("Expected ten training histories per scene")
        # Cellwise empirical coverage of both pre-query channels jointly, holding a full history out.
        values = {}
        for hid in list(samples) + ["all"]:
            train = np.concatenate([x for k, x in samples.items() if k != hid])
            radius = float(np.quantile(train, cfg["coverage"], method="higher"))
            if not 0 < radius <= 4:
                raise ValueError("Calibration out of supported range")
            values[hid] = radius
            if hid == "all":
                continue
            test = samples[hid]
            table.append(
                dict(
                    bank=name,
                    history=hid,
                    train_n=len(train),
                    n=len(test),
                    missing=192 - len(test),
                    radius=radius,
                    scale=radius / 2,
                    covered_old=int((test <= 2).sum()),
                    covered=int((test <= radius).sum()),
                    rkhs_width_old=4 * scales[hid],
                    rkhs_width=2 * radius * scales[hid],
                )
            )
        fit[t.scene_id] = values
    return table, fit


def pair_order(t, w, a, orders, soft):
    return compare(t, a, [o[w][BASELINE] for o in orders], [o[w][a] for o in orders], soft)


def screening(h, cfg):
    rule = Rule(**cfg["thresholds"])
    t = h.task
    hits = Counter()
    for w in t.pool:
        for a in t.actions[1:]:
            all_pair = pair_order(t, w.world_id, a, h.outcomes, cfg["soft"])
            g = all_pair.classify(rule)[0]
            hits["cells"] += 1
            hits["unknown"] += g == "?"
            if g not in ("C1", "C2"):
                continue
            hits[g] += 1
            failed = 0
            for order in h.outcomes:
                pair = pair_order(t, w.world_id, a, [order], cfg["soft"])
                hits["tests"] += 1
                failed += screen(pair, rule) == "-"
                hits["new_event"] += "new_event" in pair.worse
            hits["miss"] += failed
            hits["ever"] += failed > 0
    return {k: hits[k] for k in ("cells", "unknown", "C1", "C2", "tests", "miss", "new_event", "ever")}


def cost_errors(view, model, unused):
    # Future orders are read here only after all fitted decision data have been fixed.
    if not unused:
        return {}
    delta = []
    cost = []
    for (w, a), (y, b) in unused.items():
        i = model.index[w, a]
        cost.append(abs(y - view.j[i]))
        delta.append(abs(b - y - view.saving[i]))
    return dict(test_n=len(cost), abs_j=sum(cost), abs_saving=sum(delta))


def fixed(task, macro, cfg, obs, confirm, held=None, *, original=True):
    """Re-read the identical paid sample in all stages. Never buy a confirmation."""
    rule = Rule(**cfg["thresholds"])
    if (
        not obs
        or any(k[2] != task.search_seeds[0] for k in obs)
        or any(k[2] not in task.search_seeds[1:] for k in confirm)
    ):
        raise ValueError("Invalid fixed split")
    sensors = ObservationModel(tuple(feature_hints(adapter_for(task.scene_id), task)))
    pairs = {
        (w, a): compare(task, a, [obs[w, BASELINE, s]], [y], cfg["soft"])
        for (w, a, s), y in obs.items()
        if a != BASELINE
    }
    old = sum(p.action.violated is False and p.baseline.violated is False for p in pairs.values())
    counts = Counter(p.classify(rule)[0] for p in pairs.values())
    pos = [float(compress(split_margin(y, cfg["soft"])[1])) for y in obs.values()]
    output = []
    used = {(w, a) for w, a, s in obs}
    unused = {}
    if held:
        unused = {
            (w, a): (mean(o[w][a].J for o in held), mean(o[w][BASELINE].J for o in held))
            for w in macro
            for a in task.actions[1:]
            if (w, a) not in used
        }
    memo = {}
    for step in ("A1", "A2a", "A2b"):
        options = dict(soft=cfg["soft"], all_cost=step != "A1", uncap=step == "A2b")
        if original:
            model = OriginalReadout(task, macro, sample=next(iter(obs.values())), **options)
        else:
            model = LayeredModel(task, macro, **options)
        model = model.hypothetical_update(obs)
        if len(model.samples.get("delta", [])) != (old if step == "A1" else len(pairs)):
            raise ValueError("Lost or duplicated pairs")
        info = posterior(model, rule)
        choices = designs(model, rule, info, sensors, memo, exact=True, backup=True)
        # Breadth reference uses both registered confirmation seeds wherever available.
        seeds = task.search_seeds[1:3]
        verdicts = [confirmation(task, c, seeds, confirm, cfg["soft"], rule) for c in choices]
        verdict = next((v for v in ("pass", "pending", "reject") if v in verdicts), "none")
        lead = choices[0] if choices else None
        output.append(
            dict(
                step=step,
                readout="v3" if original else "HS",
                search=len(obs),
                review=len(confirm),
                pairs=len(pairs),
                n_j=len(model.samples.get("J", [])),
                n_delta=len(model.samples.get("delta", [])),
                c1=counts["C1"],
                c2=counts["C2"],
                unknown=counts["?"],
                clip_hits=sum(v > 0.35 for v in pos),
                max_soft=max(pos),
                s_mean=float(np.mean(info[0].s)),
                s_top=float(np.max(info[0].s)),
                s_groups=model.readout("S"),
                s_changed=sum(
                    v + model.prior[g][i] > 0.35 + 1e-10
                    for g in model.readout("S")
                    for i, v, _ in model.samples[g]
                ),
                prior_clip_hits=int((model.prior["S"] > 0.35).sum()) if step == "A2b" else None,
                candidate=lead.action if lead else "",
                grade=lead.grade if lead else "",
                size=len(lead.worlds) if lead else 0,
                verdict=verdict,
                ids=lead.worlds if lead else (),
                witnesses=lead.witnesses if lead else (),
                mean_saving=float(np.mean(info[0].saving[model.arms != BASELINE])),
                **cost_errors(info[0], model, unused),
            )
        )
    return output


def evaluate_choice(h, orders, action, ids, cfg):
    rule = Rule(**cfg["thresholds"])
    grades = Counter()
    for w in ids:
        pair = pair_order(h.task, w, action, orders, cfg["soft"])
        grades[pair.classify(rule)[0]] += 1
        grades["harm"] += pair.harm is True
        grades["duration"] += bool({"worse_longest", "worse_total"} & pair.worse)
        grades["missing"] += pair.harm is None
    return dict(
        covered=len(ids),
        qualified=grades["C1"] + grades["C2"],
        c1=grades["C1"],
        c2=grades["C2"],
        unknown=grades["?"],
        harm=grades["harm"],
        time_worse=grades["duration"],
        harm_unknown=grades["missing"],
        pure=bool(ids) and grades["C1"] + grades["C2"] == len(ids),
    )


def reference_coverage(task, held, action, cfg, rule, macro, public):
    """Observable upper opportunity after review. Unknown cases enter only the optimistic column."""
    sensor = ObservationModel(tuple(feature_hints(public, task)))
    g = {w: pair_order(task, w, action, held, cfg["soft"]).classify(rule)[0] for w in macro}

    def best(allowed):
        ids = {w for w, grade in g.items() if grade in allowed}
        box = rectangle(task, sensor, ids, {})
        return len(ids) if len(ids) == len(macro) else len(box[0]) if box else 0

    return dict(observable=best(("C1", "C2")), including_unknown=best(("C1", "C2", "?")))


def one_history(job):
    from ..experiments.v4_replay import get_macro

    bank, part, size, cache, cfg, fit = job
    tables = defaultdict(list)
    if "paid" in part:
        t = restore_task(part["tasks"][0])
        macro = get_macro(part["tasks"][0], cache)
        log = {(w, a, s): branch(row) for w, a, s, row in part["paid"]}
        if len(log) != len(part["paid"]) or len(log) > t.budget:
            raise ValueError("Broken charged ledger")
        obs = {k: y for k, y in log.items() if k[2] == t.search_seeds[0]}
        check = {k: y for k, y in log.items() if k[2] != t.search_seeds[0]}
        if len(obs) != part["n_search"]:
            raise ValueError("Broken search count")
        key = dict(bank=bank, history=t.history_id, tag=part["tag"])
        for row in fixed(t, macro, cfg, obs, check):
            tables["fixed"].append({**key, **row})
        for row in fixed(t, macro, cfg, obs, check, original=False):
            tables["split"].append({**key, **row})
        for a in t.actions[1:]:
            for (w, arm, s), y in obs.items():
                if arm == a:
                    pair = compare(t, a, [obs[w, BASELINE, s]], [y], cfg["soft"])
                    g, why = pair.classify(Rule(**cfg["thresholds"]))
                    tables["paid"].append(
                        dict(
                            **key,
                            w=w,
                            a=a,
                            seed=s,
                            baseline=pair.baseline.cost,
                            cost=y.J,
                            grade=g,
                            reasons=why,
                            old_delta=y.safe and obs[w, BASELINE, s].safe,
                        )
                    )
        if part["tag"] == "n15":
            model = LayeredModel(t, macro, soft=cfg["soft"])
            required = np.array(rates(model, obs))
            radius = fit[t.scene_id]["all"]
            indices = [model.index[w, a] for (w, a, _), y in obs.items() if not outcome(y).missing]
            scale = float(np.sqrt(model.kernels["H"].diagonal()[indices]).mean())
            tables["transfer"].append(
                dict(
                    **key,
                    radius=radius,
                    n=len(required),
                    missing=len(obs) - len(required),
                    covered=int((required <= radius).sum()),
                    covered_old=int((required <= 2).sum()),
                    rkhs_width=2 * radius * scale,
                    rkhs_width_old=4 * scale,
                )
            )
        return dict(tables)

    h = restore_history(bank, part, size)
    reg = builtin_method_registry(include_v3=True, include_v4=True)
    task = h.task
    radii = fit.get(task.scene_id, {})
    radius = radii.get(task.history_id, radii.get("all", 2.0))
    base = dict(
        bank=bank, track=h.track, history=task.history_id, n=len(task.pool), orders=len(h.native_seeds)
    )
    tables["screens"].append({**base, **screening(h, cfg)})
    rule = Rule(**cfg["thresholds"])
    for r in cfg["confirmation"]:
        if r == 2 and len(h.native_seeds) == 3:
            continue
        for s, c, e in rotations(len(h.native_seeds), r):
            htask = h.task_for_order(s)
            macro = get_macro(part["tasks"][s if h.order_tasks else 0], cache, size)
            public = Public(htask, macro)
            k = dict(**base, search=s, confirm=r, review_orders=c, eval_orders=e)
            held = [h.outcomes[i] for i in e]
            # Counterbalance the order of timed runs deterministically.
            methods = cfg["variants"]
            offset = (s + r + sum(map(ord, task.history_id))) % len(methods)
            for variant in methods[offset:] + methods[:offset]:
                replay = MultiOrderReplay(h, s, c, e)
                t = blind_task(replay.fold_task(cfg["budget"]))
                if variant == "A0":
                    result = reg.run_method(
                        "ours_physres_active_v3",
                        t,
                        public,
                        replay,
                        hierarchical_relaxation=True,
                        cond_coverage_rank=True,
                        confirmation_reps=2,
                    )
                else:
                    result = reg.run_method(
                        cfg["method_id"],
                        t,
                        public,
                        replay,
                        variant=variant,
                        soft=cfg["soft"],
                        rule=rule,
                        calibrated=radius,
                        focus_after=cfg["focus_after"],
                        focus_share=cfg["focus_share"],
                    )
                audit = replay.audit(result)
                diag = result.diagnostics
                calls = replay.calls
                n = audit["search_order_queries"]
                if (
                    len(calls) != len(set(calls))
                    or len(calls) != result.queries_used
                    or len(calls) > t.budget
                    or audit["eval_order_leaks"]
                    or n != diag["search_queries"]
                    or any((j < n) != (seed == replay.search_seed) for j, (_, _, seed) in enumerate(calls))
                ):
                    raise ValueError("Stream or price error")

                def get(keys):
                    return {(w, a, seed): h.outcomes[h.native_seeds.index(seed)][w][a] for w, a, seed in keys}

                obs = get(calls[:n])
                if variant == "A0":
                    for row in fixed(t, macro, cfg, obs, get(calls[n:]), held):
                        tables["dev_fixed"].append({**k, **row})
                    for row in fixed(t, macro, cfg, obs, get(calls[n:]), held, original=False):
                        tables["dev_split"].append({**k, **row})
                if variant == "A5":
                    predictions = v4_closed.predict(t, macro, obs, rule, radius, cfg)
                    tables["closed"].append({**k, **v4_closed.audit(t, predictions, held, cfg, rule)})
                    for a in task.actions[1:]:
                        tables["opportunities"].append(
                            dict(
                                **k,
                                action=a,
                                **evaluate_choice(h, held, a, macro, cfg),
                                **reference_coverage(t, held, a, cfg, rule, macro, public),
                            )
                        )
                hits = Counter()
                for w, a, seed in obs:
                    if a != BASELINE:
                        pair = compare(t, a, [obs[w, BASELINE, seed]], [obs[w, a, seed]], cfg["soft"])
                        g = pair.classify(rule)[0]
                        hits[g] += 1
                        hits["paired"] += 1
                thresholds = result.conditional_thresholds
                action = thresholds["action"] if thresholds else result.action
                covered = (
                    tuple(thresholds["covered_world_ids"])
                    if thresholds
                    else (tuple(macro) if action != BASELINE else ())
                )
                if covered and len(covered) / len(macro) < t.tau_cond:
                    raise ValueError("Coverage gate failed")
                plans = diag.get("proposals", ())
                total_base = sum(mean(o[w][BASELINE].J for o in held) for w in macro)
                net = 0.0
                for w in covered:
                    pair = pair_order(t, w, action, held, cfg["soft"])
                    grade, why = pair.classify(rule)
                    net += pair.baseline.cost - pair.action.cost
                    tables["exposures"].append(
                        dict(
                            **k,
                            variant=variant,
                            w=w,
                            action=action,
                            searched=(w, action, replay.search_seed) in obs,
                            reviewed=any(j == w and arm == action for j, arm, _ in calls[n:]),
                            grade=grade,
                            why=why,
                            harm=pair.harm,
                            base_j=pair.baseline.cost,
                            action_j=pair.action.cost,
                            before=sorted(pair.baseline.events),
                            after=sorted(pair.action.events),
                        )
                    )
                tables["folds"].append(
                    dict(
                        **k,
                        variant=variant,
                        total_base=total_base,
                        saved=net,
                        saving_fraction=net / total_base if total_base > 0 else None,
                        solver_s=result.wall_s,
                        radius=diag.get("radius", 2.0),
                        charged=len(calls),
                        search_q=n,
                        confirm_q=len(calls) - n,
                        paired=hits["paired"],
                        found_c1=hits["C1"],
                        found_c2=hits["C2"],
                        focused=diag.get("focused"),
                        proposed=bool(plans) if variant != "A0" else None,
                        attempts=diag.get("attempts", ()),
                        status=diag.get("status", diag.get("resolution_status")),
                        decision=action,
                        grade=diag.get("grade"),
                        conditional=bool(thresholds),
                        ids=covered,
                        eval_leaks=audit["eval_order_leaks"],
                        **evaluate_choice(h, held, action, covered, cfg),
                    )
                )
                tables["traces"].append(
                    dict(
                        **k,
                        variant=variant,
                        keys=calls,
                        blocks=diag.get("trace", ()),
                        proposals=plans,
                        thresholds=thresholds,
                    )
                )
    return plain(dict(tables))


def paired_tables(rows, variants):
    """One row per bank, N, review design and method. Never pool repeated rotations as independent histories."""
    reference = dict(zip(variants[1:6], variants[:5], strict=True))
    reference.update({"A5-lin": "A5", "A5-noLR": "A5"})
    grouped = defaultdict(lambda: defaultdict(dict))
    for r in rows:
        k = r["bank"], r["track"], r["n"], r["confirm"]
        fold = r["history"], r["search"]
        slot = grouped[k][r["variant"]]
        if fold in slot:
            raise ValueError("Duplicate rotation")
        slot[fold] = r
    summary = []
    pairs = []
    for (bank, track, n, reps), group in grouped.items():
        for v in variants:
            d = group[v]
            if set(d) != set(group["A5"]):
                raise ValueError("Missing comparison")
            cur = list(d.values())
            tag = dict(bank=bank, track=track, n=n, confirm=reps, variant=v)
            if v != "A0":
                ref = reference[v]
                for fold, row in d.items():
                    prev = group[ref][fold]
                    if (prev["eval_orders"], prev["review_orders"]) != (
                        row["eval_orders"],
                        row["review_orders"],
                    ):
                        raise ValueError("Inconsistent paired split")
                    pairs.append(
                        dict(
                            **tag,
                            history=fold[0],
                            search=fold[1],
                            ref=ref,
                            changed=(row["decision"], row["ids"]) != (prev["decision"], prev["ids"]),
                            speedup=prev["solver_s"] / row["solver_s"],
                            **{
                                "delta_" + k: row[k] - prev[k]
                                for k in (
                                    "search_q",
                                    "confirm_q",
                                    "covered",
                                    "qualified",
                                    "c1",
                                    "c2",
                                    "harm",
                                    "unknown",
                                    "pure",
                                    "saved",
                                    "solver_s",
                                )
                            },
                        )
                    )
            summary.append(
                dict(
                    **tag,
                    histories=len({r["history"] for r in cur}),
                    rotations=len(d),
                    mean_search=mean(r["search_q"] for r in cur),
                    mean_confirm=mean(r["confirm_q"] for r in cur),
                    proposals=sum(r["proposed"] for r in cur) if v != "A0" else None,
                    approved=sum(bool(r["covered"]) for r in cur),
                    conditional=sum(r["conditional"] for r in cur),
                    late=sum("late_candidate_unconfirmed" in r["attempts"] for r in cur),
                    mean_ms=1000 * mean(r["solver_s"] for r in cur),
                    mean_saving_fraction=mean(r["saving_fraction"] for r in cur)
                    if all(r["total_base"] for r in cur)
                    else None,
                    **{
                        k: sum(r[k] for r in cur)
                        for k in (
                            "pure",
                            "covered",
                            "qualified",
                            "c1",
                            "c2",
                            "harm",
                            "time_worse",
                            "unknown",
                            "harm_unknown",
                            "eval_leaks",
                        )
                    },
                )
            )
    return summary, pairs
