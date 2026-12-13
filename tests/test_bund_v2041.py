"""Bund R1/R2 protocol and regression evidence without starting MassMotion."""
from collections import Counter
from copy import deepcopy
from pathlib import Path
import xml.etree.ElementTree as ET

import pytest
import shapely as s

from crowd_control_agent.provenance import read, sha, digest, write
from crowd_control_agent.provenance.legacy_urban import bind_registered_fzm
from crowd_control_agent.simulation.waterfront.geometry import compile_network, LOW, SOUTH, JIN, UP
from crowd_control_agent.simulation.waterfront.demand import targets, smoke
from crowd_control_agent.simulation.waterfront.paths import orders, prescreen
from crowd_control_agent.simulation.waterfront.population import make, CUT
from crowd_control_agent.simulation.waterfront.rules import admission, controlled, ACTIONS
from crowd_control_agent.evaluation.waterfront.measures import transfer, longest
from crowd_control_agent.evaluation.waterfront.audit import roll
from crowd_control_agent.experiments.waterfront.refinement import refine

ROOT = Path(__file__).resolve().parents[1]


@pytest.fixture(scope="module")
def scene():
    return compile_network(read(ROOT/"config/geometry/bund_behavior_layout.json"),
                           read(ROOT/"config/geometry/bund_v2041_surfaces.json"))


def test_new_geometry_has_no_lower_jinniu_bypass(scene):
    net, polys = scene
    assert net["source"] == read(next((ROOT/"config/sources").glob("*v2041*.json")))["source"]["local_sha256"]
    assert len(net["floors"]) == 13 and len(net["edges"]) == 34
    assert polys[LOW].intersection(polys[JIN]).area<.001
    assert polys[SOUTH].intersection(polys[JIN]).area<.001
    assert polys[SOUTH].disjoint(polys[LOW])
    assert "Stair09Access" not in net["edges"]
    assert net["edges"]["JN_South"]["ends"] == [SOUTH,JIN]
    assert net["edges"]["Stair09"]["ends"] == [JIN,UP]
    assert "BC_CrossNanjingNorth" in net["edges"]
    assert all(net["edges"][f"BC_Ramp07_{i}"]["width"]==pytest.approx(3.8) for i in (1,2,3))
    assert len(smoke(targets(polys))) == 30


def test_native_refinement_is_deterministic_and_local(tmp_path,scene):
    net, _ = scene
    refine(ROOT,tmp_path,dict(network_digest=digest(net)),net,"run")
    refine(ROOT,tmp_path,dict(network_digest=digest(net)),net,"evaluate")
    first=ET.parse(ROOT/"models/bund/bund_v2041_r1.mm")
    second=ET.parse(tmp_path/"bund.mm")
    def floor_data(tree):
        return {r.tag:r.find("Attributes/AttrSurfaceMapResolution/Data/EnumValue").get("v")
                for r in tree.getroot().find("Objects") if r.find("Attributes/AttrSurfaceMapResolution/Data") is not None}
    left,right = floor_data(first),floor_data(second)
    assert {k for k in left if left[k]!=right[k]} == {UP,JIN}
    for key in net["edges"]:
        assert ET.tostring(first.find(f"Objects/{key}")) == ET.tostring(second.find(f"Objects/{key}"))


@pytest.mark.parametrize("factor",[1,4])
def test_rosters_are_paired_at_cutoff(scene,factor):
    net, polys = scene
    worlds = [make(factor,polys,20261212,k) for k in range(4)]
    assert [len(w) for w in worlds] == [780*factor,870*factor]*2
    def prefix(rows):
        return [dict(r,release=None) for r in rows if r["at"]<CUT]
    assert len({digest(prefix(rows)) for rows in worlds}) == 1
    for rows in worlds:
        init = [r for r in rows if r["at"]<CUT]
        assert sum(r["kind"]!="approach" for r in init)==480*factor
        assert len({tuple(r["xyz"]) for r in init}) == 600*factor
        assert all(polys[r["floor"]].covers(s.Point(r["xyz"][0],r["xyz"][2])) for r in rows)
        assert all(r["kind"]=="boundary" and r["group"] in ("north","south","henan")
                   for r in rows if r["at"]>=CUT)
    assert worlds[1][:len(worlds[0])]==worlds[0]
    for early,late in zip(worlds[0],worlds[2]):
        assert late["release"]-early["release"]==(900 if early["kind"]=="return" else 0)
        assert dict(early,release=late["release"])==late


