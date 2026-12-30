"""V5.1 acceptance with the sealed replay, synthetic tasks and isolated copies."""

import json
from dataclasses import FrozenInstanceError, asdict, replace
from pathlib import Path
from shutil import copyfile
from types import SimpleNamespace

import pytest

from crowd_control_agent.cli import main
from crowd_control_agent.config.registry import STEP0_PRESETS, builtins
from crowd_control_agent.evaluation import (
    paper_b_reporting as report,
    paper_b_step0 as step,
    paper_b_v5_1_freeze as archive,
)
from crowd_control_agent.experiments.stage25_selection import CONDITIONAL, _action
from crowd_control_agent.experiments.track_a.phase3_core import plain
from crowd_control_agent.methods.assessment.paper_b_v2 import (
    physres_v5 as v5,
    physres_v5_1 as v51,
    step0_sandbox,
    v5_gate,
)
from crowd_control_agent.methods.assessment.paper_b_v2.query_ledger import (
    PricedQueryLedger,
)
from crowd_control_agent.methods.assessment.paper_b_v2.registry import (
    build_method,
    builtin_method_registry,
)
from crowd_control_agent.provenance import digest, read, sha, write
from test_paper_b_step0 import ROOT, SETTINGS, T, candidate, row, sample
from test_paper_b_v5_gate import bank

PRESET = "paper_b_v5_1_champion_eval"
PROTOCOL = report.V5_1_FREEZE_RELPATH
MANIFEST_SHA256 = "1796ea569e28ffbb9ab3f5476a40800baaaf5d13544429226f3848b3cbe8bac0"
SOURCES = (
    Path("src/crowd_control_agent/methods/assessment/paper_b_v2/physres_v5_1.py"),
    Path("src/crowd_control_agent/experiments/stage25_selection.py"),
    Path("config/experiments/presets") / (PRESET + ".json"),
)
HINTS = {"x": ("gate", "people")}


def test_release_chain():
    result = report.validate_v5_1_freeze_alignment()
    assert result["upstream_v4"] == report.validate_freeze_alignment()
    assert result["upstream_v5"] == report.validate_v5_freeze_alignment()
    assert result["upstream_v4"]["freeze_sources_verified"] == 8
    assert result["upstream_v5"]["v5_sources_verified"] == 4
    assert result["v5_1_sources_verified"] == 3
    assert result["primary_method"]["internal_label"] == "V5.1"
    assert result["v5_1_freeze_sha256"] == sha(ROOT / PROTOCOL)
    assert result["sealed_archive_verified"] is True
    assert result["sealed_files_verified"] == 6
    assert result["sealed_archive_manifest_sha256"] == MANIFEST_SHA256
    doc = read(ROOT / PROTOCOL)
    assert doc["schema"] == "paper_b_v5_1_evaluation_and_method_freeze_v1"
    assert doc["frozen_date"] == "2026-12-27"
    assert doc["method_id"] == v51.METHOD_ID == "ours_physres_active_v5_1"
    assert doc["frozen_v5_1_sources"] == {p.as_posix(): sha(ROOT / p) for p in SOURCES}
    old = read(ROOT / report.V5_FREEZE_RELPATH)
    assert doc["champion_spec"] == dict(
        old["champion_spec"],
        variant="V5.1",
        fallback_rule_limit=2,
        fallback_rule_order="reverse_confirmation_distinct_box",
    )
    scope = doc["validation_scope_70h"]
    assert scope["sealed_archive_manifest"] == archive.MANIFEST.as_posix()
    assert scope["sealed_archive_manifest_sha256"] == MANIFEST_SHA256
    assert scope["scenes"] == {"fzm": 24, "itw": 22, "lkf": 24}
    assert scope["budgets"] == list(v51.BUDGETS) == sorted(step.core.BUDGETS)
    assert scope["variants"] == list(v51.ACTIVE) == ["V5.1", "V5.1a"]
    assert doc["prospective_blind_holdout"] == dict(
        scene="bund_v2",
        status="unopened_pending_rebuild",
        truth_viewed=False,
        calibration_or_validation_touched=False,
    )


