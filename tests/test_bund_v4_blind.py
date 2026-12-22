"""Synthetic public pools, synthetic search cells and static scene inputs only."""

import json
from pathlib import Path
from types import SimpleNamespace

import pytest

from crowd_control_agent.cli import main
from crowd_control_agent.experiments import track_a_v4_blind_bund as blind
from crowd_control_agent.experiments.track_a import bund, phase3_core as core
from crowd_control_agent.methods.assessment.paper_b_v2 import physres_v4 as v4
from crowd_control_agent.methods.assessment.paper_b_v2.rkhs_socp_v4 import split_margin
from crowd_control_agent.provenance import digest, read, sha, write

ROOT = Path(__file__).resolve().parents[1]
PRESETS = ROOT / "config/experiments/presets"
FLOW = "rolling_flow"
SEARCH = PRESETS / "bund_ta_val_v4_search.json"
MONITORS = read(ROOT / read(SEARCH)["freeze_config"])["scenes"]["bund"]["facility_registry"]


def test_real_preset_plan():
    plan = blind.command(SimpleNamespace(workspace=ROOT, stage="plan"), read(SEARCH))
    assert plan["native_runs"] == 0 and plan["cache_only"] is True
    assert plan["histories"] == 24
    assert plan["calibrated_radius"] == pytest.approx(0.9911818381676094)
    assert plan["addendum_sha256"] == "9ca3f3ae7a00340fc3bee07a8d258e015b7794627379bd9b30a49c4bb7ae19ff"


@pytest.fixture
def setup(tmp_path):
    cfg = read(SEARCH)
    doc = read(ROOT / cfg["freeze_config"])
    doc["scenes"]["bund"]["expected_histories"] = 1
    source = tmp_path / "source.txt"
    source.write_text("registered")
    doc["frozen_sources"] = {str(source): sha(source)}
    path = tmp_path / "freeze_v2.json"
    write(path, doc)
    cfg.update(freeze_config=str(path), expected_freeze_sha256=sha(path))
    addendum = read(ROOT / cfg["addendum_config"])
    addendum["source_freeze_v2_sha256"] = sha(path)
    extra = tmp_path / "addendum.json"
    write(extra, addendum)
    cfg.update(addendum_config=str(extra), expected_addendum_sha256=sha(extra))
    args = SimpleNamespace(workspace=ROOT, stage="plan", reference=tmp_path / "synthetic", out=tmp_path / "out")
    return args, cfg, doc


@pytest.mark.parametrize("stage", ["evaluate", "run", "score", "verify", "register"])
def test_no_release(stage):
    with pytest.raises(ValueError, match="Gate 5"):
        blind.command(SimpleNamespace(stage=stage), {})


def test_plan_and_tamper(setup, tmp_path):
    args, cfg, doc = setup
    assert blind.command(args, cfg)["native_runs"] == 0
    for bad in ([], [12, 32], [32, 32], [32.], [13]):
        with pytest.raises(ValueError, match="budget"):
            blind.command(args, dict(cfg, budgets=bad))
    for bad in ([], ["n00", "n00"], ["n05"]):
        with pytest.raises(ValueError, match="tracks"):
            blind.command(args, dict(cfg, tracks=bad))
    for bad in (dict(methods=[]), dict(methods=["A4a", {}]), dict(scene="lkf"), dict(benchmark="other"),
                {blind.COUNTERS[0]: True}, {blind.COUNTERS[1]: -1}, {blind.COUNTERS[2]: 1.5}):
        with pytest.raises(ValueError):
            blind.command(args, dict(cfg, **bad))
    for workers in (False, 0, 1.5):
        with pytest.raises(ValueError, match="workers"):
            blind.command(SimpleNamespace(**vars(args), workers=workers), cfg)
    args.config = tmp_path / "overlay.json"
    for bad in (dict(scene="itw"), dict(methods=["unknown"]), dict(methods=["A5o", "A5o"]),
                dict(methods=[dict(label="A4a", method_id=v4.METHOD_ID, variant="A5o")])):
        write(args.config, bad)
        with pytest.raises(ValueError):
            blind.command(args, cfg)
    write(args.config, dict(methods=doc["methods"]["incremental_suite"][:1], budgets=[64, 12]))
    assert blind.command(args, cfg)["preset"]["budgets"] == [64, 12]
    with pytest.raises(ValueError, match="V4 freeze"):
        blind.command(args, dict(cfg, expected_freeze_sha256="0"*64))
    for bad in ("0"*64, "A"*64, None):
        with pytest.raises(ValueError, match="addendum"):
            blind.command(args, dict(cfg, expected_addendum_sha256=bad))
    path = Path(cfg["addendum_config"])
    original = read(path)
    attestation = original["holdout_blind_attestation"]
    for change in (dict(schema="other"), dict(scene="lkf"), dict(scene_id="other"),
                   dict(source_freeze_v1_sha256=""), dict(source_freeze_v2_sha256=""),
                   dict(monitors_and_actions={"soft": ["spillback_people"]}),
                   *(dict(calibrated_radius=r) for r in (0, -1, True, "1", None)),
                   *(dict(holdout_blind_attestation={**attestation, k: True}) for k in
                     ("bund_validation_or_truth_viewed", "gate5_released_for_holdout"))):
        write(path, dict(original, **change))
        with pytest.raises(ValueError, match="schema|scene|freeze|soft|radius|attestation"):
            blind.command(args, dict(cfg, expected_addendum_sha256=sha(path)))
    with pytest.raises(ValueError, match="Changed Bund addendum"):
        blind.command(args, cfg)
    (tmp_path / "source.txt").write_text("tamper")
    with pytest.raises(ValueError, match="frozen source"):
        blind.command(args, cfg)
    Path(cfg["freeze_config"]).write_text("{}")
    with pytest.raises(ValueError, match="V4 freeze"):
        blind.command(args, cfg)


