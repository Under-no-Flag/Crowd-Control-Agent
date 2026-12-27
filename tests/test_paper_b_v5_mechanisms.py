"""Regression checks on actual paid replays and the two generated V5 reports."""

import csv
import json
import math
import sys
from collections import Counter
from dataclasses import replace
from io import StringIO
from itertools import product
from statistics import mean, median
from zipfile import ZipFile

import pytest

from crowd_control_agent.evaluation import paper_b_sec54_report as s54, paper_b_sec55_report as s55
from crowd_control_agent.evaluation import paper_b_v5_mechanisms as m
from crowd_control_agent.provenance import digest, read, sha


@pytest.fixture(scope="module")
def sections():
    return read(m.ROOT / m.SEC54_OUTPUT), read(m.ROOT / m.SEC55_OUTPUT)


def _setting(row):
    return m.Setting(*(row[k] for k in m.GROUP))


def _rows(archive, name):
    with ZipFile(m.ROOT / archive) as data:
        text = data.read(f"scored/{name}.csv").decode("utf-8-sig")
    return [{k: s54._parse(v) for k, v in row.items()} for row in csv.DictReader(StringIO(text))]


def _fold(setting, method, index=0, search=0):
    h, predictions, costs, cfg, fit, preset = m._history(m.ROOT, setting.bank, setting.pool, index)
    orders = list(m.rotations(len(h.native_seeds), setting.confirm))[search]
    macro = predictions[search if h.order_tasks else 0]
    if setting.axis == "time_cap":
        macro = {w: {a: replace(y, J=0.0) for a, y in arms.items()} for w, arms in macro.items()}
    return m._run_fold(h, macro, costs, setting, orders, method, cfg, fit, preset)


def test_offline_audit_and_method_keys(sections):
    freeze = m.reporting.validate_v5_freeze_alignment(m.ROOT)
    for doc, settings, n in zip(sections, (92, 24), (3312, 1648), strict=True):
        assert json.loads(json.dumps(doc, allow_nan=False)) == doc
        audit = doc["audit"]
        assert audit["simulation_runs"] == 0
        assert audit["freeze"]["v5_sources_verified"] == freeze["v5_sources_verified"] == 4
        assert audit["freeze"]["upstream_v4"]["freeze_sources_verified"] == 8
        assert audit["csv_agreement_pct"] == 100
        assert audit["shared_v5_headline_cells"] == audit["shared_control_headline_cells"] == 40
        assert audit["settings"] == settings
        assert audit["unique_decisions_both_reports"] == 4240
        assert audit["rotations"]["decisions"] == n
        assert audit["rotations"]["max_queries"] == 32
        assert audit["rotations"]["eval_order_leaks"] == 0
        for p in (m.ABLATION, m.CONSTRAINTS, m.reporting.V5_FREEZE_RELPATH):
            assert sha(m.ROOT / p) == audit["input_sha256"][str(p)]
        methods = doc["method_catalog"]
        assert not {"A5o", "A4a"}.intersection(methods)
        assert methods["V5"]["display_name"] == "PhysRes-Active"
        assert methods["V5-FixedR"]["radius"] == 2.0
    assert sha(m.ROOT / m.RELAXATION) == sections[1]["audit"]["input_sha256"][str(m.RELAXATION)]


def test_policy_and_small_box_review_limit():
    assert [m.min_box_support(n) for n in (12, 32, 96)] == [3, 7, 20]
    assert all(m._policy(n).dead_arm for n in (12, 32, 96))
    with pytest.raises(ValueError):
        m.min_box_support(16)
    with pytest.raises(ValueError):
        m.replay_rotations(workers=0)
    single = _fold(m.Setting(m.SUPP, 12, 1, "time_cap", 120), m.FIXED, index=1)
    (review,) = single["attempts"]
    assert 3 <= review["support"] < 7
    assert single["review_orders"] == [1] and review["orders"] == 1
    assert review["charged"] == 4 and review["assimilated"] == 3
    double = _fold(m.Setting(m.SUPP, 12, 2, "weighted", 1), m.FIXED, index=1)
    assert double["review_orders"] == [1, 2]
    assert double["eval_orders"] == single["eval_orders"] == [3, 4]
    assert double["search_q"] == 24 and double["confirm_q"] == 8
    assert double["attempts"][0]["orders"] == 2
    assert not double["conditional"] and len(double["ids"]) == 12


