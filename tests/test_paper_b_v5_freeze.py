"""V5 release checks on synthetic tasks and isolated copies of the pinned files."""

from dataclasses import FrozenInstanceError, replace
from pathlib import Path
from shutil import copyfile
from types import SimpleNamespace

import pytest

from crowd_control_agent.cli import main
from crowd_control_agent.config.registry import builtins
from crowd_control_agent.evaluation import paper_b_reporting as report
from crowd_control_agent.evaluation import paper_b_v5_freeze as archive
from crowd_control_agent.experiments.track_a.phase3_core import BUDGETS, plain
from crowd_control_agent.methods.assessment.paper_b_v2 import v5_gate
from crowd_control_agent.methods.assessment.paper_b_v2.physres_v5 import (
    ACTIVE,
    METHOD_ID,
    PhysResActiveV5,
)
from crowd_control_agent.methods.assessment.paper_b_v2.query_ledger import (
    PricedQueryLedger,
)
from crowd_control_agent.methods.assessment.paper_b_v2.registry import (
    build_method,
    builtin_method_registry,
)
from crowd_control_agent.provenance import read, sha, write
from test_paper_b_step0 import SETTINGS, T, sample
from test_paper_b_v22 import task
from test_v4_replay import row

ROOT = Path(__file__).resolve().parents[1]
METHODS = Path("src/crowd_control_agent/methods/assessment/paper_b_v2")
SOURCES = (
    METHODS / "physres_v5.py",
    METHODS / "v5_gate.py",
    METHODS / "step0_sandbox.py",
    Path("config/experiments/presets/paper_b_v5_champion_eval.json"),
)


def test_v5_freeze_chain():
    v4 = report.validate_freeze_alignment()
    assert v4["freeze_sources_verified"] == 8
    assert v4["primary_method"]["internal_label"] == "A5o"
    result = report.validate_v5_freeze_alignment()
    assert result["upstream_v4"] == v4
    assert result["upstream_v4_sha256"] == sha(ROOT / report.FREEZE_RELPATH)
    assert result["v5_sources_verified"] == 4
    assert result["primary_method"]["internal_label"] == "V5"
    doc = read(ROOT / report.V5_FREEZE_RELPATH)
    assert doc["schema"] == "paper_b_v5_evaluation_and_method_freeze_v1"
    assert doc["frozen_date"] == "2026-12-25"
    assert doc["method_id"] == METHOD_ID == "ours_physres_active_v5"
    assert doc["frozen_v5_sources"] == {p.as_posix(): sha(ROOT / p) for p in SOURCES}
    assert doc["champion_spec"] == {
        "variant": "V5",
        "min_box_support": 7,
        "dead_arm": True,
        "dead_arm_min_seed0_rejections": 2,
        "dead_arm_acquisition_factor": 0.25,
        "checkpoints_b32": [24],
        "checkpoints_b_gt_32": [24, 36, 48, 60, 76],
        "fwer_guard": False,
        "lock_c1": "none",
        "closed_loop_rkhs_assimilation": "feasibility_preserving",
    }
    scope = doc["validation_scope_70h"]
    assert scope["scenes"] == {"fzm": 24, "itw": 22, "lkf": 24}
    assert scope["total_histories"] == 70
    assert scope["budgets"] == sorted(BUDGETS)
    assert scope["tracks"] == ["n15", "n00"]
    assert scope["taxonomies"] == ["Tax-S", "Tax-H"]
    assert scope["cache_misses"] == scope["missing_histories"] == 0
    assert scope["sealed_archive_manifest"] == archive.MANIFEST.as_posix()
    assert doc["prospective_blind_holdout"] == {
        "scene": "bund_v2",
        "status": "unopened_pending_rebuild",
        "truth_viewed": False,
        "calibration_or_validation_touched": False,
    }


