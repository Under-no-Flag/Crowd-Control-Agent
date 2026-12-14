"""Zero-simulation Stage 2 checks."""
from dataclasses import replace
import json
from time import perf_counter

import numpy as np
import pytest

from crowd_control_agent.analysis import paper_b_v2_multi_order as multi
from crowd_control_agent.analysis.certificate_complexity import _witnesses, elimination, kernel_complexity
from crowd_control_agent.methods.assessment.paper_b_v2 import interfaces as api
from crowd_control_agent.methods.assessment.paper_b_v2.contracts import BranchOutcome
from crowd_control_agent.methods.assessment.paper_b_v2.physres_v3 import (
    CertificateCompletionAcquisition, PhysResActiveV3, METHOD_ID,
)
from crowd_control_agent.methods.assessment.paper_b_v2.query_ledger import PricedQueryLedger
from crowd_control_agent.methods.assessment.paper_b_v2.registry import builtin_method_registry, build_method
from crowd_control_agent.methods.assessment.paper_b_v2.rkhs_socp import (
    compress_cost, physical_cost, facility_alignment,
    Envelope, RkhsSocpUncertaintySet, signed_kernel, grouped, compress, physical,
)
from test_paper_b_v22 import Scene, task
from test_paper_b_v2_multi_order import (
    _SyntheticMultiAdapter, _build_synthetic_multi_order_bank, _synthetic_task_loader,
)


def model(scene, t, **kwargs):
    macro = {w.world_id: {a: scene.predict_macro(t, w, a) for a in t.actions} for w in t.pool}
    return RkhsSocpUncertaintySet(t, macro, **kwargs)


def test_kernel_and_groups():
    phi = np.array([[1., -1.], [-1., 1.], [0., 0.]])
    for signed in (True, False):
        K = signed_kernel(np.zeros((3, 2)), phi, list("abc"), signed)
        assert np.linalg.eigvalsh(K).min() > -1e-10
        assert np.all(K.diagonal() <= 1 + 1e-12)
        assert np.allclose(K.diagonal(), [1., 1., .65] if signed else [.65]*3)
        assert (K[0, 1] < 0) == signed
    x = np.arange(3.)[:, None]
    assert np.allclose(signed_kernel(x, phi, list("abc")),
                       signed_kernel(np.tile(x, (1, 5)), phi, list("abc")))
    raw = np.array([-1., 0., .5, 140.])
    assert np.allclose(physical(compress(raw)), raw)
    y = BranchOutcome(.7, 0, True, {"x::flow": -.3, "z::density": .1, "misc": .7})
    assert grouped(("x", "y::density"), y) == {"x": -.3, "y::density": .1, "other": .7}
    assert grouped((), BranchOutcome(-.2, 1, True)) == {"margin": -.2}


def test_metric_alignment_and_cost_scale():
    native = {"wenyuan::rolling_flow": -.4, "wenyuan::density_duration_s": .6,
              "wenyuan::occupancy_people": -.2, "main_slope_n::flow": .1,
              "alias::density": .2, "ambiguous::rolling_flow": .3}
    mapping = facility_alignment(("wenyuan::rolling_flow", "N::rolling_flow",
                                  "main_slope", "platform::density"), tuple(native))
    groups = mapping.maxima(native)
    assert groups == {"wenyuan::rolling_flow": -.4, "main_slope": .1,
                      "platform::density": .2, "other": .6}
    assert max(groups.values()) == max(native.values())
    values = np.array([-40., -2., -.5, 0., 1., 2., 30.])
    encoded = compress_cost(values)
    assert np.array_equal(encoded[1:-1], values[1:-1])
    assert (np.diff(encoded) > 0).all()
    assert np.allclose(physical_cost(encoded), values)
    u = model(Scene(), task())
    assert u.model("margin").B == 2 and u.model("delta").B == u.model("J").B == 2
    assert np.ptp(u.noise["J"]) > 0
    with pytest.raises(ValueError):
        model(Scene(), task(), cost_radius=-1)