@pytest.mark.parametrize("pool,method", [(32, m.V5), (32, m.FIXED), (96, m.V5)])
def test_rotation_matches_unmodified_gate(pool, method):
    """At N>=32 a single-review rotation needs no adaptation of the frozen decision loop."""
    s = m.Setting(m.MAIN, pool, 1, "weighted", 1)
    r = _fold(s, method)
    h, preds, _, cfg, fit, _ = m._history(m.ROOT, m.MAIN, pool, 0)
    orders = next(m.rotations(len(h.native_seeds), 1))
    backend = m.MultiOrderReplay(h, *orders)
    task = m.blind_task(backend.fold_task(32))
    settings = dict(
        rule=m.Rule(**cfg["thresholds"]),
        soft=cfg["soft"],
        calibrated=m._radius(fit, task) if method == m.V5 else 2.0,
        focus_after=cfg["focus_after"],
        focus_share=cfg["focus_share"],
    )
    diag = {"attempts": []}
    ledger = m.PricedQueryLedger(task, backend)
    result = m.gate.decide(task, m.Public(task, preds[0]), ledger, settings, m._policy(pool), diag)
    assert digest(backend.calls) == r["calls_sha256"]
    assert result.queries_used == r["queries"]
    assert r["action"] == (result.conditional_thresholds or {}).get("action", result.action)
    if result.conditional_thresholds:
        assert list(result.conditional_thresholds["covered_world_ids"]) == r["ids"]
    for entry, actual in zip(diag["attempts"], r["attempts"], strict=True):
        for key in ("action", "status", "grade", "search_queries", "support", "orders"):
            assert entry[key] == actual[key]
    with pytest.raises(KeyError):
        backend(task.history_id, task.pool[0].world_id, "u0", backend.eval_seeds[0])


def test_proposals_restricted_before_review():
    s = m.Setting(m.MAIN, 32, 1, "weighted", 1)
    fixed, direct, strict = (_fold(s, variant) for variant in (m.FIXED, m.DIRECT, m.STRICT))
    assert fixed["conditional"] and fixed["action"] == "u4"
    assert direct["action"] == "u0" and not direct["attempts"]
    assert strict["action"] == "u2" and strict["grade"] == "C1"
    assert len({r["calls_sha256"] for r in (fixed, direct, strict)}) == 3
    live = _fold(s, m.DIRECT, index=1, search=1)
    assert len(live["ids"]) == 32 and not live["conditional"]
    assert all(a["support"] == 32 for a in live["attempts"])


def test_full_grids_and_archived_baselines(sections):
    s, _ = sections
    assert s["supplementary_2d_overview"] == s["supplementary_2d"]["overview"]
    rows = s["main_5d_overview"] + s["supplementary_2d_overview"]
    assert set(map(_setting, rows)) == {c + g for c, g in product(s54.COHORTS, s54.HEADLINES)}
    assert all(set(r["methods"]) == {*m.CORE, *s54.EXTRA} for r in s["main_5d_overview"])
    assert all("fixed-u4" in r["methods"] for r in s["supplementary_2d_overview"])
    scans = s["full_scans_5d"], s["supplementary_2d"]["full_scans"]
    grid = {_setting(r): r["methods"] for table in scans for group in table.values() for r in group}
    assert set(grid) == {c + g for c, g in product(s54.COHORTS, s54.GOALS)}
    for setting, methods in grid.items():
        for name in (m.V5, m.FIXED):
            x = methods[name]
            assert x.keys() == methods["A3a"].keys()
            assert x["n"] == setting.pool * s55.ROTATIONS[setting.bank]
            assert x["acted"] == x["ok"] + x["failed"]
            assert x["n"] - x["opportunities"] == x["false_act"] + x["correct_hold"]
            assert 0 < x["mean_queries"] <= 32
        if setting.bank == m.SUPP:
            assert methods[m.V5] == methods[m.FIXED]
    for r in _rows(m.CONSTRAINTS, "results"):
        if r["method"] in ("A3a", "v2.2", "v3-hier"):
            result = grid[_setting(r)][r["method"]]
            for k in ("mean_queries", "n", "ok", "acted", "hard", "harm", "extra_T", "saved_E", "gain"):
                assert result[k] == pytest.approx(r[k])


