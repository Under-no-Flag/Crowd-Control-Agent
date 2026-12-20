"""Blind, cache-only Track A campaigns for the V4 supplement."""

from concurrent.futures import ThreadPoolExecutor
from dataclasses import replace
from itertools import product
from re import fullmatch

from ..evaluation.open_scene_metrics_v3 import Rule
from ..methods.assessment.paper_b_v2.physres_v4 import ACTIVE, METHOD_ID
from ..methods.assessment.paper_b_v2.registry import builtin_method_registry
from ..methods.assessment.paper_b_v2.v4_ablations import (
    FIXED_ARM_ID, FIXED_ID, FIXED_PAIRS_ID, FLAT_ID, NO_PRIOR_ID, register_v4_campaign_methods,
)
from ..provenance import exclusive, read, sha, write
from .qualification_replay import require
from .stage25_selection import AUDIT, BASELINES, _HistoryMacro, _structure
from .track_a import phase3_core as core
from .track_a_v4_blind import _bank, _freeze

BENCHMARK = "paper_b_v4_campaign"
COUNTERS = ("cumulative_wp1_branches", "cumulative_wp2_lkf_branches",
            "cumulative_wp2_total_branches", "cumulative_global_branches")
OVERLAY = {"scenes", "budgets", "tracks", "methods", *COUNTERS}


def _protocols(root, cfg):
    doc = _freeze(root, cfg)
    require(len(doc.get("frozen_sources", {})) == 8, "Incomplete frozen sources")
    path = root / cfg["supplement_config"]
    require(path.is_file() and sha(path) == cfg["expected_supplement_sha256"], "Changed V4 supplement")
    supplement = read(path)
    require(supplement["schema"] == "paper_b_v4_ablation_and_control_supplement_v1"
            and supplement["expected_freeze_sha256"] == cfg["expected_freeze_sha256"]
            and supplement["freeze_config"] == cfg["freeze_config"], "Wrong supplement freeze binding")
    return doc, supplement


def _validate(cfg, doc, supplement):
    require(cfg["benchmark"] == BENCHMARK, "Wrong benchmark")
    labels = [s["label"] for s in supplement["methods"]]
    require(len(labels) == len(set(labels)) and all(fullmatch(r"[\w.-]+", s) for s in labels),
            "Invalid supplement labels")
    for key, allowed in (("scenes", ("fzm", "itw", "lkf")), ("tracks", ("n15", "n00")), ("methods", labels)):
        items = cfg[key]
        require(isinstance(items, list) and items and all(isinstance(i, str) and i in allowed for i in items)
                and len(set(items)) == len(items), f"Invalid {key}")
    budgets = cfg["budgets"]
    order = doc["budget_and_confirmation_policy"]["budget_order"]
    require(isinstance(budgets, list) and budgets and all(type(b) is int and b >= 12 for b in budgets)
            and budgets == [b for b in order if b in budgets], "Invalid budget order")
    require(all(type(cfg[k]) is int and cfg[k] >= 0 for k in COUNTERS), "Invalid quota counters")


def _methods(cfg, doc, supplement, scene):
    suite = {s["label"]: s for s in supplement["methods"]}
    defaults = doc["methods"]["v4_defaults"]
    panel = doc["scenes"][scene]
    radius = doc["calibrated_radii"][panel["scene_id"]]
    methods = []
    for label in cfg["methods"]:
        spec = suite[label]
        mid, orders = spec["method_id"], spec.get("confirm_orders", 0)
        rule = Rule(**doc["evaluation_system"]["modes"][spec.get("rule_mode", "M-Mitig")])
        settings = dict(rule=rule, soft=tuple(panel["soft"]))
        if spec.get("uses_cal_fixed_arm"):
            settings["action"] = supplement["cal_only_fixed_arms"][scene]["action"]
            require(settings["action"] in panel["actions"][1:], "Invalid calibration arm")
        if mid in (METHOD_ID, NO_PRIOR_ID, FLAT_ID, FIXED_ARM_ID):
            variant = spec["variant"]
            require(variant in ACTIVE and type(orders) is int and orders in (1, 2), "Invalid V4 settings")
            require(radius is not None or not variant.startswith("A5"), "Uncalibrated scene radius")
            settings.update(variant=variant, calibrated=radius, focus_after=tuple(defaults["focus_after"]),
                            focus_share=tuple(defaults["focus_share"]), direct_only=spec.get("direct_only", False),
                            uniform_seed=spec.get("uniform_seed"))
        else:
            require(mid in BASELINES.values() or (mid, orders) in ((FIXED_PAIRS_ID, 0), (FIXED_ID, 1)),
                    "Unsupported campaign method")
        methods.append((spec, settings, orders))
    return methods


def command(args, preset):
    require(args.stage in ("plan", "collect"), "Blind campaign forbids evaluation")
    require(all(getattr(args, k, None) is None for k in
                ("assessment", "initializer", "policy", "dispatch_config", "frozen_workspace")),
            "Unsupported campaign override")
    overlay = read(args.config) if getattr(args, "config", None) else {}
    require(isinstance(overlay, dict) and set(overlay) <= OVERLAY, "Invalid campaign overlay")
    cfg = {**preset, **overlay}
    root = args.workspace.resolve()
    doc, supplement = _protocols(root, cfg)
    _validate(cfg, doc, supplement)
    workers = getattr(args, "workers", None)
    workers = 1 if workers is None else workers
    require(type(workers) is int and workers > 0, "Invalid workers")
    methods = {s: _methods(cfg, doc, supplement, s) for s in cfg["scenes"]}
    if args.stage == "plan":
        return dict(preset=cfg, native_runs=0, cache_only=True,
                    histories={s: doc["scenes"][s]["expected_histories"] for s in methods})
    require(args.out is not None, "Supply --out")
    reference = getattr(args, "reference", None) or root / "native_banks"
    return collect(root, reference, args.out, cfg, doc, supplement, methods, workers)


