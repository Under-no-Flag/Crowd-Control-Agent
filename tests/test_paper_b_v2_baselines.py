from collections import Counter
from dataclasses import replace
from itertools import product
import json
from math import dist
from pathlib import Path

import pytest

from crowd_control_agent.evaluation.open_scene_metrics import (
    NativeOrderV2, paired_facts_v2, score_task_v2, summarize_v2,
)
from crowd_control_agent.methods.assessment.paper_b_v2 import (
    B1Calibration, DeepEnsCalibrationRecord, FeedbackBand, FeedbackCalibrationRecord, PhysResActive,
    build_method, builtin_method_registry, empirical_cvar, fit_b1_calibration,
    omniscient_oracle, run_method, train_b5_deep_ensemble,
)
from crowd_control_agent.methods.assessment.paper_b_v2.adapters import ItaewonSceneAdapter
from crowd_control_agent.methods.assessment.paper_b_v2.adaptive import boundary_priority
from crowd_control_agent.methods.assessment.paper_b_v2.confirmation import ScreenCell, confirm_top_k
from crowd_control_agent.methods.assessment.paper_b_v2.contracts import (
    BenchmarkTask, BranchOutcome, ObservationPacket, SceneAdapterRegistry, WorldState,
)
from crowd_control_agent.methods.assessment.paper_b_v2.deep_ens import DEFAULT_ALPHAPOSE, alphapose_python
from crowd_control_agent.methods.assessment.paper_b_v2.query_ledger import ArchiveTableBackend, PricedQueryLedger
from crowd_control_agent.methods.assessment.paper_b_v2.sampling import (
    maximin_latin_hypercube_worlds, maximin_worlds, normalize_features, split_online,
)
from crowd_control_agent.methods.assessment.paper_b_v2.sk_search import StochasticKriging
from crowd_control_agent.provenance import read, sha, write


ROOT = Path(__file__).resolve().parents[1]
SEARCH = (11, 12, 13, 14, 15)
LABEL = (21, 22)
FINAL = (31, 32, 33, 34, 35)
IDS = (
    "b1_smoothed_feedback", "b2_macro_rmpc", "b3_map_crn", "b4_cvar_saa",
    "b5_pretrained_deep_ens", "b6_pure_cbo_sk", "b7_cocba_crn",
)
OURS = "ours_physres_active"
RUN_IDS = ("status_quo", *IDS, OURS)


class SyntheticAdapter:
    scene_id = "synthetic-bridge"
    actions = ("u0", "pause", "reverse", "broadcast")
    hurdles = {"u0": 0, "pause": 5, "reverse": 15, "broadcast": 1}
    feature_names = ("queue", "use")
    feature_bounds = {"queue": (0, 100), "use": (0, 1)}

    def __init__(self):
        self.macro_calls = []
        self.rule_calls = []
        self.macro = favorable

    def extract_feedback_signals(self, task):
        # Observations in this fixture are already causal camera aggregates.
        return {name: row[name] for row in task.observation.readings
                for name in ("at_ramp", "northbound_per_s") if row.get(name) is not None}

    def predict_macro(self, task, world, action):
        self.macro_calls.append((world.world_id, action))
        return self.macro(task, world.world_id, action, 0)

    def build_verification_rule(self, task, action, eligible_world_ids):
        ids = tuple(eligible_world_ids)
        self.rule_calls.append((action, ids))
        return {"action": action, "covered_world_ids": ids, "requires_fresh_field_verification": True}


def packet(adapter, level):
    ita = isinstance(adapter, ItaewonSceneAdapter)
    names = adapter.feature_names
    bounds = adapter.feature_bounds
    meta = {"observed_at": 176, "available_at": 179}
    current = ({**meta, "camera": "south_street", "occupancy_people": level,
                "forward_crossings_people": 2 + level} if ita else
               {**meta, "channel": "ramp", "at_ramp": level, "northbound_per_s": 1 + level/10})
    # Deliberately late competing levels never reach the adapter.
    late = {**current, "observed_at": 178, "available_at": 181}
    late["occupancy_people" if ita else "at_ramp"] = 900
    return ObservationPacket(180, (late, current), names, bounds)


def make_task(adapter, *, budget=32, count=4, split="validation", history="held-out", level=90):
    ita = isinstance(adapter, ItaewonSceneAdapter)
    names = adapter.feature_names
    # Normalized design corners are the same across fixtures but units and
    # dimensions differ. Start MAP at index 0; maximin's next world is 3.
    spacing = [0, .15, .35, 1][:count]
    vectors = [(60 + 110*z, 63 + 10*z, 85 + 60*z, .5, 1) if ita else (90*z, .1 + .8*z)
               for z in spacing]
    pool = tuple(WorldState(i, dict(zip(names, x, strict=True)), x, float(i))
                 for i, x in enumerate(vectors))
    return BenchmarkTask(adapter.scene_id, history, adapter.actions, adapter.hurdles, 0, .5,
                         packet(adapter, level), pool, SEARCH, LABEL, budget, {"split": split})


def favorable(task, world, action, seed):
    """Seed adds a common cost shock; only paired differences cancel it."""
    cost = 2000 + 3 * seed + world
    if action == "u0":
        return BranchOutcome(.3, cost, False)
    if action == task.actions[1]:
        return BranchOutcome(-.4, cost + 12, True)  # cost-increasing safety rescue
    return BranchOutcome(.2, cost + 10, True)


def online_backend(task, producer=favorable):
    calls = []

    def backend(history, w, a, s):
        assert history == task.history_id
        assert s in task.search_seeds and s not in (*LABEL, *FINAL)
        assert (w, a, s) not in calls  # each unique key, including u0, billed once
        calls.append((w, a, s))
        return producer(task, w, a, s)

    return backend, calls