def test_shared_cost_targets_pairs_and_frozen_plan(sections):
    s = sections[0]
    grid = {_setting(r): r["methods"] for group in s["full_scans_5d"].values() for r in group}
    assert len(s["cost_peak_efficiency_5d"]) == 2
    for row in s["cost_peak_efficiency_5d"]:
        origin = grid[m.MAIN, row["pool"], 1, "weighted", 1]
        c = min(-origin[name]["saving_pct"] for name in m.CORE)
        g = min(origin[name]["gain"] for name in m.CORE)
        assert row["c_star_pct"] == (c if c > 0 else None)
        assert row["g_star_pp"] == (g if g > 0 else None)
        assert len(row["pairwise_targets"]) == 6
        for name, x in row["methods"].items():
            cost = -origin[name]["saving_pct"]
            gain = origin[name]["gain"]
            assert x["orig_cost_increase_pct"] == cost
            assert x["orig_peak_gain_pp"] == gain
            if c > 0:
                assert x["equalized_cost_peak_gain_pp"] == pytest.approx(gain * c / cost)
            if g > 0:
                assert x["equalized_peak_cost_increase_pct"] == pytest.approx(cost * g / gain)
    assert len(s["replanning_vs_frozen"]) == 36
    for row in s["replanning_vs_frozen"]:
        setting, method = _setting(row), row["method"]
        base = grid[setting._replace(axis="weighted", level=1)][method]
        new = grid[setting][method]
        assert method in (m.V5, m.FIXED)
        assert row["ok_gain"] == new["ok"] - row["frozen_ok"]
        for k in ("extra_T", "saved_E", "hard"):
            assert row["frozen_" + k] == pytest.approx(base[k])
            assert row["replanned_" + k] == pytest.approx(new[k])
    assert len(s["paired_comparisons_5d"]) == 30
    headline = {_setting(r): r["methods"] for r in s["main_5d_overview"]}
    for row in s["paired_comparisons_5d"]:
        for side in ("left", "right"):
            assert row["joint_ok"] + row[side + "_only_ok"] == headline[_setting(row)][row[side]]["ok"]


def test_component_ablations_and_paired_lifts(sections):
    report = sections[1]
    main = report["component_ablations_5d"]
    controls = {}
    for r in _rows(m.ABLATION, "results"):
        if r["method"] in m.BASELINES:
            controls[_setting(dict(r, pool=r["n"])), r["method"]] = r
    for group, settings in (
        (main, s55.MAIN_SETTINGS),
        (report["supplementary_2d_ablation"], s55.SUPP_SETTINGS),
        (report["section_5_6_2"], s55.AUDIT_SETTINGS[-3:]),
    ):
        assert tuple(map(_setting, group["settings"])) == settings
        for row in group["settings"]:
            methods = row["methods"]
            assert set(methods) == {*m.VARIANTS, *m.BASELINES}
            assert methods[m.DIRECT]["cond_hits"] == 0
            for name in m.BASELINES:
                original = controls[_setting(row), name]
                for k in s55.COUNTS:
                    assert methods[name][k] == pytest.approx(original[k])
            for x in methods.values():
                assert x["hit"] == pytest.approx(x["cond_hits"] + x["direct_hits"])
                assert x["recall_pct"] == pytest.approx(100 * x["hit"] / row["opportunities"])
                if x["acted"]:
                    assert x["precision_pct"] == pytest.approx(100 * x["hit"] / x["acted"])
                else:
                    assert x["precision_pct"] is None
    lifts = (35.299887934769814, 11.7474263603193, 20.050450701842408)
    for (label, comparator), expected in zip(m.COMPARISONS.items(), lifts, strict=True):
        diffs = [
            r["methods"][m.FIXED]["recall_pct"] - r["methods"][comparator]["recall_pct"]
            for r in main["settings"]
        ]
        assert mean(diffs) == pytest.approx(expected)
        assert main["summary"][label]["mean_recall_lift_pp"] == pytest.approx(expected)
    assert main["summary"]["total_hard"] == {m.FIXED: 0, "uniform": 12}
    assert m._crosscheck(*sections) == 40


