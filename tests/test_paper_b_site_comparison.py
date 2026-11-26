from pathlib import Path
import sqlite3

import pytest

from crowd_control_agent.evaluation.comparison import consequence
from crowd_control_agent.evaluation.site_summary import service_bounds
from crowd_control_agent.experiments.bund_controls import assess, verify_neighbour
from crowd_control_agent.analysis.streets import expected_path
from crowd_control_agent.methods.assessment.comparison import Meter, forecast
from crowd_control_agent.methods.assessment.flow_network import Network
from crowd_control_agent.orchestration.comparison import config
from crowd_control_agent.provenance import digest, read, write
from crowd_control_agent.simulation.comparison import camera_history
from crowd_control_agent.simulation.paired_history import gorge_schedule, street_schedule


ROOT = Path(__file__).resolve().parents[1]


def test_unfinished_street_visitor_must_follow_a_legal_route_prefix():
    early = ["SouthCourt","CanalDoor"]
    assert expected_path("quays","parallel","SouthCourt",early,in_progress=True)
    assert not expected_path("quays","parallel","SouthCourt",early)
    assert not expected_path("quays","parallel","SouthCourt",["SouthCourt","SouthDoor"],in_progress=True)
    court = ["LowerPlaza","StreetEntry","ShopStreet","CourtEast","FoodCourt"]
    assert expected_path("terraces","courtyard","LowerPlaza",court,in_progress=True)
    assert not expected_path("terraces","courtyard","LowerPlaza",court+["HighRamp"],in_progress=True)


def test_service_spread_from_mismatched_worlds_can_change_the_decision():
    groups=[{"order":7,"native":{"usual":{"cost":v},"split":{"cost":v-3}}} for v in (10,20)]
    row,=service_bounds({"controls":["usual","split"]},groups)
    assert (row["paired"],row["unpaired"],row["extra_service_rejection"])==(-3,7,True)


def test_operating_panel_accounts_for_late_congestion_and_rejects_camera_leakage():
    spec={"worlds":["a","b"],"actions":[{"id":"usual"},{"id":"split"}]}
    panel=[dict(world=w,action=a,demand=w,photos="public-camera",history="public-trajectory",
                periods={t:dict(blocked=11 if a=="usual" else 8,exit=10,streak={"upper":0})
                         for t in ("360","600")}) for w in spec["worlds"] for a in ("usual","split")]
    assert assess(spec,panel)["chosen"]=="split"
    panel[-1]["periods"]["600"]["streak"]["upper"]=10
    assert assess(spec,panel)["chosen"]=="usual"
    panel[0]["photos"]="different"
    with pytest.raises(ValueError,match="released"):
        assess(spec,panel)


def test_neighbour_gate_must_reopen_and_have_no_prohibited_crossing(tmp_path):
    with sqlite3.connect(tmp_path/"waterfront.mmdb") as db:
        db.executescript("""
            create table ObjectDB(ObjectID integer,ObjectName text);
            insert into ObjectDB values(6,'Stair06');
            create table BoxGateStatesRTree(ObjectID,FirstFrame,LastFrame,GateState);
            create table BallGateStatesRTree(ObjectID,FirstFrame,LastFrame,GateState);
            insert into BoxGateStatesRTree values(6,0,5,2);
            insert into BallGateStatesRTree values(6,0,1,2),(6,2,3,0),(6,4,5,2);
        """)
    crossings=tmp_path/"crossings.csv"
    crossings.write_text("second,id,channel,side\n3,21,6,down\n5,22,6,up\n")
    cfg={"issue_s":2,"control_s":2,"end_s":6}
    assert verify_neighbour(tmp_path,cfg,True)=={"up":0,"down":1,"after_reopening":1}
    with crossings.open("a") as stream:
        stream.write("4,23,6,up\n")
    with pytest.raises(ValueError,match="prohibited"):
        verify_neighbour(tmp_path,cfg,True)


def test_registered_five_site_design_and_holdout():
    protocol = config(ROOT, "paper_b_five_sites")
    reference = read(ROOT / "config/experiments/heldout/five_sites.json")
    assert digest(reference) == protocol["reference_digest"]
    assert not set(reference["orders"]) & set(protocol["search_orders"] + protocol["confirmation_orders"])
    cells = sum(len(c["worlds"]) * len(c["controls"]) for c in protocol["tasks"])
    assert cells == 63 and len(protocol["methods"]) == 8


