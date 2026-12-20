"""Offline attribution for the fixed-threshold controls. No native or remote entry point."""

import gzip
import hashlib
import json
import lzma
from collections import Counter, defaultdict
from dataclasses import replace
from math import ceil
from pathlib import Path
from zipfile import ZIP_DEFLATED, ZipFile, ZipInfo

from ..analysis import constrained_replay as contract
from ..analysis import fixed_failure as audit
from ..analysis import opportunity as source
from ..analysis import selective_replay as fixed
from ..analysis.time_cost_projection import per_person, price
from ..analysis.time_weight_scan import repriced
from ..analysis.v4_diagnostics import pair_order
from ..analysis.v4_panels import adapter_for, restore_history
from ..evaluation.open_scene_metrics_v3 import Rule
from ..methods.assessment.paper_b_v2 import physres_v4, selective, sampling
from ..methods.assessment.paper_b_v2.interfaces import feature_hints, ObservationModel
from ..methods.assessment.paper_b_v2.sampling import maximin_latin_hypercube_worlds
from ..provenance import read, sha, digest
from . import stage25_selection as stage
from . import constrained_replay as priced_search
from .constrained_replay import PaidContract, contract_rule

ID = "paper_b_fixed_failure"
G = audit.GROUP
OK = audit.OK
SAMPLE = "Fixed-sample"
PAIRS = "Fixed-pairs"
REVIEW = "Fixed-reviewed"


def require(ok, msg):
    if not ok:
        raise ValueError(msg)


def table(z, name):
    return source.csv_rows(z.read(name + ".csv"))


def checksums(root, p):
    paths = {k: root / v["path"] for k, v in p["inputs"].items()}
    for k, path in paths.items():
        require(sha(path) == p["inputs"][k]["sha256"], f"Changed source {k}")
    return paths


def gate_state(enabled, issued, status="", grades=None):
    if enabled:
        return "conditional" if issued else "direct"
    if issued:
        return "outside"
    if status == "reject":
        return "review_failed"
    if grades is not None:
        return (
            "fewer_than_two"
            if sum(g in OK for g in grades) < 2
            else "no_admissible_cut"
        )
    return "no_rule"


def static_input(orig):
    options = defaultdict(dict)
    for r in table(orig, "truth"):
        if r["mode"] != "M-Mitig":
            continue
        k = r["tax"], r["history"]
        options[k][r["action"]] = dict(
            grade=r["grade"],
            harm={"True": True, "False": False, "": None}[r["harm"]],
            reason=r["reasons"],
            cost_change=100 * (float(r["action_J"]) / float(r["baseline_J"]) - 1)
            if r["action_J"] and r["baseline_J"] and float(r["baseline_J"]) > 0
            else None,
            gain=100 * (float(r["baseline_wes"]) - float(r["action_wes"]))
            if r["baseline_wes"] and r["action_wes"]
            else None,
        )
    require(
        len(options) == 92 and all(len(x) == 5 for x in options.values()),
        "Incomplete truth panel",
    )
    return options


def add_ceiling(tables, meta, observations):
    opts, acts, ids = zip(*observations, strict=True)
    result, arms = audit.coverage(opts, opts[0].keys(), acts, ids)
    tables["capacity"].append(dict(meta, **result))
    for row in arms:
        tables["arm_capacity"].append(dict(meta, **row))