def _replay(ctx, backend, registry, tag, macro, method, budget):
    spec, settings, orders = method
    label, mid = spec["label"], spec["method_id"]
    active = macro.public
    require(len(active.search_seeds) == 8, "Incomplete search seed stream")
    if mid not in BASELINES.values():
        active = replace(active, search_seeds=active.search_seeds[:1 + orders])
    try:
        row = core.run_decision(ctx, backend, tag, active, (label, mid, settings, False, ()),
                                budget, None, adapter=macro, registry=registry)
        return row, set()
    except core._CacheMissError as exc:
        key = exc.args[0]
        missing = {key}
        if ctx.driver.paired_cost and key[3] != "u0":
            base = (*key[:3], "u0", key[4])
            if backend.load(base) is None:
                missing.add(base)
        return None, missing


def _seal(out, cfg, backend, budget, tag, spec, rows):
    scene = cfg["scene"]
    path = out / "seals_v4_campaign" / scene / f"B{budget}" / tag / (spec["label"] + ".seal.json")
    doc = core.plain(dict(freeze_sha256=cfg["expected_freeze_sha256"],
                          supplement_sha256=cfg["expected_supplement_sha256"], registration_sha256=backend.binding,
                          scene=scene, budget=budget, tag=tag, method=spec, decisions=rows, **AUDIT))
    if path.exists():
        original = core.checked(read(path), "seal_sha256")
        require(_structure(original) == _structure(doc), "Non-deterministic replay")
        return original["seal_sha256"]
    sealed = core.sealed(doc, "seal_sha256")
    write(path, sealed)
    return sealed["seal_sha256"]


def _quota(cfg, governance, missing):
    limits = (governance["wp1_quota_limit"], governance["wp2_scene_cap"]["lkf"],
              governance["wp2_quota_limit"], governance["global_quota_limit"])
    require(all(type(n) is int and n >= 0 for n in limits), "Invalid quota limits")
    lkf = missing.get("lkf", 0)
    total = sum(missing.values())
    projected = tuple(cfg[k] + n for k, n in zip(COUNTERS, (total - lkf, lkf, lkf, total), strict=True))
    return dict(wp1_quota_limit=limits[0], wp2_lkf_cap=limits[1], wp2_quota_limit=limits[2],
                global_quota_limit=limits[3], projected_wp1=projected[0], projected_wp2_lkf=projected[1],
                projected_wp2_total=projected[2], projected_global=projected[3],
                within_quota=all(n <= cap for n, cap in zip(projected, limits, strict=True)),
                **{k: cfg[k] for k in COUNTERS})


def _collect_scene(root, reference, out, cfg, workers, pool, registry, methods, expected):
    scene = cfg["scene"]
    reports = []
    ctx, backend, tasks = _bank(root, reference, cfg, workers)
    admitted = sorted({hid for tag, hid in tasks})
    require(len(admitted) == expected > 0 and set(tasks) == set(product(cfg["tracks"], admitted)),
            "Incomplete public pools")
    macros = {key: _HistoryMacro(ctx.adapter, replace(task, certification_seeds=()))
              for key, task in tasks.items()}
    misses = set()
    for budget, tag, method in product(cfg["budgets"], cfg["tracks"], methods):
        spec = method[0]
        jobs = [pool.submit(_replay, ctx, backend, registry, tag, macros[tag, h], method, budget)
                for h in admitted]
        results = [job.result() for job in jobs]
        rows = [row for row, _ in results if row is not None]
        missing = set().union(*(keys for _, keys in results))
        misses.update(missing)
        complete = len(rows) == expected and not missing
        report = dict(scene=scene, budget=budget, tag=tag, label=spec["label"], completed=len(rows),
                      missing=len(missing), sealed=complete)
        if complete:
            report["seal_sha256"] = _seal(out, cfg, backend, budget, tag, spec, rows)
        reports.append(report)
    manifest = out / f"missing_cells_{scene}.json"
    write(manifest, [core.cell_dict(k) for k in sorted(misses)])
    return reports, str(manifest), len(misses)


def collect(root, reference, out, cfg, doc, supplement, methods, workers):
    out, reference = out.resolve(), reference.resolve()
    for bank in (reference, (root / "native_banks").resolve()):
        require(not out.is_relative_to(bank), "Separate --out from the native archives")
    registry = register_v4_campaign_methods(builtin_method_registry(include_v4=True))
    reports, manifests, missing = [], {}, {}
    with exclusive(out), ThreadPoolExecutor(workers) as pool:
        for scene in cfg["scenes"]:
            rows, manifests[scene], missing[scene] = _collect_scene(
                root, reference, out, dict(cfg, scene=scene), workers, pool, registry, methods[scene],
                doc["scenes"][scene]["expected_histories"])
            reports.extend(rows)
        result = dict(scenes=cfg["scenes"], methods=reports, manifests=manifests, missing_by_scene=missing,
                      total_missing=sum(missing.values()), native_runs=0, **AUDIT,
                      quota=_quota(cfg, supplement["quota_governance"], missing))
        write(out / "collect.json", result)
        require(result["quota"]["within_quota"], "Campaign quota exceeded")
        return result
