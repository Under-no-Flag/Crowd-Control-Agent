"""Bund-specific compilation and execution under the common Track B CLI."""
from concurrent.futures import ThreadPoolExecutor
import os
from pathlib import Path
import sys
from ...provenance import digest, exclusive, freeze, read, sha, write
from ...simulation import massmotion
from ...simulation.waterfront import geometry, demand
from ...orchestration.native_capacity import reserve_workers
from .. import track_b_regime_probe as probe

HERE = Path(__file__).resolve()
PACKAGE = HERE.parents[2]
SIM = PACKAGE/"simulation/waterfront"
WINE = sys.platform == "linux"
KEY = "WATERFRONT_JOB"


def native_path(path):
    from ...orchestration.wine_throughput import win
    return win(path) if WINE else str(path)


def prepare(root, out, preset, stage):
    sources = [root/"config/geometry"/f for f in ("bund_behavior_layout.json", "bund_v2041_surfaces.json")]
    files = sources + [SIM/f for f in ("geometry.py", "model_sdk.py", "demand.py")]
    inputs = {p.relative_to(root).as_posix(): sha(p) for p in files}
    network, polys = geometry.compile_network(*map(read, sources))
    targets = demand.targets(polys)
    model = out/"bund.mm"
    config = dict(inputs=inputs, preset=preset, targets=targets, network_digest=digest(network))
    if preset.get("revision")==2:
        from .refinement import refine
        return refine(root, out, config, network, stage)
    freeze(out/"compile_plan.json", config)
    descriptor = dict(track=probe.TRACK, model=str(model), surfaces=network["area"],
                      connectors=len(network["edges"]), targets=len(targets))
    if stage == "plan":
        return descriptor
    if stage == "run":
        freeze(out/"network.json", network)
        with reserve_workers(1, 8):
            result = massmotion.run_native_job(out, dict(mode="make", network=str(out/"network.json"),
                                                      seed=preset["seed"], targets=targets),
                                                ["bund.mm"], SIM/"model_sdk.py", KEY)
        return {**descriptor, **result, "model_sha256": sha(model)}
    if read(out/"make_files.json") != {k: sha(out/k) for k in ("bund.mm","make_receipt.json")}:
        raise ValueError("Model changed")
    return {**descriptor, "model_sha256": sha(model)}


def command(args, preset):
    root = args.workspace.resolve()
    out = ((args.out or root/"native_banks")/args.preset).resolve()
    probe.validate_cli_args(args, out_root=out, worker_limit=48 if WINE else 2)
    if preset.get("revision") == 3:
        from .crossing import command as crossing
        return crossing(args, root, out, preset)
    if preset.get("revision") == 4:
        from .r4 import command as r4_command
        return r4_command(args, root, out, preset)
    if (not out.is_relative_to((root/"native_banks").resolve()) or (set(preset)-{"revision","itineraries"}) != {"benchmark","adapter","stage","multiplier","seed","id","formal_benchmark_allowed",
                        "included_in_main_denominator","engine_sha256"} or preset["id"] != args.preset
            or preset["formal_benchmark_allowed"] is not False or preset["included_in_main_denominator"] is not False
            or preset.get("revision",1) not in (1,2) or args.reference or args.dispatch_config or preset["benchmark"] != probe.BENCHMARK):
        raise ValueError("Use registered non-formal Bund probes without overrides")
    console = Path(os.environ["MM_CONSOLE"]) if WINE else massmotion.CONSOLE
    if sha(console) != preset["engine_sha256"]:
        raise ValueError("Different native engine")
    with exclusive(out):
        if preset["stage"] == "geometry" and not WINE:
            return prepare(root, out, preset, args.stage)
        return experiment(args, root, out, preset)


PRODUCTS = ("people.mmdb","events.csv","frames.csv","samples.bin")


def bind_preliminary(plan, out, phase):
    """Read the earlier smoke/service seals only if every derived job matches."""
    path = out/"probe_plan.json"
    if phase in ("validation","service","corners","recheck","stress_check") and path.exists() and plan["preset"].get("itineraries")!="plaza_visits":
        recorded = read(path)
        key = "src/crowd_control_agent/experiments/waterfront/runner.py"
        old = recorded["sources"].get(key)
        if old in ("dc4868f6930a7c531404ce9c0298875b7e88ce580fd52d37d4628f93e9f20837",
                   "abb57e7be14a0d51e4fbea637f7d61aaa226ea4650ba56d838b2e5a46cc0492a",
                   "0f2bb0595ce931618d40cc189e3493fed68905aa7dea7014c45a401440899b78",
                   "19b729e6a95298256179009b15649cace621d2e6c5212899fe61df70578f267c",
                   "1952a701759a018247ca91d64397897cb3f0468cd8554ade5cee88dc9ef7ecb4"):
            sources = dict(plan["sources"], **{key:old})
            if old.startswith("1952a7") and phase == "validation":
                sources.pop("src/crowd_control_agent/simulation/waterfront/service.py",None)
            if digest(dict(plan, sources=sources)) == digest(recorded):
                return recorded
    return plan


