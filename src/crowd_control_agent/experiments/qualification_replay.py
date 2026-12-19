"""Stage 1: paired comparisons on sealed Track A outcomes only."""

from collections import Counter, defaultdict
import csv
from dataclasses import replace
from functools import lru_cache
import gzip
from io import StringIO
from itertools import product
import json
from math import comb, isclose
from pathlib import Path
from statistics import mean, median, quantiles

from ..analysis.qualification_structure import (
    diagnose,
    holm,
    paired_test,
    single_axis,
    summarize,
    wilson,
)
from ..analysis.track_a_projection import project
from ..evaluation.open_scene_metrics_v3 import Rule, pair_panel, soft_metrics
from ..provenance import digest, freeze, read, sha


def modes(cfg):
    rule = Rule(**cfg["anchor"])
    return {
        "M-Strict-Inf": replace(rule, rescue=None, allow_relief=False),
        "M-Strict-Cap": replace(rule, allow_relief=False),
        "M-Mitig": rule,
        "C1-Inf+C2": replace(rule, rescue=None),
    }


def rows(path):
    with path.open(encoding="utf-8-sig", newline="") as stream:
        return list(csv.DictReader(stream))


def require(ok, message):
    if not ok:
        raise ValueError(message)


def validate(data, cfg, root):
    require(
        set(data) == set(cfg["panels"]) == {"fzm", "itw"}, "Unexpected bank selection"
    )
    registered = {(r["历史"], r["措施"]): r for r in rows(root / cfg["truth_pairs"])}
    verified = 0
    for scene, bank in data.items():
        setup = cfg["panels"][scene]
        require(
            all(setup[k] == bank[k] for k in ("pool", "truth")),
            "Changed projection source",
        )
        preset = read(root / "config/experiments/presets" / (scene + "_ta_val.json"))
        protocol = read(root / preset["protocol"])
        require(
            protocol["tau_cond"] == 0.2
            and setup["epsilon_loss"]
            == protocol.get("special", {})
            .get("main_comparison", {})
            .get("epsilon_loss", 0.0),
            "Changed loss or coverage threshold",
        )
        hurdles = {
            a["id"]: a["activation_hurdle"]
            for a in read(root / preset["scene_config"])["actions"]
            if a["id"] != "u0"
        }
        require(hurdles == setup["hurdles"], "Activation hurdle mismatch")
        require(
            len(bank["histories"]) == (24 if scene == "fzm" else 22),
            "Wrong history count",
        )
        for hid, h in bank["histories"].items():
            ws, refs = h["worlds"], h["truth"]
            require(
                len(ws) == 32
                and len(refs) == 5
                and all(len(w["features"]) == 5 for w in ws),
                f"Incomplete {hid}",
            )
            seeds = {w["seed"] for w in ws}
            require(
                len(seeds) == 1 and not seeds.intersection(w["seed"] for w in refs),
                f"Seed leak {hid}",
            )
            soft = soft_metrics(h["menu"], setup, "Tax-S")
            truth = pair_panel(refs, setup, soft)
            for a, pair in truth.items():
                r = registered[hid, a]
                require(hurdles[a] == float(r["启用门槛"]), "Wrong hurdle")
                for key, outcome, col in (
                    ("u0", pair.baseline, "现状"),
                    (a, pair.action, "措施"),
                ):
                    gold = h["facts"][key]
                    require(
                        isclose(outcome.cost, gold["cost"], abs_tol=1e-7)
                        and outcome.violated == gold["violated"]
                        and (key == "u0" or outcome.effective == gold["effective"])
                        and abs(outcome.cost - float(r[col + "J"])) < 0.00001,
                        f"Truth audit mismatch {hid}/{key}",
                    )
                    if outcome.wes is not None:
                        require(
                            abs(100 * outcome.wes - float(r[col + "WES(%)"])) < 0.00001,
                            "WES mismatch",
                        )
                verified += 1
    require(verified == len(registered) == 230, "Incomplete paired truth ledger")


