"""Paper B §5.4. Join archived decisions to held outcomes, without running a policy or simulator.

Run with PYTHONPATH=src python -m crowd_control_agent.evaluation.paper_b_sec54_report.
"""

from __future__ import annotations

import csv
import gzip
import json
import lzma
from collections import Counter, defaultdict
from dataclasses import replace
from hashlib import sha256
from io import StringIO
from itertools import combinations, product
from math import isclose
from pathlib import Path
from statistics import mean
from typing import NamedTuple
from zipfile import ZipFile

from ..analysis import paper_b_p0
from ..analysis.time_cost_projection import per_person, price
from ..provenance import sha, write
from . import paper_b_reporting as reporting
from .open_scene_metrics_v3 import Rule, pair_panel, soft_metrics

ROOT = Path(__file__).resolve().parents[3]
ASSETS = Path("doc/record/assets")
CONSTRAINTS = ASSETS / "2026-12-19_夫子庙三项约束决策与核验.zip"
ABLATION = ASSETS / "2026-12-19_双场景四项消融回放与评分.zip"
P0 = ASSETS / "2026-12-19_P0五方法回放与评分.zip"
P0_CSV = ASSETS / "2026-12-19_P0五方法等额对照.csv"
OUTPUT = Path("Writing/figures/2026-12-20_ch5_sec54/sec54_standardized_metrics.json")

MAIN = "fzm_p2_dev"
SUPP = "fzm_6r5o_vdi"
COHORTS = ((MAIN, 32, 1), (MAIN, 96, 1), (SUPP, 12, 1), (SUPP, 12, 2))
LEVELS = {
    "weighted": (1, 0.5, 0.33, 0.25, 0.2, 0.1, 0.05),
    "time_cap": (0, 30, 60, 90, 105, 120, 150, 180),
    "exposure_floor": (5, 10, 15, 20, 25, 30, 40, 50),
}
GOALS = tuple((axis, x) for axis, levels in LEVELS.items() for x in levels)
HEADLINES = (("weighted", 1), ("weighted", 0.1), ("time_cap", 120), ("time_cap", 180), ("exposure_floor", 20))
REPLAN = {"time_cap": (90, 105, 120, 150, 180), "exposure_floor": (10, 15, 20, 25)}
CORE = ("A5o", "A4a", "A3a", "v2.2", "v3-hier")
EXTRA = ("fixed-LOHO", "v2.2-C12", "v3-hier-C12", "uniform")
SUPP_METHODS = ("A5o", "A4a", "fixed-LOHO", "fixed-u4", "v2.2-C12", "v2.2", "v3-hier")
PAIRS = (("A5o", "A4a"), ("A5o", "fixed-LOHO"), ("A4a", "fixed-LOHO"), ("A5o", "v2.2"), ("A5o", "v3-hier"))
TOL = 1e-9
GROUP = ("bank", "pool", "confirm", "axis", "level")
FOLD = ("history", "search")


class Setting(NamedTuple):
    bank: str
    pool: int
    confirm: int
    axis: str
    level: float


def _require(valid, message):
    if not valid:
        raise ValueError(message)


def _check(row, expected, label):
    for field, value in expected.items():
        actual = row[field]
        valid = actual == value
        if isinstance(value, float) and actual is not None:
            valid = isclose(actual, value, abs_tol=1e-9, rel_tol=1e-12)
        _require(valid, f"{label} {field}: archived={actual!r}, computed={value!r}")


def _parse(value):
    if value == "":
        return None
    if value in ("True", "False"):
        return value == "True"
    if value[0] in "[{":
        return json.loads(value)
    if value[0] in "-0123456789" and value != "-":
        return int(value) if value.isdigit() else float(value)
    return value


def _index(rows, *fields):
    result = {}
    for row in rows:
        key = tuple(row[k] for k in fields)
        _require(key not in result, f"Duplicate {fields}: {key}")
        result[key] = row
    return result


def _group(rows, *fields):
    result = defaultdict(list)
    for row in rows:
        result[tuple(row[k] for k in fields)].append(row)
    return result


def _agreement(audit, name, checked, total):
    _require(checked == total > 0, f"Incomplete comparison for {name}: {checked}/{total}")
    audit["comparisons"][name] = dict(rows_checked=total, matched=checked, agreement_pct=100)


def _read_archive(path, label, audit, wanted):
    """Check every scored CSV against its manifest, including tables outside §5.4."""
    data = {}
    with ZipFile(path) as archive:
        folder, manifest = ("score", "scoring") if label == "p0" else ("scored", "run")
        meta = json.loads(archive.read(f"{folder}/{manifest}.json"))
        replay = archive.read("evidence/replay.json")
        _require(sha256(replay).hexdigest() == meta.get("replay", meta.get("replay_sha256")), label)
        info = json.loads(replay)
        data["preset"] = info.get("preset", info.get("protocol"))
        traces = archive.read("evidence/traces.json.gz")
        spec = info["traces"] if label == "p0" else info["files"]["traces.json.gz"]
        _require(sha256(traces).hexdigest() == spec["sha256"], f"{label} trace checksum")
        data["traces"] = json.loads(gzip.decompress(traces))
        _require(len(data["traces"]) == spec["rows"], f"{label} incomplete traces")
        if label == "constraints":
            data["truth"] = json.loads(gzip.decompress(archive.read("input/panel.json.gz")))["histories"]
            data["parts"] = json.loads(lzma.decompress(archive.read("input/costs.json.xz")))["panels"][
                "truth"
            ]
            bank = json.loads(lzma.decompress(archive.read("input/fzm_p2_dev.json.xz")))
            data["task"] = bank["parts"][0]["tasks"][0]
        for filename, entry in meta["files"].items():
            raw = archive.read(f"{folder}/{filename}")
            _require(sha256(raw).hexdigest() == entry["sha256"], f"{label}/{filename} checksum")
            reader = csv.DictReader(StringIO(raw.decode("utf-8-sig")))
            name = filename.removesuffix(".csv")
            if name in wanted:
                data[name] = [{k: _parse(v) for k, v in row.items()} for row in reader]
                count = len(data[name])
            else:
                count = sum(1 for _ in reader)
            _require(count == entry["rows"], f"{label}/{filename} row count")
            audit["csv_manifest_rows"][f"{label}/{filename}"] = count
    return data


