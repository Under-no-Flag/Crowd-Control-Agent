import csv
import sys
from pathlib import Path

import pytest

sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"scripts"))
from score_paper_b_branch_families import assess_worlds, score, score_policy, verify_frames


ACTIONS=["baseline","a","b"]


def build(costs, peaks):
    return {w:{a:dict(total_J=j,burden=j,pending_at_end=0,peaks=[q,0])
               for a,j,q in zip(ACTIONS,loss,queue,strict=True)}
            for w,loss,queue in zip(("left","right"),costs,peaks,strict=True)}


def test_separate_queue_menus_and_fallback_consequence():
    cells=build([[100,100,100],[100,100,100]],[[190,150,270],[190,270,150]])
    oracle=assess_worlds(cells,"blind_cohort",ACTIONS,180,1400)
    assert oracle["signature"] and oracle["acceptable"]=={"left":["a"],"right":["b"]}
    assert not oracle["any_world_has_no_queue_feasible_action"]
    row=dict(decision=dict(status="no_common",action=None,menu=[],conditions=[]),cost={})
    s=score_policy(row,"blind_cohort",oracle,cells,180,1400)
    assert s["target_signature_detected"] and s["executed"]=="baseline"
    assert all(v["harmful"] and v["avoidable_queue_violation"] and v["paired_delta_J"]==0
               for v in s["outcomes"].values())
    row["decision"]["status"]="no_compatible_scenario"
    assert not score_policy(row,"blind_cohort",oracle,cells,180,1400)["target_signature_detected"]
    cells["left"]["a"]["peaks"]=[181,0]
    bad=assess_worlds(cells,"blind_cohort",ACTIONS,180,1400)
    assert not bad["signature"] and bad["any_world_has_no_queue_feasible_action"]


def test_regret_includes_baseline_compares_strict_ties_and_signed_choice():
    cells=build([[10000,9000,9650],[9000,9900,9450]],[[180]*3,[180]*3])
    oracle=assess_worlds(cells,"regret_compromise",ACTIONS,180,1400)
    assert oracle["signature"] and oracle["worst_regret"]=={"baseline":1000,"a":900,"b":650}
    assert oracle["equal_weight_mean_minimizers"]==["a"] and oracle["minimax_regret_minimizers"]==["b"]
    assert oracle["mean_runner_up_gap"]==50 and oracle["minimax_runner_up_gap"]==250
    row=dict(decision=dict(status="ranked",action="b",menu=ACTIONS,conditions=[]),cost={})
    assert score_policy(row,"regret_compromise",oracle,cells,180,1400)["target_signature_detected"]
    row["decision"]["action"]="a"
    assert not score_policy(row,"regret_compromise",oracle,cells,180,1400)["target_signature_detected"]
    cells["right"]["a"]["total_J"]=10000
    tied=assess_worlds(cells,"regret_compromise",ACTIONS,180,1400)
    assert tied["equal_weight_mean_minimizers"]==["baseline","a"] and not tied["signature"]
    cells["right"]["a"]["total_J"]=10400
    assert assess_worlds(cells,"regret_compromise",ACTIONS,180,1400)["all_three_acceptable"]
    cells["right"]["a"]["total_J"]+=1
    assert not assess_worlds(cells,"regret_compromise",ACTIONS,180,1400)["all_three_acceptable"]


def test_partial_reference_action_grid_is_rejected():
    cells=build([[100,100,100],[100,100,100]],[[180]*3,[180]*3])
    del cells["right"]["b"]
    with pytest.raises(ValueError,match="Incomplete"):
        assess_worlds(cells,"blind_cohort",ACTIONS,180,1400)


def test_population_and_quota_trace_audit_handles_different_admission_clocks(tmp_path):
    cfg=dict(grid_rows=100,grid_columns=60,cutoff_s=1,evaluation_s=1,
        external_people_per_direction_per_s=0,external_arrival_window_s=0,
        admission_capacity_per_s={"a":[4,0]})
    row=dict(second=1,active=6000,requests_a=0,requests_b=0,admitted_a=0,admitted_b=0,
        completed_a=0,completed_b=0,q_a=0,q_b=0,approaching=0,walking=0,service_limit_a=0,service_limit_b=0)
    next_row=dict(row,second=2,requests_a=3,admitted_a=3,walking=3,service_limit_a=4)
    path=tmp_path/"frames.csv"
    def write():
        with path.open("w",newline="") as stream:
            writer=csv.DictWriter(stream,fieldnames=row.keys())
            writer.writeheader()
            writer.writerows([row,next_row])
    write()
    values=verify_frames(path,cfg,"a",180,10,"regret_compromise")
    assert values["total_J"]==33 and values["peaks"]==[0,0]
    with pytest.raises(ValueError,match="admission"):
        verify_frames(path,cfg,"a",180,10,"blind_cohort")
    next_row["active"]=5999
    write()
    with pytest.raises(ValueError,match="Birth/exit"):
        verify_frames(path,cfg,"a",180,10,"regret_compromise")


def test_reference_never_opened_without_decision_seal(tmp_path):
    (tmp_path/"reference.json").write_text("must not be parsed")
    with pytest.raises(FileNotFoundError,match="decision_seal"):
        score(tmp_path,"blind_cohort")
