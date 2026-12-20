"""Check matched opportunity and harm attribution and the archived release."""

from dataclasses import dataclass
from pathlib import Path
from types import SimpleNamespace
from zipfile import ZipFile
import csv
import hashlib
import io
import json

import pytest

from crowd_control_agent.analysis import fixed_failure as audit
from crowd_control_agent.analysis import fixed_failure_view as view
from crowd_control_agent.experiments import fixed_failure as run
from crowd_control_agent.provenance import read

ROOT = Path(__file__).resolve().parents[1]
CFG = read(ROOT / "config/experiments/presets/paper_b_fixed_failure.json")
ARCHIVE = ROOT / "doc/record/assets/2026-12-20_固定措施失效与动态选措配对复核.zip"


def cell(grade, harm=False):
    return dict(grade=grade, harm=harm, reason="", gain=0.0)


def test_archive_only():
    assert (
        run.command(SimpleNamespace(stage="plan", workspace=ROOT), CFG)["native_runs"]
        == 0
    )
    for args, cfg in [
        (SimpleNamespace(stage="run"), CFG),
        (SimpleNamespace(stage="plan"), dict(CFG, simulation=True)),
        (SimpleNamespace(stage="evaluate", workers=4), CFG),
        (SimpleNamespace(stage="plan"), dict(CFG, controls=["Fixed-pairs"])),
    ]:
        with pytest.raises(ValueError):
            run.command(args, cfg)


def test_harm_avoided_by_hold_and_by_replacement_are_distinct():
    opts = {"f": cell("-", True), "a": cell("C2"), "b": cell("-")}
    matches = [
        audit.match(opts, "f", "f", active, "direct") for active in ("u0", "a", "b")
    ]
    result = audit.summarize([dict(r, history="h") for r in matches])
    assert (
        result["harm_avoided_hold"]
        == result["harm_avoided_hit"]
        == result["harm_avoided_other"]
        == 1
    )
    assert result["switch_required"] == result["f_harm"] == 3
    assert result["necessary_hit"] == 1 and result["gate_hit"] == 0
    assert result["would_harm"] == 2 and result["net_harm"] == -3
    assert result["a_hit"] == 1 and result["missed_by_both"] == 2
    with pytest.raises(ValueError):
        audit.match(opts, "f", "a", "b", "direct")


def test_gate_failure_and_incomplete_truth():
    both = dict(f=cell("C2"), a=cell("C1"))
    r = audit.match(both, "f", "u0", "a", "outside")
    assert r["failure"] == "outside" and r["gate_hit"] == r["would_hit"] == 1
    assert r["necessary_hit"] == 0
    missing = dict(f=cell("?", None), a=cell("C2"))
    r = audit.match(missing, "f", "f", "a", "direct")
    assert r["scope"] == "fixed_unknown" and r["a_only"] and not r["necessary_hit"]
    assert not r["harm_avoided_hit"] and r["would_unknown_harm"]
    missing["a"] = cell("-")
    r = audit.match(missing, "f", "u0", "u0", "no_rule")
    assert r["scope"] == "unknown" and not r["missed_by_both"]


def test_nested_ceilings_and_exchange_of_successes():
    opts = [
        dict(a=cell("C1"), b=cell("?", None)),
        dict(a=cell("-"), b=cell("C1")),
        dict(a=cell("-"), b=cell("C1")),
        dict(a=cell("?", None), b=cell("-")),
    ]
    result, arms = audit.coverage(
        opts,
        ["a", "b"],
        ["a", "b", "a", "u0"],
        [("h", 1), ("h", 1), ("h", 2), ("h", 2)],
    )
    assert result["opportunities"] == 3 and result["unresolved"] == 1
    assert result["best_single"] == result["decision_ceiling"] == 2
    assert result["best_single_optimistic"] == 3
    assert result["min_arms"] == result["A5o_hits_min_arms"] == 2
    assert result["A5o_hits_min_arms_optimistic"] == 1
    assert result["A5o_best_static_at_same_triggers"] == result["A5o_hits"] == 2
    assert result["A5o_hits_best_retained"] == 1
    assert sum(x["unknown_on_A5o"] for x in arms) == 1
    with pytest.raises(ValueError):
        audit.coverage(opts, ["a", "b"], ["unknown"] * 4, [("h", 1)] * 4)


