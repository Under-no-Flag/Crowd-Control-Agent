"""Audit original engine logs and paired deployments without changing the registered scorer."""
from copy import copy
from itertools import product
import re

from crowd_control_agent.analysis.benchmark_supplement import pedestrian_prefix
from crowd_control_agent.evaluation.inspection_timing import selected_clocks
from crowd_control_agent.experiments.inspection_timing import branch_folder, command as experiment, verify_branch
from crowd_control_agent.orchestration.native_capacity import THREADS
from crowd_control_agent.provenance import digest, exclusive, freeze, read, sha


ENGINE_LOGS = {
    "station": "StationRunLog.txt",
    "gorge": "GorgeRunLog.txt",
    "bund_waterfront": "WaterfrontVisitsLog.txt",
}


def engine_log(folder, site, threads=16):
    path = folder / ENGINE_LOGS[site]
    before, started, after = path.read_text(errors="replace").partition("[INFO] Simulation started")
    settings = [line for line in before.splitlines() if "Threading initialized" in line]
    if not started or "Simulation data successfully recorded." not in after:
        raise ValueError(f"Missing native start or database completion at {path}")
    if not settings or not re.search(rf"maximum of {threads} threads?\.", settings[-1]):
        raise ValueError(f"Missing final {threads}-thread setting before simulation at {path}")
    return path


def command(args, spec):
    root = args.workspace.resolve()
    store = (args.out or root / "artifacts/unified").resolve() / spec["id"]
    registration = read(store / "registration/design.json")
    threads=registration["threads"]
    if threads==THREADS:
        check = copy(args)
        check.stage = "register"
        design = experiment(check, spec)["design"]
    else:
        design=sha(store/"registration/design.json")
        if (read(root/spec["record"])["design"]!=design or registration["protocol"]!=spec or
                registration["reference"]!=read(args.reference) or threads!=spec["threads"] or
                sha(store/"curator/assignment.json")!=registration["assignment_sha256"] or
                any(sha(store/path)!=value for path,value in registration["models"].items())):
            raise ValueError("Historical inspection inputs differ from the published enrollment")
    test_clocks = selected_clocks(root, store, spec, design)
    branches, logs, counts = {}, {}, {}
    for split in ("development", "test"):
        dev = split == "development"
        acquired = read(store / split / "acquired.json")
        clocks = {site: spec["delays_s"] for site in spec["sites"]} if dev else test_clocks
        orders = spec["development_orders"] if dev else registration["reference"]["orders"]
        if acquired["registration"] != design or acquired["clocks"] != clocks or acquired["orders"] != orders:
            raise ValueError(f"Different clocks, registration or orders in the {split} acquisition")
        counts[split] = {}
        for site, cfg in spec["sites"].items():
            histories = len(cfg["development"]) if dev else registration["reference"]["histories_per_site"]
            database = "waterfront" if site == "bund_waterfront" else site
            controls = registration["base"]["sites"][site]["controls"]
            count = 0
            for history, order, world in product(range(1, histories + 1), orders, range(len(cfg["states"]))):
                ordinary = branch_folder(store, split, site, history, order, world, 0, controls[0])
                for delay in clocks[site]:
                    stop = registration["templates"][site]["cut"] + delay
                    expected = pedestrian_prefix(ordinary, database, stop)
                    for control in controls if delay == 0 else controls[1:]:
                        folder = branch_folder(store, split, site, history, order, world, delay, control)
                        verify_branch(folder, design, full=True, threads=threads)
                        log = engine_log(folder, site, threads)
                        if read(folder/"seal.json")["prefix"] != expected or pedestrian_prefix(folder, database, stop) != expected:
                            raise ValueError(f"Different predeployment pedestrian frames at {folder}")
                        branches[folder.relative_to(store).as_posix()] = sha(folder/"seal.json")
                        logs[log.relative_to(store).as_posix()] = sha(log)
                        count += 1
            counts[split][site] = count
        if acquired["branches"] != sum(counts[split].values()):
            raise ValueError(f"Different branch count in the {split} acquisition")
    receipt = dict(registration=design, selection=sha(store/"qualification/selection.json"),
                   native_branches=len(branches), branches_by_split_site=counts, log_thread_limit=threads,
                   branch_index_digest=digest(branches), engine_log_index_digest=digest(logs))
    with exclusive(store/"verification"):
        freeze(store/"verification/native_index.json", branches)
        freeze(store/"verification/engine_logs.json", logs)
        freeze(store/"verification/receipt.json", receipt)
    return receipt