def original(h):
    profile = h["coverage"]
    any_rate = profile["p_any_int_eligible"]
    full = profile["max_int_eligible_rate"] == 1
    return dict(
        original_class="A"
        if not any_rate
        else "B"
        if any_rate < 1
        else "D"
        if full
        else "C",
        original_switch=any(
            0 < r < 1 for r in profile["per_action_eligible_rate"].values()
        ),
        original_cross=bool(h["reversals"]),
    )


def panels(data, cfg, tax):
    for scene, bank in data.items():
        setup = cfg["panels"][scene]
        for hid, h in sorted(bank["histories"].items()):
            soft = soft_metrics(h["menu"], setup, tax)
            yield (
                hid,
                (
                    scene,
                    h,
                    [pair_panel([w], setup, soft) for w in h["worlds"]],
                    pair_panel(h["truth"], setup, soft),
                ),
            )


def sample_row(pair, grade, reasons):
    return dict(
        grade=grade,
        reasons=" ".join(reasons),
        hard=" ".join(sorted(pair.hard)),
        harm=pair.harm,
        baseline_J=pair.baseline.cost,
        action_J=pair.action.cost,
        effective=pair.action.effective,
        baseline_event=pair.baseline.violated,
        action_event=pair.action.violated,
        baseline_wes=pair.baseline.wes,
        action_wes=pair.action.wes,
        missing=" ".join(sorted(pair.action.missing)),
    )


def tables_for_mode(tables, material, rule, mode, tax):
    grouped = defaultdict(list)
    truths = {}
    for hid, (scene, h, pool, truth) in material.items():
        tags = dict(tax=tax, mode=mode, scene=scene, history=hid)
        rec, crosses, labels = diagnose(pool, rule, details=True)
        matched = list(single_axis(h["worlds"], pool, labels))
        (dwell,) = [z for z in matched if z["axis"].endswith("_residual_dwell_s")]
        rec.update(
            dwell_switch=dwell["changed"],
            dwell_any=dwell["any_solution"],
            dwell_comparable=dwell["comparable"],
            dwell_cross=dwell["reversal"],
        )
        for event in crosses:
            tables["crossings"].append({**tags, **event})
        for event in matched:
            tables["single_axis"].append({**tags, **event})
        truth_choices = {a: pair.classify(rule) for a, pair in truth.items()}
        truths[hid] = truth_choices
        for a, pair in truth.items():
            tables["truth"].append(
                {**tags, "action": a, **sample_row(pair, *truth_choices[a])}
            )
        rec["truth_active"] = sum(g in ("C1", "C2") for g, _ in truth_choices.values())
        rec["truth_any"] = bool(rec["truth_active"])
        if tax == "Tax-S" and mode == "M-Mitig":
            for i, state in enumerate(pool):
                for a, pair in state.items():
                    tables["cells"].append(
                        {
                            **tags,
                            "world": i,
                            "action": a,
                            "seed": h["worlds"][i]["seed"],
                            **h["worlds"][i]["features"],
                            **sample_row(pair, *labels[i][a]),
                        }
                    )
        tables["history"].append({**tags, **original(h), **rec})
        for group in (scene, "all"):
            grouped[group].append(rec)
    for region, records in grouped.items():
        more = {
            k: sum(r[k] for r in records)
            for k in (
                "truth_any",
                "truth_active",
                "dwell_switch",
                "dwell_any",
                "dwell_comparable",
                "dwell_cross",
                "physical_switch",
                "hard_switch",
                "grade_switch",
                "harm_switch",
                "eligible_minority_3",
            )
        }
        more["B_at_least_7"] = sum(
            r["category"] == "B" and r["eligible_max"] >= 7 for r in records
        )
        tables["summary"].append(
            dict(tax=tax, mode=mode, scene=region, **summarize(records), **more)
        )
    return truths