def _catalog(contract):
    # Distinguish the archived variants from their parent methods in the contract.
    ids = {"v2.2": "Ours-v2.2", "v3-hier": "Ours-v3-hier", "fixed-LOHO": "Static-1D-LOO"}
    result = {}
    for method in (*CORE, *EXTRA[:3]):
        parent = method.removesuffix("-C12")
        key = ids.get(parent, parent)
        suffix = " (C1+C2)" if parent != method else ""
        result[method] = dict(
            contract_id=key,
            display_name=reporting.method_display_name(key, lang="en", contract=contract) + suffix,
            display_name_zh=reporting.method_display_name(key, contract=contract) + suffix,
            category=reporting.method_category(key, contract),
        )
    for method, en, zh in (
        ("uniform", "Uniform sampling", "均匀抽样"),
        ("fixed-u4", "Fixed u4 with threshold", "固定文德桥向南加启用阈值"),
    ):
        result[method] = dict(
            contract_id=None, display_name=en, display_name_zh=zh, category="archive_control"
        )
    return result


def _meets(axis, level, dt, de):
    if axis == "time_cap":
        return dt <= level + TOL and de > TOL
    if axis == "exposure_floor":
        return de + TOL >= level
    raise ValueError(axis)


def _formal(data, audit):
    """Independently check the 24 formal histories. They never enter a rotation denominator."""
    settings = next(t["decisions"]["A5o"]["settings"] for t in data["traces"] if t["axis"] == "weighted")
    rule = Rule(**settings["rule"])
    task = data["task"]
    config = dict(
        soft=settings["soft"],
        epsilon_loss=task["epsilon_loss"],
        hurdles={a: h for a, h in task["hurdles"].items() if a != "u0"},
    )
    options = {goal: {} for goal in GOALS}
    _require(len(data["truth"]) == 24, "Formal panel size")
    for history, h in data["truth"].items():
        orders = h["truth"]
        parts = defaultdict(list)
        for (seed, costs), order in zip(data["parts"][history], orders, strict=True):
            _require(seed == order["seed"], f"Formal seed mismatch {history}")
            for i, cost in enumerate(costs):
                arm = f"u{i}"
                parts[arm].append(per_person(cost, order["actions"][arm][0]))
        components = {a: tuple(map(mean, zip(*xs, strict=True))) for a, xs in parts.items()}
        pairs = pair_panel(orders, config, soft_metrics(h["menu"], config, "Tax-S"))
        t0, e0, _ = components["u0"]
        for (axis, level), histories in options.items():
            histories[history] = []
            for arm, pair in pairs.items():
                if axis == "weighted":
                    priced = replace(
                        pair,
                        baseline=replace(pair.baseline, cost=price(components["u0"], level)),
                        action=replace(pair.action, cost=price(components[arm], level)),
                    )
                    ok = reporting.project_pair(priced, rule).feasible
                else:
                    reasons = reporting.project_pair(pair, rule).reasons
                    physical = not (set(reasons) - {"rescue_cost", "mitigation_cost"})
                    t, e, _ = components[arm]
                    ok = physical and _meets(axis, level, t - t0, e0 - e)
                if ok:
                    histories[history].append(arm)
    rows = _index(data["formal_opportunities"], "axis", "level")
    for key, opts in options.items():
        _check(rows[key], dict(n=24, options=opts, possible=sum(map(bool, opts.values()))), key)
    _agreement(audit, "constraints/formal_opportunities.csv", len(options), len(rows))


def _score(r, axis, level):
    """Apply the target to one archived action. Keep failed interventions in physical totals."""
    acted = r["action"] != "u0"
    dt, de = r["extra_T"], r["saved_E"]
    weight = level if axis == "weighted" else 1
    if axis == "weighted":
        grade, harm = r["grades"][str(level)]
        met, ok = True, grade in ("C1", "C2")
    else:
        met = _meets(axis, level, dt, de)
        ok, harm = r["phys"] and met, r["harm"]
        grade = ("C2" if r["event"] else "C1") if ok else "-"
    return dict(
        action=r["action"],
        acted=acted,
        ok=ok,
        grade=grade,
        failed=acted and not ok,
        physical_fail=acted and not r["phys"],
        missed_contract=acted and not met,
        over=acted and axis == "time_cap" and dt > level + TOL,
        short=acted and axis == "exposure_floor" and de + TOL < level,
        zero_gain=acted and de <= TOL,
        harm=harm,
        hard=r["hard"],
        extra_T=dt,
        saved_E=de,
        extra_P=r["extra_P"],
        gain=r["gain"],
        duration=r["duration"],
        event=r["event"],
        base_cost=weight * r["T0"] + r["E0"] + r["P0"],
        delta_cost=weight * dt - de + r["extra_P"],
        credit=de if ok else 0,
        success_T=dt if ok else 0,
    )


