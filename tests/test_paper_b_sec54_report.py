"""Offline regression and denominator checks for the Section 5.4 report."""

import json
from itertools import product

import pytest

from crowd_control_agent.evaluation import paper_b_sec54_report as report54


@pytest.fixture(scope="module")
def report():
    return report54.build_report()


def _row(rows, **key):
    (row,) = [r for r in rows if all(r[k] == v for k, v in key.items())]
    return row


def test_freeze_contract_and_full_archive_coverage(report):
    audit = report["audit"]
    assert audit["simulation_runs"] == 0
    assert audit["freeze"]["freeze_sources_verified"] == 8
    assert len(audit["csv_manifest_rows"]) == 29
    assert sum(audit["csv_manifest_rows"].values()) == 110910
    counts = {
        "constraints/folds.csv": 8280,
        "constraints/results.csv": 460,
        "constraints/exceptions.csv": 1135,
        "constraints/matched.csv": 920,
        "constraints/original_rescored.csv": 320,
        "constraints/formal_opportunities.csv": 23,
        "ablation/results.csv": 384,
        "ablation/folds.csv": 10300,
        "ablation/paired.csv": 9888,
        "ablation/contrasts.csv": 360,
        "p0/frontier.csv": 60,
        "p0/matched_five.csv": 150,
        "p0/matched.csv": 540,
        "p0/joint.csv": 60,
        "p0/common_triggers.csv": 60,
        report54.P0_CSV.name: 60,
        "shared_method_projections": 60,
    }
    for name, count in counts.items():
        assert audit["comparisons"][name] == dict(matched=count, rows_checked=count, agreement_pct=100)
    assert audit["csv_rows_compared"] == 33000
    assert audit["csv_agreement_pct"] == 100
    methods = report["method_catalog"]
    assert methods["A5o"]["display_name"] == "PhysRes-Active"
    assert methods["A5o"]["category"] == "primary"
    assert methods["A4a"]["category"] == "ablation"
    assert methods["fixed-LOHO"]["contract_id"] == "Static-1D-LOO"
    assert methods["v2.2-C12"]["display_name"] != methods["v2.2"]["display_name"]
    assert json.loads(json.dumps(report, allow_nan=False)) == report


def test_main_sections_keep_5d_rotations_separate(report):
    for name in (
        "main_5d_overview",
        "replanning_vs_frozen",
        "cost_peak_efficiency_5d",
        "paired_comparisons_5d",
    ):
        rows = report[name]
        assert {(r["bank"], r["pool"], r["confirm"]) for r in rows} == {
            ("fzm_p2_dev", 32, 1),
            ("fzm_p2_dev", 96, 1),
        }
    main = report["main_5d_overview"]
    assert len(main) == 10
    for pool, (axis, level) in product((32, 96), report54.HEADLINES):
        row = _row(main, pool=pool, axis=axis, level=level)
        assert set(row["methods"]) == {*report54.CORE, *report54.EXTRA}
        for method, m in row["methods"].items():
            assert m["n"] == 6 * pool == m["opportunities"] + m["no_opportunity"]
            assert m["acted"] == pytest.approx(m["ok"] + m["failed"])
            assert m["no_opportunity"] == pytest.approx(m["false_act"] + m["correct_hold"])
            assert m["recall_pct"] == pytest.approx(100 * m["ok"] / m["opportunities"])
            if m["acted"]:
                assert m["precision_pct"] == pytest.approx(100 * m["ok"] / m["acted"])
            else:
                assert m["precision_pct"] is None
            if m["ok"]:
                assert m["time_per_hit"] == pytest.approx(m["extra_T"] * m["n"] / m["ok"])
            else:
                assert m["time_per_hit"] is None
            if method != "uniform":
                assert isinstance(m["ok"], int)
            assert 0 <= m["mean_queries"] <= 32


def test_scans_include_only_archived_methods(report):
    levels = {
        "weighted": (1, 0.5, 0.33, 0.25, 0.2, 0.1, 0.05),
        "time_cap": (0, 30, 60, 90, 105, 120, 150, 180),
        "exposure_floor": (5, 10, 15, 20, 25, 30, 40, 50),
    }
    for axis, values in levels.items():
        scan = report["full_scans_5d"][axis + "_scan"]
        assert len(scan) == 2 * len(values)
        for pool, level in product((32, 96), values):
            row = _row(scan, bank="fzm_p2_dev", pool=pool, confirm=1, axis=axis, level=level)
            expected = {"A5o", "A4a", "A3a", "v2.2", "v3-hier"}
            if (axis, level) in report54.HEADLINES:
                expected.update(("fixed-LOHO", "v2.2-C12"))
                if axis == "time_cap":
                    expected.add("uniform")
                head = _row(report["main_5d_overview"], pool=pool, axis=axis, level=level)
                assert row["methods"] == {m: head["methods"][m] for m in expected}
            assert row["methods"].keys() == expected
    empty = _row(report["full_scans_5d"]["time_cap_scan"], level=0, pool=96)["methods"]["A5o"]
    assert empty["opportunities"] == empty["acted"] == 0
    assert empty["recall_pct"] is empty["precision_pct"] is empty["time_per_hit"] is None


