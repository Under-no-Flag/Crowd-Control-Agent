"""Cache-only PhysRes-Active V5 replay for the prospective Bund v4 holdout."""

from concurrent.futures import ThreadPoolExecutor
from dataclasses import replace
from itertools import product

from ..evaluation import paper_b_reporting
from ..evaluation.open_scene_metrics_v3 import Rule
from ..methods.assessment.paper_b_v2 import physres_v5
from ..methods.assessment.paper_b_v2.registry import builtin_method_registry
from ..provenance import exclusive, read, sha, write
from .qualification_replay import require
from .stage25_selection import AUDIT, _HistoryMacro, _structure
from .track_a import bund_v4 as bund, phase3_core as core
from .track_a_v4_blind import COUNTERS, _freeze, _quota, _replay
from .track_a_v4_blind_bund_v4 import _addendum, _bank

BENCHMARK = "paper_b_v5_blind_bund_v4"
OVERLAY = {"budgets", "tracks", "variants", *COUNTERS}
STAGE_2C_SHA256 = "08dde457d659a61b6e6510398fcb651a0bcaa7b35f8c4b0207461b8afa094e4b"


def _methods(cfg, freeze_doc, addendum_doc):
    require(cfg.get("benchmark") == BENCHMARK and cfg.get("scene") == "bund_v4"
            and cfg.get("scene_id") == bund.TRACK_A_V4, "Unregistered Bund v4 scene")
    order = freeze_doc["budget_and_confirmation_policy"]["budget_order"]
    budgets = cfg.get("budgets")
    require(isinstance(budgets, list) and budgets and all(type(b) is int for b in budgets)
            and budgets == [b for b in order if b in budgets], "Invalid budget order")
    for field, allowed in (("tracks", ("n15", "n00")), ("variants", physres_v5.ACTIVE)):
        values = cfg.get(field)
        require(isinstance(values, list) and values and all(x in allowed for x in values)
                and len(set(values)) == len(values), f"Invalid {field}")
    require(all(type(cfg.get(k)) is int and cfg[k] >= 0 for k in COUNTERS), "Invalid quota counters")
    defaults = freeze_doc["methods"]["v4_defaults"]
    settings = dict(rule=Rule(**freeze_doc["evaluation_system"]["modes"]["M-Mitig"]),
                    soft=tuple(freeze_doc["scenes"]["bund"]["soft"]),
                    calibrated=float(addendum_doc["calibrated_radius"]),
                    focus_after=tuple(defaults["focus_after"]), focus_share=tuple(defaults["focus_share"]))
    return [(dict(label=v, method_id=physres_v5.METHOD_ID, variant=v, reserved_confirm_orders=2),
             dict(settings, variant=v), 2) for v in cfg["variants"]]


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
    path = root / cfg["v5_freeze_config"]
    require(path.is_file() and cfg.get("expected_v5_freeze_sha256") == sha(path), "Changed V5 freeze")
    try:
        alignment = paper_b_reporting.validate_v5_freeze_alignment(root)
    except AssertionError as exc:
        raise ValueError(f"V5 freeze alignment failed: {exc}") from exc
    require(alignment["v5_freeze_sha256"] == cfg["expected_v5_freeze_sha256"]
            and alignment["upstream_v4_sha256"] == cfg["expected_freeze_sha256"], "Wrong freeze chain")
    require(cfg["model_sha256"] == bund.MODEL_SHA == sha(root / cfg["model"]), "Wrong v4 model")
    require(cfg.get("expected_addendum_sha256") == STAGE_2C_SHA256, "Changed Bund addendum binding")
    addendum_doc = _addendum(root, cfg, freeze_doc)
    methods = _methods(cfg, freeze_doc, addendum_doc)
    workers = getattr(args, "workers", None)
    workers = 1 if workers is None else workers
    require(type(workers) is int and workers > 0, "Invalid workers")
    governance = freeze_doc["quota_governance"]
    require(_quota(dict(cfg, scene="bund"), governance, 0)["within_quota"], "WP2 or global quota exceeded")
    expected = freeze_doc["scenes"]["bund"]["expected_histories"]
    if args.stage == "plan":
        return dict(preset=cfg, native_runs=0, cache_only=True, longest_mmdb_path=0,
                    histories=expected, variants=cfg["variants"], reserved_confirm_orders=2,
                    calibrated_radius=float(addendum_doc["calibrated_radius"]),
                    v5_freeze_sha256=cfg["expected_v5_freeze_sha256"],
                    addendum_sha256=cfg["expected_addendum_sha256"])
    reference = (getattr(args, "reference", None) or root / "native_banks").resolve()
    out = (args.out or reference.parent / cfg["id"]).resolve()
    return _collect(root, reference, out, cfg, methods, expected, governance, workers)


