"""Bund Track A blind replay bound to the frozen V4 calibration addendum."""

import math
from concurrent.futures import ThreadPoolExecutor
from dataclasses import replace
from itertools import product
from pathlib import Path
from re import fullmatch

from ..evaluation.open_scene_metrics_v3 import Rule
from ..methods.assessment.paper_b_v2.physres_v4 import ACTIVE, METHOD_ID
from ..methods.assessment.paper_b_v2.registry import builtin_method_registry
from ..provenance import digest, exclusive, read, sha, write
from .qualification_replay import require
from .stage25_selection import AUDIT, BASELINES, _HistoryMacro, _structure
from .track_a import bund_v4 as bund, phase3_core as core
from .track_a_v4_blind import COUNTERS, OVERLAY, _freeze, _quota, _replay

BENCHMARK = "paper_b_v4_blind_bund_v4"


def _addendum(root, cfg, freeze_doc):
    path = root / cfg["addendum_config"]
    expected = cfg.get("expected_addendum_sha256")
    require(isinstance(expected, str) and fullmatch("[0-9a-f]{64}", expected)
            and path.is_file() and sha(path) == expected, "Changed Bund addendum")
    doc = read(path)
    require(isinstance(doc, dict) and doc.get("schema") == "paper_b_v4_bund_v4_addendum_v1",
            "Wrong Bund addendum schema")
    require(doc.get("source_freeze_v2_sha256") == cfg["expected_freeze_sha256"]
            and doc.get("source_freeze_v1_sha256") == core.EXPECTED, "Wrong addendum source freeze")
    require(doc.get("scene") == "bund_v4" and doc.get("scene_id") == bund.TRACK_A_V4, "Wrong addendum scene")
    radius = doc.get("calibrated_radius")
    require(type(radius) in (int, float) and radius > 0 and math.isfinite(radius),
            "Invalid calibrated radius")
    monitors = doc.get("monitors_and_actions")
    require(isinstance(monitors, dict) and monitors.get("soft") == freeze_doc["scenes"]["bund"]["soft"],
            "Wrong addendum soft metrics")
    attestation = doc.get("holdout_blind_attestation")
    require(isinstance(attestation, dict) and attestation.get("bund_validation_or_truth_viewed") is False
            and attestation.get("gate5_released_for_holdout") is False, "Invalid holdout blind attestation")
    if "actions" in monitors:
        require(tuple(monitors["actions"]) == bund.ACTIONS_V4, "Wrong addendum actions")
    return doc


def _methods(cfg, freeze_doc, addendum_doc):
    require(cfg.get("benchmark") == BENCHMARK and cfg.get("scene") == "bund_v4"
            and "bund" in freeze_doc["scenes"], "Unregistered scene")
    policy = freeze_doc["budget_and_confirmation_policy"]
    budgets, tracks = cfg.get("budgets"), cfg.get("tracks")
    require(isinstance(budgets, list) and budgets and all(type(b) is int and b >= 12 for b in budgets)
            and budgets == [b for b in policy["budget_order"] if b in budgets]
            and len(set(budgets)) == len(budgets), "Invalid budget order")
    require(isinstance(tracks, list) and tracks and all(t in ("n15", "n00") for t in tracks)
            and len(set(tracks)) == len(tracks), "Invalid tracks")
    require(all(type(cfg.get(k)) is int and cfg[k] >= 0 for k in COUNTERS), "Invalid quota counters")
    suite = freeze_doc["methods"]["incremental_suite"]
    by_label = {s["label"]: s for s in suite}
    requested = cfg.get("methods")
    require(len(by_label) == len(suite) and isinstance(requested, list) and requested
            and (all(isinstance(m, str) for m in requested) or all(isinstance(m, dict) for m in requested)),
            "Invalid methods")
    defaults = freeze_doc["methods"]["v4_defaults"]
    panel = freeze_doc["scenes"]["bund"]
    require(cfg.get("scene_id") == bund.TRACK_A_V4, "Wrong scene identifier")
    radius = None if addendum_doc is None else float(addendum_doc["calibrated_radius"])
    rule = Rule(**freeze_doc["evaluation_system"]["modes"]["M-Mitig"])
    require(type(policy["confirm_orders"]) is int and policy["confirm_orders"] in (1, 2),
            "Invalid confirmation policy")
    methods = {}
    for item in requested:
        label = item if isinstance(item, str) else item.get("label")
        require(isinstance(label, str) and fullmatch(r"[\w.-]+", label)
                and label in by_label and label not in methods, "Invalid or duplicate method")
        spec = by_label[label]
        require(item == label or digest(item) == digest(spec), "Changed method specification")
        mid = spec["method_id"]
        settings = dict(rule=rule, soft=tuple(panel["soft"]))
        orders = int(policy["confirm_orders"])
        if mid == METHOD_ID:
            orders = spec.get("confirm_orders", orders)
            variant = spec["variant"]
            require(variant in ACTIVE and type(orders) is int and orders in (1, 2), "Invalid V4 settings")
            settings.update(variant=variant, calibrated=radius, focus_after=tuple(defaults["focus_after"]),
                            focus_share=tuple(defaults["focus_share"]))
        else:
            require(mid in BASELINES.values(), "Unsupported blind method")
        methods[label] = (spec, settings, orders)
    return list(methods.values())


