"""Register and collect the independent native reference for a Mode B scene."""

from concurrent.futures import ThreadPoolExecutor, as_completed
from math import ceil, floor
from pathlib import Path
from random import Random
from time import time
import sys

from ..config.experiment import identifier
from ..orchestration.native_capacity import MAX_WORKERS, THREADS
from ..provenance import digest, exclusive, freeze, read, sha, write
from ..simulation.urban_gate1 import run_trial, verify_trial
from .urban_bank import archived_inputs, load_design, registration, repository_commit, require
from .urban_gate2_reversal import forecast_support
from .urban_native_controls import branch_job


def draw_hidden_state(history, bounds, namespace):
    """Draw one physical state per history using a seed reserved for the truth generator."""
    draw_key = digest({"namespace": namespace, "history_seed": history["history_seed"]})
    rng = Random(int(draw_key, 16))
    forecast = history["demand"]["future_forecast"]
    pulse = "station_pulse_people"
    west = "station_share_to_north_west"
    lateral = "south_horizontal_rate_multiplier"

    pulse_lo = ceil(max(bounds[pulse][0], forecast[pulse]["range"][0]))
    pulse_hi = floor(min(bounds[pulse][1], forecast[pulse]["range"][1]))
    west_lo = max(bounds[west][0], forecast[west]["range"][0])
    west_hi = min(bounds[west][1], forecast[west]["range"][1])
    require(0 < pulse_lo <= pulse_hi and west_lo <= west_hi, f"No physical station draw for {history['id']}")
    counts = [(n, ceil(n * west_lo - 1e-9), floor(n * west_hi + 1e-9)) for n in range(pulse_lo, pulse_hi + 1)]
    counts = [row for row in counts if row[1] <= row[2]]
    require(bool(counts), f"No integer station-direction split for {history['id']}")
    total, lo, hi = rng.choice(counts)
    rate_ranges = [(row["range"][0] / row["point"], row["range"][1] / row["point"])
                   for row in forecast["south_lateral_people_min"].values()]
    lateral_lo = max(bounds[lateral][0], *(x[0] for x in rate_ranges))
    lateral_hi = min(bounds[lateral][1], *(x[1] for x in rate_ranges))
    require(lateral_lo <= lateral_hi, f"No common south-street rate in {history['id']}")
    stock = "north_blind_stock_people"
    dwell = "north_residual_dwell_s"
    state = {"id": history["id"], pulse: total, west: rng.randint(lo, hi) / total,
             lateral: rng.uniform(lateral_lo, lateral_hi),
             stock: rng.randint(ceil(bounds[stock][0]), floor(bounds[stock][1])),
             dwell: rng.uniform(*bounds[dwell])}
    require(not forecast_support(state, history), f"Truth generator left the frozen forecast for {history['id']}")
    return {"draw_key": draw_key, "state": state, "evaluation_seeds": history["evaluation_seeds"]}


def design(root, preset):
    bank = root / preset["candidate_archive"]
    candidate = read(root / preset["candidate_preset"])
    scene, protocol, splits, inputs = load_design(root, candidate)
    registration(root, bank, bank / "release.json", [*inputs.values(), preset["candidate_preset"]],
                 archived_inputs(scene, protocol, splits))
    acceptance = root / preset["acceptance_archive"]
    gate_status = read(acceptance / "status.json")["gates"]
    require(all(gate_status[str(gate)]["pass_gate"] is True for gate in range(4)),
            "Independent truth requires passed geometry, controls and physical metrics")
    capacity_path = root / preset["capacity_profile"]
    capacity = read(capacity_path)
    gate3 = read(acceptance / gate_status["3"]["evidence"])
    gate2 = read(root / gate_status["2"]["evidence"])
    require(capacity["scene_id"] == scene["id"]
            and gate3["analysis_sources_sha256"]["capacity_profile"] == gate2["capacity_profile_sha256"]
            == sha(capacity_path), "Hold-out scoring must use the accepted capacity profile")

    calibration = read(root / preset["native_controls"])
    archive = root / calibration["native_archive"]
    controls = read(archive / "release.json")
    model = archive / "model/controls.mm"
    model_hash = sha(model)
    layout = read(root / read(root / calibration["native_preset"])["layout"])
    require(controls["native_threads"] == THREADS and model_hash == read(model.parent / "build_files.json")[model.name]
            and sha(root / read(root / calibration["native_preset"])["layout"]) == controls["layout_sha256"]
            and controls["layout"]["id"] == layout["id"] == capacity["control_layout_id"],
            "The held-out bank requires the accepted original control layout")
    effective_scene = {**scene, "model": str(model), "model_sha256": model_hash, "simulation_threads": THREADS}
    histories = tuple(sorted(splits["validation"], key=lambda row: row["id"]))
    witnesses = {row["id"]: draw_hidden_state(row, protocol["feature_bounds"], preset["truth_draw_namespace"]) for row in histories}

    sim = root / "src/crowd_control_agent/simulation"
    contract = {
        "study": preset["id"], "scene": scene["id"], "base_commit": repository_commit(root),
        "usage": "offline_independent_truth", "split": "validation", "threads": THREADS,
        "issue_s": protocol["issue_s"], "evaluation_window": scene["evaluation_window"],
        "historical_truth_sha256": digest(witnesses),
        "source": {path.relative_to(root).as_posix(): sha(path) for path in (
            bank / "release.json", bank / "evaluation_inputs/validation_recipes.json", acceptance / "status.json",
            acceptance / gate_status["3"]["evidence"], root / gate_status["2"]["evidence"],
            archive / "release.json", capacity_path, root / preset["native_controls"], Path(__file__),
            *sorted(sim.glob("urban_gate*.py")), sim / "massmotion.py", sim / "urban_geometry.py",
        )},
        "model_sha256": model_hash, "draw_namespace": preset["truth_draw_namespace"],
        "actions": [action["id"] for action in scene["actions"]],
        "history_ids": [row["id"] for row in histories], "replicates": protocol["replicas"]["evaluation"],
        "scoring": calibration["scoring"], "formal_benchmark_allowed": False,
    }
    return effective_scene, protocol, histories, controls["layout"], capacity, witnesses, contract


