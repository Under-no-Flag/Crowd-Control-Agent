"""PhysRes-Active mechanics, two scene contracts, and seed firewalls."""

from collections import Counter
from dataclasses import replace
from math import sqrt

import pytest

from crowd_control_agent.methods.assessment.paper_b_v2 import PhysResActive, ours_physres_active, run_method
from crowd_control_agent.methods.assessment.paper_b_v2.adapters.itaewon import V2, V21, ItaewonSceneAdapter
from crowd_control_agent.methods.assessment.paper_b_v2.adaptive import _Measurements, _fit_surface
from crowd_control_agent.methods.assessment.paper_b_v2.contracts import BranchOutcome
from crowd_control_agent.methods.assessment.paper_b_v2.physres_active import _affine_trend, _fit, _panel
from crowd_control_agent.methods.assessment.paper_b_v2.query_ledger import PricedQueryLedger
from crowd_control_agent.methods.assessment.paper_b_v2.sampling import OnlineSplit
from test_paper_b_v2_baselines import (
    FINAL, LABEL, SEARCH, SyntheticAdapter, favorable, make_task, online_backend,
)


METHOD = "ours_physres_active"


@pytest.mark.parametrize("scene", [V2, V21, "bridge"])
@pytest.mark.parametrize("budget", [0, 12, 32])
def test_adapter_portability_and_held_streams(scene, budget):
    adapter = SyntheticAdapter() if scene == "bridge" else ItaewonSceneAdapter(scene)
    task = make_task(adapter, count=3, budget=budget)
    backend, calls = online_backend(task)
    ledger = PricedQueryLedger(task, backend)
    d = ours_physres_active(task, adapter, ledger)
    g = d.diagnostics
    assert d.action in adapter.actions and g["macro_evaluations"] == len(task.pool) * len(task.actions)
    assert d.queries_used == len(calls) == len(set(calls)) <= budget
    assert set(g["search_seeds"]).isdisjoint(g["confirmation_seeds"])
    assert set(g["search_seeds"]) | set(g["confirmation_seeds"]) == set(SEARCH)
    assert not {s for _, _, s in calls}.intersection((*LABEL, *FINAL))
    assert {s for _, _, s in calls[:g["search_queries"]]} <= set(g["search_seeds"])
    assert {s for _, _, s in calls[g["search_queries"]:]} <= set(g["confirmation_seeds"])
    assert all((w, "u0", s) in calls for w, a, s in calls if a != "u0")
    assert all(r.charged == (1 if r.source == "backend" else 0) for r in ledger.call_log)
    if budget == 12:
        assert g["confirmation_budget"] >= 4
        checks = Counter(r["action"] for r in g["confirmation_checks"])
        assert checks and set(checks.values()) == {2}  # no partial confirmation blocks
    if budget == 0:
        assert d.queries_used == 0 and not d.certified_baseline


def test_preprune_requires_uniform_proven_lower_bound_strictly_above_margin():
    scene = SyntheticAdapter()
    task = make_task(scene, budget=24)

    def macro(t, w, a, s):
        bound = {"u0": .7, "pause": None, "reverse": .25, "broadcast": .1 if w == 3 else .3}[a]
        return BranchOutcome(.7, 1500, a != "u0", conservation_margin_lower_bound=bound)

    scene.macro = macro
    backend, calls = online_backend(task)
    d = run_method(METHOD, task, scene, backend)
    assert len(scene.macro_calls) == len(task.pool) * len(task.actions)
    assert set(d.diagnostics["pruned_actions"]) == {"reverse"}
    assert d.diagnostics["pruned_actions"]["reverse"]["min_lower_bound"] == .25
    assert {a for _, a, _ in calls} == {"u0", "pause", "broadcast"}

    backend, calls = online_backend(task)
    d = run_method(METHOD, task, scene, backend, enable_preprune=False)
    assert not d.diagnostics["pruned_actions"] and any(a == "reverse" for _, a, _ in calls)


def test_affine_shrinkage_corrects_large_level_shift_without_replication_leakage():
    alpha, rho = _affine_trend([(200., 48200.)], (100., 200., 300.), .5)
    assert rho == 1. and alpha == pytest.approx(48000., abs=1.)
    assert _affine_trend([], (1., 2.), .02) == (0., 1.)
    alpha, rho = _affine_trend([(100., 110.), (120., 150.)], (100., 110., 120.), .5)
    assert 1 < rho < 2  # shrink toward one, not the two-point slope
    assert abs(alpha + 110.*rho - 130.) < 5


