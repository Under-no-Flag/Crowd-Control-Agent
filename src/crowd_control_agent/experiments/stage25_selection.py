"""Paper B Stage 2.5. Read-only search replay and separate paired validation."""

import csv
import gzip
import json
from concurrent.futures import ThreadPoolExecutor
from dataclasses import replace
from itertools import product
from statistics import mean, median
from math import isfinite

from ..analysis import track_a_projection
from ..analysis.tango_paired import non_inferiority_verdict
from ..evaluation.open_scene_metrics_v3 import Rule, pair_panel, soft_metrics
from ..methods.assessment.paper_b_v2.contracts import WorldState
from ..methods.assessment.paper_b_v2.interfaces import ObservationModel
from ..methods.assessment.paper_b_v2.physres_v4 import METHOD_ID
from ..methods.assessment.paper_b_v2.registry import builtin_method_registry
from ..provenance import digest, exclusive, read, sha, write
from .qualification_replay import binomial_upper, modes, require
from .track_a import fuzimiao, fuzimiao_phase3, itaewon, phase3_core as core

ID = "paper_b_stage25_selection"
COUNTS = {"fzm": 24, "itw": 22}
BASELINES = {"B3-Mitig": "b3_map_crn_mitig", "B4-Mitig": "b4_cvar_saa_mitig"}
VARIANTS = {"A4a", "A4a-lin", "A4a-noLR", "A5o", "A5o-lin", "A5o-noLR"}
OVERLAY = {"methods", "tracks", "cumulative_filled_branches", "allow_partial_eval"}
AUDIT = dict(eval_order_leaks=0, cert_order_leaks=0, search_stream_only=True)
DIRECT, CONDITIONAL = "仅直接下发", "含即时条件触发"


def _validate(cfg):
    scenes = cfg["scenes"]
    require(isinstance(scenes, list) and all(isinstance(x, str) for x in scenes)
            and set(scenes) <= {"fzm", "itw"} and len(scenes) == len(set(scenes)) == 2
            and set(cfg["panels"]) == set(scenes), "Invalid Stage 2.5 scenes")
    require(cfg["id"] == cfg["benchmark"] == ID and cfg["budget"] == 32
            and cfg["source_freeze_sha256"] == core.EXPECTED and cfg["wp1_quota_limit"] == 4500,
            "Invalid Stage 2.5 registration")
    tracks = cfg["tracks"]
    require(isinstance(tracks, list) and tracks and all(isinstance(x, str) for x in tracks)
            and set(tracks) <= {"n15", "n00"}
            and len(tracks) == len(set(tracks)), "Invalid tracks")
    filled = cfg.get("cumulative_filled_branches", 0)
    require(type(filled) is int and filled >= 0 and type(cfg.get("allow_partial_eval", False)) is bool,
            "Invalid quota or partial evaluation setting")
    seen = set()
    require(isinstance(cfg["methods"], list) and cfg["methods"], "No methods")
    for spec in cfg["methods"]:
        require(isinstance(spec, dict), "Expected method specification")
        label = spec.get("label")
        require(isinstance(label, str), "Invalid label")
        expected = dict(label=label, method_id=BASELINES.get(label, METHOD_ID), confirm_orders=1)
        if label == "A4a-c2":
            expected.update(variant="A4a", confirm_orders=2)
        elif label in VARIANTS:
            expected.update(variant=label)
        else:
            require(label in BASELINES, "Unknown method")
        require(spec == expected and type(spec["confirm_orders"]) is int and label not in seen,
                "Invalid or duplicate method")
        seen.add(label)