def check_gates(root, z, rows, gate_log, decisions, arms, protocol):
    """After decisions are sealed, check each B32 activation with the original draw."""
    anchors = {
        (r["tag"], r["history"]): r
        for r in json.loads(lzma.decompress(z.read("anchor.xz")))
        if r["method"] == "A5o"
    }
    result = []
    for site, scene in (("fzm", stage.fuzimiao), ("itw", stage.itaewon)):
        _, cfg, histories = stage._design(root, site)
        ids = {r["history"] for r in rows if r["scene"] == site}
        readings = {
            h: scene.hidden_truth_state(histories[h], cfg, mode=protocol["mode"])
            for h in ids
        }
        require(
            digest({h: digest(v) for h, v in readings.items()}) == protocol[site],
            "Changed validation readings",
        )
        for r in rows:
            m, h, tr = r["method"], r["history"], r["track"]
            if (
                r["scene"] != site
                or r["budget"] != "32"
                or m not in ("A5o", SAMPLE, PAIRS, REVIEW)
            ):
                continue
            if m == "A5o":
                record = anchors[tr, h]
            elif m == REVIEW:
                record = decisions[tr, h, 32]["fixed-" + arms[site]]
            else:
                record = gate_log[tr, h, 32, m]
            box = record.get("box") or record.get("conditional_thresholds")
            rule = dict(
                action="u0" if box else record["action"], conditional_thresholds=box
            )
            actual, triggered = stage._action(rule, readings[h], stage.CONDITIONAL)
            require(
                actual == r["action"] and int(bool(box)) == int(r["issued"]),
                "Different field activation",
            )
            if not box:
                continue
            for name, interval in box["thresholds"].items():
                value = readings[h][name]
                lo, hi = interval["lower"], interval["upper"]
                result.append(
                    dict(
                        scene=site,
                        track=tr,
                        history=h,
                        method=m,
                        arm=box["action"],
                        field=name,
                        lower=lo,
                        upper=hi,
                        value=value,
                        inside=int(lo <= value <= hi),
                        executed=int(triggered),
                    )
                )
    return result


def history_data(root, z, orig, paths, p, tables):
    outcomes = static_input(orig)
    arms = json.loads(z.read("manifest.json"))["fixed"]
    gate_log = {
        (r["track"], r["history"], r["budget"], r["method"]): r
        for r in json.loads(z.read("sample_thresholds.json"))
    }
    decisions = {
        (r["track"], r["history"], r["budget"]): r["decisions"]
        for r in json.loads(z.read("validation_decisions.json"))
    }
    cov = {
        (r["历史"], r["措施"]): r for r in source.csv_rows(paths["cover"].read_bytes())
    }
    rows = table(z, "history")
    tables["history_rules"] = check_gates(
        root, z, rows, gate_log, decisions, arms, p["readings"]
    )
    by_id = {(r["history"], r["track"], int(r["budget"]), r["method"]): r for r in rows}
    require(len(by_id) == len(rows), "Duplicate archived decision")
    for (hid, track, b, method), row in by_id.items():
        if method != "u0":
            continue
        site = row["scene"]
        arm = arms[site]
        a = by_id.get((hid, track, b, "A5o"))
        for tax in ["Tax-S", "Tax-H"] if b == 32 and site == "fzm" else ["Tax-S"]:
            meta = dict(
                sample="history",
                scene=site,
                size=32,
                track=track,
                tax=tax,
                axis="weighted",
                level=1,
                budget=b,
            )
            cells = outcomes[tax, hid]
            if b == 32 and track == "n15":
                require(a is not None, "Missing anchor")
                tables["_sites"][site, tax].append((cells, a["action"], (hid, 0)))
            for name in p["controls"]:
                f = by_id.get((hid, track, b, name))
                if f is None or a is None:
                    tables["incomplete"].append(
                        dict(
                            meta,
                            history=hid,
                            control=name,
                            missing_A5o=int(a is None),
                            missing_fixed=int(f is None),
                        )
                    )
                    continue
                approval = None
                if name != REVIEW:
                    log = gate_log[track, hid, b, name]
                    require(
                        log["arm"] == arm
                        and len(log["keys"]) == int(f["queries"]) <= b,
                        "Bad paired sample",
                    )
                    approval = list(log["grades"].values())
                    status = ""
                else:
                    status = decisions[track, hid, b]["fixed-" + arm]["status"]
                gate = gate_state(
                    f["action"] != "u0", f["issued"] == "1", status, approval
                )
                m = audit.match(cells, arm, f["action"], a["action"], gate)
                if tax == "Tax-S":
                    for old, which in [(a, "a"), (f, "f")]:
                        require(
                            m[which + "_hit"] == int(old["EIR"])
                            and m[which + "_harm"] == int(old["HAIR"]),
                            "Historical outcome mismatch",
                        )
                cover = cov[hid, arm]
                require(
                    cover["五次序等级(" + tax + ")"] == m["arm_grade"],
                    "Wrong arm grade",
                )
                tables["history"].append(
                    dict(
                        meta,
                        history=hid,
                        control=name,
                        a_gate=gate_state(a["action"] != "u0", a["issued"] == "1"),
                        f_queries=f["queries"],
                        a_queries=a["queries"],
                        arm_cost_pct=cells[arm]["cost_change"],
                        a_cost_pct=cells[a["action"]]["cost_change"]
                        if m["a_act"]
                        else 0.0,
                        measured_ok=sum(x in OK for x in approval)
                        if approval is not None
                        else None,
                        diagnostic_qualified=cover["o0合格状态数(共32)"]
                        if tax == "Tax-S" and track == "n15"
                        else None,
                        diagnostic_box=cover["o0单矩形最大纯覆盖数(未设下限)"]
                        if tax == "Tax-S" and track == "n15"
                        else None,
                        **m,
                    )
                )
    for (site, tax), obs in tables.pop("_sites").items():
        add_ceiling(
            tables,
            dict(
                sample="history",
                scene=site,
                size=32,
                tax=tax,
                axis="weighted",
                level=1,
                budget=32,
                track="n15",
            ),
            obs,
        )