def _panel(rows, setting):
    cells = defaultdict(dict)
    for r in rows:
        key = r["history"], r["search"], r["world"]
        _require(r["action"] not in cells[key], f"Duplicate panel cell {key}")
        cells[key][r["action"]] = _score(r, setting.axis, setting.level)
    folds = defaultdict(dict)
    for (history, search, world), actions in cells.items():
        _require(set(actions) == {"u0", "u1", "u2", "u3", "u4", "u5"}, "Incomplete action menu")
        possible = any(x["ok"] for x in actions.values())
        for x in actions.values():
            x["possible"] = possible
        folds[history, search][world] = actions
    _require(len(folds) == (6 if setting.bank == MAIN else 30), f"Incomplete rotations {setting}")
    _require(all(len(worlds) == setting.pool for worlds in folds.values()), f"Pool size {setting}")
    return folds


def _apply(fold, decision):
    ids = set(decision["ids"])
    _require(len(ids) == len(decision["ids"]) and ids <= fold.keys(), "Invalid world ids")
    _require(not ids or decision["action"] != "u0", "Active hold")
    return {w: actions[decision["action"] if w in ids else "u0"] for w, actions in fold.items()}


def _ratio(a, b):
    return a / b if b and a is not None else None


COUNTS = (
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
MEANS = ("extra_T", "saved_E", "extra_P", "credit", "gain", "duration")


def _totals(records, axis):
    def total(field):
        return sum(x[field] for x in records)

    n = len(records)
    counts = {k: total(k) for k in COUNTS}
    ok = counts["ok"]
    return dict(
        n=n,
        **counts,
        **{k: total(k) / n for k in MEANS},
        svr=100 * total("event") / n,
        success_pct=100 * ok / n,
        hit_pct=_ratio(100 * ok, counts["possible"]),
        harm_pct=100 * counts["harm"] / n,
        mean_success_T=_ratio(total("success_T"), ok),
        time_per_hit=_ratio(total("extra_T"), ok),
        saving_pct=-100 * total("delta_cost") / total("base_cost") if axis == "weighted" else None,
    )


def _summary(records, axis, queries, repeats=1):
    """Pool uniform draws before computing ratios. Counts are mean counts per seed."""
    totals = _totals(records, axis)
    projected = reporting.summarize_decisions(
        [
            reporting.DecisionRecord(
                instance_id=str(key),
                acted=x["acted"],
                has_opportunity=x["possible"],
                feasible=x["ok"],
                grade=x["grade"],
                hard_violated=x["hard"],
                any_violated=x["event"],
                degraded_vs_baseline=None,
                legacy_harm=x["harm"],
                baseline_cost=x["base_cost"],
                actual_cost=x["base_cost"] + x["delta_cost"],
                delay_increase_s=x["extra_T"],
                exposure_reduction_s=x["saved_E"],
            )
            for key, x in enumerate(records)
        ]
    )
    counts, quality = projected["counts"], projected["decision_quality"]
    _require(len(records) % repeats == 0, "Unequal repeat sizes")
    false = counts["n_acted_without_opportunity"]
    holds = counts["n_no_opportunity"] - false
    row = {k: totals[k] if repeats == 1 else totals[k] / repeats for k in COUNTS if k != "possible"}
    return dict(
        n=len(records) // repeats,
        opportunities=counts["n_opportunity"] // repeats,
        **row,
        recall_pct=quality["intervention_recall_pct"],
        precision_pct=quality["intervention_precision_pct"],
        no_opportunity=counts["n_no_opportunity"] // repeats,
        false_act=false if repeats == 1 else false / repeats,
        correct_hold=holds if repeats == 1 else holds / repeats,
        **{k: totals[k] for k in (*MEANS, "time_per_hit", "saving_pct")},
        relative_cost_change_pct=projected["physical_outcomes"]["relative_cost_change_pct"],
        mean_queries=mean(queries),
    )


def _pair(left, right):
    """Both maps use (history, search, world) in a single setting. Deltas are left minus right."""
    _require(left.keys() == right.keys(), "Unpaired evaluation records")
    common = [(x, right[k]) for k, x in left.items() if x["ok"] and right[k]["ok"]]

    def delta(field):
        return mean(x[field] - y[field] for x, y in common) if common else None

    return dict(
        both=len(common),
        only_left=sum(x["ok"] for x in left.values()) - len(common),
        only_right=sum(x["ok"] for x in right.values()) - len(common),
        same=sum(x["action"] == y["action"] for x, y in common),
        left_cheaper=sum(x["extra_T"] < y["extra_T"] - TOL for x, y in common),
        right_cheaper=sum(y["extra_T"] < x["extra_T"] - TOL for x, y in common),
        delta_T=delta("extra_T"),
        delta_E=delta("saved_E"),
        delta_WES=delta("gain"),
    )


# The ablation archive uses n for pool size and states for evaluation records.
def _ablation_audit(data, audit):
    for name in ("panel", "folds", "paired", "results", "contrasts", "traces", "selection"):
        for row in data[name]:
            row["pool"] = row.pop("n")
    panel = _index(data["panel"], *GROUP, *FOLD, "world", "action")
    pairs = _index(data["paired"], *GROUP, *FOLD, "method")
    folds = _group(data["folds"], *GROUP, *FOLD)
    traces = _index(data["traces"], *GROUP, *FOLD)
    selection = _index(data["selection"], *GROUP, "history")
    _require(folds.keys() == traces.keys(), "Ablation rotations differ from traces")
    seed_ids = {f"uniform-{n}" for n in data["preset"]["uniform_seeds"]}
    _require(len(seed_ids) == 10, "Expected ten uniform seeds")
    aggregates = defaultdict(list)
    by_method = defaultdict(list)
    relative_sum = Counter()
    checked = 0
    for key, items in folds.items():
        hits = {}
        decisions = traces[key]["decisions"]
        for r in items:
            method = r["method"]
            chosen = selection[key[:-1]]["method"] if method == "fixed-LOHO" else None
            dec = decisions[chosen or method]
            _check(
                r,
                dict(
                    chosen=chosen,
                    action=dec["action"],
                    ids=dec["ids"],
                    queries=len(dec["calls"]),
                    search_q=dec["search_q"],
                    confirm_q=dec["confirm_q"],
                ),
                key,
            )
            _require(method not in hits and len(set(r["ids"])) == r["acted"], f"Invalid fold {key}")
            selected = {w: panel[*key, w, r["action"]] for w in r["ids"]}
            hits[method] = {w: x for w, x in selected.items() if x["grade"] in ("C1", "C2")}
            _check(r, dict(hit=len(hits[method]), queries=r["search_q"] + r["confirm_q"]), key)
            by_method[*key[:5], method].append(r)
            group_method = "uniform" if method in seed_ids else method
            aggregates[*key[:5], group_method].append(r)
            if key[0] in (MAIN, SUPP):
                # Independent Eq. 5.2 check using archived dc and cost0. Holds contribute zero.
                relative_sum[*key[:5], group_method] += sum(
                    100 * x["dc"] / x["cost0"] for x in selected.values()
                )
        _require(
            hits.keys() == {*decisions, "fixed-LOHO"} and seed_ids <= hits.keys(), f"Missing method {key}"
        )
        left = hits["A4a"]
        for method, right in hits.items():
            if method == "A4a":
                continue
            common = left.keys() & right.keys()
            expected = dict(
                common=len(common),
                only_A4a=len(left) - len(common),
                only_other=len(right) - len(common),
                same_action=sum(left[w]["action"] == right[w]["action"] for w in common),
            )
            for k in ("dt", "de", "dc"):
                values = [left[w][k] - right[w][k] for w in common if left[w][k] is not None]
                expected["sum_diff_" + k] = sum(values) if values else None
            _check(pairs[*key, method], expected, (*key, method))
            checked += 1
    _agreement(audit, "ablation/paired.csv", checked, len(pairs))
    _agreement(audit, "ablation/folds.csv", len(traces) + checked, len(data["folds"]))

    results = _index(data["results"], *GROUP, "method")
    contrasts = _index(data["contrasts"], *GROUP, "against")
    # All additive fields from the archived fold schema, averaged over seeds before ratios.
    fields = set(data["folds"][0]) - {*GROUP, *FOLD, "method", "action", "ids", "chosen"}
    for key, items in aggregates.items():
        setting, method = Setting(*key[:5]), key[-1]
        seeds = len(seed_ids) if method == "uniform" else 1
        s = {k: sum(r[k] for r in items) / seeds for k in fields}
        n = len(items) // seeds
        s.update(
            folds=n,
            hit_rate=_ratio(s["hit"], s["possible"]),
            precision=_ratio(s["hit"], s["acted"]),
            cost_saved_pct=-100 * s["delta_cost"] / s["cost0"] if setting.axis == "weighted" else None,
            mean_queries=s["queries"] / n,
            mean_WES_pp=_ratio(s["WES_pp"], s["wes_n"]),
        )
        if setting.bank not in (MAIN, SUPP):
            s.update(dT=None, dE=None, valid_E=None)
        s.update(
            mean_delay=_ratio(s["dT"], s["states"]),
            mean_reduction=_ratio(s["dE"], s["states"]),
            mean_credit=_ratio(s["valid_E"], s["states"]),
            delay_per_hit=_ratio(s["dT"], s["hit"]),
        )
        _check(results[key], s, key)
        if key in relative_sum:
            results[key]["relative_cost_change_pct"] = relative_sum[key] / (seeds * s["states"])
        if method != "A4a":
            base = results[*setting, "A4a"]
            delta = Counter()
            for r in aggregates[*setting, "A4a"]:
                delta[r["history"]] += r["hit"]
            for r in items:
                delta[r["history"]] -= r["hit"] / seeds
            diff = {
                "diff_" + k: base[k] - s[k]
                for k in (
                    "hit",
                    "unsafe",
                    "contract_fail",
                    "failed",
                    "unknown_harm",
                    "queries",
                    "mixed_hit",
                    "cond_hits",
                )
            }
            diff.update(
                win=sum(v > TOL for v in delta.values()),
                loss=sum(v < -TOL for v in delta.values()),
                tie=sum(abs(v) <= TOL for v in delta.values()),
            )
            _check(contrasts[key], diff, key)
    _agreement(audit, "ablation/results.csv", len(aggregates), len(results))
    _agreement(
        audit,
        "ablation/contrasts.csv",
        len(aggregates) - len(_group(data["results"], *GROUP)),
        len(contrasts),
    )
    return by_method, results, sorted(seed_ids)


def _verify_projected(row, summary, key):
    """Cross-archive check of the Fuzimiao projections including pooled uniform counts."""
    _check(
        row,
        dict(
            states=summary["n"],
            possible=summary["opportunities"],
            hit=summary["ok"],
            acted=summary["acted"],
            failed=summary["failed"],
            unsafe=summary["harm"],
            hard=summary["hard"],
            contract_fail=summary["missed_contract"],
            mean_queries=summary["mean_queries"],
            mean_delay=summary["extra_T"],
            mean_reduction=summary["saved_E"],
            mean_credit=summary["credit"],
            delay_per_hit=summary["time_per_hit"],
            mean_WES_pp=summary["gain"],
            cost_saved_pct=summary["saving_pct"],
            missed_no_option=summary["correct_hold"],
            relative_cost_change_pct=summary["relative_cost_change_pct"],
        ),
        key,
    )
    _check(summary, dict(false_act=row["wrong_none"] + row["wrong_base"]), key)


def _report_pair(setting, left, right, records, paired):
    values = _pair(records[left], records[right])
    source = "constraints/matched.csv (reversed)"
    if left == "A4a" or setting.bank == SUPP:
        # A4a is the left-hand policy in every paired.csv fold. Pool sums, never fold means.
        rows = paired[*setting, right]
        n = sum(x["common"] for x in rows)
        joined = dict(
            both=n,
            only_left=sum(x["only_A4a"] for x in rows),
            only_right=sum(x["only_other"] for x in rows),
            delta_T=_ratio(sum(x["sum_diff_dt"] or 0 for x in rows), n),
            delta_E=_ratio(sum(x["sum_diff_de"] or 0 for x in rows), n),
        )
        _check(values, joined, (setting, left, right))
        source = "ablation/paired.csv" if left == "A4a" else "ablation/paired.csv (verified A5o=A4a)"
    elif right == "fixed-LOHO":
        source = "constraints/folds.csv + ablation/folds.csv on constraints/panel.csv"
    return dict(
        **setting._asdict(),
        left=left,
        right=right,
        source=source,
        joint_ok=values["both"],
        left_only_ok=values["only_left"],
        right_only_ok=values["only_right"],
        paired_delta_T_s=values["delta_T"],
        paired_delta_E_s=values["delta_E"],
    )


def _compare_frozen(setting, method, frozen, replanned):
    _check(frozen, dict(n=replanned["n"], possible=replanned["opportunities"]), setting)
    row = dict(
        **setting._asdict(),
        method=method,
        n=frozen["n"],
        opportunities=frozen["possible"],
        ok_gain=replanned["ok"] - frozen["ok"],
    )
    for field in ("ok", "over", "short", "saved_E", "extra_T", "hard", "harm"):
        row["frozen_" + field] = frozen[field]
        row["replanned_" + field] = replanned[field]
    return row


def _core_records(setting, panel, method, tables):
    """Compare a target-aware decision and its alpha=1 counterpart on identical cells."""
    actual, frozen = {}, {}
    steps = []
    for fold, worlds in panel.items():
        key = (*setting, *fold, method)
        step = tables["folds"].pop(key)
        steps.append(step)
        dec = tables["traces"][*setting, *fold]["decisions"][method]
        old = tables["traces"][*setting[:3], "weighted", 1, *fold]["decisions"][method]
        chosen = _apply(worlds, dec)
        baseline = _apply(worlds, old)
        _check(
            step,
            dict(
                action=dec["action"],
                ids=dec["ids"],
                conditional=int(dec["conditional"]),
                queries=len(dec["calls"]),
                search_q=dec["search_q"],
                confirm_q=dec["confirm_q"],
                changed=int(dec["action"] != old["action"] or set(dec["ids"]) != set(old["ids"])),
                queries_changed=int(dec["calls"] != old["calls"]),
                **_totals(chosen.values(), setting.axis),
            ),
            key,
        )
        _require(step["queries"] <= 32 and not dec["eval_leaks"], f"Invalid queries {key}")
        for w, x in chosen.items():
            actual[*fold, w] = x
            frozen[*fold, w] = baseline[w]
            if setting.axis != "weighted" and x["failed"]:
                measured = any(i == w and arm == x["action"] for i, arm, _ in dec["calls"])
                gap = (
                    x["extra_T"] - setting.level
                    if setting.axis == "time_cap"
                    else setting.level - x["saved_E"]
                )
                check = {k: v for k, v in x.items() if k not in ("delta_cost", "grade")}
                check.update(base_cost=0.0, measured=measured, excess_s=max(0.0, gap))
                _check(tables["exceptions"].pop((*key, w)), check, key)
    key = (*setting, method)
    queries = [r["queries"] for r in steps]
    counts = {k: sum(r[k] for r in steps) for k in ("changed", "queries_changed", "conditional")}
    _check(
        tables["results"].pop(key),
        dict(
            folds=len(steps), mean_queries=mean(queries), **counts, **_totals(actual.values(), setting.axis)
        ),
        key,
    )
    previous = None
    if setting.axis != "weighted":
        previous = tables["original_rescored"].pop(key)
        _check(previous, _totals(frozen.values(), setting.axis), key)
    return actual, _summary(actual.values(), setting.axis, queries), previous


def _extra_records(setting, panel, method, folds, seeds):
    records, queries = {}, []
    draws = seeds if method == "uniform" else [method]
    for draw in draws:
        steps = _index(folds[*setting, draw], *FOLD)
        _require(steps.keys() == panel.keys(), f"Missing ablation folds {setting} {draw}")
        for fold, step in steps.items():
            queries.append(step["queries"])
            chosen = _apply(panel[fold], step)
            for world, x in chosen.items():
                key = (*fold, world) if len(draws) == 1 else (draw, *fold, world)
                records[key] = x
    return records, _summary(records.values(), setting.axis, queries, len(draws))


def _rotation_reports(data, ablation, audit):
    _formal(data, audit)
    extra_folds, extra_results, seeds = _ablation_audit(ablation, audit)
    paired = _group(ablation["paired"], *GROUP, "method")
    preset = data["preset"]
    _require(preset["tolerance"] == TOL and tuple(reversed(preset["methods"])) == CORE, "Protocol drift")
    panels = _group(data["panel"], *GROUP[:3])
    _require(set(panels) == set(COHORTS), "Unexpected Fuzimiao cohorts")
    tables = {
        "folds": _index(data["folds"], *GROUP, *FOLD, "method"),
        "exceptions": _index(data["exceptions"], *GROUP, *FOLD, "method", "world"),
        "results": _index(data["results"], *GROUP, "method"),
        "original_rescored": _index(data["original_rescored"], *GROUP, "method"),
        "matched": _index(data["matched"], *GROUP, "left", "right"),
    }
    for trace in data["traces"]:
        trace["pool"] = trace["n"]
        if trace["bank"] == SUPP:
            a, b = (trace["decisions"][m] for m in ("A5o", "A4a"))
            _require(a["settings"]["calibrated"] == b["settings"]["calibrated"] == 2, "2D radius mismatch")
            _check(a, {k: b[k] for k in ("action", "ids", "calls")}, "2D decision mismatch")
    tables["traces"] = _index(data["traces"], *GROUP, *FOLD)
    scans = {axis + "_scan": [] for axis in LEVELS}
    overview, comparisons, replanning, supplement, fixed_pairs = [], [], [], [], []
    verified_shared = 0
    for cohort, goal in product(COHORTS, GOALS):
        setting = Setting(*cohort, *goal)
        panel = _panel(panels[cohort], setting)
        records, summaries = {}, {}
        for method in CORE:
            records[method], summaries[method], old = _core_records(setting, panel, method, tables)
            if (
                setting.bank == MAIN
                and method in ("A5o", "A4a")
                and setting.level in REPLAN.get(setting.axis, ())
            ):
                replanning.append(_compare_frozen(setting, method, old, summaries[method]))
        for left, right in combinations(preset["methods"], 2):
            key = (*setting, left, right)
            _check(tables["matched"].pop(key), _pair(records[left], records[right]), key)

        if goal in HEADLINES:
            methods = (*CORE, *EXTRA) if setting.bank == MAIN else SUPP_METHODS
            for m in methods:
                if m == "A5o" or m == "A3a":
                    continue
                other, summary = _extra_records(setting, panel, m, extra_folds, seeds)
                _verify_projected(extra_results[*setting, m], summary, (*setting, m))
                if m in CORE:
                    _require(other == records[m], f"Different archived actions {setting} {m}")
                    _check(summaries[m], summary, (*setting, m))
                    verified_shared += 1
                else:
                    records[m], summaries[m] = other, summary
            row = dict(**setting._asdict(), methods={m: summaries[m] for m in methods})
            if setting.bank == SUPP:
                supplement.append(row)
                if goal == ("time_cap", 180):
                    for left in ("A4a", "A5o"):
                        fixed_pairs.append(_report_pair(setting, left, "fixed-u4", records, paired))
            else:
                overview.append(row)
                if setting.axis != "weighted":
                    comparisons.extend(_report_pair(setting, a, b, records, paired) for a, b in PAIRS)
        if setting.bank == MAIN:
            include = list(CORE)
            if goal in HEADLINES:
                include.extend(("fixed-LOHO", "v2.2-C12"))
                if setting.axis == "time_cap":
                    include.append("uniform")
            scans[setting.axis + "_scan"].append(
                dict(**setting._asdict(), methods={m: summaries[m] for m in include})
            )

    for name in ("folds", "results", "original_rescored", "matched", "exceptions"):
        total = len(data[name])
        _agreement(audit, f"constraints/{name}.csv", total - len(tables[name]), total)
    _agreement(audit, "shared_method_projections", verified_shared, len(COHORTS) * len(HEADLINES) * 3)
    return dict(
        main_5d_overview=overview,
        full_scans_5d=scans,
        replanning_vs_frozen=replanning,
        paired_comparisons_5d=comparisons,
        supplementary_2d=dict(
            bank=SUPP,
            pool=12,
            default_R0=2,
            a5o_equals_a4a=True,
            note="Identical actions, world IDs and query sequences. Count once per confirmation setting.",
            overview=supplement,
            paired_vs_fixed_u4=fixed_pairs,
            weighted_010_net_saving_pct=[
                dict(confirm=r["confirm"], **{m: s["saving_pct"] for m, s in r["methods"].items()})
                for r in supplement
                if r["axis"] == "weighted" and r["level"] == 0.1
            ],
        ),
    )


P0_TABLES = ("frontier", "matched", "matched_five", "common_triggers", "joint")


def _p0_audit(data, audit):
    """Replay only the offline fixed-rule arithmetic on archived P0 traces."""
    methods = data["preset"]["methods"]
    _require(methods == list(reversed(CORE)), "Unexpected P0 methods")
    computed = defaultdict(list)
    cells = paper_b_p0.expand(data["traces"], methods, computed)
    for group, part in paper_b_p0.partition(cells, lambda x: x["group"]).items():
        paper_b_p0.compare_scope(computed, group, part, methods, "group")
    for name in P0_TABLES:
        for r, expected in zip(data[name], computed[name], strict=True):
            _check(r, {k: v if v != "" else None for k, v in expected.items()}, f"P0 {name}")
            _require(all(v is None for k, v in r.items() if k not in expected), f"Extra P0 value {name}")
        _agreement(audit, f"p0/{name}.csv", len(computed[name]), len(data[name]))


def _check_p0_csv(path, data, audit):
    """The standalone CSV has pair-specific targets and is rounded to six decimal places."""
    banks = {
        MAIN: "夫子庙",
        SUPP: "夫子庙",
        "i21_p2_dev": "梨泰院",
        "itw21_m5_vdi": "梨泰院",
        "bund_wctp5_vdi": "外滩旧库",
    }
    status = {"feasible": "可达到", "no_positive_target": "参照无正改善目标", "insufficient_gain": "改善不足"}
    labels = {
        (f"{t['bank']}|n={t['n']}|c={t['confirm']}"): (
            banks[t["bank"]],
            t["track"],
            str(t["n"]),
            str(t["confirm"]),
        )
        for t in data["traces"]
    }
    frontier = _index(data["frontier"], "group", "method")
    axes = _index(data["matched"], "group", "method", "ref", "axis")
    triggers = _index(data["common_triggers"], "group", "method", "ref")
    joint = _index(data["joint"], "group", "method", "ref")
    with path.open(encoding="utf-8-sig", newline="") as f:
        rows = _index(csv.DictReader(f), "开发库", "轨道", "状态数", "复核次数", "新版", "参照")
    for key, j in joint.items():
        g, m, ref = key
        left, right = frontier[g, m], frontier[g, ref]
        c, p, cover, cap = (axes[*key, a] for a in ("cost", "gain", "coverage", "hair"))
        expected = {
            "配对状态数": left["paired"],
            "新版原追加代价%": left["cost"],
            "参照原追加代价%": right["cost"],
            "新版原WES降幅(百分点)": left["gain"],
            "参照原WES降幅(百分点)": right["gain"],
            "共同追加代价%": c["target"],
            "等代价新版WES降幅(百分点)": c["new_gain"],
            "等代价参照WES降幅(百分点)": c["ref_gain"],
            "等代价降幅差(新版减参照,百分点)": c["diff_gain"],
            "等代价有害率差(百分点)": c["diff_hair"],
            "共同WES降幅(百分点)": p["target"],
            "等峰值新版追加代价%": p["new_cost"],
            "等峰值参照追加代价%": p["ref_cost"],
            "等峰值代价差(新版减参照,百分点)": p["diff_cost"],
            "等峰值有害率差(百分点)": p["diff_hair"],
            "共同触发数": triggers[key]["both"],
            "其中措施相同": triggers[key]["same"],
            "三项改善及有害率要求": status[j["status"]],
            "三项达标新版追加代价%": j["new_cost"],
            "三项达标代价差(新版减参照,百分点)": j["diff_cost"],
            "等覆盖WES降幅差(百分点)": cover["diff_gain"],
            "等有害率上限WES降幅差(百分点)": cap["diff_gain"],
        }
        row = rows[*labels[g], m, ref]
        _require(len(row) == 6 + len(expected), f"Unexpected P0 columns {key}")
        for field, value in expected.items():
            raw = row[field]
            if isinstance(value, (float, int)):
                valid = raw != "—" and float(raw) == round(value, 6)
            else:
                valid = raw == ("—" if value is None else value)
            _require(valid, f"P0 CSV {key} {field}: {raw} vs {value}")
    _agreement(audit, P0_CSV.name, len(joint), len(rows))
    return frontier, axes


def _efficiency(workspace, audit, overview):
    data = _read_archive(workspace / P0, "p0", audit, P0_TABLES)
    _p0_audit(data, audit)
    frontier, axes = _check_p0_csv(workspace / P0_CSV, data, audit)
    five = _index(data["matched_five"], "group", "method", "axis")
    output = []
    for row in overview:
        if (row["axis"], row["level"]) != ("weighted", 1):
            continue
        group = f"{MAIN}|n={row['pool']}|c=1"
        costs = {m: frontier[group, m]["cost"] for m in CORE}
        gains = {m: frontier[group, m]["gain"] for m in CORE}
        cstar, gstar = min(costs.values()), min(gains.values())
        methods = {}
        for m in CORE:
            base = row["methods"][m]
            _check(
                frontier[group, m],
                dict(
                    cost=-base["saving_pct"],
                    gain=base["gain"],
                    paired=base["n"],
                    qualified=base["ok"],
                    covered=base["acted"],
                ),
                (group, m),
            )
            cost, gain = costs[m], gains[m]
            aligned = five[group, m, "cost"]
            inverse = five[group, m, "gain"]
            for target, original, match in ((cstar, cost, aligned), (gstar, gain, inverse)):
                if target > paper_b_p0.EPS:
                    probability = target / original
                    _check(
                        match,
                        dict(
                            status="matched",
                            p=probability,
                            target=target,
                            cost=cost * probability,
                            gain=gain * probability,
                        ),
                        (group, m),
                    )
                else:
                    _check(
                        match,
                        dict(status="no_positive_overlap", p=None, target=None, cost=None, gain=None),
                        (group, m),
                    )
            methods[m] = dict(
                orig_cost_increase_pct=cost,
                orig_peak_gain_pp=gain,
                efficiency_ratio_pp_per_pct=gain / cost if cost > 0 else None,
                equalized_cost_peak_gain_pp=aligned["gain"],
                equalized_peak_cost_increase_pct=inverse["cost"],
            )
        pairwise = []
        for m, ref in product(CORE[:3], CORE[3:]):
            c, p = (axes[group, m, ref, a] for a in ("cost", "gain"))
            pairwise.append(
                dict(
                    left=m,
                    right=ref,
                    common_cost_pct=c["target"],
                    common_peak_pp=p["target"],
                    peak_gain_pp={m: c["new_gain"], ref: c["ref_gain"]},
                    cost_increase_pct={m: p["new_cost"], ref: p["ref_cost"]},
                )
            )
        output.append(
            dict(
                bank=MAIN,
                pool=row["pool"],
                confirm=1,
                n=row["methods"]["A5o"]["n"],
                c_star_pct=cstar if cstar > paper_b_p0.EPS else None,
                g_star_pp=gstar if gstar > paper_b_p0.EPS else None,
                cost_status=five[group, "A5o", "cost"]["status"],
                peak_status=five[group, "A5o", "gain"]["status"],
                methods=methods,
                pairwise_targets=pairwise,
            )
        )
    return output


DEFINITIONS = {
    "support": "One record per history × search rotation × world. Pools are nested. Confirm counts are separate.",
    "axes": "Weighted levels are alpha. Time cap and exposure floor levels are s/ped, inclusive within 1e-9. Time cap also requires saved_E > 1e-9.",
    "opportunities": "Records with any qualifying active action under the specified target. Formal opportunities are audited separately.",
    "counts": "acted = ok + failed. Physical failure and missed contract can overlap. over and short count cap and floor misses respectively.",
    "harm": "Archived active-intervention harm flag, distinct from hard (active hard exceedances). For constrained targets the safe-base test uses added travel time.",
    "recall_pct": "100 × ok / opportunities.",
    "precision_pct": "100 × ok / acted. Null for any undefined ratio.",
    "no_opportunity": "n - opportunities = false_act + correct_hold.",
    "physical_means": "extra_T = T - T0, saved_E = E0 - E and extra_P = P - P0 in s/ped over all records including holds and failures.",
    "credit": "Sum of saved_E on qualifying interventions divided by n (s/ped).",
    "time_per_hit": "Total extra_T over all records divided by ok (s/ped per hit).",
    "gain": "Mean reduction in maximum capacity exceedance ratio (percentage points).",
    "duration": "Mean reduction in longest event duration (seconds).",
    "mean_queries": "Archived calls per decision fold, averaged over folds.",
    "uniform": "Counts averaged across ten seeds, rates computed from pooled counts.",
    "cost": "J = alpha × T + E + P. Constrained targets use alpha=1 for descriptive cost changes, as in the ablation panel.",
    "saving_pct": "Archived weighted objectives only. 100 × sum(J0 - J) / sum(J0), a ratio of totals. Positive means saving.",
    "relative_cost_change_pct": "Eq. 5.2. Mean of 100 × (J - J0) / J0 on records with J0 > 0. Negative means saving, positive means increase.",
    "replanning_vs_frozen": "Re-score the alpha=1 decision on the same held cells under the target. ok_gain = replanned_ok - frozen_ok.",
    "paired_comparisons": "Left minus right means of extra_T and saved_E (s/ped) on joint successes only. Null when joint_ok=0.",
    "cost_peak_efficiency": "P0 c_m uses the equal-weight ratio of totals, g_m is mean peak reduction in pp. Use unrounded archive values checked against the six-decimal CSV. Five-way c* and g* are the respective minima only when positive. No positive overlap gives null. Pair-specific targets are separate.",
}


def build_report(workspace=ROOT):
    workspace = Path(workspace)
    freeze = reporting.validate_freeze_alignment(workspace)
    contract = reporting.load_contract(workspace)
    _require(freeze["freeze_sources_verified"] == 8, "Incomplete freeze")
    for key, dim, main in (("fzm", 5, True), ("fzm_2d", 2, False)):
        _check(
            reporting.scene_spec(key, contract), dict(latent_dim=dim, included_in_primary_tables=main), key
        )
    inputs = (reporting.CONTRACT_RELPATH, reporting.FREEZE_RELPATH, CONSTRAINTS, ABLATION, P0, P0_CSV)
    hashes = {str(p): sha(workspace / p) for p in inputs}
    audit = dict(simulation_runs=0, freeze=freeze, input_sha256=hashes, csv_manifest_rows={}, comparisons={})
    constraints = _read_archive(
        workspace / CONSTRAINTS,
        "constraints",
        audit,
        ("results", "original_rescored", "matched", "exceptions", "folds", "formal_opportunities", "panel"),
    )
    ablation = _read_archive(
        workspace / ABLATION,
        "ablation",
        audit,
        ("results", "paired", "contrasts", "folds", "panel", "selection"),
    )
    _check(
        ablation["preset"],
        dict(constrained_sha256=hashes[str(CONSTRAINTS)], prior_sha256=hashes[str(P0)]),
        "Archive bindings",
    )
    report = _rotation_reports(constraints, ablation, audit)
    report["cost_peak_efficiency_5d"] = _efficiency(workspace, audit, report["main_5d_overview"])
    checks = [v for k, v in audit["comparisons"].items() if k.endswith(".csv")]
    audit["csv_rows_compared"] = sum(c["rows_checked"] for c in checks)
    audit["csv_agreement_pct"] = 100 * sum(c["matched"] for c in checks) / audit["csv_rows_compared"]
    audit["scope"] = (
        "csv_manifest_rows counts SHA-256 and row-count checks for every scored CSV. "
        "comparisons counts row-level checks of report inputs. Shared projections are counted separately. "
        "Derived floats use 1e-9 absolute or 1e-12 relative tolerance. The P0 export uses six decimals."
    )
    return dict(
        schema="paper_b_sec54_standardized_metrics_v1",
        audit=audit,
        method_catalog=_catalog(contract),
        definitions=DEFINITIONS,
        **report,
    )


def main():
    report = build_report()
    write(ROOT / OUTPUT, report)
    for name, check in report["audit"]["comparisons"].items():
        print(f"{name}: {check['matched']}/{check['rows_checked']} ({check['agreement_pct']}%)")
    print(f"Wrote {OUTPUT}")


if __name__ == "__main__":
    main()