def fit_feedback(task, adapter):
    samples = []
    for i, (level, incumbent) in enumerate(((10, "u0"), (30, task.actions[1]), (90, "u0"))):
        t = replace(task, history_id=f"cal-feedback-{i}", observation=packet(adapter, level),
                    metadata={"split": "calibration"})
        # Low load should release an intervention; high load calls for rescue.
        outcomes = {a: favorable(t, 0, a, 4) for a in t.actions}
        if level < 90:
            outcomes["u0"] = BranchOutcome(-.4, 1500, False)
        samples.append(FeedbackCalibrationRecord(t, incumbent, outcomes))
    return fit_b1_calibration(adapter, samples)


def independent_facts(task):
    # Independent final evaluations are provided to scoring, not online code.
    def order(seed, action):
        r = favorable(task, 0, action, seed)
        safety = {"facility": "main", "metric": "density_people_m2", "value": 3.5 if not r.safe else 2,
                  "threshold": 3, "exceedance": not r.safe, "first_exceed_s": 240 if not r.safe else None,
                  "max_continuous_s": 15 if not r.safe else 0, "cumulative_s": 15 if not r.safe else 0,
                  "phase": "during_control" if not r.safe else "none", "grid_complete": True}
        return NativeOrderV2(seed, f"independent-roster-{seed}", (safety,), r.J, r.effective)

    return paired_facts_v2({a: [order(s, a) for s in FINAL] for a in task.actions}, FINAL)


@pytest.mark.parametrize("scene", ["itaewon", "synthetic"])
def test_all_methods_portable_and_scorable(scene, tmp_path, monkeypatch):
    adapter = ItaewonSceneAdapter(ROOT) if scene == "itaewon" else SyntheticAdapter()
    scenes = SceneAdapterRegistry((adapter,))
    task = make_task(adapter)
    methods = builtin_method_registry()
    assert methods.method_ids == RUN_IDS
    assert isinstance(build_method(OURS), PhysResActive)
    with pytest.raises(KeyError):
        build_method("omniscient_oracle")
    baseline = run_method("status_quo", task, scenes, lambda *_: pytest.fail("unexpected backend call"))
    assert (baseline.action, baseline.certified_baseline, baseline.alert, baseline.queries_used) == (
        "u0", False, False, 0)

    # No mocks, no interpreter substitution, and no skip on missing Torch.
    monkeypatch.setenv("CROWD_ALPHAPOSE_PYTHON", DEFAULT_ALPHAPOSE)
    assert alphapose_python().samefile(DEFAULT_ALPHAPOSE)
    cal_task = replace(task, history_id="cal-deepens", metadata={"split": "calibration"})
    records = [DeepEnsCalibrationRecord(cal_task, w.world_id, a, s, favorable(cal_task, w.world_id, a, s))
               for s in (101, 102) for w in cal_task.pool for a in cal_task.actions]
    temporary = tmp_path / "before-move.pt"
    trained = train_b5_deep_ensemble(records, temporary, adapter=adapter, max_training_runs=24, epochs=4, width=12)
    checkpoint = tmp_path / "portable.pt"
    temporary.rename(checkpoint)
    assert trained["members"] == 5 and trained["architecture"] == "ResidualMLP"
    assert trained["training_runs"] == 24 and trained["checkpoint_sha256"] == sha(checkpoint)
    assert Path(trained["interpreter"]).samefile(DEFAULT_ALPHAPOSE) and trained["torch_version"]

    settings = {
        IDS[0]: {"calibration": fit_feedback(task, adapter)},
        IDS[4]: {"checkpoint": checkpoint, "online_epochs": 2, "update_batch_size": 4},
        IDS[5]: {"beta": .5},
        IDS[6]: {"initial_worlds": 2},
    }
    facts = independent_facts(task)
    for i, method in enumerate((*IDS, OURS)):
        backend, calls = online_backend(task)
        d = methods.run_method(method, task, scenes, backend, **settings.get(method, {}))
        assert d.method_id == method and d.action in task.actions and d.wall_s > 0 and d.ranked
        assert d.queries_used == len(calls) == len(set(calls))
        assert d.queries_used == 0 if i < 2 else 0 < d.queries_used <= task.budget
        assert d.first_counterexample is None or 1 <= d.first_counterexample <= d.queries_used
        assert all((w, "u0", s) in calls for w, a, s in calls if a != "u0")
        if i == 0:
            assert d.action == task.actions[1]
        if i == 1:
            assert d.diagnostics["macro_evaluations"] == len(task.pool) * len(task.actions)
        if i == 2:
            assert {w for w, _, _ in calls} == {task.centre.world_id}
            assert d.action == task.actions[1]
        if i == 3:
            assert d.diagnostics["world_subset"] == tuple(w.world_id for w in maximin_latin_hypercube_worlds(task, 4))
            assert d.action == task.actions[1]
        if i == 4:
            assert d.queries_used == task.budget and d.diagnostics["members"] == 5
            assert d.diagnostics["input_dimension"] == len(task.observation.feature_names) + len(task.actions)
            assert d.diagnostics["online_updates"] >= 2
            assert d.diagnostics["initial_posterior_sha256"] != d.diagnostics["final_posterior_sha256"]
            assert d.diagnostics["offline_training_runs_sha256"] == trained["training_runs_sha256"]
            trace = d.diagnostics["search_trace"]
            assert trace[0]["update"] == 0 and trace[-1]["update"] > 0
            assert len({(r["world"], r["action"]) for r in trace}) > 1
            assert all(isinstance(r["margin_ucb"], float) for r in trace)
            assert d.diagnostics["independent_confirmation"] is False
            assert Path(d.diagnostics["interpreter"]).samefile(DEFAULT_ALPHAPOSE)
            assert d.diagnostics["torch_version"] == trained["torch_version"]
            assert d.diagnostics["training_runtime"]["torch_version"] == trained["torch_version"]
            assert d.diagnostics["checkpoint_sha256"] == sha(checkpoint) == trained["checkpoint_sha256"]
        if i in (5, 6):
            assert d.action == task.actions[1]
            assert len(d.diagnostics["early_vetoes"]) == len(task.actions) - 2
            assert len(d.diagnostics["confirmation_checks"]) == 2
            check_seeds = d.diagnostics["confirmation_seeds"]
            assert not set(check_seeds) & set(d.diagnostics["search_seeds"])
            assert d.diagnostics["confirmation_queries"] == sum(s in check_seeds for _, _, s in calls)
            assert all(c["passed"] and c["baseline_violated"] for c in d.diagnostics["confirmation_checks"])
        row = score_task_v2(facts, d.action, "I", None, d.certified_baseline, d.alert,
                            task.epsilon_loss, task.hurdles, d.queries_used, d.first_counterexample,
                            d.wall_s, track="A")
        summary = summarize_v2([row])
        assert summary["track"] == "A" and summary["regime_counts"]["I"] == 1
        assert row["queries"] == len(calls) and summary["WES"]["unknown"] == 0


