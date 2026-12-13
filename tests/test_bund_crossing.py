"""Crossing registration, effect, and whole-group qualification, without native launches."""
from pathlib import Path

import pytest

from crowd_control_agent.provenance import read, digest, sha
from crowd_control_agent.experiments.waterfront.crossing import validate
from crowd_control_agent.simulation.waterfront import crossing, demand, geometry
from crowd_control_agent.simulation.waterfront.crossing.model import lower_map
from crowd_control_agent.simulation.waterfront.rules import admission
from crowd_control_agent.evaluation.waterfront.crossing import classify, margin

ROOT = Path(__file__).resolve().parents[1]
CFG = read(ROOT/"config/experiments/waterfront/bund_v2041_r3b.json")


@pytest.fixture(scope="module")
def site():
    net, polys=geometry.compile_network(*[read(ROOT/"config/geometry"/n) for n in
          ("bund_behavior_layout.json","bund_v2041_surfaces.json")])
    assert digest(net) == CFG["network_sha256"]
    assert digest(demand.targets(polys)) == CFG["targets_sha256"]
    return net, polys, crossing.residents(polys,24121203)


def test_navigation_parent_and_network_sealed():
    parent = ROOT/"models/bund/bund_v2041_walkable.mm"
    refined = ROOT/"models/bund/bund_v2041_crossing.mm"
    assert sha(parent) == CFG["parent_model_sha256"]
    assert lower_map(parent) == refined.read_bytes()
    assert sha(refined) == CFG["model_sha256"]
    prev = read(ROOT/"config/experiments/waterfront/bund_v2041_r2.json")
    for key in ("service_reference_60s","persistence_s","slow_m_s","platform_density_per_m2",
                "queue_tail_m","person_seconds_per_unit","conditional_fraction"):
        assert prev[key] == CFG[key]
    assert set(CFG["grid_surfaces"]) >= {"MainPlatform","LowerPromenade","PromenadeSouth",
                                        "NJ_Ground","RiverRoad","Landing09","JN_South"}


def test_common_history_lag_and_route_alternatives(site):
    net,polys,residents = site
    cases = [[105, 52, 0, 300],[52,105,0,300]]
    routes,lag = crossing.screen(net,polys,demand.targets(polys),residents,cases)
    assert all(t/1.25+300+30<600 for t in lag.values())
    assert all(v["alternates"]["N"]["extra_m"]>0 for k,v in routes.items()
               if k.startswith(("east>","west>")))
    assert not crossing.orders(routes,"east40")
    with pytest.raises(ValueError,match="clearance"):
        crossing.screen(net,polys,demand.targets(polys),residents,[[500,500,0,550]])
    for case in cases:
        rows=crossing.roster(residents,case)
        assert rows[:480]==residents and len(rows)==637
        assert set(p["floor"] for p in rows[:480]).isdisjoint(p["floor"] for p in rows[480:])
        assert all(150<=p["at"]<1650 for p in rows[480:])
        assert sum(r["group"]=="east" for r in rows)==case[0]


@pytest.mark.parametrize("ch",["N","S"])
def test_each_direction_and_reopening(ch):
    for a,opened in (("east40",(400,200)),("west40",(200,400)),("u0",(300,300))):
        for side in (0,1):
            assert sum(admission(a,ch,side,t) for t in range(600)) == opened[side]
            assert admission(a,ch,side,-1) and admission(a,ch,side,600)
    for t in (19.8,20,39.8,40,59.8,60,599.8):
        assert admission("east40",ch,0,t)==(t%60<40)
        assert admission("west40",ch,0,t)==(t%60<20)


@pytest.mark.parametrize("field,value",[("included_in_main_denominator",True),("formal_benchmark_allowed",True),
    ("seed",0),("unknown",1),("groups",{"one":[0,1,1,3]}),("worlds",[[3,4,0,300]]*4)])
def test_bad_registration_rejected(field,value):
    case=read(ROOT/"config/experiments/presets/wca.json")
    validate(case,CFG)
    case[field]=value
    with pytest.raises(ValueError):
        validate(case,CFG)