def test_reporting_and_registries():
    doc = report.load_contract()
    keys = ("A5o", "V5", "V5a", "V5.1", "V5.1a", "V4-OneShot")
    assert read(ROOT / PROTOCOL)["reporting_methods_sha256"] == digest(
        {key: doc["methods"][key] for key in keys}
    )
    doc["methods"] = dict(reversed(doc["methods"].items()))
    assert report.canonical_method_id("PhysRes-Active", doc) == "A5o"
    assert report.canonical_method_id(v51.METHOD_ID, doc) == "V5.1"
    for new, old in zip(v51.ACTIVE, v5.ACTIVE, strict=True):
        assert report.canonical_method_id(f"{v51.METHOD_ID}:{new}", doc) == new
        for lang in ("en", "zh"):
            assert report.method_display_name(
                new, lang=lang
            ) == report.method_display_name(old, lang=lang)
        assert v51.VARIANTS[new] == v5_gate.VARIANTS[old]
    assert report.method_category("V5.1") == "primary_v5_1"
    assert report.method_category("V5.1a") == "ablation"
    assert v51.METHOD_ID not in builtin_method_registry().method_ids
    assert v51.METHOD_ID in builtin_method_registry(include_v5_1=True).method_ids
    spec = builtins().resolve("assessment", v51.METHOD_ID, T.scene_id)
    assert spec.version == "5.1" and spec.factory is v51.PhysResActiveV51
    assert spec.identity()["source_sha256"] == sha(ROOT / SOURCES[0])
    method = build_method(v51.METHOD_ID, **SETTINGS)
    assert method == v51.PhysResActiveV51("V5.1", **SETTINGS)
    with pytest.raises(FrozenInstanceError):
        method.variant = "V5.1a"
    for overrides in (
        dict(variant="V5"),
        dict(calibrated=0),
        dict(soft=[]),
        dict(focus_after=(1,)),
    ):
        with pytest.raises(ValueError):
            v51.PhysResActiveV51(**{**SETTINGS, **overrides})


@pytest.fixture
def checkout(tmp_path):
    for rel in (
        report.FREEZE_RELPATH,
        report.V5_FREEZE_RELPATH,
        PROTOCOL,
        report.CONTRACT_RELPATH,
        *read(ROOT / report.FREEZE_RELPATH)["frozen_sources"],
        *read(ROOT / report.V5_FREEZE_RELPATH)["frozen_v5_sources"],
        *SOURCES,
    ):
        path = tmp_path / rel
        path.parent.mkdir(parents=True, exist_ok=True)
        copyfile(ROOT / rel, path)
    return tmp_path


def test_source_only_checkout(checkout):
    result = report.validate_v5_1_freeze_alignment(checkout)
    assert result["sealed_archive_verified"] is False
    assert result["sealed_files_verified"] == 0
    assert result["sealed_archive_manifest_sha256"] is None
    (checkout / archive.ARCHIVE).mkdir(parents=True)
    with pytest.raises(AssertionError, match="manifest.json"):
        report.validate_v5_1_freeze_alignment(checkout)


@pytest.fixture
def replay(checkout):
    source = checkout / archive.SOURCE
    source.mkdir(parents=True)
    for name in archive.FILES:
        copyfile(ROOT / archive.ARCHIVE / name, source / name)
    return checkout


def test_archive_reproduction_and_tamper(replay):
    manifest = archive.seal_v5_1_70h_archive(replay)
    assert manifest == read(ROOT / archive.MANIFEST)
    assert manifest["unique_decisions"] == 70 * 7 * 2 * 2
    assert manifest["row_counts"] == {
        "histories.csv": 7840,
        "summary.csv": 448,
        "mcnemar.csv": 2240,
    }
    assert manifest["missing_histories"] == manifest["cache_misses"] == 0
    result = report.validate_v5_1_freeze_alignment(replay)
    assert result["sealed_archive_verified"] is True
    assert result["sealed_files_verified"] == 6
    assert result["sealed_archive_manifest_sha256"] == MANIFEST_SHA256
    with pytest.raises(FileExistsError):
        archive.seal_v5_1_70h_archive(replay)
    for name in (*archive.FILES, archive.MANIFEST.name):
        path = replay / archive.ARCHIVE / name
        original = (ROOT / archive.ARCHIVE / name).read_bytes()
        assert path.read_bytes() == original
        path.chmod(0o600)
        path.write_bytes(original + b"\n")
        with pytest.raises(AssertionError, match=name):
            report.validate_v5_1_freeze_alignment(replay)
        path.write_bytes(original)


def test_tampered_replay_cannot_be_sealed(replay):
    path = replay / archive.SOURCE / "report.md"
    path.write_bytes(path.read_bytes() + b"\n")
    with pytest.raises(ValueError, match="differs from the frozen V5.1 archive"):
        archive.seal_v5_1_70h_archive(replay)
    assert not (replay / archive.ARCHIVE).exists()


