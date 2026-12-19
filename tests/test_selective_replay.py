"""Deterministic tests for charged controls, held-out scoring, and fixed-arm cross-fitting."""

from dataclasses import replace
from random import Random
from types import SimpleNamespace
from pathlib import Path

import pytest

from crowd_control_agent.analysis.selective_replay import choose, evaluate, possibility
from crowd_control_agent.evaluation.open_scene_metrics_v3 import Rule
from crowd_control_agent.methods.assessment.paper_b_v2.contracts import BranchOutcome
from crowd_control_agent.methods.assessment.paper_b_v2.physres_v4 import next_query
from crowd_control_agent.methods.assessment.paper_b_v2.selective import (
    PaidGrade,
    threshold,
    spread,
    FixedThreshold,
)
from crowd_control_agent.experiments.selective_replay import command
from crowd_control_agent.provenance import read

ROOT = Path(__file__).resolve().parents[1]
RULE = Rule(0.35, 0.15, 0.25, 0.40, 90)


def world(i, x):
    return SimpleNamespace(world_id=i, features={"x": x})


def measurement(v):
    return BranchOutcome(
        v,
        100,
        True,
        {"bridge::flow": v},
        (
            dict(
                facility="bridge",
                metric="flow",
                threshold=100,
                value=100 * (1 + v),
                exceedance=v > 0,
                max_continuous_s=10,
                cumulative_s=10,
                grid_complete=True,
            ),
        ),
    )


def test_registered_offline_only():
    p = read(ROOT / "config/experiments/presets/paper_b_selective.json")
    args = SimpleNamespace(workspace=ROOT, stage="plan", workers=None)
    assert command(args, p)["native_runs"] == 0
    for bad in (dict(p, simulation=True), dict(p, budget=33)):
        with pytest.raises(ValueError):
            command(args, bad)
    args.stage = "run"
    with pytest.raises(ValueError):
        command(args, p)


def test_fixed_cuts_keep_ties_and_two_witnesses():
    pool = [world(i, x) for i, x in enumerate([0, 1, 1, 2, 3])]
    assert spread([world(i, i) for i in range(5)], ["x"], 2) == [2, 0]
    assert threshold(pool, ["x"], {0: "C1", 1: "C1", 2: "-", 3: "?"}, 0.2) is None
    best = threshold(pool, ["x"], {0: "C1", 1: "C1", 2: "C2", 3: "-"}, 0.2)
    assert set(best[1]) == {0, 1, 2} and best[3] == (0, 1)
    assert threshold(pool, ["x"], {0: "C1", 1: "C1", 2: "C2", 3: "-"}, 0.8) is None


def test_single_arm_budget_and_review():
    class Ledger:
        queries_used = 0
        first_counterexample = None

        def query(self, w, a, s):
            self.queries_used += 1
            assert a in ("u0", "u2")
            return measurement(0.5 if a == "u0" else 0.2)

    task = SimpleNamespace(
        pool=[world(i, i) for i in range(12)],
        actions=("u0", "u1", "u2"),
        search_seeds=(10, 11, 12),
        budget=32,
        hurdles={"u2": 1},
        epsilon_loss=0,
        tau_cond=0.2,
    )
    d = FixedThreshold("u2", ("flow",), RULE)(
        task, SimpleNamespace(verifiable_feature_hints=("x",)), Ledger()
    )
    assert d.queries_used == 32 and d.action == "u2" and d.diagnostics["grade"] == "C2"


def test_legacy_projection_does_not_write_physical_truth():
    raw = {"u0": measurement(0.5), "u1": measurement(0.2)}
    task = SimpleNamespace(hurdles={"u1": 1}, search_seeds=(4, 5), epsilon_loss=0)

    def proxy(rule):
        return PaidGrade(lambda h, w, a, s: raw[a], task, rule, ("flow",))

    gate = proxy(RULE)
    with pytest.raises(KeyError):
        gate("h", 1, "u1", 4)
    gate("h", 1, "u0", 4)
    assert gate("h", 1, "u1", 4).margin == 0
    assert gate("h", 1, "u1", 5) is raw["u1"] and raw["u1"].margin == 0.2
    strict = proxy(replace(RULE, allow_relief=False))
    strict("h", 1, "u0", 4)
    assert not strict("h", 1, "u1", 4).effective


