"""Offline Phase 2 regressions, using small complete panels without native launches."""

from collections import Counter
from copy import copy
from dataclasses import replace
import json

import numpy as np
import pytest

from crowd_control_agent.analysis import paper_b_phase2_audit as audit
from crowd_control_agent.analysis import paper_b_v2_multi_order as multi
from crowd_control_agent.evaluation.lkf_replay import Episodes
from crowd_control_agent.methods.assessment.paper_b_v2.adapters import FuzimiaoSceneAdapter, builtin_registry
from crowd_control_agent.methods.assessment.paper_b_v2.adapters.fuzimiao import TRACK_A
from crowd_control_agent.methods.assessment.paper_b_v2.contracts import (
    BenchmarkTask, BranchOutcome, ObservationPacket, WorldState,
)
from crowd_control_agent.methods.assessment.paper_b_v2.interfaces import Bounds, ObservationModel, QueryBlock
from crowd_control_agent.methods.assessment.paper_b_v2.physres_v3 import (
    CertificateCompletionAcquisition, PhysResActiveV3, _classify_resolution, _design, _state,
)
from crowd_control_agent.methods.assessment.paper_b_v2.query_ledger import PricedQueryLedger
from crowd_control_agent.methods.assessment.paper_b_v2.rkhs_socp import Envelope, RkhsSocpUncertaintySet
from crowd_control_agent.methods.assessment.paper_b_v2.sampling import crn_keys
from crowd_control_agent.provenance import read, write
from test_paper_b_v22 import Scene, task
from test_paper_b_v3 import model


@pytest.mark.parametrize("settings", [
    dict(nugget=-.01), dict(nugget=.25), dict(nugget=float("nan")), dict(inflate_alpha=.99),
    dict(inflate_alpha=float("inf")), dict(radius_cap=1.99), dict(radius_cap=float("inf")),
])
def test_relaxation_validation(settings):
    with pytest.raises(ValueError):
        model(Scene(), task(), **settings)
    with pytest.raises(ValueError):
        PhysResActiveV3(**settings)


def test_saturation_nugget_and_safety_only():
    class Jam(Scene):
        def predict_macro(self, t, w, a):
            return BranchOutcome(500., 99., a != "u0", {"gate": 500.})

    t = task()
    legacy = model(Jam(), t)
    u = model(Jam(), t, hierarchical_relaxation=True, nugget=.1)
    assert legacy.prior["margin"].min() > .35
    assert np.all(u.prior["gate"] == .35) and np.all(u.prior["margin"] == .35)
    assert np.all(u.prior["other"] == -.5)
    np.testing.assert_allclose(u.noise["other"], .05+.0075*(u.arms != "u0"))
    for g in ("margin", "gate", "other"):
        np.testing.assert_allclose(u.kernels[g], .9*legacy.kernels[g] + .1*np.eye(len(u.cells)))
    for g in ("effect", "J", "delta"):
        np.testing.assert_array_equal(u.kernels[g], legacy.kernels[g])
    paid = u.hypothetical_update({(0, "a", 11): Jam().predict_macro(t, t.pool[0], "a")})
    assert paid.samples["gate"][0][1] == 0 and paid.safety_model("gate", "a")[1] == 0


def test_tiers_contradiction_conservation_and_active_radius():
    t = task()
    u = model(Scene(), t, hierarchical_relaxation=True, radius=.3, radius_cap=.4, nugget=.05)
    assert u.safety_model("margin", "a") == (u.model("margin"), 0, .3)
    paid = {(0, "a", 11): BranchOutcome(-.99, 60, True)}
    v = u.hypothetical_update(paid)
    assert not v.model("margin").feasible and v.feasible
    e, tier, r = v.safety_model("margin", "a")
    assert tier == 2 and e.feasible and r == pytest.approx(1.15*np.linalg.norm(v.model("margin", "a").theta))
    assert v.safety_model("margin", "b") == (v.model("margin", "b"), 1, .3)
    means, widths = v.safety_linear_arrays("margin")
    for arm in t.actions:
        j = v.index[0, arm]
        active = v.safety_model("margin", arm)[0]
        assert means[j] == active.mean[j] and widths[j] == active.width[j]
        assert v.interval("margin", j)[1] == pytest.approx(
            v.prior["margin"][j] + active.support(j) + v.noise["margin"][j])
    assert v.assumption_provenance["relaxation_tiers"]["margin"]["a"] == 2
    assert v.relaxation_summary(("u0", "b"))[1] == .3
    state = _state(v, ObservationModel(("x",)), {frozenset(): 1.})
    assert _classify_resolution(v, state, None, [], resolved=False)[0] == "budget_exhausted"
    only_a = replace(state, status={a: "U" if a == "a" else "D" for a in state.status})
    assert _classify_resolution(v, only_a, None, [], resolved=False)[0] == "model_incompatible"
    removed = replace(state, status={**state.status, "a": "D"})
    assert _classify_resolution(v, removed, None, [], resolved=False)[0] == "budget_exhausted"
    assert _classify_resolution(v, state, None, [], resolved=True)[0] == "resolved"
    bad = v.hypothetical_update({(0, "a", 22): BranchOutcome(.4, 60, True)})
    assert bad.safety_model("margin", "a")[0].theta is None and "margin" in bad.violating_groups
    assert not bad.feasible and v.feasible and u.feasible
    floor = model(Scene(prune=True), t, hierarchical_relaxation=True).hypothetical_update(paid)
    assert not floor.feasible and "conservation" in floor.violating_groups


