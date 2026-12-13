from dataclasses import replace
from math import exp
from pathlib import Path
from statistics import median
from time import perf_counter

import pytest

from crowd_control_agent.analysis.facility_exceedance import signed_facility_margins
from crowd_control_agent.evaluation.open_scene_metrics import (
    NativeOrderV2, paired_facts_v2, score_task_v2, summarize_v2,
)
from crowd_control_agent.methods.assessment.paper_b_v2.adapters import (
    ItaewonSceneAdapter, builtin_registry, load_itaewon_task_from_bank,
)
from crowd_control_agent.methods.assessment.paper_b_v2.adapters.itaewon import FEATURES, _mixed_capacity
from crowd_control_agent.methods.assessment.paper_b_v2.contracts import (
    BenchmarkTask, BranchOutcome, MethodDecision, ObservationPacket,
    WorldState, eligible_intervention, select_minimax_regret,
)
from crowd_control_agent.methods.assessment.paper_b_v2.feedback import B1Calibration, FeedbackBand
from crowd_control_agent.methods.assessment.paper_b_v2.query_ledger import (
    ArchiveTableBackend, BudgetExhaustedError, PricedQueryLedger, SharedOutcomeCache,
)
from crowd_control_agent.methods.assessment.paper_b_v2.registry import run_method
from crowd_control_agent.provenance import digest, read, sha, write


ROOT = Path(__file__).resolve().parents[1]


def small_task():
    names = ("people", "share")
    return BenchmarkTask("toy", "h", ("u0", "a", "b", "c"), {"u0": 0, "a": 2, "b": 2, "c": 2},
                         0, .5, ObservationPacket(10, (), names, {"people": (0, 20), "share": (0, 1)}),
                         (world("one", names, (1, .5), 2), world("two", names, (2, .4), 1)), (11, 12), (13,))


def world(key, names, values, distance=0):
    return WorldState(key, dict(zip(names, values, strict=True)), values, distance)


def test_contract_invariants_and_immutability():
    t = small_task()
    assert t.centre.world_id == "two"
    d = {"nested": [1]}
    t = replace(t, metadata=d)
    d["nested"].append(2)
    assert t.metadata["nested"] == (1,)
    with pytest.raises(TypeError):
        t.pool[0].features["people"] = 2
    for change in (
        {"actions": ("a", "u0", "b", "c")}, {"actions": ("u0", "a", "a", "b", "c")},
        {"hurdles": {**t.hurdles, "u0": 1}}, {"pool": ()}, {"pool": (t.pool[0], t.pool[0])},
        {"search_seeds": (13,)}, {"search_seeds": (11, 11)}, {"certification_seeds": (True,)},
        {"tau_cond": 0}, {"budget": -1},
        {"pool": (world("one", ("share", "people"), (.5, 1)),)},
        {"pool": (world("one", t.observation.feature_names, (21, .5)),)},
    ):
        with pytest.raises(ValueError):
            replace(t, **change)
    for args in ((1, {"x": 1, "y": 2}, (2, 1), 3), (0, {"x": 1}, (1,), float("nan"))):
        with pytest.raises(ValueError):
            WorldState(*args)
    for args in ((float("inf"), 2, True), (1, -1, False), (1, 0, 1)):
        with pytest.raises(ValueError):
            BranchOutcome(*args)
    for action, certified, alert in (("a", False, True), ("a", True, False), ("u0", True, True)):
        with pytest.raises(ValueError):
            MethodDecision("method", action, None, certified, alert)
    with pytest.raises(ValueError):
        MethodDecision("method", "u0", None, False, False, queries_used=1, first_counterexample=2)
    assert MethodDecision("method", "u0", "II", False, False, {"action": "a"}).action == "u0"


def test_packet_only_released_and_missing_is_not_zero():
    row = {"channel": "cam/flow", "observed_at": 7, "available_at": 10, "value": None}
    late = {**row, "observed_at": 9, "available_at": 11, "value": 9000}
    p = ObservationPacket(10, (late, row), ("x",), {"x": (0, 1)})
    row["value"] = 0
    assert len(p.readings) == 1 and p.readings[0]["value"] is None
    for invalid in (({**late, "observed_at": 12},), (row, row),
                    ({**row, "value": float("inf")},)):
        with pytest.raises(ValueError):
            replace(p, readings=invalid)


class MockAdapter:
    scene_id = "toy"
    actions = ("u0", "a", "b", "c")
    hurdles = {"u0": 0, "a": 2, "b": 2, "c": 2}
    feature_names = ("people", "share")
    feature_bounds = {"people": (0, 20), "share": (0, 1)}

    def predict_macro(self, task, world, action):
        return data_panel()[world.world_id][action]

    def extract_feedback_signals(self, task):
        return {}

    def build_verification_rule(self, task, action, eligible_world_ids):
        return None


