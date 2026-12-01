"""Paired native station histories with two short-train stopping positions."""
from copy import deepcopy
from itertools import product
from pathlib import Path
from random import SystemRandom

from crowd_control_agent.analysis.benchmark_supplement import pedestrian_prefix
from crowd_control_agent.evaluation.benchmark import comparison
from crowd_control_agent.evaluation.capacity_strata import station_capacity
from crowd_control_agent.experiments.benchmark_sites import materialize
from crowd_control_agent.experiments.publication_benchmark import PublicationBenchmark
from crowd_control_agent.orchestration.conditional_benchmark import prepare
from crowd_control_agent.orchestration.native_capacity import THREADS, queued_worker
from crowd_control_agent.provenance import digest, exclusive, freeze, read, sha
from crowd_control_agent.simulation.massmotion import run_native_job


def conditions(spec):
    return [dict(berth=b, west_percent=w, pulse_duration_s=t) for b,w,t in
            product(spec["berths"], spec["west_percent"], spec["pulse_duration_s"])]


def enroll(bank, directory, spec, reference):
    prepare(bank)
    if (reference["design"] != spec["id"] or bank.templates["station"]["cut"] != spec["platform_camera"]["cut_s"]
            or spec["platform_camera"]["lag_s"] != 0):
        raise ValueError("The independent assignment and platform clocks must match this protocol")
    native = read(bank.core.store / "design/registration.json")["native"]
    with exclusive(directory / "registration"):
        private = directory / "curator/assignment.json"
        if not private.exists():
            rng = SystemRandom()
            n = reference["histories"]
            freeze(private, list(zip(rng.sample(range(81000000,81100000),n),
                                     [k*100 for k in rng.sample(range(860000,861000),n)], strict=True)))
        splits = {"development":spec["development"], "test":read(private)}
        draws = [v for rows in splits.values() for v in rows]
        occupied = [bank.task(s,"station",i) for s in splits for i in range(1,bank.histories(s,"station")+1)]
        seeds = [v[0] for v in draws] + [x["seed"] for x in occupied]
        orders = [v[1]+r for v in draws for r in reference["orders"]]
        old_orders = {x["order"]+r for x in occupied for r in reference["orders"]}
        if (len(splits["test"]) != reference["histories"] or len(set(seeds)) != len(seeds)
                or len(set(orders)) != len(orders) or set(orders) & old_orders):
            raise ValueError("Overlapping station histories or future orders")
        freeze(directory / "registration/design.json", dict(preset=spec, reference=reference, native=native,
               controls=bank.base["sites"]["station"]["controls"], limits=bank.capacity,
               source=sha(bank.store / "design/registration.json"), worlds=conditions(spec),
               worker=sha(Path(__file__)), camera=sha(bank.root/"src/crowd_control_agent/analysis/platform_camera.py"),
               test_commitment=sha(private), simulation_threads=THREADS))
    return splits