def test_resolution_uses_surviving_arms_and_baseline_witnesses(monkeypatch):
    u = model(Scene(), task(), hierarchical_relaxation=True)
    state = _state(u, ObservationModel(("x",)), {})
    radii = {a: 8. for a in u.task.actions}
    radii["b"] = u.radius_cap
    monkeypatch.setattr(u, "relaxation_summary", lambda arms: (1, max(radii[a] for a in arms)))

    def classify(current, checks=()):
        return _classify_resolution(u, current, None, checks, resolved=False)

    incompatible = ("model_incompatible",) * 2
    exhausted = ("budget_exhausted",) * 2
    assert classify(state) == incompatible
    assert classify(state, [{"baseline_violated": True}]) == exhausted
    failed = replace(state, failures={**state.failures, "u0": frozenset({0})})
    assert classify(failed) == exhausted
    assert classify(replace(failed, status={**state.status, "b": "D"})) == incompatible
    eliminated = dict.fromkeys(state.status, "D")
    assert classify(replace(failed, status=eliminated)) == ("no_admissible_policy",) * 2
    spatial = {**failed.failures, **dict.fromkeys(eliminated, frozenset(u.macro))}
    assert classify(replace(failed, status=eliminated, failures=spatial)) == ("physically_infeasible",) * 2
    radii["u0"] = u.radius_cap
    assert classify(replace(state, status=eliminated)) == exhausted


@pytest.mark.parametrize("case, cause", [
    ("unsafe", "spatial_safety"),
    ("ineffective", "eligibility"),
    ("hurdle", "eligibility"),
    ("unsafe_hidden", "spatial_and_observable_rectangle"),
    ("ineffective_hidden", "eligibility_and_observable_rectangle"),
])
def test_eliminated_policy_resolution(case, cause):
    # In the four-world pool, worlds 0 and 3 share sensor y. Excluding only
    # world 0 leaves exactly 75% coverage by count but no observable rectangle.
    hidden = case.endswith("_hidden")
    t = replace(task(budget=32, n=4 if hidden else 2), tau_cond=.75)

    class Panel(Scene):
        verifiable_features = ("y",) if hidden else ("x",)

        def predict_macro(self, task, world, action):
            first = world.world_id == 0
            if action == "u0":
                return BranchOutcome(.2 if first else -.2, 110, False)
            unsafe = case == "unsafe" or (case == "unsafe_hidden" and first)
            ineffective = case == "ineffective" or (case == "ineffective_hidden" and first)
            return BranchOutcome(.2 if unsafe else -.2, 108 if case == "hurdle" else 60,
                                 not ineffective)

    scene = Panel()
    ledger = PricedQueryLedger(t, lambda h, w, a, s: scene.predict_macro(t, t.pool[w], a))
    result = PhysResActiveV3(hierarchical_relaxation=True, cond_coverage_rank=True)(t, scene, ledger)
    d = result.diagnostics
    status = "physically_infeasible" if case == "unsafe" else "no_admissible_policy"
    assert d["resolution_status"] == d["unresolved_cause"] == status
    assert d["completion_stop"] == ("overload" if case == "unsafe" else "no_admissible_policy")
    assert d["elimination_causes"] == dict.fromkeys(t.actions[1:], cause)
    assert d["failure_witnesses"]["u0"] == (0,)
    assert d["confirmation_queries"] == 0
    assert result.alert and result.regime_estimate == "IV-b"


def test_cost_tier_two_preserves_slabs_and_widens_only_infeasible_balls():
    t, scene = task(), Scene(base=-.5)
    u = model(scene, t, cost_radius=.2, hierarchical_relaxation=True, inflate_alpha=1.25)
    paid = {(0, a, 11): u.macro[0][a] for a in ("u0", "a", "b")}
    paid[0, "a", 11] = replace(paid[0, "a", 11], J=140.)
    nominal = model(scene, t, cost_radius=.2).hypothetical_update(paid)
    relaxed = u.hypothetical_update(paid)
    names = ("J:a", "delta:a", "pair:a:b")
    assert nominal.assumption_provenance["cost_violating_channels"] == names
    assert "cost_relaxation_radii" not in nominal.assumption_provenance
    info = relaxed.assumption_provenance
    assert not info["cost_violating_channels"] and set(info["cost_relaxation_radii"]) == set(names)
    assert info["active_max_radius"] == u.radius

    def channel(m, g):
        return m._pair("a", "b")[0] if g == "pair" else m.model(g, "a")

    for name in names:
        g = name.split(":")[0]
        old, new = channel(nominal, g), channel(relaxed, g)
        assert not old.feasible and old.theta is not None and new.feasible
        assert new.B == info["cost_relaxation_radii"][name] == u.inflate_alpha*np.linalg.norm(old.theta)
        assert new.B > old.B == u.cost_radius
        np.testing.assert_array_equal(new.A, old.A)
        np.testing.assert_array_equal(new.b, old.b)
        np.testing.assert_array_equal(new.theta, old.theta)
        j = 11 if g == "pair" else u.index[11, "a"]
        assert new.width[j] > old.width[j]
        # An empty ball has no exact support. Compare both faces to a smaller
        # nonempty ball on the same slabs at an unobserved world.
        inner = Envelope(old.K, old.idx, old.y, old.noise, 1.05*np.linalg.norm(old.theta))
        assert all(new.support(j, s) > inner.support(j, s) for s in (-1, 1))
        if g != "pair":
            assert nominal.interval(g, j) == (-np.inf, np.inf)
            assert np.isfinite(relaxed.interval(g, j)).all()
            design = relaxed.model(g)
            assert design.width[j] == new.width[j] and design.B[j] == new.B
            k = u.index[11, "b"]
            assert design.B[k] == u.cost_radius and relaxed.interval(g, k) == nominal.interval(g, k)
    observed = paid[0, "a", 11].J - paid[0, "b", 11].J
    assert observed <= relaxed.paired_cost_diff_upper(0, "a", "b") <= relaxed.linear_cost_diff("a", "b")[0]

    # A second safe seed contradicts all three cost slabs at the same cell.
    bad = relaxed.hypothetical_update({(0, a, 22): u.macro[0][a] for a in ("u0", "a", "b")})
    assert bad.feasible and bad.assumption_provenance["cost_violating_channels"] == names
    assert not bad.assumption_provenance["cost_relaxation_radii"]
    for g in ("J", "delta"):
        assert bad.model(g, "a").theta is None
        assert bad.interval(g, u.index[0, "a"]) == (-np.inf, np.inf)
    assert bad._pair("a", "b")[0].theta is None
    assert bad.paired_cost_diff_upper(0, "a", "b") == np.inf


