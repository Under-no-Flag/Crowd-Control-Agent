"""Unified, scene-independent Paper B §5.1.4 baseline workflow (schema 1)."""

from collections.abc import Mapping
from dataclasses import fields, is_dataclass
from pathlib import Path

from ..evaluation.open_scene_metrics import NativeOrderV2, paired_facts_v2, score_task_v2, summarize_v2
from ..methods.assessment.paper_b_v2.adapters import builtin_registry
from ..methods.assessment.paper_b_v2.contracts import (
    BenchmarkTask, MethodDecision, ObservationPacket, WorldState,
)
from ..methods.assessment.paper_b_v2.decision import validate_evaluation_seeds
from ..methods.assessment.paper_b_v2.feedback import B1Calibration, FeedbackBand
from ..methods.assessment.paper_b_v2.physres_active import METHOD_ID as PHYSRES_ACTIVE_ID, PhysResActive
from ..methods.assessment.paper_b_v2.query_ledger import ArchiveTableBackend
from ..methods.assessment.paper_b_v2.registry import builtin_method_registry
from ..provenance import digest, exclusive, freeze, read, sha


BENCHMARK = "paper_b_v2_baselines"
STAGES = ("plan", "register", "run", "evaluate", "verify")


def _json(value):
    if is_dataclass(value):
        return {f.name: _json(getattr(value, f.name)) for f in fields(value)}
    if isinstance(value, Mapping):
        return {str(k): _json(v) for k, v in value.items()}
    if isinstance(value, (tuple, list)):
        return [_json(v) for v in value]
    return value


def _keys(box, required, optional=()):
    if not isinstance(box, dict) or not set(required) <= set(box) <= set(required) | set(optional):
        raise ValueError(f"Expected fields {tuple(required)} with optional {tuple(optional)}")


def _read_versioned(path, key):
    box = read(path)
    _keys(box, ("schema", key))
    if type(box["schema"]) is not int or box["schema"] != 1 or not isinstance(box[key], list) or not box[key]:
        raise ValueError(f"Expected schema 1 and a nonempty {key} list at {path}")
    return box[key]


def _public_tasks(path, scenes, adapter):
    tasks = {}
    for row in _read_versioned(path, "tasks"):
        _keys(row, ("history_id", "track", "issue_s", "readings", "feature_bounds", "pool",
                    "search_seeds", "certification_seeds", "final_evaluation_seeds", "budget",
                    "epsilon_loss", "tau_cond"), ("metadata",))
        names = adapter.feature_names
        obs = ObservationPacket(row["issue_s"], row["readings"], names, row["feature_bounds"])
        pool = []
        for world in row["pool"]:
            _keys(world, ("world_id", "features", "distance"), ("support",))
            # JSON object order is not part of the schema; the scene defines feature order.
            values = world["features"]
            _keys(values, names)
            pool.append(WorldState(world["world_id"], {k: values[k] for k in names},
                                   tuple(values[k] for k in names), world["distance"], world.get("support")))
        track = row["track"]
        if track not in ("A", "B") or row["history_id"] in tasks:
            raise ValueError("Require unique history IDs and an explicit track A or B")
        task = BenchmarkTask(adapter.scene_id, row["history_id"], adapter.actions, adapter.hurdles,
                             row["epsilon_loss"], row["tau_cond"], obs, pool, row["search_seeds"],
                             row["certification_seeds"], row["budget"], row.get("metadata", {}))
        scenes.for_task(task)
        # Evaluation stream membership is registered separately and never
        # passed to methods, scene prediction, or the online outcome backend.
        seeds = validate_evaluation_seeds(task, row["final_evaluation_seeds"])
        tasks[task.history_id] = task, track, seeds
    return tasks


def _method_settings(spec, workspace, methods, inputs):
    if not isinstance(spec, dict) or not spec:
        raise ValueError("Register at least one benchmark method and its settings")
    settings = {}
    for method_id, raw in spec.items():
        if method_id not in methods.method_ids or not isinstance(raw, dict):
            raise ValueError(f"Unknown method or invalid settings: {method_id!r}")
        options = dict(raw)
        if method_id == "b1_smoothed_feedback" and "calibration" in options:
            path = workspace / options["calibration"]
            inputs["b1_calibration"] = sha(path)
            calibration = read(path)
            _keys(calibration, ("scene_id", "actions", "scales", "bands", "history_ids"))
            options["calibration"] = B1Calibration(**{
                **calibration, "bands": {a: FeedbackBand(**b) for a, b in calibration["bands"].items()},
            })
        if method_id == "b5_pretrained_deep_ens" and "checkpoint" in options:
            path = workspace / options["checkpoint"]
            inputs["b5_checkpoint"] = sha(path)
            options["checkpoint"] = path
        built = methods.build_method(method_id, **options)  # validate settings during plan
        if method_id == PHYSRES_ACTIVE_ID and isinstance(built, PhysResActive):
            options = _json(built)  # seal effective defaults and ablations
        settings[method_id] = options
    return settings


