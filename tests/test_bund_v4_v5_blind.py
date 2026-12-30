"""Offline Bund V5 contracts. All replay cells and histories are synthetic."""

from dataclasses import replace
from itertools import product
import json
from types import SimpleNamespace

import pytest

from crowd_control_agent.cli import main
from crowd_control_agent.experiments import track_a_v5_blind_bund_v4 as blind
from crowd_control_agent.experiments.track_a import phase3_core as core
from crowd_control_agent.provenance import digest, read, sha, write
from test_paper_b_step0 import ROOT, T, candidate, sample

PRESETS = ROOT / "config/experiments/presets"
SEARCH = read(PRESETS / "bund_v4_ta_val_v5_search.json")
FILL = read(PRESETS / "bund_v4_ta_val_v5_fill.json")


def test_cli_plans(capsys):
    main(["plan", "--workspace", str(ROOT), "--preset", SEARCH["id"]])
    plan = json.loads(capsys.readouterr().out)
    assert plan["calibrated_radius"] == pytest.approx(0.3984301633908934)
    assert plan["native_runs"] == 0 and plan["cache_only"] and plan["histories"] == 24
    assert plan["variants"] == ["V5", "V5a"]
    assert plan["v5_freeze_sha256"] == sha(ROOT / SEARCH["v5_freeze_config"])
    main(["plan", "--workspace", str(ROOT), "--preset", FILL["id"]])
    fill = json.loads(capsys.readouterr().out)
    assert fill["stage_mode"] == "track_a_cache_fill" and 0 < fill["longest_mmdb_path"] < 185
    assert FILL == dict(read(PRESETS / "bund_v4_ta_val_fill.json"), id="bund_v4_ta_val_v5_fill",
                        missing_cells_file="native_banks/bund_v4_ta_val_search/v5_missing_cells.json")


@pytest.mark.parametrize("stage,override,error", [
    ("evaluate", {}, "Gate 5"),
    ("run", {}, "Gate 5"),
    ("plan", {"expected_v5_freeze_sha256": "0" * 64}, "Changed V5 freeze"),
    ("collect", {"expected_addendum_sha256": "0" * 64}, "Changed Bund addendum"),
    ("plan", {"variants": ["V5b"]}, "variants"),
    ("plan", {"variants": ["V5", "V5"]}, "variants"),
    ("plan", {"variants": []}, "variants"),
    ("plan", {"budgets": [24, 32]}, "budget order"),
    ("plan", {"budgets": [32, 32]}, "budget order"),
    ("plan", {"tracks": ["n30"]}, "tracks"),
    ("plan", {"cumulative_global_branches": 12001}, "quota exceeded"),
])
def test_fail_closed(stage, override, error):
    with pytest.raises(ValueError, match=error):
        blind.command(SimpleNamespace(stage=stage, workspace=ROOT), dict(SEARCH, **override))


def test_overlay(tmp_path):
    args = SimpleNamespace(stage="plan", workspace=ROOT, config=tmp_path / "overlay.json")
    write(args.config, dict(methods=["V5"]))
    with pytest.raises(ValueError, match="overlay"):
        blind.command(args, SEARCH)
    write(args.config, dict(budgets=[32, 24, 48, 16, 64, 12, 96], tracks=["n00"], variants=["V5a"]))
    assert blind.command(args, SEARCH)["variants"] == ["V5a"]