def test_counterflow_and_detour_screen(scene):
    net, polys = scene
    rows = make(1,polys,20261212,3)
    paths = prescreen(net,polys,targets(polys),rows)
    assert not orders(paths,"u0")
    assert orders(paths,"u3a")==orders(paths,"u3b")
    assert "WT_a9" in orders(paths,"u4")["lo79>WT_b9"]
    assert paths["lo7>WT_mid"]["alternates"]["7"]["extra_m"]>0
    for key,r in paths.items():
        for a in ACTIONS:
            assert r["actions"][a]["wait_permitted"]["m"]>=r["open"]["m"]
            assert r["actions"][a]["phases"][-1]==r["open"]
    for ext,stop in (("henan",60),("north",180),("south",180)):
        approaches = [r["open"]["crossings"][0][2] for k,r in paths.items()
                      if k.startswith(ext+">") and r["open"]["crossings"]]
        assert stop+max(approaches)/1.25+30<=600


def test_admission_boundaries_and_clearance():
    for action in ACTIONS:
        for ch in "456789NS":
            for side in (0,1):
                assert admission(action,ch,side,-.2) and admission(action,ch,side,600)
    for t in range(600):
        assert admission("u3a","S",0,t)==(t%120<30)
        assert admission("u3b","S",0,t)==(t%120<60)
        assert not admission("u3b","S",1,t)
        assert not admission("u3a","N",0,t)
        assert admission("u3a","6",0,t)!=admission("u3a","7",0,t)
        assert admission("u4","6",0,t)!=admission("u4","9",0,t)
        assert not any(admission("u4","7",side,t) for side in (0,1))
    assert not controlled("7","BC_Ramp07_2",0)
    assert not controlled("7","BC_Ramp07_1",1)
    assert not controlled("7","BC_Ramp07_3",0)
    with pytest.raises(ValueError):
        admission("unsupported","7",0,20)


def test_same_visitors_and_net_volume_are_not_interchangeable():
    base=[[1,"7",0,10,41],[2,"9",0,50,70],[3,"7",0,80,100]]
    changed=[[1,"9",0,51,81],[2,"9",0,3400,3600],[3,"6",0,500,560]]
    r=transfer(base,changed)
    assert r["control"]["to_nine"]==1 and r["control"]["net_nine"]==0
    assert r["all"]["net_nine"]==1
    assert roll([[1,"4",0,0,2],[2,"4",1,299,303],[3,"4",0,300,307]],5,600,"4")["peak"] == 2
    assert longest([False,True,True,False,True])==2


def test_preserve_only_the_exact_previous_qinhuai_plan(tmp_path):
    pkg=ROOT/"src/crowd_control_agent"
    r="experiments/track_b_regime_probe.py"
    f="experiments/fuzimiao_track_b.py"
    old={"sources":{r:"9e969a5ed7f1f11fd8afdffdfbf5ed047679d7ec39ee7ea08c96b39e0a6d11c6",
                    f:"eaa27759fe5dcf66d129f7b27424020b58b0083225c9c0dcc858bbc0f7cede66"},"seed":1}
    new={"sources":{k:sha(pkg/k) for k in (r,f)},"seed":1}
    write(tmp_path/"probe_plan.json",old)
    assert bind_registered_fzm(new,tmp_path)==old
    edited=deepcopy(new)
    edited["seed"]=2
    assert bind_registered_fzm(edited,tmp_path)==edited


def test_revised_pairing_keeps_timing_and_moves_the_turning_point(scene):
    from crowd_control_agent.simulation.waterfront.itineraries.plaza import visits,guidance
    net,polys=scene
    for scale in (1,4):
        before=make(scale,polys,20261212,3)
        after=visits(before)
        for p,q in zip(before,after,strict=True):
            assert p==dict(q,via=p["via"],goal=p["goal"])
            if q["group"]=="south":
                assert q["via"][0]=="WT_aJS"
        assert sum(r["group"]=="south" for r in after)==180*scale
    paths=prescreen(net,polys,targets(polys),after)
    assert not guidance(paths,"u0")
    assert guidance(paths,"u3a")==guidance(paths,"u3b")
    assert guidance(paths,"u4")["lo79>WT_b9"]==["WT_bJN"]
    assert "WT_b5" not in guidance(paths,"u4")["up5>WT_west"]
    assert paths["south>WT_aJS"]["open"]["crossings"]==()
    for k,path in paths.items():
        for a in ACTIONS:
            for g in guidance(paths,a).get(k,[]):
                assert g in targets(polys)
            assert path["actions"][a]["phases"][-1]==path["open"]