@pytest.mark.parametrize("active", [True, False])
def test_initial_round_at_12_covers_six_arms_with_one_baseline(active):
    scene = SyntheticAdapter()
    scene.actions = ("u0", "a", "b", "c", "d", "e")
    scene.hurdles = {a: i for i, a in enumerate(scene.actions)}
    task = make_task(scene, budget=12)

    def macro(t, w, a, s):
        # The best-risk world differs by arm; aggregate consensus favours w=3.
        return BranchOutcome(10. if w == 3 else 12. if scene.actions.index(a) % 3 == w else 0.,
                             200., a != "u0")

    def native(t, w, a, s):
        return BranchOutcome(-.5, 250., a != "u0")

    scene.macro = macro
    backend, calls = online_backend(task, native)
    result = run_method(METHOD, task, scene, backend, enable_active_search=active)
    shared = 3 if active else task.centre.world_id
    trace = result.diagnostics["search_trace"]
    assert result.diagnostics["search_queries"] == 6
    assert [(r["world"], r["action"], r["seed"], r["phase"]) for r in trace] == [
        (shared, a, SEARCH[0], "initial") for a in scene.actions]
    assert calls[:6] == [(shared, a, SEARCH[0]) for a in scene.actions]
    assert all(d["margin"]["measured_worlds"] == 1 for d in result.diagnostics["affine_trends"].values())


def test_four_channel_screen_pools_residuals_and_uses_native_scalar_margin():
    scene = SyntheticAdapter()
    task = make_task(scene)
    features = {w.world_id: (w.world_id / 3.,) for w in task.pool}
    settings = PhysResActive()

    def native(t, w, a, s):
        margin = -.8 + .1*w
        return BranchOutcome(margin, 200. + 10*w, a != "u0",
                             {"dominant": margin, **{f"other-{i}": -10. for i in range(13)}})

    backend, _ = online_backend(task, native)
    evidence = _Measurements(PricedQueryLedger(task, backend), OnlineSplit(SEARCH, (), 32, 0))
    evidence.initialize((0, 1), task.actions)
    macro = {w: {a: native(task, w, a, 0) for a in task.actions} for w in features}
    fits, trend = _fit(features, evidence, macro, task.actions, settings)
    assert all(tuple(m) == ("margin", "J", "delta_J", "effect") for m in fits.values())
    assert all(tuple(m) == tuple(fits[a]) for a, m in trend.items())
    assert len(evidence.rows[0, "pause"][SEARCH[0]][0].facility_margins) == 14
    zero_trend = _fit_surface(task.actions, features, evidence.rows, settings.length_scale, settings.margin_floor)
    model = fits["pause"]["margin"]
    assert model.amplitude == pytest.approx(.35 * sqrt(2/3))
    assert fits["pause"]["J"].amplitude == pytest.approx(sqrt(125 * 2/3))
    assert model.predict(features[3], trend_input=3).sd < zero_trend["pause"][0].predict(features[3]).sd
    panel = _panel(task, features, evidence, fits, {}, settings.beta)
    m = model.predict(features[3], trend_input=3)
    assert panel[3]["pause"].margin_upper == m.mean + settings.beta*m.sd


def test_residual_amplitude_counts_distinct_worlds_not_repeats():
    scene = SyntheticAdapter()
    task = make_task(scene, budget=32)
    features = {w.world_id: (w.world_id / 3.,) for w in task.pool}
    settings = PhysResActive()

    def native(t, w, a, s):
        return BranchOutcome(-.8, 200., a != "u0")

    macro = {w: {a: native(task, w, a, 0) for a in task.actions} for w in features}
    backend, _ = online_backend(task, native)
    evidence = _Measurements(PricedQueryLedger(task, backend), OnlineSplit(SEARCH, (), 32, 0))
    a = "u0"
    evidence.buy(0, a, SEARCH[0], "test")
    fits, _ = _fit(features, evidence, macro, (a,), settings)
    assert fits[a]["margin"].predict(features[3], trend_input=3).sd > .3
    evidence.buy(0, a, SEARCH[1], "test")
    fits, affine = _fit(features, evidence, macro, (a,), settings)
    assert affine[a]["margin"]["measured_worlds"] == 1
    assert fits[a]["margin"].amplitude == pytest.approx(.35)
    for w in (1, 2, 3):
        evidence.buy(w, a, SEARCH[0], "test")
    fits, affine = _fit(features, evidence, macro, (a,), settings)
    assert affine[a]["margin"]["measured_worlds"] == 4
    assert fits[a]["margin"].amplitude == pytest.approx(.35 * sqrt(2/5))
    # Untrended channels use RMS of world means, not the physical margin scale.
    fits, _ = _fit(features, evidence, None, (a,), settings)
    assert fits[a]["margin"].amplitude == pytest.approx(.8 * sqrt(6/5))


