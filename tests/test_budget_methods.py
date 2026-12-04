from pathlib import Path
from types import SimpleNamespace

import pytest

from crowd_control_agent.methods.assessment.budget_comparison import (
    confirmed_method, margins, sampled_method, sensor_rule)
from crowd_control_agent.methods.assessment.budget_design import assumed_past, hypothesis_grid
from crowd_control_agent.evaluation.budget_methods import summarize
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


def test_separate_order_denominators_and_missing_conditional_harm():
    default=dict(split="test",site="bund_waterfront",error=.15,budget=12,method="rule",
                 recommended=False,harmful=False,active=False,strict=False,common_pass=None,
                 usual_cost=200,actual_cost=200,cost_change=0,completed_change=0,alarm=True,
                 alarm_truth=True,native_calls=0,first_spatial_counterexample=None,status="capacity_alert")
    issued={**default,"recommended":True,"harmful":True,"active":True,"alarm":False,
            "common_pass":False,"actual_cost":240,"cost_change":40}
    first,second=summarize([dict(default,replicate=0),dict(issued,replicate=0),dict(default,replicate=1)])
    assert first["histories"]==2 and first["coverage"]==.5 and first["harm_rate"]==1
    assert first["mean_cost_change"]==20 and first["alert_tp"]==first["alert_fn"]==1
    assert second["histories"]==1 and second["harm_rate"] is None and second["mean_cost_change"]==0


def test_whole_history_thread_change_preserves_development_and_excludes_old_bund_h07(tmp_path):
    from crowd_control_agent.orchestration.budget_methods import Campaign
    from crowd_control_agent.orchestration.budget_amendment import resolve_preset
    from crowd_control_agent.orchestration.budget_trials import run_trial
    campaign=Campaign.__new__(Campaign)
    campaign.cfg=resolve_preset(ROOT,read(ROOT/"config/experiments/presets/paper_b_budget_methods_six.json"))
    campaign.store=tmp_path/"new"
    rerun=campaign.cfg["thread_amendment"]["rerun"]["test"]["bund_waterfront"]
    campaign.amendment=SimpleNamespace(parent=tmp_path/"old",design={"native_threads":16},
                                        restarted={("test","bund_waterfront",h) for h in rerun})
    assert rerun==list(range(7,13))
    assert campaign.participant_threads("development","bund_waterfront",11)==16
    assert campaign.participant_threads("test","station",7)==16
    assert campaign.history_store("test","bund_waterfront",6)==tmp_path/"old"
    assert campaign.history_store("test","bund_waterfront",7)==tmp_path/"new"
    assert campaign.participant_threads("test","bund_waterfront",7)==6
    with pytest.raises(ValueError,match="Missing original sealed submission"):
        run_trial(campaign,"test","bund_waterfront",6,0,12,"mean")


def test_reference_threads_are_consistent_across_both_future_orders():
    from crowd_control_agent.analysis.budget_report import thread_groups
    row=dict(split="test",site="bund_waterfront",history=7,participant_threads=6,reference_threads=6)
    with pytest.raises(ValueError,match="within a history"):
        thread_groups([dict(row,replicate=0),dict(row,replicate=1,reference_threads=16)])


def test_reference_workers_use_eight_threads_only_inside_the_two_slots(tmp_path, monkeypatch):
    from concurrent.futures import ThreadPoolExecutor
    from threading import Barrier, Event

    from crowd_control_agent.orchestration import native_capacity

    monkeypatch.setattr(native_capacity, "gettempdir", lambda: str(tmp_path))
    both_running = Barrier(3)
    finish = Event()

    def score(worker, wait):
        with worker(), native_capacity.single_console():
            if wait:
                both_running.wait(timeout=5)
                assert finish.wait(timeout=5)
            return native_capacity.native_thread_count()

    with native_capacity.reference_scoring_capacity() as worker, ThreadPoolExecutor(3) as pool:
        pending = [pool.submit(score, worker, True) for _ in range(2)]
        try:
            both_running.wait(timeout=5)
            third = pool.submit(score, worker, False)
            assert not third.done()
            assert native_capacity.native_thread_count() == 6
        finally:
            finish.set()
        assert [job.result(timeout=5) for job in [*pending, third]] == [8, 8, 8]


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
