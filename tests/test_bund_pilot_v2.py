"""Non-native Phase V1 checks, including a synthetic sealed eight-arm panel."""
import ast
from collections import Counter
import csv
import json
from pathlib import Path
import runpy
import subprocess
import sys

import pytest

from crowd_control_agent.experiments.waterfront import pilot_v2 as pilot
from crowd_control_agent.provenance import digest, read, sha, write
from crowd_control_agent.simulation.waterfront import rules, rules_v2

ROOT = Path(__file__).resolve().parents[1]
PRESET = "bund_r4_v2_pilot_draft"
CFG = ROOT / "config/experiments/presets" / (PRESET + ".json")


@pytest.fixture(scope="module")
def matrix():
    ctx, screen = pilot.prepare(ROOT, read(CFG))
    return ctx, screen, dict(pilot.jobs(ctx))


def test_sdk_and_rules():
    for name in ("rules_v2.py", "native_sdk_v2.py"):
        ast.parse((Path(rules.__file__).parent / name).read_text(), feature_version=(3, 7))
    assert rules_v2.controlled is rules.controlled
    for ch in "NS456789":
        for side in (0, 1):
            states = [rules_v2.admission("split_ns60", ch, side, i/5) for i in range(3000)]
            if ch in "NS":
                assert sum(states) == (1500 if side == int(ch == "N") else 0)
                assert states == [side == int(ch == "N") and i % 300 < 150 for i in range(3000)]
            else:
                assert all(states)
            for t in (-180, -0.2, 600, 1500):
                assert rules_v2.admission("split_ns60", ch, side, t)
            for aid in rules_v2.ACTIONS_V2[:-1]:
                assert all(rules_v2.admission(aid, ch, side, t) == rules.admission(aid, ch, side, t)
                           for t in range(-180, 1501))


def test_worker_rejects_unsupported_egress_before_opening_model(monkeypatch, tmp_path):
    worker = Path(rules.__file__).parent / "native_sdk_v2.py"
    job = tmp_path / "gate1_job.json"
    write(job, dict(sdk_dir=str(worker.parent), downstream_egress_multiplier=0.75))
    monkeypatch.setenv("WATERFRONT_JOB", str(job))
    monkeypatch.setitem(sys.modules, "massmotion_11_0", object())
    monkeypatch.setattr(sys, "path", sys.path.copy())
    with pytest.raises(RuntimeError, match="NotImplementedError: downstream_egress_multiplier"):
        runpy.run_path(str(worker))
    assert read(tmp_path / "gate1_receipt.json")["success"] is False


def test_split_effective_requires_both_directions():
    for s, n in ((0, 0), (1, 0), (0, 1), (1, 1)):
        stats = dict(control_counts={"S0": s, "N1": n})
        assert pilot._effective_v2("split_ns60", stats, [], {}, {}) is bool(s and n)


def test_matrix_and_guidance(matrix):
    ctx, screen, work = matrix
    assert len(work) == 192
    assert max(len(pilot.b.backend.native_path(Path("D:/bund_v2/v1_plan_dry/t") / k / "people.mmdb"))
               for k in work) < 185
    assert max(screen["lag_m"].values()) / 1.25 + 330 < 600
    assert ctx.histories["v1_stair_coup_high"]["upper_blind_stock_people"] == 400
    for seed in ctx.seeds:
        ground, stocks = set(), {}
        for hid, cell in ctx.histories.items():
            group = [work[f"{hid}/{seed}/{a}"] for a in ctx.actions]
            stock = cell["upper_blind_stock_people"]
            assert len({job["population_sha256"] for job in group}) == 1
            for job in group:
                pre = [r for r in job["rows"] if r["at"] < 900]
                assert sum(r["kind"] == "upper" for r in pre) == stock
                assert all(r["at"] == 0 and r["release"] > 900 for r in pre if r["kind"] == "upper")
                public = [r for r in pre if r["kind"] != "upper"]
                assert Counter(r["group"] for r in public) == dict(east=135, west=135, north=27, south=27)
                assert digest(public) == job["preissue_ground_digest"]
                assert digest(pre) == job["prefix_roster_digest"]
                ground.add(digest(public))
                stocks.setdefault(stock, set()).add(digest(pre))
            post = [r for r in group[0]["rows"] if r["at"] >= 900]
            for direction in ("east", "west"):
                rows = [r for r in post if r["group"] == direction]
                assert len(rows) == cell[direction + "bound_people"]
                assert max(r["at"] for r in rows) < 900 + cell["crossing_window_s"] * 5
                if direction == "east":
                    assert [r["goal"] in pilot.UPPER_GOALS for r in rows] == [bool(i % 2) for i in range(len(rows))]
                else:
                    assert all(r["goal"] == "WT_west" for r in rows)
            lateral = [r["at"] for r in post if r["group"] in ("north", "south")]
            assert len(lateral) == round(180 * cell["promenade_lateral_multiplier"])
            assert 900 <= min(lateral) < 920 and 3880 <= max(lateral) < 3900
            assert group[3]["orders"] == {}
            orders = group[-1]["orders"]
            assert orders["west>WT_west"] == ["WT_aN"]
            assert all(orders["east>" + goal] == ["WT_bS"] for goal in pilot.UPPER_GOALS + pilot.LOWER_GOALS)
            assert {x for seq in orders.values() for x in seq} == {"WT_bS", "WT_aN"}
        assert len(ground) == 1
        assert {k: len(v) for k, v in stocks.items()} == {140: 1, 280: 1, 400: 1}


