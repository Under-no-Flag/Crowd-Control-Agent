import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
from paper_b_certify_actions import certify
from run_paper_b_residual_validation import public_pool


def check(data, cap=20, *, interval=False, rates=None, rejected=None):
    worlds = list(data)
    actions = list(data[worlds[0]])
    scenarios = {w:{"rates":rates[i] if rates else [i+1,4]} for i,w in enumerate(worlds)}
    def fetch(w,a,s):
        cost, queues = data[w][a]
        return {"J":cost, "g":[queues[s] if isinstance(queues,list) else queues, -10]}
    search = {"posterior":{}, "rejected":rejected or {}}
    return certify(worlds,actions,scenarios,search,fetch,[0,1],cap,z=1.96,
                   tolerance=5,interval=interval,posterior_order=False)


def test_minimax_regret_and_unpaired_veto():
    data = {"w":{"baseline":(100,-1),"change":(90,-2)},"v":{"baseline":(200,-3),"change":(190,-4)}}
    paired, audit = check(data)
    assert paired["status"] == "ranked" and paired["action"] == "change"
    assert paired["regrets"] == {"baseline":10, "change":0}
    assert paired["worst_queue_spare_people"] == [2,10]
    assert audit["used"] == 8
    unused, _ = check(data,interval=True)
    assert unused["action"] == "baseline" and unused["menu"] == ["baseline"]


def test_budget_does_not_certify_unvisited_worlds_or_hidden_conditions():
    data = {"w":{"baseline":(5,1),"change":(4,-2)},"v":{"baseline":(5,-1),"change":(4,2)}}
    decision, audit = check(data,cap=3)
    assert audit["used"] <= 3 and decision["action"] is None and not decision["menu"]
    conditional, _ = check(data)
    assert conditional["status"] == "conditional" and conditional["conditions"][0]["worlds"] == ["w"]
    hidden, _ = check(data,rates=[[3,5],[3,5]])
    assert hidden["status"] == "no_common" and not hidden["conditions"]


def test_only_capacity_alert_on_joint_local_witness_and_no_uncertain_comparator_ranking():
    data = {"w":{"baseline":(100,1),"change":(90,3)}}
    assert check(data)[0]["status"] == "capacity_alert"
    ambiguous = {"w":{"baseline":(100,-1),"change":(98,-3),"uncertain":(80,[-2,2])}}
    decision, _ = check(ambiguous)
    assert sorted(decision["menu"]) == ["baseline","change"]
    assert decision["action"] is None and decision["resolved_local_best"] == {"w":None}
    # A global veto must not discard this action as a possible local competitor.
    data = {"w":{"baseline":(100,-2),"change":(99,-1),"other":(80,-2)},
            "v":{"baseline":(100,-1),"change":(101,-1),"other":(80,3)}}
    ranked, _ = check(data,rejected={"other":{"world":"v"}})
    assert ranked["regrets"] == {"baseline":20,"change":19} and ranked["action"] == "change"


def test_only_timely_public_observations_can_define_the_world_pool():
    spec = {"issue_s":10,"public_features":[2,5],"worlds":{"x":{"rates":[3,1]},"y":{"rates":[1,3]}}}
    packet = {"available_at":10,"issue":10,"total":4,"features":[2,5],"booked":[2,1]}
    assert public_pool(packet,spec,[1,1])[0] == ["x"]
    with pytest.raises(ValueError,match="information set"):
        public_pool(dict(packet,available_at=11),spec,[1,1])
    assert public_pool(dict(packet,features=[2,200]),spec,[1,1])[0] == []