def test_highest_tiers_cover_all_channels_and_rotations(sections):
    results = sections[1]["hierarchical_uncertainty_usage"]
    for variant, expected in ((m.V5, (8, 2, 102)), (m.FIXED, (86, 22, 4))):
        data = results[variant]
        rows = data["decisions"]
        assert len({_setting(x) + (x["history"], x["search"]) for x in rows}) == len(rows) == 412
        assert Counter(r["bank"] for r in rows) == {m.MAIN: 60, s55.ITW: 40, s55.I21: 12, m.SUPP: 300}
        for item in rows:
            assert item["highest"] == max(item["H"], item["S"], key=m.TIERS.index)
            assert not set(item["eval_orders"]).intersection([item["search"], *item["review_orders"]])
            assert item["search_q"] + item["confirm_q"] <= 32
            assert item["confirm_q"] == sum(a["charged"] for a in item["attempts"])
            for a in item["attempts"]:
                assert a["orders"] == item["confirm"] == len(item["review_orders"])
                assert a["support"] >= math.ceil(0.2 * item["pool"])
                assert 0 <= a["assimilated"] <= a["charged"]
        for summary, is_2d, counts in (
            (data["main_5d"]["combined_5d"], False, expected),
            (data["supplementary_2d"]["fzm_2d"], True, (261, 3, 36)),
        ):
            assert tuple(summary["highest"][tier] for tier in m.TIERS) == counts
            for field in ("H", "S", "highest"):
                assert Counter(r[field] for r in rows if (r["bank"] == m.SUPP) == is_2d) == Counter(
                    summary[field]
                )

    def two_d(v):
        return [r for r in results[v]["decisions"] if r["bank"] == m.SUPP]

    assert two_d(m.V5) == two_d(m.FIXED)


def test_coverage_bounds_and_itaewon_support(sections):
    groups = sections[1]["section_5_6_2"]["coverage_bounds"]
    assert [(r["bank"], r["pool"], r["known"]["K_box"], r["known"]["K_star"]) for r in groups] == [
        (m.MAIN, 32, 168, 168),
        (m.MAIN, 96, 538, 538),
        (s55.ITW, 12, 15, 15),
        (s55.I21, 32, 10, 0),
        (s55.I21, 96, 16, 0),
    ]
    for group in groups:
        for row in group["rotations"]:
            for x in (row["known"], row["optimistic"]):
                assert 0 <= x["K_star"] <= x["K_box"] <= x["K_one"] <= x["K_read"] <= x["O"]
                assert x["K_star"] == (x["K_box"] if x["K_box"] >= group["min_box_support"] else 0)


def _inside(point, candidate):
    return all(lo <= point[k] <= hi for k, (lo, hi) in candidate["box_bounds"].items())