@pytest.mark.parametrize(
    "rel", [report.FREEZE_RELPATH, report.V5_FREEZE_RELPATH, PROTOCOL, *SOURCES]
)
def test_tampered_release(checkout, rel):
    path = checkout / rel
    path.write_bytes(path.read_bytes() + b"\n")
    with pytest.raises(AssertionError, match="SHA-256 mismatch"):
        report.validate_v5_1_freeze_alignment(checkout)


@pytest.mark.parametrize("label", v51.ACTIVE)
def test_tampered_alias(checkout, label):
    doc = report.load_contract(checkout)
    doc["methods"][label]["aliases"].clear()
    write(checkout / report.CONTRACT_RELPATH, doc)
    with pytest.raises(AssertionError, match="reporting contract"):
        report.validate_v5_1_freeze_alignment(checkout)


def outcome(h, w, a, seed):
    # Two overlapping windows with a common boundary region at 5 and 6.
    if a == "u0" or (a in ("a", "c", "e") and w < 7) or (a in ("b", "d") and w >= 5):
        return sample(a)
    return row(0.7, hard=0.4)


ADAPTER = SimpleNamespace(
    verifiable_feature_hints=HINTS,
    predict_macro=lambda t, w, a: outcome(t.history_id, w.world_id, a, 11),
)


@pytest.mark.parametrize("variant,base", tuple(zip(v51.ACTIVE, v5.ACTIVE)))
@pytest.mark.parametrize("budget", v51.BUDGETS)
def test_search_and_ledger_parity(variant, base, budget):
    task = replace(T, budget=budget)
    first, second = (PricedQueryLedger(task, outcome) for _ in range(2))
    frozen = v5_gate.decide, v5_gate.verify, v5_gate.deliver
    expected = v5.PhysResActiveV5(base, **SETTINGS)(task, ADAPTER, first)
    result = v51.PhysResActiveV51(variant, **SETTINGS)(task, ADAPTER, second)
    assert frozen == (v5_gate.decide, v5_gate.verify, v5_gate.deliver)
    assert first.call_log == second.call_log
    assert result.queries_used == expected.queries_used <= budget
    assert result.diagnostics == dict(expected.diagnostics, variant=variant)
    actual = plain(result)
    rule = actual["conditional_thresholds"]
    fallbacks = rule.pop("fallback_rules", []) if rule else []
    assert len(fallbacks) <= 1
    assert actual == plain(
        replace(expected, method_id=v51.METHOD_ID, diagnostics=result.diagnostics)
    )
    if budget == 48:
        assert result.diagnostics["search_queries"] == 40
        assert result.diagnostics["confirmation_queries"] == 8
        assert [
            a["action"] for a in result.diagnostics["attempts"] if a["status"] == "pass"
        ] == ["b", "c"]
        assert rule["action"] == "c" and fallbacks[0]["action"] == "b"
        assert set(rule) == set(fallbacks[0])
        for x, hit in [
            (5, ("c", True)),
            (6, ("c", True)),
            (7, ("b", True)),
            (11, ("b", True)),
            (12, ("u0", False)),
        ]:
            assert _action(plain(result), {"x": x}, CONDITIONAL) == hit
            assert _action(plain(result), {"x": x}, "仅直接下发") == ("u0", False)


def test_failed_upgrade_never_enters_the_rule_list():
    task = replace(T, budget=48)

    def veto(h, w, a, seed):
        if a == "c" and seed != 11:
            return row(0.7, hard=0.4)
        return outcome(h, w, a, seed)

    ledger = PricedQueryLedger(task, veto)
    result = v51.PhysResActiveV51(**SETTINGS)(task, ADAPTER, ledger)
    assert [a["status"] for a in result.diagnostics["attempts"]] == ["pass", "reject"]
    assert result.conditional_thresholds["action"] == "b"
    assert "fallback_rules" not in result.conditional_thresholds
    assert _action(plain(result), {"x": 1}, CONDITIONAL) == ("u0", False)


@pytest.mark.parametrize("name", v51.ACTIVE)
def test_cache_only_replay(name):
    task = replace(T, budget=48)
    keys = []

    def load(key):
        keys.append(key)
        _, h, w, a, seed = key
        y = outcome(h, w, a, seed)
        return dict(
            action=a,
            score=dict(J=y.J, effective=True),
            signed_margin=y.margin,
            facility_margins=y.facility_margins,
            facility_summaries=y.facility_summaries,
        )

    args = task, ADAPTER, "n15", load, SETTINGS
    old, trace = v5_gate.replay(*args, v51.VARIANTS[name])
    paid = keys.copy()
    keys.clear()
    current, diag = v51.replay(*args, name)
    assert (
        keys == paid
        and diag == trace
        and current["queries_used"] == old["queries_used"]
    )
    assert current["decision"]["method_id"] == v51.METHOD_ID
    assert _action(current["decision"], {"x": 7}, CONDITIONAL) == ("b", True)
    assert _action(old["decision"], {"x": 7}, CONDITIONAL) == ("u0", False)
    missing, diag = v51.replay(
        task, ADAPTER, "n15", lambda k: None, SETTINGS, v51.VARIANTS[name]
    )
    assert (
        missing is None
        and diag["missing_keys"] == paid[:1]
        and not diag["cache_closed"]
    )


