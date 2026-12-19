"""No engine or network required for the Stage 2 protocol checks."""

from random import Random
from types import SimpleNamespace

import numpy as np
import pytest

from crowd_control_agent.analysis.v4_closed import groups, targets
from crowd_control_agent.analysis.v4_panels import read_bank, rotations
from crowd_control_agent.evaluation.open_scene_metrics_v3 import Rule
from crowd_control_agent.experiments.v4_replay import command
from crowd_control_agent.methods.assessment.paper_b_v2.contracts import BranchOutcome
from crowd_control_agent.methods.assessment.paper_b_v2.interfaces import (
    ObservationModel,
    solve_observable_rectangle,
)
from crowd_control_agent.methods.assessment.paper_b_v2.physres_v4 import (
    affordable,
    Candidate,
    confirmation,
    confirm_keys,
    point_box,
    screen,
)
from crowd_control_agent.methods.assessment.paper_b_v2.rkhs_socp import RkhsSocpUncertaintySet
from crowd_control_agent.methods.assessment.paper_b_v2.rkhs_socp_v4 import (
    compare,
    OriginalReadout,
    LayeredModel,
)
from test_paper_b_v22 import task

SOFT = ("rolling_flow",)
RULE = Rule(0.35, 0.15, 0.25, 0.4, 90)


def row(x, cost=10.0, seconds=35):
    vals = {"gate::rolling_flow": x, "b::rolling_flow": -0.15, "exit::spill": -0.4}
    records = []
    for key, v in vals.items():
        f, m = key.split("::")
        records.append(
            dict(
                facility=f,
                metric=m,
                threshold=100.0,
                value=100 * (1 + v),
                exceedance=v > 0,
                max_continuous_s=seconds if v > 0 else 0,
                cumulative_s=seconds if v > 0 else 0,
                grid_complete=True,
            )
        )
    return BranchOutcome(max(vals.values()), cost, True, vals, tuple(records))


def test_disjoint_roles_same_evaluation():
    for n in (3, 5):
        for s, c, e in rotations(n, 1):
            assert len({s, *c, *e}) == 1 + len(c) + len(e)
            if n == 5:
                j, d, f = list(rotations(n, 2))[s]
                assert (s, c, e) == (j, d[:1], f) and len({j, *d, *f}) == 5
    with pytest.raises(ValueError):
        list(rotations(3, 2))


def test_reject_native_and_hash_mismatch(tmp_path):
    with pytest.raises(ValueError, match="Only plan"):
        command(SimpleNamespace(stage="run"), {})
    (tmp_path / "bad.json.xz").write_bytes(b"broken")
    with pytest.raises(ValueError, match="Changed archive"):
        read_bank(tmp_path, "bad", "0" * 64)


def test_frozen_channels_and_isolated_cost_and_cap_switches():
    t = task()
    macro = {w.world_id: {a: row(0.1, 11.0) for a in t.actions} for w in t.pool}
    paid = {
        (0, "u0", 11): row(1.70),
        (0, "a", 11): row(0.1, 8),
        (1, "u0", 11): row(-0.2),
        (1, "a", 11): row(-0.1, 7),
    }
    old = RkhsSocpUncertaintySet(t, macro, hierarchical_relaxation=True).hypothetical_update(paid)

    def model(cost, uncap):
        return OriginalReadout(
            t, macro, soft=SOFT, sample=row(0.1), all_cost=cost, uncap=uncap
        ).hypothetical_update(paid)

    a, b, c = model(False, False), model(True, False), model(True, True)
    assert a.samples == old.samples
    for g in old.samples:
        np.testing.assert_array_equal(old.prior[g], a.prior[g])
        np.testing.assert_array_equal(old.kernels[g], a.kernels[g])
        if g not in ("J", "delta"):
            assert a.samples[g] == b.samples[g]
        if g != "gate::rolling_flow":
            assert b.samples[g] == c.samples[g]
    assert [len(m.samples["delta"]) for m in (a, b, c)] == [1, 2, 2]
    assert [len(m.samples["J"]) for m in (a, b, c)] == [2, 4, 4]
    assert b.samples["gate::rolling_flow"][0][1] < c.samples["gate::rolling_flow"][0][1]
    assert b.samples["gate::rolling_flow"][0][-1] and c.samples["gate::rolling_flow"][0][-1]
    np.testing.assert_allclose(c.view().saving, b.view().saving)
    full = LayeredModel(t, macro, soft=SOFT).hypothetical_update(paid)
    assert full.view().saving[full.index[0, "a"]] > 0
    assert c.samples["delta"] == full.samples["delta"]