def test_gorge_varies_only_the_residual_of_visitors_already_viewing(monkeypatch):
    monkeypatch.syspath_prepend(str(ROOT / "scripts"))
    from paper_b_scenic_gorge import visitors
    cfg = read(ROOT / "config/paper_b_scenic_gorge.json")
    short, long = [gorge_schedule(visitors, cfg, "convoy", dwell, 19, 27) for dwell in ("short", "long")]
    assert [r for r in short if not r.initial] == [r for r in long if not r.initial]
    assert [(r.at, r.x, r.z) for r in short] == [(r.at, r.x, r.z) for r in long]
    assert all(b.dwell > a.dwell for a, b in zip(short, long) if a.initial)
    other = gorge_schedule(visitors, cfg, "even", "short", 31, 27)
    cutoff = cfg["cutoff_s"]
    assert [r for r in short if not r.initial and r.at < cutoff] == [r for r in other if not r.initial and r.at < cutoff]


def test_street_history_excludes_future_orders_and_spatial_mask(tmp_path):
    from crowd_control_agent.simulation.festival_streets import visitors
    cfg = read(ROOT / "config/paper_b_festival_streets.json")
    first = street_schedule(visitors, cfg, "terraces", "steady", 17, 25)
    other = street_schedule(visitors, cfg, "terraces", "grouped", 37, 25)
    assert [r for r in first if r.at < 24] == [r for r in other if r.at < 24]
    assert [r for r in first if r.at >= 24] != [r for r in other if r.at >= 24]
    path = tmp_path / "counts.csv"
    path.write_text("second,visible,blind\n1,2,91\n2,4,92\n3,7,93\n4,8,94\n", encoding="utf8")
    assert camera_history(path, {"visible":["visible"],"cut":4,"lag":2}, 1) == [
        [1,3,"visible",2],[2,4,"visible",4]]


def test_native_comparisons_charge_shared_baseline_once(tmp_path):
    c = {"scene":"bund_waterfront","controls":["usual","close"],"scale":5,"spatial_limit_s":10}
    paths = {}
    for action in c["controls"]:
        p = tmp_path / (action + ".json")
        write(p, dict(cost=10,exit=5,streak=[0,0,1],public="h",demand="one"))
        paths["w",action,11] = p
    meter = Meter(c, paths, 2)
    with pytest.raises(ValueError, match="baseline"):
        meter.query("w","close",11)
    meter.query("w","usual",11)
    assert meter.query("w","close",11) == meter.query("w","close",11)
    assert len(meter.trace()) == 2
    with pytest.raises(ValueError, match="budget"):
        meter.query("w","usual",12)


def test_insufficient_station_improvement_is_distinct_from_deterioration():
    c = {"scene":"station","controls":["usual","open_east"],"scale":300}
    b = dict(branch={"control":"usual"},cost=100,exit=10,peak=[6,4,2,2])
    trial = dict(b, branch={"control":"open_east"},cost=97)
    assert not consequence(c,trial,b)["passed"]
    assert not consequence(c,trial,b)["harmful"]
    assert consequence(c,dict(trial,cost=95),b)["passed"]
    assert consequence(c,dict(trial,cost=95,peak=[10,4,2,2]),b)["harmful"]
    assert consequence(c,b,b)["spatial_failure"] is None


def test_delayed_diversion_preserves_stock_before_it_reaches_the_neighbour():
    n = Network({"capacity":{"gate":0,"next":2},"delay":{"gate":1,"next":1}})
    n.birth(0,3,["gate"],0)
    assert n.step(0,n.capacity,[("gate","next",2)]) == {"gate":0,"next":0}
    assert n.transit == 3 and n.exited == 0
    n.step(1,n.capacity)
    assert n.admitted["next"] == 0
    assert n.step(2,n.capacity)["next"] == 1
    n.step(3,n.capacity)
    n.step(4,n.capacity)
    assert n.exited == 3 and n.max_error == 0


def test_all_five_coarse_models_conserve_people_across_registered_controls():
    spec = config(ROOT,"paper_b_five_sites")
    for case in spec["tasks"]:
        packet = [[1,2,s,2] for s in case["visible"]]
        forecasts, raw = forecast(ROOT,case,packet)
        assert list(forecasts) == case["worlds"]
        for w in raw.values():
            assert set(w) == set(case["controls"])
            for a in w.values():
                assert a["max_conservation_error"] < 1e-6
                assert a["entered"] == pytest.approx(a["queued"] + a["in_transit"] + a["exited"])
