"""Build and exercise the registered urban control layout without changing frozen runs."""

from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

from ..analysis.gate1_trajectory_review import source_ledger
from ..config.experiment import identifier
from ..orchestration.native_capacity import MAX_WORKERS, THREADS
from ..provenance import digest, exclusive, freeze, read, sha
from ..simulation.massmotion import run_native_job
from ..simulation.urban_control_geometry import compile_layout, STATION_SOURCE, STATION
from ..simulation.urban_gate1 import make_job, run_trial, select_pilot, verify_trial
from .urban_acceptance import candidate
from .urban_bank import require


PILOT_REPORT = "actuation_verified.json"


def build_model(root, folder, scene, layout):
    path = Path(__file__).parents[1] / "simulation"
    worker = path / "urban_control_geometry_sdk.py"
    patcher = root / "scripts/reference_network_sdk.py"
    job = {"mode": "build", "model": str(root / scene["model"]), "base_sha256": scene["model_sha256"],
           "layout": layout, "source_dir": str(path.resolve()), "scripts": str(patcher.parent),
           "builder_sha256": sha(worker), "patcher_sha256": sha(patcher)}
    receipt = run_native_job(folder, job, ["controls.mm"], worker, "CROWD_CONTROL_URBAN_GEOMETRY")
    model = folder / "controls.mm"
    require(sha(model) == receipt["model_sha256"], "Derived native model failed checksum verification")
    return model, receipt


def branch_job(root, folder, scene, protocol, history, pilot, seed, layout, action):
    job = make_job(root, folder, scene, protocol, history, pilot, seed, threads=scene.get("simulation_threads", THREADS),
                   issue_anchored_resident_dwell=True)
    for row in job["roster"]:
        if row["origin"] == "S_STATION":
            row["origin"] = STATION_SOURCE
    job["roster_sha256"] = digest(job["roster"])
    job["pieces"].extend(layout["extra_pieces"])
    source = Path(__file__).parents[1] / "simulation"
    job.update(action=action, control_layout=layout, use_legal_rerouting="graph",
               use_gate_fifo=any(row["kind"] == "wave_meter" for row in action["mechanisms"]),
               actuator_sources={name: sha(source/name) for name in (
                   "urban_gate2_native.py", "urban_gate2_diversion.py", "urban_gate2_fifo.py")})
    return job


def summarize(branches, launch, station, actions, threads=THREADS, max_workers=MAX_WORKERS):
    paired = {(row["roster_sha256"], row["seed"], row["simulation_threads"], row["preissue_state_sha256"],
               row["public_observation_sha256"]) for row in branches.values()}
    require(len(paired) == 1 and all(row["simulation_threads"] == threads for row in branches.values()), "Paired native controls differ before the cutoff")
    rows = {}
    action_defs = {action["id"]: action for action in actions}
    for ident, result in branches.items():
        native = result["actuation"]
        borrow = native["borrowed_lane"]
        route_entries = native["route_entries"]
        cleared = (result["desired_arrivals"] == result["departed"] and result["max_mass_residual"] == 0
                   and result["exit_errors"] == result["pending_outside"] == 0)
        station_outbound = {r["roster_id"] for r in route_entries if r["route"] == STATION and
                            r["direction"] == "south_to_north"}
        order = native["approach_diversions"]
        diversions = {(r["roster_id"], r["route"]) for r in order["orders"]} if order else set()
        actual = {(r["roster_id"], r["route"]) for r in route_entries}
        diverted = len(diversions & actual)
        wave = native["wave"]
        admitted, departed, upstream_waiting = station[ident]
        statistics = {"arrivals": result["desired_arrivals"], "departed": result["departed"],
                      "max_mass_residual": result["max_mass_residual"], "full_clearance": cleared,
                      "forbidden_entries": len(native["forbidden_new_entries"]),
                      "gate_state_errors": len(native["state_errors"]), "station_outbound_crossings": len(station_outbound),
                      "station_admitted": len(admitted), "station_completed": len(departed),
                      "station_upstream_waiting": upstream_waiting,
                      "actual_diversions": diverted, "borrowed_lane": borrow}
        if wave:
            statistics["wave"] = {"target": wave["target"], "open_crossings": sum(r["actual"] for r in wave["throughput"]),
                                  "red_crossings": sum(r["actual"] for r in wave["throughput"] if not r["limit"]),
                                  "quota_violations": len(wave["capacity_or_phase_violations"]),
                                  "unauthorized_crossings": len(wave["fifo"]["unissued_crossings"]),
                                  "waiting_people": wave["waiting_people"],
                                  "waiting_outside_b_person_frames": wave["waiting_outside_b_person_frames"],
                                  "observed_spillback_frames": wave["observed_spillback_frames"]}
        mechanisms = {r["kind"] for r in action_defs[ident]["mechanisms"]}
        checks = {
            "full_clearance": cleared,
            "zero_forbidden_entries": not native["forbidden_new_entries"] and not native["state_errors"],
            "station_exit_is_mandatory": bool(station_outbound) and departed <= station_outbound <= admitted,
            "borrow_entry_and_clearance": not borrow["entry_outside_window"] and not borrow["occupancy_at_end"]
                    and (borrow["used_floor"] > 0 if "lane_to_walkable_buffer" in mechanisms else borrow["used_floor"] == 0),
        }
        if "one_way" in mechanisms:
            checks["legal_diversion"] = diverted > 0
        if "lane_to_walkable_buffer" in mechanisms:
            checks["controlled_borrow_transfer"] = (borrow["westbound_completions"] > 0 and
                len(borrow["transfer_orders"]) == borrow["westbound_completions"] + borrow["canceled_before_entry"])
        if wave:
            values = statistics["wave"]
            checks["wave_actuated"] = (values["open_crossings"] > 0 and values["waiting_people"] > 0
                and not any(values[k] for k in ("red_crossings", "quota_violations", "unauthorized_crossings",
                                                "waiting_outside_b_person_frames")))
        rows[ident] = {**statistics, "checks": checks, "physical_probe_passed": all(checks.values())}
    intervals = sorted((record[key], effect) for record in launch.values()
                       for key, effect in (("started_unix_ns", 1), ("finished_unix_ns", -1)))
    active = peak = 0
    for _, effect in intervals:
        active += effect
        peak = max(peak, active)
    require(peak <= max_workers and all(r["threads"] == threads and r["exit_code"] == 0
                and len(r["other_console_pids_at_start"]) < max_workers for r in launch.values()),
            "Native process receipts do not match the host resource policy")
    return {"actions": rows, "same_preissue_prefix": True, "simulation_threads": threads,
            "observed_parallel_consoles": peak, "processes": launch,
            "all_physical_probes_passed": all(r["physical_probe_passed"] for r in rows.values()),
            "formal_benchmark_allowed": False}


