import json
from pathlib import Path
import xml.etree.ElementTree as ET

from crowd_control_agent.experiments.scenario_cell import inspect
from crowd_control_agent.experiments.scenario_pool import domain,packets,pool,validation,write_bank
from crowd_control_agent.provenance import read
from crowd_control_agent.simulation.scenario_outages import narrow_stair


ROOT = Path(__file__).resolve().parents[1]
PROTOCOL = read(ROOT/"config/experiments/protocols/paper_b_scenario_supplement.json")
REFERENCE = read(ROOT/"config/experiments/heldout/paper_b_scenario_supplement.json")


def test_per_history_pool_and_matched_boundaries():
    splits = validation(PROTOCOL,REFERENCE)
    for site,s in PROTOCOL["sites"].items():
        assert splits[site]["test/III"]==4
        bounds = domain(s,s["cases"][0][-1])
        bank = pool(s,bounds,96,123)
        assert len(bank)==96 and bank==pool(s,bounds,96,123) and bank!=pool(s,bounds,96,124)
        assert all(lo<=v[name]<=hi for name,(lo,hi) in bounds.items() for v in bank)
        axis = s["crossing_axis"]
        k = 96-2*len(bounds)+2*list(bounds).index(axis)
        low,high = bank[k:k+2]
        assert low[axis]<high[axis] and all(low[n]==high[n] for n in bounds if n!=axis)


def test_public_cell_delivers_only_selected_counts_and_pairs_the_demand(tmp_path):
    site = PROTOCOL["sites"]["gorge"]
    task = "diagnostic/gorge/g11"
    obs = packets([[55,58,"cell2",10],[57,60,"cell2",10]],60,[-.15,0,.15])
    obs["directional_flow"] = {}
    packet = dict(site="gorge",issue_s=60,evaluation_end_s=420,observations=obs,
                  forecast={"count":200},actions=site["actions"],
                  candidates=pool(site,domain(site,200),96,111),
                  parameter_grid={"facility":"EntryGate","quota_scope":"inbound","queue_discipline":"first_arrival_then_agent_id",
                                  "treatments":[dict(rate_people_min=25,duration_s=180)]})
    write_bank(tmp_path/"registration/public.zip",{task:packet})
    selection = dict(task=task,candidate=0,action="u0",order_seed=39,observation_channel="bias_+0.15")
    base = inspect(ROOT,tmp_path,selection)
    action = inspect(ROOT,tmp_path,{**selection,"action":"c25_t180"})
    assert base["arrival_schedule_sha256"]==action["arrival_schedule_sha256"]
    assert [r[-1] for r in action["observed_counts"]]==[12,12]
    assert sum(action["schedule"]["max_admissions_by_second"])==75 and "clean" not in action
    assert all(t>=60 for t,_ in action["arrival_counts"])


def test_outage_changes_only_the_selected_stair_goal_lines_and_mesh(tmp_path):
    original = ROOT/"models/anonymous_station/station.mm"
    target = tmp_path/"west.mm"
    narrow_stair(original,target,"west",2.4)
    src = ET.parse(original)
    out = ET.parse(target)
    assert ET.tostring(src.find("Objects/EastStair"))==ET.tostring(out.find("Objects/EastStair"))
    for suffix in ("Attributes/AttrCEActorGoalPointPositions/Data","Geometry/Geometry0/Vertices"):
        xyz = json.loads(out.find("Objects/WestStair/Body/"+suffix).get("v"))
        assert max(xyz[2::3])-min(xyz[2::3])==2.4