def test_v14_scores_search_targets_and_effective_box(sections):
    trace = sections[1]["online_trajectories"]["fzm1-v14"]
    assert [w["world"] for w in trace["scenarios"]] == list(range(32))
    assert trace["held_truth"] == dict(square_blind_stock_people=116.0, crossing_people_min=131.897461)
    assert [r["n"] for r in trace["steps"]] == list(range(1, 25))
    for r in trace["steps"]:
        rows = r["candidate_scores"]
        assert len({(v["world"], v["action"]) for v in rows}) == r["remaining_candidates"] == len(rows)
        maxima = [0.0] * 32
        for v in rows:
            assert v["cost"] in (1, 2) and v["factor"] in (0.25, 1.0)
            assert v["raw"] == v["factor"] * v["unpenalized"]
            maxima[v["world"]] = max(maxima[v["world"]], v["raw"])
        assert r["max_score"] == max(maxima)
        assert r["scenario_scores_raw"] == maxima
        assert r["scenario_scores_normalized"] == pytest.approx([v / max(maxima) for v in maxima])
        if r["n"] < 24:
            assert trace["steps"][r["n"]]["query"] == r["next_paid_key"]
        if r["score_source"] == "online":
            best = max(rows, key=lambda x: x["raw"])
            assert r["next_selected"] == [best["world"], best["action"]]
            assert trace["steps"][r["n"] + best["cost"] - 1]["query"][:2] == r["next_selected"]
        else:
            assert r["selection_source"] in {"initial_tails", "pending_pair", "checkpoint"}
        if d := r["leading_rule"]:
            assert d["covered_worlds"] == [w["world"] for w in trace["scenarios"] if _inside(w, d)]
            assert set(d["witnesses"]) <= set(d["covered_worlds"])
    expected = [
        (8, 149, 10.743783972, "u4", "C2", 9),
        (14, 40, 2.429638688, "u4", "C2", 17),
        (17, 40, 1.843074117, "u2", "C1", 19),
        (24, 34, 1.133082627, "u2", "C1", 12),
    ]
    for n, count, peak, action, grade, support in expected:
        r = trace["steps"][n - 1]
        assert (r["remaining_candidates"], r["max_score"]) == (count, pytest.approx(peak))
        d = r["leading_rule"]
        assert (d["action"], d["grade"], d["support"]) == (action, grade, support)
    assert trace["steps"][16]["selection_source"] == "pending_pair"
    assert trace["steps"][16]["next_selected"] == [5, "u1"]
    assert trace["steps"][-1]["next_selected"] is None
    assert any(x["factor"] == 0.25 for x in trace["steps"][13]["candidate_scores"])
    cp = trace["checkpoint"]
    first, second = cp["attempts"]
    assert cp["attempts_replayed"] == 2 and cp["queries_used"] == 32
    assert [x["witnesses"] for x in cp["attempts"]] == [[19, 29], [13, 8]]
    assert first["status"] == second["status"] == "pass"
    assert (
        first["model_size_before"] == 24 and first["model_size_after"] == second["model_size_before"] == 28
    )
    assert len(first["assimilated_keys"]) == 4
    assert set(first["covered_worlds"]) < set(second["covered_worlds"])
    assert len(second["covered_worlds"]) == 19
    assert not _inside(trace["held_truth"], second)
    assert cp["issued_action"] == "u2" and cp["held_action"] == "u0"


def test_v09_hard_radii_match_independent_archived_ledger(sections):
    trace = sections[1]["online_trajectories"]["fzm1-v09"]
    with ZipFile(m.ROOT / m.RELAXATION) as z:
        old = json.loads(z.read("policy/fzm1-v09-n15.json"))["decisions"]["hier"]
    comparison, steps = trace["v4_comparison"], trace["steps"]
    assert comparison["first_seven_queries"] == old["calls"][:7] == [r["query"] for r in steps[:7]]
    assert len(steps) == 24 and all(set(x["hard_radii"]) == {f"u{i}" for i in range(6)} for x in steps)
    assert steps[6]["hard_radii"] == comparison["v4_step_7_hard_radii"]
    assert {round(r, 4) for r in steps[5]["hard_radii"].values()} == {0.1592}
    assert [round(steps[6]["hard_radii"][f"u{i}"], 4) for i in range(6)] == [0.1592] * 5 + [0.7974]
    assert [a["action"] for a in trace["checkpoint"]["attempts"]] == ["u4", "u1"]
    for a in trace["checkpoint"]["attempts"]:
        assert a["status"] == "reject" and a["failed"] == {"17": "safety"}
        assert a["witness_checks"][0] == dict(world=17, status="reject", reason="safety")
    assert trace["checkpoint"]["confirmation_queries"] == 7


def test_timing_denominators_exclude_all_missing_outcomes(sections):
    timing = sections[1]["kernel_solver_efficiency"]["stage25_n15"]
    assert (timing["track"], timing["budget"], timing["taxonomy"]) == ("n15", 32, "Tax-S")
    assert len({r["history"] for r in timing["histories"]}) == 46
    for scene, n in [("fzm", 24), ("itw", 22), ("all", 46)]:
        rows = [r for r in timing["histories"] if scene == "all" or r["scene"] == scene]
        times = [r["solver_ms"] for r in rows if r["solver_ms"] is not None]
        stats = timing[scene]
        assert n == len(rows) == stats["histories"] == stats["common_prefix"]["n"]
        assert len(times) == stats["completed"] == n - stats["incomplete"]
        assert stats["mean_solver_ms"] == pytest.approx(mean(times))
        assert stats["median_solver_ms"] == median(times)
        for r in rows:
            if r["solver_ms"] is None:
                assert r["first_missing_key"] in r["missing_keys"]
                assert r["available_queries"] < r["queries"]
            else:
                assert r["solver_ms"] > r["time_to_request_23_ms"] > 0
                assert r["available_queries"] == r["queries"] <= 32
    assert timing["all"]["completed"] >= 39