def test_known_theta_checks_ball_and_slabs_without_resolving(monkeypatch):
    args = (np.array([[1., .4], [.4, 1.]]), [0], [.8], [.1])
    nominal = Envelope(*args, .5)
    reference = Envelope(*args, 1.)
    assert not nominal.feasible and nominal.theta is not None
    monkeypatch.setattr(Envelope, "_minimum", lambda self: pytest.fail("repeated minimum solve"))
    cached = Envelope(*args, 1., known_theta=nominal.theta)
    assert cached.feasible and cached.theta is nominal.theta
    for j in (0, 1):
        for sign in (-1, 1):
            assert cached.support(j, sign) == reference.support(j, sign)
    for radius, invalid in ((.5, .8), (1., .2), (1., np.nan)):
        with pytest.raises(ValueError, match="witness"):
            Envelope(*args, radius, known_theta=np.array([invalid]))


def test_joint_infeasibility_and_unchanged_arms_survive_only_append(monkeypatch):
    u = model(Scene(base=-.5), task(), hierarchical_relaxation=True, radius=.3)
    first = {(0, "a", 11): BranchOutcome(-.99, 60, True)}
    extra = {(1, "b", 11): BranchOutcome(-.95, 72, True)}
    v = u.hypothetical_update(first)
    assert v.feasible and v._joint_infeasible == {"margin"} and not u._joint_infeasible
    old = v.safety_model("margin", "a")
    assert old[1] == 2 and old[0].theta is v.model("margin", "a").theta
    full = u.hypothetical_update({**first, **extra})
    w = v.hypothetical_update(extra)
    assert w._joint_infeasible == {"margin"} and ("margin", "b") not in w._safety_models
    with monkeypatch.context() as mp:
        solves = []
        minimum = Envelope._minimum

        def count(env):
            solves.append(tuple(env.idx))
            return minimum(env)

        mp.setattr(Envelope, "_minimum", count)
        assert w.safety_model("margin", "a") is old
        assert w.safety_model("margin", "b")[1] == 2
        arrays = w.safety_linear_arrays("margin")
        assert ("margin", None) not in w.models
        assert not w.model("margin").feasible  # acquisition still reads the stacked design
        assert solves == [(w.index[1, "b"],)]
    np.testing.assert_array_equal(w.model("margin").theta, full.model("margin").theta)
    np.testing.assert_array_equal(arrays, full.safety_linear_arrays("margin"))
    for j in (w.index[11, "a"], w.index[11, "b"]):
        assert w.interval("margin", j) == full.interval("margin", j)
    rebuilt = w.hypothetical_update({(0, "u0", 11): u.macro[0]["u0"]})
    assert not rebuilt._joint_infeasible and not rebuilt._safety_models
    assert rebuilt.samples["delta"] and w._joint_infeasible == {"margin"}


def test_cached_hierarchy_matches_full_reconditioning_decision(monkeypatch):
    t, scene = task(24, seeds=(11, 22, 33)), Scene(base=-.5)

    def native(h, w, a, s):
        y = scene.predict_macro(t, t.pool[w], a)
        return replace(y, margin=-.85, J=y.J+12.) if a != "u0" else y

    def decide():
        ledger = PricedQueryLedger(t, native)
        method = PhysResActiveV3(radius=.25, cost_radius=.15, hierarchical_relaxation=True)
        return method(t, scene, ledger), [r.key for r in ledger.call_log]

    result, trace = decide()
    info = result.diagnostics["inference"]
    assert info["radius"] <= info["surviving_min_radius"] <= info["active_max_radius"]
    assert info["relaxation_tiers"]["margin"]["a"] == 2 and info["cost_relaxation_radii"]

    def rebuild(self, observations):
        out = copy(self)
        out._condition({**self.observations, **observations})
        return out

    init = Envelope.__init__

    def uncached(self, *args, **kwargs):
        kwargs.pop("known_theta", None)
        kwargs.pop("defer_projection", None)
        kwargs.pop("_joint_infeasible", None)
        init(self, *args, **kwargs)

    monkeypatch.setattr(RkhsSocpUncertaintySet, "hypothetical_update", rebuild)
    monkeypatch.setattr(Envelope, "__init__", uncached)
    assert decide() == (result, trace)


def test_paid_ineligibility_requires_same_seed_and_preserves_safety():
    u = model(Scene(base=-.1), task()).hypothetical_update({
        (0, "u0", 11): BranchOutcome(-.1, 110, False),
        (0, "a", 11): BranchOutcome(-.2, 108, True),
        (1, "a", 11): BranchOutcome(-.2, 60, False),
        (2, "u0", 22): BranchOutcome(-.1, 110, False),
        (2, "a", 11): BranchOutcome(-.2, 109, True),
        (3, "u0", 11): BranchOutcome(.1, 110, False),
        (3, "a", 11): BranchOutcome(-.2, 109, True),
    })
    obs = ObservationModel(("x",))
    assert _state(u, obs, {}).status["a"] == "U"
    rectangles = {}
    state = _state(u, obs, {}, rectangles)
    assert state.status["a"] == "C" and state.coverage["a"] == 10/12
    assert not state.failures["a"] and state.failures["u0"] == {3}
    assert rectangles[frozenset({0, 1})] == {"x": (2, 11)}