def test_reporting_names_and_unversioned_alias():
    contract = report.load_contract()
    contract["methods"] = dict(reversed(contract["methods"].items()))
    assert report.canonical_method_id("PhysRes-Active", contract) == "A5o"
    assert report.canonical_method_id(METHOD_ID) == "V5"
    assert report.canonical_method_id(f"{METHOD_ID}:V5a") == "V5a"
    for key, en, zh, category in (
        ("V5", "PhysRes-Active", "本文方法（PhysRes-Active）", "primary_v5"),
        ("V5a", "PhysRes-Active (No Dead-Arm)", "去除死臂降权", "ablation"),
        (
            "V4-OneShot",
            "PhysRes-Active (One-Shot Confirmation)",
            "单次终审（无闭环同化）",
            "ablation",
        ),
    ):
        assert report.method_display_name(key, lang="en") == en
        assert report.method_display_name(key, lang="zh") == zh
        assert report.method_category(key) == category


def test_registered_method_and_frozen_settings():
    assert ACTIVE == ("V5", "V5a")
    catalog = builtins()
    spec = catalog.resolve("assessment", METHOD_ID, T.scene_id)
    assert spec.factory is PhysResActiveV5
    assert spec.identity()["source_sha256"] == sha(ROOT / SOURCES[0])
    with pytest.raises(ValueError, match="Track A ledger"):
        catalog.resolve("assessment", METHOD_ID, "quays")
    settings = dict(soft=list(SETTINGS["soft"]), rule=SETTINGS["rule"], calibrated=1.0)
    method = build_method(METHOD_ID, **settings)
    settings["soft"].clear()
    assert method == PhysResActiveV5("V5", **SETTINGS)
    with pytest.raises(FrozenInstanceError):
        method.variant = "V5a"
    with pytest.raises(ValueError, match="variant"):
        PhysResActiveV5("V5h", **SETTINGS)
    registry = builtin_method_registry(include_v5=True)
    adapter = SimpleNamespace(
        scene_id=T.scene_id,
        actions=T.actions,
        hurdles=T.hurdles,
        feature_names=T.observation.feature_names,
        feature_bounds=T.observation.feature_bounds,
        verifiable_features=("x",),
        predict_macro=lambda t, w, a: sample(a),
        extract_feedback_signals=lambda t: {},
        build_verification_rule=lambda *args: None,
    )
    result = registry.run_method(
        METHOD_ID, T, adapter, lambda h, w, a, s: sample(a), **SETTINGS
    )
    assert result.method_id == METHOD_ID and result.diagnostics["variant"] == "V5"
    assert result.queries_used <= T.budget


@pytest.mark.parametrize("variant", ACTIVE)
@pytest.mark.parametrize(
    "budget,n,support,regime",
    [
        (12, 5, 5, "I"),
        (16, 12, 12, "I"),
        (24, 12, 0, None),
        (32, 12, 6, None),
        (32, 12, 7, "II"),
        (48, 12, 12, None),
        (64, 12, 8, "II"),
        (96, 12, 9, "II"),
    ],
)
def test_decide_parity(variant, budget, n, support, regime):
    original = task(budget, n=n, seeds=(11, 22, 33, 44))
    public = replace(
        original,
        search_seeds=(11, 22, 33),
        certification_seeds=(),
        tau_cond=min(1.0, 7 / n),
    )

    def outcome(h, w, a, s):
        # At B=48 all confirmation draws veto otherwise eligible interventions.
        if a != "u0" and (w >= support or (budget == 48 and s != 11)):
            return row(0.7, hard=0.4)
        return sample(a)

    def macro(t, w, a):
        assert t == public
        return outcome(t.history_id, w.world_id, a, 11)

    adapter = SimpleNamespace(
        verifiable_feature_hints={"x": ("gate", "people")}, predict_macro=macro
    )
    expected_ledger = PricedQueryLedger(public, outcome)
    diag = {"attempts": []}
    expected = v5_gate.decide(
        public, adapter, expected_ledger, SETTINGS, v5_gate.VARIANTS[variant], diag
    )
    ledger = PricedQueryLedger(original, outcome)
    result = PhysResActiveV5(variant, **SETTINGS)(original, adapter, ledger)
    d = result.diagnostics
    assert result == replace(expected, method_id=METHOD_ID, diagnostics=d)
    assert ledger.call_log == expected_ledger.call_log
    assert result.regime_estimate == regime
    assert plain(d["attempts"]) == plain(diag["attempts"])
    assert d["tau_cond"] == public.tau_cond and d["variant"] == variant
    assert d["search_seeds"] == (11,) and d["confirmation_seeds"] == (22, 33)
    keys = {r.key for r in ledger.call_log}
    assert len(keys) == result.queries_used == d["queries_used"] <= budget
    assert {s for _, _, s in keys} <= {11, 22, 33}
    assert d["search_queries"] == sum(d["search_by_action"].values())
    assert d["confirmation_queries"] == sum(s != 11 for _, _, s in keys)
    assert d["search_queries"] + d["confirmation_queries"] == len(keys)
    if regime == "II":
        assert result.conditional_thresholds["coverage"] == support / n
    if budget == 48:
        assert d["status"] == "reject" and len(d["attempts"]) > 1