def _public_macro(ctx, hid, task):
    history = ctx.histories[hid]
    seeds = tuple(history["search_seeds"])
    reserved = set(seeds[:3])
    require(task.history_id == hid and task.search_seeds == seeds and len(reserved) == 3
            and reserved.isdisjoint(task.certification_seeds)
            and reserved.isdisjoint(history["label_certification_seeds"])
            and reserved.isdisjoint(history["final_evaluation_seeds"]), "V5 seed stream violation")
    return _HistoryMacro(ctx.adapter, replace(task, certification_seeds=()))


def _replay_v5(ctx, backend, registry, tag, macro, method, budget):
    # _replay truncates only V4 tasks. Frozen V5 reserves s0, s1, s2 itself.
    row, missing = _replay(ctx, backend, registry, tag, macro, method, budget)
    task = macro.public
    seeds = task.search_seeds[:3]
    require(all(k[:2] == (tag, task.history_id) and k[4] in seeds for k in missing),
            "Invalid V5 missing cell or seed leak")
    if row is not None:
        require(all(seed in seeds for _, _, seed in row["paid_keys"]), "V5 paid seed leak")
    return row, missing


def _seal(out, binding, budget, tag, spec, rows):
    path = out / "seals_v5" / "bund_v4" / f"B{budget}" / tag / (spec["label"] + ".seal.json")
    doc = core.plain(dict(binding, scene="bund_v4", budget=budget, tag=tag, method=spec, decisions=rows))
    if path.exists():
        original = core.checked(read(path), "seal_sha256")
        require(_structure(original) == _structure(doc), "Non-deterministic replay")
        return original["seal_sha256"]
    sealed = core.sealed(doc, "seal_sha256")
    write(path, sealed)
    return sealed["seal_sha256"]


def _collect(root, reference, out, cfg, methods, expected, governance, workers):
    for bank in (reference, (root / "native_banks").resolve()):
        require(not out.is_relative_to(bank), "Separate --out from the native archives")
    registry = builtin_method_registry(include_v4=True, include_v5=True)
    with exclusive(out), ThreadPoolExecutor(workers) as pool:
        ctx, backend, tasks = _bank(root, reference, cfg, workers)
        admitted = sorted(ctx.histories)
        require(len(admitted) == expected == 24 and set(tasks) == set(product(cfg["tracks"], admitted)),
                "Incomplete public pools")
        macros = {(tag, h): _public_macro(ctx, h, task) for (tag, h), task in tasks.items()}
        binding = dict(freeze_sha256=cfg["expected_freeze_sha256"], v5_freeze_sha256=cfg["expected_v5_freeze_sha256"],
                       addendum_sha256=cfg["expected_addendum_sha256"], registration_sha256=backend.binding, **AUDIT)
        reports, misses = [], set()
        for budget, tag, method in product(cfg["budgets"], cfg["tracks"], methods):
            spec = method[0]
            jobs = [pool.submit(_replay_v5, ctx, backend, registry, tag, macros[tag, h], method, budget)
                    for h in admitted]
            results = [job.result() for job in jobs]
            rows = [row for row, _ in results if row is not None]
            missing = set().union(*(keys for _, keys in results))
            misses.update(missing)
            complete = len(rows) == expected and not missing
            report = dict(budget=budget, tag=tag, label=spec["label"], completed=len(rows),
                          missing=len(missing), sealed=complete)
            if complete:
                report["seal_sha256"] = _seal(out, binding, budget, tag, spec, rows)
            reports.append(report)
        quota = _quota(dict(cfg, scene="bund"), governance, len(misses))
        manifest = out / "missing_cells_bund_v4_v5.json"
        write(manifest, [core.cell_dict(k) for k in sorted(misses)])
        result = dict(methods=reports, manifest=str(manifest), missing=len(misses), native_runs=0,
                      manifest_sha256=sha(manifest), **binding, **quota)
        write(out / "collect.json", result)
        require(result["within_quota"], "WP2 or global quota exceeded")
        return result