def test_default_v3_preserves_rescue_query_trace():
    t = task(24, seeds=(11, 22, 33))
    t = replace(t, hurdles={a: 0 if a == "u0" else 90 for a in t.actions})
    scene = Scene()

    def decide(**options):
        ledger = PricedQueryLedger(t, lambda h, w, a, s: scene.predict_macro(t, t.pool[w], a))
        result = PhysResActiveV3(**options)(t, scene, ledger)
        return result, [r.key for r in ledger.call_log]

    result, trace = decide()
    assert (result, trace) == decide(hierarchical_relaxation=False, cond_coverage_rank=False)
    assert "surviving_min_radius" not in result.diagnostics["inference"]
    assert (result.action, result.regime_estimate, result.queries_used) == ("a", "I", 24)
    # Pre-change ledger order, including reuse of paid baselines and confirmation.
    assert trace == ([(w, "u0", 11) for w in (0, 11)]
                     + [key for w in (0, 11) for key in crn_keys(w, "a", 11)]
                     + [(w, "u0", 11) for w in range(1, 11)]
                     + [key for w in (6, 2, 8, 1, 4, 10) for key in crn_keys(w, "a", 11)]
                     + [key for w in (9, 3) for key in crn_keys(w, "a", 22)])


def test_rescue_probe_is_bounded_by_clean_arm_evidence_and_search_budget():
    t = task(n=12, budget=32)
    t = replace(t, hurdles={a: 0 if a == "u0" else 90 for a in t.actions})
    obs = ObservationModel(("x",))
    pair = (QueryBlock(crn_keys(9, "a", 11)), 2)
    probe = (QueryBlock(crn_keys(9, "u0", 11)), 1)

    def focus(clean=0, *, n_u0=7, total=32, safe=False, certified=False, affordable=True, legacy=False):
        u = model(Scene(), t, hierarchical_relaxation=not legacy)
        paid = {(w, "u0", 11): u.macro[w]["u0"] for w in range(n_u0)}
        paid.update({(w, "a", 11): u.macro[w]["a"] for w in range(1, clean+1)})
        if not legacy:
            # The paid arm at w=0 failed the hurdle and cannot count as clean.
            paid[0, "u0", 11] = BranchOutcome(-.2, 110, False)
            paid[0, "a", 11] = u.macro[0]["a"]
        v = u.hypothetical_update(paid)
        centre = np.zeros((4, len(v.cells)))
        centre[0, v.index[9, "u0"]] = 2 if certified else 0
        if safe:
            centre[0, v.index[9, "a"]] = -2
            centre[3, v.index[9, "a"]] = 2
        preferred = [pair] if affordable else []
        state = _state(v, obs, {}, {} if not legacy else None)
        assert state.status["a"] == ("U" if legacy else "C")
        return CertificateCompletionAcquisition._focus(
            v, state, [probe, *preferred], preferred, state.status["a"], centre,
            np.ones_like(centre), cond_coverage_rank=not legacy, obs_model=obs,
            total_search_budget=total, remaining_search_budget=total-len(paid) if affordable else 1)

    assert focus(n_u0=6) == [pair]
    assert focus(1) == [probe]
    assert focus(1, n_u0=8) == [pair]
    assert focus(2, n_u0=8) == [probe]
    assert focus(1, total=14) == [pair]
    assert focus(safe=True) == [pair]
    assert focus(1, n_u0=8, safe=True) == [probe]
    assert focus(1, safe=True, certified=True) == []
    assert focus(1, certified=True) == [pair]
    assert focus(affordable=False) == [probe]
    assert focus(1, legacy=True) == [pair]
    assert focus(2, legacy=True) == [probe]


@pytest.mark.parametrize("n,hier,rank", [(32, True, True), (16, True, True),
                                         (32, False, True), (32, True, False), (32, False, False)])
def test_universal_slack_target_after_six_clean_pairs_or_search_midpoint(n, hier, rank):
    t = task(n=n, budget=48)
    u = model(Scene(), t, hierarchical_relaxation=hier)
    obs = ObservationModel(("x",))
    state = _state(u, obs, {})
    blocks = [(QueryBlock(crn_keys(w, "a", 11)), 2) for w in range(n)]
    centre = np.zeros((4, len(u.cells)))
    targets = {}

    def select(remaining, clean=0):
        paid = {(w, a, 11): u.macro[w][a] for w in range(n-clean, n) for a in ("u0", "a")}
        current = u.hypothetical_update(paid) if paid else u
        pending = blocks[:n-clean]
        selected = CertificateCompletionAcquisition._focus(
            current, _state(current, obs, {}) if paid else state, pending, pending, "U", centre, np.ones_like(centre),
            cond_coverage_rank=rank, obs_model=obs, targets=targets,
            total_search_budget=remaining+2*clean if clean else 24, remaining_search_budget=remaining)
        return [q.keys[-1][0] for q, _ in selected]

    for w in range(5, 15):
        centre[0, u.index[w, "a"]] = -.5
    assert select(13) == list(range(n)) and not targets
    assert select(14, 5) == list(range(n-5)) and not targets
    if n <= 16 or not (hier and rank):
        assert select(13, 6) == list(range(n-6)) and not targets
        assert select(12) == list(range(n)) and not targets
        return
    assert select(13, 6) == list(range(5, 15))
    targets.clear()
    # Enough budget for every outstanding world still keeps universal search.
    centre[0, u.arms == "a"] = -2
    centre[3, u.arms == "a"] = 2
    centre[1, u.arms == "a"] = -100
    for w in range(12):
        centre[0, u.index[w, "a"]] = 0
    assert select(12) == list(range(12)) and not targets
    centre.fill(0)
    for w in range(5, 15):
        centre[0, u.index[w, "a"]] = -.5
    assert select(12) == list(range(5, 15))
    assert set(targets) == {("a", frozenset(), "U")}
    for w in range(20, 30):
        centre[0, u.index[w, "a"]] = -.8
    assert select(11) == list(range(5, 15))