def test_capacity_offsets_and_isolation(matrix):
    ctx, _, _ = matrix
    base = dict(next(iter(ctx.histories.values())), upper_blind_stock_people=480)
    before = set()
    for offset in (-60, 60):
        cell = dict(base, peak_offset_s=offset, eastbound_upper_share=0.25,
                    promenade_lateral_multiplier=1.5 + offset/120)
        rows = pilot.population_v2(ctx.geometry["polys"], ctx.geometry["targets"], cell,
                                   ctx.preset["preissue_fixed"], ctx.seeds[0], ctx.protocol)
        assert len({tuple(r["xyz"]) for r in rows if r["kind"] == "upper"}) == 480
        before.add(digest([r for r in rows if r["at"] < 900]))
        for name, delay in (("east", max(-offset, 0)), ("west", max(offset, 0))):
            arm = [r for r in rows if r["at"] >= 900 and r["group"] == name]
            assert all(900 + 5*delay <= r["at"] < 900 + 5*(300+delay) for r in arm)
            if name == "east":
                assert sum(r["goal"] in pilot.UPPER_GOALS for r in arm) == len(arm)//4
    assert len(before) == 1


def test_cli(tmp_path):
    result = subprocess.run([sys.executable, "-m", "crowd_control_agent.cli", "plan", "--preset", PRESET,
                             "--out", str(tmp_path)], cwd=ROOT, capture_output=True, text=True, check=True)
    info = json.loads(result.stdout)
    assert [info[k] for k in ("cells", "actions", "seeds", "branches")] == [8, 8, 3, 192]
    assert info["max_native_path"] < 185


def test_prefix_failure_modes(matrix):
    ctx, _, work = matrix
    seen = dict(ground={}, rosters={}, packets={}, trajectories={})
    for key, job in work.items():
        stock = ctx.histories[key.split("/")[0]]["upper_blind_stock_people"]
        group = f"{job['seed']}/{stock}"
        rec = dict(preissue_ground_digest=job["preissue_ground_digest"],
                   prefix_roster_digest=job["prefix_roster_digest"], packet_sha256=f"packet/{group}",
                   receipt={"receipt": {"prefix_sha256": f"trajectory/{group}"}})
        pilot._check_prefixes(seen, ctx, key, job, rec)
    assert len(seen["ground"]) == 3
    assert len(seen["packets"]) == len(seen["trajectories"]) == 9
    assert seen["packets"].keys() == seen["trajectories"].keys()
    with pytest.raises(ValueError, match="camera packet"):
        pilot._check_prefixes(seen, ctx, key, job, dict(rec, packet_sha256="changed"))
    rec["receipt"]["receipt"]["prefix_sha256"] = "changed"
    with pytest.raises(ValueError, match="trajectory"):
        pilot._check_prefixes(seen, ctx, key, job, rec)