def test_net_saving_and_equation_52_have_distinct_denominators(report):
    methods = _row(report["main_5d_overview"], pool=96, axis="weighted", level=0.1)["methods"]
    assert methods["A5o"]["saving_pct"] == pytest.approx(21.957520817813997)
    assert methods["A5o"]["relative_cost_change_pct"] == pytest.approx(-20.565231431788135)
    # A cheap instance doubles in cost, an expensive one saves 20%. The signs can differ.
    example = dict(
        action="u1",
        grades={"1": ["C1", False]},
        T0=10,
        E0=0,
        P0=0,
        extra_P=0,
        extra_T=10,
        saved_E=0,
        phys=True,
        hard=False,
        gain=0,
        duration=0,
        event=False,
    )
    records = [
        dict(report54._score(r, "weighted", 1), possible=True)
        for r in (example, dict(example, T0=80, E0=20, extra_T=0, saved_E=20))
    ]
    m = report54._summary(records, "weighted", [32])
    assert m["relative_cost_change_pct"] == pytest.approx(40)
    assert m["saving_pct"] == pytest.approx(100 * 10 / 110)


def test_false_actions_overlapping_failures_and_credit(report):
    cap = _row(report["main_5d_overview"], pool=96, axis="time_cap", level=120)["methods"]
    m = cap["A5o"]
    assert (m["opportunities"], m["acted"], m["ok"], m["failed"]) == (571, 484, 475, 9)
    assert (m["physical_fail"], m["missed_contract"], m["over"], m["hard"], m["harm"]) == (5, 7, 5, 0, 5)
    assert (m["no_opportunity"], m["false_act"], m["correct_hold"]) == (5, 3, 2)
    assert m["saved_E"] == pytest.approx(23.0093264514)
    assert m["credit"] == pytest.approx(22.7182909718)
    assert m["saving_pct"] is None
    assert m["relative_cost_change_pct"] == pytest.approx(14.3177650696)
    assert cap["uniform"]["ok"] == pytest.approx(420.9)
    assert cap["uniform"]["precision_pct"] == pytest.approx(100 * 420.9 / 442.8)
    floor = _row(report["main_5d_overview"], pool=96, axis="exposure_floor", level=20)["methods"]
    for method, false, hold in (("A5o", 13, 80), ("A4a", 10, 83), ("fixed-LOHO", 16, 77)):
        m = floor[method]
        assert (m["no_opportunity"], m["false_act"], m["correct_hold"]) == (93, false, hold)


def test_exact_frozen_vs_replanned(report):
    rows = report["replanning_vs_frozen"]
    assert len(rows) == 36
    for pool, method in product((32, 96), ("A5o", "A4a")):
        for axis, levels in (("time_cap", (90, 105, 120, 150, 180)), ("exposure_floor", (10, 15, 20, 25))):
            for level in levels:
                key = dict(axis=axis, level=level, pool=pool)
                x = _row(rows, **key, method=method)
                planned = _row(report["full_scans_5d"][axis + "_scan"], **key)["methods"][method]
                assert x["ok_gain"] == x["replanned_ok"] - x["frozen_ok"]
                for field in ("ok", "over", "short", "saved_E", "extra_T", "hard", "harm"):
                    assert x["replanned_" + field] == planned[field]
                    assert x["frozen_" + field] is not None
    x = _row(rows, pool=96, method="A5o", axis="time_cap", level=120)
    assert (x["frozen_ok"], x["replanned_ok"], x["ok_gain"]) == (216, 475, 259)
    assert (x["frozen_over"], x["replanned_over"], x["frozen_harm"], x["replanned_harm"]) == (24, 5, 0, 5)
    x = _row(rows, pool=96, method="A5o", axis="exposure_floor", level=20)
    assert (x["frozen_short"], x["replanned_short"]) == (31, 13)