def test_socp_rescue_lower_bound_matches_exact_support():
    t = task()
    t = replace(t, hurdles={a: 0 if a == "u0" else 90 for a in t.actions})
    obs = ObservationModel(("x",))
    u = model(Scene(base=.1, macro=-.8), t, hierarchical_relaxation=True, radius=.3).hypothetical_update({
        (0, "u0", 11): BranchOutcome(1., 110, False)})
    state = _state(u, obs, {})
    assert u.bounds(4, "u0", exact=False).safety[0] <= 0
    _, eligible, _, panel = _design(u, state, obs, (0,), PricedQueryLedger(t, None), (22,), False, Counter())
    assert 0 < panel[4]["u0"].safety[0] == pytest.approx(u.bounds(4, "u0").safety[0])
    assert 4 in eligible["a"]
    assert panel[11]["u0"].safety[0] <= 0 and 11 not in eligible["a"]
    assert state.failures["u0"] == {0}


@pytest.mark.parametrize("hier,guard,seeds,first,passes", [
    (True, True, (22,), 2, True),
    (True, True, (22, 33), 0, True),
    (True, False, (22,), 0, True),
    (False, True, (22,), 0, False),
])
def test_conditional_design_and_strict_confirmation(monkeypatch, hier, guard, seeds, first, passes):
    t = task(budget=12, seeds=(11, *seeds))
    obs = ObservationModel(("x",))
    u = model(Scene(macro=lambda w: .05 if w < 2 else 0.), t, hierarchical_relaxation=hier)
    state = _state(u, obs, {})

    # Only a is certified, on worlds 0..9. The two riskiest cells have positive macro margins.
    def bounds(w, a, exact):
        hi = -.2 - .01*w if a == "a" and w < 10 else .3
        return Bounds((hi, hi), (60, 60), (-50, -50), (1, 1))

    monkeypatch.setattr(u, "bounds", bounds)
    ledger = PricedQueryLedger(t, lambda h, w, a, s: BranchOutcome(.4, 110, False) if a == "u0"
                               else BranchOutcome(-.6, 60, True))
    args = (u, state, obs, (0,), ledger, seeds, False, Counter())
    plan = _design(*args, sign_conflict_guard=guard)[0]
    assert plan.d1.trigger_sets(t.pool, obs)[1] == set(range(first, 10))
    if not guard or not hier or len(seeds) == 2:
        assert plan == _design(*args)[0]
    if hier:
        excluded = {w for w, _, _ in plan.q1.keys}
        assert plan.d2.trigger_sets(t.pool, obs)[1] == set(range(first, 10)) - excluded
        assert ledger.can_afford(plan.union.keys)
        tight = PricedQueryLedger(replace(t, budget=len(plan.q1.keys)), None)
        assert _design(u, state, obs, (0,), tight, seeds, False, Counter(), guard)[0].d2 is None
    else:
        assert plan.d2 is None
    checks = []
    method = PhysResActiveV3(hierarchical_relaxation=hier, enable_sign_conflict_guard=guard)
    assert method._confirm(t, plan.d1, plan.q1, u, ledger, checks, "primary") == passes
    assert all(tuple(c["seeds"]) == seeds and c["positive_macro_conflict"] == (first == 0) for c in checks)


@pytest.mark.parametrize("hier,single,start", [(True, True, 20), (True, False, 1), (False, True, 1)])
def test_conditional_focus_prefers_confirmable_worlds_only_with_one_guarded_seed(hier, single, start):
    t = task(n=32, budget=32)
    u = model(Scene(macro=lambda w: .05 if w < 20 else 0.), t, hierarchical_relaxation=hier)
    u = u.hypothetical_update({(0, "a", 11): BranchOutcome(.2, 60, True)})
    obs = ObservationModel(("x",))
    state = _state(u, obs, {})
    blocks = [(QueryBlock(crn_keys(w, "a", 11)), 2) for w in range(1, 32)]
    centre = np.zeros((4, len(u.cells)))
    for w in range(32):
        centre[0, u.index[w, "a"]] = w / 32
    selected = CertificateCompletionAcquisition._focus(
        u, state, blocks, blocks, "C", centre, np.ones_like(centre),
        cond_coverage_rank=True, obs_model=obs, remaining_search_budget=24, single_confirm_seed=single)
    assert [q.keys[-1][0] for q, _ in selected] == list(range(start, start + 10))


def test_large_conditional_focus_uses_one_high_slack_box():
    t = task(n=32, budget=32)
    u = model(Scene(), t).hypothetical_update({(0, "a", 11): BranchOutcome(.2, 60, True)})
    obs = ObservationModel(("x",))
    rectangles = {}
    state = _state(u, obs, {}, rectangles)
    blocks = [(QueryBlock(crn_keys(w, "a", 11)), 2) for w in range(1, 32)]
    centre = np.zeros((4, len(u.cells)))
    for w in range(10, 20):
        centre[0, u.index[w, "a"]] = -.5
    targets = {}

    def focused_worlds(current):
        selected = CertificateCompletionAcquisition._focus(
            u, current, blocks, blocks, "C", centre, np.ones_like(centre),
            cond_coverage_rank=True, obs_model=obs, rectangles=rectangles,
            remaining_search_budget=24, targets=targets)
        return [q.keys[-1][0] for q, _ in selected]

    assert focused_worlds(state) == list(range(10, 20))
    for w in range(20, 30):
        centre[0, u.index[w, "a"]] = -.8
    assert focused_worlds(state) == list(range(10, 20))
    u = u.hypothetical_update({(14, "a", 11): BranchOutcome(.2, 60, True)})
    assert focused_worlds(_state(u, obs, {}, rectangles)) == list(range(20, 30))


