"""Regression checks for the offline time preference experiment."""

from copy import deepcopy
from pathlib import Path
from types import SimpleNamespace

import pytest

from crowd_control_agent.analysis.time_cost_projection import per_person, price
from crowd_control_agent.analysis.time_weight_scan import (
    aggregate_components,
    execution,
    metrics,
    physical_choice,
    repriced,
    summarize_cross,
)
from crowd_control_agent.evaluation.open_scene_metrics_v3 import Outcome, Pair, Rule
from crowd_control_agent.experiments.time_weight_scan import command
from crowd_control_agent.provenance import read

RULE = Rule(0.35, 0.15, 0.25, 0.4, 90)
ROOT = Path(__file__).resolve().parents[1]


def outcome(cost, peak=0):
    return Outcome(cost, True, {"flow": (peak, 10, 10)} if peak else {}, frozenset())


def test_terminal_penalty_is_not_a_time_weight():
    c = per_person([10, 200, 40, 1], 30)
    assert c == (20, 4, 6)
    assert price(c, 1) == 30
    assert 0.25 * price(c, 0.25) == 15
    with pytest.raises(ValueError, match="Incompatible"):
        per_person([10, 200, 40, 1], 24)
    for a in (0, -1, 1.01, float("nan")):
        with pytest.raises(ValueError):
            price(c, a)


def test_component_averaging_has_equal_seed_weights():
    items = [(11, [[1, 10, 0, 0]]), (12, [[9, 180, 18, 0]])]
    orders = [dict(seed=11, actions={"u0": [10]}), dict(seed=12, actions={"u0": [22]})]
    assert aggregate_components(items, orders) == {"u0": (15, 1, 0)}
    with pytest.raises(ValueError, match="Mispaired seed"):
        aggregate_components(items, orders[::-1])


def test_c2_opens_but_physical_rejection_persists():
    p = Pair.compare(outcome(120, 0.5), outcome(140, 0.1), 15, {"flow"})
    c = {"u0": (100, 20, 0), "u1": (138, 2, 0)}
    pairs = {"u1": p}
    assert repriced(pairs, c, 1) is pairs
    assert p.classify(RULE) == ("-", ("mitigation_cost",))
    new = repriced(pairs, c, 0.25)
    assert new["u1"].classify(RULE)[0] == "C2"
    assert new["u1"].action.events == p.action.events
    hard = Pair.compare(p.baseline, p.action, 15, set())
    assert repriced({"u1": hard}, c, 0.25)["u1"].physical is False
    assert repriced({"u1": hard}, c, 0.25)["u1"].classify(RULE)[0] == "-"
    records = [execution(new, c, a, RULE) for a in c]
    scores = metrics(records, 0.25)
    assert (scores["qualified"], scores["harm"], scores["n"]) == (1, 0, 2)
    assert scores["break_even"] == pytest.approx(18 / 38)
    assert scores["saving_pct"] == pytest.approx(100 * (18 - 0.25 * 38) / 90)
    with pytest.raises(ValueError, match="Inconsistent weighted score"):
        metrics(records, 0.5)


def test_fixed_hurdle_in_seconds_and_nominal_sensitivity():
    for gain, label in [(15, "-"), (16, "C1")]:
        pairs = {"u1": Pair.compare(outcome(100), outcome(100 - gain), 15, set())}
        c = {"u0": (100, 0, 0), "u1": (100 - gain, 0, 0)}
        assert repriced(pairs, c, 0.25)["u1"].classify(RULE)[0] == label
        assert repriced(pairs, c, 0.25, nominal=True)["u1"].classify(RULE)[0] == "-"


def test_only_same_grade_strict_crossings_count():
    worlds, labels = [], []
    for costs in ((60, 58), (60, 61)):
        w = {
            f"u{i}": Pair.compare(outcome(100), outcome(c), 15, set())
            for i, c in enumerate([*costs, 66, 70, 76], 1)
        }
        worlds.append(w)
        labels.append({a: pair.classify(RULE) for a, pair in w.items()})
    assert summarize_cross(worlds, labels)
    assert not summarize_cross([worlds[0], worlds[0]], labels)
    labels[0]["u2"] = ("C2", ())
    assert not summarize_cross(worlds, labels)
    assert physical_choice(worlds[0], labels[0]) == ("u2", "u1")


def test_registered_experiment_rejects_simulations_and_wrong_projections(tmp_path):
    p = read(ROOT / "config/experiments/presets/paper_b_time_weight.json")
    args = SimpleNamespace(workspace=ROOT, stage="plan", workers=1, reference=tmp_path)
    result = command(args, p)
    assert result["native_runs"] == 0 and len(result["weights"]) == 7
    bad = deepcopy(p)
    bad["weights"][0] = 0.8
    with pytest.raises(ValueError, match="offline"):
        command(args, bad)
    args.stage = "run"
    with pytest.raises(ValueError, match="offline"):
        command(args, p)
    args.stage = "verify"
    with pytest.raises(ValueError, match="projection"):
        command(args, p)