def test_spatial_red_line_overrides_a_cost_reversal_and_a_failed_arm_invalidates_panel():
    rows={}
    for w in range(4):
        for a in crossing.MENU:
            eligible=a in ("east40","west40")
            cost=100 if ((a=="east40")==(w<2)) else 200
            rows[f"w{w}/{a}"]=dict(peak_ratio=.55,density_s=0 if eligible else 10,
                    spill_s=0,clean=True,outside=0,alive=0,cycles_both=4,travel_s=cost,effective=eligible)
    def kind():
        v=classify(rows,list(range(4)),CFG)["diagnostic"]
        return v and v["regime"]
    assert kind()=="III"
    rows["w3/east40"]["density_s"]=10
    assert kind()=="I"
    rows["w3/west40"]["spill_s"]=10
    assert kind()=="II"
    rows["w0/u1"]["clean"]=False
    assert kind() is None
    rows["w0/u1"]["clean"]=True
    for r in rows.values():
        r.update(density_s=10)
    assert kind()=="IV-a"
    for i in range(3):
        rows[f"w{i}/u0"].update(density_s=0)
    assert kind()=="IV-b"
    rows["w3/u0"].update(density_s=0)
    assert kind()=="0"
    rows["w0/u0"]["cycles_both"]=1
    assert kind() is None
    assert margin(dict(peak_ratio=1,density_s=9,spill_s=9),CFG)==0

def test_registered_pools_match_shared_demand_and_keep_full_groups():
    presets = ROOT / "config/experiments/presets"
    def load(name):
        registration = read(presets / (name + ".json"))
        validate(registration, CFG)
        assert registration["id"] == name
        assert registration["navigation"] == "lower20"
        return registration

    medium, light, combined = map(load, ("wcmp", "wclp", "wcrp"))
    for case in (medium, light, combined):
        assert case["stage"] == "pool"
        assert all(len(set(ix)) == len(ix) == 32 for ix in case["groups"].values())
        assert case["seed"] == 24121203
    assert set(medium["groups"]["exchange"]) & set(medium["groups"]["eastbound"]) == set(range(28))
    shared = (load("wcl")["worlds"] + medium["worlds"][:28] + load("wcf")["worlds"]
              + load("wcd")["worlds"] + load("wcg")["worlds"])
    assert combined["worlds"][:44] == shared
    assert len(combined["worlds"][44:]) == 26
    balance = load("wctp")
    assert balance["groups"] == {"balance": list(range(32))}
    assert balance["worlds"][:20] == [
        world for name in ("wcm", "wca", "wcg", "wci", "wce") for world in load(name)["worlds"]
    ]
    assert balance["worlds"][20:] == [
        [e, w, 0, 300] for e in (95, 115, 135) for w in (90, 105, 120, 135)
    ]
    for panel in ("peak", "pulse", "duration"):
        group = combined["groups"][panel]
        twin = combined["groups"]["rare_" + panel]
        assert set(group).intersection(twin) == set(twin[-4:]) == set(group[-4:])
    invalid = dict(combined, groups={**combined["groups"], "short": list(range(31))})
    with pytest.raises(ValueError, match="32 members"):
        validate(invalid, CFG)


def test_action_eligibility_is_distinct_from_exceeding_a_constraint():
    rows = {}
    for i in range(32):
        for action in crossing.MENU:
            # An intervention at exactly the registered saving hurdle fails the strict test.
            rows[f"w{i}/{action}"] = dict(
                peak_ratio=0.5, density_s=0, spill_s=0, clean=True, outside=0, alive=0,
                cycles_both=2, travel_s=1000 - 120 * CFG["resource_units"][action],
                effective=action != "u0")
    def diagnostic():
        return classify(rows, list(range(32)), CFG)["diagnostic"]

    assert diagnostic()["sub_regime"] == "0-pure"
    for i in range(4):
        rows[f"w{i}/u0"]["peak_ratio"] = 1.2
    result = diagnostic()
    assert result["regime"] == "IV-b" and result["fragmented_coverage"]
    assert result["coverage_profile"]["p_all_unsafe"] == 0
    assert result["coverage_profile"]["max_int_eligible_rate"] == 4 / 32
    assert result["map_trap"]["is_trap"]
    assert result["scarcity_tier"]["east40"] == "none"
    for i in (4, 5):
        rows[f"w{i}/east40"]["travel_s"] -= 0.2
    assert diagnostic()["regime"] == "IV-b"
    rows["w6/east40"]["travel_s"] -= 0.2
    assert diagnostic()["regime"] == "II"
    for i in (0, 1):
        for action in crossing.MENU:
            rows[f"w{i}/{action}"]["density_s"] = 10
    result = diagnostic()
    assert result["regime"] == "IV-b" and not result["fragmented_coverage"]
    assert result["coverage_profile"]["p_all_unsafe"] == 2 / 32
    assert result["scarcity_tier"]["east40"] == "high"
