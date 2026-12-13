"""Regression tests for the Qinhuai adapter without starting a native console."""

from argparse import Namespace
from copy import deepcopy
from pathlib import Path

import pytest

from crowd_control_agent.evaluation.fuzimiao_replay import facility, row, sensitivity, replicated_panel
from crowd_control_agent.experiments import track_b_regime_probe as probe
from crowd_control_agent.experiments.fuzimiao_track_b import panel_members
from crowd_control_agent.experiments.lkf_track_b import path_preflight
from crowd_control_agent.provenance import digest, read, write
from crowd_control_agent.provenance.legacy_urban import bind_registered_lkf, legacy_sources
from crowd_control_agent.simulation.fuzimiao import RiverNetwork, compile_layout, population
from crowd_control_agent.simulation.lkf_gate2_native import Policy
from crowd_control_agent.simulation.urban_control_geometry import footprint

ROOT = Path(__file__).resolve().parents[1]
CONFIG = ROOT / "config/experiments"
SCENE = read(CONFIG/"fuzimiao/scene_b3.json")
GEO = read(ROOT/SCENE["geometry"])
SEEDS = read(CONFIG/"presets/fzm_seeds.json")
CORNERS = SEEDS["candidates"][0]["corner_states"]


def test_placement_time_and_pairing():
    prefixes, totals = set(), set()
    for w in CORNERS:
        roster = population(SCENE, 241209, w["state"])["roster"]
        prefixes.add(digest([p for p in roster if p["arrival_frame"] < SCENE["issue_s"] * SCENE["fps"]]))
        totals.add(digest(roster))
        assert all(not p["initial"] and p["origin"] in {e["node"] for e in GEO["portals"]} for p in roster)
        for stream in ("southbound", "northbound"):
            times = [p["arrival_frame"] for p in roster if p["route"] == stream]
            assert max(times) - min(times) >= 120 * SCENE["fps"]
    assert len(prefixes) == 1 and len(totals) == 4


@pytest.mark.parametrize("share", [0, 1, -0.3, float("nan"), True])
def test_two_way_demand(share):
    with pytest.raises(ValueError):
        population(SCENE, 1, dict(south_share=share, crossing_people_min=90))


def test_3d_bridge_forks_and_legal_detour():
    network = RiverNetwork(GEO)
    routes = network.audit(SCENE)
    for key in ("northbound", "southbound"):
        assert routes[key]["open_m"] == pytest.approx(435.905, abs=.01)
        assert routes[key]["detour_m"] > 460
        assert "wenyuan_deck_n" in routes[key]["closed_edges"]
    assert routes["northbound"]["directed_m"]["u3"] > 1100
    assert routes["northbound"]["latest_stop_s"] < routes["southbound"]["latest_stop_s"]
    bad = deepcopy(SCENE)
    bad["routes"][1]["stop_s"] = 800
    with pytest.raises(ValueError, match="Arrival tail"):
        network.audit(bad)


def test_native_inventory_and_width():
    net = RiverNetwork(GEO)
    layout = compile_layout(SCENE, GEO, net)
    assert len(set(net.floor.values())) == 39 and len(layout["endpoints"]) == 43
    assert len(layout["external_nodes"]) == 6
    portals = layout["portals"]
    assert footprint(portals["wp:wende_top"]["geometry"]).area > footprint(portals["wende_top"]["geometry"]).area
    assert layout["routing"]["u2"]["directed"]["wende_n_junction"]["south_outer"][0] != "wende_n_mouth"
    assert layout["routing"]["u3"]["directed"]["south_east_junction"]["west_outer"][0] == "pingjiang_s_mouth"
    assert facility("route_wende_deck_n") == "wende"
    assert facility("floor_square_inner") == "square"
    assert facility("route_dashiba_mid_w") == "dashiba"


def test_two_in_three_out_readback():
    policy = Policy(SCENE["actions"][5], 10, 100, 5)
    for edge, banned in (("east_gate_mouth", "a_to_b"), ("north_staging", "a_to_b"),
                         ("west_staging", "a_to_b"), ("wende_s_mouth", "b_to_a"),
                         ("wenyuan_s_approach", "b_to_a")):
        reverse = "a_to_b" if banned == "b_to_a" else "b_to_a"
        assert policy.open(edge, banned, 9)
        assert not policy.open(edge, banned, 10) and policy.open(edge, reverse, 10)
        assert policy.open(edge, banned, 100)