def command(args, preset):
    require(args.stage in ("plan", "collect", "evaluate"), "Unsupported Stage 2.5 stage")
    require(all(getattr(args, k, None) is None for k in
                ("assessment", "initializer", "policy", "dispatch_config", "frozen_workspace")),
            "Unsupported Stage 2.5 override")
    overlay = read(args.config) if getattr(args, "config", None) else {}
    require(isinstance(overlay, dict) and set(overlay) <= OVERLAY, "Invalid Stage 2.5 overlay")
    cfg = {**preset, **overlay}
    _validate(cfg)
    root = args.workspace.resolve()
    require(sha(root / core.FREEZE) == core.EXPECTED, "Changed source freeze")
    workers = getattr(args, "workers", None)
    workers = 1 if workers is None else workers
    require(type(workers) is int and workers > 0, "Invalid workers")
    if args.stage == "plan":
        return dict(preset=cfg, native_runs=0, cache_only=True, histories=COUNTS)
    require(args.out is not None, "Supply --out")
    reference = (getattr(args, "reference", None) or root / "native_banks").resolve()
    out = (args.out / ID).resolve()
    for bank in (reference, (root / "native_banks").resolve()):
        require(not out.is_relative_to(bank), "Separate --out from the native archives")
    with exclusive(out):
        if args.stage == "collect":
            return collect(root, reference, out, cfg, workers)
        return evaluate(root, reference, out, cfg)


def _design(root, scene):
    preset = read(root / "config/experiments/presets" / f"{scene}_ta_val_search.json")
    protocol = read(root / preset["protocol"])
    document = read(root / preset["histories_file"])
    enroll = fuzimiao.common.validate_and_enroll if scene == "fzm" else itaewon.enroll
    rows = enroll(document, protocol, active_splits=("validation",))["splits"]["validation"]
    return preset, protocol, {h["id"]: h for h in rows}


def _bank(root, reference, scene, cfg, workers):
    preset, protocol, histories = _design(root, scene)
    design = read(root / preset["scene_config"])
    bank = reference / f"{scene}_ta_val"
    search = reference / f"{scene}_ta_val_search"
    require(sha(bank / "track_a_evaluation.json") == cfg["panels"][scene]["pool"], "Changed pool")
    if scene == "fzm":
        adapter = fuzimiao_phase3.FuzimiaoSceneAdapter(root, scene_id=design["id"])
        driver = fuzimiao_phase3.driver()
    else:
        adapter = itaewon.ItaewonSceneAdapter(root, scene_id=itaewon.V21)
        adapter.scene, adapter.protocol = design, protocol
        adapter.capacity = read(root / preset["capacity_config"])
        driver = itaewon.driver()
    preset = dict(preset, val_bank_archive=str(bank), cache_only=True,
                  noise_tracks=[int(t[1:])/100 for t in cfg["tracks"]])
    ctx = core.Stage(root, search, preset, design, protocol, histories, {}, {}, workers, 1, adapter, driver)
    tasks = ctx.tasks(bank)
    admitted = {hid for tag, hid in tasks}
    require(len(admitted) == COUNTS[scene] and set(tasks) == set(product(cfg["tracks"], admitted)),
            "Incomplete public pools")
    return ctx, core.CacheOnlyBackend(ctx, tasks), tasks


def _missing(scene, backend, key):
    tag, hid, wi, action, seed = key
    keys = {key}
    if scene == "itw" and action != "u0":
        base = (tag, hid, wi, "u0", seed)
        if backend.load(base) is None:
            keys.add(base)
    return keys


def _quota(cfg, total):
    filled = cfg.get("cumulative_filled_branches", 0)
    projected = filled + total
    return dict(total_new_misses=total, cumulative_filled_branches=filled, projected_wp1=projected,
                wp1_quota_limit=cfg["wp1_quota_limit"], wp1_within_quota=projected <= cfg["wp1_quota_limit"])


def _binding(cfg, scene, tag, spec):
    fixed = {k: v for k, v in cfg.items() if k not in OVERLAY}
    return dict(scene=scene, tag=tag, method=spec, registration_sha256=digest(fixed), **AUDIT)


def _path(out, scene, tag, spec):
    return out / "seals_v4" / scene / tag / (spec["label"] + ".seal.json")


def _structure(obj):
    if isinstance(obj, dict):
        return {k: _structure(v) for k, v in obj.items() if k not in ("wall_s", "solver_wall_s", "seal_sha256")}
    if isinstance(obj, (list, tuple)):
        return [_structure(v) for v in obj]
    return obj


