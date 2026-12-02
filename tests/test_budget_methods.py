from pathlib import Path

import pytest

from crowd_control_agent.methods.assessment.budget_comparison import (
    confirmed_method, margins, sampled_method, sensor_rule)
from crowd_control_agent.methods.assessment.budget_design import assumed_past, hypothesis_grid
from crowd_control_agent.provenance import read


ROOT=Path(__file__).resolve().parents[1]


def test_budget_design_uses_only_available_admissions():
    packet=[[t,t+3,"plaza_admitted",max(0,t-13)] for t in range(1,28,2)]
    assert assumed_past("gorge",packet,30,[],[18,36,60],True,True)[0]["warm_arrivals"]==17
    with pytest.raises(ValueError):
        assumed_past("gorge",packet+[[29,32,"plaza_admitted",16]],30,[],[18,36,60],True,True)
    axes={"p":[0,1,2,3],"q":[0,10]}
    states,features=hypothesis_grid(axes,{"p":[0,3],"q":[0,10]})
    assert len(states)==len(features)==8
    assert states[next(iter(features))]["p"] in (1,2)
    assert len({tuple(v) for v in features.values()})==len(states)


def test_absolute_redlines_and_registered_sensor_rule():
    spec=read(ROOT/"config/experiments/protocols/five_sites.json")
    case=next(r for r in spec["tasks"] if r["scene"]=="gorge")
    packet=[[5,8,k,0] for k in case["visible"]]+[[5,8,"plaza_admitted",300]]
    assert sensor_rule(case,packet)["action"]=="two_way"
    row={"exit":50,"streak":[0]*6}
    assert margins(case,{**row,"streak":[0,10,0,0,0,0]},row)["spatial"]>0
    assert max(margins(case,{**row,"exit":49},row)["g"])>0


@pytest.mark.parametrize("name",["point","mean","unpaired","uniform","ocba","residual"])
@pytest.mark.parametrize("budget",[6,12,18,24,36])
def test_integer_budget_and_phase_isolation(name,budget,monkeypatch):
    monkeypatch.syspath_prepend(str(ROOT/"scripts"))
    protocol=read(ROOT/"config/experiments/protocols/five_sites.json")
    case=next(r for r in protocol["tasks"] if r["scene"]=="gorge")
    features={i:[i/7] for i in range(8)}
    actions=case["controls"]
    trend={w:{a:dict(J=0.,g=[-.2,-.1],regions=1) for a in actions} for w in features}
    paid={}
    def query(w,a,r):
        key=(w,a,r)
        if key not in paid:
            assert a==actions[0] or (w,actions[0],r) in paid
            assert r>=8 or all(k[2]<8 for k in paid)
            x=((w+actions.index(a)+r)%4)-2
            paid[key]=dict(J=x*.5,g=[x,-.1],regions=1,spatial=x,exits=5-x,peaks=[])
        return paid[key]
    if name in ("uniform","ocba","residual"):
        result=confirmed_method(name,case,features,query,budget,protocol,trend)
        assert len(paid)==result["search_calls"]+result["confirmation_calls"]
    else:
        result=sampled_method(name,case,features,query,budget)
    assert len(paid)<=budget
    assert result["action"] in [None,"capacity_alert",*actions]