def test_duality_and_linear():
    K = np.array([[1., .6, .3], [.6, 1., .5], [.3, .5, 1.]])
    e = Envelope(K, [0, 1], [.1, -.4], [.03, .1], 1.)
    for sign in (1, -1):
        dual, primal, theta = e.support(2, sign, audit=True)
        assert abs(dual-primal) < 1e-6
        assert np.linalg.norm(theta) <= 1+1e-7
        assert dual < sign*e.mean[2]+e.width[2]-1e-4
    assert not Envelope(K, [0, 0], [0, 1], [.1, .1], 10.).feasible
    assert Envelope(K, [0], [1.1], [.2], 1.).feasible


def test_post_jam_support_and_contradiction():
    kernel = np.array([[1., .6], [.6, 1.]])
    symmetric = Envelope(kernel, [0], [.35], [.05], 2.)
    jam = Envelope(kernel, [0], [.35], [.05], 2., upper_noise=[np.inf])
    assert jam.feasible and jam.A.shape == (1, 1)
    assert -jam.support(0, -1) == pytest.approx(.30)
    assert jam.support(0) == pytest.approx(2.)
    for j, other in ((0, None), (1, None), (0, 1), (1, 0)):
        for sign in (-1, 1):
            dual, primal, _ = jam.support(j, sign, other, audit=True)
            assert dual == pytest.approx(primal, abs=1e-6)
            assert dual >= symmetric.support(j, sign, other)-1e-8
            if other is None:
                assert dual <= sign*jam.mean[j]+jam.width[j]+1e-8
    u = model(Scene(), task()).hypothetical_update({(0, "a", 11): BranchOutcome(100., 1e9, True)})
    assert u.feasible and u.bounds(0, "a").safety[0] > 0
    assert u.model("margin").b[0] == pytest.approx(u.noise["margin"][1]-.35+u.prior["margin"][1])
    bad = u.hypothetical_update({(0, "a", 22): BranchOutcome(-1., 60, True)})
    assert not bad.feasible and "margin" in bad.violating_groups


def test_jammed_costs_do_not_enter_recovery():
    t = task()
    u = model(Scene(), t)
    macro = {w: {**row, "e": BranchOutcome(100., 1e9, True)} for w, row in u.macro.items()}
    v = RkhsSocpUncertaintySet(t, macro)
    assert v.arm_cost_scale["a"] == 65.5 and v.arm_delta_scale["a"] == 44.5
    jam = BranchOutcome(100., 1e9, True)
    safe = BranchOutcome(-.29, 60, True)
    v = v.hypothetical_update({(0, "a", 11): safe, (0, "e", 11): jam})
    v = v.hypothetical_update({(0, "u0", 11): BranchOutcome(100., 1e9, False)})
    assert v.feasible and list(v.model("J").idx) == [v.index[0, "a"]]
    assert not len(v.model("delta").idx)


def test_observed_rescue_and_safety_veto():
    t = task(32, seeds=(11, 22, 33))
    scene = Scene(base=.01, macro=-.6)
    def replay(h, w, a, s):
        return BranchOutcome(.01, 1, False) if a == "u0" else BranchOutcome(-.6, 2, True)
    # A small measured violation remains a rescue even if its band spans zero.
    u = model(scene, t)
    observed = {(w.world_id, a, 11): replay(None, w.world_id, a, 11)
                for w in t.pool for a in ("u0", "a")}
    u = u.hypothetical_update(observed)
    assert u.bounds(0, "u0", exact=False).safety[0] < 0
    assert 0 in u.counterexamples("u0")
    from crowd_control_agent.methods.assessment.paper_b_v2.physres_v3 import _design, _state
    obs = api.ObservationModel(("x", "y"))
    ledger = PricedQueryLedger(t, replay)
    for key in observed:
        ledger.query(*key)
    state = _state(u, obs, {frozenset(): 1.})
    plan, eligible, _, _ = _design(u, state, obs, (), ledger, (22, 33), False,
                                    dict.fromkeys(api.REASONS, 0))
    assert len(eligible["a"]) == 12 and plan.d1.action == "a"
    bad = model(Scene(prune=True), t, cost_radius=100).hypothetical_update(
        {(0, "a", 11): BranchOutcome(-.29, 60, True)})
    assert not bad.feasible and "conservation" in bad.violating_groups


