"""Paired scoring of completed decisions. Never impute a cache miss as u0."""

import csv
import gzip
import hashlib
import io
import json
import lzma
import re
from collections import Counter, defaultdict
from dataclasses import replace
from math import comb, isclose
from statistics import mean
from zipfile import ZIP_DEFLATED, ZipFile, ZipInfo

from ..experiments import paper_b_p0 as base
from ..experiments import stage25_selection as st
from ..methods.assessment.paper_b_v2.interfaces import feature_hints
from ..methods.assessment.paper_b_v2.rkhs_socp_v4 import compare
from ..methods.assessment.paper_b_v2.sampling import maximin_latin_hypercube_worlds
from ..methods.assessment.paper_b_v2.selective import threshold
from ..provenance import digest, read, sha
from . import selective_replay as sc
from .v4_panels import adapter_for, branch, read_bank, restore_history, restore_task

GROUP = ("scene", "track", "budget", "method")
OK = {"C1", "C2"}


def csv_rows(source):
    return list(csv.DictReader(io.StringIO(source.decode("utf-8-sig"))))


def load_jobs(folder, expected):
    index = read(folder / "index.json")
    base.verify(folder, index)
    if len(index) != expected:
        raise ValueError("Incomplete jobs")
    return [read(folder / name) for name in index]


def source(ref, cfg, name):
    return read_bank(ref / "source", name, cfg["archive_sha256"][name])["parts"]


def calibrate(ref, cfg, stage):
    # One fixed arm per site, chosen BEFORE loading the validation outcomes.
    arm = {}
    table = []
    for site in stage["scenes"]:
        bank = site + "_ta_cal"
        parts = source(ref, cfg, bank)
        if len(parts) != 10:
            raise ValueError("Changed calibration split")
        count = defaultdict(Counter)
        for part in parts:
            h = restore_history(bank, part, 32)
            opts = sc.project(
                h,
                None,
                dict(axis="weighted", level=1, eval_orders=[0]),
                dict(
                    cfg, soft=stage["panels"][site]["soft"], thresholds=stage["anchor"]
                ),
            )
            for o in opts.values():
                for a, r in o.items():
                    count[a].update(
                        n=1,
                        hit=r["grade"] in OK,
                        harm=r["harm"] is True,
                        unknown=r["harm"] is None,
                    )
        arm[site] = min(
            count,
            key=lambda a: (-count[a]["hit"], count[a]["harm"] + count[a]["unknown"], a),
        )
        table.extend(
            dict(scene=site, action=a, chosen=a == arm[site], **v)
            for a, v in count.items()
        )
    return arm, table


def shared_threshold(task, calls, cells, arm, soft, rule):
    """Apply the existing one-sensor cut to the paired subset of the B4-Mitig sample.

    This is a re-read of its *search* ledger, never a fit to the evaluation order.
    Only two responses per sampled state enter the cut.
    """
    hints = feature_hints(adapter_for(task.scene_id), task)
    keys = [(w, a, s) for w, a, s in calls if a in ("u0", arm)]
    if len(keys) * 3 != len(calls) or not all(
        s == task.search_seeds[0] for w, a, s in keys
    ):
        raise ValueError("Incomplete six-arm design")
    return fit_threshold(task, keys, cells, arm, soft, rule, hints)


def fit_threshold(task, keys, cells, arm, soft, rule, hints):
    if len(keys) != len(set(keys)) or not all(
        s == task.search_seeds[0] and a in ("u0", arm) for w, a, s in keys
    ):
        raise ValueError("Unexpected fixed-arm query")
    grades = {}
    for w, a, s in keys:
        if a == arm:
            x = compare(task, a, [cells[w, "u0", s]], [cells[w, a, s]], soft)
            grades[w] = x.classify(rule)[0]
    if len(grades) * 2 != len(keys):
        raise ValueError("Unpaired fixed-arm query")
    best = threshold(task.pool, hints, grades, task.tau_cond)
    box = None
    action = "u0"
    if best:
        _, ids, name, (lo, hi), _ = best
        if len(ids) == len(task.pool):
            action = arm
        else:
            box = dict(
                action=arm,
                covered_world_ids=list(ids),
                thresholds={name: dict(lower=lo, upper=hi)},
            )
    return dict(action=action, conditional_thresholds=box), keys, grades