def native_path(out, history, seed, arm):
    return out / "native" / history / str(seed) / arm


def native_receipt(folder, history, seed, roster, expected):
    receipt = verify_trial(folder)
    require(receipt["history_id"] == history and receipt["seed"] == seed and receipt["simulation_threads"] == THREADS
            and receipt["roster_sha256"] == roster and receipt["desired_arrivals"] == expected
            and receipt["success"] and receipt["sqlite_quick_check"] == "ok"
            and receipt["max_mass_residual"] == receipt["exit_errors"] == 0,
            f"Invalid reference history, seed or conservation record in {folder}")
    return receipt


def collect(root, out, design_inputs, workers):
    scene, protocol, histories, layout, _, witnesses, contract = design_inputs
    jobs = [(history, seed, arm) for history in histories
            for seed in history["evaluation_seeds"] for arm in scene["actions"]]
    pending = [case for case in jobs if not (native_path(out, case[0]["id"], case[1], case[2]["id"])
                                               / "gate1_launch.json").is_file()]
    checked = len(jobs) - len(pending)
    elapsed = time()
    failures = {}
    progress = out / "run_progress.json"

    def job(case):
        history, seed, action = case
        path = native_path(out, history["id"], seed, action["id"])
        native = branch_job(root, path, scene, protocol, history, witnesses[history["id"]]["state"], seed, layout, action)
        for attempt in range(2):
            try:
                run_trial(path, native)
                return native_receipt(path, history["id"], seed, native["roster_sha256"], len(native["roster"]))
            except RuntimeError:
                if attempt:
                    raise

    def counts():
        return {"planned_native_branches": len(jobs), "sealed_native_branches": checked,
                "failed": failures, "threads_per_job": THREADS, "workers": workers,
                "elapsed_s_this_run": round(time() - elapsed, 2), "formal_benchmark_allowed": False}

    write(progress, counts())
    with ThreadPoolExecutor(max_workers=workers) as pool:
        futures = {pool.submit(job, row): (row[0]["id"], row[1], row[2]["id"]) for row in pending}
        for future in as_completed(futures):
            history, seed, arm = futures[future]
            key = f"{history}/{seed}/{arm}"
            try:
                receipt = future.result()
                checked += 1
                print(f"{checked}/{len(jobs)} {key} departed {receipt['departed']}/{receipt['desired_arrivals']}",
                      file=sys.stderr, flush=True)
            except (RuntimeError, ValueError, OSError) as error:
                failures[key] = str(error)
                print(f"{key} failed: {error}", file=sys.stderr, flush=True)
            write(progress, counts())
    require(checked == len(jobs), f"Independent native truth collection is incomplete. See {progress}")
    return counts()


def command(args, preset):
    stages = ("plan", "register", "run", "evaluate", "verify")
    require(args.stage in stages and args.config is None and args.bank_dir is None
            and not any(getattr(args, role) for role in ("initializer", "assessment", "policy"))
            and args.workers in (None, 1, MAX_WORKERS), "Use plan, register, run, evaluate or verify for held-out truth")
    root = args.workspace.resolve()
    out = (args.out or root / "artifacts/unified").resolve() / identifier(preset["id"])
    inputs = design(root, preset)
    witnesses, contract = inputs[-2:]
    release = out / "release.json"
    hidden = out / "evaluation_inputs/truth_states.json"
    summary = {"release": str(release), "histories": len(witnesses), "orders_per_history": contract["replicates"],
               "planned_native_branches": len(witnesses) * contract["replicates"] * len(contract["actions"]),
               "formal_benchmark_allowed": False}
    if args.stage == "plan":
        return summary
    if args.stage in ("register", "run"):
        with exclusive(out):
            if args.stage == "register":
                freeze(hidden, witnesses)
                freeze(release, contract)
                return summary
            require(read(release) == contract and digest(read(hidden)) == contract["historical_truth_sha256"],
                    "The registered independent truth inputs changed")
            return collect(root, out, inputs, args.workers or MAX_WORKERS)
    require(args.reference.resolve() == release and read(release) == contract
            and digest(read(hidden)) == contract["historical_truth_sha256"],
            "Evaluate or verify needs this frozen independent truth release")
    from ..evaluation.urban_heldout_truth import evaluate

    return {**summary, **evaluate(out, inputs, args.stage == "verify", args.workers or MAX_WORKERS)}
