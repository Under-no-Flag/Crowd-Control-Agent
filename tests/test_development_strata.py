import csv
import json
from pathlib import Path
import sqlite3

from crowd_control_agent.evaluation.capacity_strata import certificate, next_cell, station_capacity


def test_no_common_is_not_a_physical_capacity_failure():
    controls = ["usual","left","right"]
    rows = {(w,a):dict(public="history",demand=str(w),order=1,cost=10,peak=[0,0],exit=1)
            for w in range(2) for a in controls}
    capacity = {k:{"passes":True} for k in rows}
    result = certificate("station",controls,2,rows,capacity)
    assert result["category"] == "other_no_common_alternative"
    for k in rows:
        capacity[k]["passes"] = False
    assert certificate("station",controls,2,rows,capacity)["category"] == "all_controls_overloaded"
    rows.pop((1,"usual"))
    partial = certificate("station",controls,2,rows,capacity)
    assert partial["category"] == "unresolved"
    assert next_cell(controls,2,rows,partial) == (1,"usual")


def test_waterfront_can_certify_one_column_but_reversal_requires_failure_for_each_control():
    controls = ["two_way","split","meter"]
    def row(w, spatial=True):
        return dict(public="p", order=1, demand=str(w), exits=10,
                    spatial_pass=spatial, cost_by_terminal_weight={"60":100})
    rows = {(0,"split"):row(0),(1,"split"):row(1,False)}
    assert certificate("bund_waterfront",controls,2,rows,{})["reversals"] == {}
    rows.update({(w,"two_way"):row(w) for w in range(2)})
    assert certificate("bund_waterfront",controls,2,rows,{})["category"] == "unresolved"
    rows[1,"meter"] = row(1,False)
    assert certificate("bund_waterfront",controls,2,rows,{})["category"] == "no_common_alternative_with_reversal"
    rows[1,"split"] = row(1)
    assert certificate("bund_waterfront",controls,2,rows,{})["common"] == ["split"]
    rows[1,"split"]["exits"] -= 1
    assert not certificate("bund_waterfront",controls,2,rows,{})["common"]


def test_station_counts_completed_upward_crossings_and_sustained_exposure(tmp_path):
    protocol = Path(__file__).resolve().parents[1]/"config/experiments/protocols/trc_development_strata.json"
    cfg = json.loads(protocol.read_bytes())["station"]
    with (tmp_path/"frames.csv").open("w", newline="") as f:
        writer = csv.writer(f)
        writer.writerow(["second","west","east"])
        writer.writerows((t,106 if 31<=t<=39 else 105,106 if 31<=t<=40 else 0) for t in range(1,176))
    with sqlite3.connect(tmp_path/"station.mmdb") as db:
        db.execute("CREATE TABLE ObjectDB(ObjectID, ObjectName)")
        db.executemany("INSERT INTO ObjectDB VALUES (?,?)",[(1,"WestStair"),(2,"WestTicketHall")])
        db.execute("CREATE TABLE CurrentFloorStatesRTree(AgentID,CurrentFloor,FirstFrame,LastFrame)")
        db.executemany("INSERT INTO CurrentFloorStatesRTree VALUES (?,?,?,?)",
                       ((i, floor, start, end) for i in range(171) for floor,start,end in [(1,30,50),(2,51,70)]))
    result = station_capacity(tmp_path,cfg)
    assert (result["hall_limit"],result["stair_limit"],result["passes"]) == (105,170,False)
    assert result["sides"]["West"] == dict(peak=106,sustained_s=9,max_completed_per_window=171)
    assert result["sides"]["East"] == dict(peak=106,sustained_s=10,max_completed_per_window=0)
