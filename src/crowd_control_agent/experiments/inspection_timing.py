"""Paired native deployments at registered clocks, with independent camera-only scoring."""
from copy import deepcopy
from pathlib import Path
from random import SystemRandom
import sys

from crowd_control_agent.analysis.benchmark_supplement import pedestrian_prefix
from crowd_control_agent.evaluation.capacity_strata import station_capacity
from crowd_control_agent.experiments.benchmark_sites import materialize
from crowd_control_agent.experiments.bund_controls import paired_gate_model
from crowd_control_agent.experiments.bund_inspection_clock import build_models
from crowd_control_agent.orchestration.native_identity import native_identity
from crowd_control_agent.orchestration.native_capacity import THREADS, queued_worker
from crowd_control_agent.provenance import digest, exclusive, freeze, read, sha, write


def models(root, store, template, delays):
    config = read(root / template["model"])
    source = root / config["model"]
    cut, duration = template["cut"], config["control_s"]
    zero = store / "models/t0"
    for name in ("both", "split"):
        target = zero / (name + ".mm")
        if not target.exists():
            paired_gate_model(source, target, cut, cut + duration, restrict=name == "split")
    for delay in delays:
        if delay:
            target = store / "triggers" / f"split_{delay}.mm"
            if not target.exists():
                paired_gate_model(source, target, cut + delay, cut + delay + duration, restrict=True)
            build_models(zero / "both.mm", target, store / "models" / f"t{delay}")
    return {f.relative_to(store).as_posix(): sha(f) for f in (store / "models").glob("*/*.mm")}


def enroll(root, store, spec, reference, templates, base):
    if (reference["design"] != spec["id"] or spec["threads"] != THREADS
            or len(set(spec["delays_s"])) != len(spec["delays_s"]) or min(spec["delays_s"]) != 0
            or 20 not in spec["delays_s"] or spec["tracks"] != base["relative_sensor_errors"]
            or spec["window_offsets_s"][-1] != 0 or max(spec["window_offsets_s"]) > 0):
        raise ValueError("Inconsistent inspection registration, clock or execution policy")
    with exclusive(store / "registration"):
        private = store / "curator/assignment.json"
        n = reference["histories_per_site"]
        if not private.exists():
            rng = SystemRandom()
            seeds = iter(rng.sample(range(97400000, 97500000), n * len(spec["sites"])))
            orders = iter(rng.sample(range(985000, 986000), n * len(spec["sites"])))
            assignment = {}
            for site, cfg in spec["sites"].items():
                indices = [h % len(cfg["states"]) for h in range(n)]
                rng.shuffle(indices)
                assignment[site] = [[next(seeds), next(orders)*100, index] for index in indices]
            freeze(private, assignment)
        assignment = read(private)
        draws = {"development": {}, "test": assignment}
        for site, cfg in spec["sites"].items():
            draws["development"][site] = [[s, o, h % len(cfg["states"])] for h,(s,o) in enumerate(cfg["development"])]
            if len(assignment[site]) != n or sorted(x[2] for x in assignment[site]) != sorted(h % len(cfg["states"]) for h in range(n)):
                raise ValueError("Invalid balanced reference assignments")
        histories = [r for split in draws.values() for group in split.values() for r in group]
        if (len({r[0] for r in histories}) != len(histories)
                or len({r[1]+rep for r in histories for rep in reference["orders"]}) != len(histories)*len(reference["orders"])):
            raise ValueError("Repeated history or future seed")
        package = root / "src/crowd_control_agent"
        adapters = ["experiments/inspection_timing", "experiments/benchmark_sites", "experiments/bund_controls",
                    "experiments/bund_inspection_clock", "experiments/bund_event_worker", "evaluation/capacity_strata",
                    "analysis/benchmark_supplement"]
        registered = dict(protocol=spec, reference=reference, base=base, templates=templates,
                          station_limits=read(root/spec["station_limits"])["station"],
                          spatial=read(root/spec["spatial_criteria"])["gorge"]["spatial"],
                          native=native_identity(root, {"tasks": list(templates.values())}),
                          adapters={name:sha(package/(name+".py")) for name in adapters},
                          models=models(root,store,templates["bund_waterfront"],spec["delays_s"]),
                          assignment_sha256=sha(private), threads=THREADS)
        freeze(store / "registration/design.json", registered)
    return draws, sha(store / "registration/design.json")


def branch_folder(store, split, site, history, rep, world, delay, action):
    return store / "native" / split / site / f"h{history:02}" / f"r{rep}" / f"w{world:02}" / f"t{delay}" / action


def verify_branch(folder, registration, full=False, threads=None):
    seal = read(folder/"seal.json")
    row = read(folder/"result.json")
    recorded=read(folder/"run_job.json")["config"]["simulation_threads"]
    if (seal["registration"] != registration or seal["result"] != sha(folder/"result.json")
            or seal["observations"] != sha(folder/"observations.json")
            or seal["run_job"] != sha(folder/"run_job.json")
            or threads is not None and recorded != threads
            or read(folder/"run_receipt.json")["simulation_threads"] != recorded
            or any(sha(folder/name) != value for name,value in seal["manifests"].items())
            or (folder/"capacity.json").is_file() and seal.get("capacity") != sha(folder/"capacity.json")):
        raise ValueError(f"Changed inspection branch at {folder}")
    if full:
        for name in seal["manifests"]:
            if any(sha(folder/item) != value for item,value in read(folder/name).items()):
                raise ValueError(f"Native product differs from {name} at {folder}")
    return row


