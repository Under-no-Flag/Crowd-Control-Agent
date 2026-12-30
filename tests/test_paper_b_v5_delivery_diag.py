"""No simulations, native banks or held-out outcomes are needed for these tests."""

import csv
import json
import os
from dataclasses import replace
from math import inf
from types import SimpleNamespace

import pytest

from crowd_control_agent.evaluation import paper_b_v5_delivery_diag as diag
from crowd_control_agent.experiments.stage25_selection import CONDITIONAL, _action
from crowd_control_agent.methods.assessment.paper_b_v2 import v5_gate
from test_paper_b_step0 import ROOT, SETTINGS, T, candidate, row, sample


POOL = tuple({"x": x, "y": 10 - x} for x in (0, 2, 2, 4, 8, 10))


def trace(*confirmed):
    d = confirmed[-1] if confirmed else None
    rule = dict(action=d.action, thresholds=d.box) if d and d.box else None
    decision = dict(action=d.action if d and not d.box else "u0", conditional_thresholds=rule)
    return diag.Replay(dict(decision=decision, queries_used=12), {}, confirmed, POOL)


def trigger(t, name, x, y=0):
    features = dict(x=x, y=y)
    result = diag.delivery_row(t, name, features)
    assert result["queries_used"] == t.row["queries_used"]
    return _action(result["decision"], features, CONDITIONAL)


def test_order_and_distinct_slots():
    first = replace(candidate("a"), box={"x": (0, 2)})
    second = replace(candidate("b"), box={"x": (2, 8)})
    last = replace(candidate("a"), box={"x": (8, 10)})
    t = trace(first, second, replace(last, grade="C2"), last)
    assert diag.ordered_rules(t.confirmed, 2) == (last, second)
    assert trigger(t, "V5", 4) == ("u0", False)
    assert trigger(t, "P1_fallback_k2", 8) == ("a", True)
    assert trigger(t, "P1_fallback_k2", 2) == ("b", True)
    assert trigger(t, "P1_fallback_k2", 0) == ("u0", False)
    assert trigger(t, "P1_fallback_all", 0) == ("a", True)
    assert trigger(t, "P1_fallback_all", -1) == ("u0", False)
    assert trigger(t, "P1_P2_open_low", -1) == ("a", True)
    assert trigger(t, "P1_P2_mid50", 6) == ("a", True)
    assert trigger(t, "P2_open_low", -1) == ("u0", False)
    assert trigger(trace(first, candidate("b")), "P1_fallback_all", 0) == ("b", False)
    assert diag.ordered_rules((candidate("b"), first, last), 2) == (candidate("b"),)
    for v in diag.VARIANTS:
        assert trigger(trace(), v, 0) == ("u0", False)


@pytest.mark.parametrize(
    "name, expected",
    [
        ("P2_open_low", ((-inf, 4), (2, 10))),
        ("P2_open_both", ((-inf, 4), (2, inf))),
        ("P2_mid_25", ((0, 5), (1.5, 10))),
        ("P2_mid_50", ((0, 6), (1, 10))),
        ("P2_open_low_mid50", ((-inf, 6), (1, 10))),
        ("P2_open_both_mid50", ((-inf, 6), (1, inf))),
    ],
)
def test_box_math_preserves_pool_membership(name, expected):
    box = {"x": (0, 4), "y": (2, 10)}
    extended = diag.extend_box(box, POOL, diag.VARIANTS[name])
    assert extended == dict(zip(("x", "y"), expected))
    assert box == {"x": (0, 4), "y": (2, 10)}
    t = trace(replace(candidate(), box=box))
    for features in POOL:
        assert trigger(t, name, **features) == trigger(t, "V5", **features)


def test_unbounded_readings_and_inclusive_midpoint():
    t = trace(replace(candidate(), box={"x": (0, 4), "y": (2, 10)}))
    assert trigger(t, "P2_open_both", -1e100, 1e100) == ("a", True)
    assert trigger(t, "P2_open_low", -1e100, 11) == ("u0", False)
    assert trigger(t, "P2_open_low", -1e100, 10) == ("a", True)
    assert trigger(t, "P2_mid_50", 6, 1) == ("a", True)
    assert trigger(t, "P2_mid_50", 6.01, 1) == ("u0", False)
    assert trigger(t, "P2_mid_25", 6, 1) == ("u0", False)
    assert trigger(t, "P1_P2_open_both_mid50", 6, 1e100) == ("a", True)


