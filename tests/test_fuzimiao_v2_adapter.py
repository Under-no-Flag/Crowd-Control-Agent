"""Pure Python B3 design, public inputs and multi-order replay regression tests."""

from math import isfinite
from pathlib import Path

import pytest

from crowd_control_agent.analysis import paper_b_v2_diagnostic as diagnostic
from crowd_control_agent.analysis import paper_b_v2_multi_order as multi
from crowd_control_agent.evaluation.lkf_replay import Episodes, QUALITY
from crowd_control_agent.experiments import fuzimiao_track_b as runner, track_b_regime_probe as probe
from crowd_control_agent.methods.assessment.paper_b_v2.adapters import (
    FuzimiaoSceneAdapter, load_fuzimiao_task_from_bank,
)
from crowd_control_agent.methods.assessment.paper_b_v2.contracts import REGIMES, SceneAdapter, WorldState
from crowd_control_agent.methods.assessment.paper_b_v2.deep_ens import _encode
from crowd_control_agent.provenance import digest, read, sha, write

ROOT = Path(__file__).resolve().parents[1]
PRESETS = ROOT / "config/experiments/presets"
PRESET = read(PRESETS / "fzm_6r3o.json")


def test_preset_design(monkeypatch):
    preset = probe.validate_preset(PRESET, adapter="fzm_v3")
    # The engine digest alone is host-dependent. No engine is needed in CI.
    monkeypatch.setenv("MM_CONSOLE", "unused-console")
    real_sha = runner.sha

    def input_hash(path):
        if path in (Path("unused-console"), runner.massmotion.CONSOLE):
            return preset["engine_sha256"]
        return real_sha(path)

    monkeypatch.setattr(runner, "sha", input_hash)
    plan = runner.design(ROOT, ROOT / "native_banks/fzm6/fzm_6r3o", preset)
    assert len(plan["people_mmdb_max_path"]) + 2 * plan["wine"] < 185
    assert probe.build_plan_summary(preset)["total_branches"] == 1296
    assert len(plan["candidates"]) == 18
    for k, base in enumerate(("r0", "r1", "r2", "r3", "r4a", "r4b")):
        group = plan["candidates"][3*k:3*k+3]
        assert [c["seed"] for c in group] == [241221, 241222, 241223]
        for order, c in enumerate(group):
            assert c["id"] == f"{base}_o{order}" and c["target_regime"] == REGIMES[k]
            assert [w["id"] for w in c["corner_states"]] == [f"w{i}" for i in range(12)]
            states = [w["state"] for w in c["corner_states"]]
            assert states == [w["state"] for w in group[0]["corner_states"]]
            assert len({digest(s) for s in states}) == 12


def test_macro_physics_and_conservative_screen():
    adapter = FuzimiaoSceneAdapter(root=ROOT)
    assert isinstance(adapter, SceneAdapter)

    def predict(q, share, arm):
        point = (q, share)
        w = WorldState("w0", dict(zip(adapter.feature_names, point)), point, 0.)
        outcome = adapter.predict_macro(None, w, arm)
        assert outcome.margin == max(outcome.facility_margins.values())
        assert isfinite(outcome.J) and outcome.J > 0
        return outcome

    assert predict(90, .42, "u1").J > predict(90, .42, "u2").J
    assert predict(90, .58, "u1").J < predict(90, .58, "u2").J
    assert predict(103, .76, "u2").facility_margins["wenyuan::rolling_flow"] > 0
    assert all(predict(88, .61, a).safe for a in adapter.actions[1:5])
    assert predict(192, .5, "u5").conservation_margin_lower_bound > 0
    light = next(c for c in read(PRESETS / "fzm_pool.json")["candidates"] if c["id"] == "light")
    for w in light["corner_states"]:
        assert predict(w["state"]["crossing_people_min"], w["state"]["south_share"],
                       "u5").conservation_margin_lower_bound is None


def _bank(root, count=6):
    adapter = FuzimiaoSceneAdapter()
    candidates = PRESET["candidates"][:count]
    plan = dict(preset={**PRESET, "candidates": candidates}, scene=adapter.scene, capacity=adapter.capacity,
                protocol=adapter.protocol, candidates=candidates, wine=False,
                formal_benchmark_allowed=False, included_in_main_denominator=False)
    write(root / "probe_plan.json", plan)
    pid = digest(plan)
    for c in candidates:
        cid = c["id"]
        obs = root / "observations" / f"{cid}.json"
        write(obs, dict(issue_time=300, observations=[dict(camera="west_staging", observed_at=285,
                                                           available_at=287, occupancy_people=c["seed"] % 10)]))
        for i, w in enumerate(c["corner_states"]):
            rows, scores, receipts = {}, {}, {}
            for j, arm in enumerate(adapter.actions):
                unsafe = (cid.startswith("r1") and j == 0) or (j == 5 and cid.endswith("o1"))
                episode = Episodes(1)
                if unsafe:
                    episode.add(1600, ("wende",))
                rows[arm] = [episode.row("wende", "rolling_flow", 76 if unsafe else 55, 75, 5, 300, 1290)]
                scores[arm] = dict(margin=int(unsafe), J=400 + j * 12 + i, effective=True)
                native = dict(success=True, sqlite_quick_check="ok", simulation_threads=8,
                              max_mass_residual=0, exit_errors=0, seed=c["seed"], action=arm,
                              public_observation_sha256=sha(obs), preissue_state_sha256=digest(cid))
                receipts[arm] = dict(receipt=native, process=dict(threads=8, exit_code=0,
                                                                 other_console_pids_at_start=[]))
            payload = dict(binding=probe._binding(pid, c, i, w), quality=dict.fromkeys(QUALITY, True),
                           scores=scores, facility_summaries=rows, receipts=receipts)
            write(probe._score_path(root, cid, i), dict(payload, content_sha256=digest(payload)))
    write(root / "probe_evaluation.json", probe._evaluate(root, plan, pid))
    return adapter


