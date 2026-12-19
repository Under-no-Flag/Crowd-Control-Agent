"""Synthetic regression cases for the retrospective, read-only Stage 1 protocol."""

from dataclasses import replace

import pytest

from crowd_control_agent.analysis.qualification_structure import (
    diagnose,
    holm,
    label,
    paired_test,
    single_axis,
    wilson,
)
from crowd_control_agent.analysis.track_a_projection import checked_file, project_order
from crowd_control_agent.evaluation.lkf_replay import Episodes
from crowd_control_agent.evaluation.open_scene_metrics import _facility_evidence
from crowd_control_agent.evaluation.open_scene_metrics_v3 import (
    Pair,
    Rule,
    aggregate,
    pair_panel,
    soft_metrics,
)
from crowd_control_agent.experiments.qualification_replay import binomial_upper, command

RULE = Rule(0.35, 0.15, 0.25, 0.40, 90)


def sample(peak=None, cost=100, duration=10, key="soft", missing=(), effective=True):
    events = [] if peak is None else [(key, 100 + peak, 100, False, duration, duration)]
    return [cost, effective, events, missing]


def compare(b, a):
    return Pair.compare(aggregate([b]), aggregate([a]), 15, {"soft"})


@pytest.mark.parametrize(
    "frames,flag,wes", [(49, False, 0), (50, True, 0), (51, True, 0.02)]
)
def test_exact_event_boundary_matches_existing_scorer(frames, flag, wes):
    ep = Episodes(50)
    for f in range(1, frames + 1):
        ep.add(f, [0])
    row = ep.row("k", "density_duration_s", frames / 5, 10, 5, 0, 100)
    v2 = _facility_evidence([row], {("k", "density_duration_s")})
    key = "k/density_duration_s"
    data = dict(
        history_id="h",
        platform="linux",
        simulation_threads=1,
        seed=1,
        scores={"a": dict(J=100, effective=True, margin=int(flag))},
        facility_summaries={"a": [row]},
    )
    compact = project_order(data, {key}, {"a"}, "h")
    v3 = aggregate([compact["actions"]["a"]])
    assert v3.violated == v2.violated == flag
    assert v3.wes == pytest.approx(v2.wes_pct / 100)
    assert v3.wes == pytest.approx(wes)
    if flag:
        assert Pair.compare(aggregate([sample(50)]), v3, 0, set()).harm


def test_zero_amplitude_event_not_safe_or_positive_denominator():
    assert compare(sample(0), sample()).classify(RULE)[0] == "C1"
    assert compare(sample(0), sample(0)).classify(RULE) == ("-", ("reduction",))
    assert compare(sample(), sample(0)).harm


def test_missing_evidence_does_not_override_a_known_violation():
    p = compare(sample(), sample(0, key="hard", missing=["extra"]))
    assert p.action.violated and p.harm and p.action.wes is None
    assert p.classify(RULE)[0] == "-"
    p = compare(sample(10), sample(missing=["extra"]))
    assert p.action.violated is None and p.classify(RULE)[0] == "?"


def test_cost_hurdle_equality_and_rescue_cap():
    assert compare(sample(), sample(cost=85)).classify(RULE)[0] == "-"
    assert compare(sample(), sample(cost=84)).classify(RULE)[0] == "C1"
    assert compare(sample(1), sample(cost=135)).classify(RULE)[0] == "C1"
    p = compare(sample(1), sample(cost=136))
    assert p.classify(RULE)[0] == "-"
    assert p.classify(replace(RULE, rescue=None))[0] == "C1"
    assert compare(sample(1, cost=0), sample()).classify(RULE)[0] == "?"
    assert compare(sample(10), sample(effective=False)).classify(RULE)[0] == "-"


def test_c2_boundaries_are_inclusive_and_strict_rejects():
    p = compare(sample(60, duration=100), sample(40, cost=115, duration=90))
    assert p.classify(RULE)[0] == "C2"
    assert p.classify(replace(RULE, allow_relief=False))[0] == "-"
    for key, v in (("peak", 0.399), ("mitigation", 0.149), ("duration", 89)):
        assert p.classify(replace(RULE, **{key: v}))[0] == "-"
    assert compare(sample(40), sample(30)).classify(RULE)[0] == "C2"
    assert compare(sample(40), sample(31)).classify(RULE)[0] == "-"
    assert compare(sample(40), sample(10, duration=11)).harm