def synthetic(support=12, reject=None):
    keys = []

    def outcome(w, a, seed):
        if a != "u0" and (w >= support or (a == reject and seed != 11)):
            return row(0.7, hard=0.4)
        return sample(a)

    def load(key):
        keys.append(key)
        _, _, w, a, seed = key
        y = outcome(w, a, seed)
        return dict(
            action=a,
            score=dict(J=y.J, effective=True),
            signed_margin=y.margin,
            facility_margins=y.facility_margins,
            facility_summaries=y.facility_summaries,
        )

    adapter = SimpleNamespace(
        verifiable_feature_hints={"x": ("gate", "people")},
        predict_macro=lambda t, w, a: outcome(w.world_id, a, 11),
    )
    return adapter, load, keys


@pytest.mark.parametrize(
    "budget,support", [(12, 12), (16, 0), (24, 6), (32, 7), (48, 8), (64, 9), (96, 10)]
)
def test_exact_frozen_replay(budget, support):
    task = replace(T, budget=budget)
    adapter, load, keys = synthetic(support)
    original = v5_gate.decide, v5_gate.verify, v5_gate.replay
    expected = v5_gate.replay(task, adapter, "n15", load, SETTINGS, v5_gate.VARIANTS["V5"])
    paid = keys.copy()
    keys.clear()
    result = diag.replay(task, adapter, "n15", load, SETTINGS)
    assert (result.row, result.diagnostics) == expected
    assert (v5_gate.decide, v5_gate.verify, v5_gate.replay) == original
    assert result.pool == tuple(w.features for w in task.pool)
    assert diag.delivery_row(result, "V5", {"x": 0}) is result.row
    if support >= 7:
        assert result.incumbent is result.confirmed[-1]
        assert isinstance(result.incumbent, diag.Candidate)
    else:
        assert result.incumbent is None
    for v in diag.VARIANTS:
        diag.delivery_row(result, v, {"x": 0})
    assert keys == paid and len(keys) == len(set(keys)) == result.row["queries_used"] <= budget


def test_capture_passes_but_never_failed_upgrade(monkeypatch):
    a = replace(candidate("a", 7), priority=(True, 2))
    b = replace(candidate("a", 9), priority=(True, 1))
    bad = replace(candidate("b"), priority=(False, 0))

    def plans(model, *args):
        n = len(model.observations)
        yield a
        if n > 30:
            yield b
        if n > 46:
            yield bad

    monkeypatch.setattr(v5_gate, "plans", plans)
    adapter, load, keys = synthetic(reject="b")
    task = replace(T, budget=64)
    result = diag.replay(task, adapter, "n15", load, SETTINGS)
    assert [r["status"] for r in result.diagnostics["attempts"]] == ["pass", "pass", "reject"]
    assert result.confirmed == (a, b) and result.incumbent is b
    paid = keys.copy()
    keys.clear()
    assert v5_gate.replay(task, adapter, "n15", load, SETTINGS, v5_gate.VARIANTS["V5"]) == (
        result.row,
        result.diagnostics,
    )
    assert keys == paid


def test_cache_miss_aborts_without_retry():
    adapter, _, _ = synthetic()
    calls = []
    with pytest.raises(ValueError, match="Missing V5 cache cell"):
        diag.replay(T, adapter, "n00", calls.append, SETTINGS)
    assert len(calls) == 1


@pytest.mark.parametrize("metric,sign", diag.GATE.items())
def test_strict_audit(metric, sign):
    baseline = dict.fromkeys(diag.GATE, 40.0)
    assert diag.audit(baseline, baseline)["gate_pass"]
    assert diag.audit({**baseline, metric: 40 + sign}, baseline)["gate_pass"]
    result = diag.audit({**baseline, metric: 40 - sign * 1e-10}, baseline)
    assert not result["gate_pass"] and result["degraded_metrics"] == metric
    assert not diag.audit({**baseline, metric: None}, baseline)["gate_pass"]