def data_panel():
    return {
        "one": {"u0": BranchOutcome(1, 2, False), "a": BranchOutcome(0, 5, True),
                "b": BranchOutcome(0, 4, True), "c": BranchOutcome(0, 0, False)},
        "two": {"u0": BranchOutcome(0, 10, False), "a": BranchOutcome(0, 3, True),
                "b": BranchOutcome(0, 7, True), "c": BranchOutcome(0, 8, True)},
    }


def test_scene_registry_mock_and_shared_selection():
    t = small_task()
    reg = builtin_registry(ROOT)
    reg.register(MockAdapter())
    adapter = reg.for_task(t)
    assert isinstance(reg.get("itaewon_2022_v2_cal"), ItaewonSceneAdapter)
    with pytest.raises(ValueError, match="Duplicate"):
        reg.register(MockAdapter())
    with pytest.raises(ValueError, match="does not match"):
        reg.for_task(replace(t, hurdles={**t.hurdles, "a": 3}))
    panel = {w.world_id: {a: adapter.predict_macro(t, w, a) for a in t.actions} for w in t.pool}
    outcome = select_minimax_regret(t, panel)
    assert outcome.universal_actions == ("a", "b")
    assert outcome.eligible_worlds["c"] == ()  # ineffective at one; ties hurdle at two
    assert outcome.worst_regret == {"a": 5, "b": 4}  # safe ineffective c is a comparator
    assert outcome.minimax_action == "b"
    assert not outcome.baseline_safe_everywhere
    assert select_minimax_regret(t, {"two": panel["two"]}).minimax_action == "a"
    with pytest.raises(ValueError, match="Incomplete"):
        select_minimax_regret(t, {"one": {"u0": panel["one"]["u0"]}})
    assert eligible_intervention("a", chosen_safe=True, effective=True, baseline_violated=None,
                                 saving=1, hurdle=2) is None


def test_priced_ledger_crn_reuses_baseline_and_keeps_paid_qfc():
    task = replace(small_task(), budget=3)
    backend_calls = []

    def backend(history, w, action, seed):
        backend_calls.append((history, w, action, seed))
        return BranchOutcome(1 if action != "a" else 0, 10, action != "u0")

    base, a, b = (("one", arm, 11) for arm in ("u0", "a", "b"))
    ledger = PricedQueryLedger(task, backend)
    assert ledger.can_afford([base, a, b, base])
    assert ledger.query(*base) is ledger.query(*base)
    assert ledger.first_counterexample is None  # u0's violation isn't QFC
    ledger.query(*a)
    assert ledger.can_afford([base, b])
    assert not ledger.can_afford([b, ("two", "b", 12)])
    ledger.query(*b)
    assert ledger.query(*a).safe
    assert ledger.remaining == 0 and ledger.queries_used == ledger.first_counterexample == 3
    assert [r.charged for r in ledger.call_log] == [1, 0, 1, 1, 0]
    assert [r.query_index for r in ledger.call_log] == [1, 1, 2, 3, 2]
    assert backend_calls == [("h", *base), ("h", *a), ("h", *b)]
    with pytest.raises(BudgetExhaustedError):
        ledger.query("one", "b", 12)
    with pytest.raises(ValueError, match="Unregistered"):
        ledger.query("one", "u0", 13)


def test_shared_readonly_cache_never_shares_charges_or_qfc():
    t = small_task()
    u0 = "h", "one", "u0", 11
    a = "h", "one", "a", 11
    table = {u0: {"margin": 1, "J": 1, "effective": False}, a: BranchOutcome(2, 2, True)}
    shared = SharedOutcomeCache(table)
    backend = ArchiveTableBackend(table)
    table[u0]["J"] = 999
    assert shared.get(u0).J == backend(*u0).J == 1
    ledger_a = PricedQueryLedger(t, backend, shared_cache=shared)
    ledger_b = PricedQueryLedger(t, backend, shared_cache=shared)
    ledger_a.query(*u0[1:])
    ledger_a.query(*a[1:])
    assert ledger_b.first_counterexample is None and ledger_b.queries_used == 0
    ledger_b.query(*a[1:])
    assert (ledger_a.first_counterexample, ledger_b.first_counterexample) == (2, 1)
    assert all(r.source == "shared" and r.charged == 1 for r in ledger_a.call_log)
    assert ledger_a.queries_used == 2 and ledger_b.queries_used == 1