def test_b5_single_alphapose_checkpoint_for_three_different_itaewon_forecast_domains(tmp_path, monkeypatch):
    adapter = ItaewonSceneAdapter(ROOT)
    histories = {h["id"]: h for h in read(
        ROOT / "config/experiments/heldout/paper_b_itaewon_mode_b.json")["histories"]}
    pulse_name = "station_pulse_people"

    def task_for(history):
        h = histories[history]
        forecast = h["demand"]["future_forecast"]
        task = make_task(adapter, history=history, split=h["split"], count=2, budget=4)
        bounds = {**adapter.feature_bounds, pulse_name: forecast[pulse_name]["range"]}
        observation = replace(task.observation, feature_bounds=bounds)
        pool = []
        for w in task.pool:
            x = {**w.features, pulse_name: forecast[pulse_name]["point"] + w.world_id}
            pool.append(replace(w, features=x, feature_vector=tuple(x.values())))
        return replace(task, observation=observation, pool=tuple(pool))

    first, second, validation = map(task_for, ("itaewon-c01", "itaewon-c02", "itaewon-v01"))
    clips = [t.observation.feature_bounds[pulse_name] for t in (first, second, validation)]
    assert clips[:2] == [(39, 103), (57, 149)] and len(set(clips)) == 3
    monkeypatch.setenv("CROWD_ALPHAPOSE_PYTHON", DEFAULT_ALPHAPOSE)
    checkpoint = tmp_path / "scene.pt"
    records = [DeepEnsCalibrationRecord(t, w.world_id, a, 101, favorable(t, w.world_id, a, 101))
               for t in (first, second) for w in t.pool for a in t.actions]
    report = train_b5_deep_ensemble(records, checkpoint, adapter=adapter, epochs=2, width=8)
    assert report["calibration_histories"] == [first.history_id, second.history_id]
    assert report["training_runs"] == 24 and dict(report["binding"]["feature_bounds"])[pulse_name] == [20, 160]
    backend, calls = online_backend(validation)
    d = run_method(IDS[4], validation, adapter, backend, checkpoint=checkpoint, online_epochs=1)
    assert d.queries_used == len(calls) == 4 and d.diagnostics["online_updates"] > 0
    assert Path(d.diagnostics["interpreter"]).samefile(DEFAULT_ALPHAPOSE)
    assert d.diagnostics["checkpoint_sha256"] == report["checkpoint_sha256"]
    assert d.diagnostics["torch_version"] == report["torch_version"]
    adapter.feature_bounds = {**adapter.feature_bounds, pulse_name: (19, 160)}
    with pytest.raises(RuntimeError, match="physical feature bounds mismatch"):
        run_method(IDS[4], validation, adapter, backend, checkpoint=checkpoint, online_epochs=1)


def test_feedback_hysteresis_and_calibration_firewall():
    adapter = SyntheticAdapter()
    task = make_task(adapter, level=50)
    band = B1Calibration(task.scene_id, task.actions, {"at_ramp": 100},
                         {"pause": FeedbackBand("at_ramp", .3, .7)}, ())
    for level, previous, expected in ((50, "u0", "u0"), (50, "pause", "pause"), (30, "pause", "u0"),
                                      (70, "u0", "pause"), (90, "pause", "pause")):
        d = run_method(IDS[0], replace(task, observation=packet(adapter, level)), adapter,
                       calibration=band, previous_action=previous)
        assert d.action == expected and d.queries_used == 0
        assert d.diagnostics["signals"]["at_ramp"] == level
    fitted = fit_feedback(task, adapter)
    assert set(fitted.scales) == {"at_ramp", "northbound_per_s"} and fitted.bands
    with pytest.raises(ValueError, match="calibration-only"):
        fit_b1_calibration(adapter, [FeedbackCalibrationRecord(
            task, "u0", {a: favorable(task, 0, a, 0) for a in task.actions})])
    with pytest.raises(ValueError, match="does not match"):
        run_method(IDS[0], replace(task, history_id=fitted.history_ids[0]), adapter, calibration=fitted)
    with pytest.raises(ValueError, match="calibration-only"):
        train_b5_deep_ensemble([DeepEnsCalibrationRecord(task, 0, "u0", 0, BranchOutcome(0, 1, False))],
                               "never-written.pt", adapter=adapter, epochs=1)