def test_cli_collect_empty_synthetic_cache(tmp_path, capsys):
    """Exercise the Bund adapter and the real pool/registration reader without any native archive."""
    search = read(PRESETS / "bund_v4_ta_val_search.json")
    bounds = read(ROOT / search["protocol"])["feature_bounds"]
    histories = read(ROOT / search["histories_file"])["histories"]
    bank = tmp_path / "banks/bund_v4_ta_val"
    cache = tmp_path / "banks/bund_v4_ta_val_search"
    worlds = [dict(state={k: lo + (hi - lo) * i / 32 for k, (lo, hi) in bounds.items()}, distance=i)
              for i in range(32)]
    seeds = {}
    for h in histories:
        if h["split"] == "validation":
            hid = h["id"]
            seeds[hid] = h["search_seeds"][0]
            write(bank / "pools" / f"{hid}.json", dict(
                history_id=hid, split="validation", source_stratum="synthetic",
                pool=dict(worlds=worlds), pool_clean=dict(worlds=worlds),
                calibration=dict(feature_bounds=bounds), released_samples=[], released_samples_clean=[]))
    registration = dict(core.provenance(ROOT, search, 1), pools_sha256=digest(core.manifest(bank, ("pools",))))
    write(cache / "cache_registration.json", registration)
    main(["collect", "--preset", SEARCH["id"], "--workspace", str(ROOT), "--workers", "2",
          "--reference", str(bank.parent), "--out", str(tmp_path / "out")])
    report = json.loads(capsys.readouterr().out)
    assert report["registration_sha256"] == digest(registration) and report["native_runs"] == 0
    assert report["missing"] == 48 and report["within_quota"]
    assert all(k["seed"] == seeds[k["history_id"]] for k in read(report["manifest"]))
    assert list(cache.iterdir()) == [cache / "cache_registration.json"]


@pytest.fixture
def bank(monkeypatch, tmp_path):
    histories = {}
    tasks = {}
    for i in range(24):
        hid = f"synthetic-{i:02}"
        start = 100 * i
        history = dict(search_seeds=list(range(start + 10, start + 18)),
                       label_certification_seeds=[start + 20], final_evaluation_seeds=[start + 30])
        histories[hid] = history
        for tag in SEARCH["tracks"]:
            tasks[tag, hid] = replace(T, scene_id=SEARCH["scene_id"], history_id=hid,
                                      search_seeds=history["search_seeds"],
                                      certification_seeds=history["label_certification_seeds"])
    adapter = SimpleNamespace(scene_id=SEARCH["scene_id"], actions=T.actions, hurdles=T.hurdles,
                              feature_names=T.observation.feature_names, feature_bounds=T.observation.feature_bounds,
                              verifiable_feature_hints={"x": ("gate", "people")},
                              predict_macro=lambda t, w, a: sample(a))
    ctx = SimpleNamespace(adapter=adapter, driver=blind.bund.driver(), histories=histories)
    cache = SimpleNamespace(binding=digest(histories), misses=set(), queries=set(), closed=False)

    def get(key):
        tag, hid, _, action, seed = key
        seeds = histories[hid]["search_seeds"][:3]
        assert seed in seeds and (tag, hid) in tasks
        cache.queries.add(key)
        if not cache.closed and seed == seeds[2]:
            cache.misses.add(key)
            raise core._CacheMissError(key)
        y = sample(action)
        return dict(action=action, score=dict(J=y.J, effective=True), signed_margin=y.margin,
                    facility_margins=y.facility_margins, facility_summaries=y.facility_summaries,
                    sim_wall_s=0, cell_sha256=digest(key))

    cache.get = get
    monkeypatch.setattr(blind, "_bank", lambda *args: (ctx, cache, tasks))
    args = SimpleNamespace(stage="collect", workspace=ROOT, out=tmp_path / "out", reference=tmp_path / "bank")
    return args, ctx, cache, tasks


def test_frozen_replay_reserves_both_confirmation_seeds(bank):
    _, ctx, cache, tasks = bank
    frozen = blind._freeze(ROOT, SEARCH)
    methods = blind._methods(SEARCH, frozen, blind._addendum(ROOT, SEARCH, frozen))
    registry = blind.builtin_method_registry(include_v4=True, include_v5=True)
    (tag, hid), task = next(iter(tasks.items()))
    macro = blind._public_macro(ctx, hid, task)
    assert not macro.public.certification_seeds
    for method in methods:
        row, missing = blind._replay_v5(ctx, cache, registry, tag, macro, method, 32)
        assert not missing
        diag = row["decision"]["diagnostics"]
        assert diag["confirmation_seeds"] == list(task.search_seeds[1:3])
        assert {k[-1] for k in row["paid_keys"]} == set(task.search_seeds[:2])