def experiment(args, root, out, preset):
    from ...simulation.waterfront.rules import ACTIONS
    from ...orchestration import fuzimiao_wine
    refined = preset.get("revision") == 2
    base = out.parent/("wt41g2" if refined else "wt41g")
    model = base/"bund.mm"
    config = read(base/"compile_plan.json")
    net = read(base/"network.json")
    if digest(net) != config["network_digest"] or sha(model) != read(base/"make_files.json")["bund.mm"]:
        raise ValueError("Model or derived network has changed")
    targets = config["targets"]
    phase = preset["stage"]
    m = preset["multiplier"]
    limit, threads = (24,1) if WINE else (2,8)
    plaza = preset.get("itineraries") == "plaza_visits"
    revised = preset.get("itineraries") == "through_visits" or plaza
    if "itineraries" in preset and not (revised and refined and phase in ("validation","corners","stress_check")):
        raise ValueError("Incompatible itinerary selection")
    if plaza:
        from ...simulation.waterfront.itineraries.plaza import routes as paired, guidance as orders
    elif revised:
        from ...simulation.waterfront.itineraries import routes as paired, guidance as orders
    else:
        from ...simulation.waterfront.population import demand as paired
        from ...simulation.waterfront.paths import orders
    if phase == "service" and not m:
        from ...simulation.waterfront.service import trials
        cases, routes = trials(root, targets), {}
        duration, prefix = 480, 0
    elif phase == "validation" and not m:
        cases, routes = paired(root, 1, preset["seed"], 12)
        cases["checks/open"] = demand.smoke(targets)
        duration, prefix = 1800, 30
    elif phase == "recheck" and m==1 and refined:
        from ...simulation.waterfront.population import demand as paired
        from ...simulation.waterfront.service import trials
        batches,routes = paired(root,1,preset["seed"])
        cases = {"w2/u4":batches["w2/u4"],"ref6b/open":trials(root,targets)["ref6b/open"]}
        duration,prefix = 2400,30
    elif phase == "stress_check" and m == 4 and revised:
        batches, routes = paired(root,m,preset["seed"])
        cases = {key:batches[key] for key in ("w0/u0","w1/u4")}
        duration,prefix=2400,30
    elif phase == "corners" and m in (1,4):
        cases, routes = paired(root, m, preset["seed"])
        protocol = read(root/"config/experiments/waterfront"/("bund_v2041_r2.json" if refined else "bund_v2041.json"))
        if sha(model)!=protocol["model_sha256"] or not protocol["development_only"] or protocol["controls_s"] != 600:
            raise ValueError("Model or policy differs from the service trial")
        duration, prefix = protocol["follow_up_s"], 30
    else:
        raise ValueError("Unsupported run group")
    summary = probe.build_plan_summary(dict(id=args.preset, candidates=[dict(
        id="waterfront", seed=preset["seed"], corner_states=list(range(4)))] if m else []))
    summary.update(max_workers=limit, threads_per_branch=threads, total_branches=len(cases),
                   longest_path=max(len(native_path(out/key/"people.mmdb")) for key in cases))
    if summary["longest_path"] >= 185:
        raise ValueError("Database path too long")
    job = dict(mode="gate1", model=native_path(model), model_sha256=sha(model), sdk_dir=native_path(SIM),
               fps=5, prefix=prefix, duration=duration, simulation_threads=threads, seed=preset["seed"],
               channels=demand.CHANNEL, targets=targets, edges=net["edges"])
    freeze(out/"routes.json", routes)
    guide = {a: orders(routes, a) for a in ACTIONS}
    jobs = {key: dict(job, rows=rows, action=key.split("/")[1], orders=guide.get(key.split("/")[1], {}),
                      duration=240 if key=="checks/open" else duration,
                      prefix=0 if key=="checks/open" else prefix) for key, rows in cases.items()}
    if phase=="recheck":
        jobs["ref6b/open"].update(prefix=0,duration=480,seed=20261211)
        summary.update(total_worlds=1,total_candidates=0,candidates=[])
    dependencies = [*SIM.glob("*.py"), HERE, PACKAGE/"cli.py", PACKAGE/"experiments/track_b_regime_probe.py",
                    PACKAGE/"simulation/massmotion.py", PACKAGE/"orchestration/fuzimiao_wine.py"]
    if revised:
        dependencies.append(SIM/"itineraries/__init__.py")
    if plaza:
        dependencies.append(SIM/"itineraries/plaza.py")
    if phase == "stress_check":
        summary.update(total_worlds=2,total_candidates=0,candidates=[])
    plan = dict(summary=summary, preset=preset, routes=digest(routes), compiled=digest(config),
                sources={p.relative_to(root).as_posix(): sha(p) for p in sorted(dependencies)},
                jobs={k:digest(v) for k,v in jobs.items()})
    if phase == "corners":
        plan["protocol"] = protocol
        plan["summary"]["initial_waterfront"] = 480*m
        plan["summary"]["in_domain"] = 600*m
        plan["summary"]["people_per_world"] = [len(cases[f"w{i}/u0"]) for i in range(4)]
    if (out/"probe_plan.json").is_file():
        from .compatibility import previous_waterfront
        plan = previous_waterfront(plan, out, phase, bind_preliminary)
    plan = bind_preliminary(plan, out, phase)
    freeze(out/"probe_plan.json", plan)
    if args.stage == "plan":
        return summary
    if args.stage == "evaluate":
        from ...evaluation.waterfront.replay import evaluate
        return evaluate(out, jobs, plan)

    def branch(key):
        call = fuzimiao_wine.run_native if WINE else massmotion.run_native_job
        call(out/key, jobs[key], PRODUCTS, SIM/"native_sdk.py", KEY)
        print(key, "sealed", file=sys.stderr, flush=True)

    workers = args.workers or limit
    if WINE:
        if workers > fuzimiao_wine.DEFAULT_WINE_WORKERS:
            fuzimiao_wine.run_pool(workers, branch, cases, slot_limit=workers)
        else:
            fuzimiao_wine.run_pool(workers, branch, cases)
    else:
        with reserve_workers(workers, threads), ThreadPoolExecutor(workers) as pool:
            list(pool.map(branch, cases))
    return summary