def test_windows_paths_and_wine_limits(tmp_path):
    with pytest.raises(ValueError, match="185"):
        path_preflight(tmp_path/("x"*185), SEEDS["candidates"], SCENE["actions"])
    args = Namespace(stage="plan", workspace=tmp_path, workers=24)
    probe.validate_cli_args(args, worker_limit=24)
    with pytest.raises(ValueError):
        probe.validate_cli_args(args)
    args.workers = 25
    with pytest.raises(ValueError):
        probe.validate_cli_args(args, worker_limit=24)


def test_measured_duration_and_threshold_equality():
    rec = row("wende", "rolling_flow", [75, 76, 77, 0, 80], 75, dict(fps=1, issue_frame=1, stop_frame=4))
    assert rec["phase"] == "during_control" and rec["first_exceed_s"] == 1
    assert rec["max_continuous_s"] == 2 and rec["cumulative_s"] == 3


def test_pool_has_distinct_members_and_paired_prefixes():
    preset = read(CONFIG/"presets/fzm_pool.json")
    protocol = read(ROOT/preset["protocol"])
    signatures, prefix = set(), set()
    for c in preset["candidates"]:
        for w in c["corner_states"]:
            data = population(SCENE, c["seed"], w["state"])
            w["planned_population_sha256"] = digest(data)
            signatures.add(digest(data))
            prefix.add(digest([r for r in data["roster"] if r["arrival_frame"] < 1500]))
    assert len(signatures) == 96 and len(prefix) == 1
    result = panel_members(preset["candidates"], protocol)
    assert {k: len(v["members"]) for k, v in result.items()} == {"risk": 32, "conditional": 32}
    preset["candidates"][2]["seed"] += 1
    with pytest.raises(ValueError, match="same history"):
        panel_members(preset["candidates"], protocol)


def test_legacy_source_compatibility_has_strict_scope(tmp_path):
    pkg = ROOT/"src/crowd_control_agent"
    manifest = legacy_sources(pkg, ("simulation", "experiments", "orchestration", "evaluation"))
    assert not any("fuzimiao" in key for key in manifest)
    key = "experiments/track_b_regime_probe.py"
    router = pkg/key
    plan = dict(sources={key: "fresh"}, geometry="A")
    assert bind_registered_lkf(plan, tmp_path, router) == plan
    archived = dict(sources={key: ("63cfc653a2e125d9594633b0e04ae73dae85585351294fe6e5fbe4c00dd6c0b9"
                                  if b"\r\n" in router.read_bytes() else
                                  "4a7dd3dc433d9bb4abed3aac16ccc8a8c799d98674c408e2ffdea583a9e2d28a")},
                    geometry="A")
    write(tmp_path/"probe_plan.json", archived)
    assert bind_registered_lkf(plan, tmp_path, router) == archived
    modified = dict(plan, geometry="B")
    assert bind_registered_lkf(modified, tmp_path, router) == modified
    (tmp_path/"changed.py").write_bytes(router.read_bytes()+b"\n")
    assert bind_registered_lkf(plan, tmp_path, tmp_path/"changed.py") == plan


def test_sensitivity_does_not_change_frozen_score_or_merge_distinct_panels(tmp_path):
    plan = dict(scene=SCENE, protocol=read(CONFIG/"fuzimiao/protocol_b3.json"),
                candidates=deepcopy(SEEDS["candidates"]))
    actions = [a["id"] for a in SCENE["actions"]]
    for c in plan["candidates"]:
        for i, w in enumerate(c["corner_states"]):
            scores = {a: dict(margin=int(a == "u0"), J=100+int(a[1]), effective=True) for a in actions}
            facilities = {a: [dict(metric="rolling_flow", value=76 if a == "u0" else 42,
                                   threshold=75, exceedance=a == "u0")] for a in actions}
            write(probe._score_path(tmp_path, c["id"], i), dict(scores=scores, facility_summaries=facilities))
    stats = sensitivity(tmp_path, plan)["order0"]
    assert stats["1"]["regime"] == "I" and stats["1.1"]["regime"] == "0"
    assert replicated_panel(tmp_path, plan)["seed_agreement_rate"] == 1
    plan["candidates"][1]["corner_states"][0]["state"]["south_share"] = .3
    assert replicated_panel(tmp_path, plan) is None
    assert read(probe._score_path(tmp_path, "order0", 0))["scores"]["u0"]["margin"] == 1