def evaluate_cells(h, held, raw, cfg, axes):
    """All held responses are for scoring and ex-post ceilings only."""
    orders = [h.outcomes[i] for i in held]
    rule = Rule(**cfg["thresholds"])
    output = {a: {} for a in axes}
    for j, w in enumerate(h.task.pool):
        i = w.world_id
        pairs = {
            a: pair_order(h.task, i, a, orders, cfg["soft"]) for a in h.task.actions[1:]
        }
        if raw is not None:
            comp = {}
            for index, a in enumerate(h.task.actions):
                items = []
                for order in held:
                    seed, values = raw[f"{order}/{j}"]
                    require(seed == h.native_seeds[order], "Broken held cost alignment")
                    items.append(per_person(values[index], h.outcomes[order][i][a].J))
                comp[a] = tuple(
                    sum(vals) / len(items) for vals in zip(*items, strict=True)
                )
            physical = contract.outcomes(
                pairs, comp, rule, [k for axis, k in axes if axis == "weighted"]
            )
        for axis, level in axes:
            cells = output[axis, level][i] = {}
            state = (
                repriced(pairs, comp, level)
                if raw is not None and axis == "weighted"
                else pairs
            )
            for a, pair in state.items():
                x, y = pair.baseline, pair.action
                grade, why = pair.classify(rule)
                harm = pair.harm
                dt = de = None
                if raw is not None:
                    metrics = contract.score(physical[a], axis, level, 1e-9)
                    dt, de = metrics["extra_T"], metrics["saved_E"]
                    if axis != "weighted":
                        why = [
                            r
                            for r in why
                            if r not in ("rescue_cost", "mitigation_cost")
                        ]
                        if metrics["over"]:
                            why.append("time_cap")
                        if metrics["short"]:
                            why.append("exposure_floor")
                        if metrics["zero_gain"]:
                            why.append("no_exposure_gain")
                        grade = ("C2" if y.violated else "C1") if metrics["ok"] else "-"
                        harm = metrics["harm"]
                    require(
                        (grade in OK) == metrics["ok"] and harm == metrics["harm"],
                        "Inconsistent evaluation",
                    )
                cells[a] = dict(
                    grade=grade,
                    reason=" ".join(why),
                    harm=harm,
                    gain=100 * (x.wes - y.wes)
                    if x.wes is not None and y.wes is not None
                    else None,
                    dt=dt,
                    de=de,
                )
    return output


