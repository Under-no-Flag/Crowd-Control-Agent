import json
from dataclasses import replace
from pathlib import Path
import sys
import xml.etree.ElementTree as ET

import pytest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/"scripts"))
from audit_paper_b_gorge_return import local_cells
from paper_b_scenic_gorge import camera_counts, meter_state, validate, visitors
from score_paper_b_scenic_gorge import spatial_metrics, verify_control


def preset():
    return json.loads((ROOT/"config/paper_b_scenic_gorge.json").read_bytes())


def test_registered_arrivals_and_latent_dwell():
    cfg = preset()
    validate(cfg)
    even = visitors(cfg,"even","short",cfg["seeds"][0])
    batches = visitors(cfg,"convoy","short",cfg["seeds"][0])
    long = visitors(cfg,"convoy","long",cfg["seeds"][0])
    assert len(even)==len(batches)==len(long)==300
    assert sum(v.initial for v in even)==36
    assert sum(v.at<cfg["cutoff_s"] for v in batches)==60
    assert [replace(e,at=b.at) for e,b in zip(even,batches)]==batches
    assert [replace(e,dwell=b.dwell) for e,b in zip(long,batches)]==batches
    assert all(e.dwell>b.dwell for e,b in zip(long,batches))
    with pytest.raises(ValueError):
        validate(dict(cfg,booked={"east":60}))


def test_visible_polygons_separate_the_levels_and_use_each_edge_once():
    cells,w,e,p = camera_counts([(-12.5,4,0),(-7.5,4,0),(12.5,4,0),(0,8,0),(-22,4,0),(18,4,1),(-38,4,1)])
    assert cells==[1,1,0,0,0] and (w,e,p)==(1,1,1)
    assert list(local_cells(-40,8,26))==[("ridge",1)]
    assert list(local_cells(26,4,9))==[("feet",0),("deck",5)]
    assert list(local_cells(-39,4,10))==[("feet",1)]


def test_density_signal_requires_the_same_cell_for_ten_seconds():
    cfg = preset()
    def sample(cell):
        return {**{f"cell{i}":20 if i==cell else 0 for i in range(5)},"west_mouth":0,"east_mouth":0,"plaza_gate":0}
    moving = spatial_metrics([sample(i%2) for i in range(10)],cfg)
    assert moving["bridge_seconds_ge_2"]==10 and not moving["sustained_primary"]
    assert spatial_metrics([sample(1)]*10,cfg)["sustained_primary"]


def test_gate_waits_for_the_delayed_report_and_uses_hysteresis():
    cfg = preset()
    cfg["cutoff_s"] = 10
    rule = cfg["meter"]
    assert meter_state(False,16,0,0,rule)
    assert not meter_state(False,13,0,0,rule)
    assert meter_state(True,13,0,0,rule)
    assert not meter_state(True,10,20,20,rule)
    rows = []
    for second in range(1,22):
        # Seen at second 12, published at 15 and applied to [15,16).
        rows.append(dict(second=second,closed_in=int(16<=second<=20),
                         **{f"cell{i}":16 if i==0 and second==12 else 0 for i in range(5)},west_mouth=0,east_mouth=0))
    switches = [dict(at=15,observed_at=12,closed=True,bridge=16,west=0,east=0),
                dict(at=20,observed_at=17,closed=False,bridge=0,west=0,east=0)]
    verify_control(rows,cfg,"meter",{"switches":switches})
    rows[11]["closed_in"] = 1
    with pytest.raises(ValueError):
        verify_control(rows,cfg,"meter",{"switches":switches})


def test_shipped_gorge_has_two_real_routes_and_portable_settings():
    doc = ET.parse(ROOT/"models/scenic_gorge/gorge.mm")
    objects = doc.find("Objects")
    assert all(objects.find(n) is not None for n in ("TimberBridge","FallsDeck","RidgeUp","RidgeTrail","RidgeDown",
               "EntryGate","ValleyExit","DemoCoach1","DemoCoach2","DemoCoach3","RW_camera_gorge","RW_camera_bridge"))
    assert len([n for n in objects if n.tag.startswith("View") and n.tag[4:].isdigit()])==12
    assert doc.find(".//AttrSettingsWorkingPath/Data").get("v")=="."
    assert doc.find(".//AttrSettingsFileName/Data").get("v")=="gorge.mm"