def command(args, preset):
    require(args.stage in ("plan", "collect"), "Holdout blind search forbids evaluation before Gate 5 release")
    require(all(getattr(args, k, None) is None for k in
                ("assessment", "initializer", "policy", "dispatch_config", "frozen_workspace")),
            "Unsupported blind search override")
    overlay = read(args.config) if getattr(args, "config", None) else {}
    require(isinstance(overlay, dict) and set(overlay) <= OVERLAY, "Invalid blind search overlay")
    cfg = {**preset, **overlay}
    root = args.workspace.resolve()
    freeze_doc = _freeze(root, cfg)
    require(cfg["model_sha256"] == bund.MODEL_SHA == sha(root / cfg["model"]), "Wrong v4 model")
    pending = (args.stage == "plan" and cfg.get("addendum_pending") is True
               and not (root / cfg["addendum_config"]).exists())
    reference = getattr(args, "reference", None) or root / "native_banks"
    if not pending and cfg.get("addendum_pending") and not cfg.get("expected_addendum_sha256"):
        binding = reference / "bund_v4_ta_cal_models/stage_2c.json"
        require(binding.is_file(), "Missing Stage 2c addendum SHA-256")
        registered = read(binding)
        require(registered["calibration_sha256"] == bund.require_gate_c(reference)["calibration_sha256"],
                "Stale Stage 2c addendum")
        cfg = dict(cfg, expected_addendum_sha256=registered["expected_addendum_sha256"])
    addendum_doc = None if pending else _addendum(root, cfg, freeze_doc)
    workers = getattr(args, "workers", None)
    workers = 1 if workers is None else workers
    require(type(workers) is int and workers > 0, "Invalid workers")
    if args.stage == "plan":
        _methods(cfg, freeze_doc, addendum_doc)
        if pending:
            return dict(preset=cfg, status="pending_stage_2c", addendum_pending=True, histories=24,
                        native_runs=0, cache_only=True, longest_mmdb_path=0)
        return dict(preset=cfg, native_runs=0, cache_only=True,
                    histories=freeze_doc["scenes"]["bund"]["expected_histories"],
                    calibrated_radius=float(addendum_doc["calibrated_radius"]),
                    addendum_sha256=cfg["expected_addendum_sha256"])
    out = args.out or reference.resolve().parent / cfg["id"]
    return collect(root, reference, out, cfg, freeze_doc, addendum_doc, workers)


