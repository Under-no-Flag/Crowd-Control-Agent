"""Synthetic public pools, synthetic search cells and static scene inputs only."""

import json
from dataclasses import asdict
from pathlib import Path
from types import SimpleNamespace

import pytest

from crowd_control_agent.cli import main
from crowd_control_agent.experiments import track_a_v4_blind as blind
from crowd_control_agent.experiments.track_a import lkf, phase3_core as core
from crowd_control_agent.methods.assessment.paper_b_v2 import physres_v4 as v4
from crowd_control_agent.methods.assessment.paper_b_v2.query_ledger import PricedQueryLedger
from crowd_control_agent.methods.assessment.paper_b_v2.rkhs_socp_v4 import outcome, split_margin
from crowd_control_agent.provenance import digest, read, sha, write
from test_paper_b_v22 import task
from test_v4_replay import RULE, SOFT, row

ROOT = Path(__file__).resolve().parents[1]
PRESETS = ROOT / "config/experiments/presets"
FLOW = "rolling_flow_people_min_m"
BUDGETS = [96, 64, 48, 32, 24, 16, 12]


def test_monitor_direction():
    monitor = dict(metric="low_speed_m_s", facility="gate", value=.3, threshold=.5, grid_complete=True,
                   exceedance=True, cumulative_s=40, max_continuous_s=35)
    sample = SimpleNamespace(facility_summaries=[monitor], safe=False, J=10, effective=True)
    assert outcome(sample).events["gate::low_speed_m_s"][0] == pytest.approx(.4)
    monitor["below"] = False
    assert outcome(sample).events["gate::low_speed_m_s"][0] == 0
    monitor["below"] = 1
    with pytest.raises(ValueError, match="Bad monitor direction"):
        outcome(sample)


def active():
    return v4.PhysResActiveV4("A4a", SOFT, RULE, 1., (6, 3), (.5, 1/3))


@pytest.mark.parametrize("budget", BUDGETS)
@pytest.mark.parametrize("orders", [1, 2])
@pytest.mark.parametrize("force_fallback", [False, True])
def test_reserve(budget, orders, force_fallback, monkeypatch):
    t = task(budget, n=3, seeds=(11, 22, 33)[:1 + orders])
    calls = []

    def query(h, w, a, s):
        assert s in t.search_seeds and s not in (88, 99)
        calls.append((w, a, s))
        return row(.1)

    adapter = SimpleNamespace(predict_macro=lambda *args: row(.1))
    if force_fallback:
        monkeypatch.setattr(v4, "designs", lambda *args, **kwargs: [])
    result = active()(t, adapter, PricedQueryLedger(t, query))
    assert len(set(calls)) == len(calls) == result.queries_used <= budget
    if force_fallback:
        assert result.queries_used <= budget - 4 * orders
    assert result.diagnostics["trace"]
    for used, reserve, block, *_ in result.diagnostics["trace"]:
        assert used + len(block) + reserve <= budget
        if force_fallback:
            assert reserve == 4 * orders


@pytest.mark.parametrize("budget", [0, 11, 12., True])
def test_invalid_budget(budget):
    with pytest.raises(ValueError):
        active()(SimpleNamespace(search_seeds=(1, 2), budget=budget), None, None)


def test_tails_checked_before_billing(monkeypatch):
    monkeypatch.setattr(v4, "_tails", lambda model: range(5))
    with pytest.raises(ValueError, match="Insufficient budget"):
        active()(task(12, n=5, seeds=(11, 22, 33)), SimpleNamespace(predict_macro=lambda *a: row(.1)), None)


@pytest.fixture
def setup(tmp_path):
    cfg = read(PRESETS / "lkf_ta_val_v4_search.json")
    source = tmp_path / "source.txt"
    source.write_text("registered")
    suite = [dict(label=k, method_id=v) for k, v in blind.BASELINES.items()]
    suite += [dict(label=k, method_id=v4.METHOD_ID, variant=k) for k in ("A5o", "A4a")]
    doc = dict(source_freeze=dict(expected_sha256=core.EXPECTED), frozen_sources={str(source): sha(source)},
               evaluation_system={"modes": {"M-Mitig": asdict(RULE)}},
               scenes={"lkf": dict(soft=[FLOW], expected_histories=1, scene_id=lkf.TRACK_A)},
               methods=dict(incremental_suite=suite, v4_defaults=dict(focus_after=[6, 3], focus_share=[.5, 1/3])),
               calibrated_radii={lkf.TRACK_A: 1.},
               budget_and_confirmation_policy=dict(confirm_orders=2, budget_order=BUDGETS),
               quota_governance=dict(wp2_scene_cap={"lkf": 2000}, wp2_quota_limit=4000, global_quota_limit=12000))
    path = tmp_path / "freeze_v2.json"
    write(path, doc)
    cfg.update(freeze_config=str(path), expected_freeze_sha256=sha(path))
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
    (tmp_path / "source.txt").write_text("tamper")
    with pytest.raises(ValueError, match="frozen source"):
        blind.command(args, cfg)


