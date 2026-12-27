"""Checks for the retrospective H/S ablation, without any native simulation."""

import numpy as np
from crowd_control_agent.experiments.relaxation import (
    Joint,
    LayeredModel,
    measurements,
    diffci,
)
from test_v4_replay import row, SOFT
from test_paper_b_v22 import task


def test_joint_recomputes_every_arm_after_failure():
    t = task()
    macro = {w.world_id: {a: row(-0.2) for a in t.actions} for w in t.pool}

    def model(cls):
        return cls(t, macro, soft=SOFT, radius=0.15)

    a = {(0, "u0", 11): row(-0.2), (0, "a", 11): row(-0.2, hard=0.7)}
    b = {(1, "u0", 11): row(-0.2), (1, "b", 11): row(-0.2, hard=-0.95)}
    m = model(Joint).hypothetical_update(a)
    r = m.safety_model("H", "c")[0]
    assert r.feasible and r.B > 0.15 and len(r.idx) == 2
    h = model(LayeredModel).hypothetical_update(a)
    assert h.safety_model("H", "c")[2] == 0.15
    assert h.safety_model("H", "a")[1] == 2
    assert np.isinf(r.upper_noise[-1])
    inc = m.hypothetical_update(b)
    rebuilt = model(Joint).hypothetical_update({**a, **b})
    for action in t.actions:
        j = inc.safety_model("H", action)[0]
        assert j is inc.model("H") and len(j.idx) == 4
        np.testing.assert_allclose(j.mean, rebuilt.model("H").mean)
        assert j.B == rebuilt.model("H").B
    for g in ("S", "effect", "delta", "J"):
        np.testing.assert_allclose(h.model(g).mean, m.model(g).mean)


def test_sharp_but_wrong_at_zero():
    v = dict(
        channel="H",
        truth=0.02,
        noise=0.0,
        split=1,
        h_cap=0,
        g_cap=0,
        h_lo=-0.1,
        h_hi=0.0,
        h_center=0.0,
        g_lo=-0.3,
        g_hi=0.4,
        g_center=0.2,
    )
    q = measurements([v])
    assert q["h_width"] < q["g_width"] and q["h_mae"] < q["g_mae"]
    assert q["h_false_safe"] == 1 and q["g_false_safe"] == 0
    assert q["h_coverage"] == 0 and q["g_coverage"] == 1
    assert "h_mae" not in measurements([dict(v, truth=None)])


def test_paired_unit_is_history():
    r = diffci([0, 3, 2], [1, 3, 0], 23)
    assert (r["less"], r["tie"], r["more"]) == (1, 1, 1)
    assert np.isclose(r["diff"], 1 / 3)


def test_paired_release():
    import csv
    from collections import Counter
    import hashlib
    import json
    from pathlib import Path
    from zipfile import ZipFile

    root = Path(__file__).resolve().parents[1]
    preset = json.loads(
        (root / "config/experiments/presets/paper_b_relaxation.json").read_text()
    )
    with ZipFile(root / preset["archive"]) as z:
        manifest = json.loads(z.read("manifest.json"))
        assert manifest["preset"] == preset
        for name, key in manifest["inputs"].items():
            assert hashlib.sha256(z.read(name)).hexdigest() == key
        assert len(json.loads(z.read("native.json"))) == manifest["native_added"] == 13
        keys = [k for k in z.namelist() if k.startswith("policy/")]
        assert len(keys) == 92
        for k in keys:
            for d in json.loads(z.read(k))["decisions"].values():
                assert "gap" not in d
                assert (
                    len(set(map(tuple, d["calls"])))
                    == d["search_q"] + d["confirm_q"]
                    <= 32
                )

        def rows(name):
            return list(
                csv.DictReader(z.read(name + ".csv").decode("utf-8-sig").splitlines())
            )

        forecasts = [
            r
            for r in rows("prediction")
            if r["ledger"] == "anchor" and r["subset"] == "all" and r["channel"] == "H"
        ]
        assert len(forecasts) == 92
        assert all((r["track"] == "n15") == bool(r["h_mae"]) for r in forecasts)
        assert sum(int(r["n"]) for r in forecasts if r["track"] == "n15") == 6389
        assert (
            sum(float(r["h_width"]) < float(r["g_width"]) - 1e-8 for r in forecasts)
            == 72
        )
        scored = rows("decision")
        assert len(scored) == 276
        assert Counter(
            (r["method"], r["track"]) for r in scored if r["EIR"] == "1"
        ) == {
            ("archived", "n15"): 6,
            ("hier", "n15"): 6,
            ("global", "n15"): 4,
            ("archived", "n00"): 5,
            ("hier", "n00"): 5,
            ("global", "n00"): 6,
        }
        panel = rows("pool")
        by_key = {(r["history_id"], r["w"], r["method"]): r for r in panel}
        assert len(by_key) == 46 * 32 * 3
        extra = [
            r
            for r in panel
            if r["method"] == "archived"
            and r["action"] != "u0"
            and by_key[r["history_id"], r["w"], "global"]["action"] == "u0"
        ]
        assert (
            len(extra),
            sum(int(r["EIR"]) for r in extra),
            sum(int(r["HAIR"]) for r in extra),
        ) == (48, 44, 4)
        assert all(
            r["viol"] == "0" and float(r["rdr"]) < 0 for r in extra if r["HAIR"] == "1"
        )
