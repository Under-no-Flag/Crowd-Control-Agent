import sys
from pathlib import Path

sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"scripts"))
from build_paper_b_regret_compromise import SPEC, coarse, config, development_result, load


def test_cohort_total_shared_booking_and_independent_physical_trend():
    spec=load(SPEC)
    cfg=config(spec,100,3)
    sizes={sum(w["burst"])+w["paced_s"] for w in cfg["world_inputs"].values()}
    assert len(sizes)==1 and len(set(map(tuple,cfg["world_requests_per_s"].values())))==1
    rows=[]
    for world in spec["worlds"]:
        for action in spec["actions"]:
            result=coarse(spec,world,action)
            assert result["J"]==result["raw_J"]+10*result["pending"]
            rows.append(dict(world=world,action=action,J=result["raw_J"],g=result["g"],pending_at_end=result["pending"]))
    assert development_result(rows,spec)["passed"]


def test_one_world_tie_is_not_a_strict_compromise():
    spec=load(SPEC)
    rows=[dict(world=w,action=a,J=45,g=[-2,-4],pending_at_end=0)
          for w in spec["worlds"] for a in spec["actions"]]
    assert not development_result(rows,spec)["passed"]