def test_macro_full_pool_minimax_and_conditional_rule():
    adapter = SyntheticAdapter()
    task = make_task(adapter, count=2)
    panel = {
        0: {"u0": (1, 3, False), "pause": (-.3, 8, True), "reverse": (1, 1, True), "broadcast": (1, 1, True)},
        1: {"u0": (-.3, 3, False), "pause": (1, 8, True), "reverse": (1, 1, True), "broadcast": (1, 1, True)},
    }
    adapter.macro = lambda t, w, a, s: BranchOutcome(*panel[w][a])
    d = run_method(IDS[1], task, adapter)
    assert adapter.macro_calls == [(w.world_id, a) for w in task.pool for a in task.actions]
    assert d.regime_estimate == "II" and d.action == "u0" and not d.alert and not d.certified_baseline
    assert d.conditional_thresholds["action"] == "pause" and adapter.rule_calls == [("pause", (0,))]
    assert d.conditional_thresholds["requires_fresh_field_verification"]
    d = run_method(IDS[1], replace(task, tau_cond=.75), adapter)
    assert (d.regime_estimate, d.alert) == ("IV-b", True)
    panel[0]["u0"] = (-.1, 3, False)
    d = run_method(IDS[1], task, adapter)
    assert (d.regime_estimate, d.certified_baseline, d.alert) == ("0", True, False)
    panel[0].update({a: (1, 3, True) for a in task.actions})
    panel[1]["u0"] = (1, 3, False)
    d = run_method(IDS[1], task, adapter)
    assert (d.alert, d.regime_estimate) == (True, "IV-a")
    for w, (pause, reverse) in enumerate(((2, 9), (6, 1))):
        panel[w]["pause"] = (-.1, pause, True)
        panel[w]["reverse"] = (-.1, reverse, True)
    d = run_method(IDS[1], task, adapter)
    assert (d.regime_estimate, d.action, d.diagnostics["worst_regret"]) == (
        "III", "pause", {"pause": 5, "reverse": 7})


def test_map_spends_full_budget_with_at_most_one_unbalanced_order():
    adapter = SyntheticAdapter()
    task = make_task(adapter, budget=11)
    backend, calls = online_backend(task)
    d = run_method(IDS[2], task, adapter, backend)
    assert d.queries_used == 11 and d.diagnostics["full_crn_reps"] == 2
    assert d.diagnostics["partial_crn_arms"] == 3 and d.action == "pause"
    assert Counter(a for _, a, _ in calls) == {"u0": 3, "pause": 3, "reverse": 3, "broadcast": 2}
    assert {w for w, _, _ in calls} == {task.centre.world_id}
    assert d.diagnostics["paired_mean_delta"]["pause"] == 12
    for budget, expect in ((999, len(SEARCH)*len(task.actions)), (2, 2), (0, 0)):
        t = replace(task, budget=budget)
        backend, calls = online_backend(t, lambda *_: BranchOutcome(.2, 10, True))
        d = run_method(IDS[2], t, adapter, backend)
        assert d.queries_used == expect and d.alert is (budget == 999)


def test_cvar_fractional_tail_maximin_and_risk_filter():
    adapter = SyntheticAdapter()
    task = make_task(adapter, budget=31)
    # Exact 1.05-observation tail: one whole maximum and .05 of next largest.
    assert empirical_cvar([-4] * 6 + [1]) == pytest.approx((1 - .05*4) / 1.05)
    assert empirical_cvar([-4] * 6 + [.1]) < 0  # a positive draw isn't always CVaR-unsafe

    def producer(t, w, a, s):
        if a == "u0":
            return BranchOutcome(-.2, 100, False)
        if a == "pause":
            return BranchOutcome(1 if (w, s) == (0, SEARCH[0]) else -4, 5, True)
        if a == "reverse":
            return BranchOutcome(-.1, 75, True)
        return BranchOutcome(-.5, 10, False)

    backend, calls = online_backend(task, producer)
    d = run_method(IDS[3], task, adapter, backend)
    assert d.queries_used == 28 and d.action == "reverse"
    assert set(d.diagnostics["world_subset"]) == {0, 1, 2, 3}
    assert d.diagnostics["risk_by_action"]["pause"] > 0
    assert d.diagnostics["risk_by_action"]["reverse"] < 0
    assert set(Counter((w, s) for w, _, s in calls).values()) == {4}
    backend, _ = online_backend(task, lambda *_: BranchOutcome(.1, 10, True))
    assert run_method(IDS[3], task, adapter, backend).alert


def test_b4_96_world_design_covers_every_marginal_stratum():
    adapter = SyntheticAdapter()
    task = make_task(adapter, budget=16)
    # 92 corner-cluster points plus four intermediate strata candidates.
    # Pure max-distance sampling happily takes four corners and leaves empty bins.
    points = [(x + i/1000, y + i/1000) for x, y in product((.02, .92), repeat=2)
              for i in range(23)] + [(.49, .49), (.51, .51), (.36, .64), (.64, .36)]
    pool = tuple(WorldState(i, {"queue": x*100, "use": y}, (x*100, y), i)
                 for i, (x, y) in enumerate(points))
    task = replace(task, pool=pool)

    def bins(worlds):
        return tuple({min(3, int(4 * normalize_features(w.features, task.observation.feature_bounds)[d]))
                      for w in worlds} for d in range(2))

    assert len(pool) == 96 and bins(maximin_worlds(task, 4)) != (set(range(4)),) * 2
    design = maximin_latin_hypercube_worlds(task, 4)
    assert bins(design) == (set(range(4)),) * 2
    assert design == maximin_latin_hypercube_worlds(task, 4)
    def separation(worlds):
        x = [normalize_features(w.features, task.observation.feature_bounds) for w in worlds]
        return min(dist(a, b) for i, a in enumerate(x) for b in x[i+1:])

    less_spread = tuple(pool[i] for i in (22, 69, 92, 93))
    assert bins(less_spread) == bins(design) and separation(design) > separation(less_spread)
    backend, calls = online_backend(task)
    d = run_method(IDS[3], task, adapter, backend)
    assert d.queries_used == 16 and d.diagnostics["world_subset"] == tuple(w.world_id for w in design)
    assert set(Counter(w for w, _, _ in calls).values()) == {len(task.actions)}