def fit(h, s, raw, arm, worlds, axis, level, cfg, contract_cfg):
    """Existing sensor threshold, charged once per action and sampled world."""
    seed = h.native_seeds[s]
    t = replace(h.task_for_order(s), search_seeds=(seed,), certification_seeds=())
    rule = Rule(**cfg["thresholds"])
    index = {w.world_id: i for i, w in enumerate(t.pool)}

    def priced(hid, w, a, requested):
        require(
            hid == t.history_id and requested == seed and a in ("u0", arm),
            "Illegal purchase",
        )
        y = h.outcomes[s][w][a]
        cs, value = raw[f"{s}/{index[w]}"]
        require(cs == requested, "Broken search cost alignment")
        return y, per_person(value[int(a[1:])], y.J)

    if axis != "weighted":
        disabled = contract_cfg["rescue_ratio_off"]
        stream = PaidContract(priced, axis, level, contract_cfg["tolerance"], disabled)
        rule = contract_rule(rule, axis, disabled)
    cells = {}
    for w in worlds:
        for a in ("u0", arm):
            if axis != "weighted":
                y = stream(t.history_id, w, a, seed)
            elif level == 1:
                y = h.outcomes[s][w][a]
            else:
                value, c = priced(t.history_id, w, a, seed)
                y = replace(value, J=price(c, level))
            cells[w, a, seed] = y
    require(len(cells) == 2 * len(worlds), "Repeated queries")
    hints = feature_hints(adapter_for(t.scene_id), t)
    dec, keys, grades = source.fit_threshold(
        t, list(cells), cells, arm, cfg["soft"], rule, hints
    )
    box = dec["conditional_thresholds"]
    activated = (
        box["covered_world_ids"]
        if box
        else list(index)
        if dec["action"] != "u0"
        else []
    )
    return dict(
        ids=activated,
        action=arm if activated else "u0",
        conditional=bool(box),
        box=box,
        calls=keys,
        status="fit",
        fit=list(grades.values()),
    )


def gates(record):
    issued = record["conditional"]
    status = record.get("status") or record.get("diagnostics", {}).get("status", "")
    return gate_state(False, issued, status, record.get("fit"))


def states(decision, choices):
    ids = set(decision["ids"])
    require(
        ids <= choices.keys() and len(ids) == len(decision["ids"]), "Invalid activation"
    )
    require(bool(ids) == (decision["action"] != "u0"), "Inconsistent activation")
    return {w: decision["action"] if w in ids else "u0" for w in choices}


def verify_counts(row, actions, opts, mode):
    metrics = [opts[w][a] for w, a in actions.items() if a != "u0"]
    keys = ("ok", "harm") if mode == "contract" else ("hit", "unsafe")
    require(
        (
            sum(x["grade"] in OK for x in metrics),
            sum(x["harm"] is True for x in metrics),
            len(metrics),
            sum(any(x["grade"] in OK for x in c.values()) for c in opts.values()),
        )
        == tuple(int(row[k]) for k in (*keys, "acted", "possible")),
        f"Outcome mismatch {mode}: {row['history']}",
    )
    if mode != "contract":
        require(
            sum(x["harm"] is None for x in metrics) == int(row["unknown_harm"]),
            "Missing harm mismatch",
        )


def box_counts(task, names, opts, arm):
    """Size before enforcing minimum support, with exact readings and tied points."""
    obs = ObservationModel(names)
    probe = replace(task, tau_cond=0.5 / len(task.pool))
    cache = {}
    sizes = []
    for accepted in (OK, OK | {"?"}):
        ids = frozenset(w for w, row in opts.items() if row[arm]["grade"] in accepted)
        if ids not in cache:
            box = physres_v4.point_box(probe, obs, ids) if ids else None
            covered = obs.guaranteed_triggers(task.pool, box) if box else set()
            require(covered <= ids, "Impure diagnostic box")
            cache[ids] = len(covered)
        sizes.append(cache[ids])
    return sizes


