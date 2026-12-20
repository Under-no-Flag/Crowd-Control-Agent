"""Offline budget, opportunity partitions and published counts for section 5.3."""

from collections import Counter
import csv
from io import StringIO
import json
import hashlib
from pathlib import Path
from types import SimpleNamespace
from zipfile import ZipFile

import pytest

from crowd_control_agent.analysis import opportunity as sc
from crowd_control_agent.experiments import opportunity_replay as run
from crowd_control_agent.provenance import read

ROOT = Path(__file__).resolve().parents[1]
CFG = read(ROOT / "config/experiments/presets/paper_b_opportunity.json")


def test_cache_only_and_no_unregistered_budget():
    result = run.command(SimpleNamespace(stage="plan", workspace=ROOT), CFG)
    assert result["native_runs"] == 0
    for args, p in [
        (SimpleNamespace(stage="run"), CFG),
        (SimpleNamespace(stage="plan"), dict(CFG, simulation=True)),
        (SimpleNamespace(stage="plan"), dict(CFG, budgets=[32])),
    ]:
        with pytest.raises(ValueError):
            run.command(args, p)


def test_only_other_histories_choose_arm():
    def panel(good):
        return {
            0: {
                str(a): dict(grade="C1" if a == good else "-", harm=False)
                for a in range(5)
            }
        }

    assert (
        sc.trained_arm([("x", panel(3)), ("x", panel(3)), ("y", panel(2))], "x") == "2"
    )


def test_four_disjoint_opportunity_types():
    assert [
        sc.pattern(x) for x in [[set(), set()], [{1}, set()], [{1}, {2}], [{1}, {1, 2}]]
    ] == list("ABCD")
    assert sc.exact(0, 4) == 0.125 and sc.exact(0, 0) == 1


def test_threshold_uses_only_one_paired_arm(monkeypatch):
    task = SimpleNamespace(
        search_seeds=(1, 2),
        pool=[SimpleNamespace(world_id=i, features={"x": float(i)}) for i in range(5)],
        tau_cond=0.2,
    )
    monkeypatch.setattr(
        sc,
        "compare",
        lambda t, a, b, r, s: SimpleNamespace(classify=lambda rule: (r[0], None)),
    )
    keys = [(i, a, 1) for i in [0, 1, 3] for a in ["u0", "u1"]]
    obs = {k: "-" if k[0] == 3 else "C1" for k in keys}
    d, _, _ = sc.fit_threshold(task, keys, obs, "u1", (), None, ["x"])
    assert d["action"] == "u0"
    assert d["conditional_thresholds"]["covered_world_ids"] == [0, 1]
    for k in [(0, "u1", 2), (0, "u2", 1), keys[0]]:
        with pytest.raises(ValueError):
            sc.fit_threshold(task, keys + [k], obs, "u1", (), None, ["x"])


def test_paired_release_and_missing_are_separate():
    with ZipFile(ROOT / CFG["archive"]) as z:
        info = json.loads(z.read("manifest.json"))
        assert info["protocol"] == CFG
        assert info["checks"] == dict(stage25_checks=368, legacy_checks=308)
        for path, expected in info["hashes"].items():
            assert hashlib.sha256(z.read(path)).hexdigest() == expected

        def table(name):
            return list(
                csv.DictReader(StringIO(z.read(name + ".csv").decode("utf-8-sig")))
            )

        rows = table("history")
        missing = table("gaps")
        summary = table("summary")
        rotations = table("rotations")
    counts = Counter(
        (r["scene"], r["history"], r["track"], r["budget"], r["method"])
        for r in rows + missing
    )
    assert len(counts) == 46 * 2 * 7 * 19 and set(counts.values()) == {1}
    for r in rows:
        assert int(r["possible"]) == int(r["EIR"]) + int(r["wrong"]) + int(r["miss"])
        assert int(r["acted"]) == int(r["EIR"]) + int(r["wrong"]) + int(r["false_act"])
        assert not r["queries"] or int(r["queries"]) <= int(r["budget"])
    lookup = {
        r["method"]: r
        for r in summary
        if (r["scene"], r["track"], r["budget"]) == ("both", "n15", "32")
    }
    for m, hits in [
        ("A5o", 6),
        ("Fixed-sample", 10),
        ("Fixed-pairs", 8),
        ("B4-Mitig", 9),
    ]:
        r = lookup[m]
        assert [int(r[k]) for k in ["n", "possible", "EIR", "false_act", "HAIR"]] == [
            46,
            13,
            hits,
            0,
            0,
        ]
    assert lookup["Fixed-reviewed"]["n"] == "20"
    assert all(
        int(r["queries"])
        == int(r["search_q"]) + int(r["confirm_q"])
        <= int(r["budget"])
        for r in rotations
    )
    assert Counter(
        int(r["budget"]) for r in rotations if r["method"] == "A5o"
    ) == dict.fromkeys(CFG["budgets"], 74)