def _backend_factory(spec, workspace, adapter, factories, inputs, tasks):
    if not isinstance(spec, dict):
        raise ValueError("An explicit backend object is required")
    kind = spec.get("kind")
    if kind == "archive":
        _keys(spec, ("kind", "path"))
        path = workspace / spec["path"]
        inputs["online_archive"] = sha(path)

        def archive():
            rows = {}
            worlds = {h: {w.world_id for w in t.pool} for h, (t, _, _) in tasks.items()}
            for row in _read_versioned(path, "outcomes"):
                _keys(row, ("history_id", "world_id", "action", "seed", "margin", "J", "effective"),
                      ("facility_margins", "facility_summaries"))
                h, w, a, s = key = tuple(row[k] for k in ("history_id", "world_id", "action", "seed"))
                if (not isinstance(h, str) or h not in tasks or type(w) not in (int, str)
                        or w not in worlds[h] or a not in adapter.actions
                        or type(s) is not int or s not in tasks[h][0].search_seeds):
                    raise ValueError(f"Unregistered key in online archive: {key!r}")
                if key in rows:
                    raise ValueError(f"Duplicate online archive key: {key!r}")
                rows[key] = row
            return ArchiveTableBackend(rows)

        return archive
    if kind == "callable":
        _keys(spec, ("kind", "id"), ("settings",))
        factory = factories.get(spec["id"])
    elif kind == "native":
        _keys(spec, ("kind",), ("settings",))
        factory = getattr(adapter, "open_outcome_backend", None)
    elif kind == "none":
        _keys(spec, ("kind",))
        return lambda: None
    else:
        raise ValueError(f"Unknown outcome backend kind: {kind!r}")
    options = spec.get("settings", {})
    if not callable(factory) or not isinstance(options, dict):
        raise ValueError(f"No registered {kind} outcome backend factory or invalid settings")

    def open_backend():
        backend = factory(**options)
        if not callable(backend):
            raise ValueError("Outcome backend factory must return a callable")
        return backend

    return open_backend


def _score(decisions, reference, tasks, method_ids):
    refs = {}
    for row in _read_versioned(reference, "tasks"):
        _keys(row, ("history_id", "regime", "expected_facilities", "branches"))
        key = row["history_id"]
        if key not in tasks or key in refs:
            raise ValueError(f"Unexpected or duplicate held-out history {key!r}")
        task, track, seeds = tasks[key]
        _keys(row["branches"], task.actions)
        facilities = row["expected_facilities"]
        if not facilities or any(len(pair) != 2 for pair in facilities):
            raise ValueError("Require a registered held-out facility/metric menu")
        facts = paired_facts_v2(
            {a: [NativeOrderV2(**order) for order in orders] for a, orders in row["branches"].items()},
            seeds, expected_facilities=tuple(map(tuple, facilities)),
        )
        refs[key] = task, track, row["regime"], facts
    if set(refs) != set(tasks):
        raise ValueError("Held-out evidence must cover every registered history")
    scores, groups, seen = [], {}, set()
    for row in decisions:
        history = row["history_id"]
        task, track, regime, facts = refs[history]
        d = MethodDecision(**row["decision"])
        key = history, d.method_id
        if key in seen or d.method_id not in method_ids or not d.ranked or d.queries_used > task.budget:
            raise ValueError("Decision is duplicate, unregistered, unranked, or over budget")
        seen.add(key)
        score = score_task_v2(facts, d.action, regime, None, d.certified_baseline, d.alert,
                              task.epsilon_loss, task.hurdles, d.queries_used, d.first_counterexample,
                              d.wall_s, track=track)
        groups.setdefault(d.method_id, {}).setdefault(track, []).append(score)
        scores.append({"history_id": history, "method_id": d.method_id, **score})
    if len(seen) != len(tasks) * len(method_ids):
        raise ValueError("Incomplete registered decision panel")
    return _json({"scores": scores, "summary": {
        method: {track: summarize_v2(rows) for track, rows in tracks.items()}
        for method, tracks in groups.items()
    }})


def _unseal(path, binding):
    box = read(path)
    if box["registration_sha256"] != binding or box["sha256"] != digest(box["data"]):
        raise ValueError(f"Changed or misbound benchmark artifact: {path}")
    return box["data"]


def _seal(path, binding, data):
    freeze(path, {"registration_sha256": binding, "sha256": digest(data), "data": data})