def test_conditional_focus_pure_rectangle_and_one_query_witness():
    t = task()
    obs = ObservationModel(("x",))
    # a is cheapest but has no safe contiguous interval longer than four worlds.
    # b has the larger surviving interval x=4..11, excluding safe x=0..2.
    u = model(Scene(base=.4), t, hierarchical_relaxation=True, radius=.3)
    samples = {(w, a, 11): BranchOutcome(.5, 70, True)
               for a in t.actions[1:] for w in ((3,) if a == "b" else (3, 7))}
    samples.update({(w, "u0", 11): BranchOutcome(.4, 110, False) for w in (3, 7)})
    u = u.hypothetical_update(samples)
    state = _state(u, obs, {frozenset(): 1.})
    assert set(state.status.values()) == {"C"} and state.coverage["b"] == 8/12
    ledger = PricedQueryLedger(t, None)
    strategy = CertificateCompletionAcquisition(ledger, cond_coverage_rank=True, obs_model=obs)
    blocks = [QueryBlock(crn_keys(w, a, 11)) for w in (1, 5, 8) for a in ("a", "b")]
    q = strategy.select(state, u, blocks)
    assert q.keys[-1][:2] in ((5, "b"), (8, "b"))
    assert strategy.select(state, u, [blocks[1]]) is None

    # With no clean sample of b, its pair takes priority over a standalone witness.
    v = model(Scene(base=.4), replace(t, hurdles={a: 0 if a == "u0" else 90 for a in t.actions}),
              hierarchical_relaxation=True).hypothetical_update(samples)
    witness = QueryBlock(crn_keys(5, "u0", 11))
    assert strategy.select(state, v, blocks + [witness]) in (blocks[3], blocks[5])
    assert strategy.select(state, v, [QueryBlock(crn_keys(1, "u0", 11)), witness]) == witness


def _world(adapter, i, *, stock=None, dwell=140, crossing=90, share=.5, multiplier=1.):
    point = (stock if stock is not None else 20+i, dwell, crossing, share, multiplier)
    return WorldState(i, dict(zip(adapter.feature_names, point)), point, float(i))


def _task(adapter, size=12):
    obs = ObservationPacket(300, (), adapter.feature_names, adapter.feature_bounds)
    pool = tuple(_world(adapter, i) for i in range(size))
    return BenchmarkTask(adapter.scene_id, "pilot", adapter.actions, adapter.hurdles, 0., .2, obs,
                         pool, (), (), metadata={"track": "A"})


def test_track_a_features_discharges_meter_and_verification():
    a = builtin_registry().get(TRACK_A)
    assert a.feature_bounds["square_residual_dwell_s"] == (60, 260)
    assert a.duration_thresholds == {"density_people_m2": 10, "low_speed_m_s": 45}
    assert a.verifiable_feature_hints(None)["square_blind_stock_people"][0] == "square_access_w"
    assert a.verifiable_feature_hints(None)["crossing_people_min"][0] == "wenyuan_deck_n"
    def pred(arm="u0", **kw):
        return a.predict_macro(None, _world(a, 0, **kw), arm)
    assert pred(stock=120).J != pred(stock=20).J
    assert pred(stock=120, dwell=60).facility_margins != pred(stock=120, dwell=240).facility_margins
    assert pred(multiplier=.65).J != pred(multiplier=1.45).J
    channel = "boundary::outside_pending_people"
    assert pred("u5", crossing=90).facility_margins[channel] == -1.
    heavy = pred("u5", crossing=180, share=.6)
    queued = (180*.6-45)*(242-104)/60
    assert heavy.facility_margins[channel] == pytest.approx((queued-35-30)/30)
    assert heavy.conservation_margin_lower_bound is None
    t = _task(a)
    rule = a.build_verification_rule(t, "u1", (0, 1, 3, 4, 5, 6))
    assert rule["covered_world_ids"] == (3, 4, 5, 6)
    assert set(rule["thresholds"]) == {"square_blind_stock_people"}
    assert a.build_verification_rule(t, "u2", (0, 1)) is None


def _score(i, order, a):
    # II in every order. The last intervention flips once, with a near-boundary breach.
    unsafe = (a != "u1" or i >= 6) and (a != "u5" or order == 1 or i >= 6)
    episode = Episodes(1)
    if unsafe:
        episode.add(1600, ("wende",))
    row = episode.row("wende", "rolling_flow", 76 if unsafe else 45, 75, 5, 300, 1290)
    return dict(margin=int(unsafe), J=100 if a == "u0" else 110, effective=True), [row]


def _bank(root, a):
    t = _task(a)
    packet = dict(issue_time=300, observations=[dict(camera="west_staging", observed_at=285,
                                                     available_at=287, occupancy_people=3)])
    worlds = [dict(state=dict(w.features), distance=w.distance) for w in t.pool]
    write(root / "pools/pilot.json", dict(history_id="pilot", packet=packet, pool=dict(worlds=worlds)))
    summary = dict(regime="II")
    write(root / "history_summary/pilot.json", summary)
    write(root / "track_a_evaluation.json", dict(orders=3, pool_size=12, histories=1, results={"pilot": summary}))
    for o in range(3):
        for i, w in enumerate(worlds):
            scores, summaries = {}, {}
            for arm in t.actions:
                scores[arm], summaries[arm] = _score(i, o, arm)
            write(root / f"scores/pilot/o{o}/w{i}.json", dict(
                history_id="pilot", order_index=o, seed=101+o, world_index=i, state=w["state"],
                scores=scores, facility_summaries=summaries))


