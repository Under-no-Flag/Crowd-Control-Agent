"""Isolated native corner panels for the Qinhuai walkable v3 project."""

from concurrent.futures import ThreadPoolExecutor
from copy import deepcopy
import os
from pathlib import Path
import sys

from ..orchestration.native_capacity import MAX_WORKERS, THREADS, reserve_workers
from ..orchestration.wine_throughput import win
from ..provenance import digest, exclusive, freeze, read, sha
from ..simulation import fuzimiao as fzm, massmotion
from . import track_b_regime_probe as probe
from .lkf_track_b import PRODUCTS, branch_folder, path_preflight

PACKAGE = Path(__file__).resolve().parents[1]
SDK = PACKAGE / "simulation"
WORKER = SDK / "fuzimiao_sdk.py"
KEY = "CROWD_CONTROL_FZM"


def panel_members(candidates, protocol):
    """Predeclare overlapping views of one native pool. No reweighting or new launches."""
    sources = {c["id"]: c for c in candidates}
    panels = {}
    for panel in protocol.get("panels", ()):
        name = panel["id"]
        if (name in sources or name in panels or panel["target_regime"] not in probe.TARGET_REGIMES
                or set(panel) != {"id", "target_regime", "slices"}):
            raise ValueError("Invalid derived panel")
        members, seeds, states = [], set(), set()
        for key, start, stop in panel["slices"]:
            if key not in sources or not 0 <= start < stop <= len(sources[key]["corner_states"]):
                raise ValueError("Invalid panel member range")
            seeds.add(sources[key]["seed"])
            for i in range(start, stop):
                members.append((key, i))
                states.add(sources[key]["corner_states"][i]["planned_population_sha256"])
        if len(members) != len(states) or len(seeds) != 1 or len(members) != 32:
            raise ValueError("Derived panels need 32 distinct worlds from the same history")
        panels[name] = dict(target_regime=panel["target_regime"], members=members)
    return panels


def design(root, out, preset):
    scene, capacity, protocol = (read(root / preset[k]) for k in ("scene_config", "capacity_config", "protocol"))
    if (scene["adapter"] != "fzm_v3" or protocol["track"] != probe.TRACK or
            protocol["included_in_main_denominator"] is not False
            or protocol["formal_benchmark_allowed"] is not False or protocol["tau_cond"] != .2
            or [a["id"] for a in scene["actions"]] != ["u" + str(i) for i in range(6)]):
        raise ValueError("Invalid Fuzimiao protocol or action order")
    if "sign_inset_m" in scene:
        if (protocol["criterion"] != "mean_trip_seconds_excluding_voluntary_dwell_plus_excess_exposure"
                or capacity.get("buffer_limit") != "external_fifo_slots" or
                capacity["external_slot_area_m2"] * capacity["external_queue_density_people_m2"]
                != capacity["outside_pending_people"]):
            raise ValueError("Mismatched B3 external buffer or cost specification")
    elif protocol["criterion"] != "mean_trip_seconds_excluding_voluntary_dwell":
        raise ValueError("Unknown Fuzimiao criterion")
    for k in ("geometry", "model"):
        if sha(root / scene[k]) != scene[k+"_sha256"]:
            raise ValueError("Frozen Qinhuai input changed: " + k)
    wine = sys.platform == "linux"
    console = Path(os.environ["MM_CONSOLE"]) if wine else massmotion.CONSOLE
    if sha(console) != preset["engine_sha256"]:
        raise ValueError("Unexpected MassMotion engine")
    geometry = read(root / scene["geometry"])
    network = fzm.RiverNetwork(geometry)
    audit = network.audit(scene)
    layout = fzm.compile_layout(scene, geometry, network)
    candidates = deepcopy(preset["candidates"])
    longest = str(path_preflight(out, candidates, scene["actions"]))
    if len(longest) + (2 if wine else 0) >= 185:
        raise ValueError("Fuzimiao database path too long")
    for c in candidates:
        if (set(c) != {"id", "target_regime", "seed", "corner_states", "demand"} or
                c["demand"] != {"curve": "paired_pulse"} or len(c["id"]) > 20):
            raise ValueError("Invalid Fuzimiao panel")
        seen = set()
        for w in c["corner_states"]:
            if set(w) != {"id", "state"}:
                raise ValueError("Only registered Qinhuai arrivals are supported")
            pop = fzm.population(scene, c["seed"], w["state"])
            w["planned_arrivals"] = len(pop["roster"])
            w["planned_population_sha256"] = digest(pop)
            if w["planned_population_sha256"] in seen or (wine and w["planned_arrivals"] > 3000):
                raise ValueError("Duplicate or oversized world")
            seen.add(w["planned_population_sha256"])
    panels = panel_members(candidates, protocol)
    sources = ["simulation/" + x + ".py" for x in (
        "fuzimiao", "fuzimiao_sdk", "lkf_gate1_sdk", "lkf_gate2_native", "lkf_scene",
        "urban_gate1_sdk", "urban_geometry", "urban_control_geometry", "lkf_control_geometry", "massmotion")]
    sources += ["experiments/fuzimiao_track_b.py", "experiments/track_b_regime_probe.py",
                "orchestration/native_capacity.py", "orchestration/wine_throughput.py"]
    if wine:
        sources.append("orchestration/fuzimiao_wine.py")
    threads = 1 if wine else THREADS
    return dict(preset={**preset, "dispatch_resources": {**preset["dispatch_resources"], "threads": threads}},
                scene=scene, capacity=capacity, protocol=protocol, candidates=candidates,
                layout=layout, route_audit=audit, panels=panels, people_mmdb_max_path=longest, wine=wine,
                threads=threads, sources={s: sha(PACKAGE / s) for s in sources},
                included_in_main_denominator=False, formal_benchmark_allowed=False)