def test_revised_protocol_frozen_model_and_separate_calibration():
    cfg=read(ROOT/"config/experiments/waterfront/bund_v2041_r2.json")
    assert cfg["model_sha256"]==sha(ROOT/"models/bund/bund_v2041_walkable.mm")
    assert cfg["development_only"] and cfg["follow_up_s"]==5400
    assert cfg["service_excluded"]=={} and set(cfg["service_reference_60s"])==set("456789NS")
    for group, multiplier in (("p",1),("h",4)):
        p=read(ROOT/f"config/experiments/presets/wt41{group}2.json")
        assert p["revision"]==2 and p["itineraries"]==cfg["itineraries"]
        assert p["multiplier"]==multiplier and p["seed"]==20261212
        assert p["benchmark"]=="paper_b_track_b_regime_probe"
        assert not p["formal_benchmark_allowed"] and not p["included_in_main_denominator"]


def test_high_density_requires_nonvoluntary_slow_people_on_the_same_floor():
    import numpy as np
    from crowd_control_agent.evaluation.waterfront.measures import SAMPLES, grid_metrics

    cfg = read(ROOT/"config/experiments/waterfront/bund_v2041_r2.json")
    sec = np.repeat(np.arange(10), 33)
    people = np.zeros(len(sec), dtype=SAMPLES)
    upper = np.ones(len(sec), dtype=bool)
    assert grid_metrics(people, upper, sec, cfg)["sustained"] == 10
    people["dwell"][sec == 4] = 1
    assert grid_metrics(people, upper, sec, cfg)["sustained"] == 5
    upper[::33] = False
    assert grid_metrics(people, upper, sec, cfg)["sustained"] == 0


def test_approach_queue_requires_contiguous_bands_and_a_common_gate_target():
    import numpy as np
    from crowd_control_agent.evaluation.waterfront.measures import SAMPLES, queue_metrics

    cfg = read(ROOT/"config/experiments/waterfront/bund_v2041_r2.json")
    job = dict(duration=12, edges={"Stair06": dict(ends=["low","high"],
               centers=[[0,0,0],[0,3,0]])}, channels={"Stair06":"6"})
    ids = dict(low=1, high=2, Stair06=3)
    sec = np.repeat(np.arange(12), 6)
    people = np.zeros(len(sec), dtype=SAMPLES)
    people["x"] = np.tile([1,6,11,16,21,26], 12)
    floor = np.ones(len(sec), dtype=int)
    target = np.full(len(sec), 3)
    data, mask = queue_metrics(people, sec, floor, target, ids, job, cfg)
    assert mask.all() and data["60"]["spill_s"] == 12
    assert data["61"]["waiting_s"] == 0
    target[2::6] = 99
    data, mask = queue_metrics(people, sec, floor, target, ids, job, cfg)
    assert not mask.any() and data["60"]["spill_s"] == 0


@pytest.mark.parametrize("fault", ["unfinished", "prefix", "roster", "observation", "at_issue"])
def test_one_bad_branch_blocks_classification_for_the_entire_panel(fault):
    from crowd_control_agent.evaluation.waterfront.measures import compare

    cfg = read(ROOT/"config/experiments/waterfront/bund_v2041_r2.json")
    plan = dict(protocol=cfg, preset=dict(multiplier=1))
    jobs, results = {}, {}
    for i in range(4):
        for action in ACTIONS:
            key = f"w{i}/{action}"
            jobs[key] = dict(rows=[i])
            data = dict(clean=True, prefix_sha256="shared", visible=[72],
                        at_issue=dict(NJ_Ground=120,MainPlatform=240,LowerPromenade=210,Landing09=30),
                        anomalies={}, platform=dict(sustained=0), queues={"60":dict(spill_s=0)},
                        flows={ch:dict(peak=1) for ch in cfg["service_reference_60s"]},
                        travel_s=1000, outside=0, alive=0)
            results[key] = (data, [[0,"7",0,10,35]])
    full = compare(None, jobs, results, plan)
    assert full["summary"]["diagnostic"] == "0" and len(full["sensitivity"]) == 12
    key = "w3/u4"
    row = results[key][0]
    if fault == "unfinished":
        row.update(clean=False, alive=1)
    elif fault == "roster":
        jobs[key]["rows"].append(7)
    elif fault == "prefix":
        row["prefix_sha256"] = "different"
    elif fault == "observation":
        row["visible"] = [71]
    elif fault == "at_issue":
        row["at_issue"]["Landing09"] += 1
    failed = compare(None, jobs, results, plan)
    assert failed["summary"]["diagnostic"] is None and failed["sensitivity"] == {}
    assert failed["transfers"] and not failed["summary"]["eligible_for_formal_use"]