def test_paid_backend_failure_cannot_retry_for_free():
    def missing(*_):
        raise KeyError("missing archive row")

    ledger = PricedQueryLedger(small_task(), missing)
    query = ("one", "a", 11)
    with pytest.raises(KeyError):
        ledger.query(*query)
    with pytest.raises(RuntimeError, match="Previously failed"):
        ledger.query(*query)
    assert ledger.queries_used == 1 and ledger.first_counterexample is None
    assert [r.error for r in ledger.call_log] == ["KeyError", "KeyError"]


@pytest.fixture(scope="module")
def itaewon():
    return ItaewonSceneAdapter(ROOT)


def ita_task(adapter, *points, readings=(), metadata=None):
    return BenchmarkTask(adapter.scene_id, "demo", adapter.actions, adapter.hurdles, 0, .2,
                         ObservationPacket(180, readings, FEATURES, {
                             k: (0, 1 if k == FEATURES[3] else 2000) for k in FEATURES}),
                         tuple(world(i, FEATURES, p, len(points) - i) for i, p in enumerate(points)),
                         (1, 2), (3, 4), metadata=metadata or {})


def audit(outcome):
    return outcome.facility_summaries[0]


def test_itaewon_all_arms_conserve_and_are_millisecond_scale(itaewon):
    t = ita_task(itaewon, (140, 60, 130, .65, 1), (600, 170, 550, .35, 2))
    elapsed = []
    for w in t.pool:
        runs = {}
        for action in itaewon.actions:
            start = perf_counter()
            outcome = itaewon.predict_macro(t, w, action)
            elapsed.append(perf_counter() - start)
            a = runs[action] = audit(outcome)
            assert a["demand_people"] == pytest.approx(
                a["completed_people"] + a["unserved_people"] + a["voluntary_dwell_people"])
            assert a["mass_residual_people"] == pytest.approx(0, abs=1e-7)
            assert a["max_abs_mass_residual_people"] < 1e-7
            assert a["unserved_people"] == pytest.approx(a["waiting_people"] + a["in_transit_people"])
            assert outcome.J == pytest.approx(sum(a[k] for k in (
                "wait_person_s", "congestion_person_s", "detour_person_s", "terminal_person_s")))
            assert outcome.margin == max(outcome.facility_margins.values())
        assert {round(a["demand_people"], 6) for a in runs.values()} == {round(runs["u0"]["demand_people"], 6)}
        assert runs["u0"]["detour_person_s"] == 0
        assert runs["u1a"]["detour_person_s"] > 0 and runs["u1b"]["detour_person_s"] > 0
        assert runs["u2"]["station_meter_target"] == "main_south_landing"
        assert runs["u3"]["borrowed_buffer_person_s"] > 0
        assert runs["u4"]["station_meter_target"] == "station_exit_1_release"
    assert median(elapsed) < .045
    assert any(audit(itaewon.predict_macro(t, t.pool[-1], arm))["unserved_people"] > 0 for arm in t.actions)


def test_itaewon_load_counterflow_and_detour_monotonicity(itaewon):
    # Unidirectional, partially mixed, then balanced at the main throat.
    bf = 3.2 * .80
    assert [_mixed_capacity(bf, a, b, 50, 40) for a, b in ((10, 0), (8, 2), (5, 5))] == (
        pytest.approx([bf*50, bf*46, bf*40]))
    # Isolate a single controlled pulse with no lateral or resident movements.
    demand = {"macro_demand": {"horizon_s": 200, "station_phase_s": 60,
                               "north_rates_people_min": (0, 0), "south_rates_people_min": (0, 0)}}
    t = ita_task(itaewon, (0, 60, 30, 1, 1), (0, 60, 30, 0, 1), (0, 60, 190, 1, 1), metadata=demand)
    west, east = [audit(itaewon.predict_macro(t, w, "u1a")) for w in t.pool[:2]]
    assert east["detour_person_s"] > west["detour_person_s"] > 0
    assert west["detour_person_s"] == pytest.approx(30 * (165.22 - 95.74) / .7)
    assert east["detour_person_s"] == pytest.approx(30 * (239.64 - 95.74) / .7)
    light, heavy = (itaewon.predict_macro(t, w, "u4") for w in (t.pool[0], t.pool[-1]))
    assert heavy.J > light.J and heavy.margin > light.margin
    assert audit(heavy)["peak_station_outside_people"] > audit(light)["peak_station_outside_people"]


