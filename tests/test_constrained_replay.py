"""Fuzimiao replay: check exact thresholds, priced access and state-level scoring."""

from pathlib import Path
from types import SimpleNamespace

import pytest

from crowd_control_agent.analysis.constrained_replay import outcomes, overlap, score, totals
from crowd_control_agent.evaluation.open_scene_metrics_v3 import Outcome, Pair, Rule
from crowd_control_agent.experiments.constrained_replay import PaidContract, command, passes, contract_rule
from crowd_control_agent.methods.assessment.paper_b_v2.contracts import BranchOutcome
from crowd_control_agent.provenance import read

ROOT = Path(__file__).resolve().parents[1]
RULE = Rule(0.35, 0.15, 0.25, 0.4, 90)


def test_boundaries_and_no_free_baseline():
    assert passes("time_cap", 90, 90, 0.001, 1e-9)
    assert not passes("time_cap", 90, 90.01, 90, 1e-9)
    assert not passes("time_cap", 90, 0, 0, 1e-9)
    assert passes("exposure_floor", 20, 200, 20, 1e-9)
    assert not passes("exposure_floor", 20, 0, 19.99, 1e-9)
    with pytest.raises(ValueError):
        passes("other", 0, 0, 0, 0)


@pytest.mark.parametrize(
    "axis,level,objective,valid",
    [
        ("time_cap", 90, 0, True),
        ("time_cap", 60, 0, False),
        ("exposure_floor", 20, 190, True),
        ("exposure_floor", 25, 190, False),
    ],
)
def test_paid_contract_never_reads_other_world_or_seed(axis, level, objective, valid):
    calls = []
    y = BranchOutcome(-0.2, 190, True)

    def stream(h, w, a, s):
        calls.append((h, w, a, s))
        if s == 2:
            raise KeyError("held-out")
        if a == "u0":
            return BranchOutcome(0.3, 120, False), (100, 20, 0)
        return y, (190, 0, 0)

    c = PaidContract(stream, axis, level, 1e-9, 10000)
    with pytest.raises(ValueError):
        c("h", 0, "u1", 0)
    assert not calls
    base = c("h", 0, "u0", 0)
    assert base.J == (20 if axis == "time_cap" else 100)
    with pytest.raises(ValueError):
        c("h", 1, "u1", 0)
    with pytest.raises(ValueError):
        c("h", 0, "u1", 1)
    actual = c("h", 0, "u1", 0)
    assert actual.effective is valid and actual.J == objective and actual.margin == y.margin
    assert y.J == 190 and y.effective and len(calls) == 2
    with pytest.raises(KeyError):
        c("h", 0, "u0", 2)
    assert (0, 2) not in c.base


def case(hard=False):
    b = Outcome(120, False, {"f": (0.6, 50, 50)}, frozenset())
    y = Outcome(190, True, {"hard": (0.2, 1, 1)} if hard else {}, frozenset())
    p = Pair.compare(b, y, 15, {"f"})
    return outcomes({"u1": p}, {"u0": (100, 20, 0), "u1": (190, 0, 0)}, RULE, [1, 0.1])


def test_original_cost_limit_does_not_mix_with_physical_goals():
    y = case()["u1"]
    assert y["phys"] and y["grades"][1][0] == "-"
    assert score(y, "weighted", 0.1, 1e-9)["ok"]
    assert score(y, "time_cap", 90, 1e-9)["ok"]
    assert score(y, "exposure_floor", 20, 1e-9)["ok"]
    assert not score(case(True)["u1"], "exposure_floor", 20, 1e-9)["ok"]
    assert contract_rule(RULE, "time_cap", 10000).reduction == RULE.reduction


def test_unmatched_states_cannot_claim_savings():
    opts = case()

    def row(k, level):
        return dict(action=k, possible=True, **score(opts[k], "exposure_floor", level, 1e-9))

    off, ok, short = row("u0", 10), row("u1", 10), row("u1", 25)
    counts = totals([off, ok, short], "exposure_floor", 10)
    assert counts["mean_success_T"] == 90 and counts["time_per_hit"] == 180
    assert counts["ok"] == 1 and counts["short"] == 1 and counts["acted"] == 2
    assert totals([off], "exposure_floor", 10)["time_per_hit"] is None
    assert overlap([ok, off], [off, ok])["delta_T"] is None
    assert overlap([ok, off], [ok, ok])["only_right"] == 1
    fail = score(opts["u1"], "time_cap", 60, 1e-9)
    assert fail["over"] and fail["credit"] == 0 and fail["saved_E"] == 20


def test_replay_is_offline_and_registered():
    args = SimpleNamespace(stage="plan", workspace=ROOT, workers=1)
    p = read(ROOT / "config/experiments/presets/paper_b_constrained.json")
    assert command(args, p)["native_runs"] == 0
    with pytest.raises(ValueError):
        command(args, {**p, "budget": 64})
    args.stage = "run"
    with pytest.raises(ValueError, match="offline"):
        command(args, p)