def test_all_cells_and_exact_tests(tmp_path, monkeypatch):
    # Six false interventions in one cell. Each shares the V5 paid decision.
    def scene(root, banks, seals, scene, *args):
        for cell in diag.CELLS:
            for i in range(diag.SCENES[scene]):
                h = str(i)
                base = diag.reporting.DecisionRecord(
                    f"{scene}/{h}",
                    False,
                    i >= 6,
                    False,
                    "-",
                    False,
                    False,
                    False,
                    False,
                    baseline_cost=10,
                    actual_cost=10,
                    queries_used=8,
                )
                scores = dict.fromkeys(diag.VARIANTS, ("u0", base))
                if scene == "itw" and cell == diag.CELLS[-1] and i < 6:
                    scores["P1_fallback_all"] = (
                        "a",
                        replace(
                            base,
                            acted=True,
                            conditional_triggered=True,
                            hard_violated=True,
                            any_violated=True,
                            degraded_vs_baseline=True,
                            actual_cost=12,
                        ),
                    )
                yield cell, (scene, h, scores)

    monkeypatch.setattr(diag, "_scene", scene)
    monkeypatch.setattr(diag, "_reference", lambda *args: (True, None))
    out = tmp_path / "new"
    args = [
        "--workspace",
        str(ROOT),
        "--bank-root",
        str(tmp_path / "bank"),
        "--seal-root",
        str(tmp_path / "seals"),
        "--out",
        str(out),
        "--workers",
        "4",
    ]
    diag.main(args)

    def read(name):
        with (out / name).open(encoding="utf-8", newline="") as f:
            return list(csv.DictReader(f))

    summary, tests, changes = map(read, ("summary.csv", "mcnemar_vs_v5.csv", "changed_cases.csv"))
    assert len(summary) == 4 * 28 * 12
    assert len(tests) == 4 * 28 * 11 * 5
    assert len(changes) == 6 and {r["scene"] for r in changes} == {"itw"}
    assert len([r for r in summary if r["gate_pass"] == "False"]) == 2
    assert all(r["mean_sim_queries"] == "8.0" for r in summary)
    assert all(float(r["p_value"]) == 0.03125 for r in tests if r["method_only"] == "6")
    assert len([r for r in tests if r["method_only"] == "6"]) == 8
    for r in tests:
        if r["scene"] == "pooled":
            assert int(r["paired"]) == {"recall": 52, "false_intervention": 18}.get(r["endpoint"], 70)
    assert "|P1_fallback_all|0|1|0|1|FAIL|FAIL|" in (out / "report.md").read_text()
    with pytest.raises(ValueError, match="new --out"):
        diag.main(args)
    assert list(tmp_path.iterdir()) == [out]


def test_empty_changes_preserve_schema(tmp_path, monkeypatch):
    monkeypatch.setattr(diag, "_tables", lambda groups: ([{"a": 1}], [{"b": 2}], []))
    monkeypatch.setattr(diag, "_report", lambda *args: "No action changes")
    out = tmp_path / "empty"
    diag._export(out, {}, "V5", True)
    with (out / "changed_cases.csv").open(newline="", encoding="utf-8") as stream:
        assert list(csv.reader(stream)) == [list(diag.CHANGE_FIELDS)]


def test_reference_requires_same_ledger_and_score():
    adapter, load, _ = synthetic()
    result = diag.replay(T, adapter, "n15", load, SETTINGS)
    record = diag.reporting.DecisionRecord(
        "s/h",
        True,
        True,
        True,
        "C1",
        False,
        False,
        False,
        False,
        queries_used=result.row["queries_used"],
    )
    sealed = dict(
        action="a",
        grade="C1",
        triggered="False",
        opportunity="True",
        result=json.dumps(diag.step.metrics([record])),
        **{
            k: json.dumps(result.diagnostics[k])
            for k in ("attempts", "queries_used", "confirmation_queries", "search_by_action")
        },
    )
    diag._check_reference({"key": sealed}, "key", result, "a", record)
    for field, value in (("queries_used", "1"), ("attempts", "[]"), ("result", "{}"), ("action", "b")):
        with pytest.raises(ValueError, match="differs from sealed V5"):
            diag._check_reference({"key": {**sealed, field: value}}, "key", result, "a", record)


def test_worker_environment_and_scope(monkeypatch):
    monkeypatch.setenv("OPENBLAS_NUM_THREADS", "8")
    with diag._single_thread():
        for name in (
            "OPENBLAS_NUM_THREADS",
            "MKL_NUM_THREADS",
            "OMP_NUM_THREADS",
            "VECLIB_MAXIMUM_THREADS",
            "BLIS_NUM_THREADS",
        ):
            assert os.environ[name] == "1"
    assert os.environ["OPENBLAS_NUM_THREADS"] == "8"
    with pytest.raises(ValueError, match="three-scene"):
        diag._bank(ROOT, ROOT, "bund_v2")