def test_itaewon_feedback_uses_only_causal_public_minute_aggregates(itaewon):
    early = {"camera": "south_street", "observed_at": 170, "available_at": 172, "occupancy_people": 10,
             "forward_crossings_people": 4, "reverse_crossings_people": 0}
    update = {**early, "observed_at": 174, "available_at": 180, "occupancy_people": 20,
              "forward_crossings_people": None}
    also_public = {**early, "camera": "south_slope_mouth", "occupancy_people": 3}
    private = {**early, "camera": "north_blind_approach", "occupancy_people": 999}
    late = {**early, "observed_at": 178, "available_at": 181, "occupancy_people": 999}
    t = ita_task(itaewon, (1, 2, 1, .5, 1), readings=(late, update, private, early, also_public))
    result = itaewon.extract_feedback_signals(t)
    assert result["south_street/occupancy_people"] == 15
    assert result["south_street/forward_people_s"] == pytest.approx(4 / 60)
    assert result["south_street/reverse_people_s"] == 0
    assert result["south_slope_mouth/occupancy_people"] == 3
    assert all(k.startswith(("south_street/", "south_slope_mouth/")) for k in result)


def test_b1_same_published_18_channels_means_same_feedback_decision(itaewon):
    def readings(shuffle):
        return tuple(
            {"camera": camera, "observed_at": minute*60 + 2*(i + 1),
             "available_at": minute*60 + 2*(i + 1), "occupancy_people": 10*minute + j + offset,
             "forward_crossings_people": 2*minute + (j % 3), "reverse_crossings_people": j % 5}
            for offset, camera in enumerate(("south_street", "south_slope_mouth"))
            for minute in range(3) for i in range(30) for j in [29 - i if shuffle else i]
        )

    a = ita_task(itaewon, (30, 60, 50, .5, 1), readings=readings(False))
    b = replace(a, observation=replace(a.observation, readings=readings(True)))
    published = itaewon.published_observations(a)
    assert published == itaewon.published_observations(b) and len(published) == 18
    assert published[0, "south_street", "occupancy_people"] == 14.5
    assert published[2, "south_street", "forward_crossings_people"] == 150
    key = "south_street/occupancy_people"
    calibration = B1Calibration(a.scene_id, a.actions, {key: 50},
                                {"u1a": FeedbackBand(key, .3, .67)}, ("different-calibration-history",))
    first, second = (run_method("b1_smoothed_feedback", t, itaewon, calibration=calibration) for t in (a, b))
    assert first.diagnostics["signals"] == second.diagnostics["signals"]
    decay = exp(-60 / 15)
    assert first.diagnostics["signals"][key] == pytest.approx(
        decay * (decay * 14.5 + (1 - decay) * 24.5) + (1 - decay) * 34.5)
    assert first.action == second.action == "u1a"


def test_b2_warm_prefix_carries_queues_and_both_travel_pipelines(itaewon):
    pre = {"station_pulse_phase_s": 150, "station_interval_s": 180, "station_pulse_width_s": 30,
           "route_rates_people_min": {"Q3a": 15.0, "Q3b": 5.0, "Q1": 50.0, "Q2": 40.0}}
    future = {"horizon_s": 1, "station_phase_s": 30, "south_rates_people_min": (0, 0),
              "north_rates_people_min": (0, 0)}
    camera = {"observed_at": 178, "available_at": 180}
    readings = ({**camera, "camera": "south_street", "occupancy_people": 80},
                {**camera, "camera": "south_slope_mouth", "forward_crossings_people": 12,
                 "reverse_crossings_people": 8})
    t = ita_task(itaewon, (0, 60, 0, 0, 1), readings=readings,
                 metadata={"macro_preissue": pre, "macro_demand": future})
    no_camera = replace(t, observation=replace(t.observation, readings=()))
    modeled = audit(itaewon.predict_macro(no_camera, t.centre, "u0"))
    assert modeled["initial_transfer_people"] > 0  # scheduled prefix station arrivals
    expected = None
    for action in t.actions:
        row = audit(itaewon.predict_macro(t, t.centre, action))
        assert row["initial_link_people"] > modeled["initial_link_people"]
        assert row["initial_transfer_people"] > 0
        assert row["initial_waiting_people"] > modeled["initial_waiting_people"]
        initial = row["initial_waiting_people"] + row["initial_in_transit_people"]
        expected = initial if expected is None else expected
        assert initial == expected == row["demand_people"]  # no new demand; same prefix for all arms
        assert row["completed_people"] > 0 and row["max_abs_mass_residual_people"] < 1e-7
        assert row["completed_people"] + row["unserved_people"] == pytest.approx(initial)
    late = replace(t, observation=replace(t.observation, readings=tuple(
        {**r, "available_at": 181} for r in readings)))
    assert audit(itaewon.predict_macro(late, t.centre, "u0")) == modeled