def test_loader_signed_panel_and_exact_savings(tmp_path):
    a = FuzimiaoSceneAdapter(scene_id=TRACK_A)
    _bank(tmp_path, a)
    histories, manifest = multi.load_bank(tmp_path, FuzimiaoSceneAdapter(), bank_label="dev")
    h, = histories
    assert manifest["certification_orders"] == 3 and h.bank == "dev" and h.track == "A"
    assert h.native_seeds == (101, 102, 103) and h.task.scene_id == TRACK_A
    assert h.task.observation.readings[0]["occupancy_people"] == 3
    assert h.task.pool[0].feature_vector == (20, 140, 90, .5, 1.)
    assert not h.outcomes[0][0]["u0"].effective and h.outcomes[0][0]["u0"].margin == pytest.approx(1/75)
    assert h.outcomes[1][0]["u1"].margin == pytest.approx(-.4)
    data = audit.audit_pool_scaling_and_pruning(histories)
    assert data["bit_exact"] and data["critical_band_fraction"] == pytest.approx(186/216)
    assert data["cross_order_flip_rate"] == pytest.approx(6/72)
    assert data["pruned_branches"] == 126 and data["executed_branches"] == 90
    assert data["savings_pct"] == pytest.approx(100*126/216)
    assert data["per_history"]["pilot"]["u0_safe_set_equal"]
    score = tmp_path / "scores/pilot/o1/w0.json"
    box = read(score)
    for change in (dict(seed=101), dict(state={}), dict(scores={}), dict(facility_summaries={})):
        write(score, {**box, **change})
        with pytest.raises(ValueError):
            multi.load_fuzimiao_track_a_multi_order_bank(tmp_path)
    write(score, box)
    evaluation = tmp_path / "track_a_evaluation.json"
    report = read(evaluation)
    for change in (dict(orders=2), dict(pool_size=11)):
        write(evaluation, {**report, **change})
        with pytest.raises(ValueError):
            multi.load_fuzimiao_track_a_multi_order_bank(tmp_path)


class _Pilot(FuzimiaoSceneAdapter):
    def __init__(self):
        super().__init__(scene_id=TRACK_A)

    def predict_macro(self, task, world, action):
        safe = action == "u1" and world.features["square_blind_stock_people"] < 26
        return BranchOutcome(-.4 if safe else .1, 110, action != "u0")


def _history(a, n, size):
    task_a = _task(a, size)
    orders = []
    for o in range(n):
        panel = {}
        for w in task_a.pool:
            row = panel[w.world_id] = {}
            for arm in a.actions:
                score, records = _score(w.world_id, o, arm)
                score["effective"] = arm != "u0"
                row[arm] = multi.signed_archive_outcome(BranchOutcome(**score, facility_summaries=records), {})
        orders.append(panel)
    return multi._history(task_a, "dev", tuple(range(100, 100+n)), orders, {})


def test_budget_ladder_and_held_order_execution(monkeypatch):
    adapter = _Pilot()
    histories = [_history(adapter, 3, 12)]
    calls = []
    original = multi.MultiOrderReplay.audit

    def check(self, result):
        log = original(self, result)
        assert log["eval_order_leaks"] == 0
        assert log["confirmation_independent"] is not False
        if result.method_id.startswith(("b3_", "b4_")):
            assert log["confirm_order_queries"] == 0
        calls.append(log["charged_queries"])
        return log

    monkeypatch.setattr(multi.MultiOrderReplay, "audit", check)
    data = audit.audit_methods_and_budget_ladder(histories, adapter, budgets=(12,))
    methods = data["methods"]
    assert len(calls) == 6*11 and len(methods) == 11
    assert methods["u0@12"]["policy_svr"] == 1 and methods["u0@12"]["queries_mean"] == 0
    b2 = methods["B2@12"]
    assert b2["policy_svr"] == .5 and b2["policy_aiar"] == 0
    assert b2["trigger_count"] == b2["trigger_hits"] == 36
    assert b2["trigger_precision"] == b2["regime_ii_recall"] == 1
    assert methods["B3@12"]["queries_mean"] == 6
    for key in ("Ours-v3-hier", "Ours-v3-hier-noLowRank", "Ours-v3-hier-linear"):
        item = methods[key+"@12"]
        assert sum(item["resolution_status"].values()) == item["per_history"]["pilot"]["folds"] == 6
        assert 0 <= item["wall_s"]["mean"] <= item["wall_s"]["max"]
        assert item["queries_mean"] <= 12
    json.dumps(data, allow_nan=False)


@pytest.mark.parametrize("size", (32, 96))
def test_m5_pool_sizes_and_disjoint_blocks(size):
    adapter = _Pilot()
    h = _history(adapter, 5, size)
    data = audit.audit_methods_and_budget_ladder([h], adapter, budgets=(12, 16), method_specs=("u0", "B3"))
    assert data["methods"]["B3@16"]["folds"] == 30
    assert data["methods"]["B3@12"]["queries_mean"] == 6
    assert audit.audit_pool_scaling_and_pruning([h])["full_panel_branches"] == size*6*5
    with pytest.raises(ValueError):
        audit.audit_methods_and_budget_ladder([h, replace(h, track="B")], adapter)


@pytest.mark.parametrize("arm", ("u0", "u1"))
def test_pruning_rejects_changed_safe_set_even_when_regime_survives(monkeypatch, arm):
    original = audit.monotone_certification.aggregate_pruned_panel

    def corrupt(*args):
        panel, ledger = original(*args)
        panel[0][arm]["margin"] *= -1
        return panel, ledger

    monkeypatch.setattr(audit.monotone_certification, "aggregate_pruned_panel", corrupt)
    with pytest.raises(AssertionError, match="changed safety"):
        audit.audit_pool_scaling_and_pruning([_history(_Pilot(), 3, 12)])