def legacy(assets, data):
    items = {}
    lookup = {}
    lens = {}
    for site, info in data.items():
        for track, methods in info["seals"].items():
            for name, (_, rows) in methods.items():
                for hid, b, q in rows:
                    lookup[site, track, b, name, hid] = q

    def key(row):
        site = {"夫子庙": "fzm", "梨泰院": "itw"}[row["场景"]]
        return site, row["噪声"], int(row.get("预算", row.get("预算上限"))), row["方法"]

    b5 = [
        r
        for r in csv_rows(
            (assets / "2026-12-19_Stage1_B5与B5Cert补充复评.csv").read_bytes()
        )
        if r["设施分级"] == "Tax-S" and r["评价规则"] == "M-Mitig"
    ]
    original = csv_rows((assets / "2026-12-18_Phase3双场景方法复核.csv").read_bytes())
    expected = csv_rows((assets / "2026-12-18_Stage1既有方法复评.csv").read_bytes())
    for row in original + b5:
        if row.get("口径", row.get("下发口径")) != st.CONDITIONAL:
            continue
        k = key(row)
        names = {hid[-2:]: hid for hid in data[k[0]]["truth_hashes"]}
        selected = {}
        for unit in filter(None, row["执行清单(星号为条件触发)"].split("、")):
            number, act, tr = re.fullmatch(r"(\d+) (u\w+)(\*?)", unit).groups()
            hid = names[number]
            if hid in selected:
                raise ValueError("Repeated execution")
            selected[hid] = (act, bool(tr))
        if len(selected) != int(row.get("执行段数", row.get("总执行"))):
            raise ValueError("Execution list mismatch")
        for hid in names.values():
            items[k + (hid,)] = (
                *selected.get(hid, ("u0", False)),
                lookup.get(k + (hid,), lookup.get((k[0], k[1], 0, k[3], hid))),
            )
    for r in expected + b5:
        if r["下发口径"] == st.CONDITIONAL:
            lens[key(r)] = r
    return items, lens


def pattern(sets):
    if not any(sets):
        return "A"
    if not all(sets):
        return "B"
    return "D" if set.intersection(*sets) else "C"


def truth(root, p, stage, data, tax="Tax-S"):
    path = root / p["source_stage1"]
    original = json.loads(gzip.decompress(path.read_bytes()))
    if (
        digest(original)
        != read(root / "config/experiments/presets/paper_b_qualification_replay.json")[
            "projection_sha256"
        ]
    ):
        raise ValueError("Changed truth")
    rule = st.modes(stage)["M-Mitig"]
    scores = {}
    for site, source_data in original.items():
        _, protocol, design = st._design(root, site)
        draw = (
            st.fuzimiao.hidden_truth_state
            if site == "fzm"
            else st.itaewon.hidden_truth_state
        )
        for hid, h in source_data["histories"].items():
            features = draw(design[hid], protocol, mode=data[site]["mode"])
            if digest(features) != data[site]["truth_hashes"][hid]:
                raise ValueError("Changed draw")
            panel = stage["panels"][site]
            soft = st.soft_metrics(h["menu"], panel, tax)
            pairs = st.pair_panel(h["truth"], panel, soft)
            grades = {a: x.classify(rule)[0] for a, x in pairs.items()}
            sets = []
            for w in h["worlds"]:
                risk = st.pair_panel([w], panel, soft)
                sets.append({a for a, x in risk.items() if x.classify(rule)[0] in OK})
            if len(sets) != 32 or (
                "?" in grades.values() and not OK.intersection(grades.values())
            ):
                raise ValueError("Ambiguous denominator")
            scores[site, hid] = (features, pairs, soft, rule, grades, pattern(sets))
    return scores