def test_ties_and_rectangular_support():
    @dataclass
    class Task:
        pool: list
        actions: tuple = ("u0", "a")
        tau_cond: float = 0.2

    task = Task(
        [
            SimpleNamespace(world_id=i, features={"x": x, "y": y})
            for i, (x, y) in enumerate([(0, 0), (0, 0), (1, 1), (2, 2), (3, 3)])
        ]
    )
    opts = {i: {"a": cell(g)} for i, g in enumerate(("C2", "-", "C1", "C2", "?"))}
    assert audit.support(task, opts, ("x", "y"))["a"] == (0, 3)
    assert run.box_counts(task, ("x", "y"), opts, "a") == [2, 3]
    assert run.gate_state(False, False, grades=["C1", "-"]) == "fewer_than_two"
    assert run.gate_state(False, False, grades=["C1", "C2"]) == "no_admissible_cut"
    assert run.gate_state(False, True) == "outside"


def test_release_hashes_and_paired_results():
    with ZipFile(ARCHIVE) as z:
        meta = json.loads(z.read("manifest.json"))
        assert meta["native_runs"] == 0 and meta["protocol"] == CFG
        assert meta["checks"]["constrained_A5o"] == 966
        for path, expected in meta["hashes"].items():
            assert hashlib.sha256(z.read(path)).hexdigest() == expected

        def get(name, **filters):
            data = csv.DictReader(
                io.TextIOWrapper(z.open(name + ".csv"), encoding="utf-8-sig")
            )
            return [r for r in data if all(r[k] == str(v) for k, v in filters.items())]

        for row in get("summary"):
            assert int(row["a_hit"]) + int(row["f_only"]) + int(
                row["missed_by_both"]
            ) == int(row["opportunities"])
            assert int(row["a_only"]) - int(row["f_only"]) == int(row["net_hits"])
        for ctl, count in [(run.SAMPLE, 10), (run.PAIRS, 8)]:
            (r,) = get(
                "summary",
                sample="history",
                scene="both",
                track="n15",
                budget=32,
                control=ctl,
                tax="Tax-S",
            )
            assert (r["n"], r["opportunities"], int(r["f_hit"]), r["a_hit"]) == (
                "46",
                "13",
                count,
                "6",
            )
            assert r["a_only"] == r["a_harm"] == r["f_harm"] == "0"
        (h,) = get(
            "history",
            history="fzm1-v14",
            track="n15",
            budget=32,
            control=run.SAMPLE,
            tax="Tax-H",
        )
        assert (
            h["scope"] == "switch_required"
            and h["allowed"] == "u2"
            and h["harm_avoided_hold"] == "1"
        )
        (r,) = get(
            "capacity",
            sample="rotation",
            scene="fzm",
            size=96,
            axis="exposure_floor",
            level=25,
            budget=32,
        )
        assert (
            r["A5o_hits"],
            r["A5o_hits_best_retained"],
            r["A5o_best_static_at_same_triggers"],
        ) == ("209", "207", "208")
        assert all(int(r["queries"]) <= 32 for r in get("arm_trials"))
        readings = get("history_rules", history="fzm1-v14", track="n15", method="A5o")
        assert len(readings) == 2 and all(
            r["arm"] == "u2"
            and float(r["value"]) > float(r["upper"])
            and r["executed"] == "0"
            for r in readings
        )
        (group,) = view.geometry(
            get("sensor_capacity", scene="fzm", size=96, axis="weighted", level=1)
        )
        assert group["pure_box"] == [472, 518]
        assert group["known_pure"] == [396, 483]
        assert "__DATA__" not in view.render(z)
        for r in get("sensor_capacity", scene="itw"):
            if int(r["size"]) >= 32:
                assert int(r["optimistic_box"]) < int(r["minimum"])
