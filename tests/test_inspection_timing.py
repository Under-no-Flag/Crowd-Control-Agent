from itertools import product

import pytest

from crowd_control_agent.analysis.inspection_observations import attainable_supports, integer_bounds, packet
from crowd_control_agent.evaluation.conditional_test import compatible
from crowd_control_agent.evaluation.inspection_native_verification import engine_log
from crowd_control_agent.evaluation.inspection_timing import fixed_side_menu, score_packet
from crowd_control_agent.orchestration.inspection_field import field_reading


def test_joint_integer_supports_condition_on_previously_released_measurements():
    raw = [[[28,30,"hall",a],[43,45,"plaza",b]] for a,b in [(3,6),(4,8),(5,7),(4,6)]]
    released = {(28,30,"hall"):3}
    truth = set()
    for a,b in product(range(8),range(12)):
        if a!=3:
            continue
        candidate = [[28,30,"hall",a],[43,45,"plaza",b]]
        matches = frozenset(i for i,v in enumerate(raw) if compatible(candidate,v,0.15))
        if matches:
            truth.add(matches)
    assert attainable_supports(raw,0.15,released)==truth
    assert attainable_supports([[],[]],0.15)=={frozenset((0,1))}
    assert integer_bounds(4,0.15)==(3,5)


def test_window_uses_available_local_readings_and_same_noise_on_shared_timestamp():
    frames = {s:dict(mouth=4,plaza=s) for s in range(1,49)}
    args = (frames,91,45,3,["mouth"],["plaza"],[-8,-6,-4,-2,0])
    single = packet(*args,"original_single",0.15)
    richer = packet(*args,"upstream_five",0.15)
    assert richer[:1]==single
    assert [v[:2] for v in richer[1:]]==[[34,37],[36,39],[38,41],[40,43],[42,45]]
    assert richer[-1:]==packet(*args,"upstream_single",0.15)[-1:]


@pytest.mark.parametrize(("site", "name"), [
    ("gorge", "GorgeRunLog.txt"), ("station", "StationRunLog.txt"), ("bund_waterfront", "WaterfrontVisitsLog.txt")
])
def test_original_project_log_attests_final_engine_setting_and_database_completion(tmp_path, site, name):
    log = tmp_path / name
    initial = "[VERBOSE] Threading initialized using unlimited threads (likely 20).\n"
    selected = "[VERBOSE] Threading initialized with a maximum of 16 thread.\n"
    started = "[INFO] Simulation started (00:00:00 -> 00:10:01).\n"
    recorded = "[INFO] Simulation data successfully recorded.\n"
    log.write_text(initial + selected + started + recorded)
    assert engine_log(tmp_path, site) == log
    log.write_text(selected + initial + started + recorded)
    with pytest.raises(ValueError, match="thread setting"):
        engine_log(tmp_path, site)
    log.write_text(initial + selected + started)
    with pytest.raises(ValueError, match="database completion"):
        engine_log(tmp_path, site)


def test_nontriggered_standby_and_service_failure_have_distinct_outcomes():
    clean = [[[47,50,"plaza",a]] for a in (3,4)]
    cells = [dict(all_overloaded=False,arms={"meter":dict(passes=p,strict=False,harmful=not p)}) for p in (True,False)]
    exact = score_packet(clean,clean[0],{},0,cells,["meter"],0)
    noisy = score_packet(clean,clean[0],{},0,cells,["meter"],0.15)
    assert exact["common"]==["meter"] and not exact["strict"] and not exact["realized_strict"]
    assert not noisy["common"] and not noisy["capacity_alert"] and not noisy["every_packet"]
    assert exact["any_packet"] and not exact["every_packet"]


def test_field_query_withholds_the_future_packet_until_its_registered_clock():
    prefix = [[27,30,"west_mouth",2]]
    inspection = [[42,45,"plaza_gate",14]]
    public = {"splits":{"test":{"gorge":[dict(history=1,cut_s=30,decision_s=45,
              tracks={"0.15":dict(at_issue=prefix,at_inspection=inspection)})]}}}
    request = dict(split="test",site="gorge",history=1)
    assert field_reading(public,dict(request,as_of_s=44))["at_inspection"]==[]
    actual = field_reading(public,dict(request,as_of_s=45))
    assert actual["at_issue"]==prefix and actual["at_inspection"]==inspection and actual["ready"]


def test_fixed_gate_secondary_uses_the_same_attainable_packets_and_menu():
    def counts(east,west):
        return {"open_east":{"passes":east},"open_west":{"passes":west},"dispatch":{"passes":True}}
    cells = [dict(order=0,arms=counts(True,False)),dict(order=0,arms=counts(False,True))]
    ordinary = dict(common=["dispatch"],strict=[],common_sets_over_attainable_packets=[["dispatch"]])
    new = dict(common=["open_west","dispatch"],strict=["open_west"],
               common_sets_over_attainable_packets=[["open_east","dispatch"],["open_west","dispatch"]])
    hist = {"clocks":{"0":{"cells":cells,"tracks":{"0.15":{"original_single":ordinary,"upstream_five":new}}}}}
    result = fixed_side_menu([hist])
    assert result["reversal_histories"]==1
    a = result["clocks"]["0"]["0.15"]["upstream_five"]
    assert a["every_packet"]==a["strict"]==a["gained_over_original"]==1