@pytest.mark.parametrize("method", IDS[5:])
def test_adaptive_budget_12_can_confirm_two_independent_worlds(method):
    adapter = SyntheticAdapter()
    task = make_task(adapter, count=2, budget=12)
    backend, calls = online_backend(task)
    d = run_method(method, task, adapter, backend, initial_worlds=2, beta=.5)
    assert d.action == "pause" and d.queries_used == len(calls) == 12
    assert d.diagnostics["search_queries"] == 8
    assert d.diagnostics["confirmation_queries"] == 4
    assert {r["world"] for r in d.diagnostics["confirmation_checks"] if r["passed"]} == {0, 1}
    assert set(calls[8:]) == {(w, a, SEARCH[-1]) for w in (0, 1) for a in ("u0", "pause")}


def test_signed_archive_regime_i_b5_b6_recommend_safe_effective_rescue(tmp_path, monkeypatch):
    adapter = SyntheticAdapter()
    task = make_task(adapter, count=2)
    calibration = replace(task, history_id="signed-cal", metadata={"split": "calibration"})
    action = task.actions[1]
    table = {}
    for t, seeds in ((task, task.search_seeds), (calibration, (101, 102, 103, 104))):
        for w, a, seed in product(t.pool, t.actions, seeds):
            unsafe = a in ("u0", "reverse")
            seconds = (5. + w.world_id if a == "u0" else 11. + w.world_id) if unsafe else 0.
            value = 12. if unsafe else 3. + w.world_id + (1 if t is task else 0)
            table[t.history_id, w.world_id, a, seed] = {
                "margin": int(unsafe), "J": 2e6 + 500 * (a == action) - 1200 * (a == "broadcast"),
                "effective": a in (action, "reverse"),
                "facility_summaries": [{"facility": "throat", "metric": "density_people_m2",
                    "value": value, "threshold": 10., "exceedance": unsafe, "grid_complete": True,
                    "first_exceed_s": 10. if unsafe else None, "phase": "during_control" if unsafe else "none",
                    "max_continuous_s": seconds, "cumulative_s": seconds}],
            }
    backend = ArchiveTableBackend(table, duration_thresholds={"density_people_m2": 5.})
    checkpoint = tmp_path / "signed.pt"
    monkeypatch.setenv("CROWD_ALPHAPOSE_PYTHON", DEFAULT_ALPHAPOSE)
    train = [DeepEnsCalibrationRecord(calibration, w, a, s, backend(h, w, a, s))
             for h, w, a, s in table if h == calibration.history_id]
    fitted = train_b5_deep_ensemble(train, checkpoint, adapter=adapter)
    before = run_method(IDS[4], replace(task, budget=0), adapter, backend, checkpoint=checkpoint)
    neural = run_method(IDS[4], task, adapter, backend, checkpoint=checkpoint)
    kriging = run_method(IDS[5], task, adapter, backend)
    assert neural.diagnostics["initial_posterior_sha256"] == before.diagnostics["initial_posterior_sha256"]
    assert neural.diagnostics["online_updates"] > 0
    assert neural.diagnostics["final_posterior_sha256"] != before.diagnostics["final_posterior_sha256"]
    assert sha(checkpoint) == fitted["checkpoint_sha256"]
    for decision in (neural, kriging):
        assert decision.action == action and not decision.alert
        assert decision.diagnostics["screen_safe_worlds"][action] == (0, 1)
        assert decision.diagnostics["screen_safe_worlds"]["broadcast"] == (0, 1)
        assert decision.diagnostics["eligible_worlds"]["broadcast"] == ()
        assert decision.diagnostics["screen_safe_worlds"]["u0"] == ()
    assert {check["world"] for check in kriging.diagnostics["confirmation_checks"] if check["passed"]} == {0, 1}
    assert not set(kriging.diagnostics["confirmation_seeds"]) & set(kriging.diagnostics["search_seeds"])


def test_kriging_normalization_replication_variance_and_optional_prior():
    cold = StochasticKriging(trend=lambda x: 3 + 2*x[0])
    assert cold.predict((.4,)).mean == 3.8 and cold.predict((.4,)).epistemic_variance == 1
    cells = [((0.,), (1., 3.)), ((1.,), (4., 4.))]
    sk = StochasticKriging(length_scale=.2, amplitude=2.).fit(cells)
    near, far = sk.predict((0.,)), sk.predict((.5,))
    assert near.epistemic_variance < far.epistemic_variance
    assert near.intrinsic_variance == pytest.approx(2., abs=1e-5)
    assert near.sd**2 == pytest.approx(near.epistemic_variance + near.intrinsic_variance)
    assert cold.fit(cells).predict((.8,)).mean != sk.predict((.8,)).mean
    toy = make_task(SyntheticAdapter(), count=4)
    assert maximin_worlds(toy, 0) == () and len(maximin_worlds(toy, 99)) == 4
    split = split_online(toy, confirmation_reps=2)
    assert split.search == SEARCH[:-2] and split.confirmation == SEARCH[-2:]
    assert split.search_budget + split.confirmation_budget == toy.budget
    assert split_online(replace(toy, search_seeds=(11,))).confirmation == ()