def test_radius_and_output(setup):
    args, cfg, doc = setup
    doc["calibrated_radii"][lkf.TRACK_A] = None
    with pytest.raises(ValueError, match="Uncalibrated"):
        blind._methods(cfg, doc)
    args.stage, args.out = "collect", args.reference / "nested"
    with pytest.raises(ValueError, match="Separate"):
        blind.command(args, cfg)


@pytest.fixture
def bank(setup, monkeypatch):
    args, cfg, doc = setup
    args.stage = "collect"
    p = read(PRESETS / "lkf_ta_val_search.json")
    protocol = read(ROOT / p["protocol"])
    rows = lkf.common.validate_and_enroll(read(ROOT / p["histories_file"]), protocol,
                                          active_splits=("validation",))["splits"]["validation"]
    monkeypatch.setattr(core.Stage, "pool_size", property(lambda self: 3))
    bounds = protocol["feature_bounds"]
    worlds = [dict(state={k: lo + (hi-lo)*i/4 for k, (lo, hi) in bounds.items()}, distance=i)
              for i in range(1, 4)]
    folder = args.reference / "lkf_ta_val"
    for i, h in enumerate(rows):
        pool = dict(worlds=worlds) if not i else dict(worlds=[], status="severe_mismatch")
        write(folder / "pools" / (h["id"] + ".json"),
              dict(split="validation", history_id=h["id"], source_stratum="low", pool=pool, pool_clean=pool,
                   calibration=dict(feature_bounds=bounds), released_samples=[], released_samples_clean=[]))
    reg = dict(core.provenance(ROOT, p, 1), pools_sha256=digest(core.manifest(folder, ("pools",))))
    write(args.reference / "lkf_ta_val_search/cache_registration.json", reg)
    return args, cfg, doc


def synthetic_cell(self, key):
    margins = {FLOW: .2, "density_people_m2": -.4, "low_speed_m_s": -.3, "spillback_people": -.6}
    records = [dict(facility="gate", metric=k, threshold=1., value=1-v if k == "low_speed_m_s" else 1+v,
                    grid_complete=True, exceedance=v > 0, max_continuous_s=35, cumulative_s=40)
               for k, v in margins.items()]
    cell = dict(core.cell_dict(key), score=dict(J=100, effective=True), signed_margin=.2,
                facility_margins={"gate::"+k: v for k, v in margins.items()}, facility_summaries=records,
                sim_wall_s=1., cell_sha256=digest(key))
    assert split_margin(core.cache_result(cell), (FLOW,)) == (-.3, .2)
    return cell


def test_replay(bank, monkeypatch):
    args, cfg, doc = bank
    cfg.update(budgets=[32, 12], tracks=["n15"])
    monkeypatch.setattr(core.CacheOnlyBackend, "load", synthetic_cell)
    predict = lkf.LKFSceneAdapter.predict_macro
    calls = []

    def macro(self, t, w, a):
        calls.append((w.world_id, a))
        y = predict(self, t, w, a)
        assert y.facility_margins and len(split_margin(y, (FLOW,), macro=True)) == 2
        return y

    monkeypatch.setattr(lkf.LKFSceneAdapter, "predict_macro", macro)
    assert not lkf.driver().paired_cost
    result = blind.command(args, cfg)
    assert len(calls) == len(set(calls)) == 3 * 6
    assert result == read(args.out / "collect.json") == blind.command(args, cfg)
    assert result["missing"] == 0 and result["search_stream_only"] and result["native_runs"] == 0
    assert result["cert_order_leaks"] == result["eval_order_leaks"] == 0
    assert set(result) == {"methods", "manifest", "missing", "native_runs", *blind.AUDIT, *blind.COUNTERS,
                           "wp2_scene_cap", "wp2_quota_limit", "global_quota_limit", "projected_wp2_scene",
                           "projected_wp2_total", "projected_global", "within_quota"}
    assert len(result["methods"]) == 8
    for report in result["methods"]:
        assert set(report) == {"label", "budget", "tag", "completed", "sealed", "missing", "seal_sha256"}
        assert report["sealed"] and report["completed"] == 1
        path = args.out / "seals_v4/lkf" / f"B{report['budget']}/n15" / (report["label"] + ".seal.json")
        seal = core.checked(read(path), "seal_sha256")
        assert report["seal_sha256"] == seal["seal_sha256"]
        decision, = seal["decisions"]
        assert decision["queries_used"] == len(decision["paid_keys"]) <= report["budget"]
        assert any(a == "u0" for _, a, _ in decision["paid_keys"])
    assert not list(args.reference.rglob("seals")) and not list(args.reference.rglob("b5_missing_cells.json"))
    seal["decisions"][0]["queries_used"] += 1
    seal.pop("seal_sha256")
    write(path, core.sealed(seal, "seal_sha256"))
    with pytest.raises(ValueError, match="Non-deterministic"):
        blind.command(args, cfg)