def test_reconfirmation_and_direct_precedence():
    ledger = PricedQueryLedger(T, None)
    first = candidate("a", 7)
    second = candidate("b", 7)
    latest = replace(first, box={"x": (2, 8)}, worlds=tuple(range(2, 9)))
    confirmed = (first, second, replace(latest, grade="C2"), latest)
    assert v51.ordered_rules(confirmed) == (latest, second)
    assert v51.ordered_rules((first, latest)) == (latest, first)
    assert v51.ordered_rules((first, second)) == (second, first)
    decision = v51.deliver(T, ledger, HINTS, confirmed)
    primary = dict(decision.conditional_thresholds)
    fallback = primary.pop("fallback_rules")
    assert isinstance(fallback, tuple) and len(fallback) == 1
    for d, actual in ((latest, primary), (second, fallback[0])):
        assert (
            actual == step0_sandbox.deliver(T, ledger, HINTS, d).conditional_thresholds
        )
    assert (
        "fallback_rules"
        not in v51.deliver(T, ledger, HINTS, (latest, latest)).conditional_thresholds
    )
    for seq in (confirmed + (candidate("d"),), (candidate("d"),) + confirmed):
        direct = v51.deliver(T, ledger, HINTS, seq)
        assert direct.regime_estimate == "I" and direct.conditional_thresholds is None
        assert _action(plain(direct), {}, CONDITIONAL) == ("d", False)
    assert not ledger.call_log


def test_fallback_list_is_ordered_and_short_circuits():
    def rule(a, hi):
        return dict(action=a, thresholds={"x": (0, hi)})

    decision = dict(
        action="u0",
        conditional_thresholds=dict(
            rule("a", 1), fallback_rules=(rule("b", 2), rule("c", 3))
        ),
    )
    for x, expected in enumerate(("a", "b", "c", "u0"), start=1):
        assert _action(decision, {"x": x}, CONDITIONAL) == (expected, x < 4)
    assert _action(decision, {}, "仅直接下发") == ("u0", False)


@pytest.mark.parametrize(
    "budget,seeds",
    [(13, (11, 22, 33)), (32, (11, 22)), (32, (11, 11, 33)), (32, (11, 22, 99))],
)
def test_invalid_tasks_fail_before_queries(budget, seeds):
    task = SimpleNamespace(
        budget=budget, pool=T.pool, search_seeds=seeds, certification_seeds=(99,)
    )
    with pytest.raises(ValueError):
        v51.PhysResActiveV51(**SETTINGS)(task, None, None)
    with pytest.raises(ValueError):
        v51.replay(task, None, "n15", None, SETTINGS, "V5.1")


def test_wrong_ledger_or_gate():
    with pytest.raises(ValueError, match="ledger"):
        v51.PhysResActiveV51(**SETTINGS)(
            T, None, PricedQueryLedger(replace(T, budget=16), None)
        )
    with pytest.raises(ValueError, match="policy"):
        v51.replay(T, None, "n15", None, SETTINGS, v5_gate.VARIANTS["V5b"])


def test_cli_plan_and_preflight(checkout, capsys):
    assert STEP0_PRESETS[PRESET] == "v5_1_gate"
    main(["plan", "--preset", PRESET])
    plan = json.loads(capsys.readouterr().out)
    assert list(plan["variants"]) == ["V5.1a", "V5.1"]
    assert plan["variants"] == {k: asdict(v) for k, v in v51.VARIANTS.items()}
    assert plan["scenes"] == archive.SCENES and plan["budgets"] == list(
        step.core.BUDGETS
    )
    assert plan["v5_1_freeze_sha256"] == report.V5_1_FREEZE_SHA256
    assert plan["v5_1_sources_verified"] == 3 and plan["v5_sources_verified"] == 4
    assert plan["fallback_rule_limit"] == 2 and plan["new_simulations"] == 0
    (checkout / SOURCES[1]).write_bytes(b"changed")
    with pytest.raises(SystemExit) as exc:
        main(["evaluate", "--workspace", str(checkout), "--preset", PRESET])
    assert exc.value.code == 2 and "V5.1 freeze check failed" in capsys.readouterr().err


