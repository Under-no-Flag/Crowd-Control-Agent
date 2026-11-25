from dataclasses import replace
from pathlib import Path
import sys
import xml.etree.ElementTree as ET

import pytest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/"scripts"))
from paper_b_festival_streets import Cell, quay_doors, sensors, validate, visitors, waypoints
from run_paper_b_festival_streets import MODELS, PRESET, panel_cells, read
from score_paper_b_festival_streets import camera_metrics, expected_path


def test_equal_demand_and_shop_service_without_directional_ledger():
    cfg = read(PRESET)
    validate(cfg)
    for key in cfg["scenes"]:
        even = visitors(cfg,key,"steady",cfg["seeds"][0])
        grouped = visitors(cfg,key,"grouped",cfg["seeds"][0])
        assert len(even)==len(grouped)==256
        assert [replace(a,at=b.at) for a,b in zip(even,grouped)]==grouped
        assert sum(p.at<cfg["opening_s"] for p in even)==16
        assert sum(p.dwell>0 for p in even)==(256 if key=="quays" else 128)
    with pytest.raises(ValueError):
        validate(dict(cfg,booked=[50,50]))
    programme = read(ROOT/"config/paper_b_quays_group64.json")
    assert len(list(panel_cells(cfg,programme)))==9


def test_directional_controls_and_phase_clearance():
    cfg = read(PRESET)
    cut,phase = cfg["opening_s"],cfg["phase_s"]
    assert quay_doors(cfg,"usual",cut)==(True,True,False)
    assert quay_doors(cfg,"parallel",cut)==(True,False,True)
    assert quay_doors(cfg,"stagger",cut-1)==(True,True,False)
    assert quay_doors(cfg,"stagger",cut)==(True,False,False)
    assert quay_doors(cfg,"stagger",cut+phase-1)==(False,False,False)
    assert quay_doors(cfg,"stagger",cut+phase)==(False,True,False)
    assert quay_doors(cfg,"stagger",cut+cfg["stagger_window_s"])==(True,True,False)


def test_shops_move_and_through_visitors_keep_their_exit():
    cfg = read(PRESET)
    upper,lower = sorted(visitors(cfg,"terraces","grouped",cfg["seeds"][0])[:2],key=lambda p:p.origin,reverse=True)
    info = cfg["scenes"]["terraces"]["origins"]
    assert waypoints("terraces","court_walk",upper,info[upper.origin])==("GardenMarker",None,"LowerExit")
    assert waypoints("terraces","usual",upper,info[upper.origin])==("StreetMarker",None,"LowerExit")
    for c,prefix in [("usual","Shop"),("courtyard","CourtShop"),("court_walk","CourtShop")]:
        assert waypoints("terraces",c,lower,info[lower.origin])==(None,prefix+"%02d"%lower.counter,"UpperExit")
    assert expected_path("quays","parallel","SouthCourt",["SouthCourt","CanalDoor","CanalWalk","QuayLanding","MarketSquare"])
    assert not expected_path("quays","parallel","SouthCourt",["SouthCourt","SouthDoor","Forum","Arcade","MarketSquare"])


def test_service_reference_needs_a_continuous_exposure_in_one_physical_cell():
    cfg = read(PRESET)
    areas = [Cell("a","core",0,0),Cell("b","core",5,0)]
    assert not areas[0].contains(5,0,1) and areas[1].contains(5,0,1)
    assert not areas[0].contains(1,3,1)
    mixed = [{"a":20 if i%2 else 0,"b":0 if i%2 else 20} for i in range(10)]
    assert not camera_metrics(mixed,areas,cfg)["sustained_core"]
    assert camera_metrics([{"a":20,"b":2}]*10,areas,cfg)["sustained_core"]
    assert len(sensors("quays"))==12 and len(sensors("terraces"))==15


def test_each_delivered_model_is_portable_and_has_native_journeys():
    cfg = read(PRESET)
    for k,s in cfg["scenes"].items():
        tree = ET.parse(MODELS/(k+".mm"))
        objects = tree.find("Objects")
        assert all(objects.find(n) is not None for n in (*s["floors"],*s["links"],*s["exits"]))
        assert len([v for v in objects if v.tag.startswith(("FairNorthCourt","FairSouthCourt","FairLowerPlaza","FairUpperSquare"))])==6
        assert tree.find(".//AttrSettingsWorkingPath/Data").get("v")=="."
        assert tree.find(".//AttrSettingsFileName/Data").get("v")==k+".mm"
