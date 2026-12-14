"""Finite-pool acceptance checks. No native runner or live bank required."""
from dataclasses import FrozenInstanceError, replace
from itertools import combinations_with_replacement, product
import json
from random import Random

import pytest

from crowd_control_agent.analysis import paper_b_v2_multi_order as multi
from crowd_control_agent.methods.assessment.paper_b_v2 import interfaces as api
from crowd_control_agent.methods.assessment.paper_b_v2.contracts import (
    BenchmarkTask, BranchOutcome, ObservationPacket, WorldState,
)
from crowd_control_agent.methods.assessment.paper_b_v2.decision import decision
from crowd_control_agent.methods.assessment.paper_b_v2.physres_v22 import (
    METHOD_ID, CriticalAcquisition, PhysResActiveV22, REASONS, ResidualSK, interval_regret,
)
from crowd_control_agent.methods.assessment.paper_b_v2.query_ledger import PricedQueryLedger
from crowd_control_agent.methods.assessment.paper_b_v2.registry import build_method, builtin_method_registry
from test_paper_b_v2_multi_order import (
    _SyntheticMultiAdapter, _build_synthetic_multi_order_bank, _synthetic_task_loader,
)


def pool(points):
    return tuple(WorldState(i, dict(x=x, y=y), (x, y), i) for i, (x, y) in enumerate(points))


def test_disconnected_tie_breaks_and_no_hidden_sensors():
    worlds = pool([(0, 0), (1, 0), (2, 0), (3, 0), (5, 0)])
    ids = {0, 1, 3, 4}
    solve = api.solve_observable_rectangle
    assert solve(worlds, ids, ("x", "y"), .4) == {"x": (3, 5)}
    assert solve(worlds, ids, ("x", "y"), .4, margins={0: 4, 1: 2, 3: 1, 4: 3}) == {"x": (0, 1)}
    assert solve(worlds, ids, ("y",), .4) is None
    assert solve(worlds, ids, ("x",), .41) is None


def test_partial_two_dimensional_search_and_sensor_overlap():
    worlds = pool([(0, 0), (0, 1), (0, 2), (1, 0), (1, 1), (1, 2), (2, 0), (2, 1), (2, 2)])
    model = api.ObservationModel(("x", "y"), {"x": .2, "y": .3})
    ids = {0, 1, 3, 4, 8}
    rect = api.solve_observable_rectangle(worlds, ids, ("x", "y"), .4, model)
    assert len(rect) == 2
    policy = api.ObservablePolicy("u1", rect)
    g, p = policy.trigger_sets(worlds, model)
    assert g == p == {0, 1, 3, 4}
    assert {w.world_id for w in worlds if policy.decide(w) == "u1"} == g
    with pytest.raises(TypeError):
        policy.rect["x"] = (0, 1)
    overlap = api.ObservationModel(("x", "y"), {"x": .5, "y": .5})
    assert api.solve_observable_rectangle(worlds, ids, ("x", "y"), .4, overlap) is None
    with pytest.raises(ValueError):
        api.ObservationModel(("x",), {"x": -.1})


def test_exact_against_exhaustive_sensor_boxes_and_t4():
    rng = Random(9)
    for _ in range(12):
        worlds = pool([(rng.randrange(4), rng.randrange(4)) for _ in range(7)])
        ids = {i for i in range(7) if rng.random() < .7}
        obs = api.ObservationModel(("x", "y"), {"x": .5}, {0: {"x": (-2, 4)}})
        rect = api.solve_observable_rectangle(worlds, ids, ("x", "y"), .14, obs)
        best = 0
        for names in (("x",), ("y",), ("x", "y")):
            axes = [combinations_with_replacement(sorted({v for w in worlds for v in obs.interval(w, k)}), 2)
                    for k in names]
            for bounds in product(*axes):
                box = dict(zip(names, bounds))
                if obs.possible_triggers(worlds, box) <= ids:
                    best = max(best, len(obs.guaranteed_triggers(worlds, box)))
        if best:
            assert obs.guaranteed_triggers(worlds, rect) <= obs.possible_triggers(worlds, rect) <= ids
            assert len(obs.guaranteed_triggers(worlds, rect)) == best
        else:
            assert rect is None