def test_output_isolation(setup):
    args, cfg, _ = setup
    args.stage = "collect"
    for args.out in (args.reference / "nested", ROOT / "native_banks" / "synthetic_out"):
        with pytest.raises(ValueError, match="Separate"):
            blind.command(args, cfg)
    args.out = None
    with pytest.raises(ValueError, match="Supply"):
        blind.command(args, cfg)


@pytest.fixture
def bank(setup, monkeypatch):
    args, cfg, doc = setup
    args.stage = "collect"
    p = read(PRESETS / "bund_ta_val_search.json")
    protocol = read(ROOT / p["protocol"])
    rows = bund.common.validate_and_enroll(read(ROOT / p["histories_file"]), protocol,
                                          active_splits=("validation",))["splits"]["validation"]
    monkeypatch.setattr(core.Stage, "pool_size", property(lambda self: 3))
    bounds = protocol["feature_bounds"]
    worlds = [dict(state={k: lo + (hi-lo)*i/4 for k, (lo, hi) in bounds.items()}, distance=i)
              for i in range(1, 4)]
    folder = args.reference / "bund_ta_val"
    for i, h in enumerate(rows):
        pool = dict(worlds=worlds) if not i else dict(worlds=[], status="severe_mismatch")
        write(folder / "pools" / (h["id"] + ".json"),
              dict(split="validation", history_id=h["id"], source_stratum="low", pool=pool, pool_clean=pool,
                   calibration=dict(feature_bounds=bounds), released_samples=[], released_samples_clean=[]))
    reg = dict(core.provenance(ROOT, p, 1), pools_sha256=digest(core.manifest(folder, ("pools",))))
    write(args.reference / "bund_ta_val_search/cache_registration.json", reg)
    return args, cfg, doc


def synthetic_cell(self, key):
    margins = {FLOW: .2, "density_duration_s": -.4, "spillback_people": -.5}
    records = []
    for group in MONITORS:
        metric = group["metric"]
        threshold = group.get("threshold", 100)
        v = margins[metric]
        for facility in group["facilities"]:
            records.append(dict(facility=facility, metric=metric, threshold=threshold, value=threshold*(1+v),
                                grid_complete=True, exceedance=v > 0, max_continuous_s=35 if v > 0 else 0,
                                cumulative_s=40 if v > 0 else 0))
    assert len(records) == 31
    values = {r["facility"]+"::"+r["metric"]: margins[r["metric"]] for r in records}
    cell = dict(core.cell_dict(key), score=dict(J=100, effective=True), signed_margin=.2,
                facility_margins=values, facility_summaries=records,
                sim_wall_s=1., cell_sha256=digest(key))
    assert split_margin(core.cache_result(cell), (FLOW,)) == (-.4, .2)
    return cell