def test_protocol_and_incompatibility():
    t = task()
    u = model(Scene(prune=True), t)
    assert isinstance(u, api.UncertaintySet)
    assert u.bounds(0, "a").safety[0] >= .3
    assert u.kernel_power("margin", 0, "a") > 0
    x = u.hypothetical_update({(0, "a", 11): BranchOutcome(.4, 1, True),
                               (0, "a", 22): BranchOutcome(-1., 1, True)})
    assert not x.feasible and "margin" in x.assumption_provenance["violating_groups"]
    assert u.feasible and not u.observations
    ledger = PricedQueryLedger(t, lambda *args: BranchOutcome(-1., 1, True))
    strategy = CertificateCompletionAcquisition(ledger)
    assert isinstance(strategy, api.AcquisitionStrategy)
    q = api.QueryBlock(((0, "u0", 11), (0, "a", 11)))
    assert q.cost(ledger) == 2
    ledger.query(*q.keys[0])
    assert q.cost(ledger) == 1
    ledger = PricedQueryLedger(t, lambda *args: BranchOutcome(-1., 1, True))
    r = PhysResActiveV3(radius=.01)(t, Scene(), ledger)
    assert r.diagnostics["model_incompatible"] and r.alert and not r.certified_baseline


def test_complexity():
    result = elimination([[1, 0, 1], [0, 1, 1]], [[1], [1]], [1, 1, 3])
    assert result["B_joint"] == 2 < result["B_single"] == 3
    assert result["equivalence"] and result["monotone_submodular"]
    K = np.array([[1., .8], [.8, 1.]])
    prior, truth, noise = np.full(2, -.4), np.full(2, -.5), np.full(2, .02)
    library, _ = _witnesses(K, prior, noise, truth, 1.)
    residual = library-prior
    assert np.all((residual*np.linalg.solve(K, residual.T).T).sum(axis=1) <= 1+1e-7)
    for i in range(2):
        assert np.any((abs(library[:, i]-truth[i]) <= noise[i]+1e-8) & (library[:, 1-i] > 0))
    assert [kernel_complexity(K, 1, g, 2) for g in (.2, .7, 1.)] == [4, 2, 0]


@pytest.mark.parametrize("n,limit", [(12, .2), (32, .6)])
def test_runtime_and_tail(n, limit):
    t, scene = task(32, n=n, seeds=(11, 22, 33)), Scene()
    ledger = PricedQueryLedger(t, lambda h, w, a, s: scene.predict_macro(t, t.pool[w], a))
    start = perf_counter()
    r = PhysResActiveV3()(t, scene, ledger)
    elapsed = perf_counter()-start
    d = r.diagnostics
    assert set(d["search_seeds"]).isdisjoint(d["confirmation_seeds"])
    assert all((w, "u0", 11) in {r.key for r in ledger.call_log} for w in d["tail_worlds"])
    assert d["search_queries"] >= 8 and r.queries_used <= 32
    assert elapsed < limit


def test_m5(tmp_path):
    assert METHOD_ID not in builtin_method_registry().method_ids
    assert isinstance(build_method(METHOD_ID), PhysResActiveV3)
    _build_synthetic_multi_order_bank(tmp_path)
    adapter = _SyntheticMultiAdapter()
    histories, _ = multi.load_multi_order_bank(tmp_path, adapter, task_loader=_synthetic_task_loader)
    h = histories[0]
    h = multi._history(h.task, h.bank, tuple(range(5)), h.outcomes+h.outcomes[:2], {})
    data = multi.run_multi_order_evaluation([h], adapter, budgets=(12,), enable_b5=False,
                                            include_v22=True, include_v3=True, protocol="m5")
    json.dumps(data, allow_nan=False)
    assert "Ours-v3" in multi.render_multi_order(data)
    for name, _, _ in multi.V3_SPECS:
        rows = data["method_results"][name+"@12"]["decisions"]
        assert len(rows) == 30
        for row in rows:
            assert row["audit"]["confirmation_independent"]
            assert not row["audit"]["eval_order_leaks"]