@pytest.mark.parametrize("counter,limit", list(zip(blind.COUNTERS, [2000, 4000, 12000])))
def test_miss_quota(bank, counter, limit):
    args, cfg, doc = bank
    cfg.update(methods=["B3-Mitig"], budgets=[32, 16], tracks=["n15"])
    cfg[counter] = limit
    with pytest.raises(ValueError, match="quota exceeded"):
        blind.command(args, cfg)
    result = read(args.out / "collect.json")
    assert not result["within_quota"] and result["missing"] == 1
    assert len(read(args.out / "missing_cells_lkf.json")) == 1
    assert not any(r["sealed"] for r in result["methods"])
    cfg[counter] -= 1
    assert blind.command(args, cfg)["within_quota"]


def test_fill_plan(tmp_path):
    cfg = read(PRESETS / "lkf_ta_val_v4_fill.json")
    old = read(PRESETS / "lkf_ta_val_fill.json")
    assert cfg == dict(old, id="lkf_ta_val_v4_fill",
                       missing_cells_file="native_banks/lkf_ta_val_search/v4_missing_cells.json")
    # Redirect even plan-time path resolution to a synthetic destination.
    cfg.update(search_archive=str(tmp_path / "cache"), val_bank_archive=str(tmp_path / "pool"),
               missing_cells_file=str(tmp_path / "v4_missing_cells.json"))
    plan = lkf.command(SimpleNamespace(stage="plan", workspace=ROOT, out=tmp_path, workers=1), cfg)
    assert plan["pool_size"] == 32 and plan["methods"] == []


@pytest.mark.parametrize("override", ["assessment", "initializer", "policy", "dispatch_config", "frozen_workspace"])
def test_reject_overrides(setup, override):
    args, cfg, _ = setup
    setattr(args, override, "change")
    with pytest.raises(ValueError, match="override"):
        blind.command(args, cfg)


def test_cli_reference(bank, monkeypatch, capsys):
    args, cfg, _ = bank
    cfg.update(methods=["B3-Mitig"])
    monkeypatch.setattr("crowd_control_agent.cli.read", lambda path: cfg)
    main(["collect", "--preset", cfg["id"], "--reference", str(args.reference), "--out", str(args.out)])
    assert json.loads(capsys.readouterr().out)["missing"] == 2


def test_public_pool_rejects_truth(bank):
    args, cfg, _ = bank
    path = next((args.reference / "lkf_ta_val/pools").glob("*.json"))
    write(path, dict(read(path), truth_state={}))
    with pytest.raises(ValueError, match="truth leak"):
        blind.command(args, cfg)


@pytest.mark.parametrize("paired,exists", [(False, False), (True, False), (True, True)])
def test_miss_pair_and_seed_slice(setup, monkeypatch, paired, exists):
    _, cfg, doc = setup
    ctx = SimpleNamespace(driver=SimpleNamespace(paired_cost=paired))
    macro = SimpleNamespace(public=task(seeds=tuple(range(8))))
    key = ("n15", "h", 0, "a", 0)
    base = (*key[:3], "u0", 0)
    loads = []

    def load(k):
        loads.append(k)
        return {} if exists else None

    def miss(ctx, backend, tag, active_task, spec, *args, **kwargs):
        assert len(active_task.search_seeds) == (3 if spec[1] == v4.METHOD_ID else 8)
        raise core._CacheMissError(key)

    monkeypatch.setattr(core, "run_decision", miss)
    for method in blind._methods(cfg, doc):
        _, missing = blind._replay(ctx, SimpleNamespace(load=load), None, "n15", macro, method, 32)
        assert missing == ({base, key} if paired and not exists else {key})
    assert loads == ([base] * 4 if paired else [])