@pytest.fixture(scope="module")
def internal():
    if not (m.ROOT / m.CELLS).is_file():
        pytest.skip("The Stage 2.5 paid cache is external to Git")
    audit = {"input_sha256": {}}
    cases, truth, anchor = m._internal_inputs(m.ROOT, audit)
    refs = m._sealed_decisions(m.ROOT, audit)
    return cases, truth, anchor, refs


def test_fresh_internal_traces_and_gap_fail_closed(sections, internal):
    cases, truth, anchor, refs = internal
    assert Counter(x.scene for x in cases.values()) == {"fzm": 24, "itw": 22}
    assert cases.keys() == refs.keys()
    profile = sys.getprofile()
    searches = {h: m._time_one(cases[h], refs[h])[1] for h in m.CASES}
    audit = {"input_sha256": {}}
    readings = m._validate_held(m.ROOT, cases, truth, audit)
    assert audit["held_worlds_verified"] == 46 * 32
    for h in m.CASES:
        observed = m._trace(cases[h], searches[h], refs[h], readings[h], anchor)
        assert sys.getprofile() is profile
        stored = sections[1]["online_trajectories"][h]
        assert [r["query"] for r in observed["steps"]] == [r["query"] for r in stored["steps"]]
        for a, b in zip(observed["steps"], stored["steps"], strict=True):
            assert a["hard_radii"] == pytest.approx(b["hard_radii"])
            assert a["leading_rule"] == b["leading_rule"]
            if "scenario_scores_raw" in a:
                assert a["scenario_scores_raw"] == pytest.approx(b["scenario_scores_raw"])
    case = cases["fzm1-v14"]
    with pytest.raises(ValueError, match="Invalid paid stream"):
        m._paid(case, case.task.history_id, 0, "u0", case.task.certification_seeds[0])
    damaged = replace(case, outcomes=dict(case.outcomes))
    gap = (19, "u2", case.task.search_seeds[1])
    damaged.outcomes.pop(gap)
    result, search = m._time_one(damaged, refs[case.task.history_id])
    assert result["solver_ms"] is None and result["first_missing_key"] == list(gap)
    assert search == searches[case.task.history_id]
    with pytest.raises(ValueError, match="Incomplete trace"):
        m._observe_gate(damaged)
    assert sys.getprofile() is profile


def test_supplement_is_read_only_and_bound_to_exact_key(internal, tmp_path):
    cases, _, _, refs = internal
    h = "fzm1-v14"
    case = replace(cases[h], outcomes=cases[h].outcomes.copy())
    gap = (19, "u2", case.task.search_seeds[1])
    previous = case.outcomes.pop(gap)
    key = ("n15", h, *gap)
    with ZipFile(m.ROOT / m.RELAXATION) as archive:
        (doc,) = [r[-1] for r in m._read_member(archive, "extra.xz") if tuple(r[1:6]) == key]
    path = m.phase3_core.cell_path(tmp_path / "fzm_ta_val_search", key)
    audit = {}
    m.write(path, dict(doc, seed=42))
    with pytest.raises(ValueError, match="Invalid cell_sha256"):
        m._add_supplement(case, tmp_path, audit)
    with pytest.raises(ValueError, match="Unmatched paid cell"):
        m._native_cell(doc, key, "wrong-registration")
    assert gap not in case.outcomes
    m.write(path, doc)
    before = sha(path)
    m._add_supplement(case, tmp_path, audit)
    assert m.compact(case.outcomes[gap]) == m.compact(previous)
    assert audit["supplemental_cell_sha256"][str(path.relative_to(tmp_path))] == doc["cell_sha256"]
    result, _ = m._time_one(case, refs[h])
    assert result["solver_ms"] > 0 and result["available_queries"] == 32
    assert sha(path) == before
