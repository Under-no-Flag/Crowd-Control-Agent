from dataclasses import asdict
from pathlib import Path

import pytest

from crowd_control_agent.analysis.bund_queue import entrance_queue
from crowd_control_agent.config.experiment import resolve
from crowd_control_agent.config.registry import builtins
from crowd_control_agent.contracts import Branch
from crowd_control_agent.experiments.bund_bank import method_checks
from crowd_control_agent.methods.assessment.bund import BundAssessment
from crowd_control_agent.provenance import read
from crowd_control_agent.simulation.bund import BundResult
from crowd_control_agent.simulation.bund_visits import WORLDS, gate_access, remaining, visits


ROOT = Path(__file__).resolve().parents[1]
CFG = read(ROOT/"config/experiments/bund_waterfront.json")


def test_visitors_share_preissue_history_and_two_factors_are_independent():
    plans = {w: visits(CFG,w,371) for w in WORLDS}
    history = [r for r in plans[WORLDS[0]] if r["at"] < CFG["issue_s"]]
    assert history and any(r["view"] for r in history)
    assert all([r for r in visits(CFG,w,983) if r["at"] < CFG["issue_s"]] == history for w in WORLDS)
    assert plans["balanced_ordinary"] == plans["balanced_long"]
    assert plans["shifted_ordinary"] == plans["shifted_long"]
    assert plans["balanced_ordinary"] != plans["shifted_ordinary"]
    assert [r["at"] for r in plans["balanced_ordinary"]] == [r["at"] for r in plans["shifted_ordinary"]]


def test_residual_dwell_conditions_on_age_and_preserves_individual_spread():
    assert remaining([12,48],40,0) == 1
    assert remaining([12,48],40,0.999) == 8
    assert remaining([38,100],15,0) == 23
    with pytest.raises(ValueError):
        remaining([12,48],48,0.1)


def test_queue_must_connect_to_entrance_and_ignores_distant_slow_walker():
    people = [(1,2,1,.1),(2,2,2.8,.6),(3,2,4.5,.2),(4,2,8,.05),(5,2,1.3,1.2)]
    blocked, tail = entrance_queue(people,[(0,0),(4,0)],CFG)
    assert blocked == {1,3} and tail == 4.5
    assert entrance_queue(people[2:4],[(0,0),(4,0)],CFG) == (set(),0)


def test_meter_and_direction_controls_recover_at_registered_time():
    t = CFG["issue_s"]
    assert gate_access(CFG,"metered",t+3) == (True,True)
    assert gate_access(CFG,"metered",t+4) == (False,False)
    assert gate_access(CFG,"up_only",t+7) == (True,False)
    assert gate_access(CFG,"closed",t+CFG["control_s"]) == (True,True)


def test_screen_uses_paired_blocked_time_independently_from_sightseeing():
    exp = resolve(ROOT,"paper_b_bund_visits",builtins())
    task = exp.task
    rows = []
    for i,w in enumerate(task.scenarios):
        for c in task.controls:
            blocked = 20 + 20*i - int(c == "up_only") + int(c == "closed")
            rows.append(BundResult(Branch(w,c,task.design_seeds[0]),10,0,0,0,w,"obs","db",
                                   blocked,10000 if c == "up_only" else 0,100,4,20))
    result = BundAssessment().assess(task,rows)
    assert "up_only" in result.accepted and "closed" not in result.accepted
    heldout = [{"control":c,"passed":c in result.accepted} for c in task.controls if c!=task.baseline]
    methods = method_checks(task,[dict(asdict(r),role="design") for r in rows],heldout)
    assert methods["paired"]["accepted"] == list(result.accepted)
    assert methods["unpaired"]["accepted"] == []