@pytest.mark.parametrize("method", IDS[5:])
def test_adaptive_search_early_veto_independent_confirmation_and_scope(method):
    adapter = SyntheticAdapter()
    task = make_task(adapter, budget=32)

    def producer(t, w, a, s):
        if a != "pause":
            return favorable(t, w, a, s)
        # Nonconstant, with a reliably safe but distinctly closer boundary at the maximin endpoint.
        return BranchOutcome((-.30 if w != 3 else -.09) - .005*(s % 2), 2020, True)

    backend, calls = online_backend(task, producer)
    d = run_method(method, task, adapter, backend, beta=.5, **({"initial_worlds": 2} if method == IDS[6] else {}))
    audit = d.diagnostics
    assert d.action == "pause" and not d.alert
    assert set(audit["early_vetoes"]) == {"reverse", "broadcast"}
    assert d.first_counterexample == 3
    assert audit["search_queries"] <= audit["search_budget"] == 24
    assert audit["confirmation_queries"] == 4 and d.queries_used <= 32
    assert {s for _, _, s in calls[audit["search_queries"]:]} == {SEARCH[-1]}
    assert all(sum(a == bad for _, a, _ in calls) == 1 for bad in audit["early_vetoes"])
    trace = audit["search_trace"]
    if method == IDS[5]:
        assert {"straddle", "ucb"} <= {r["phase"] for r in trace}
        assert {r["world"] for r in trace} - set(audit["initial_worlds"])
    else:
        assert audit["initial_worlds"] == (0, 3)
        assert {w for w, _, _ in calls} == {0, 3}
        assert audit["confirmation_checks"][0]["world"] == 3
        assert any(r["phase"] == "ocba" and r["acquisition"] > 0 for r in trace)
        assert audit["screen_covers_full_pool"] is False and not d.certified_baseline


def test_ocba_boundary_priority_uses_crn_delta_and_variation():
    def pair(margin, delta, cost):
        return BranchOutcome(margin, cost + delta, True), BranchOutcome(-.1, cost, False)

    far = [pair(-1, -15, 30), pair(-1.1, -15, 500)]
    near_hurdle = [pair(-1, -5.1, 30), pair(-1.1, -5.2, 500)]
    near_safety = [pair(-.01, -15, 30), pair(-.08, -15, 500)]
    near_loss = [pair(-1, 1.91, 30), pair(-1.1, 1.99, 500)]
    priority = lambda rows: boundary_priority(rows, "pause", 5, 2)
    assert min(map(priority, (near_hurdle, near_safety, near_loss))) > priority(far)
    assert priority(far) == priority([pair(-1, -15, 30), pair(-1.1, -15, 40)])


@pytest.mark.parametrize("method", IDS[5:])
def test_adaptive_baseline_certification_and_failed_confirm_not_approved(method):
    adapter = SyntheticAdapter()
    task = make_task(adapter, count=2)

    def base_safe(t, w, a, s):
        return BranchOutcome(-.5, 2000, False) if a == "u0" else BranchOutcome(.3, 2000, True)

    backend, _ = online_backend(task, base_safe)
    d = run_method(method, task, adapter, backend, beta=.5, initial_worlds=2)
    assert d.certified_baseline and d.regime_estimate == "0"
    assert all(c["action"] == "u0" and c["passed"] for c in d.diagnostics["confirmation_checks"])

    def failure(t, w, a, s):
        if s == SEARCH[-1] and a == "pause":
            return BranchOutcome(.1, 20, True)
        return favorable(t, w, a, s)

    backend, _ = online_backend(task, failure)
    d = run_method(method, task, adapter, backend, beta=.5, initial_worlds=2)
    assert (d.action, d.alert, d.certified_baseline) == ("u0", True, False)
    assert d.diagnostics["confirmation_checks"][0]["passed"] is False


def test_sk_conditional_export_not_executed_and_ocba_no_rule():
    adapter = SyntheticAdapter()
    task = make_task(adapter, count=2)

    def partial(t, w, a, s):
        if a == "pause" and w == 1:
            return BranchOutcome(.1, 1500, True)
        return favorable(t, w, a, s)

    backend, _ = online_backend(task, partial)
    d = run_method(IDS[5], task, adapter, backend, beta=.5, initial_worlds=2)
    assert d.regime_estimate == "II" and d.action == "u0" and not d.alert
    assert d.conditional_thresholds["covered_world_ids"] == (0,)
    assert d.diagnostics["confirmation_checks"][0]["action"] == "pause"
    rule_calls = list(adapter.rule_calls)
    backend, _ = online_backend(task, partial)
    d = run_method(IDS[6], task, adapter, backend, initial_worlds=2)
    assert d.conditional_thresholds is None and adapter.rule_calls == rule_calls


def test_targeted_confirmation_preflights_and_enforces_strict_hurdle():
    adapter = SyntheticAdapter()
    task = make_task(adapter, count=2)
    cell = ScreenCell(-.2, -.4, 10, -6, True)
    panel = {w.world_id: {"pause": cell} for w in task.pool}

    def threshold(t, w, a, s):
        return BranchOutcome(-.5, 20 if a == "u0" else 15, a != "u0")

    backend, calls = online_backend(task, threshold)
    ledger = PricedQueryLedger(task, backend)
    checks = []
    assert not confirm_top_k(task, ledger, panel, "pause", tuple(panel), SEARCH[-1:], cap=3,
                             k=2, beta=1.5, checks=checks)
    assert not calls and not checks
    assert not confirm_top_k(task, ledger, panel, "pause", tuple(panel), SEARCH[-1:], cap=4,
                             k=2, beta=1.5, checks=checks)
    assert len(calls) == 2 and len(checks) == 1 and checks[0]["delta_upper"] == -5
    assert not checks[0]["passed"]