def score(
    meta,
    method,
    info,
    action,
    triggered,
    queries,
    search=None,
    confirm=None,
    issued=None,
):
    features, pairs, soft, rule, grades, kind = info
    row = dict(
        history_id=meta["history"],
        queries_used=queries,
        solver_wall_s=0,
        decision=dict(action=action, conditional_thresholds=None),
    )
    y = st._score(row, features, st.CONDITIONAL, pairs, soft, rule)
    b = next(iter(pairs.values())).baseline
    y.pop("solver_ms")
    y.pop("history_id")
    possible = bool(OK.intersection(grades.values()))
    acted = action != "u0"
    change = (
        100 * (b.wes - y["wes"]) if b.wes is not None and y["wes"] is not None else None
    )
    y.update(triggered=triggered)
    return dict(
        meta,
        method=method,
        kind=kind,
        possible=int(possible),
        best="C1" if "C1" in grades.values() else "C2" if possible else "-",
        choices=" ".join(a for a, g in grades.items() if g in OK),
        acted=int(acted),
        miss=int(possible and not acted),
        wrong=int(possible and acted and not y["EIR"]),
        false_act=int(not possible and acted),
        base_viol=int(b.violated),
        gain_pp=change,
        cond_hit=int(triggered and y["EIR"]),
        direct_hit=int(not triggered and y["EIR"]),
        issued=issued,
        search=search,
        confirm=confirm,
        **y,
    )


