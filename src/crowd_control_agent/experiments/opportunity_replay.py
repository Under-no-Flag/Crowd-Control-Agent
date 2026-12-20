"""Cache-only independent budget replays. No scheduler, simulator or cache filling."""

from concurrent.futures import ProcessPoolExecutor, as_completed
from dataclasses import replace
import json
import lzma
from pathlib import Path

from ..analysis.v4_diagnostics import Public
from ..analysis.v4_panels import (
    restore_history,
    restore_task,
    read_bank,
    rotations,
    branch,
)
from ..evaluation.open_scene_metrics_v3 import Rule
from ..methods.assessment.paper_b_v2.registry import builtin_method_registry
from ..methods.assessment.paper_b_v2.selective import register_controls, FIXED_ID
from ..provenance import digest, sha, read, write
from .track_a.phase3_core import plain
from .v4_replay import get_macro
from . import paper_b_p0 as base
from .stage25_selection import BASELINES


class Gap(Exception):
    """First requested key absent. This is not an abstention."""


def decide(reg, label, t, macro, lookup, settings, primary):
    args = dict(soft=tuple(settings["soft"]), rule=Rule(**settings["thresholds"]))
    if label in ("v3-hier", "v2.2"):
        ref = (
            primary["primary_method"]
            if label == "v3-hier"
            else primary["fixed_references_and_ablations"]["Ours-v2.2"]
        )
        mid, args = ref["method_id"], dict(ref["settings"])
        if label == "v2.2":
            args["confirmation_reps"] = 1
    elif label in BASELINES:
        mid = BASELINES[label]
    elif label.startswith("fixed-"):
        mid = FIXED_ID
        args.update(action=label[6:])
    else:
        mid = settings["method_id"]
        args.update(
            variant=label,
            calibrated=settings["radius"],
            focus_after=tuple(settings["focus_after"]),
            focus_share=tuple(settings["focus_share"]),
        )
    if label not in BASELINES:
        t = replace(t, search_seeds=t.search_seeds[:2])
    calls = []

    def paid(hid, w, a, seed):
        if (
            hid != t.history_id
            or seed not in t.search_seeds
            or w not in macro
            or a not in t.actions
        ):
            raise ValueError("Out-of-scope lookup")
        key = (w, a, seed)
        y = lookup(key)
        if y is None:
            raise Gap(key)
        calls.append(key)
        return y

    try:
        r = reg.run_method(mid, t, Public(t, macro), paid, **args)
    except Gap as exc:
        return dict(gap=exc.args[0], calls=calls)
    cut = (
        len(calls)
        if label in BASELINES
        else sum(seed == t.search_seeds[0] for w, a, seed in calls)
    )
    if (
        len(calls) != len(set(calls))
        or len(calls) != r.queries_used
        or len(calls) > t.budget
        or (
            label not in BASELINES
            and any(
                (j < cut) != (s == t.search_seeds[0])
                for j, (_, _, s) in enumerate(calls)
            )
        )
    ):
        raise ValueError(f"Bad billing {label}")
    box = r.conditional_thresholds
    action = box["action"] if box else r.action
    ids = (
        list(box["covered_world_ids"]) if box else list(macro) if action != "u0" else []
    )
    if (
        len(set(ids)) != len(ids)
        or not set(ids) <= set(macro)
        or (bool(ids) != (action != "u0"))
        or (box and len(ids) < t.tau_cond * len(macro))
    ):
        raise ValueError("Invalid coverage")
    return dict(
        action=action,
        ids=ids,
        conditional=bool(box),
        box=box,
        calls=calls,
        search_q=cut,
        confirm_q=len(calls) - cut,
        status=r.diagnostics.get("status", r.diagnostics.get("resolution_status")),
    )


def replay(job):
    meta, part, public, cfg, primary, p, cells = job
    reg = builtin_method_registry(include_v22=True, include_v3=True, include_v4=True)
    register_controls(reg)
    if cells is None:
        h = restore_history(meta["bank"], part, meta["n"])
        s, c = meta["search"], meta["confirm"]
        t = h.task_for_order(s)
        t = replace(
            t,
            certification_seeds=(),
            search_seeds=(h.native_seeds[s], h.native_seeds[c]),
        )

        def lookup(key):
            w, a, seed = key
            return h.outcomes[h.native_seeds.index(seed)][w][a]

        row = part["tasks"][s if h.order_tasks else 0]
        extra = p["dev_extra"]
    else:
        row = part["tasks"][0]
        t = restore_task(row)
        cache = {
            (t.pool[w].world_id, a, t.search_seeds[i]): branch(y)
            for i, w, a, y in cells
        }
        if len(cache) != len(cells):
            raise ValueError("Duplicate cell")
        lookup = cache.get
        extra = p["validation_extra"]
    macro = get_macro(row, public, meta["n"])
    t = replace(t, certification_seeds=(), budget=meta["budget"])
    decisions = {}
    for method in p["methods"] + extra + ["fixed-" + a for a in t.actions[1:]]:
        active = (
            replace(t, search_seeds=t.search_seeds[:1])
            if cells is None and method in BASELINES
            else t
        )
        decisions[method] = decide(reg, method, active, macro, lookup, cfg, primary)
    return plain(dict(meta, decisions=decisions))