class Scene:
    verifiable_features = ("x", "y")

    def __init__(self, macro=-.29, base=.4, prune=False):
        self.macro, self.base, self.prune = macro, base, prune

    def predict_macro(self, task, world, action):
        if action == "u0":
            return BranchOutcome(self.base, 110, False)
        m = self.macro(world.world_id) if callable(self.macro) else self.macro
        cost = 60+world.world_id if action == "a" else 73-world.world_id if action == "b" else 98
        return BranchOutcome(m, cost, True, conservation_margin_lower_bound=.3 if self.prune else None)


def task(budget=12, n=12, seeds=(11, 22)):
    actions = ("u0", "a", "b", "c", "d", "e")
    obs = ObservationPacket(10, (), ("x", "y"), {"x": (0, 32), "y": (0, 32)})
    return BenchmarkTask("scene", "h", actions, {a: 0 if a == "u0" else 2 for a in actions},
                         2, .25, obs, pool([(i, i % 3) for i in range(n)]), seeds, (99,), budget)


def run(t, scene, native=None, **settings):
    calls = []

    def replay(h, w, a, s):
        assert s != 99
        calls.append((w, a, s))
        pred = scene.predict_macro(t, t.pool[w], a)
        return native(w, a, s, pred) if native else pred

    ledger = PricedQueryLedger(t, replay)
    r = PhysResActiveV22(**settings)(t, scene, ledger)
    assert r.queries_used == len(set(calls)) == len(calls) <= t.budget
    d = r.diagnostics
    assert set(d["search_seeds"]).isdisjoint(d["confirmation_seeds"])
    assert all(s in d["search_seeds"] for _, _, s in calls[:d["search_queries"]])
    assert all(s in d["confirmation_seeds"] for _, _, s in calls[d["search_queries"]:])
    assert set(d["rejection_counts"]) == set(REASONS)
    return r, calls


def test_contracts_hypothetical_update_and_deduplicated_price():
    t = task()
    ledger = PricedQueryLedger(t, lambda *_: BranchOutcome(.1, 100, False))
    assert isinstance(ledger, api.PricedLedger)
    shared = (0, "u0", 11)
    q1 = api.QueryBlock((shared, (0, "a", 11)))
    q2 = api.QueryBlock((shared, (0, "b", 11)))
    plan = api.ConfirmationPlan(api.ObservablePolicy("a"), api.ObservablePolicy("b", {"x": (0, 1)}), q1, q2)
    assert plan.cost(ledger) == 3
    ledger.query(*shared)
    assert plan.cost(ledger) == 2 and q2.cost(ledger) == 1
    with pytest.raises(FrozenInstanceError):
        plan.d2 = None
    assert api.FacilityEvidence({"a": "main", "b": "main"}).maxima(
        {"a": -.2, "b": .1, "c": .4}) == {"main": .1, "other": .4}
    state = api.CertificateState({"a": "U"}, {"a": set()}, {"a": 1.}, set())
    with pytest.raises(TypeError):
        state.status["a"] = "D"
    assert isinstance(CriticalAcquisition(t, {}, {}, ledger), api.AcquisitionStrategy)
    model = ResidualSK({0: (0.,)}, {0: {a: Scene().predict_macro(t, t.pool[0], a)
                                       for a in t.actions}}, {}, PhysResActiveV22())
    assert isinstance(model, api.UncertaintySet) and model.feasible
    assert model.bounds(0, "a").effect[0] > 0 and model.bounds(0, "u0").effect[1] < 0
    updated = model.hypothetical_update({shared: ledger.query(*shared), (0, "a", 11): BranchOutcome(.2, 99, True)})
    assert updated.counterexamples("a") == {0} and not model.counterexamples("a")
    assert isinstance(build_method(METHOD_ID), PhysResActiveV22)
    assert METHOD_ID in builtin_method_registry(include_v22=True).method_ids


