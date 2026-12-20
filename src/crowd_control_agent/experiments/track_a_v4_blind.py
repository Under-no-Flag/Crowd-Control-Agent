"""Gate 5 blind Track A replay. Only public pools and registered search cells are inputs."""

from concurrent.futures import ThreadPoolExecutor
from dataclasses import replace
from itertools import product
from pathlib import Path
from re import fullmatch

from ..evaluation.open_scene_metrics_v3 import Rule
from ..methods.assessment.paper_b_v2.adapters import FUZIMIAO_TRACK_A, V21
from ..methods.assessment.paper_b_v2.physres_v4 import ACTIVE, METHOD_ID
from ..methods.assessment.paper_b_v2.registry import builtin_method_registry
from ..provenance import digest, exclusive, read, sha, write
from .qualification_replay import require
from .stage25_selection import AUDIT, BASELINES, _HistoryMacro, _structure
from .track_a import phase3_core as core

BENCHMARK = "paper_b_v4_blind_search"
COUNTERS = ("cumulative_wp2_scene_branches", "cumulative_wp2_total_branches", "cumulative_global_branches")
OVERLAY = {"budgets", "tracks", "methods", *COUNTERS}


def _freeze(root, cfg):
    require(sha(root / core.FREEZE) == core.EXPECTED, "Changed source freeze")
    path = root / cfg["freeze_config"]
    expected = cfg["expected_freeze_sha256"]
    require(isinstance(expected, str) and fullmatch("[0-9a-f]{64}", expected)
            and path.is_file() and sha(path) == expected, "Changed V4 freeze")
    doc = read(path)
    require(doc["source_freeze"]["expected_sha256"] == core.EXPECTED, "Wrong source freeze")
    for rel, expected in doc.get("frozen_sources", {}).items():
        require((root / rel).is_file() and sha(root / rel) == expected, "Changed frozen source")
    return doc


def _methods(cfg, doc):
    scene = cfg["scene"]
    require(cfg["benchmark"] == BENCHMARK and scene in ("lkf", "fzm", "itw")
            and scene in doc["scenes"], "Unregistered scene")
    policy = doc["budget_and_confirmation_policy"]
    budgets, tracks = cfg["budgets"], cfg["tracks"]
    require(isinstance(budgets, list) and budgets and all(type(b) is int and b >= 12 for b in budgets)
            and budgets == [b for b in policy["budget_order"] if b in budgets]
            and len(set(budgets)) == len(budgets), "Invalid budget order")
    require(isinstance(tracks, list) and tracks and all(t in ("n15", "n00") for t in tracks)
            and len(set(tracks)) == len(tracks), "Invalid tracks")
    require(all(type(cfg[k]) is int and cfg[k] >= 0 for k in COUNTERS), "Invalid quota counters")
    suite = doc["methods"]["incremental_suite"]
    by_label = {s["label"]: s for s in suite}
    requested = cfg["methods"]
    require(len(by_label) == len(suite) and isinstance(requested, list) and requested
            and (all(isinstance(m, str) for m in requested) or all(isinstance(m, dict) for m in requested)),
            "Invalid methods")
    defaults = doc["methods"]["v4_defaults"]
    panel = doc["scenes"][scene]
    if scene == "lkf":
        from .track_a.lkf import TRACK_A as scene_id
    else:
        scene_id = FUZIMIAO_TRACK_A if scene == "fzm" else V21
    require(panel.get("scene_id", scene_id) == scene_id, "Wrong scene identifier")
    radius = doc["calibrated_radii"][scene_id]
    rule = Rule(**doc["evaluation_system"]["modes"]["M-Mitig"])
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
            require(radius is not None or not variant.startswith("A5"), "Uncalibrated scene radius for A5 variant")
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
    doc = _freeze(root, cfg)
    workers = getattr(args, "workers", None)
    workers = 1 if workers is None else workers
    require(type(workers) is int and workers > 0, "Invalid workers")
    if args.stage == "plan":
        _methods(cfg, doc)
        return dict(preset=cfg, native_runs=0, cache_only=True, histories=doc["scenes"][cfg["scene"]]["expected_histories"])
    require(args.out is not None, "Supply --out")
    reference = getattr(args, "reference", None) or root / "native_banks"
    return collect(root, reference, args.out, cfg, doc, workers)