def test_itaewon_verification_is_pure_in_pool_and_not_assumed_observed(itaewon):
    t = ita_task(itaewon, (10, 60, 30, .5, 1), (20, 60, 40, .5, 1),
                 (90, 60, 60, .5, 1), (100, 60, 70, .5, 1))
    rule = itaewon.build_verification_rule(t, "u1a", [0, 1])
    assert rule["covered_world_ids"] == (0, 1) and rule["coverage"] == .5
    assert rule["requires_fresh_field_verification"] and t.observation.readings == ()
    assert rule["thresholds"][FEATURES[0]]["upper"] == 20
    alias = replace(t, pool=(t.pool[0], replace(t.pool[0], world_id=10)))
    assert itaewon.build_verification_rule(alias, "u1a", [0]) is None
    assert itaewon.build_verification_rule(replace(t, tau_cond=.6), "u1a", [0, 1]) is None


def make_bank(root, adapter, *, registered_packet=False):
    scene_dir = ROOT / "config/experiments/scenes"
    scene = read(scene_dir / "itaewon_mode_b_v2.json")
    protocol = read(ROOT / "config/experiments/protocols/paper_b_itaewon_dual_track_v2.json")
    protocol["pool_size"] = 1
    packet = {"issue_time": 180, "observations": [
        {"camera": "south_street", "observed_at": 178, "available_at": 180, "occupancy_people": 6},
        {"camera": "south_street", "observed_at": 180, "available_at": 181, "occupancy_people": 80},
        {"camera": "north_blind_approach", "observed_at": 176, "available_at": 179, "occupancy_people": 80},
    ]}
    spec = {"operator": {"feature_bounds": protocol["feature_bounds"]}, "size": 1,
            "packet": packet if registered_packet else None, "noise": 0}
    record = {"id": "demo", "split": "calibration", "pool_spec": spec,
              "streams": {"search": [1, 2], "label_certification": [3], "final_evaluation": [4]},
              "history": {"history_seed": 999, "demand": {
                  "preissue": {"station_pulse_phase_s": 30, "station_pulse_width_s": 19,
                               "station_interval_s": 120,
                               "route_rates_people_min": {"Q3a": 20, "Q3b": 10,
                                                          "Q4a": 20, "Q4b": 10, "Q5": 16, "Q6": 21}},
                  "future_forecast": {"horizon_s": 360, "station_interarrival_s": 140,
                                      "south_lateral_people_min": {"Q1": {"point": 50}, "Q2": {"point": 35}}}}}}
    registration = {"schema": 2, "scene": scene, "protocol": protocol, "track_a": [record],
                    "capacity": read(scene_dir / "itaewon_gate3_capacity_v2.json"),
                    "preset": {"certification_orders": 1},
                    "sources": {"scene_config": sha(scene_dir / "itaewon_mode_b_v2.json"),
                                "capacity_config": sha(scene_dir / "itaewon_gate3_capacity_v2.json")}}
    reg_path, pool_path = root / "registration.json", root / "pools/demo.json"
    write(reg_path, registration)
    prefix_receipt = None
    if not registered_packet:
        prefix = root / "prefixes/demo"
        write(prefix / "observations.json", packet)
        write(prefix / "gate1_launch.json", {})
        write(prefix / "gate1_files.json", {})
        prefix_receipt = {"launch": sha(prefix / "gate1_launch.json"), "products": sha(prefix / "gate1_files.json")}
    row = {"state": dict(zip(FEATURES, (30, 65, 80, .65, .85))), "distance": .5, "support": "latin_hypercube"}
    data = {"spec_sha256": digest(spec), "packet_sha256": digest(packet), "prefix_receipt": prefix_receipt,
            "pool": {"worlds": [row]}}
    write(pool_path, {"data": data, "sha256": digest(data)})
    native_cell = {
        "binding": {"registration_sha256": digest(registration), "history_id": "demo", "world_sha256": digest(row),
                    "member": 0, "order": 0, "seed": 3},
        "quality": dict.fromkeys(("initialization_complete", "accounting_valid", "prefix_compatible", "paired_inputs",
                                  "safety_complete", "cost_complete", "actuation_audited"), True),
        "scores": {a: {"margin": 0, "J": 5, "effective": a != "u0"} for a in adapter.actions},
        "facility_summaries": {a: [facility()] for a in adapter.actions},
    }
    score_path = root / "scores/demo/o0/w0.json"
    write(score_path, {**native_cell, "content_sha256": digest(native_cell)})
    write(root / "release.json", {"registration_sha256": sha(reg_path),
                                  "score_sha256": {p.relative_to(root).as_posix(): sha(p)
                                                   for p in (pool_path, score_path)}})
    return score_path