def test_tail_confirmation_and_conditional_observability():
    for scene in (Scene(base=-.5, macro=.6), Scene(macro=lambda i: .4 if i == 0 else -.29)):
        t = task(32, seeds=(11, 22, 33))
        ledger = PricedQueryLedger(t, lambda h, w, a, s: scene.predict_macro(t, t.pool[w], a))
        obs = api.ObservationModel(("x", "y"), {"x": .1, "y": .1})
        result = PhysResActiveV3(obs_model=obs)(t, scene, ledger)
        d = result.diagnostics
        plan = d["confirmation_plan"]
        assert d["confirmation_queries"] <= d["planned_confirmation_cost"]
        assert set([r.key for r in ledger.call_log if r.charged][d["search_queries"]:]) <= set(plan.union.keys)
        if scene.base < 0:
            assert result.certified_baseline
            assert set(d["tail_worlds"]) <= {check["world"] for check in d["confirmation_checks"]}
        else:
            assert result.regime_estimate == "II"
            g, p = plan.d1.trigger_sets(t.pool, obs)
            assert g <= p <= set(d["eligible_worlds"][plan.d1.action])
            assert len(g) >= t.tau_cond*len(t.pool)


def test_preregistered_disjoint_backup_after_failed_primary():
    t = task(32, seeds=(11, 22, 33))
    scene = Scene()
    def replay(h, w, a, s):
        return scene.predict_macro(t, t.pool[w], a)
    first = PhysResActiveV3()(t, scene, PricedQueryLedger(t, replay))
    plan = first.diagnostics["confirmation_plan"]
    assert plan.d1 and not plan.d1.rect and plan.d2 and plan.d2.rect
    excluded = {w for w, _, _ in plan.q1.keys}
    assert excluded.isdisjoint(plan.d2.trigger_sets(t.pool, api.ObservationModel(("x", "y")))[1])
    assert excluded.isdisjoint(w for w, _, _ in plan.q2.keys)
    def fail(h, w, a, s):
        if (w, a, s) in plan.q1.keys and a != "u0":
            return BranchOutcome(.1, 100, True)
        return replay(h, w, a, s)
    ledger = PricedQueryLedger(t, fail)
    result = PhysResActiveV3()(t, scene, ledger)
    assert result.diagnostics["confirmation_plan"] == plan
    assert result.regime_estimate == "II"
    assert result.conditional_thresholds["action"] == plan.d2.action
    assert {r.key for r in ledger.call_log if r.key[2] != 11} == set(plan.union.keys)
    assert result.queries_used <= t.budget


def test_small_budget_focus_and_regret_pair():
    t, scene = task(12, seeds=(11, 22, 33)), Scene()
    ledger = PricedQueryLedger(t, lambda h, w, a, s: scene.predict_macro(t, t.pool[w], a))
    r = PhysResActiveV3()(t, scene, ledger)
    search = [rec.key[1] for rec in ledger.call_log if rec.charged and rec.key[2] == 11]
    # Unsafe baselines yield no paid delta slabs. At radius 2 the arm's
    # own scale cannot prove a hurdle on the remaining worlds.
    assert not r.diagnostics["worst_regret"] and search.count("a") >= 2
    tight = PricedQueryLedger(t, lambda h, w, a, s: scene.predict_macro(t, t.pool[w], a))
    assert PhysResActiveV3(cost_radius=.75)(t, scene, tight).action == "a"
    assert set(search) == {"u0", "a"}

    # With eligibility settled, target the largest uncertainty between
    # the two cost contenders, even if another arm is more uncertain.
    u = model(scene, t)
    state = api.CertificateState({a: "U" for a in t.actions[1:]},
                                 {"u0": frozenset(u.macro)}, {}, frozenset())
    blocks = [(api.QueryBlock(((w, "u0", 11), (w, a, 11))), 2)
              for w in u.macro for a in t.actions[1:]]
    centre = np.array([u.prior[g] for g in ("margin", "delta", "J", "effect")])
    width = np.zeros_like(centre)
    width[2, u.index[3, "b"]] = 1.
    width[2, u.index[5, "e"]] = 2.
    selected = CertificateCompletionAcquisition._focus(u, state, blocks, blocks, "U", centre, width)
    assert len(selected) == 1 and selected[0][0].keys[-1][:2] in ((3, "a"), (3, "b"))