def _seal(out, cfg, scene, tag, spec, rows):
    path = _path(out, scene, tag, spec)
    doc = core.sealed(dict(_binding(cfg, scene, tag, spec), decisions=rows), "seal_sha256")
    if path.exists():
        original = core.checked(read(path), "seal_sha256")
        require(_structure(original) == _structure(doc), "Non-deterministic replay")
    else:
        write(path, doc)


class _HistoryMacro(core._CachedMacroAdapter):
    """A single pool per instance. Seed reservations never affect a macro rollout."""

    def __init__(self, adapter, public):
        self.public = public
        super().__init__(adapter, [public])

    def predict_macro(self, task, world, action):
        require(task.pool is self.public.pool, "Unexpected macro pool")
        return super().predict_macro(self.public, world, action)


def _replay(ctx, backend, registry, cfg, scene, tag, task):
    # Use one public macro input even when variants reserve different seed counts.
    public = replace(task, budget=cfg["budget"], certification_seeds=())
    macro = _HistoryMacro(ctx.adapter, public)
    if any(m["method_id"] == METHOD_ID for m in cfg["methods"]):
        for w, a in product(public.pool, public.actions):
            macro.predict_macro(public, w, a)
    results = {}
    for spec in cfg["methods"]:
        mid, label = spec["method_id"], spec["label"]
        settings = dict(soft=tuple(cfg["panels"][scene]["soft"]), rule=Rule(**cfg["anchor"]))
        active = public
        if mid == METHOD_ID:
            active = replace(public, search_seeds=public.search_seeds[:1 + spec["confirm_orders"]])
            settings.update(variant=spec["variant"], calibrated=cfg["calibrated_radii"][task.scene_id],
                            focus_after=tuple(cfg["focus_after"]), focus_share=tuple(cfg["focus_share"]))
        try:
            row = core.run_decision(ctx, backend, tag, active, (label, mid, settings, False, ()),
                                    cfg["budget"], None, adapter=macro, registry=registry)
            results[label] = (row, set())
        except core._CacheMissError as exc:
            results[label] = (None, _missing(scene, backend, exc.args[0]))
    return results


def collect(root, reference, out, cfg, workers):
    registry = builtin_method_registry(include_v4=True)
    summary, total = {}, 0
    for scene in cfg["scenes"]:
        ctx, backend, tasks = _bank(root, reference, scene, cfg, workers)
        misses, reports = set(), []
        for tag in cfg["tracks"]:
            batch = [tasks[t, h] for t, h in sorted(tasks) if t == tag]
            with ThreadPoolExecutor(workers) as pool:
                jobs = [pool.submit(_replay, ctx, backend, registry, cfg, scene, tag, task) for task in batch]
                results = [job.result() for job in jobs]
            # All readers have joined. The next tag has a disjoint cache namespace.
            backend.memory.clear()
            for spec in cfg["methods"]:
                label = spec["label"]
                rows = [r[label][0] for r in results if r[label][0] is not None]
                missing = set().union(*(r[label][1] for r in results))
                misses.update(missing)
                complete = len(rows) == COUNTS[scene] and not missing
                if complete:
                    _seal(out, cfg, scene, tag, spec, rows)
                reports.append(dict(tag=tag, label=label, completed=len(rows), sealed=complete,
                                    missing=len(missing)))
        path = out / f"missing_cells_{scene}.json"
        write(path, [core.cell_dict(key) for key in sorted(misses)])
        summary[scene] = dict(methods=reports, manifest=str(path), missing=len(misses))
        total += len(misses)
    result = dict(scenes=summary, native_runs=0, **_quota(cfg, total))
    write(out / "collect.json", dict(result, preset=cfg))
    require(result["wp1_within_quota"], "WP1 quota exceeded")
    return result