@pytest.mark.parametrize("budget", [12, 16, 24, 32])
def test_budget_and_universal_iii(budget):
    def native(w, a, s, pred):
        return pred if a == "u0" else replace(pred, margin=-.133)
    r, _ = run(task(budget), Scene(), native)
    d = r.diagnostics
    assert (d["search_budget"], d["confirmation_budget"]) == (budget-4, 4)
    assert any(x["phase"] == "decision_boundary" for x in d["search_trace"])
    if budget == 12:
        assert d["search_queries"] == 8
    assert r.action in ("a", "b") and r.regime_estimate == "III" and r.conditional_thresholds is None
    assert d["confirmation_queries"] == 4


def test_baseline_only_and_no_redundant_confirmation():
    r, _ = run(task(), Scene(base=-.6, prune=True))
    d = r.diagnostics
    assert d["confirmation_budget"] == d["confirmation_queries"] == 2 and r.certified_baseline
    assert len({c["world"] for c in d["confirmation_checks"]}) == 2
    r, _ = run(task(), Scene(prune=True))
    assert r.alert and not r.diagnostics["confirmation_queries"]


@pytest.mark.parametrize("p,y,accepted", [(.12, -.22, False), (-.29, -.133, True), (-.5, .01, False),
                                         (.1, .01, False), (-.6, -.01, False)])
def test_conflict_and_floor(p, y, accepted):
    r, _ = run(task(), Scene(p), lambda w, a, s, pred: pred if a == "u0" else
               replace(pred, margin=y if s == 22 else -.23))
    assert (r.action != "u0") == accepted
    assert all(c["positive_macro_conflict"] == (p > 0 and y <= 0) for c in r.diagnostics["confirmation_checks"])
    assert all(c["observed_violation"] == (y > 0) for c in r.diagnostics["confirmation_checks"])
    m = PhysResActiveV22()
    assert m.disturbance(-.9) == m.delta_min < m.disturbance(.1)


def test_escalation_and_ablations():
    def native(w, a, s, pred):
        return pred if a == "u0" else replace(pred, margin=-.3)
    r, _ = run(task(16, seeds=(11, 22, 33)), Scene(.1), native, confirmation_reps=2)
    assert r.action != "u0" and r.diagnostics["confirmation_queries"] == 8
    assert all(c["seeds"] == (22, 33) for c in r.diagnostics["confirmation_checks"])
    r, _ = run(task(), Scene(.1), native, enable_sign_conflict_guard=False)
    assert r.action != "u0"
    for label, _, flags in multi.V22_SPECS:
        m = PhysResActiveV22(**flags)
        assert (m.disturbance(.15) > m.delta_min) == (label.endswith("util") or label == "Ours-v2.2")


def test_frozen_fallback_success_failure_and_cost():
    scene = Scene(lambda w: -.25 if w < 10 else -.16)
    def experiment(fail_backup):
        def native(w, a, s, pred):
            if s == 22 and a != "u0" and (w >= 10 or fail_backup):
                return replace(pred, margin=.1)
            return pred
        return run(task(16), scene, native)
    success, calls = experiment(False)
    failure, _ = experiment(True)
    plan = success.diagnostics["confirmation_plan"]
    assert plan == failure.diagnostics["confirmation_plan"]
    assert plan.d2 and success.regime_estimate == "II" and success.action == "u0"
    assert failure.alert and failure.conditional_thresholds is None
    assert set(calls[-8:]) == set(plan.union.keys)
    assert success.diagnostics["confirmation_queries"] == failure.diagnostics["confirmation_queries"] == 8
    assert {w for w, _, _ in plan.q1.keys}.isdisjoint(success.conditional_thresholds["possible_world_ids"])
    assert {w for w, _, _ in plan.q2.keys} <= set(success.conditional_thresholds["covered_world_ids"])


@pytest.mark.parametrize("budget,limit", [(12, 1), (16, 1), (24, 2), (32, 2)])
def test_conditional_rescue_after_extreme_failure(budget, limit):
    def native(w, a, s, pred):
        return replace(pred, margin=12.) if w == 0 and a != "u0" else pred
    r, _ = run(task(budget), Scene(), native)
    d = r.diagnostics
    assert set(d["action_states"].values()) == {"C"}
    assert all(ids == (0,) for a, ids in d["failure_witnesses"].items() if a != "u0")
    assert sum(x["phase"] == "conditional_rescue" for x in d["search_trace"]) == limit