def _record():
    observations = [dict(camera=c, observed_at=15, available_at=18, occupancy_people=x)
                    for c, x in (("A", 4), ("B", 6))]
    observations.append(dict(camera="A", observed_at=30, available_at=61, occupancy_people=1000))
    names = ("y", "x", "z", "v", "w")
    cal = dict(feature_bounds={k: [0., 10.] for k in names},
               observables=[dict(channel=f"{k}/0/occupancy_people", observed_at=60) for k in ("B", "A")],
               offset=[0., 0.], response=[[1., 0., 0., 0., 0.], [0., 1., 0., 0., 0.]],
               covariance=dict(observation=[[1., .5], [.5, 1.]], discrepancy=np.zeros((2, 2)).tolist(),
                               simulation=np.zeros((2, 2)).tolist()))
    return dict(history_id="pilot", packet=dict(issue_time=60, observations=observations),
                calibration=cal, nominal_state=dict(x=4., y=6., z=5., v=4., w=3.))


def test_minimal_slack_excludes_sampler_expansion():
    record = _record()
    record["packet"]["observations"] = [dict(camera="A", observed_at=15, available_at=17, occupancy_people=12.4)]
    record["nominal_state"]["x"] = 9.9
    data = audit.audit_compatibility_slack_coverage([record], issue_s=60, noise_levels=(0.,),
                                                   include_camera_dropout=False, seeds=(0,))
    row, = data["records"]
    assert row["status"] == "relaxed" and row["slack"] > 1
    assert row["compatible_distance"] == pytest.approx(2.4)
    assert row["compatible_distance"] < row["nominal_distance"] < row["sampled_radius"]
    assert data["coverage"] == 0


def test_slack_ellipsoid_dropout_missing_data_and_report():
    record = _record()
    coverage = audit.audit_compatibility_slack_coverage([record], issue_s=60, seeds=(1,))
    assert coverage["trials"] == 6 and coverage["slack"]["min"] == 1
    first = coverage["records"][0]
    assert first["inside_slack_ellipsoid"] and first["nominal_distance"] == 0
    assert first["inside_pool_bbox"] and first["sample_count"] == 96
    assert {r["dropout"] for r in coverage["records"]} == {None, "A", "B"}
    record["nominal_state"]["x"] = 9.
    outside = audit.audit_compatibility_slack_coverage([record], issue_s=60, noise_levels=(0.,), seeds=(0,))
    assert outside["records"][0]["nominal_distance"] == pytest.approx(5/np.sqrt(.75))
    assert outside["coverage"] == pytest.approx(1/3)
    record["packet"]["observations"] = record["packet"]["observations"][:1]
    missing = audit.audit_compatibility_slack_coverage([record], issue_s=60, noise_levels=(0.,), seeds=(0,))
    assert missing["trials"] == 2 and missing["evaluable"] == 1
    assert missing["records"][1]["inside_slack_ellipsoid"] is None
    adapter = _Pilot()
    histories = [_history(adapter, 3, 12)]
    report = dict(pool=audit.audit_pool_scaling_and_pruning(histories),
                  methods=audit.audit_methods_and_budget_ladder(histories, adapter, budgets=(12,), method_specs=("B2",)),
                  compatibility=coverage)
    text = audit.render_phase2_report(json.loads(json.dumps(report, allow_nan=False)))
    assert all(token in text for token in ("临界", "单调剪枝", "SVR", "AIAR", "触发", "λ*", "包围盒"))


def test_primary_method_freeze_protocol_matches_registry_and_defaults():
    from pathlib import Path

    from crowd_control_agent.methods.assessment.paper_b_v2.registry import builtin_method_registry

    path = Path(__file__).resolve().parents[1] / "config/experiments/protocols/paper_b_primary_method_freeze.json"
    assert path.is_file()
    protocol = json.loads(path.read_text(encoding="utf-8"))
    assert protocol["schema"] == "paper_b_primary_method_freeze_v1"
    assert protocol["frozen_date"] == "2026-12-14"
    assert protocol["calibration_only_attestation"] is True
    assert protocol["compute_tier"] == "D"
    banks = protocol["phase2_development_banks"]
    assert len(banks) == 5 and all(bank["split"] == "calibration" for bank in banks)

    primary = protocol["primary_method"]
    assert primary["label"] == "Ours-v3-hier"
    assert primary["paper_alias"] == "Ours (PhysRes-Active)"
    assert primary["method_id"] == "ours_physres_active_v3"
    specs = {label: settings for label, _, settings in audit.DEFAULT_METHOD_SPECS}
    hier = specs[primary["label"]]
    assert hier == {"hierarchical_relaxation": True, "cond_coverage_rank": True}

    registry = builtin_method_registry(include_v22=True, include_v3=True)
    settings = primary["settings"]
    method = registry.build_method(primary["method_id"], **settings)
    assert isinstance(method, PhysResActiveV3)
    expected = PhysResActiveV3(**hier)
    assert vars(method) == vars(expected)
    assert set(settings) == set(PhysResActiveV3.__annotations__) | {"confirmation_mode", "enable_sign_conflict_guard"}
    for name, value in settings.items():
        assert type(value) is type(getattr(expected, name)), name
        assert getattr(method, name) == value, name

    comparisons = protocol["fixed_references_and_ablations"]
    assert set(comparisons) == {"Ours-v2.2", "Ours-v3", "Ours-v3-hier-noLowRank", "Ours-v3-hier-linear"}
    for label, entry in comparisons.items():
        method_id = "ours_physres_active_v2_2" if label == "Ours-v2.2" else primary["method_id"]
        overrides = dict.fromkeys(hier, False) if label == "Ours-v3" else specs[label]
        assert entry == {"method_id": method_id, "settings": overrides}
        registry.build_method(entry["method_id"], **entry["settings"])