def _load(out, cfg):
    complete, skipped, hashes = {}, [], {}
    for spec in cfg["methods"]:
        label = spec["label"]
        groups = {}
        for scene, tag in product(cfg["scenes"], cfg["tracks"]):
            path = _path(out, scene, tag, spec)
            if not path.exists():
                continue
            doc = core.checked(read(path), "seal_sha256")
            require(all(doc.get(k) == v for k, v in _binding(cfg, scene, tag, spec).items()),
                    "Seal registration mismatch")
            rows = doc["decisions"]
            index = {r["history_id"]: r for r in rows}
            require(len(index) == len(rows), "Duplicate history")
            if len(index) != COUNTS[scene]:
                continue
            for row in rows:
                require(all(row.get(k) == v for k, v in AUDIT.items())
                        and row["decision"]["method_id"] == spec["method_id"]
                        and row["budget"] == cfg["budget"]
                        and 0 <= row["queries_used"] == row["decision"]["queries_used"] <= cfg["budget"]
                        and isfinite(row["solver_wall_s"]) and row["solver_wall_s"] > 0, "Invalid decision record")
            groups[scene, tag] = index
            hashes[path.relative_to(out).as_posix()] = doc["seal_sha256"]
        if len(groups) == len(COUNTS) * len(cfg["tracks"]):
            complete[label] = groups
        else:
            skipped.append(label)
    require(not skipped or cfg.get("allow_partial_eval"), f"Incomplete seals: {skipped}")
    return complete, skipped, hashes


def _features(root, reference, scene, panel, histories):
    path = reference / f"{scene}_ta_val_truth" / "truth_evaluation.json"
    truth = track_a_projection.checked_file(path, panel["truth"])
    rows = truth["results"]
    # Original Phase 3 archives retain the digest only (ground_truth).
    # Reconstruct exclusively here, after sealing, and verify every draw.
    if any("truth_state" not in rows[h] for h in histories):
        _, protocol, enrolled = _design(root, scene)
        draw = fuzimiao.hidden_truth_state if scene == "fzm" else itaewon.hidden_truth_state
    features = {}
    for hid in histories:
        row = rows[hid]
        if "truth_state" in row:
            features[hid] = row["truth_state"]["features"]
        else:
            state = draw(enrolled[hid], protocol, mode=truth["truth_state_mode"])
            require(digest(state) == row["truth_state_sha256"], "Hidden state mismatch")
            features[hid] = state
    return features


def _action(decision, features, delivery):
    rule = decision["conditional_thresholds"]
    if delivery == CONDITIONAL and rule:
        rect = rule["thresholds"]
        world = WorldState(0, features, tuple(features.values()), 0.)
        model = ObservationModel(tuple(features))
        if model.guaranteed_triggers([world], rect):
            return rule["action"], True
        for fb in rule.get("fallback_rules") or ():
            if model.guaranteed_triggers([world], fb["thresholds"]):
                return fb["action"], True
    return decision["action"], False


def _score(row, features, delivery, pairs, soft, rule):
    aid, triggered = _action(row["decision"], features, delivery)
    base = next(iter(pairs.values())).baseline
    paid = aid != "u0"
    selected = pairs[aid].action if paid else base
    grade = pairs[aid].classify(rule)[0] if paid else "fallback"
    hard = selected.events.keys() - soft
    harm = paid and pairs[aid].harm
    require(grade != "?" and harm is not None and (hard or not selected.missing)
            and base.cost > 0 and base.violated is not None, "Unresolved truth outcome")
    return dict(history_id=row["history_id"], action=aid, triggered=triggered, grade=grade,
                EIR=int(grade in ("C1", "C2")), ECR=int(grade == "C1" and base.violated),
                saving=int(grade == "C1" and not base.violated), EMR=int(grade == "C2"),
                HAIR=int(harm), viol=int(selected.violated), hard=int(bool(hard)),
                wes=selected.wes, wes_h=max((selected.events[k][0] for k in hard), default=0.)
                if selected.wes is not None else None,
                cost=selected.cost, baseline_cost=base.cost, rdr=1-selected.cost/base.cost,
                queries=row["queries_used"], solver_ms=1000*row["solver_wall_s"])


def _summary(rows):
    n = len(rows)
    # Match qualification_replay: event columns are counts with denominator n.
    counts = {k: sum(r[k] for r in rows) for k in ("EIR", "ECR", "EMR", "saving", "HAIR", "viol", "hard")}
    severity = {k: mean(r[k] for r in rows) if all(r[k] is not None for r in rows) else None
                for k in ("wes", "wes_h")}
    return dict(n=n, **counts, **severity, HAIR_upper=binomial_upper(counts["HAIR"], n),
                net=1-sum(r["cost"] for r in rows)/sum(r["baseline_cost"] for r in rows),
                mean_rdr=mean(r["rdr"] for r in rows), median_rdr=median(r["rdr"] for r in rows),
                mean_queries=mean(r["queries"] for r in rows), mean_solver_ms=mean(r["solver_ms"] for r in rows))