def test_targeted_confirmation_ranks_top_k_and_reuses_independent_baseline():
    task = make_task(SyntheticAdapter())
    risk = (-.4, -.1, -.3, -.2)
    panel = {i: {a: ScreenCell(m, -1., 100., -20., True)
                 for a in task.actions} for i, m in enumerate(risk)}
    backend, calls = online_backend(task, lambda t, w, a, s: BranchOutcome(
        -.4, 100. if a == "u0" else 80., a != "u0"))
    ledger = PricedQueryLedger(task, backend)
    for a, cost in (("pause", 6), ("reverse", 3)):
        checks = []
        assert confirm_top_k(task, ledger, panel, a, tuple(panel), SEARCH[-1:], cap=cost,
                             k=3, beta=1.5, checks=checks)
        assert [c["world"] for c in checks] == [1, 3, 2]
    assert ledger.queries_used == len(calls) == 9
    assert sum(a == "u0" for _, a, _ in calls) == 3


def test_oracle_unranked_feasible_minimum_and_incomplete_panel():
    task = make_task(SyntheticAdapter())
    panel = {s: {a: favorable(task, 0, a, s) for a in task.actions} for s in FINAL}
    # A safe arm that wasn't physically effective is still a feasible comparator.
    for arms in panel.values():
        arms["broadcast"] = BranchOutcome(-.1, 20, False)
    d = omniscient_oracle(task, panel, expected_evaluation_seeds=FINAL)
    assert not d.ranked and d.diagnostics["ranked"] is False
    assert d.action == "broadcast" and d.queries_used == 0
    for arms in panel.values():
        arms["pause"] = arms["broadcast"] = BranchOutcome(.1, 20, False)
    d = omniscient_oracle(task, panel, expected_evaluation_seeds=FINAL)
    assert d.alert and d.action == "u0" and d.diagnostics["hindsight_action"] is None
    with pytest.raises(ValueError, match="complete"):
        omniscient_oracle(task, {FINAL[0]: panel[FINAL[0]]}, expected_evaluation_seeds=FINAL)
    substitute = {**{s: panel[s] for s in FINAL[:-1]}, 999: panel[FINAL[-1]]}
    with pytest.raises(ValueError, match="complete"):
        omniscient_oracle(task, substitute, expected_evaluation_seeds=FINAL)
    incomplete = {s: dict(arms) for s, arms in panel.items()}
    del incomplete[FINAL[-1]]["pause"]
    with pytest.raises(ValueError, match="complete"):
        omniscient_oracle(task, incomplete, expected_evaluation_seeds=FINAL)
    for invalid in (FINAL[:1], (*FINAL[:-1], FINAL[0]), (*FINAL[:-1], SEARCH[0]), (*FINAL[:-1], LABEL[0])):
        with pytest.raises(ValueError, match="five unique final-evaluation"):
            omniscient_oracle(task, panel, expected_evaluation_seeds=invalid)


def test_alphapose_guard_rejects_other_python_even_if_it_is_executable(monkeypatch):
    import sys
    monkeypatch.setenv("CROWD_ALPHAPOSE_PYTHON", sys.executable)
    with pytest.raises(ValueError, match="Alphapose"):
        alphapose_python()