def sensitivity(tables, material, cfg, tax):
    grid = cfg["sensitivity"]
    # Find the one matched dwelling-time pair per history once, before varying thresholds.
    matched = {}
    for hid, (_, h, pool, _) in material.items():
        labels = diagnose(pool, Rule(**cfg["anchor"]))[2]
        (dwell,) = [
            x
            for x in single_axis(h["worlds"], pool, labels)
            if x["axis"].endswith("_residual_dwell_s")
        ]
        matched[hid] = dwell["w1"], dwell["w2"]
    for combo in product(*grid.values()):
        rule = Rule(**{**cfg["anchor"], **dict(zip(grid, combo))})
        hist = defaultdict(list)
        for hid, (scene, h, pool, truth) in material.items():
            r, _, labels = diagnose(pool, rule)
            indices = matched[hid]
            (dwell,) = single_axis(
                [h["worlds"][i] for i in indices],
                [pool[i] for i in indices],
                [labels[i] for i in indices],
            )
            r["dwell"] = dwell
            r["truth"] = any(
                pair.classify(rule)[0] in ("C1", "C2") for pair in truth.values()
            )
            hist[scene].append(r)
            hist["all"].append(r)
        for scene, records in hist.items():
            tables["sensitivity"].append(
                dict(
                    tax=tax,
                    scene=scene,
                    **vars(rule),
                    **summarize(records),
                    truth_any=sum(x["truth"] for x in records),
                    dwell_switch=sum(x["dwell"]["changed"] for x in records),
                    dwell_any=sum(x["dwell"]["any_solution"] for x in records),
                    dwell_comparable=sum(x["dwell"]["comparable"] for x in records),
                    dwell_cross=sum(x["dwell"]["reversal"] for x in records),
                )
            )


def inference(tables):
    # One paired observation per history. Changes from strict-inf are a separate question from prevalence.
    base = {
        (r["mode"], r["history"]): r for r in tables["history"] if r["tax"] == "Tax-S"
    }
    histories = sorted({h for _, h in base})
    metrics = [
        "switch",
        "B",
        "universal_cross",
        "common_cross",
        "overlap_cross",
        "dwell_switch",
    ]
    for key in metrics:

        def values(mode):
            return [
                (r["category"] == "B" if key == "B" else r[key])
                for h in histories
                for r in [base[mode, h]]
            ]

        strict, new = values("M-Strict-Inf"), values("M-Mitig")
        lo, hi = wilson(sum(new), len(new))
        tables["paired"].append(
            dict(
                metric=key,
                n=len(new),
                strict=sum(strict),
                mitig=sum(new),
                lower=lo,
                upper=hi,
                **paired_test(strict, new),
            )
        )
    holm(tables["paired"])


@lru_cache(maxsize=None)
def binomial_upper(count, n):
    """One-sided 95% Clopper-Pearson limit, for the small history counts in this study."""
    if not 0 <= count <= n or n < 1:
        raise ValueError("Invalid history count")
    if count == n:
        return 1.0
    left, right = 0.0, 1.0
    for _ in range(52):
        p = (left + right) / 2
        cdf = sum(comb(n, k) * p**k * (1 - p) ** (n - k) for k in range(count + 1))
        if cdf > 0.05:
            left = p
        else:
            right = p
    return right