def _tables(cfg, complete, data, features):
    summaries, history, paired = [], [], []
    primary = {}
    rules = modes(cfg)
    for tax in ("Tax-S", "Tax-H"):
        material = {}
        for scene in cfg["scenes"]:
            panel = cfg["panels"][scene]
            for hid, h in sorted(data[scene]["histories"].items()):
                soft = soft_metrics(h["menu"], panel, tax)
                material[scene, hid] = pair_panel(h["truth"], panel, soft), soft
        for mode, delivery, tag, label in product(("M-Strict-Inf", "M-Strict-Cap", "M-Mitig"),
                                                   (DIRECT, CONDITIONAL), cfg["tracks"], complete):
            fields = dict(tax=tax, mode=mode, delivery=delivery, tag=tag, method=label)
            rows = []
            for (scene, hid), (pairs, soft) in material.items():
                row = complete[label][scene, tag][hid]
                score = _score(row, features[scene][hid], delivery, pairs, soft, rules[mode])
                rows.append(dict(fields, scene=scene, **score))
            history.extend(rows)
            for scene in (*cfg["scenes"], "all"):
                subset = rows if scene == "all" else [r for r in rows if r["scene"] == scene]
                summaries.append(dict(fields, scene=scene, **_summary(subset)))
            if (tax, mode, delivery) == ("Tax-S", "M-Mitig", CONDITIONAL):
                primary[tag, label] = rows
    for tag, (simple, ref) in product(cfg["tracks"], cfg["paired_comparisons"]):
        if simple not in complete or ref not in complete:
            continue
        x, y = primary[tag, simple], primary[tag, ref]
        verdict = non_inferiority_verdict(
            [r["EIR"] for r in x], [r["EIR"] for r in y], [r["HAIR"] for r in x], [r["HAIR"] for r in y],
            [b["solver_ms"]/a["solver_ms"] for a, b in zip(x, y, strict=True)])
        paired.append(dict(tag=tag, simple=simple, ref=ref, **verdict))
    return dict(methods=summaries, paired_tango=paired, per_history=history)


def evaluate(root, reference, out, cfg):
    complete, skipped, hashes = _load(out, cfg)
    data = json.loads(gzip.decompress(track_a_projection.project(reference, cfg["panels"])))
    features = {}
    for scene in cfg["scenes"]:
        histories = data[scene]["histories"]
        require(len(histories) == COUNTS[scene], "Wrong admitted history count")
        for label, groups in list(complete.items()):
            if any(set(groups[scene, tag]) != set(histories) for tag in cfg["tracks"]):
                require(cfg.get("allow_partial_eval"), "Incomplete history coverage")
                skipped.append(label)
                del complete[label]
        features[scene] = _features(root, reference, scene, cfg["panels"][scene], histories)
    tables = _tables(cfg, complete, data, features)
    paired_fields = ["tag", "simple", "ref", "n", "b", "c", "delta_eir", "tango_lower_95", "delta_hair",
                     "simple_hair_upper_95", "ref_hair_upper_95", "median_speedup", "mcnemar_p", "non_inferior"]
    folder = out / "eval"
    folder.mkdir(exist_ok=True)
    files = {}
    for name, rows in tables.items():
        path = folder / f"stage25_{name}.csv"
        with path.open("w", encoding="utf-8-sig", newline="") as stream:
            fields = list(rows[0]) if rows else (paired_fields if name == "paired_tango" else [])
            writer = csv.DictWriter(stream, fieldnames=fields)
            writer.writeheader()
            writer.writerows(rows)
        files[path.name] = dict(rows=len(rows), sha256=sha(path))
    result = dict(completed_methods=list(complete), skipped_methods=skipped, files=files, native_runs=0)
    write(folder / "receipt.json", dict(result, preset=cfg, seals=hashes))
    return result