def test_intersection_pairing_and_direction(report):
    rows = report["paired_comparisons_5d"]
    assert len(rows) == 30
    for r in rows:
        main = _row(report["main_5d_overview"], pool=r["pool"], axis=r["axis"], level=r["level"])
        for side in ("left", "right"):
            assert r["joint_ok"] + r[side + "_only_ok"] == main["methods"][r[side]]["ok"]
        if not r["joint_ok"]:
            assert r["paired_delta_T_s"] is r["paired_delta_E_s"] is None
    for left, right, both, unique_l, unique_r, dt, de in (
        ("A5o", "A4a", 401, 74, 2, 3.65375541667, 0.30960201705),
        ("A5o", "fixed-LOHO", 285, 190, 2, 5.76402768908, 0.49008261475),
        ("A4a", "fixed-LOHO", 287, 116, 0, 0.60931735268, 0.05408758317),
    ):
        r = _row(rows, pool=96, axis="time_cap", level=120, left=left, right=right)
        assert (r["joint_ok"], r["left_only_ok"], r["right_only_ok"]) == (both, unique_l, unique_r)
        assert (r["paired_delta_T_s"], r["paired_delta_E_s"]) == pytest.approx((dt, de))


def test_five_way_efficiency_and_missing_positive_overlap(report):
    rows = report["cost_peak_efficiency_5d"]
    small, large = (_row(rows, pool=n) for n in (32, 96))
    assert (small["c_star_pct"], small["g_star_pp"]) == pytest.approx((3.15129185978, 5.57231570513))
    for m in small["methods"].values():
        ratio = m["orig_peak_gain_pp"] / m["orig_cost_increase_pct"]
        assert m["efficiency_ratio_pp_per_pct"] == pytest.approx(ratio)
        assert m["equalized_cost_peak_gain_pp"] == pytest.approx(small["c_star_pct"] * ratio)
        assert m["equalized_peak_cost_increase_pct"] == pytest.approx(small["g_star_pp"] / ratio)
    assert small["methods"]["A5o"]["equalized_cost_peak_gain_pp"] == pytest.approx(7.68537232053)
    assert large["c_star_pct"] is large["g_star_pp"] is None
    assert large["methods"]["v3-hier"]["efficiency_ratio_pp_per_pct"] is None
    assert large["cost_status"] == large["peak_status"] == "no_positive_overlap"
    for m in large["methods"].values():
        assert m["equalized_cost_peak_gain_pp"] is m["equalized_peak_cost_increase_pct"] is None
    pair = _row(large["pairwise_targets"], left="A5o", right="v2.2")
    assert pair["common_cost_pct"] == pytest.approx(3.1286429438)


def test_2d_radius_equality_and_fixed_u4(report):
    s = report["supplementary_2d"]
    assert s["a5o_equals_a4a"] and s["default_R0"] == 2
    assert len(s["overview"]) == 10
    for row in s["overview"]:
        assert (row["bank"], row["pool"]) == ("fzm_6r5o_vdi", 12)
        assert row["methods"].keys() == set(report54.SUPP_METHODS)
        assert row["methods"]["A5o"] == row["methods"]["A4a"]
        assert all(m["n"] == 360 for m in row["methods"].values())
    for confirm, delta, saving in ((1, 27.4272506172, 10.8513087132), (2, 27.2411879580, 9.7558136038)):
        r = _row(s["paired_vs_fixed_u4"], confirm=confirm, left="A5o", right="fixed-u4")
        assert r["joint_ok"] == 180
        assert r["paired_delta_T_s"] == pytest.approx(delta)
        assert _row(s["weighted_010_net_saving_pct"], confirm=confirm)["A5o"] == pytest.approx(saving)


def test_refuse_misaligned_or_incomplete_rows():
    with pytest.raises(ValueError, match="Duplicate"):
        report54._index([{"history": "h"}, {"history": "h"}], "history")
    with pytest.raises(ValueError, match="Unpaired"):
        report54._pair({("h", 1, 0): {}}, {("h", 2, 0): {}})
    with pytest.raises(ValueError, match="Incomplete"):
        report54._agreement({}, "folds", 1, 2)
    with pytest.raises(ValueError, match="archived"):
        report54._check(dict(ok=4), dict(ok=3), "bad result")


def test_inclusive_thresholds_require_positive_exposure_gain():
    assert report54._meets("time_cap", 120, 120, 1)
    assert not report54._meets("time_cap", 120, 118, 0)
    assert not report54._meets("time_cap", 120, 120.01, 1)
    assert report54._meets("exposure_floor", 20, 500, 20)
    assert not report54._meets("exposure_floor", 20, 100, 19.99)


def test_p0_rounding_mismatch_is_rejected(tmp_path):
    audit = {"csv_manifest_rows": {}, "comparisons": {}}
    data = report54._read_archive(report54.ROOT / report54.P0, "p0", audit, report54.P0_TABLES)
    original = (report54.ROOT / report54.P0_CSV).read_text(encoding="utf-8-sig")
    changed = tmp_path / "changed.csv"
    changed.write_text(original.replace("18.315984", "18.315985", 1), encoding="utf-8")
    with pytest.raises(ValueError, match="P0 CSV"):
        report54._check_p0_csv(changed, data, audit)
    assert not audit["comparisons"]