def rescore(tables, decisions, material, choices, cfg, tax, mode):
    names = {"夫子庙": "fzm", "梨泰院": "itw"}
    for row in decisions:
        scene = names[row["场景"]]
        actions = {}
        triggered = set()
        for text in filter(None, row["执行清单(星号为条件触发)"].split("、")):
            number, action = text.split()
            require(number not in actions, "Duplicate decision")
            if action.endswith("*"):
                triggered.add(number)
            actions[number] = action.rstrip("*")
        require(len(actions) == int(row["执行段数"]), "Decision count mismatch")
        require(
            row["口径"] in ("仅直接下发", "含即时条件触发"), "Unknown delivery mode"
        )
        require(
            len(actions) - len(triggered) == int(row["直接下发段数"]),
            "Direct count mismatch",
        )
        expected = int(row["条件满足段数"]) if row["口径"] == "含即时条件触发" else 0
        require(len(triggered) == expected, "Trigger count mismatch")
        counts = Counter()
        costs, baselines, relief, severity, severity_h = [], [], [], [], []
        versus_c1 = defaultdict(list)
        for hid, (bank, h, _, truth) in material.items():
            if scene != bank:
                continue
            aid = actions.get(hid[-2:], "u0")
            paid = aid != "u0"
            base = next(iter(truth.values())).baseline
            selected = truth[aid].action if paid else base
            grade = choices[hid][aid][0] if paid else "fallback"
            require(
                grade != "?" and (not paid or truth[aid].harm is not None),
                "Unknown action outcome",
            )
            counts["acted"] += paid
            counts["viol_base"] += base.violated
            counts["viol"] += selected.violated
            hard = selected.events.keys() - soft_metrics(
                h["menu"], cfg["panels"][bank], tax
            )
            require(hard or not selected.missing, "Unknown hard event")
            counts["hard"] += bool(hard)
            counts["HAIR"] += paid and truth[aid].harm
            counts["ECR"] += grade == "C1" and base.violated
            counts["saving"] += grade == "C1" and not base.violated
            counts["EMR"] += grade == "C2"
            if hid[-2:] in triggered:
                counts["trigger_hit"] += grade in ("C1", "C2")
                counts["trigger_harm"] += truth[aid].harm
            costs.append(selected.cost)
            baselines.append(base.cost)
            relief.append(1 - selected.cost / base.cost)
            if selected.wes is not None:
                severity.append(selected.wes)
                severity_h.append(
                    max((selected.events[k][0] for k in hard), default=0.0)
                )
            anchors = [
                truth[a].action.cost for a, (g, _) in choices[hid].items() if g == "C1"
            ]
            if anchors:
                group = (
                    "qualified"
                    if grade in ("C1", "C2")
                    else ("rejected" if paid else "fallback")
                )
                versus_c1[group].append(1 - selected.cost / min(anchors))
        n = len(costs)
        require(
            n == int(row["准入段数"])
            and counts["acted"] == len(actions)
            and counts["viol"] == int(row["越限段数"]),
            "Inconsistent execution list",
        )
        net = 1 - sum(costs) / sum(baselines)
        require(
            abs(100 * net - float(row["代价削减率(%)↑"])) < 0.00501, "Cost mismatch"
        )
        if len(severity) == n and row["WES均值(%)↓"]:
            require(
                abs(100 * mean(severity) - float(row["WES均值(%)↓"])) < 0.00501,
                "Severity mismatch",
            )
        rr = dict(
            tax=tax,
            mode=mode,
            scene=scene,
            noise=row["噪声"],
            budget=int(row["预算上限"]),
            delivery=row["口径"],
            method=row["方法"],
            n=n,
            direct=int(row["直接下发段数"]),
            conditions=int(row["提供条件段数"]),
            met=int(row["条件满足段数"]),
            triggered=len(triggered),
            trigger_hit=counts["trigger_hit"],
            trigger_harm=counts["trigger_harm"],
        )
        for key in (
            "acted",
            "viol_base",
            "viol",
            "hard",
            "HAIR",
            "ECR",
            "saving",
            "EMR",
        ):
            rr[key] = counts[key]
        rr.update(
            EIR=counts["ECR"] + counts["saving"] + counts["EMR"],
            net=net,
            mean_rdr=mean(relief),
            median_rdr=median(relief),
            wes_known=len(severity),
            HAIR_upper=binomial_upper(counts["HAIR"], n),
        )
        for name, values in (("wes", severity), ("wes_h", severity_h)):
            rr[name] = mean(values) if len(values) == n else None
            rr[name + "_p95"] = (
                quantiles(values, n=20, method="inclusive")[-1]
                if len(values) == n
                else None
            )
        for group in ("qualified", "rejected", "fallback"):
            values = versus_c1[group]
            rr["c1_n_" + group] = len(values)
            rr["rdr_feas_" + group] = mean(values) if values else None
        tables["methods"].append(rr)