def control_trial(meta, opts, name, arm, fitted):
    """Score one fixed choice for the whole site, without cross-arm selection."""
    acted = states(fitted, opts)
    require(
        fitted["action"] in ("u0", arm) and len(fitted["calls"]) <= meta["budget"],
        "Wrong fixed trial",
    )
    outcomes = [opts[w][a] for w, a in acted.items() if a != "u0"]
    return dict(
        meta,
        control=name,
        arm=arm,
        queries=len(fitted["calls"]),
        acted=len(outcomes),
        hits=sum(r["grade"] in OK for r in outcomes),
        harm=sum(r["harm"] is True for r in outcomes),
        unknown_grade=sum(r["grade"] == "?" for r in outcomes),
        unknown_harm=sum(r["harm"] is None for r in outcomes),
        ids=json.dumps(fitted["ids"], separators=(",", ":")),
    )


def one_rotation(meta, h, search, opts, aa, policies, tables):
    names = tuple(feature_hints(adapter_for(h.task.scene_id), h.task))
    hints = {w.world_id: dict(w.features) for w in h.task_for_order(search).pool}
    ids = set(aa["ids"])
    aq = len(aa["calls"])
    require(aq <= meta["budget"], "Over budget")
    dynamic = states(aa, opts)
    truth = {k: v for k, v in meta.items() if k != "budget"}
    for w, cell in opts.items():
        tables["_capacity"][meta["budget"]].append(
            (cell, dynamic[w], (meta["history"], search))
        )
    if meta["budget"] == 32:
        pure = audit.support(h.task_for_order(search), opts, names)
        for arm, (lo, hi) in pure.items():
            box, optimistic = box_counts(h.task_for_order(search), names, opts, arm)
            require(lo <= box <= optimistic and hi <= optimistic, "Bad sensor nesting")
            tables["sensor_capacity"].append(
                dict(
                    truth,
                    arm=arm,
                    known_pure=lo,
                    optimistic_pure=hi,
                    pure_box=box,
                    optimistic_box=optimistic,
                    minimum=ceil(meta["size"] * h.task.tau_cond),
                    eligible=sum(v[arm]["grade"] in OK for v in opts.values()),
                )
            )
    for name, (arm, d) in policies.items():
        fixed_actions = states(d, opts)
        fset = set(d["ids"])
        require(len(d["calls"]) <= meta["budget"], "Over budget")
        if meta["budget"] == 32:
            tables["thresholds"].append(
                dict(
                    meta,
                    control=name,
                    arm=arm,
                    status=gates(d)
                    if not fset
                    else "conditional"
                    if d["conditional"]
                    else "direct",
                    q=len(d["calls"]),
                    calls=d["calls"],
                    box=d["box"],
                    a5o_arm=aa["action"],
                    a5o_ids=aa["ids"],
                )
            )
        for w, cell in opts.items():
            f_gate = gate_state(True, d["conditional"]) if w in fset else gates(d)
            a_gate = gate_state(True, aa["conditional"]) if w in ids else gates(aa)
            m = audit.match(cell, arm, fixed_actions[w], dynamic[w], f_gate)
            tables["states"].append(
                dict(
                    meta,
                    world=w,
                    control=name,
                    a_gate=a_gate,
                    f_queries=len(d["calls"]),
                    a_queries=aq,
                    **m,
                )
            )
            if meta["budget"] == 32 and (
                m["scope"] == "switch_required" or m["f_harm"] or m["a_harm"]
            ):
                tables["cases"].append(
                    dict(
                        meta, world=w, control=name, features=hints[w], panel=cell, **m
                    )
                )


def stable_key(r):
    return (
        r["bank"],
        int(r.get("n") if "pool" not in r else r["pool"]),
        r["history"],
        int(r["search"]),
        r["axis"],
        float(r["level"]),
    )


