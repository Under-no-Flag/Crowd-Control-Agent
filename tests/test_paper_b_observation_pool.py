from pathlib import Path
import sys

import numpy as np
import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]/"scripts"))
from paper_b_observation_pool import ConsistencySet, HallHistory, check_packet, total_covariance
from run_paper_b_t10_observation_pool import controls


def problem():
    cfg = dict(cutoff_s=81,grid_rows=66,grid_columns=100,grid_spacing_m=1.5,layout="rectangle",frame_rate=1,
               admission_capacity_per_s={"baseline":[4,4]},service_location="receiver",minimum_active_exclusive=5000,
               receiver_strip_depth_m=10,external_people_per_direction_per_s=1,external_arrival_window_s=70)
    spec = dict(history_max_people_per_side_per_s=6,bin_seconds=5,dwell_range_s=[0,30],future_internal_window_s=100,
                camera_half_width_m=20,free_speed_m_s=1.25,alpha=.05,gamma=1.1,lambda_max=1.5,pool_size=16,sobol_power=9)
    hall = HallHistory(cfg,spec)
    hall.set_operator([.03,.01,.9,1.1])
    model = ConsistencySet(hall, np.diag([16.,25.,25.,36.]), 3, spec)
    y = hall.observation(np.full(80,2.)).tolist()
    packet = dict(values=y,booked=[8,2],total=12,origin=81,issue=81,observed_at=81,available_at=81)
    return hall, model, packet


def test_nominal_relaxation_and_severe_mismatch_have_certified_distances():
    _, model, _ = problem()
    result = controls(model)
    assert [result[k]["lambda_star"] for k in ("nominal","relaxed","severe_mismatch")] == pytest.approx([1,1.25,2])
    assert result["relaxed"]["lambda_effective"] == pytest.approx(1.375)
    assert result["severe_mismatch"]["lambda_effective"] is None


def test_executable_histories_conserve_people_and_use_only_selected_features():
    hall, model, p = problem()
    result = model.sample(p, 111)
    assert result["status"]=="nominal" and len(result["worlds"])==16
    assert model.sample(dict(p,values=p["values"][:3]),111)==result
    assert len({w["history_digest"] for w in result["worlds"]})==16
    for w in result["worlds"]:
        assert hall.physical(w["history_rates"])
        s=w["state"]
        assert s["blind"]+s["visible"]==pytest.approx(s["active"])
        assert s["active"]+s["exited"]==pytest.approx(6600)
        assert s["idle"]+s["approaching"]+s["walking"]+2*s["receiving_queue_per_side"]==pytest.approx(s["active"])
        assert sum(w["intent_rates"])==12 and w["intent_rates"][0]>=8 and w["intent_rates"][1]>=2
        assert w["distance"] <= model.tau
    assert not hall.physical(np.full(80,6.))


@pytest.mark.parametrize("change",[{"observed_at":82},{"available_at":82},{"booked":[8,5]}])
def test_future_or_impossible_packet_does_not_generate_worlds(change):
    hall, _, p = problem()
    with pytest.raises(ValueError):
        check_packet(dict(p,**change),hall)


def test_exact_camera_and_covariance_components_add_without_double_counting():
    repeats = [[[1.,2],[2,3],[1,3]], [[4,5],[3,5],[2,4]]]
    fit = total_covariance(repeats,[[0,0],[0,0]],0.15,.25)
    assert np.allclose(np.add(fit["simulation"],fit["discrepancy"]),fit["total"])
    assert not np.any(fit["observation"]) and np.linalg.eigvalsh(fit["total"]).min()>0


def test_blind_support_checks_a_withheld_stock_against_the_whole_continuum():
    from diagnose_paper_b_t10_blind_support import stock_witness

    hall, model, p = problem()
    known = hall.state(np.full(80,2.))["blind"]
    feasible = stock_witness(model,p["values"],known,model.tau)
    assert feasible["status"] == "feasible" and feasible["minimum_distance_bounds"][1] < 1e-4
    assert stock_witness(model,p["values"],hall.n+100,model.tau)["status"] == "outside_physics"


def test_boundary_replacements_keep_size_future_commitments_and_integer_membership():
    from refine_paper_b_t10_blind_coverage import augment

    hall, model, p = problem()
    result = model.sample(p,443)
    changes = augment(model,np.array(p["values"]),result)
    original = result["worlds"]
    revised = original.copy()
    assert len(changes)==2
    for c in changes:
        i,w=c["index"],c["world"]
        revised[i]=w
        assert w["intent_rates"]==original[i]["intent_rates"] and w["dwell_s"]==original[i]["dwell_s"]
        assert hall.physical(w["history_rates"]) and w["distance"]<=model.tau+1e-8
    def bounds(rows):
        values=[w["state"]["blind"] for w in rows]
        return min(values),max(values)
    assert len({w["history_digest"] for w in revised})==len(original)
    assert bounds(revised)[0]<bounds(original)[0] and bounds(revised)[1]>bounds(original)[1]