def test_dead_arm_distinguishes_ablation():
    t = task(32, n=16, seeds=(11, 22, 33))
    adapter = SimpleNamespace(
        verifiable_features=("x",), predict_macro=lambda t, w, a: sample(a)
    )

    def outcome(h, w, a, s):
        return row(-0.1, 16) if a == "b" else sample(a)

    def purchases(variant):
        ledger = PricedQueryLedger(t, outcome)
        result = PhysResActiveV5(variant, **SETTINGS)(t, adapter, ledger)
        return result.diagnostics["search_by_action"]["b"]

    assert purchases("V5") < purchases("V5a")


@pytest.mark.parametrize("seeds", [(11, 22), (11, 11, 33), (11, 22, 99)])
def test_invalid_seeds_before_any_purchase(seeds):
    # Exercise the wrapper independently of BenchmarkTask's constructor checks.
    invalid = SimpleNamespace(
        search_seeds=seeds, certification_seeds=(99,), budget=32, pool=T.pool
    )
    with pytest.raises(ValueError, match="seeds"):
        PhysResActiveV5(**SETTINGS)(invalid, None, None)


def test_budget_rejected_before_any_purchase():
    method = PhysResActiveV5(**SETTINGS)
    ledger = PricedQueryLedger(T, None)
    with pytest.raises(ValueError, match="budget"):
        method(replace(T, budget=13), None, ledger)
    with pytest.raises(ValueError, match="ledger"):
        method(replace(T, budget=16), None, ledger)
    assert not ledger.call_log


@pytest.fixture
def checkout(tmp_path):
    # Only the protocol and its named dependencies, never a recursive workspace copy.
    v4 = read(ROOT / report.FREEZE_RELPATH)
    for rel in (
        report.FREEZE_RELPATH,
        report.V5_FREEZE_RELPATH,
        report.CONTRACT_RELPATH,
        *v4["frozen_sources"],
        *SOURCES,
    ):
        path = tmp_path / rel
        path.parent.mkdir(parents=True, exist_ok=True)
        copyfile(ROOT / rel, path)
    return tmp_path


def test_source_only_checkout(checkout):
    result = report.validate_v5_freeze_alignment(checkout)
    assert result["v5_sources_verified"] == 4
    assert (
        not result["sealed_archive_verified"] and result["sealed_files_verified"] == 0
    )
    (checkout / archive.ARCHIVE).mkdir(parents=True)
    with pytest.raises(AssertionError, match="manifest.json"):
        report.validate_v5_freeze_alignment(checkout)