def test_joint_difference_and_small_budget():
    t = task(12, seeds=(11, 22, 33))
    scene = Scene()
    u = model(scene, t)
    obs = {(0, a, 11): u.macro[0][a] for a in t.actions}
    u = u.hypothetical_update(obs)
    assert u.feasible
    assert u.kernel_power("margin", 0, "a") < 1e-6
    for a, b in (("a", "b"), ("b", "a"), ("a", "u0")):
        assert u.paired_cost_diff_upper(0, a, b) >= obs[0, a, 11].J-obs[0, b, 11].J-1e-6
    for mode in ("breadth", "depth"):
        ledger = PricedQueryLedger(t, lambda h, w, a, s: scene.predict_macro(t, t.pool[w], a))
        r = PhysResActiveV3(confirmation_mode=mode)(t, scene, ledger)
        assert r.diagnostics["search_budget"] >= 8
        assert set(r.diagnostics["tail_worlds"]) <= {rec.key[0] for rec in ledger.call_log[:2]}


def test_singleton_power_and_multiple_groups():
    assert kernel_complexity(np.ones((1, 1)), 1, .1) == 1
    K = np.array([[[1., .9], [.9, 1.]], np.eye(2)])
    assert kernel_complexity(K, 1, .5, price=2) == 4
    assert elimination([[0, 0]], [[1, 0]], [2, 2])["B_joint"] is None

@pytest.mark.parametrize("case,stop", [("0", "baseline"), ("I", "universal"),
                                       ("IV-a", "overload"), ("tie", None)])
def test_completion_stops_only_when_resolved(case, stop):
    class PublicScene(Scene):
        def predict_macro(self, t, world, action):
            if action == "u0":
                if case == "IV-a":
                    return BranchOutcome(.4, 110, False, conservation_margin_lower_bound=.2)
                return BranchOutcome(-.6, 110, False)
            if case == "IV-a":
                return BranchOutcome(.4, 140, True, conservation_margin_lower_bound=.2)
            saves = (case == "I" and action == "a") or (case == "tie" and action in ("a", "b"))
            return BranchOutcome(-.6, 60 if saves else 170, True)

    t, scene = task(32, seeds=(11, 22, 33)), PublicScene()
    ledger = PricedQueryLedger(t, lambda h, w, a, s: scene.predict_macro(t, t.pool[w], a))
    result = PhysResActiveV3()(t, scene, ledger)
    d = result.diagnostics
    assert d["completion_stop"] == stop
    if stop:
        assert d["search_queries"] <= d["search_budget"] // 2
    else:
        assert d["search_queries"] == d["search_budget"]
        assert all(d["worst_regret"][a] > 0 for a in ("a", "b"))
    paid = [r.key[2] for r in ledger.call_log if r.charged]
    assert all(s == 11 for s in paid[:d["search_queries"]])
    assert all(s in (22, 33) for s in paid[d["search_queries"]:])
    if case == "IV-a":
        assert result.regime_estimate == "IV-a"
        assert result.alert and not d["model_incompatible"] and not d["confirmation_queries"]
    elif case == "0":
        assert result.certified_baseline and d["confirmation_queries"]
    else:
        assert result.action in (("a", "b") if case == "tie" else ("a",)) and d["confirmation_queries"]