def jobs(args, p, validation):
    root = args.workspace
    d = root / "config/experiments"
    s = d / "presets"
    cache = args.reference
    old = read(s / "paper_b_p0.json")
    base.verify(root, old["inputs"])
    base.verify(cache, old["cache"])
    cfg = read(s / "paper_b_v4_replay.json")
    primary = read(d / "protocols/paper_b_primary_method_freeze.json")
    stage = read(s / "paper_b_stage25_selection.json")
    fit = read(cache / "verified/paper_b_v4_replay/fit.json")
    public = cache / "verified/public"
    manifest = read(public / "manifest.json")
    if validation:
        source = args.out / "input/cells.json.xz"
        if sha(source) != p["cells_sha256"]:
            raise ValueError("Changed search cache projection")
        with lzma.open(source) as f:
            data = json.load(f)
    batch = []
    for name in p["validation" if validation else "dev"]:
        scene = "fzm" if name.startswith("fzm") else "itw"
        parts = read_bank(cache / "source", name, cfg["archive_sha256"][name])["parts"]
        for part in parts:
            for r in part["tasks"]:
                key = digest(r)
                if sha(public / (key + ".json.gz")) != manifest["macros"][key]:
                    raise ValueError("Changed macro")
            t = restore_task(part["tasks"][0])
            hid = t.history_id
            meta = dict(bank=name, scene=scene, history=hid, n=len(t.pool))
            if validation:
                track = part["tag"]
                sub = data[scene]["cells"][track][hid]
                opts = dict(
                    cfg,
                    thresholds=stage["anchor"],
                    soft=stage["panels"][scene]["soft"],
                    focus_after=stage["focus_after"],
                    focus_share=stage["focus_share"],
                    radius=stage["calibrated_radii"][t.scene_id],
                )
                batch.append(
                    (dict(meta, track=track), part, public, opts, primary, p, sub)
                )
            else:
                radii = fit.get(t.scene_id, {})
                opts = dict(cfg, radius=radii.get(hid, radii.get("all", 2.0)))
                for n in (32, 96) if len(t.pool) == 96 else (len(t.pool),):
                    for search, c, e in rotations(len(part["seeds"]), 1):
                        meta2 = dict(
                            meta,
                            track=part["track"],
                            search=search,
                            confirm=c[0],
                            held=e,
                            n=n,
                        )
                        batch.append((meta2, part, public, opts, primary, p, None))
    for b in p["budget_order"]:
        for m, *extra in batch:
            yield (dict(m, budget=b), *extra)


def command(args, p):
    if (
        p["simulation"] is not False
        or sorted(p["budget_order"]) != p["budgets"]
        or p["primary_budget"] != 32
        or p["fixed"] != FIXED_ID
        or args.stage not in ("plan", "collect", "evaluate", "verify")
    ):
        raise ValueError("Offline stages only")
    if any(
        getattr(args, k, None) is not None
        for k in (
            "assessment",
            "config",
            "initializer",
            "policy",
            "dispatch_config",
            "frozen_workspace",
        )
    ):
        raise ValueError("Unexpected override")
    base.verify(args.workspace, p["inputs"])
    if args.stage == "plan":
        return dict(preset=p, native_runs=0)
    if (
        not args.reference
        or not args.out
        or args.out.resolve().is_relative_to(args.reference.resolve())
    ):
        raise ValueError("Supply separate --reference and --out")
    version = digest([sha(Path(__file__)), base.source_versions(), p])
    if args.stage == "verify":
        from ..analysis.opportunity import report

        return report(args, p, version)
    validation = args.stage == "evaluate"
    folder = args.out / ("validation" if validation else "dev")
    folder.mkdir(parents=True, exist_ok=True)
    work = list(jobs(args, p, validation))
    outputs = []
    with ProcessPoolExecutor(max_workers=args.workers or 1) as pool:
        pending = {}
        for job in work:
            path = folder / (digest(job[0]) + ".json")
            outputs.append(path)
            if not path.exists() or read(path).get("version") != version:
                pending[pool.submit(replay, job)] = path
        for i, f in enumerate(as_completed(pending)):
            try:
                result = f.result()
            except Exception:
                for task in pending:
                    task.cancel()
                raise
            write(pending[f], dict(result, version=version))
            if (i + 1) % 50 == 0:
                print(f"Replayed {i + 1}/{len(pending)}", flush=True)
    if len(outputs) != len(set(outputs)):
        raise ValueError("Duplicate fold")
    write(folder / "index.json", {x.name: sha(x) for x in outputs})
    return dict(jobs=len(work), native_runs=0)