def test_replay_and_rejection(tmp_path):
    adapter = _bank(tmp_path, 18)
    histories, manifest = multi.load_fuzimiao_multi_order_bank(tmp_path, adapter)
    assert [h.task.history_id for h in histories] == [f"fzm-{r}" for r in ("r0", "r1", "r2", "r3", "r4a", "r4b")]
    h = histories[0]
    assert h.track == "B" and h.task.centre.world_id == "w0" and h.task.centre.distance == 0
    assert h.stochasticity["boundary_flip_count"] == 12
    assert h.outcomes[0]["w0"]["u0"].margin == pytest.approx(-20/75)
    assert len({w.feature_vector for hist in histories for w in hist.task.pool}) == 72
    train = multi._calibration_history(histories[1], histories[3])
    assert all(len(order) == 12 for order in train.outcomes)
    task = multi.MultiOrderReplay(h, 2, 1, 0).fold_task(12)
    assert task.observation.readings[0]["occupancy_people"] == 3
    assert len(_encode(task, task.centre, "u0", adapter.feature_bounds)) == 8
    result = multi.run_multi_order_evaluation(histories, adapter, manifest=manifest, budgets=(12,), enable_b5=False)
    assert result["branch_count"] == 1296 and len(result["folds"]) == 6
    assert result["native_simulations_launched"] == 0
    assert adapter.scene_id in multi.render_multi_order(result)
    assert {"u0", "B1", "B2", "B3@12", "B4@12", "B6@12", "B7@12", "Ours@12",
            "Ours-noPhys@12", "Ours-noConfirm@12", "Ours-noConfirm-noOCBA@12", "Oracle"} == set(result["method_results"])
    for method in result["method_results"].values():
        assert len(method["decisions"]) == 36
        assert all(row["track"] == "B" for row in method["decisions"])
    cell = probe._score_path(tmp_path, "r0_o0", 0)
    bad = read(cell)
    bad["scores"]["u0"]["J"] += 1
    write(cell, bad)
    with pytest.raises(ValueError, match="Changed"):
        multi.load_fuzimiao_multi_order_bank(tmp_path)
    write(tmp_path / "scores/extra.json", {})
    with pytest.raises(ValueError, match="score paths"):
        multi.load_fuzimiao_multi_order_bank(tmp_path)


def test_reject_late_observation_and_bad_quality(tmp_path):
    adapter = _bank(tmp_path)
    path = tmp_path / "observations/r0_o0.json"
    obs = read(path)
    obs["observations"][0]["available_at"] = 301
    write(path, obs)
    with pytest.raises(ValueError, match="release time"):
        load_fuzimiao_task_from_bank(tmp_path, "fzm-r0", adapter=adapter)
    obs["observations"][0]["available_at"] = 287
    write(path, obs)
    cell = probe._score_path(tmp_path, "r0_o0", 0)
    bad = read(cell)
    bad.pop("content_sha256")
    bad["quality"]["paired_inputs"] = False
    write(cell, dict(bad, content_sha256=digest(bad)))
    with pytest.raises(ValueError, match="quality"):
        multi.load_fuzimiao_multi_order_bank(tmp_path)


def test_multi_bank_cli_keeps_tracks_separate(tmp_path, monkeypatch):
    from test_paper_b_v2_multi_order import (
        _SyntheticMultiAdapter, _build_synthetic_multi_order_bank, _synthetic_task_loader,
    )

    a, b = tmp_path / "a", tmp_path / "b"
    _build_synthetic_multi_order_bank(a)
    _bank(b)
    resolve = diagnostic._resolve_bank_adapter
    run = multi.run_multi_order

    def resolve_test_scene(root, workspace):
        if root == a:
            return _SyntheticMultiAdapter(), _synthetic_task_loader
        return resolve(root, workspace)

    monkeypatch.setattr(diagnostic, "_resolve_bank_adapter", resolve_test_scene)
    monkeypatch.setattr(multi, "run_multi_order", lambda *args, **kw: run(*args, enable_b5=False, **kw))
    data, report = tmp_path / "report.json", tmp_path / "report.md"
    diagnostic.main(["--multi-order", "--bank", str(a), "--bank", str(b), "--budgets", "12",
                     "--data", str(data), "--report", str(report)])
    output = read(data)
    assert [s["track"] for s in output["summary"]] == ["A", "B"]
    assert all(sum(s["regimes"].values()) == s["histories"] for s in output["summary"])
    assert all(s["scene_id"] in report.read_text(encoding="utf8") for s in output["summary"])
    for summary, result in zip(output["summary"], output["banks"]):
        decisions = result["method_results"]["Ours@12"]["decisions"]
        assert {r["track"] for r in decisions} == {summary["track"]}
        assert summary["metrics"]["Ours@12"]["histories"] == len(decisions)