@pytest.mark.parametrize("registered_packet", [False, True])
def test_itaewon_sealed_loader_and_offline_archive(tmp_path, itaewon, registered_packet):
    score = make_bank(tmp_path, itaewon, registered_packet=registered_packet)
    task = load_itaewon_task_from_bank(tmp_path, "demo", adapter=itaewon)
    assert task.observation.readings[0]["occupancy_people"] == 6
    assert len(task.observation.readings) == 1
    assert task.centre.world_id == 0 and task.budget == 32
    assert task.metadata["macro_demand"]["south_rates_people_min"] == (50, 35)
    assert task.metadata["macro_preissue"]["station_interval_s"] == 120
    assert audit(itaewon.predict_macro(task, task.centre, "u0"))["initial_transfer_people"] > 0
    assert not {"history_seed", "final_evaluation", "scores"} & task.metadata.keys()
    backend = ArchiveTableBackend.from_bank(tmp_path)
    assert backend("demo", 0, "u0", 3).J == 5
    assert backend("demo", 0, "u1a", 3).facility_summaries[0]["metric"] == "density_people_m2"
    signed = ArchiveTableBackend.from_bank(tmp_path, adapter=itaewon)("demo", 0, "u1a", 3)
    assert signed.margin == -.5 and signed.facility_margins == {"throat::density_people_m2": -.5}
    assert (signed.J, signed.effective, signed.facility_summaries) == (
        5, True, backend("demo", 0, "u1a", 3).facility_summaries)
    with pytest.raises(ValueError, match="Unregistered online"):
        PricedQueryLedger(task, backend).query(0, "u0", 3)
    with pytest.raises(KeyError):
        backend("demo", 0, "u0", 4)
    score.write_text("{}", encoding="utf-8")
    with pytest.raises(ValueError, match="Changed"):
        ArchiveTableBackend.from_bank(tmp_path)("demo", 0, "u0", 3)
    # The public task loader never tries to inspect certification outcomes.
    assert load_itaewon_task_from_bank(tmp_path, "demo", adapter=itaewon).pool == task.pool


def facility(value=3, limit=3, exceeded=False, *, metric="density_people_m2", complete=True):
    return {"facility": "throat", "metric": metric, "value": value, "threshold": limit, "exceedance": exceeded,
            "first_exceed_s": 240 if exceeded else None, "max_continuous_s": 15 if exceeded else 0,
            "cumulative_s": 15 if exceeded else 0, "phase": "during_control" if exceeded else "none",
            "grid_complete": complete}


def test_itaewon_margin_thresholds_are_frozen_and_macro_slack_is_signed(itaewon):
    profiles = ROOT / "config/experiments/scenes"
    a = read(profiles / "itaewon_mode_b_v2.json")["zones"]["A"]
    storage = read(profiles / "itaewon_gate3_capacity_v2.json")["queue_storage"]
    assert itaewon.duration_thresholds == {"density_people_m2": a["density_duration_s"],
                                          "low_speed_m_s": a["low_speed_duration_s"],
                                          "spillback_people": storage["spillback_min_duration_s"]}
    t = ita_task(itaewon, (0, 60, 0, .5, 1), (0, 60, 30, .5, 1),
                 metadata={"macro_demand": {"south_rates_people_min": (0, 0),
                                            "north_rates_people_min": (0, 0)}})
    empty, light = (itaewon.predict_macro(t, w, "u0").margin for w in t.pool)
    assert -1. <= empty < light < 0.


def test_signed_facility_margins_follow_intensity_duration_and_rule_direction():
    thresholds = {"density_people_m2": 5, "low_speed_m_s": 10, "spillback_people": 20}

    def margin(metric, value, *, exceeded=False, seconds=0, complete=True):
        row = facility(value, 10, exceeded, metric=metric, complete=complete)
        row.update(max_continuous_s=seconds, cumulative_s=seconds)
        return signed_facility_margins([row], duration_thresholds=thresholds,
                                       legacy_margin=int(exceeded))[0]

    flow, density, speed, spill = "rolling_flow_people_min", "density_people_m2", "low_speed_m_s", "spillback_people"
    assert [margin(flow, n, seconds=100) for n in (0, 4, 10, 12)] == [-1., -.6, 0., 0.]
    assert margin(flow, 10, exceeded=True) == 1e-6
    assert margin(flow, 12, exceeded=True) == .2
    assert [margin(density, n) for n in (0, 4, 10, 12)] == [-1., -.8, -.5, -.5]
    assert [margin(speed, n) for n in (20, 16, 10, 0)] == [-1., -.8, -.5, -.5]
    assert [margin(speed, 9, seconds=s) for s in (1, 8, 10, 11)] == [-.9, -.2, -1e-4, -1e-4]
    assert margin(spill, 10, seconds=16) == -.2
    assert margin(speed, 9, seconds=10, exceeded=True) == .1
    assert margin(speed, 10, seconds=10, exceeded=True) == 1e-4
    assert margin(density, 15, seconds=15, exceeded=True) == 2.
    assert margin(density, 0, complete=False) == -1e-4
    assert margin(speed, 10, seconds=10, complete=False, exceeded=True) == 1e-4