def test_replay_explicit_u0_and_determinism(bank, monkeypatch):
    args, cfg, doc = bank
    cfg.update(budgets=[32, 12], tracks=["n15"])
    monkeypatch.setattr(core.CacheOnlyBackend, "load", synthetic_cell)
    predict = bund.BundSceneAdapter.predict_macro
    calls = []

    def macro(self, t, w, a):
        calls.append((w.world_id, a))
        y = predict(self, t, w, a)
        assert y.facility_margins and len(split_margin(y, (FLOW,), macro=True)) == 2
        return y

    monkeypatch.setattr(bund.BundSceneAdapter, "predict_macro", macro)
    assert not bund.driver().paired_cost
    result = blind.command(args, cfg)
    assert len(calls) == len(set(calls)) == 3 * 6
    assert result == read(args.out / "collect.json") == blind.command(args, cfg)
    assert result["missing"] == 0 and result["search_stream_only"] and result["native_runs"] == 0
    assert result["cert_order_leaks"] == result["eval_order_leaks"] == 0
    assert set(result) == {"methods", "manifest", "missing", "native_runs", "addendum_sha256", *blind.AUDIT, *blind.COUNTERS,
                           "wp2_scene_cap", "wp2_quota_limit", "global_quota_limit", "projected_wp2_scene",
                           "projected_wp2_total", "projected_global", "within_quota"}
    assert len(result["methods"]) == 8
    for report in result["methods"]:
        assert set(report) == {"label", "budget", "tag", "completed", "sealed", "missing", "seal_sha256"}
        assert report["sealed"] and report["completed"] == 1
        path = args.out / "seals_v4/bund" / f"B{report['budget']}/n15" / (report["label"] + ".seal.json")
        seal = core.checked(read(path), "seal_sha256")
        assert report["seal_sha256"] == seal["seal_sha256"]
        assert seal["addendum_sha256"] == result["addendum_sha256"] == cfg["expected_addendum_sha256"]
        decision, = seal["decisions"]
        assert decision["queries_used"] == len(decision["paid_keys"]) <= report["budget"]
        assert any(a == "u0" for _, a, _ in decision["paid_keys"])
    for folder in (args.reference, args.out):
        assert not list(folder.rglob("seals")) and not list(folder.rglob("b5_missing_cells.json"))
    seal["decisions"][0]["queries_used"] += 1
    seal.pop("seal_sha256")
    write(path, core.sealed(seal, "seal_sha256"))
    with pytest.raises(ValueError, match="Non-deterministic"):
        blind.command(args, cfg)


@pytest.mark.parametrize("counter,limit", list(zip(blind.COUNTERS, [2000, 4000, 12000])))
def test_miss_quota_and_dedup(bank, counter, limit):
    args, cfg, doc = bank
    cfg.update(methods=["B3-Mitig"], budgets=[32, 16], tracks=["n15"])
    cfg[counter] = limit
    with pytest.raises(ValueError, match="quota exceeded"):
        blind.command(args, cfg)
    result = read(args.out / "collect.json")
    assert not result["within_quota"] and result["missing"] == 1
    manifest = args.out / "missing_cells_bund.json"
    assert Path(result["manifest"]) == manifest and len(read(manifest)) == 1
    assert all(report["missing"] == 1 for report in result["methods"])
    assert not any(r["sealed"] for r in result["methods"])
    cfg[counter] -= 1
    assert blind.command(args, cfg)["within_quota"]


def test_fill_preset_parity_and_plan(tmp_path):
    cfg = read(PRESETS / "bund_ta_val_v4_fill.json")
    old = read(PRESETS / "bund_ta_val_fill.json")
    assert cfg == dict(old, id="bund_ta_val_v4_fill",
                       missing_cells_file="native_banks/bund_ta_val_search/v4_missing_cells.json")
    # Redirect even plan-time path resolution to a synthetic destination.
    cfg.update(search_archive=str(tmp_path / "cache"), val_bank_archive=str(tmp_path / "pool"),
               missing_cells_file=str(tmp_path / "v4_missing_cells.json"))
    plan = bund.command(SimpleNamespace(stage="plan", workspace=ROOT, out=tmp_path, workers=1), cfg)
    assert plan["pool_size"] == 32 and plan["methods"] == []
    assert 0 < plan["longest_mmdb_path"] < 185


@pytest.mark.parametrize("override", ["assessment", "initializer", "policy", "dispatch_config", "frozen_workspace"])
def test_reject_overrides(setup, override):
    args, cfg, _ = setup
    setattr(args, override, "change")
    with pytest.raises(ValueError, match="override"):
        blind.command(args, cfg)


def test_cli_collect_and_truth_leak_guard(bank, monkeypatch, capsys):
    args, cfg, _ = bank
    cfg.update(methods=["B3-Mitig"])
    monkeypatch.setattr("crowd_control_agent.cli.read", lambda path: cfg)
    main(["collect", "--preset", cfg["id"], "--reference", str(args.reference), "--out", str(args.out)])
    assert json.loads(capsys.readouterr().out)["missing"] == 2
    path = next((args.reference / "bund_ta_val/pools").glob("*.json"))
    write(path, dict(read(path), truth_state={}))
    with pytest.raises(ValueError, match="truth leak"):
        blind.command(args, cfg)