def test_regret_does_not_subtract_competitor_upper():
    def cell(cost):
        return api.Bounds((-.2, -.1), cost, (-120, 120), (1, 1))
    panel = {0: {"a": cell((90, 100)), "b": cell((0, 110))}}
    assert interval_regret(panel, ("a", "b")) == {"a": 100, "b": 20}
    assert interval_regret(panel, ("a",), {(0, "a", "b"): 7}) == {"a": 7}


@pytest.fixture
def synthetic(tmp_path):
    root = tmp_path / "sealed"
    _build_synthetic_multi_order_bank(root)
    adapter = _SyntheticMultiAdapter()
    adapter.verifiable_features = ("queue",)
    histories, manifest = multi.load_multi_order_bank(root, adapter, task_loader=_synthetic_task_loader)
    return histories, adapter, manifest


def test_held_execution_metrics_and_denominators(synthetic):
    histories, adapter, _ = synthetic
    h = histories[1]
    # Remove the second universally safe option to create an actual II panel.
    orders = tuple({w: {**arms, "u2": arms["u0"]} for w, arms in order.items()} for order in h.outcomes)
    h = multi._history(h.task, h.bank, h.native_seeds, orders, {})
    assert h.per_order_classifications[1]["regime"] == "II"
    rule = decision("test", regime="II", thresholds={
        "action": "u1a", "thresholds": {"queue": {"lower": 15, "upper": 80}},
        "covered_world_ids": [3],  # intentionally stale, must never determine execution
    })
    evaluator = multi.ExecutedPolicyEvaluator(adapter)
    assert isinstance(evaluator, api.ExecutedPolicyEvaluator)
    original = multi._evaluate_fold_decision(h, 1, "fold", rule)
    row = evaluator.evaluate(h, 1, "fold", rule)
    assert {k: row[k] for k in original} == original
    s = evaluator.summarize([row])
    assert s["ii_rule_recall"] == s["conditional_eligibility_precision"] == 1
    assert s["held_order_trigger_coverage"] == s["emitted_trigger_coverage"] == .75
    assert s["policy_svr"] == .25 and s["policy_net_saving"] == 30
    assert s["conditional_aiar"] == s["policy_aiar"] == 0
    assert s["observable_coverage_gap"] == s["realized_rule_gap"] == 0
    assert s["false_conditional_downgrade"] is None
    assert evaluator.summarize([evaluator.evaluate(h, 0, "i", rule)])["false_conditional_downgrade"] == 1

    noisy = multi.ExecutedPolicyEvaluator(adapter, api.ObservationModel(("queue",), {"queue": 10}))
    s = noisy.summarize([noisy.evaluate(h, 1, "fold", rule)])
    assert s["held_order_trigger_coverage"] == .5
    assert s["possible"]["held_order_trigger_coverage"] == 1
    assert s["possible"]["conditional_eligibility_precision"] == .75
    assert s["possible"]["conditional_aiar"] == .25
    assert s["observable_coverage_gap"] == .25 and s["realized_rule_gap"] == 0
    none = evaluator.evaluate(h, 1, "no-rule", decision("test"))
    s = evaluator.summarize([none])
    assert s["conditional_aiar"] is s["conditional_eligibility_precision"] is None
    assert s["realized_rule_gap"] == .75 and s["ii_rule_recall"] == 0
    immediate = evaluator.evaluate(h, 1, "immediate", decision("test", action="u1a"))
    assert evaluator.summarize([immediate])["policy_aiar"] == .25
    with pytest.raises(ValueError):
        evaluator.summarize([row, dict(row, track="B")])