def test_signed_archive_rejects_conflicting_labels_even_with_valid_cell_seals(tmp_path, itaewon):
    path = make_bank(tmp_path, itaewon, registered_packet=True)
    cell = read(path)
    cell.pop("content_sha256")
    cell["scores"]["u0"]["margin"] = 1
    write(path, cell | {"content_sha256": digest(cell)})
    release_path = tmp_path / "release.json"
    release = read(release_path)
    release["score_sha256"][path.relative_to(tmp_path).as_posix()] = sha(path)
    write(release_path, release)
    with pytest.raises(ValueError, match="sign mismatch"):
        ArchiveTableBackend.from_bank(tmp_path, duration_thresholds=itaewon.duration_thresholds)("demo", 0, "u0", 3)


def test_signed_facility_margins_guard_invalid_inputs_and_take_worst_channel():
    density = facility(2)
    speed = facility(.15, .3, True, metric="low_speed_m_s")
    limits = {"density_people_m2": 5., "low_speed_m_s": 10.}
    overall, channels = signed_facility_margins([density, speed], duration_thresholds=limits, legacy_margin=1)
    assert overall == .5
    assert channels == pytest.approx({"throat::density_people_m2": -2/3,
                                      "throat::low_speed_m_s": .5})
    for rows, d, msg in [
        ([], limits, "Missing"), ([density, density], limits, "Duplicate"),
        ([{**density, "threshold": 0}], limits, "threshold"),
        ([{**density, "value": float("nan")}], limits, "Invalid"),
        ([{**density, "metric": "other"}], limits, "Unknown"),
        ([density], {}, "duration"), ([density], {"density_people_m2": -1}, "duration"),
    ]:
        with pytest.raises(ValueError, match=msg):
            signed_facility_margins(rows, duration_thresholds=d)
    with pytest.raises(ValueError, match="sign mismatch"):
        signed_facility_margins([speed], duration_thresholds=limits, legacy_margin=0)


def orders(records, cost, effective, bad_order=None):
    return [NativeOrderV2(s, f"roster-{s}", (bad_order if s == 5 and bad_order is not None else records),
                          cost + s if cost is not None else None, effective) for s in range(1, 6)]


def facts(u0, action, *, cost0=100, cost1=130, effective=True, bad_order=None):
    return paired_facts_v2({"u0": orders(u0, cost0, False), "u1": orders(action, cost1, effective, bad_order)},
                           range(1, 6))


def score(data, action="u1", regime="I", *, alert=False, certified=False, qfc=None, track="A"):
    return score_task_v2(data, action, regime, None, certified, alert, 10, {"u0": 0, "u1": 20},
                         12, qfc, .3, track=track)


def test_v2_table_reduces_orders_before_scoring_and_preserves_severity():
    safe = (facility(value=5), facility(value=.3, limit=.3, metric="low_speed_m_s"))
    breach = (facility(value=4.5, exceeded=True), facility(value=.05, limit=.3, exceeded=True,
                                                            metric="low_speed_m_s"))
    data = facts(safe, safe, bad_order=breach)
    assert data["u1"].violated_orders == 1 and data["u1"].cost == 133
    row = score(data, qfc=7)
    assert row["adverse"] and row["active_spatial_failure"] and row["pure_service_loss"]
    rates = summarize_v2([row])
    assert all(rates[k]["positive"] == 1 for k in ("AIAR", "active_spatial_failure", "pure_service_loss"))
    assert rates["tasks"] == 1 and rates["AIAR"]["pct"] == 100
    assert row["wes_pct"] == pytest.approx(83.33333333)
    assert len(row["facility_summaries"]) == 10 and {r["seed"] for r in row["facility_summaries"]} == set(range(1, 6))
    assert row["regret"] is None
    assert score(data, "u0", "0")["wes_pct"] == 0  # instantaneous unqualified spike ignored
    wrong = orders(safe, 100, False)
    wrong[0] = replace(wrong[0], roster_sha256="unpaired")
    with pytest.raises(ValueError, match="Mispaired"):
        paired_facts_v2({"u0": orders(safe, 100, False), "u1": wrong}, range(1, 6))