def validation(args, p, jobs, cfg, stage, training):
    assets = args.workspace / "doc/record/assets"
    folder = args.out / "input"
    with lzma.open(folder / "cells.json.xz") as f:
        data = json.load(f)
    if sha(folder / "cells.json.xz") != p["cells_sha256"]:
        raise ValueError("Search data changed")
    old, expected = legacy(assets, data)
    buf = lzma.decompress((folder / "stage25.csv.xz").read_bytes())
    if hashlib.sha256(buf).hexdigest() != p["stage25_csv_sha256"]:
        raise ValueError("Stage 2.5 changed")
    prior = {
        (r["scene"], r["tag"], r["history_id"], r["method"]): r
        for r in csv_rows(buf)
        if (r["tax"], r["mode"], r["delivery"]) == ("Tax-S", "M-Mitig", st.CONDITIONAL)
    }
    path = folder / "anchor.xz"
    if sha(path) != p["anchor_sha256"]:
        raise ValueError("Changed archived decisions")
    with lzma.open(path) as f:
        anchor = {
            (r["site"], r["tag"], r["history"], r["method"]): r for r in json.load(f)
        }
    diffs = []
    info = truth(args.workspace, p, stage, data)
    cached = {}
    tasks = {}
    for bank in p["validation"]:
        for part in source(args.reference, cfg, bank):
            t = restore_task(part["tasks"][0])
            tasks[part["tag"], t.history_id] = t
    rows, gaps, gates, checked = [], [], [], 0
    for j in jobs:
        site, track, hid, b = [j[k] for k in ("scene", "track", "history", "budget")]
        meta = dict(scene=site, track=track, history=hid, budget=b)
        state = info[site, hid]
        features = state[0]
        for method in sorted(data[site]["seals"][track].keys() | {"B5", "B5+Cert"}):
            a, tr, q = old[site, track, b, method, hid]
            rows.append(score(meta, method, state, a, tr, q))
        t = tasks[track, hid]
        raw = data[site]["cells"][track][hid]
        if (track, hid) not in cached:
            cached[track, hid] = {
                (t.pool[w].world_id, a, t.search_seeds[i]): branch(y)
                for i, w, a, y in raw
            }
        cells = cached[track, hid]
        arm = training[site]
        replay = j["decisions"]
        for method, d in replay.items():
            if method.startswith("fixed-") and method != "fixed-" + arm:
                continue
            name = "Fixed-reviewed" if method.startswith("fixed-") else method
            if "gap" in d:
                gaps.append(
                    dict(
                        meta,
                        method=name,
                        first_missing=str(d["gap"]),
                        reads=len(d["calls"]),
                    )
                )
                continue
            box = d["box"]
            dec = dict(action="u0" if box else d["action"], conditional_thresholds=box)
            a, tr = st._action(dec, features, st.CONDITIONAL)
            r = score(
                meta,
                name,
                state,
                a,
                tr,
                len(d["calls"]),
                d["search_q"],
                d["confirm_q"],
                int(bool(box)),
            )
            if b == 32 and not method.startswith("fixed-"):
                oldrow = prior[site, track, hid, method]
                saved = anchor[site, track, hid, method]
                decision = dict(
                    action=saved["action"], conditional_thresholds=saved["box"]
                )
                calls = saved["calls"]
                if len(calls) != len(set(map(tuple, calls))) or not all(
                    tuple(k) in cells for k in calls
                ):
                    raise ValueError("Invalid archived ledger")
                archived_a, archived_tr = st._action(decision, features, st.CONDITIONAL)
                q = len(calls)
                cut = (
                    q
                    if method in st.BASELINES
                    else sum(s == t.search_seeds[0] for w, x, s in calls)
                )
                original = score(
                    meta,
                    name,
                    state,
                    archived_a,
                    archived_tr,
                    q,
                    cut,
                    q - cut,
                    int(bool(saved["box"])),
                )
                if calls != d["calls"] or dec != decision:
                    change = next(
                        (
                            i
                            for i, k in enumerate(zip(calls, d["calls"]))
                            if k[0] != k[1]
                        ),
                        None,
                    )
                    diffs.append(
                        dict(
                            meta,
                            method=name,
                            archived=archived_a,
                            local=a,
                            first_differing_call=change + 1
                            if change is not None
                            else None,
                            archived_grade=original["grade"],
                            local_grade=r["grade"],
                            archived_cost=original["cost"],
                            local_cost=r["cost"],
                        )
                    )
                r = original
                for k in (
                    "action",
                    "triggered",
                    "grade",
                    "EIR",
                    "HAIR",
                    "viol",
                    "hard",
                    "queries",
                    "wes",
                    "cost",
                    "rdr",
                ):
                    if str(r[k]) != oldrow[k] and not (r[k] is None and not oldrow[k]):
                        if k in ("wes", "cost", "rdr") and isclose(
                            float(oldrow[k]), r[k], abs_tol=1e-9
                        ):
                            continue
                        raise ValueError((meta, name, k, r[k], oldrow[k]))
                checked += 1
            rows.append(r)
        group = replay["B4-Mitig"]
        if "gap" in group:
            gaps.append(
                dict(
                    meta,
                    method="Fixed-sample",
                    first_missing=str(group["gap"]),
                    reads=None,
                )
            )
        else:
            dec, keys, grades = shared_threshold(
                t, group["calls"], cells, arm, stage["panels"][site]["soft"], state[3]
            )
            a, tr = st._action(dec, features, st.CONDITIONAL)
            rows.append(
                score(
                    meta,
                    "Fixed-sample",
                    state,
                    a,
                    tr,
                    len(keys),
                    len(keys),
                    0,
                    int(bool(dec["conditional_thresholds"])),
                )
            )
            gates.append(
                dict(
                    meta,
                    method="Fixed-sample",
                    arm=arm,
                    keys=keys,
                    grades=grades,
                    **dec,
                )
            )
        # Same finite-pool design, buying only two measures per world.
        # The size follows the cap even if some of those keys are unavailable.
        design = maximin_latin_hypercube_worlds(t, min(len(t.pool), b // 2))
        keys = [
            (world.world_id, act, t.search_seeds[0])
            for world in design
            for act in ("u0", arm)
        ]
        missing = next((i for i, k in enumerate(keys) if k not in cells), None)
        if missing is not None:
            gaps.append(
                dict(
                    meta,
                    method="Fixed-pairs",
                    first_missing=str(keys[missing]),
                    reads=missing,
                )
            )
        else:
            dec, keys, grades = fit_threshold(
                t,
                keys,
                cells,
                arm,
                stage["panels"][site]["soft"],
                state[3],
                feature_hints(adapter_for(t.scene_id), t),
            )
            a, tr = st._action(dec, features, st.CONDITIONAL)
            rows.append(
                score(
                    meta,
                    "Fixed-pairs",
                    state,
                    a,
                    tr,
                    len(keys),
                    len(keys),
                    0,
                    int(bool(dec["conditional_thresholds"])),
                )
            )
            gates.append(
                dict(
                    meta, method="Fixed-pairs", arm=arm, keys=keys, grades=grades, **dec
                )
            )
        rows.append(score(meta, "Fixed-always", state, arm, False, 0, 0, 0, 0))
    # Regrade identical actions after changing only the bridge classification.
    other = truth(args.workspace, p, stage, data, "Tax-H")
    tax = []
    for x in rows:
        if x["scene"] == "fzm" and x["budget"] == 32:
            fields = {k: x[k] for k in ("scene", "track", "history", "budget")}
            tax.append(
                score(
                    fields,
                    x["method"],
                    other["fzm", x["history"]],
                    x["action"],
                    x["triggered"],
                    x["queries"],
                )
            )
    hard_summary = [dict(k, **aggregate(g)) for k, g in sc.by(tax, GROUP)]
    if len(rows) + len(gaps) != len(jobs) * 19:
        raise ValueError("Incomplete method grid")
    if checked != 368:
        raise ValueError("Incomplete anchor")
    n_checks = 0
    for key, part in sc.by(rows, GROUP):
        code = tuple(key[k] for k in GROUP)
        if code in expected:
            source_row = expected[code]
            for f, k in (
                ("EIR", "有效治理段数"),
                ("HAIR", "有害干预段数"),
                ("acted", "总执行"),
                ("EMR", "合规缓解(C2)"),
                ("viol", "实际全部越限段数"),
                ("hard", "实际硬越限段数"),
            ):
                if sum(x[f] for x in part) != int(source_row[k]):
                    raise ValueError((key, k))
            if (
                abs(
                    100 * mean(x["rdr"] for x in part)
                    - float(source_row["代价削减率逐段均值(%)↑"])
                )
                > 0.00001
            ):
                raise ValueError("Cost mismatch")
            n_checks += 1
    if n_checks != 308:
        raise ValueError(n_checks)
    return (
        rows,
        gaps,
        gates,
        diffs,
        hard_summary,
        dict(stage25_checks=checked, legacy_checks=n_checks),
    )


def trained_arm(training, held):
    # Same menu and pool size, all rotations of the evaluated history excluded.
    count = defaultdict(Counter)
    for hid, opts in training:
        if hid == held:
            continue
        for cell in opts.values():
            for arm, r in cell.items():
                count[arm].update(hit=r["grade"] in OK, adverse=r["harm"] is not False)
    if len(count) != 5:
        raise ValueError("No independent training menu")
    return min(count, key=lambda a: (-count[a]["hit"], count[a]["adverse"], a))


def development(args, p, jobs, cfg):
    rows, totals = [], []
    for key, group in sc.by(jobs, ("bank", "n", "scene")):
        bank = key["bank"]
        histories = {}
        for part in source(args.reference, cfg, bank):
            h = restore_history(bank, part, key["n"])
            histories[h.task.history_id] = h
        opts = {}
        for j in group:
            k = j["history"], j["search"]
            h = histories[k[0]]
            if k not in opts:
                opts[k] = sc.project(
                    h, None, dict(eval_orders=j["held"], axis="weighted", level=1), cfg
                )
        train = [(hid, y) for (hid, s), y in opts.items()]
        by_history = {hid: trained_arm(train, hid) for hid in histories}
        for b, batch in sc.by(group, ("budget",)):
            fold_rows = []
            for j in batch:
                hid = j["history"]
                h = histories[hid]
                t = h.task_for_order(j["search"])
                seed = h.native_seeds[j["search"]]
                if len({j["search"], j["confirm"], *j["held"]}) != 2 + len(j["held"]):
                    raise ValueError("Overlapping orders")
                choices = opts[hid, j["search"]]
                methods = j["decisions"].copy()
                sample = methods["B4-Mitig"]["calls"]
                arm = by_history[hid]
                cells = {(w, a, s): h.outcomes[j["search"]][w][a] for w, a, s in sample}

                t = replace(t, search_seeds=(seed,), certification_seeds=())
                dec, keys, _ = shared_threshold(
                    t, sample, cells, arm, cfg["soft"], st.Rule(**cfg["thresholds"])
                )
                box = dec["conditional_thresholds"]
                ids = (
                    box["covered_world_ids"]
                    if box
                    else list(choices)
                    if dec["action"] != "u0"
                    else []
                )
                methods["Fixed-sample"] = dict(
                    ids=ids,
                    action=arm if ids else "u0",
                    conditional=bool(box),
                    calls=keys,
                    search_q=len(keys),
                    confirm_q=0,
                )
                methods["u0"] = dict(
                    ids=[],
                    action="u0",
                    conditional=False,
                    calls=[],
                    search_q=0,
                    confirm_q=0,
                )
                for m, d in methods.items():
                    if "gap" in d:
                        raise ValueError("Unexpected incomplete rotation")
                    for i, (w, a, s) in enumerate(d["calls"]):
                        if (
                            s
                            != h.native_seeds[
                                j["search"] if i < d["search_q"] else j["confirm"]
                            ]
                        ):
                            raise ValueError("Invalid order")
                    r = sc.evaluate(d, choices)
                    r["false_act"] = sum(
                        sc.possibility(choices[w]) == "-" for w in d["ids"]
                    )
                    fold_rows.append(
                        dict(
                            key,
                            **b,
                            history=hid,
                            search_order=j["search"],
                            method=m,
                            chosen=arm if m == "Fixed-sample" else "",
                            **r,
                        )
                    )
            selected = {hid: sc.choose(fold_rows, hid) for hid in histories}
            selected_rows = [
                dict(x, method="Fixed-reviewed", chosen=x["method"][6:])
                for x in fold_rows
                if x["method"] == selected[x["history"]]
            ]
            if len(selected_rows) != len(batch):
                raise ValueError("Missing leave-one-history-out policy")
            rows.extend(fold_rows + selected_rows)
    for key, group in sc.by(rows, ("bank", "scene", "n", "budget", "method")):
        counts = {k: sum(r[k] for r in group) for k in (*sc.TOTAL, "false_act")}
        totals.append(
            dict(
                key,
                folds=len(group),
                **counts,
                mean_q=counts["queries"] / len(group),
                mean_confirm=counts["confirm_q"] / len(group),
                cost_increase_pct=100 * counts["delta_cost"] / counts["cost0"],
                gain_pp=counts["WES_pp"] / counts["states"]
                if counts["wes_n"] == counts["states"]
                else None,
            )
        )
    return rows, totals


def aggregate(rows):
    def avg(key):
        return (
            mean(r[key] for r in rows)
            if rows and all(r[key] is not None for r in rows)
            else None
        )

    keys = (
        "possible",
        "base_viol",
        "acted",
        "EIR",
        "ECR",
        "EMR",
        "HAIR",
        "viol",
        "hard",
        "miss",
        "wrong",
        "false_act",
        "direct_hit",
        "cond_hit",
        "triggered",
    )
    n = len(rows)
    totals = {k: sum(int(r[k]) for r in rows) for k in keys}
    if (
        totals["possible"] != totals["EIR"] + totals["miss"] + totals["wrong"]
        or totals["acted"] != totals["false_act"] + totals["wrong"] + totals["EIR"]
    ):
        raise ValueError("Opportunity partition")
    return dict(
        n=n,
        **totals,
        opportunity_hit_pct=100 * totals["EIR"] / totals["possible"]
        if totals["possible"]
        else None,
        false_act_pct=100 * totals["false_act"] / (n - totals["possible"])
        if n > totals["possible"]
        else None,
        harmful_upper95_pct=100 * st.binomial_upper(totals["HAIR"], n) if n else None,
        opportunity_C1=sum(r["best"] == "C1" for r in rows),
        opportunity_C2_only=sum(r["best"] == "C2" for r in rows),
        no_opportunity=n - totals["possible"],
        safe_base_act=sum(r["acted"] and not r["base_viol"] for r in rows),
        false_harm=sum(r["false_act"] and r["HAIR"] for r in rows),
        C1=totals["EIR"] - totals["EMR"],
        C2=totals["EMR"],
        gain_pp=avg("gain_pp"),
        mean_cost_increase_pct=-100 * avg("rdr") if rows else None,
        mean_q=avg("queries"),
        mean_search=avg("search"),
        mean_confirm=avg("confirm"),
        mean_unused=(rows[0]["budget"] - avg("queries"))
        if avg("queries") is not None
        else None,
        issued=sum(r["issued"] for r in rows)
        if all(r["issued"] is not None for r in rows)
        else None,
    )


def exact(w, losses):
    n = w + losses
    return min(1.0, 2 * sum(comb(n, k) for k in range(min(w, losses) + 1)) / (2**n))


def summaries(rows):
    summary, paired, strata, common = [], [], [], []
    for key, part in sc.by(rows, ("track", "budget")):
        for site in ("fzm", "itw", "both"):
            subset = [r for r in part if site == "both" or r["scene"] == site]
            by_method = {
                k["method"]: {r["history"]: r for r in g}
                for k, g in sc.by(subset, ["method"])
            }
            anchor = by_method["A5o"]
            all_hist = by_method["u0"]
            if len(all_hist) != {"fzm": 24, "itw": 22, "both": 46}[site]:
                raise ValueError("Missing denominator")
            for method, look in by_method.items():
                fields = dict(key, scene=site, method=method)
                missing = all_hist.keys() - look.keys()
                known = list(look.values())
                n_missing_possible = sum(all_hist[h]["possible"] for h in missing)
                summary.append(
                    dict(
                        fields,
                        missing=len(missing),
                        missing_possible=n_missing_possible,
                        success_upper=sum(r["EIR"] for r in known) + n_missing_possible,
                        harm_upper=sum(r["HAIR"] for r in known) + len(missing),
                        **aggregate(known),
                    )
                )
                if key["budget"] == 32:
                    for kind, g in sc.by(known, ["kind"]):
                        strata.append(dict(fields, **kind, **aggregate(g)))
                match = sorted(anchor.keys() & look.keys())
                if not match:
                    continue
                a, b = [anchor[h] for h in match], [look[h] for h in match]
                if method != "A5o":
                    harm_a = sum(
                        x["HAIR"] > y["HAIR"] for x, y in zip(a, b, strict=True)
                    )
                    harm_b = sum(
                        x["HAIR"] < y["HAIR"] for x, y in zip(a, b, strict=True)
                    )
                    joint = [
                        (x, y)
                        for x, y in zip(a, b, strict=True)
                        if x["EIR"] and y["EIR"]
                    ]
                    w = sum(x["EIR"] > y["EIR"] for x, y in zip(a, b, strict=True))
                    losses = sum(x["EIR"] < y["EIR"] for x, y in zip(a, b, strict=True))
                    paired.append(
                        dict(
                            fields,
                            n=len(match),
                            opp=sum(r["possible"] for r in a),
                            only_A5o=w,
                            only_other=losses,
                            only_A5o_harm=harm_a,
                            only_other_harm=harm_b,
                            harm_p_raw=exact(harm_a, harm_b),
                            joint_hits=len(joint),
                            joint_A5o_increase_pct=-100
                            * mean(x["rdr"] for x, y in joint)
                            if joint
                            else None,
                            joint_other_increase_pct=-100
                            * mean(y["rdr"] for x, y in joint)
                            if joint
                            else None,
                            p_raw=exact(w, losses),
                            **{"A5o_" + k: v for k, v in aggregate(a).items()},
                            **{"other_" + k: v for k, v in aggregate(b).items()},
                        )
                    )
    for key, part in sc.by(rows, ("track", "scene")):
        by_budget = {
            k["budget"]: {r["history"] for r in g if r["method"] == "A5o"}
            for k, g in sc.by(part, ["budget"])
        }
        cohort = set.intersection(*by_budget.values())
        for k, g in sc.by(
            [r for r in part if r["history"] in cohort], ("method", "budget")
        ):
            if len(g) == len(cohort):
                common.append(dict(key, **k, **aggregate(g)))
    return summary, paired, strata, common


def as_csv(rows):
    f = io.StringIO()
    if not rows:
        return b""
    out = csv.DictWriter(f, fieldnames=list(rows[0]), lineterminator="\n")
    out.writeheader()
    out.writerows(rows)
    return f.getvalue().encode("utf-8-sig")


def report(args, p, version):
    folder = args.out
    presets = args.workspace / "config/experiments/presets"
    cfg = read(presets / "paper_b_v4_replay.json")
    stage = read(presets / "paper_b_stage25_selection.json")
    old = read(presets / "paper_b_p0.json")
    base.verify(args.workspace, old["inputs"])
    base.verify(args.reference, old["cache"])
    arm, table = calibrate(args.reference, cfg, stage)
    dev = load_jobs(folder / "dev", 518)
    val = load_jobs(folder / "validation", 644)
    if any(r["version"] != version for r in dev + val):
        raise ValueError("Stale decision ledger")
    rows, gaps, gates, diffs, hard_summary, checks = validation(
        args, p, val, cfg, stage, arm
    )
    summary, paired, strata, common = summaries(rows)
    by_arm = defaultdict(set)
    for row in rows:
        by_arm[row["method"], row["track"], row["budget"]].add(row["history"])
    for row in gaps:
        if row["history"] in by_arm[row["method"], row["track"], row["budget"]]:
            raise ValueError("Missing key was scored")
    folds, totals = development(args, p, dev, cfg)
    target = folder / "results"
    target.mkdir(exist_ok=True)
    evidence = {"anchor.xz": (args.out / "input/anchor.xz").read_bytes()}
    for key, values in dict(
        calibration=table,
        hard_summary=hard_summary,
        history=rows,
        summary=summary,
        paired=paired,
        pattern=strata,
        common=common,
        gaps=gaps,
        anchor_differences=diffs,
        rotations=folds,
        rotation_summary=totals,
    ).items():
        evidence[key + ".csv"] = as_csv(values)
    for k, v in (
        ("sample_thresholds", gates),
        ("validation_decisions", val),
        ("rotation_decisions", dev),
    ):
        evidence[k + ".json"] = json.dumps(
            v, ensure_ascii=False, separators=(",", ":"), allow_nan=False
        ).encode()
    manifest = dict(
        protocol=p,
        checks=checks,
        native_runs=0,
        histories=46,
        tracks=2,
        rotation_jobs=len(dev),
        paired_history_jobs=len(val),
        replay_version=version,
        scoring_version=sha(__file__),
        fixed=arm,
        local_differences=len(diffs),
        missing=len(gaps),
        hashes={k: hashlib.sha256(buf).hexdigest() for k, buf in evidence.items()},
        sources={
            name: cfg["archive_sha256"][name]
            for name in p["dev"] + p["validation"] + ["itw_ta_cal", "fzm_ta_cal"]
        },
    )
    evidence["manifest.json"] = json.dumps(
        manifest, ensure_ascii=False, indent=2
    ).encode()
    with ZipFile(target / "results.zip", "w", ZIP_DEFLATED, compresslevel=9) as z:
        for name, buf in evidence.items():
            z.writestr(ZipInfo(name), buf, compress_type=ZIP_DEFLATED, compresslevel=9)
            if not name.endswith("_decisions.json"):
                (target / name).write_bytes(buf)
    with ZipFile(target / "results.zip") as z:
        if z.testzip() or any(
            hashlib.sha256(z.read(k)).hexdigest() != h
            for k, h in manifest["hashes"].items()
        ):
            raise ValueError("Results checksum")
    return {
        k: v for k, v in manifest.items() if k not in ("hashes", "sources", "protocol")
    }