def test_collect_s2_and_deterministic_seals(bank, monkeypatch):
    args, ctx, cache, _ = bank
    # Frozen V5 normally requires support >= 7. Inject only a six-world candidate
    # to exercise the real two-order purchase, ledger and cache-miss handling.
    monkeypatch.setattr(blind.physres_v5.v5_gate, "plans", lambda *args: iter([candidate(support=6)]))
    report = blind.command(args, SEARCH)
    manifest = args.out / "missing_cells_bund_v4_v5.json"
    assert report == read(args.out / "collect.json")
    assert report["within_quota"] and report["manifest_sha256"] == sha(manifest)
    assert report["missing"] == len(cache.misses) == 48
    assert sum(r["missing"] for r in report["methods"]) == 96
    assert read(manifest) == [core.cell_dict(k) for k in sorted(cache.misses)]
    assert all(k[-1] == ctx.histories[k[1]]["search_seeds"][2] for k in cache.misses)
    assert not (args.out / "seals_v5").exists()
    assert "decisions" not in report and blind.AUDIT.items() <= report.items()
    cache.closed = True
    sealed = blind.command(args, SEARCH)
    assert sealed["missing"] == 0 and read(manifest) == []
    assert len(sealed["methods"]) == 4 and all(r["sealed"] for r in sealed["methods"])
    for tag, variant in product(SEARCH["tracks"], SEARCH["variants"]):
        path = args.out / "seals_v5/bund_v4/B32" / tag / f"{variant}.seal.json"
        doc = core.checked(read(path), "seal_sha256")
        assert doc["registration_sha256"] == cache.binding
        for name in ("freeze_sha256", "v5_freeze_sha256", "addendum_sha256"):
            assert doc[name] == SEARCH["expected_" + name]
        assert blind.AUDIT.items() <= doc.items()
        assert doc["method"]["variant"] == variant and len(doc["decisions"]) == 24
        for row in doc["decisions"]:
            assert row["decision"]["method_id"] == "ours_physres_active_v5"
            assert blind.AUDIT.items() <= row.items()
            assert {k[-1] for k in row["paid_keys"]} == set(ctx.histories[row["history_id"]]["search_seeds"][:3])
    assert blind.command(args, SEARCH) == sealed
    cache.binding = "changed"
    with pytest.raises(ValueError, match="Non-deterministic replay"):
        blind.command(args, SEARCH)


def test_quota_includes_deduplicated_misses(bank):
    args, _, cache, _ = bank

    def miss(key):
        raise core._CacheMissError(key)

    cache.get = miss
    with pytest.raises(ValueError, match="quota exceeded"):
        blind.command(args, dict(SEARCH, cumulative_wp2_scene_branches=1953))
    report = read(args.out / "collect.json")
    assert report["projected_wp2_scene"] == 2001 and not report["within_quota"]


def test_reject_leaked_missing_key(bank):
    args, ctx, cache, _ = bank

    def leak(key):
        raise core._CacheMissError((*key[:4], ctx.histories[key[1]]["search_seeds"][3]))

    cache.get = leak
    with pytest.raises(ValueError, match="seed leak"):
        blind.command(args, SEARCH)
    assert not (args.out / "missing_cells_bund_v4_v5.json").exists()


@pytest.mark.parametrize("field", ["label_certification_seeds", "final_evaluation_seeds"])
def test_reject_overlapping_streams_before_replay(bank, field):
    args, ctx, cache, _ = bank
    history = next(iter(ctx.histories.values()))
    history[field] = [history["search_seeds"][2]]
    with pytest.raises(ValueError, match="seed stream"):
        blind.command(args, SEARCH)
    assert not cache.queries