def test_pending_cost_grid_and_duration_veto():
    t = task()

    def pair(y):
        return compare(t, "a", [row(0.6)], [y], SOFT)

    assert screen(pair(row(0.35)), RULE) == "C2"
    assert screen(pair(row(0.35, seconds=36)), RULE) == "pending"
    assert screen(pair(row(0.35, seconds=91)), RULE) == "-"
    assert pair(row(0.35, seconds=None)).classify(RULE)[0] == "?"
    assert pair(row(0.35, cost=11.5)).classify(RULE)[0] == "C2"
    assert pair(row(0.35, cost=11.51)).classify(RULE)[0] == "-"
    assert screen(pair(row(0.401)), RULE) == "-"


def test_shadow_targets_and_unknown():
    b = row(0.6, seconds=80)
    split = groups(b, SOFT)
    z = targets(b, row(0.2, seconds=60), split, (0.01, 1, 1))
    assert z == pytest.approx({"psi": -0.25, "m0": -0.15})
    assert targets(b, row(0.2, seconds=81), split, (0.01, 1, 1))["psi"] > 0
    assert groups(row(0.3, seconds=None), SOFT) is None
    assert targets(b, row(0.2, seconds=None), split, (0.01, 1, 1)) == {}
    assert "psi" not in targets(row(-0.2), row(0.2), groups(row(-0.2), SOFT), (0.01, 1, 1))
    with pytest.raises(ValueError):
        targets(b, row(0.2), split, (0.01, 0, 1))


def test_reserve_and_confirmation_union():
    a = Candidate("a", (0, 1, 2, 3), {}, "C2", (0, 1), ())
    b = Candidate("a", (1, 2, 3), {}, "C2", (1, 2), ())
    x, y = (set(confirm_keys(d, [22, 33])) for d in (a, b))
    assert (len(x), len(x | y)) == (8, 12)
    assert affordable(22, 2, len(x), 32) and not affordable(23, 2, len(x), 32)
    assert affordable(26, 2, 4, 32) and not affordable(28, 0, len(y), 32)
    paid = {k: row(0.6 if k[1] == "u0" else 0.25) for k in x}
    t = task(budget=32, seeds=(11, 22, 33))
    assert confirmation(t, b, [22, 33], paid, SOFT, RULE) == "pending"
    assert confirmation(t, a, [22, 33], paid, SOFT, RULE) == "pass"
    paid[0, "a", 33] = row(0.25, seconds=37)
    assert confirmation(t, a, [22, 33], paid, SOFT, RULE) == "reject"


def test_fast_box_matches_reference_with_ties():
    t = task(n=12)
    rng = Random(318)
    obs = ObservationModel(("x", "y"))
    for _ in range(30):
        ids = {w.world_id for w in t.pool if rng.random() < 0.7}
        fast = point_box(t, obs, ids)
        slow = solve_observable_rectangle(t.pool, ids, obs.verifiable_features, t.tau_cond, obs)
        assert bool(fast) == bool(slow)
        if fast:
            assert set(obs.guaranteed_triggers(t.pool, fast)) <= ids
            assert len(obs.guaranteed_triggers(t.pool, fast)) == len(obs.guaranteed_triggers(t.pool, slow))
            assert len(fast) == len(slow)