def evaluate(data, cfg, root):
    validate(data, cfg, root)
    decisions = rows(root / cfg["decision_ledger"])
    keys = {
        (r["方法"], r["噪声"], r["场景"], r["预算上限"], r["口径"]) for r in decisions
    }
    require(
        len(keys) == len(decisions) == 12 * 2 * 2 * 7 * 2,
        "Duplicate or incomplete method ledger",
    )
    tables = defaultdict(list)
    for tax in ("Tax-S", "Tax-H"):
        material = dict(panels(data, cfg, tax))
        for mode, rule in modes(cfg).items():
            choices = tables_for_mode(tables, material, rule, mode, tax)
            if mode != "C1-Inf+C2":
                rescore(tables, decisions, material, choices, cfg, tax, mode)
        sensitivity(tables, material, cfg, tax)
    inference(tables)
    return tables


def command(args, preset):
    """This preset has no native run, training, sampling, or cache-fill entry point."""
    for name in (
        "initializer",
        "policy",
        "assessment",
        "config",
        "workers",
        "dispatch_config",
    ):
        require(getattr(args, name, None) is None, f"Unexpected replay option {name}")
    require(
        args.stage in ("plan", "evaluate"),
        "Only plan and evaluate are allowed for archive replay",
    )
    if args.stage == "plan":
        return dict(
            id=preset["id"],
            panels=list(preset["panels"]),
            native_runs=0,
            modes=list(modes(preset)),
            reference="native_banks/ or compact JSON.gz projection",
        )
    require(
        args.reference is not None,
        "--reference must point to the sealed development banks or their projection",
    )
    for key in ("truth_pairs", "decision_ledger"):
        require(
            sha(args.workspace / preset[key]) == preset[key + "_sha256"],
            f"Changed ledger {key}",
        )
    if args.reference.is_dir():
        buf = project(args.reference, preset["panels"])
    else:
        buf = args.reference.read_bytes()
    data = json.loads(gzip.decompress(buf))
    require(digest(data) == preset["projection_sha256"], "Unexpected input projection")
    tables = evaluate(data, preset, args.workspace)
    target = (args.out or args.workspace / "out") / preset["id"]
    target.mkdir(exist_ok=True, parents=True)
    manifest, payloads = {}, {}
    for name, data_rows in tables.items():
        path = target / (name + ".csv")
        fields = dict.fromkeys(k for r in data_rows for k in r)
        f = StringIO(newline="")
        w = csv.DictWriter(f, fieldnames=fields, lineterminator="\n")
        w.writeheader()
        w.writerows(data_rows)
        payloads[path] = f.getvalue().encode("utf-8-sig")
        require(
            not path.exists() or path.read_bytes() == payloads[path],
            f"Changed output {path}, select new --out",
        )
    for path, payload in payloads.items():
        if not path.exists():
            with path.open("xb") as stream:
                stream.write(payload)
        manifest[path.stem] = {"sha256": sha(path), "rows": len(tables[path.stem])}
    package = Path(__file__).resolve().parents[1]
    sources = {
        s: sha(package / s)
        for s in (
            "cli.py",
            "analysis/track_a_projection.py",
            "evaluation/open_scene_metrics_v3.py",
            "analysis/qualification_structure.py",
            "experiments/qualification_replay.py",
        )
    }
    receipt = dict(
        preset=preset,
        files=manifest,
        code=sources,
        native_runs=0,
        reference=digest(data),
    )
    freeze(target / "receipt.json", receipt)
    return dict(
        native_runs=0,
        output=str(target),
        counts={k: len(v) for k, v in tables.items()},
        paired=tables["paired"],
    )