def test_synthetic_full_grid_and_seal(checkout, monkeypatch, capsys):
    """Stub physical inputs and decisions, run the real grid, export and seal."""
    # Recreate the pre-publication protocol only in the synthetic checkout.
    doc = read(checkout / PROTOCOL)
    doc["validation_scope_70h"]["sealed_archive_manifest_sha256"] = None
    write(checkout / PROTOCOL, doc)
    monkeypatch.setattr(report, "V5_1_FREEZE_SHA256", sha(checkout / PROTOCOL))

    for name in step.BATCHES + ["paper_b_stage25_selection"]:
        rel = Path("config/experiments/presets") / (name + ".json")
        copyfile(ROOT / rel, checkout / rel)
    for rel in (
        step.core.FREEZE,
        step.gate._preset(ROOT, step.BATCHES[0])["supplement_config"],
    ):
        copyfile(ROOT / rel, checkout / rel)

    def groups(root, ref, scene, backend, *args, **kwargs):
        rows = {
            h: dict(
                queries_used=0,
                paid_keys=[],
                decision=dict(action="u0", conditional_thresholds=None),
            )
            for t, h in backend.tasks
        }
        return {(t, b, "A5o"): rows for t in step.TRACKS for b in step.core.BUDGETS}

    def truth(ctx, tasks, spec, checks):
        arms = {a: [100, True, [], []] for a in spec["actions"]}
        orders = [dict(seed=i, actions=arms) for i in range(5)]
        return {h: ({}, orders) for h in ctx.histories}, {}

    calls = []

    def closed(task, adapter, tag, load, settings, policy):
        calls.append((tag, task.budget, policy.dead_arm))
        return (
            dict(
                queries_used=1, decision=dict(action="u0", conditional_thresholds=None)
            ),
            dict(
                queries_used=1,
                cache_closed=True,
                cache_misses=0,
                missing_keys=[],
                search_by_action={"u0": 1},
                confirmation_queries=0,
                attempts=[],
            ),
        )

    monkeypatch.setattr(step.blind, "_bank", bank)
    monkeypatch.setattr(step, "load_groups", groups)
    monkeypatch.setattr(step.gate, "_truth", truth)
    monkeypatch.setattr(
        step,
        "v51",
        SimpleNamespace(
            ACTIVE=v51.ACTIVE,
            VARIANTS=v51.VARIANTS,
            FALLBACK_RULE_LIMIT=2,
            replay=closed,
        ),
    )
    source = checkout / archive.SOURCE
    main(
        [
            "evaluate",
            "--workspace",
            str(checkout),
            "--preset",
            PRESET,
            "--out",
            str(source),
        ]
    )
    result = json.loads(capsys.readouterr().out)
    assert result["summary_rows"] == 448 and result["paired_tests"] == 2240
    assert len(calls) == 1960
    assert set(source.iterdir()) == {source / name for name in archive.FILES}
    missing = source / "missing_keys.json"
    original = missing.read_bytes()
    write(missing, {})
    with pytest.raises(ValueError, match="cache closure"):
        archive.seal_v5_1_70h_archive(checkout)
    assert not (checkout / archive.ARCHIVE).exists()
    missing.write_bytes(original)

    manifest = archive.seal_v5_1_70h_archive(checkout)
    assert manifest["schema"] == "paper_b_v5_1_sealed_70h_v1"
    assert manifest["frozen_date"] == "2026-12-27"
    assert manifest["unique_decisions"] == len(calls)
    assert manifest["row_counts"] == {
        "histories.csv": 7840,
        "summary.csv": 448,
        "mcnemar.csv": 2240,
    }
    assert manifest["files"] == {name: sha(source / name) for name in archive.FILES}
    with pytest.raises(FileExistsError):
        archive.seal_v5_1_70h_archive(checkout)
    with pytest.raises(AssertionError, match="pending"):
        report.validate_v5_1_freeze_alignment(checkout)

    # Pin the synthetic manifest in the same disposable checkout.
    doc["validation_scope_70h"]["sealed_archive_manifest_sha256"] = sha(
        checkout / archive.MANIFEST
    )
    write(checkout / PROTOCOL, doc)
    monkeypatch.setattr(report, "V5_1_FREEZE_SHA256", sha(checkout / PROTOCOL))
    aligned = report.validate_v5_1_freeze_alignment(checkout)
    assert aligned["sealed_archive_verified"] and aligned["sealed_files_verified"] == 6