def test_synthetic_release_and_report(tmp_path):
    cfg = read(CFG)
    cfg[pilot.PHASE]["cells"] = cfg[pilot.PHASE]["cells"][:1]
    cfg[pilot.PHASE]["total_branches_planned"] = 24
    ctx, screen = pilot.prepare(ROOT, cfg)
    work = dict(pilot.jobs(ctx))
    execution = pilot._execution(ctx, screen, work, 24 if sys.platform == "linux" else 2)
    write(tmp_path / "execution.json", execution)
    spec = read(ROOT / pilot.timing.report.FREEZE_RELPATH)["scenes"]["bund"]
    facilities = [dict(facility=f, metric=r["metric"], exceedance=False, grid_complete=True)
                  for r in spec["facility_registry"] for f in r["facilities"]]
    events = [(1, "N", 1, -5, -1), (2, "N", 1, 1499, 3001), (3, "S", 0, 1500, 3000)]
    diagnostic = pilot.channel_diagnostics(events)
    assert diagnostic["N"]["occupancy_1hz_summary"]["at_600s"] == 1
    assert diagnostic["S"]["occupancy_1hz_summary"]["at_600s"] == 0
    assert diagnostic["N"]["crossing_time_s"]["max"] == 300.4
    for key, job in work.items():
        seed, aid = job["seed"], job["action"]["id"]
        folder = tmp_path / "t" / key
        folder.mkdir(parents=True)
        for name in pilot.PRODUCTS:
            (folder / name).write_bytes(b"synthetic")
        with (folder / "passages.csv").open("w", newline="") as f:
            csv.writer(f).writerows([["id", "channel", "side", "entry", "end"], *events])
        write(folder / "observations.json", {"seed": seed})
        products = {k: sha(folder / k) for k in pilot.PRODUCTS}
        native = dict(success=True, seed=seed, action=aid, simulation_threads=ctx.threads,
                      population_sha256=job["population_sha256"], native_database_sha256=products["people.mmdb"],
                      issues=[], anomalies={}, failed=0, max_mass_residual=0, remaining=0, outside=0,
                      born=len(job["rows"]), exits=len(job["rows"]), prefix_sha256=str(seed))
        receipt = dict(receipt=native, products=products, job_sha256=execution["jobs"][key],
                       process=dict(threads=ctx.threads, exit_code=0, affinity=dict(cpu=40, last_mask=[40])))
        record = dict(receipt=receipt, facilities=facilities, packet_sha256=digest({"seed": seed}),
                      score=dict(margin=0, effective=True, J=750 if aid == "split_ns60" else 1000),
                      channel_diagnostics=diagnostic, passages_sha256=sha(folder / "passages.csv"),
                      preissue_ground_digest=job["preissue_ground_digest"],
                      prefix_roster_digest=job["prefix_roster_digest"])
        path = tmp_path / "scores" / key / "result.json"
        write(path, record)
        write(path.with_suffix(".sha256"), sha(path))

    result = pilot.evaluate("evaluate", tmp_path, ctx, work, screen)
    assert list(result["feasible"].values()) == [["split_ns60"]]
    summary = read(tmp_path / "release.json")["summary"]
    assert summary["ruleset"] == "Tax-S/M-Mitig"
    assert summary["hurdles"] == {a: pilot.UNITS[a]*120 for a in ctx.actions[1:]}
    assert set(summary["fixed"]) == set(ctx.actions)
    assert not list(tmp_path.rglob("people.mmdb")) and not list(tmp_path.rglob("samples.bin"))
    (tmp_path / "cells.csv").unlink()
    relocated = {k: dict(j, model="other/model", sdk_dir="other/sdk",
                         simulation_threads=1 if ctx.threads == 8 else 8) for k, j in work.items()}
    assert pilot.evaluate("report", tmp_path, ctx, relocated, screen) == result
    for name, n in (("cells", 1), ("branches", 24), ("channel_diagnostics", 48)):
        with (tmp_path / (name + ".csv")).open(encoding="utf-8-sig") as f:
            assert len(list(csv.DictReader(f))) == n
    (folder / "passages.csv").write_text("changed")
    with pytest.raises(ValueError, match="Changed passages"):
        pilot.evaluate("verify", tmp_path, ctx, work, screen)