def verify_pilot(folder, actions, *, threads=None, max_workers=None):
    threads = THREADS if threads is None else threads
    branch = {a["id"]: verify_trial(folder/a["id"]) for a in actions}
    def _thread_logged(name):
        text = (folder/name/"UrbanODLog.txt").read_text(encoding="utf-8")
        return (f"Threading initialized with a maximum of {threads} thread" in text
                or (threads == 1 and "Threading disabled." in text))

    require(all(_thread_logged(name) for name in branch),
            "The native logs do not confirm the registered thread count")
    launch = {name: read(folder/name/"gate1_process.json") for name in branch}
    if max_workers is None:
        if threads == 1:
            limits = [r.get("host_slot_limit", 24) for r in launch.values()]
            require(all(type(v) is int and 1 <= v <= 48 for v in limits),
                    "Invalid Wine host_slot_limit in native process receipt")
            max_workers = max(limits, default=24)
        else:
            max_workers = MAX_WORKERS
    station = {name: source_ledger(folder/name, STATION_SOURCE) for name in branch}
    return summarize(branch, launch, station, actions, threads, max_workers)


def command(args, preset):
    require(args.stage in ("plan", "register", "build", "qualify", "verify")
            and args.workers in (None, 1, MAX_WORKERS)
            and not any(getattr(args, option) for option in ("initializer", "policy", "assessment", "bank_dir")),
            "Use plan, register, build, qualify or verify with up to two workers")
    root = args.workspace.resolve()
    output = (args.out or root/"artifacts/unified").resolve() / identifier(preset["id"])
    settings = read(args.config) if args.config else {}
    require(set(settings) <= {"pilot_id", "actions"}, "Select a registered pilot and actions")
    parent = read(root/preset["parent"])
    scene, protocol, splits, _, parent_identity = candidate(root, parent, root/parent["candidate_archive"])
    all_actions = [action["id"] for action in scene["actions"]]
    selected = settings.get("actions", all_actions)
    require(isinstance(selected, list) and selected and all(name in all_actions for name in selected)
            and len(selected) == len(set(selected)), "Select distinct registered actions")
    actions = [action for action in scene["actions"] if action["id"] in selected]
    report = (PILOT_REPORT if len(actions) == len(all_actions) else
              "actuation_verified_" + "-".join(action["id"] for action in actions) + ".json")
    history, pilot, seed = select_pilot(protocol, {"histories": splits["calibration"]}, settings.get("pilot_id"))
    layout = compile_layout(read(root/scene["geometry"]), read(root/preset["layout"]))
    plan = {"release": str(output/"release.json"), "pilot": pilot["id"], "history_seed": seed, "threads": THREADS,
            "max_local_workers": MAX_WORKERS, "selected_actions": [a["id"] for a in actions],
            "layout": {k:v for k,v in layout.items() if k != "extra_pieces"}}
    if args.stage == "plan":
        return plan
    manifest = output/"release.json"
    with exclusive(output):
        release = {"source": parent_identity, "layout_sha256": sha(root/preset["layout"]),
                   "layout": layout, "native_threads": THREADS}
        if args.stage == "register":
            freeze(manifest, release)
            return plan
        require(manifest.is_file() and digest(read(manifest)) == digest(release), "Register the same physical layout before use")
        layout = read(manifest)["layout"]
        if args.stage == "verify":
            require(args.reference.resolve() == manifest, "Use this layout's release.json as reference")
            assets = read(output/"model/build_files.json")
            require(set(assets) == {"controls.mm", "build_receipt.json"} and
                    all(sha(output/"model"/name) == value for name, value in assets.items()),
                    "Derived native model or build receipt changed")
            measured = verify_pilot(output/pilot["id"], actions)
            require(measured == read(output/pilot["id"]/report), "Changed control pilot report")
            return {**plan, **measured}
        model, built = build_model(root, output/"model", scene, layout)
        if args.stage == "build":
            return {**plan, "build": built}
        effective = {**scene, "model": str(model), "model_sha256": built["model_sha256"], "simulation_threads": THREADS}
        directory = output/pilot["id"]
        def run(action):
            folder = directory/action["id"]
            job = branch_job(root, folder, effective, protocol, history, pilot, seed, layout, action)
            return run_trial(folder, job)
        with ThreadPoolExecutor(max_workers=args.workers or MAX_WORKERS) as workers:
            list(workers.map(run, actions))
        measured = verify_pilot(directory, actions)
        freeze(directory/report, measured)
        return {**plan, **measured}