def test_safe_held_world_can_still_refute_one_world_baseline_envelope():
    scene = SyntheticAdapter()
    scene.actions = ("u0", "a", "b", "c", "d", "e")
    scene.hurdles = dict.fromkeys(scene.actions, 0.)
    task = make_task(scene, budget=12)

    def prior(t, w, a, s):
        return BranchOutcome(2. if w == 0 else .3, 500., a != "u0")

    def outcomes(t, w, a, s):
        return BranchOutcome((-.3 if w == 0 else -.4) if a == "u0" else .5,
                             500., a != "u0")

    scene.macro = prior
    backend, _ = online_backend(task, outcomes)
    d = run_method(METHOD, task, scene, backend)
    assert d.diagnostics["affine_trends"]["u0"]["margin"]["measured_worlds"] == 1
    assert len(d.diagnostics["screen_safe_worlds"]["u0"]) == len(task.pool)
    assert any(c["world"] != 0 and c["passed"] for c in d.diagnostics["confirmation_checks"])
    assert d.action == "u0" and not d.certified_baseline


def test_search_design_ocba_veto_and_zero_trend_ablations():
    scene = SyntheticAdapter()
    task = make_task(scene, budget=32)

    def micro(t, w, a, s):
        r = favorable(t, w, a, s)
        return replace(r, margin=r.margin + .01*w)

    scene.macro = micro
    backend, full_calls = online_backend(task, micro)
    d = run_method(METHOD, task, scene, backend)
    g = d.diagnostics
    assert set(g["initial_worlds_by_action"].values()) == {(3,)}
    assert {"straddle", "ucb", "boundary_replication"} <= {r["phase"] for r in g["search_trace"]}
    assert set(g["early_vetoes"]) == {"reverse", "broadcast"}
    trace = g["search_trace"]
    repeat_index = next(i for i, r in enumerate(trace) if r["phase"] == "boundary_replication")
    for a in ("u0", "pause"):
        # Paired intervention evaluations also measure baseline in that world.
        assert len({r["world"] for r in trace[:repeat_index] if r["action"] == a or a == "u0"}) >= 2
    assert not any(n > 1 for n in Counter((r["world"], r["action"]) for r in trace
                                          if r["phase"] == "boundary_replication").values())
    assert all(sum(a == bad for _, a, _ in full_calls) == 1 for bad in g["early_vetoes"])
    assert any(x.source == "ledger" and x.key[1] == "u0"
               for x in _run_ledger(task, scene, micro).call_log)
    for flag in ("enable_physics_base", "enable_active_search", "enable_boundary_ocba", "enable_early_veto"):
        backend, calls = online_backend(task, micro)
        g = run_method(METHOD, task, scene, backend, **{flag: False}).diagnostics
        assert not g["flags"][flag]
        if flag == "enable_physics_base":
            assert g["trend"] == "zero" and g["affine_trends"]["pause"]["J"]["rho"] == 0
        if flag == "enable_active_search":
            assert set(g["initial_worlds_by_action"].values()) == {(task.centre.world_id,)}
            assert {r["world"] for r in g["search_trace"]} <= set(g["searchable_worlds"])
            assert len(g["searchable_worlds"]) < len(task.pool)
        if flag == "enable_boundary_ocba":
            assert "boundary_replication" not in {r["phase"] for r in g["search_trace"]}
        if flag == "enable_early_veto":
            assert not g["early_vetoes"] and max(Counter(a for _, a, _ in calls if a in ("reverse", "broadcast")).values()) > 1