def job_for(root, plan, c, w, action):
    path = win if plan["wine"] else str
    scene, layout = plan["scene"], plan["layout"]
    data = fzm.population(scene, c["seed"], w["state"])
    if digest(data) != w["planned_population_sha256"]:
        raise ValueError("Changed registered demand")
    issue, fps = scene["issue_s"], scene["fps"]
    inventory = sorted({k for a in scene["actions"] for m in a["mechanisms"]
                        for k in m.get("allowed", m.get("gated_approaches", []))})
    return dict(mode="gate1", source_dir=path(SDK), model=path(root/scene["model"]),
                model_sha256=scene["model_sha256"], geometry=path(root/scene["geometry"]),
                geometry_sha256=scene["geometry_sha256"], simulation_threads=plan["threads"],
                seed=c["seed"], fps=fps, issue_frame=issue*fps, gate_inventory=inventory,
                stop_frame=(issue+scene["control_duration_s"])*fps, frames=(issue+scene["after_issue_s"])*fps,
                action=action, population=data, population_sha256=digest(data), resident_nodes={},
                routing=layout["routing"][action["id"]], sample_s=scene["observations"]["sample_s"],
                lags=scene["observations"]["base_latency_s"], included_in_main_denominator=False,
                formal_benchmark_allowed=False, source_sha256=plan["sources"],
                **{k: layout[k] for k in ("endpoints", "portals", "sensors", "external_nodes")})


def tasks(out, plan):
    for c in plan["candidates"]:
        for m, w in enumerate(c["corner_states"]):
            for action in plan["scene"]["actions"]:
                yield c, m, w, action, branch_folder(out, c["id"], w["id"], action["id"])


def command(args, root, out, preset, summary):
    if (getattr(args, "dispatch_config", None) or getattr(args, "reference", None)
            or not out.is_relative_to((root/"native_banks").resolve())):
        raise ValueError("Use the Fuzimiao native host under native_banks without overrides")
    from ..provenance.legacy_urban import bind_registered_fzm
    plan = bind_registered_fzm(design(root, out, preset), out)
    wine = plan["wine"]
    workers = args.workers or (24 if wine else MAX_WORKERS)
    summary.update(threads_per_branch=plan["threads"], max_workers=24 if wine else MAX_WORKERS,
                   derived_panels={k: len(p["members"]) for k, p in plan["panels"].items()},
                   output=str(out), probe_sha256=digest(plan),
                   people_mmdb_max_chars=len(plan["people_mmdb_max_path"])+(2 if wine else 0),
                   planned_arrivals={c["id"]: [w["planned_arrivals"] for w in c["corner_states"]]
                                     for c in plan["candidates"]}, route_audit=plan["route_audit"])
    if args.stage == "plan":
        return summary
    with exclusive(out):
        registered = out / "probe_plan.json"
        if args.stage == "run":
            freeze(registered, plan)
            def run_task(task):
                c, _, w, action, folder = task
                job = job_for(root, plan, c, w, action)
                if wine:
                    from ..orchestration.fuzimiao_wine import run_native
                    return run_native(folder, job, PRODUCTS, WORKER, KEY)
                massmotion.run_native_job(folder, job, PRODUCTS, WORKER, KEY)
            if wine:
                from ..orchestration.fuzimiao_wine import DEFAULT_WINE_WORKERS, run_pool
                if workers > DEFAULT_WINE_WORKERS:
                    run_pool(workers, run_task, tasks(out, plan), slot_limit=workers)
                else:
                    run_pool(workers, run_task, tasks(out, plan))
            else:
                with reserve_workers(workers, THREADS), ThreadPoolExecutor(max_workers=workers) as pool:
                    for _ in pool.map(run_task, tasks(out, plan)):
                        pass
            return {**summary, "sealed_native_branches": summary["total_branches"]}
        if digest(read(registered)) != digest(plan):
            raise ValueError("Changed Qinhuai plan")
        from ..evaluation.fuzimiao_replay import evaluate
        return evaluate(root, out, plan, workers)