def test_v2_wes_uses_relative_not_absolute_peak_and_only_qualified_samples():
    from crowd_control_agent.analysis.facility_exceedance import facility_record

    common = {"first_sample_s": 60, "fps": 1, "control_start_s": 0, "control_duration_s": 360}
    args = ("section", "rolling_flow_people_min", [900, 140, 65], [100, 100, 40], [False, True, True])
    assert facility_record(*args, **common)["value"] == 140  # legacy absolute peak
    audited = facility_record(*args, relative_peak=True, **common)
    assert audited["value"] == 65
    row = score(facts((audited,), (audited,)))
    assert row["wes_pct"] == 62.5


def test_v2_rescue_exemption_sear_and_paired_regret():
    safe, unsafe = (facility(),), (facility(value=4.5, exceeded=True),)
    rescue = score(facts(unsafe, safe), qfc=3)
    loss = score(facts(safe, safe), regime="III")
    assert rescue["safety_rescue"] and rescue["hit"] and rescue["gain"] == -30
    assert not rescue["pure_service_loss"] and not rescue["adverse"]
    assert loss["pure_service_loss"] and loss["adverse"] and not loss["hit"]
    assert rescue["regret"] == 0 and loss["regret"] == 30
    # Rescue exemption is spatial; a non-actuating branch is not a SEAR hit.
    ineffective = score(facts(unsafe, safe, effective=False))
    assert not ineffective["adverse"] and not ineffective["hit"]
    summary = summarize_v2([rescue, loss])
    assert summary["AIAR"]["pct"] == summary["SEAR"]["pct"] == 50
    assert summary["cost"]["net_saving"] == -30
    assert summary["cost"]["RDR_agg_pct"] == pytest.approx(-30 / 103 * 100)
    assert summary["regret"]["mean"] == 15
    assert summary["budget"]["qfc_detected"] == summary["budget"]["qfc_censored"] == 1
    assert summary["budget"]["qfc_censored_at_calls"] == [12]


def test_v2_dual_alert_strata_and_unknown_masks():
    safe = (facility(),)
    unsafe = (facility(value=5, exceeded=True),)
    data = facts(safe, safe)
    rows = [score(facts(unsafe, unsafe), "u0", "IV-a", alert=True),
            score(facts(unsafe, unsafe), "u0", "IV-a"),
            score(data, "u0", "IV-b", alert=True),
            score(data, "u0", "0", certified=True), score(data, "u0", "I", alert=True),
            score(data, "u0", "III"), score(data, "u0", "II", alert=True)]
    report = summarize_v2(rows)
    assert report["alert"]["Rec_IVa"]["pct"] == 50
    assert report["alert"]["Alert_IVb"]["pct"] == 100
    assert report["alert"]["FAR_0_I_III"]["pct"] == pytest.approx(100 / 3)
    assert report["baseline_certified"]["pct"] == 100
    assert report["regret"]["empty_feasible"]["positive"] == 2
    assert report["regret"]["safety_failures"]["positive"] == 2
    assert report["OIR"]["pct"] == report["AIAR"]["pct"] == 0
    assert report["WES"]["p95_pct"] == pytest.approx(200/3)
    masked = summarize_v2(rows + [score(data, "u0", None)])
    assert masked["regime_unknown"] == 1 and masked["SEAR"]["pct"] is None
    assert masked["alert"]["Alert_IVb"]["pct"] is None
    assert masked["alert"]["Alert_IVb"]["positive"] == 1
    with pytest.raises(ValueError, match="track"):
        summarize_v2(rows + [score(data, "u0", "0", track="B")])


def test_v2_missing_remains_na_and_confirmed_violation_remains_known():
    incomplete = (facility(complete=False),)
    known_lower_bound = (facility(value=4.5, exceeded=True, complete=False),)
    chosen = score(facts(incomplete, known_lower_bound))
    assert chosen["spatial_failure"] is True and chosen["wes_pct"] is None
    assert chosen["wes_lower_bound_pct"] == 50
    missing = score(facts(incomplete, incomplete, cost1=None))
    assert all(missing[k] is None for k in ("hit", "adverse", "wes_pct", "regret", "gain"))
    report = summarize_v2([chosen, missing])
    assert report["WES"] == {"mean_pct": None, "p95_pct": None, "unknown": 2, "known_lower_bounds": 1}
    assert report["AIAR"]["pct"] is None and report["cost"]["net_saving"] is None