def test_far_from_all_boundaries_spends_no_replicates_even_with_budget_left():
    scene = SyntheticAdapter()
    task = make_task(scene, count=2, budget=32)

    def native(t, w, a, s):
        return BranchOutcome(-.7, 500. if a == "u0" else 200., a != "u0")

    scene.macro = native
    backend, calls = online_backend(task, native)
    result = run_method(METHOD, task, scene, backend, enable_confirmation=False)
    assert result.queries_used == len(calls) == len(task.actions)*len(task.pool)
    assert not any(r["phase"].endswith("replication") for r in result.diagnostics["search_trace"])


def _run_ledger(task, adapter, micro):
    backend, _ = online_backend(task, micro)
    ledger = PricedQueryLedger(task, backend)
    PhysResActive()(task, adapter, ledger)
    return ledger


@pytest.mark.parametrize(("regime", "winner", "certified", "alert"), [
    ("0", "u0", True, False), ("I", "pause", False, False),
    ("II", "u0", False, False), ("III", "reverse", False, False),
    ("IV-a", "u0", False, True), ("IV-b", "u0", False, True),
])
def test_synthetic_exact_decision_and_confirmation_fallback(regime, winner, certified, alert):
    scene = SyntheticAdapter()
    task = make_task(scene, count=2, budget=32)

    def outcomes(t, w, a, s):
        if a == "u0":
            # For the conditional case the shared first world exercises a
            # measurable rescue, not extrapolated actuation after an early veto.
            margin = -.5 if regime == "0" else 2.2 if regime in ("II", "IV-b") and w == 0 else .8
            return BranchOutcome(margin, 500. + s, False)
        safe = ((regime in ("I", "III") and a == "pause") or (regime == "III" and a == "reverse")
                or (regime in ("II", "IV-b") and a == "pause" and w == 0))
        j = (100., 180.) if a == "pause" else (170., 100.)
        return BranchOutcome(-.6 if safe else .6, j[w] + s, True)

    scene.macro = outcomes
    if regime == "IV-b":
        scene.build_verification_rule = lambda *_: None
    backend, calls = online_backend(task, outcomes)
    d = run_method(METHOD, task, scene, backend)
    assert (d.regime_estimate, d.action, d.certified_baseline, d.alert) == (regime, winner, certified, alert)
    if regime == "III":
        assert d.diagnostics["worst_regret"]["reverse"] < d.diagnostics["worst_regret"]["pause"]
    assert (d.conditional_thresholds is not None) == (regime == "II")
    if regime == "II":
        assert d.conditional_thresholds["covered_world_ids"] == (0,)
    if regime in ("0", "II", "IV-a", "IV-b"):
        checks = [r for r in d.diagnostics["confirmation_checks"] if r["action"] == "u0"]
        assert {r["world"] for r in checks} == {0, 1}
        assert all(r["passed"] == certified for r in checks)
    assert any(s == SEARCH[-1] for _, _, s in calls)


def test_failed_confirmation_not_approved_and_a6_uses_only_predictive_screen():
    scene = SyntheticAdapter()
    task = make_task(scene, budget=12, count=2)

    def outcome(t, w, a, s):
        r = favorable(t, w, a, s)
        return replace(r, margin=.8) if s == SEARCH[-1] and a == "pause" else r

    backend, _ = online_backend(task, outcome)
    full = run_method(METHOD, task, scene, backend)
    assert full.action == "u0" and full.alert
    checks = full.diagnostics["confirmation_checks"]
    assert len(checks) == 4 and all(not c["passed"] for c in checks)
    backend, calls = online_backend(task, outcome)
    no_cert = run_method(METHOD, task, scene, backend, enable_confirmation=False)
    assert no_cert.action == "pause" and not no_cert.alert
    assert not no_cert.diagnostics["confirmation_checks"] and not no_cert.diagnostics["confirmation_seeds"]
    assert len(calls) == no_cert.queries_used <= 12


@pytest.mark.parametrize("settings", [
    {"enable_preprune": 1}, {"preprune_margin": 0}, {"beta": float("nan")}, {"k_cert": 1},
])
def test_invalid_settings_rejected_at_construction(settings):
    with pytest.raises(ValueError, match="Invalid PhysRes"):
        PhysResActive(**settings)