def test_cost_contradictions_are_local_and_safety_is_strict():
    u = model(Scene(base=-.5), task())
    paid = {(0, a, s): u.macro[0][a] for a in ("u0", "a", "b") for s in (11, 22)}
    paid[0, "a", 22] = replace(paid[0, "a", 22], J=100000.)
    v = u.hypothetical_update(paid)
    assert v.feasible and not v.violating_groups
    assert {"J:a", "delta:a"} <= set(v.assumption_provenance["cost_violating_channels"])
    assert v.bounds(0, "a").cost == (0., np.inf)
    assert v.bounds(0, "a").delta == (-np.inf, np.inf)
    assert v.paired_cost_diff_upper(0, "a", "u0") == np.inf
    assert v.bounds(0, "b").delta[1] < -2
    paid[0, "a", 22] = BranchOutcome(.5, 60, True)
    bad = u.hypothetical_update(paid)
    assert not bad.feasible and "margin" in bad.violating_groups


def test_extra_expensive_action_cannot_change_paired_hurdle():
    class Extended(Scene):
        def predict_macro(self, t, w, a):
            if a == "dummy":
                return BranchOutcome(-.5, 100110, True)
            return super().predict_macro(t, w, a)

    t = task()
    extra = replace(t, actions=t.actions+("dummy",), hurdles={**t.hurdles, "dummy": 10000})
    def paid(t):
        u = model(Extended(base=-.5), t)
        return u.hypothetical_update({(0, a, 11): row for a, row in u.macro[0].items()})
    u, v = paid(t), paid(extra)
    assert u.arm_delta_scale["a"] == v.arm_delta_scale["a"] == 44.5
    assert v.arm_delta_scale["dummy"] == 100000
    for w in u.macro:
        assert v.bounds(w, "a").delta == pytest.approx(u.bounds(w, "a").delta)
    assert v.bounds(0, "a").delta[1] < -t.hurdles["a"]


def test_direct_difference_needs_shared_safe_seed():
    u = model(Scene(base=-.5), task())
    a, b = u.macro[0]["a"], u.macro[0]["b"]
    v = u.hypothetical_update({(0, "a", 11): a, (0, "b", 22): b})
    indirect = v.paired_cost_diff_upper(0, "a", "b")
    assert v.hypothetical_update({(0, "b", 11): BranchOutcome(.2, 10000, True)}).paired_cost_diff_upper(
        0, "a", "b") == pytest.approx(indirect)
    paired = v.hypothetical_update({(0, "b", 11): b})
    assert a.J-b.J <= paired.paired_cost_diff_upper(0, "a", "b") < indirect
    assert paired.paired_cost_diff_upper(0, "b", "a") >= b.J-a.J
    for w, row in u.macro.items():
        assert paired.paired_cost_diff_upper(w, "a", "b") >= row["a"].J-row["b"].J-1e-8

def test_resolved_reversal_chooses_minimax_over_mean():
    class Reversal(Scene):
        def predict_macro(self, t, w, a):
            # Mean costs are 65 versus 70, worst regrets are 20 versus 10.
            costs = {"u0": 120, "a": 60 if w.world_id else 90, "b": 70}
            return BranchOutcome(-.7, costs[a], a != "u0")

    t = replace(task(32, n=6, seeds=(11, 22, 33)), actions=("u0", "a", "b"),
                hurdles={"u0": 0, "a": 2, "b": 2})
    scene = Reversal()
    ledger = PricedQueryLedger(t, lambda h, w, a, s: scene.predict_macro(t, t.pool[w], a))
    result = PhysResActiveV3()(t, scene, ledger)
    d = result.diagnostics
    assert result.action == "b" and result.regime_estimate == "III"
    assert d["completion_stop"] == "universal" and d["search_queries"] < d["search_budget"]
    assert 10 <= d["worst_regret"]["b"] < 20 <= d["worst_regret"]["a"]
    paid = {r.key for r in ledger.call_log if r.charged}
    assert {(0, a, 11) for a in t.actions} <= paid
