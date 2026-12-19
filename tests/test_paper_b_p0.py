"""Offline P0 diagnostics. No engines, network, or paid cache are needed."""

from collections import defaultdict
from pathlib import Path
from types import SimpleNamespace

import pytest

from crowd_control_agent.analysis.paper_b_p0 import (
    choice_value,
    dominates,
    expand,
    formal,
    grade_breakdown,
    joint,
    matched,
    overlap,
    performance,
    summarize_choices,
)
from crowd_control_agent.experiments.paper_b_p0 import command
from crowd_control_agent.provenance import read


def measures(**changes):
    return dict(
        dict(
            cost=8.0,
            gross=8.0,
            gain=10.0,
            coverage=80.0,
            hair=2.0,
            eir=70.0,
            duration=20.0,
            event_drop=5.0,
            guarded_gain=9.0,
            qualified_gain=8.0,
            delta_J=80.0,
        ),
        **changes,
    )


def test_equal_cost_and_equal_gain_are_reciprocal():
    a, b = measures(), measures(cost=4.0, gain=3.0)
    equal = matched(a, b, "cost")
    assert equal["p_new"] == 0.5 and equal["p_ref"] == 1
    assert equal["diff_cost"] == 0 and equal["diff_gain"] == 2
    assert equal["new_hair"] == 1
    gain = matched(a, b, "gain")
    assert gain["p_new"] == 0.3 and gain["diff_gain"] == 0
    assert gain["diff_cost"] == pytest.approx(-1.6)


@pytest.mark.parametrize("v", [-1, 0])
def test_no_extrapolation_or_paid_target_with_savings(v):
    assert matched(measures(cost=v), measures(), "cost") == dict(axis="cost", status="no_positive_overlap")
    assert matched(measures(gain=v), measures(), "gain")["status"] == "no_positive_overlap"


def test_shared_harm_limit():
    a = measures(hair=0.0)
    assert matched(a, a, "hair")["p_new"] == 1
    cap = matched(a, measures(), "hair")
    assert cap["p_new"] == 1 and cap["p_ref"] == 0


def test_safety_guard_can_change_front():
    a = measures(cost=4.0, hair=3.0)
    assert dominates(a, measures(), False)
    assert not dominates(a, measures(), True)
    assert not dominates(a, a, True)


def test_joint_no_overreach():
    ref = measures(gain=4.0, duration=10.0, event_drop=4.0)
    r = joint(measures(), ref)
    assert r["status"] == "feasible" and r["binding"] == "event_drop"
    assert r["p_new"] == 0.8 and r["diff_cost"] == pytest.approx(-1.6)
    assert joint(measures(hair=4.0), ref)["status"] == "harm_cap"
    assert joint(measures(duration=8.0), ref)["status"] == "insufficient_gain"
    assert joint(measures(cost=-1), ref)["p_new"] == 1


def opts():
    return {
        "u0": dict(grade="u0", J=100.0, WES=0.5, duration=40.0, events=1, harm=False, reasons=[]),
        "a": dict(grade="C1", J=125.0, WES=0.0, duration=0.0, events=0, harm=False, reasons=[]),
        "b": dict(grade="C2", J=110.0, WES=0.25, duration=15.0, events=1, harm=False, reasons=[]),
    }


def cell(action, grade="C1", complete=True):
    return dict(
        options=opts(),
        selected={"m": action, "r": "a"},
        complete=complete,
        decisions={"m": {"grade": grade}, "r": {"grade": None}},
    )


def test_no_success_filter_fallback_and_missing():
    rows = [cell("u0"), cell("b"), cell("a", complete=False)]
    rows[1]["options"]["b"].update(harm=True, grade="-", WES=0.65)
    a = performance(rows, "m")
    assert (a["covered"], a["cells"], a["paired"]) == (2, 3, 2)
    assert a["cost"] == 5 and a["cost_full"] == pytest.approx(100 * 35 / 300)
    assert a["hair"] == 50 and a["gain"] == pytest.approx(-7.5) and a["eir"] == 0
    assert performance(rows, "r")["paired"] == 2


def test_proposal_grade_is_not_realized_grade():
    rows = [cell("a", "C2"), cell("b", "C1")]
    a = grade_breakdown(rows, "m")
    assert a["delivered_c2_hit_c1"] == 1 and a["delivered_c2_hit_c2"] == 0
    assert a["observed_c2"] == 1 and a["contribution_gain"] == 25
    assert a["observed_c2_without_c1"] == 0


def test_same_realized_support():
    row = overlap([cell("a"), cell("b"), cell("u0")], "m", "r")
    assert (row["both"], row["same"], row["ref_only"]) == (2, 1, 1)
    assert row["same_WES"] == 1 and row["diff_J"] == -7.5
    assert row["diff_gain"] == -12.5


def test_c2_economic_comparison_and_missing_c1():
    o = opts()
    v = choice_value(o)
    assert v["matched_saving_best2"] == 2.5
    o["b"]["J"] = 114.0
    assert choice_value(o)["cheaper"] and not choice_value(o)["better_at_gain"]
    o["a"]["grade"] = "?"
    assert not choice_value(o)["only_c2"]
    o["a"]["grade"] = "-"
    assert choice_value(o)["only_c2"]


def test_integral_world_ids_roundtrip():
    d = dict(ids=[0], action="b", grade="C2", conditional=True, search_q=2, confirm_q=1, eval_leaks=0)
    r = dict(
        bank="demo",
        track="A",
        history="c",
        search=0,
        review_orders=[1],
        eval_orders=[2],
        n=2,
        confirm=1,
        options={"0": opts(), "1": opts()},
        decisions={"m": d},
    )
    x = expand([r], ["m"], defaultdict(list))
    assert [v["selected"]["m"] for v in x] == ["b", "u0"]
    d["ids"] = [7]
    with pytest.raises(ValueError, match="serialization"):
        expand([r], ["m"], defaultdict(list))


ROOT = Path(__file__).resolve().parents[1]


def test_stage1_opportunities_on_frozen_data():
    files = read(ROOT / "config/experiments/presets/paper_b_p0.json")["inputs"]
    choices = formal(next(ROOT / p for p in files if p.endswith(".zip")))
    records = list(summarize_choices(choices))
    for tag, counts in [("truth", (11, 13)), ("cells", (362, 409))]:
        actual = tuple(sum(r[k] for r in records if tag in r["group"]) for k in ("c1", "c1_or_c2"))
        assert actual == counts


def test_offline_scope():
    preset = read(ROOT / "config/experiments/presets/paper_b_p0.json")
    args = SimpleNamespace(workspace=ROOT, stage="plan")
    assert command(args, preset)["native_runs"] == 0
    with pytest.raises(ValueError):
        command(args, dict(preset, simulation=True))
    args.stage = "run"
    with pytest.raises(ValueError):
        command(args, preset)