def test_aggregation_not_max_of_deltas():
    base = aggregate([sample(), sample(40), sample(40)])
    alt = aggregate([sample(4), sample(10), sample(10)])
    p = Pair.compare(base, alt, 15, {"soft"})
    assert not p.harm and p.classify(RULE)[0] == "C2"
    assert compare(sample(), sample(4)).harm
    assert aggregate(
        [[42, True, [("low", 0.3, 0.5, True, 2, 3)], []]]
    ).wes == pytest.approx(0.4)


def test_menu_effect_and_dedup():
    config = dict(
        soft=["occupancy_people"],
        bridge_occupancy=["p"],
        hurdles={"a": 0},
        epsilon_loss=0.0,
    )
    menu = {"p/occupancy_people", "q/occupancy_people"}
    assert soft_metrics(menu, config, "Tax-S") == menu
    assert soft_metrics(menu, config, "Tax-H") == {"q/occupancy_people"}
    order = dict(seed=1, actions={"u0": sample(40), "a": sample()})
    with pytest.raises(ValueError):
        pair_panel([order, order], config, set())
    assert pair_panel([order], config, set())["a"].classify(RULE)[0] == "C1"


def test_mechanisms_regret_and_ties():
    assert label([set(), set()]) == "A"
    assert label([{"a"}, set()]) == "B"
    assert label([{"a"}, {"b"}]) == "C"

    def state(a, b):
        return {
            "a": compare(sample(60), sample(cost=a)),
            "b": compare(sample(60), sample(cost=b)),
            "c": compare(sample(60), sample(10, cost=101)),
        }

    rows = [state(110, 120), state(120, 110)]
    r, c, lab = diagnose(rows, RULE, details=True)
    assert r["category"] == "D" and r["C1_regret"] == 10 and r["C2_regret"] == 0
    assert r["universal_cross"] and len(c) == 1 and c[0]["grade"] == "C1"
    r, c, _ = diagnose([rows[0], state(115, 115)], RULE)
    assert not c and r["C1_regret"] == 0
    r, c, _ = diagnose(rows + [state(140, 110)], RULE)
    assert r["switch"] and r["overlap_cross"] and not r["universal_cross"]
    w = [{"features": {"a": i, "b": 0}, "seed": 1} for i in (1, 2)]
    assert next(single_axis(w, rows, lab))["reversal"]
    w[1]["features"]["b"] = 1e-10
    assert not list(single_axis(w, rows, lab))


def test_statistical_units():
    r1 = paired_test([True] * 4, [False] * 4)
    r2 = paired_test([True] * 4, [True] * 4)
    holm([r1, r2])
    assert (r1["p"], r1["holm"], r2["holm"]) == (0.125, 0.25, 1.0)
    assert binomial_upper(0, 46) == pytest.approx(1 - 0.05 ** (1 / 46))
    assert wilson(25, 46) == pytest.approx((0.40180181, 0.67845266))


def test_tamper_detection(tmp_path):
    path = tmp_path / "changed"
    path.write_bytes(b"{}")
    with pytest.raises(ValueError, match="Changed archive"):
        checked_file(path, "0" * 64)


def test_offline_preset_rejects_run_and_fill():
    from types import SimpleNamespace

    for stage in ("run", "bank", "build", "collect"):
        with pytest.raises(ValueError, match="Only plan and evaluate"):
            command(SimpleNamespace(stage=stage), {})


def test_mixed_grades_do_not_count_as_same_grade_common_reversal():
    a = compare(sample(60), sample(cost=114))
    b = compare(sample(60), sample(cost=105))
    c = compare(sample(60), sample(10, cost=102))
    panel = [{"a": a, "b": b}, {"a": b, "b": a}, {"a": c, "b": a}]
    record, _, _ = diagnose(panel, RULE, details=True)
    assert (
        record["common_cross"] and record["overlap_cross"] and record["category"] == "D"
    )
    assert not record["universal_cross"] and record["mixed_common"] == "a"
    assert record["C1_regret"] == 9