def _bank(root, reference, cfg, workers):
    preset = read(root / "config/experiments/presets/bund_v4_ta_val_search.json")
    design, protocol, document = (read(root / preset[k]) for k in ("scene_config", "protocol", "histories_file"))
    adapter = bund.BundV4SceneAdapter(root, scene_id=bund.TRACK_A_V4)
    driver = bund.driver()
    enrolled = bund.common.validate_and_enroll(document, protocol, active_splits=("validation",))
    rows = enrolled["splits"]["validation"]
    bank = reference / Path(preset["val_bank_archive"]).name
    search = reference / Path(preset.get("search_archive", "bund_v4_ta_val_search")).name
    preset = dict(preset, val_bank_archive=str(bank), cache_only=True,
                  noise_tracks=[int(t[1:]) / 100 for t in cfg["tracks"]])
    # Disable native preparation and its optional model_binding.json lookup.
    ctx = core.Stage(root, search, preset, design, protocol, {h["id"]: h for h in rows},
                     {}, {}, workers, 1, adapter, replace(driver, prepare=None))
    tasks = ctx.tasks(bank)
    return ctx, core.CacheOnlyBackend(ctx, tasks), tasks


def _seal(out, cfg, backend, budget, tag, spec, rows):
    path = out / "seals_v4" / "bund_v4" / f"B{budget}" / tag / (spec["label"] + ".seal.json")
    doc = core.plain(dict(freeze_sha256=cfg["expected_freeze_sha256"],
                          addendum_sha256=cfg["expected_addendum_sha256"], registration_sha256=backend.binding,
                          scene="bund_v4", budget=budget, tag=tag, method=spec, decisions=rows, **AUDIT))
    if path.exists():
        original = core.checked(read(path), "seal_sha256")
        require(_structure(original) == _structure(doc), "Non-deterministic replay")
        return original["seal_sha256"]
    sealed = core.sealed(doc, "seal_sha256")
    write(path, sealed)
    return sealed["seal_sha256"]


def collect(root, reference, out, cfg, freeze_doc, addendum_doc, workers):
    require(freeze_doc == _freeze(root, cfg) and addendum_doc == _addendum(root, cfg, freeze_doc),
            "Unverified blind replay inputs")
    out, reference = out.resolve(), reference.resolve()
    for bank in (reference, (root / "native_banks").resolve()):
        require(not out.is_relative_to(bank), "Separate --out from the native archives")
    methods = _methods(cfg, freeze_doc, addendum_doc)
    scene = cfg["scene"]
    expected = freeze_doc["scenes"]["bund"]["expected_histories"]
    registry = builtin_method_registry(include_v4=True)
    with exclusive(out), ThreadPoolExecutor(workers) as pool:
        ctx, backend, tasks = _bank(root, reference, cfg, workers)
        admitted = sorted({hid for tag, hid in tasks})
        require(len(admitted) == expected > 0 and set(tasks) == set(product(cfg["tracks"], admitted)),
                "Incomplete public pools")
        macros = {key: _HistoryMacro(ctx.adapter, replace(task, certification_seeds=()))
                  for key, task in tasks.items()}
        reports, misses = [], set()
        for budget, tag, method in product(cfg["budgets"], cfg["tracks"], methods):
            spec = method[0]
            jobs = [pool.submit(_replay, ctx, backend, registry, tag, macros[tag, h], method, budget)
                    for h in admitted]
            results = [job.result() for job in jobs]
            rows = [row for row, _ in results if row is not None]
            missing = set().union(*(keys for _, keys in results))
            misses.update(missing)
            complete = len(rows) == expected and not missing
            report = dict(budget=budget, tag=tag, label=spec["label"], completed=len(rows),
                          missing=len(missing), sealed=complete)
            if complete:
                report["seal_sha256"] = _seal(out, cfg, backend, budget, tag, spec, rows)
            reports.append(report)
        manifest = out / f"missing_cells_{scene}.json"
        write(manifest, [core.cell_dict(k) for k in sorted(misses)])
        result = dict(methods=reports, manifest=str(manifest), missing=len(misses), native_runs=0,
                      manifest_sha256=sha(manifest), registration_sha256=backend.binding,
                      addendum_sha256=cfg["expected_addendum_sha256"],
                      **AUDIT, **_quota(dict(cfg, scene="bund"), freeze_doc["quota_governance"], len(misses)))
        write(out / "collect.json", result)
        require(result["within_quota"], "WP2 or global quota exceeded")
        return result