def test_crowd_control_baseline_workflow_all_methods_and_independent_scoring(tmp_path, monkeypatch, capsys):
    from crowd_control_agent.cli import main
    from crowd_control_agent.experiments import paper_b_v2_baselines as runner

    adapter = SyntheticAdapter()
    monkeypatch.setattr(runner, "builtin_registry", lambda workspace: SceneAdapterRegistry((adapter,)))
    monkeypatch.setenv("CROWD_ALPHAPOSE_PYTHON", DEFAULT_ALPHAPOSE)
    t = make_task(adapter, count=2, budget=12)
    calibration = replace(t, history_id="checkpoint-cal", metadata={"split": "calibration"})
    ckpt = tmp_path / "cal.pt"
    train_b5_deep_ensemble(
        [DeepEnsCalibrationRecord(calibration, w.world_id, a, 101, favorable(calibration, w.world_id, a, 101))
         for w in calibration.pool for a in calibration.actions], ckpt, adapter=adapter, epochs=1, width=8,
    )
    write(tmp_path / "feedback.json", runner._json(fit_feedback(t, adapter)))
    spec = {"schema": 1, "benchmark": "paper_b_v2_baselines", "scene_id": adapter.scene_id,
            "tasks": "public.json", "backend": {"kind": "archive", "path": "online.json"},
            "methods": {method: {} for method in RUN_IDS}}
    spec["methods"][IDS[0]] = {"calibration": "feedback.json"}
    spec["methods"][IDS[4]] = {"checkpoint": ckpt.name, "online_epochs": 1}
    name = "test_v2_baselines"
    path = tmp_path / "config/experiments/presets" / f"{name}.json"
    write(path, spec)
    public = {"history_id": t.history_id, "track": "A", "issue_s": t.observation.issue_s,
              "readings": t.observation.readings, "feature_bounds": t.observation.feature_bounds,
              "pool": [{"world_id": w.world_id, "features": w.features, "distance": w.distance} for w in t.pool],
              "search_seeds": SEARCH, "certification_seeds": LABEL, "final_evaluation_seeds": FINAL,
              "budget": t.budget, "epsilon_loss": t.epsilon_loss, "tau_cond": t.tau_cond,
              "metadata": t.metadata}
    write(tmp_path / "public.json", runner._json({"schema": 1, "tasks": [public]}))
    online = tmp_path / "online.json"
    write(online, {"schema": 1, "outcomes": [
        {"history_id": t.history_id, "world_id": w.world_id, "action": a, "seed": s,
         "margin": o.margin, "J": o.J, "effective": o.effective}
        for w in t.pool for a in t.actions for s in SEARCH
        for o in [favorable(t, w.world_id, a, s)]
    ]})
    archive_before = sha(online)
    root = tmp_path / "run"
    reference = tmp_path / "heldout.json"
    args = ["--workspace", str(tmp_path), "--preset", name, "--out", str(root)]

    def cli(stage, *extra):
        main([stage, *args, *extra])
        return json.loads(capsys.readouterr().out)

    plan = cli("plan")
    assert not root.exists() and plan["methods"] == list(RUN_IDS)
    assert plan["scene_id"] == adapter.scene_id
    assert plan["effective"]["methods"][OURS] == vars(PhysResActive())
    assert cli("register")["registration_sha256"] == plan["registration_sha256"]
    assert not reference.exists()  # decisions are sealed before independent evidence is available
    called = Counter()
    get_outcome = runner.ArchiveTableBackend.__call__

    def count_queries(self, *key):
        assert key[3] in SEARCH
        called[key] += 1
        return get_outcome(self, *key)

    monkeypatch.setattr(runner.ArchiveTableBackend, "__call__", count_queries)
    run = cli("run")
    decisions = {r["decision"]["method_id"]: r["decision"] for r in read(root / "decisions.json")["data"]}
    assert run["decisions"] == len(RUN_IDS) and set(decisions) == set(RUN_IDS)
    assert decisions[OURS]["action"] == "pause" and decisions[OURS]["queries_used"] <= 12
    assert decisions[IDS[2]]["queries_used"] == decisions[IDS[3]]["queries_used"] == 12
    assert called[t.history_id, 0, "u0", SEARCH[0]] >= 2  # each method has its own priced ledger
    assert sum(called.values()) == sum(d["queries_used"] for d in decisions.values())
    assert cli("run") == run and sum(called.values()) == sum(d["queries_used"] for d in decisions.values())
    monkeypatch.setattr(runner.ArchiveTableBackend, "__call__",
                        lambda *_: pytest.fail("offline stages must not query the online backend"))
    refs = {"schema": 1, "tasks": [
        {"history_id": t.history_id, "regime": "I", "expected_facilities": [["throat", "density_people_m2"]],
         "branches": {
             a: [{"seed": s, "roster_sha256": f"roster-{s}", "cost": 20 if a == "u0" else 30,
                  "effective": a != "u0", "facility_summaries": [{
                      "facility": "throat", "metric": "density_people_m2", "value": 4 if a == "u0" else 2,
                      "threshold": 3, "exceedance": a == "u0", "first_exceed_s": 240 if a == "u0" else None,
                      "max_continuous_s": 15 if a == "u0" else 0, "cumulative_s": 15 if a == "u0" else 0,
                      "phase": "during_control" if a == "u0" else "none", "grid_complete": True,
                  }]} for s in FINAL] for a in t.actions
         }}
    ]}
    write(reference, refs)
    evaluation = cli("evaluate", "--reference", str(reference))
    assert evaluation["scores"] == len(RUN_IDS)
    assert evaluation["summary"][IDS[2]]["A"]["SEAR"]["positive"] == 1
    assert evaluation["summary"][OURS]["A"]["SEAR"]["positive"] == 1
    assert cli("verify", "--reference", str(reference))["evaluation_sha256"] == evaluation["evaluation_sha256"]
    assert sha(online) == archive_before
    refs["tasks"][0]["branches"]["pause"][0]["cost"] += 1
    write(reference, refs)
    with pytest.raises(SystemExit) as exc:
        cli("verify", "--reference", str(reference))
    assert exc.value.code == 2 and "differs from the sealed evaluation" in capsys.readouterr().err


@pytest.mark.parametrize("kind", ["callable", "native"])
def test_v2_runner_opens_pluggable_backends_only_on_run(tmp_path, kind):
    from argparse import Namespace

    from crowd_control_agent.experiments import paper_b_v2_baselines as runner

    adapter = SyntheticAdapter()
    t = make_task(adapter, count=2, budget=4)
    online, calls = online_backend(t)
    opened = []

    def factory():
        opened.append(True)
        return online

    if kind == "native":
        adapter.open_outcome_backend = factory
    write(tmp_path / "public.json", runner._json({"schema": 1, "tasks": [{
        "history_id": t.history_id, "track": "B", "issue_s": t.observation.issue_s,
        "readings": t.observation.readings, "feature_bounds": t.observation.feature_bounds,
        "pool": [{"world_id": w.world_id, "features": w.features, "distance": w.distance} for w in t.pool],
        "search_seeds": SEARCH, "certification_seeds": LABEL, "final_evaluation_seeds": FINAL,
        "budget": 4, "epsilon_loss": 0, "tau_cond": .5,
    }]}))
    preset = {"schema": 1, "benchmark": "paper_b_v2_baselines", "scene_id": adapter.scene_id,
              "tasks": "public.json", "methods": {IDS[2]: {}},
              "backend": {"kind": kind, **({"id": "stub"} if kind == "callable" else {})}}
    args = Namespace(workspace=tmp_path, out=tmp_path / "out", config=None)
    for stage in ("plan", "register", "run", "run"):
        args.stage = stage
        runner.command(args, preset, scenes=SceneAdapterRegistry((adapter,)), backend_factories={"stub": factory})
        assert opened == ([True] if stage == "run" else [])
    assert len(calls) == 4