def _command(args, preset, scenes, methods, backend_factories):
    if args.stage not in STAGES:
        raise ValueError(f"{BENCHMARK} stages: {', '.join(STAGES)}")
    if any(getattr(args, role, None) is not None for role in ("initializer", "policy", "assessment", "workers")):
        raise ValueError("This benchmark uses its registered methods and a serial runner")
    overlay = read(args.config) if args.config is not None else {}
    _keys(overlay, (), ("tasks", "methods", "backend"))
    spec = {**preset, **overlay}
    _keys(spec, ("schema", "benchmark", "scene_id", "tasks", "methods", "backend"))
    if spec["benchmark"] != BENCHMARK or type(spec["schema"]) is not int or spec["schema"] != 1:
        raise ValueError(f"Expected {BENCHMARK} schema 1")
    workspace = args.workspace.resolve()
    scenes = builtin_registry(workspace) if scenes is None else scenes
    methods = builtin_method_registry() if methods is None else methods
    adapter = scenes.get(spec["scene_id"])
    path = workspace / spec["tasks"]
    inputs = {"public_tasks": sha(path)}
    tasks = _public_tasks(path, scenes, adapter)
    settings = _method_settings(spec["methods"], workspace, methods, inputs)
    open_backend = _backend_factory(spec["backend"], workspace, adapter, backend_factories, inputs, tasks)
    package = Path(__file__).resolve().parents[1]
    sources = [Path(__file__), package / "evaluation/open_scene_metrics.py",
               *sorted((package / "methods/assessment/paper_b_v2").rglob("*.py"))]
    effective_methods = {k: settings[k] if k == PHYSRES_ACTIVE_ID else raw
                         for k, raw in spec["methods"].items()}
    registration = {
        "effective": {**spec, "methods": effective_methods},
        "inputs_sha256": inputs, "method_order": list(settings),
        "sources_sha256": {p.relative_to(package).as_posix(): sha(p) for p in sources},
        "public_bindings": {h: digest(_json(task)) for h, (task, _, _) in tasks.items()},
        "scene_feature_bounds": _json(adapter.feature_bounds),
    }
    identity = getattr(adapter, "benchmark_identity", None)
    if callable(identity):
        registration["scene_identity"] = _json(identity())
    binding = digest(registration)
    result = {"benchmark": BENCHMARK, "stage": args.stage, "scene_id": adapter.scene_id,
              "registration_sha256": binding, "histories": list(tasks), "methods": list(settings)}
    if args.stage == "plan":
        return {**result, **registration, "budgets": {h: t.budget for h, (t, _, _) in tasks.items()}}
    if args.out is None:
        raise ValueError("Use --out with a dedicated baseline benchmark directory")
    root = args.out.resolve()
    reg_path = root / "registration.json"
    decisions_path, scores_path = root / "decisions.json", root / "evaluation.json"
    with exclusive(root):
        if args.stage == "register":
            freeze(reg_path, registration)
            return result
        if not reg_path.is_file() or digest(read(reg_path)) != binding:
            raise ValueError("Run crowd-control register first; a changed registration needs a new --out")
        if args.stage == "run":
            if decisions_path.exists():
                decisions = _unseal(decisions_path, binding)
            else:
                backend = open_backend()
                decisions = [{"history_id": task.history_id, "decision": _json(
                    methods.run_method(method_id, task, scenes, backend, **options))}
                    for task, _, _ in tasks.values() for method_id, options in settings.items()]
                _seal(decisions_path, binding, decisions)
            return {**result, "decisions": len(decisions), "decisions_sha256": sha(decisions_path)}
        if args.reference is None:
            raise ValueError("Use --reference for independent held-out evidence")
        decisions = _unseal(decisions_path, binding)
        scored = {"reference_sha256": sha(args.reference), "decisions_sha256": sha(decisions_path),
                  **_score(decisions, args.reference, tasks, settings)}
        if args.stage == "evaluate":
            _seal(scores_path, binding, scored)
        elif digest(_unseal(scores_path, binding)) != digest(scored):
            raise ValueError("Independent evidence or recomputed evaluation differs from the sealed evaluation")
        return {**result, "scores": len(scored["scores"]), "summary": scored["summary"],
                "evaluation_sha256": sha(scores_path)}


def command(args, preset, *, scenes=None, methods=None, backend_factories=None):
    """Dispatch the CLI; embedded runners may inject registries and backend factories."""
    try:
        return _command(args, preset, scenes, methods, backend_factories or {})
    except (KeyError, TypeError) as exc:
        raise ValueError(f"Invalid {BENCHMARK} input: {exc}") from exc