def test_synthetic_full_replay(synthetic):
    histories, adapter, manifest = synthetic
    data = multi.run_multi_order_evaluation(histories, adapter, manifest=manifest, budgets=(12,),
                                            include_v22=True, enable_b5=False)
    assert data["native_simulations_launched"] == 0
    methods = data["method_results"]
    assert set(methods) == {"Oracle", "u0", *(f"{m}@12" for m in ("B3", "B4", "B6", "B7", "Ours")),
                            *(f"{m}@12" for m, _, _ in multi.V22_SPECS)}
    assert all(e["rejection_instrumented"] for k, e in methods.items() if "@" in k)
    for m, _, _ in multi.V22_SPECS:
        entry = methods[f"{m}@12"]
        assert entry["conditional_policy"]["histories"] == 3 and entry["conditional_policy"]["folds"] == 18
        assert set(entry["rejection_counts"]) == set(REASONS)
        assert all(r["audit"]["confirmation_independent"] and not r["audit"]["eval_order_leaks"]
                   for r in entry["decisions"])
        assert all(sum(row[f"{m}@12"].values()) == 6 for row in data["per_history_stability"].values())
    assert "Ours-v2.2@12" in multi.render_multi_order(data)
    json.dumps(data, allow_nan=False)


def test_no_second_rescue_after_negative_pair():
    r, _ = run(task(32), Scene(), lambda w, a, s, pred: replace(pred, margin=.3))
    assert sum(x["phase"] == "conditional_rescue" for x in r.diagnostics["search_trace"]) == 1
    assert r.alert and not r.certified_baseline


def test_negative_macro_threshold_reversal_in_confirmation():
    def reverse(w, a, s, pred):
        return replace(pred, margin=.001) if s == 22 and a == "u0" else pred
    r, calls = run(task(), Scene(base=-.55, prune=True), reverse)
    assert r.alert and r.regime_estimate == "IV-b" and not r.certified_baseline
    assert all(c["observed_violation"] for c in r.diagnostics["confirmation_checks"])
    assert len({w for w, a, s in calls if s == 22}) == 2


def test_unobservable_failure_prunes_and_no_online_seed_cannot_certify():
    t = replace(task(), pool=pool([(1, 1)]*12))
    r, _ = run(t, Scene(), lambda w, a, s, pred: replace(pred, margin=.1))
    assert all(s == "D" for s in r.diagnostics["action_states"].values())
    r, calls = run(task(seeds=(11,)), Scene())
    assert all(s == 11 for w, a, s in calls)
    assert r.action == "u0" and not r.certified_baseline and r.conditional_thresholds is None


def test_fallback_never_authorized_by_positive_conflict_alone():
    scene = Scene(lambda w: .1 if w >= 10 else -.35)
    def native(w, a, s, pred):
        if a == "u0":
            return pred
        return replace(pred, margin=.2 if s == 22 and w < 10 else -.22)
    r, _ = run(task(16), scene, native)
    checks = r.diagnostics["confirmation_checks"]
    assert any(c["role"] == "primary" and c["positive_macro_conflict"] for c in checks)
    assert any(c["role"] == "fallback" and c["observed_violation"] for c in checks)
    assert r.alert and r.conditional_thresholds is None


def test_odd_remaining_budget_preserves_both_blocks():
    # Five non-pruned arms cost five. The next acquisition costs two, leaving nine.
    class FiveArms(Scene):
        def predict_macro(self, task, world, action):
            p = super().predict_macro(task, world, action)
            return replace(p, conservation_margin_lower_bound=.1) if action == "e" else p

    def native(w, a, s, pred):
        if a != "u0" and a != "a":
            return replace(pred, margin=.5)
        return pred
    r, _ = run(task(16), FiveArms(), native)
    assert r.diagnostics["search_queries"] == 7
    assert r.diagnostics["confirmation_reserve_extra"] == 4
    assert r.diagnostics["planned_confirmation_cost"] == 8
    assert r.diagnostics["confirmation_queries"] == 4  # successful primary, backup stays unpurchased


def test_small_budget_never_registers_unaffordable_confirmation():
    for b in range(7):
        r, _ = run(task(b), Scene())
        d = r.diagnostics
        assert d["planned_confirmation_cost"] <= b-d["search_queries"]
        if b < 6:
            assert not r.certified_baseline and r.action == "u0"
        else:
            assert d["confirmation_queries"] == 4