def acquire(bank, directory, spec, split, h, draw, order, registration):
    task = deepcopy(bank.base)
    seed, first = draw
    task["sites"]["station"].update(first_history_seed=seed, first_order=first+order,
                                    levels=[spec["precut_hall_arrivals_per_s"]])
    actions = task["sites"]["station"]["controls"]
    camera = spec["platform_camera"]
    store = directory / split / f"h{h:02}" / f"r{order}"
    for w, state in enumerate(conditions(spec)):
        cell = store / f"w{w:02}"
        with exclusive(cell):
            if (cell/"seal.json").is_file():
                if read(cell/"seal.json") != dict(registration=registration, result=sha(cell/"measurements.json")):
                    raise ValueError(f"Changed station diagnostic at {cell}")
                continue
            settings = dict(control_at_s=camera["cut_s"], simulation_threads=THREADS,
                            car_centres_x_m=spec["berths"][state["berth"]], door_offsets_x_m=spec["door_offsets_x_m"])
            world = dict(platform_stock=spec["platform_stock"], west_percent=state["west_percent"],
                         pulse_duration_s=state["pulse_duration_s"])
            results = {}
            with queued_worker(THREADS):
                for action in actions:
                    folder = cell/action
                    row = materialize(bank.root, directory, task, bank.templates, ("station",0,w,action),
                                      overrides=settings, state=world, folder=folder)
                    past = pedestrian_prefix(folder,"station",camera["cut_s"])
                    if action == actions[0]:
                        baseline = row
                        prefix = past
                        observations = read(folder/"observations.json")
                        probe = directory/"platform_readings"/prefix
                        worker = bank.root/"src/crowd_control_agent/analysis/platform_camera.py"
                        # Identical native frame sequences have identical platform counts.
                        if not (probe/"probe_files.json").exists():
                            run_native_job(probe, dict(mode="probe",database=str(folder/"station.mmdb"),camera=camera,
                                database_hash=row["database"],prefix=past), ["counts.json"],worker,"STATION_PLATFORM_CAMERA")
                        files = read(probe/"probe_files.json")
                        if (read(probe/"probe_job.json")["prefix"] != prefix or
                                any(sha(probe/k)!=v for k,v in files.items())):
                            raise ValueError("Platform reading differs from its signed physical prefix")
                        reading = read(probe/"counts.json")
                        if reading["west"]+reading["east"] != row["platform_at_issue"] or reading["hz"]!=1:
                            raise ValueError("Camera footprint does not cover the recorded platform cohort")
                    if (past != prefix or row["demand"] != baseline["demand"] or
                            read(folder/"observations.json") != observations or row["arrived"]!=baseline["arrived"]):
                        raise ValueError("A station action changed its pre-deployment population or arrival roster")
                    capacity = station_capacity(folder,bank.capacity)
                    passed = capacity["passes"] and (action==actions[0] or comparison("station",row,baseline)["passes"])
                    results[action] = dict(passes=passed, cost=row["cost"], exits=row["exit"], crossings=row["crossings"],
                                           capacity=capacity, database=row["database"])
            freeze(cell/"measurements.json", dict(state=state, prefix=prefix, halls=observations, platform=reading,
                                                demand=baseline["demand"], results=results))
            freeze(cell/"seal.json", dict(registration=registration, result=sha(cell/"measurements.json")))


def command(args, spec):
    if args.workers not in (None,1) or any((args.initializer,args.policy,args.assessment,args.bank_dir)):
        raise ValueError("Station diagnosis uses one native job and the registered measures")
    reference = read(args.workspace / spec["reference"])
    bank = PublicationBenchmark(args.workspace,args.out,read(args.workspace/spec["source"]))
    directory = bank.store.parent / spec["id"]
    if args.stage == "plan" and not args.config:
        return dict(id=spec["id"], worlds=conditions(spec), development=len(spec["development"]),
                    test=reference["histories"], controls=bank.base["sites"]["station"]["controls"], sensor=spec["platform_camera"])
    if args.stage not in ("run","evaluate","register","strata-report","report","inspect") or (args.config and args.stage!="inspect"):
        raise ValueError("Use the registered station inspection stages")
    if args.stage=="evaluate" and (not args.reference or read(args.reference)!=reference):
        raise ValueError("Use the independently registered platform reference")
    draws = enroll(bank,directory,spec,reference)
    design = sha(directory/"registration/design.json")
    if args.stage=="register":
        return dict(design=design, test_commitment=sha(directory/"curator/assignment.json"))
    if args.stage in ("run","evaluate"):
        split = "test" if args.stage=="evaluate" else "development"
        orders = reference["orders"] if split=="test" else spec["development_orders"]
        with exclusive(directory/"acquisition"):
            for h, draw in enumerate(draws[split],1):
                for order in orders:
                    acquire(bank,directory,spec,split,h,draw,order,design)
        return dict(split=split, histories=len(draws[split]), orders=orders, worlds=len(conditions(spec)))
    from crowd_control_agent.evaluation.platform_readings import summarize, inspect
    if args.stage=="inspect":
        return inspect(directory,spec,draws,read(args.config) if args.config else {})
    return summarize(bank.root,directory,spec,draws,reference,design,publish=args.stage=="strata-report")