def rotation_data(z, s, c, p, paths, tables):
    cfg = read(paths["base"])
    ccfg = read(paths["contracts"])
    raw = json.loads(lzma.decompress(c.read("input/costs.json.xz")))["panels"]
    jobs = json.loads(z.read("rotation_decisions.json"))
    contracted = {
        stable_key(r): r
        for r in json.loads(gzip.decompress(c.read("evidence/traces.json.gz")))
        if r["confirm"] == 1
    }
    check = {
        stable_key(r): r
        for r in table(c, "scored/folds")
        if r["method"] == "A5o" and r["confirm"] == "1"
    }
    fixed_ledger = {
        stable_key(r): r
        for r in json.loads(gzip.decompress(s.read("evidence/traces.json.gz")))
        if r["confirm"] == 1
    }
    selections = {
        (r["bank"], int(r["n"]), r["history"], r["axis"], float(r["level"])): r[
            "method"
        ]
        for r in table(s, "scored/selection")
        if r["confirm"] == "1"
    }
    prior = {
        (
            r["bank"],
            int(r["n"]),
            r["history"],
            int(r["search_order"]),
            int(r["budget"]),
            r["method"],
        ): r
        for r in table(z, "rotations")
    }
    verified = Counter()
    for k, group in audit.grouped(jobs, ("bank", "scene", "n")):
        bank, site, n = k["bank"], k["scene"], k["n"]
        parts = json.loads(lzma.decompress(s.read(f"input/source/{bank}.json.xz")))[
            "parts"
        ]
        source_hash = hashlib.sha256(s.read(f"input/source/{bank}.json.xz")).hexdigest()
        require(source_hash == cfg["archive_sha256"][bank], "Changed development data")
        if site == "fzm":
            require(
                source_hash
                == hashlib.sha256(c.read(f"input/{bank}.json.xz")).hexdigest(),
                "Different panel",
            )
        histories = {}
        for part in parts:
            h = restore_history(bank, part, n)
            histories[h.task.history_id] = h
        axes = (
            [(x, v) for x, vs in ccfg["axes"].items() for v in vs]
            if site == "fzm"
            else [("weighted", 1)]
        )
        assessments = {}
        for j in group:
            hid, search = j["history"], j["search"]
            if (hid, search) in assessments:
                continue
            require(
                len({search, j["confirm"], *j["held"]}) == len(j["held"]) + 2,
                "Order contamination",
            )
            assessments[hid, search] = evaluate_cells(
                histories[hid], j["held"], raw.get(bank, {}).get(hid), cfg, axes
            )
        for axis, level in axes:
            options = {
                (hid, search): x[axis, level]
                for (hid, search), x in assessments.items()
            }
            train = [(hid, v) for (hid, search), v in options.items()]
            chosen = {hid: source.trained_arm(train, hid) for hid in histories}
            core = (axis, level) == ("weighted", 1)
            info = dict(
                sample="rotation",
                scene=site,
                size=n,
                tax="Tax-S",
                axis=axis,
                level=level,
            )
            tables["_capacity"] = defaultdict(list)
            for j in group:
                b, hid, search = j["budget"], j["history"], j["search"]
                if b != 32 and not core:
                    continue
                h = histories[hid]
                opts = options[hid, search]
                idx = bank, n, hid, search
                key = idx + (axis, level)
                meta = dict(
                    info, history=hid, search=search, track="rotation", budget=b
                )
                if core:
                    aa = j["decisions"]["A5o"]
                    verify_counts(
                        prior[idx + (b, "A5o")], states(aa, opts), opts, "base"
                    )
                    verified["base_A5o"] += 1
                else:
                    aa = contracted[key]["decisions"]["A5o"]
                if b == 32 and site == "fzm":
                    prev = contracted[key]
                    require(
                        prev["eval_orders"] == j["held"]
                        and prev["review_orders"] == [j["confirm"]],
                        "Wrong rotation",
                    )
                    verify_counts(check[key], states(aa, opts), opts, "contract")
                    verified["constrained_A5o"] += 1
                arm = chosen[hid]
                policies = {}
                for name, count in ((SAMPLE, b // 6), (PAIRS, b // 2)):
                    points = design(n, count, h.task_for_order(search))
                    # Hold each arm separately through all test histories. Never
                    # use these hindsight comparisons to select the LOHO control.
                    fitted = {}
                    for choice in h.task.actions[1:] if b == 32 else [arm]:
                        trial = fit(
                            h,
                            search,
                            raw.get(bank, {}).get(hid),
                            choice,
                            points,
                            axis,
                            level,
                            cfg,
                            ccfg,
                        )
                        fitted[choice] = trial
                        if b == 32:
                            require(len(trial["calls"]) <= b, "Over budget")
                            tables["arm_trials"].append(
                                control_trial(meta, opts, name, choice, trial)
                            )
                    d = fitted[arm]
                    if name == SAMPLE:
                        expected = tuple(
                            x[0]
                            for x in j["decisions"]["B4-Mitig"]["calls"]
                            if x[1] == "u0"
                        )
                        require(points == expected, "Different group design")
                    policies[name] = arm, d
                if core:
                    chosen_review = prior[idx + (b, REVIEW)]["chosen"]
                    policies[REVIEW] = (
                        chosen_review,
                        j["decisions"]["fixed-" + chosen_review],
                    )
                elif key in fixed_ledger:
                    m = selections[bank, n, hid, axis, level]
                    policies[REVIEW] = m[6:], fixed_ledger[key]["decisions"][m]
                if b == 32 and REVIEW in policies:
                    if not core:
                        require(
                            fixed_ledger[key]["eval_orders"] == j["held"]
                            and fixed_ledger[key]["review_orders"] == [j["confirm"]],
                            "Unaligned review",
                        )
                    frozen = (j if core else fixed_ledger[key])["decisions"]
                    for choice in h.task.actions[1:]:
                        label = "fixed-" + choice
                        trial = frozen[label]
                        if core:
                            verify_counts(
                                prior[idx + (b, label)],
                                states(trial, opts),
                                opts,
                                "base",
                            )
                        tables["arm_trials"].append(
                            control_trial(meta, opts, REVIEW, choice, trial)
                        )
                if core:
                    for name in (SAMPLE, REVIEW):
                        logged = prior[idx + (b, name)]
                        a, d = policies[name]
                        require(
                            a == logged["chosen"]
                            and len(d["calls"]) == int(logged["queries"]),
                            "Different fixed control",
                        )
                        verify_counts(logged, states(d, opts), opts, "base")
                        verified[name] += 1
                one_rotation(meta, h, search, opts, aa, policies, tables)
            for budget, group_obs in tables.pop("_capacity").items():
                add_ceiling(
                    tables, dict(info, budget=budget, track="rotation"), group_obs
                )
    require(
        verified
        == dict(base_A5o=518, constrained_A5o=966, **{REVIEW: 518, SAMPLE: 518}),
        "Incomplete audit",
    )
    return dict(verified)


def design(n, count, task):
    return tuple(
        w.world_id for w in maximin_latin_hypercube_worlds(task, min(count, n))
    )


def collect(root, p, paths):
    tables = defaultdict(list)
    tables["_sites"] = defaultdict(list)
    with (
        ZipFile(paths["opportunity"]) as z,
        ZipFile(paths["truth"]) as orig,
        ZipFile(paths["selective"]) as s,
        ZipFile(paths["constraints"]) as c,
    ):
        history_data(root, z, orig, paths, p, tables)
        checks = rotation_data(z, s, c, p, paths, tables)
    for key, trials in audit.grouped(tables["arm_trials"], G + ("control", "arm")):
        stats = {
            k: sum(r[k] for r in trials)
            for k in (
                "queries",
                "acted",
                "hits",
                "harm",
                "unknown_grade",
                "unknown_harm",
            )
        }
        tables["arm_gates"].append(dict(key, decisions=len(trials), **stats))
    for sample in ("history", "states"):
        rows = tables[sample]
        for grouping, name in [
            (("control",), "summary"),
            (("control", "history"), "by_history"),
            (("control", "scope"), "by_scope"),
            (("control", "failure"), "by_failure"),
        ]:
            for key, matched in audit.grouped(rows, G + grouping):
                tables[name].append(dict(key, **audit.summarize(matched)))
        if sample == "history":
            for key, matched in audit.grouped(
                rows, tuple(k for k in G if k != "scene") + ("control",)
            ):
                if key["tax"] != "Tax-S":
                    continue
                tables["summary"].append(
                    dict(key, scene="both", **audit.summarize(matched))
                )
    return tables, checks


def command(args, p):
    require(
        args.stage in ("plan", "evaluate", "verify", "report")
        and p["simulation"] is False
        and p["id"] == p["benchmark"] == ID
        and p["budgets"] == [12, 16, 24, 32, 48, 64, 96]
        and p["controls"] == [SAMPLE, PAIRS, REVIEW]
        and p["primary"]
        == dict(noise="n15", budget=32, tax="Tax-S", rule="M-Mitig", confirm_orders=1),
        "Fixed comparison is archive-only",
    )
    require(
        all(
            getattr(args, k, None) is None
            for k in (
                "config",
                "reference",
                "workers",
                "assessment",
                "policy",
                "initializer",
                "dispatch_config",
                "frozen_workspace",
            )
        ),
        "No overrides for the matched analysis",
    )
    paths = checksums(args.workspace, p)
    if args.stage == "plan":
        return dict(protocol=p, native_runs=0)
    require(args.out is not None, "Provide a separate output path")
    target = args.out / ID
    filename = target / "fixed_failure.zip"
    versions = {
        x.parent.name + "/" + x.name: sha(x)
        for x in (
            Path(__file__),
            Path(audit.__file__),
            Path(source.__file__),
            Path(fixed.__file__),
            Path(contract.__file__),
            Path(priced_search.__file__),
            Path(physres_v4.__file__),
            Path(selective.__file__),
            Path(sampling.__file__),
            Path(stage.__file__),
        )
    }
    if args.stage == "evaluate":
        tables, checks = collect(args.workspace, p, paths)
        target.mkdir(parents=True, exist_ok=True)
        files = {}
        for k, v in tables.items():
            if k in ("cases", "thresholds"):
                files[k + ".json"] = json.dumps(
                    v, allow_nan=False, separators=(",", ":"), ensure_ascii=False
                ).encode()
            else:
                files[k + ".csv"] = source.as_csv(v)
        meta = dict(
            protocol=p,
            checks=checks,
            counts={k: len(v) for k, v in tables.items()},
            code=versions,
            native_runs=0,
            hashes={k: hashlib.sha256(v).hexdigest() for k, v in files.items()},
        )
        files["manifest.json"] = json.dumps(meta, ensure_ascii=False, indent=2).encode()
        with ZipFile(filename, "w") as z:
            for k, buf in files.items():
                z.writestr(ZipInfo(k), buf, compress_type=ZIP_DEFLATED, compresslevel=6)
    with ZipFile(filename) as z:
        data = json.loads(z.read("manifest.json"))
        require(
            data["protocol"] == p and data["code"] == versions and z.testzip() is None,
            "Changed release",
        )
        for k, h in data["hashes"].items():
            require(hashlib.sha256(z.read(k)).hexdigest() == h, "Changed table")
        if args.stage == "report":
            from ..analysis.fixed_failure_view import render

            output = target / "fixed_failure.html"
            output.write_text(render(z), encoding="utf-8")
            return dict(native_runs=0, path=str(output), archive_sha256=sha(filename))
    return dict(
        native_runs=0, checks=data["checks"], rows=data["counts"], path=str(filename)
    )
