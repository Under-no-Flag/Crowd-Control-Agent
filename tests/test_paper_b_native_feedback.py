import json
import sys
from pathlib import Path

import pytest

ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/"scripts"))
from paper_b_queue_feedback import choose,schedule_cells,validate_feedback
from experiment_paper_b_native_action_budget import certificate


def protocol():
    return json.loads((ROOT/"config/paper_b_delayed_native_feedback.json").read_text())["protocol"]


def observation(t,q,admitted):
    return dict(observed_at=t,available_at=t+5,queue=q,admitted=admitted)


def test_causal_arrival_estimate_counts_served_people():
    first=observation(0,[15,1],[0,0])
    last=observation(10,[20,1],[25,10])
    history={t:"baseline" for t in range(10,15)}
    spec=protocol()
    for method in ("rule","stratified","boundary"):
        result=choose(spec,method,[first,last],15,17,history,"baseline")
        assert result["estimated_arrivals"]==[3,1]
        assert result["model_cells"]== (0 if method=="rule" else 9)
    with pytest.raises(AssertionError):
        choose(spec,"rule",[first,last],14,16,history,"baseline")


def test_every_policy_uses_same_action_resources_and_lag():
    spec=protocol()
    base=dict(cutoff_s=81,service_location="receiver",queue_limit_per_direction_people=180,
              admission_capacity_per_s={p:[4,4] for p in spec["policies"]})
    validate_feedback(spec,base)
    spec["actions"]["assist_a"]=[7,2]
    with pytest.raises(ValueError):
        validate_feedback(spec,base)


def test_partial_native_certificate_requires_full_support_for_sole_survivor():
    worlds,actions=["w0","w1"],["u0","a","b"]
    seen={("w0","u0"):dict(g=[0,-1],J=100),("w0","a"):dict(g=[-2,1],J=5),
          ("w1","b"):dict(g=[1,-2],J=5)}
    assert certificate(worlds,actions,seen)==("undecided",None)
    seen["w1","u0"]=dict(g=[-1,-1],J=100)
    assert certificate(worlds,actions,seen)==("common","u0")


def test_held_policy_uses_only_first_decision_after_first_execution():
    samples=[observation(0,[0,0],[0,0]),observation(10,[20,0],[0,0])]
    spec=protocol()
    initial=choose(spec,"once_rule",samples,15,17,{},"baseline")
    assert initial["action"]=="assist_a"
    samples.append(observation(20,[0,200],[20,0]))
    later=choose(spec,"once_rule",samples,25,27,{},"assist_a")
    assert (later["action"],later["observed_at"],later["model_cells"])==("assist_a",10,0)
    assert choose(spec,"rule",samples,25,27,{},"assist_a")["action"]=="assist_b"


def test_cell_scheduler_matches_native_certificate_and_pays_only_observed_cells():
    from random import Random
    rng=Random(119)
    worlds=(0,1,2)
    actions=["baseline","assist_a","assist_b"]
    for _ in range(70):
        table={(w,a):dict(J=rng.randrange(30),g=[rng.randrange(-5,3),rng.randrange(-7,4)])
               for w in worlds for a in actions}
        exact=certificate(worlds,actions,table)
        for method in ("cell_boundary","cell_stratified"):
            for cap in (5,8,9):
                purchased=[]
                def read(w,a):
                    purchased.append((w,a))
                    return table[w,a]
                r=schedule_cells(actions,read,cap,method)
                assert len(set(purchased))==len(purchased)==r["branch_queries"]<=cap
                assert r["queried_cells"]==[list(k) for k in purchased]
                if cap==9 or r["state"]!="undecided":
                    assert (r["state"],r["action"])==exact