def test_uniform_distinct_and_affordable():
    cells = [(i, a) for i in (0, 1) for a in ("u0", "u1")]
    model = SimpleNamespace(
        macro={0: {}, 1: {}},
        cells=cells,
        index={x: i for i, x in enumerate(cells)},
        task=SimpleNamespace(search_seeds=(4, 5)),
    )

    def draw(seen, b):
        return next_query(
            model,
            (None, None, None, set(seen), set()),
            RULE,
            None,
            {},
            b,
            28,
            retain=True,
            early=False,
            focus_after=(),
            focus_share=(),
            rng=Random(413),
        )

    assert draw([], 1) is None
    assert draw([0], 1)[0] == ((0, "u1", 4),)
    assert draw([0, 1], 2)[0] == ((1, "u0", 4), (1, "u1", 4))
    assert draw([0, 1, 2, 3], 2) is None


def test_out_of_history_selection_and_unknowns():
    rows = [
        dict(
            history=h,
            method="fixed-u" + str(i),
            unsafe=0,
            unknown_harm=0,
            hit=(i == k),
            failed=0,
            unresolved=0,
        )
        for i in range(1, 6)
        for h, k in [("a", 3), ("b", 4)]
    ]
    assert choose(rows, "b") == "fixed-u3" and choose(rows, "a") == "fixed-u4"
    assert possibility({"a": dict(grade="?"), "b": dict(grade="-")}) == "?"
    assert possibility({"a": dict(grade="?"), "b": dict(grade="C2")}) == "C2"
    q = dict(
        grade="?",
        harm=None,
        fail=False,
        hard=False,
        base=None,
        cost0=1,
        dc=2,
        dt=None,
        de=None,
        gain=None,
        incomplete=True,
    )
    a = evaluate(
        dict(
            action="u1", ids=[0], conditional=False, calls=[], search_q=0, confirm_q=0
        ),
        {0: {"u1": q}},
    )
    assert a["unknown_harm"] == a["unresolved"] == a["uncertain"] == 1
    assert a["possible"] == a["hit"] == a["unsafe"] == a["no_option"] == 0


def test_observable_ceiling_oracle_with_unknowns(monkeypatch):
    from crowd_control_agent.analysis import selective_replay as sr

    monkeypatch.setattr(
        sr,
        "adapter_for",
        lambda _: SimpleNamespace(verifiable_feature_hints=("x", "y")),
    )
    pool = tuple(
        SimpleNamespace(world_id=i, features={"x": i, "y": i}) for i in range(5)
    )
    task = SimpleNamespace(
        pool=pool, actions=("u0", "u1"), scene_id="test", tau_cond=0.4
    )
    options = {
        i: {"u1": dict(grade=g)} for i, g in enumerate(("C1", "?", "C1", "-", "-"))
    }
    y = sr.observable_capacity(task, options)
    assert y["known"] == 0 and y["optimistic"] == 3
    options[1]["u1"]["grade"] = "C2"
    assert sr.observable_capacity(task, options)["known"] == 3


def test_no_treating_repeats_as_independent_histories():
    from crowd_control_agent.analysis import selective_replay as sr

    rows = []
    for h in ("a", "b"):
        for m, n in (
            ("A4a", 3),
            ("uniform-1", 1),
            ("uniform-2", 2),
            *[("fixed-u" + str(i), 0) for i in range(1, 6)],
        ):
            vals = dict.fromkeys(sr.TOTAL, 0)
            vals.update(hit=n, states=4, possible=4, cost0=4)
            rows.append(
                dict(
                    vals,
                    bank="fzm_test",
                    n=4,
                    confirm=1,
                    level=120,
                    axis="time_cap",
                    history=h,
                    search=0,
                    method=m,
                )
            )
    tables = sr.aggregate(rows, [1, 2])
    y = next(r for r in tables["results"] if r["method"] == "uniform")
    assert (y["hit"], y["possible"], y["folds"]) == (3, 8, 2)
    comp = next(r for r in tables["contrasts"] if r["against"] == "uniform")
    assert (comp["win"], comp["diff_hit"]) == (2, 3)