def acquire(root, store, spec, base, templates, split, draws, clocks, reps, registration):
    count = 0
    limits = read(root/spec["station_limits"])["station"]
    for site, cfg in spec["sites"].items():
        actions = base["sites"][site]["controls"]
        cut = templates[site]["cut"]
        database = "waterfront" if site == "bund_waterfront" else site
        for h,(seed,first,_) in enumerate(draws[split][site],1):
            for rep in reps:
                task = deepcopy(base)
                task["sites"][site].update(first_history_seed=seed, first_order=first+rep, levels=[cfg["level"]])
                for w,state in enumerate(cfg["states"]):
                    baseline = None
                    for delay in clocks[site]:
                        for action in actions if delay == 0 else actions[1:]:
                            dest = branch_folder(store,split,site,h,rep,w,delay,action)
                            with exclusive(dest):
                                if (dest/"seal.json").exists():
                                    row = verify_branch(dest,registration)
                                else:
                                    settings = dict(cfg["overrides"], simulation_threads=THREADS, control_at_s=cut+delay)
                                    if site == "gorge":
                                        settings["post_arrivals"] = state["post_arrivals"]
                                    with queued_worker(THREADS):
                                        row = materialize(root,store,task,templates,(site,0,w,action),state=state,overrides=settings,
                                                          folder=dest,gate_models=store/"models"/f"t{delay}")
                                    prefix = pedestrian_prefix(dest,database,cut+delay)
                                    if baseline is not None and (row["demand"] != baseline["demand"] or row["public"] != baseline["public"]
                                            or prefix != pedestrian_prefix(ordinary,database,cut+delay)):
                                        raise ValueError(f"Changed roster or pre-deployment frames at {dest}")
                                    receipt = dict(registration=registration, result=sha(dest/"result.json"), prefix=prefix,
                                                   observations=sha(dest/"observations.json"), run_job=sha(dest/"run_job.json"),
                                                   manifests={f.name:sha(f) for f in dest.glob("*_files.json")})
                                    if site == "station":
                                        freeze(dest/"capacity.json", station_capacity(dest,limits))
                                        receipt["capacity"] = sha(dest/"capacity.json")
                                    if read(dest/"run_receipt.json")["simulation_threads"] != THREADS:
                                        raise ValueError("Native receipt does not attest to 16 simulation threads")
                                    freeze(dest/"seal.json", receipt)
                                if action == actions[0]:
                                    baseline,ordinary = row,dest
                                count += 1
                                write(store/split/"progress.json",dict(branches=count,last=dest.relative_to(store).as_posix()))
    freeze(store/split/"acquired.json",dict(registration=registration,clocks=clocks,orders=reps,branches=count))
    return count


def command(args, spec):
    root = args.workspace.resolve()
    sys.path.insert(0,str(root/"scripts"))
    store = (args.out or root/"artifacts/unified").resolve()/spec["id"]
    if args.workers not in (None,1) or any((args.config,args.bank_dir,args.initializer,args.assessment,args.policy)):
        raise ValueError("Use the frozen inspection design and one worker")
    reference = read(root/spec["reference"])
    if args.reference and read(args.reference) != reference:
        raise ValueError("Wrong independent inspection reference")
    base = read(root/spec["base"])
    base["sites"]["gorge"]["entry_counter"] = True
    templates = {c["scene"]:c for c in read(root/base["base_protocol"])["tasks"] if c["scene"] in spec["sites"]}
    if args.stage == "plan":
        return dict(id=spec["id"], sites={s:dict(histories=len(v["development"]),worlds=len(v["states"]),
                    controls=base["sites"][s]["controls"]) for s,v in spec["sites"].items()},
                    heldout=reference, delays=spec["delays_s"],threads=THREADS)
    draws,registration = enroll(root,store,spec,reference,templates,base)
    if args.stage == "register":
        return dict(design=registration,assignment=sha(store/"curator/assignment.json"))
    if args.stage in ("run","evaluate"):
        split = "development" if args.stage == "run" else "test"
        clocks = {site:spec["delays_s"] for site in spec["sites"]}
        reps = spec["development_orders"]
        if split == "test":
            from crowd_control_agent.evaluation.inspection_timing import selected_clocks
            clocks = selected_clocks(root,store,spec,registration)
            reps = reference["orders"]
        with exclusive(store/"acquisition"):
            count = acquire(root,store,spec,base,templates,split,draws,clocks,reps,registration)
        return dict(split=split,branches=count,clocks=clocks,registration=registration)
    from crowd_control_agent.evaluation.inspection_timing import evaluate
    return evaluate(args,store,spec,base,templates,draws,registration)
