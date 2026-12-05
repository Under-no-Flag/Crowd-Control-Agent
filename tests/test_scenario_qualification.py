from copy import deepcopy
import pytest

from crowd_control_agent.evaluation.qualification_report import assess


def row(cost, order=1):
    return {"cost":cost,"order":order,"roster":str(order),"redlines_clear":True,"service_ok":True}


def test_crossing_needs_both_signs_service_and_every_seed_safe():
    measures=["u0","u1","u2"]
    states={0:dict(u0=[row(30)],u1=[row(10)],u2=[row(20)]),
            1:dict(u0=[row(30)],u1=[row(22)],u2=[row(19)])}
    assert assess(states,measures,"III",60,0)["passes"]
    states[1]["u0"][0]["cost"]=20
    result=assess(states,measures,"III",60,0)
    assert result["crosses"] and not result["both_acceptable"] and not result["passes"]
    states[1]["u0"][0]["cost"]=30
    states[0]["u2"][0]["redlines_clear"]=False
    assert not assess(states,measures,"III",60,0)["both_clear"]


def test_threshold_status_quo_is_distinct_from_exact_best_and_paired():
    data={0:dict(u0=[row(120)],u1=[row(60)])}
    result=assess(data,["u0","u1"],"0",60,0)
    assert result["passes"] and not result["exact_minimum"]
    other=deepcopy(data)
    other[0]["u1"][0]["cost"]=59
    assert not assess(other,["u0","u1"],"0",60,0)["passes"]
    other[0]["u1"][0]["order"]=2
    with pytest.raises(ValueError,match="Unpaired"):
        assess(other,["u0","u1"],"0",60,0)