def _bank(root, reference, cfg, workers):
    scene = cfg["scene"]
    preset = read(root / "config/experiments/presets" / f"{scene}_ta_val_search.json")
    design, protocol, document = (read(root / preset[k]) for k in ("scene_config", "protocol", "histories_file"))
    if scene == "lkf":
        from .track_a import lkf
        adapter = lkf.LKFSceneAdapter(root, scene_id=lkf.TRACK_A)
        driver, enroll = lkf.driver(), lkf.common.validate_and_enroll
    elif scene == "fzm":
        from .track_a import fuzimiao, fuzimiao_phase3
        adapter = fuzimiao_phase3.FuzimiaoSceneAdapter(root, scene_id=design["id"])
        driver, enroll = fuzimiao_phase3.driver(), fuzimiao.common.validate_and_enroll
    else:
        from .track_a import itaewon
        adapter = itaewon.ItaewonSceneAdapter(root, scene_id=itaewon.V21)
        adapter.scene, adapter.protocol = design, protocol
        adapter.capacity = read(root / preset["capacity_config"])
        driver, enroll = itaewon.driver(), itaewon.enroll
    rows = enroll(document, protocol, active_splits=("validation",))["splits"]["validation"]
    bank = reference / Path(preset["val_bank_archive"]).name
    search = reference / Path(preset.get("search_archive", f"{scene}_ta_val_search")).name
    preset = dict(preset, val_bank_archive=str(bank), cache_only=True,
                  noise_tracks=[int(t[1:])/100 for t in cfg["tracks"]])
    # Disable native preparation and its optional model_binding.json lookup.
    ctx = core.Stage(root, search, preset, design, protocol, {h["id"]: h for h in rows},
                     {}, {}, workers, 1, adapter, replace(driver, prepare=None))
    tasks = ctx.tasks(bank)
    return ctx, core.CacheOnlyBackend(ctx, tasks), tasks


def _replay(ctx, backend, registry, tag, macro, method, budget):
    spec, settings, orders = method
    label, mid = spec["label"], spec["method_id"]
    active = macro.public
    require(len(active.search_seeds) == 8, "Incomplete search seed stream")
    if mid == METHOD_ID:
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
    path = out / "seals_v4" / scene / f"B{budget}" / tag / (spec["label"] + ".seal.json")
    doc = core.plain(dict(freeze_sha256=cfg["expected_freeze_sha256"], registration_sha256=backend.binding,
                          scene=scene, budget=budget, tag=tag, method=spec, decisions=rows, **AUDIT))
    if path.exists():
        original = core.checked(read(path), "seal_sha256")
        require(_structure(original) == _structure(doc), "Non-deterministic replay")
        return original["seal_sha256"]
    sealed = core.sealed(doc, "seal_sha256")
    write(path, sealed)
    return sealed["seal_sha256"]


def _quota(cfg, governance, missing):
    cap = governance["wp2_scene_cap"]
    if isinstance(cap, dict):
        cap = cap[cfg["scene"]]
    wp2, total = governance["wp2_quota_limit"], governance["global_quota_limit"]
    require(all(type(n) is int and n >= 0 for n in (cap, wp2, total)), "Invalid quota limits")
    scene_n, wp2_n, global_n = (cfg[k] + missing for k in COUNTERS)
    return dict(wp2_scene_cap=cap, wp2_quota_limit=wp2, global_quota_limit=total,
                projected_wp2_scene=scene_n, projected_wp2_total=wp2_n, projected_global=global_n,
                within_quota=scene_n <= cap and wp2_n <= wp2 and global_n <= total,
                **{k: cfg[k] for k in COUNTERS})


def collect(root, reference, out, cfg, freeze_doc, workers):
    out, reference = out.resolve(), reference.resolve()
    for bank in (reference, (root / "native_banks").resolve()):
        require(not out.is_relative_to(bank), "Separate --out from the native archives")
    methods = _methods(cfg, freeze_doc)
    scene = cfg["scene"]
    expected = freeze_doc["scenes"][scene]["expected_histories"]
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
                      **AUDIT, **_quota(cfg, freeze_doc["quota_governance"], len(misses)))
        write(out / "collect.json", result)
        require(result["within_quota"], "WP2 or global quota exceeded")
        return result