@pytest.mark.parametrize(
    "rel", [report.FREEZE_RELPATH, report.V5_FREEZE_RELPATH, *SOURCES]
)
def test_tampered_freeze_or_source(checkout, rel):
    path = checkout / rel
    path.write_bytes(path.read_bytes() + b"\n")
    with pytest.raises(AssertionError, match="SHA-256 mismatch"):
        report.validate_v5_freeze_alignment(checkout)


def test_champion_plan_checks_the_release_before_loading_banks(checkout, capsys):
    path = checkout / SOURCES[0]
    path.write_bytes(path.read_bytes() + b"\n")
    with pytest.raises(SystemExit) as exc:
        main(
            [
                "plan",
                "--workspace",
                str(checkout),
                "--preset",
                "paper_b_v5_champion_eval",
            ]
        )
    assert exc.value.code == 2 and "V5 freeze check failed" in capsys.readouterr().err


@pytest.mark.parametrize("label", ["V5", "V5a", "V4-OneShot"])
def test_tampered_registration(checkout, label):
    contract = report.load_contract(checkout)
    contract["methods"].pop(label)
    write(checkout / report.CONTRACT_RELPATH, contract)
    with pytest.raises(AssertionError, match="reporting contract"):
        report.validate_v5_freeze_alignment(checkout)


@pytest.fixture
def replay(checkout):
    if not (ROOT / archive.ARCHIVE).exists():
        pytest.skip("Local sealed V5 archive unavailable")
    source = checkout / archive.SOURCE
    source.mkdir(parents=True)
    for name in archive.FILES:
        copyfile(ROOT / archive.ARCHIVE / name, source / name)
    return checkout


def test_archive_reproduction_and_tamper(replay):
    manifest = archive.seal_v5_70h_archive(replay)
    assert manifest == read(ROOT / archive.MANIFEST)
    assert manifest["unique_decisions"] == 70 * 7 * 2 * 2
    assert manifest["row_counts"] == {
        "histories.csv": 7840,
        "summary.csv": 448,
        "mcnemar.csv": 2240,
    }
    assert manifest["missing_histories"] == manifest["cache_misses"] == 0
    assert (
        manifest["upstream_v4_freeze"]["frozen_sources"]
        == read(ROOT / report.FREEZE_RELPATH)["frozen_sources"]
    )
    result = report.validate_v5_freeze_alignment(replay)
    assert result["sealed_archive_verified"] and result["sealed_files_verified"] == 6
    assert result["sealed_archive_manifest_sha256"] == sha(ROOT / archive.MANIFEST)
    with pytest.raises(FileExistsError):
        archive.seal_v5_70h_archive(replay)
    for name in (*archive.FILES, "manifest.json"):
        path = replay / archive.ARCHIVE / name
        assert path.read_bytes() == (ROOT / archive.ARCHIVE / name).read_bytes()
        path.chmod(0o600)
        path.write_bytes(path.read_bytes() + b"\n")
        with pytest.raises(AssertionError, match=name):
            report.validate_v5_freeze_alignment(replay)
        copyfile(ROOT / archive.ARCHIVE / name, path)


def test_unclosed_or_duplicate_panel_cannot_be_sealed(replay):
    source = replay / archive.SOURCE
    missing = read(source / "missing_keys.json")
    missing["all"]["union"]["count"] = 1
    write(source / "missing_keys.json", missing)
    with pytest.raises(ValueError, match="cache closure"):
        archive.seal_v5_70h_archive(replay)
    assert not (replay / archive.ARCHIVE).exists()
    copyfile(ROOT / archive.ARCHIVE / "missing_keys.json", source / "missing_keys.json")
    histories = source / "histories.csv"
    lines = histories.read_bytes().splitlines(keepends=True)
    lines[2] = lines[1]
    histories.write_bytes(b"".join(lines))
    with pytest.raises(ValueError, match="duplicate history"):
        archive.seal_v5_70h_archive(replay)
    assert not (replay / archive.ARCHIVE).exists()
