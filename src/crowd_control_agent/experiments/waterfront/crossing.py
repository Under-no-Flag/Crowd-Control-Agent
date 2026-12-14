"""Frozen R3 crossing panels on the v2.041 walkable network."""
import os
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

from ...config.experiment import identifier
from ...simulation.waterfront import crossing, demand, geometry
from ...orchestration import fuzimiao_wine
from ...provenance import digest, exclusive, freeze, read, sha
from . import runner as backend

HERE = Path(__file__).resolve()
PROTOCOL = "config/experiments/waterfront/bund_v2041_r3.json"
MODEL = "models/bund/bund_v2041_walkable.mm"


def validate(preset, cfg):
    fields = {"id","adapter","benchmark","revision","seed","stage","worlds","groups",
              "formal_benchmark_allowed","included_in_main_denominator"}
    if cfg.get("version") == "wt-v2041-r3c":
        fields.add("waves")
    if (set(preset)-{"navigation"}!=fields or preset.get("navigation","lower50") not in ("lower20","lower50") or preset["revision"]!=3 or preset["adapter"]!="bund_v2041"
            or preset["stage"] not in ("validation","corners","pool","calibration")
            or type(preset["seed"]) is not int or not 1<=preset["seed"]<=2**31-1
            or preset["benchmark"]!=backend.probe.BENCHMARK
            or preset["formal_benchmark_allowed"] is not False
            or preset["included_in_main_denominator"] is not False
            or cfg["development_only"] is not True or tuple(cfg["resource_units"])!=crossing.MENU
            or cfg["controls_s"]!=600 or cfg["follow_up_s"]%15 or cfg["follow_up_s"]<900):
        raise ValueError("Invalid R3 Track B registration")
    worlds = preset["worlds"]
    if (not isinstance(worlds,list) or not 1<=len(worlds)<=160 or
            any(not isinstance(v,list) or len(v)!=4 or any(type(x) is not int for x in v)
                or not 0<v[0]<=2500 or not 0<v[1]<=2500 or not 0<=v[2]<v[3]<=570
                or v[3]-v[2]<120 for v in worlds) or len(set(map(tuple,worlds)))!=len(worlds)):
        raise ValueError("Expected unique east and west counts, start and stop seconds")
    groups = preset["groups"]
    if not isinstance(groups,dict) or not groups:
        raise ValueError("Missing panel")
    for name, indices in groups.items():
        identifier(name)
        if (not isinstance(indices,list) or not indices or len(indices)!=len(set(indices))
                or any(type(i) is not int or not 0<=i<len(worlds) for i in indices)):
            raise ValueError("Invalid member index")
        if preset["stage"]=="pool" and len(indices)!=32:
            raise ValueError("Development pool needs 32 members per group")
    if set(i for v in groups.values() for i in v)!=set(range(len(worlds))):
        raise ValueError("Unassigned worlds")
    if preset["stage"]=="validation" and len(worlds)!=1:
        raise ValueError("One low-load commissioning case")
    if preset["stage"]=="corners" and len(worlds)!=4:
        raise ValueError("Expected four scouting corners")
    if "waves" in preset:
        from . import waves
        waves.validate(preset, cfg)


def design(root, out, preset):
    newer=preset.get("navigation")=="lower20"
    policy=PROTOCOL.replace("_r3.", "_r3b.") if newer else PROTOCOL
    paired = "waves" in preset
    if paired:
        from . import waves
        parent = root / PROTOCOL.replace("_r3.", "_r3b.")
        policy = PROTOCOL.replace("_r3.", "_r3c.")
    model=root/(MODEL.replace("_walkable.","_crossing.") if newer else MODEL)
    cfg=read(root/policy)
    if paired:
        waves.verify_parent(cfg, parent)
    if newer:
        from ...simulation.waterfront.crossing.model import lower_map
        if sha(root/MODEL)!=cfg["parent_model_sha256"] or lower_map(root/MODEL)!=model.read_bytes():
            raise ValueError("Changed parent network")
    validate(preset,cfg)
    engine = Path(os.environ["MM_CONSOLE"]) if backend.WINE else backend.massmotion.CONSOLE
    if sha(engine)!=cfg["engine_sha256"] or sha(model)!=cfg["model_sha256"]:
        raise ValueError("Unexpected model or simulator")
    files=[root/"config/geometry"/n for n in ("bund_behavior_layout.json","bund_v2041_surfaces.json")]
    net,polys=geometry.compile_network(*map(read,files))
    targets=demand.targets(polys)
    if digest(net)!=cfg["network_sha256"] or digest(targets)!=cfg["targets_sha256"]:
        raise ValueError("Network changed")
    worlds,seed=preset["worlds"],preset["seed"]
    initial=crossing.residents(polys,seed)
    routes,lag=crossing.screen(net,polys,targets,initial,worlds)
    orders={a:crossing.orders(routes,a) for a in crossing.MENU}
    threads,workers=(1,24) if backend.WINE else (8,2)
    template=dict(mode="gate1", model=backend.native_path(model),
                  model_sha256=cfg["model_sha256"], sdk_dir=backend.native_path(backend.SIM),
                  fps=5,prefix=30,duration=cfg["follow_up_s"],simulation_threads=threads,
                  seed=seed,channels=demand.CHANNEL,targets=targets,edges=net["edges"])
    rows = ([waves.roster(initial, pair) for pair in preset["waves"]] if paired
            else [crossing.roster(initial, c) for c in worlds])
    jobs={f"w{i}/{act}":dict(template,action=act,rows=rr,orders=orders[act])
          for i,rr in enumerate(rows) for act in crossing.MENU}
    if preset["stage"]=="validation":
        jobs["checks/open"]=dict(template,action="open",prefix=0,duration=240,orders={},rows=demand.smoke(targets))
    if preset["stage"]=="calibration":
        from ...simulation.waterfront.service import trials
        jobs={k:dict(template,action="open",prefix=0,duration=480,orders={},rows=v)
              for k,v in trials(root,targets).items()}
        rows=[j["rows"] for j in jobs.values()]
    longest=max(len(backend.native_path(out/k/"people.mmdb")) for k in jobs)
    if longest>=185:
        raise ValueError("Long database path")
    deps=[HERE,backend.HERE, *files,root/policy,root/"config/experiments/presets"/(preset["id"]+".json"),
          backend.PACKAGE/"cli.py",backend.PACKAGE/"experiments/track_b_regime_probe.py",
          backend.PACKAGE/"orchestration/fuzimiao_wine.py",backend.PACKAGE/"simulation/massmotion.py",
          *backend.SIM.rglob("*.py")]
    if paired:
        deps.extend([waves.HERE, parent])
    summary=dict(id=preset["id"],track=backend.probe.TRACK,included_in_main_denominator=False,
                 formal_benchmark_allowed=False,worlds=len(rows),branches=len(jobs),threads=threads,
                 workers=workers,longest_path=longest,initial=len(initial),
                 people=[min(map(len,rows)),max(map(len,rows))],approach_m=lag)
    plan=dict(preset=preset,protocol=cfg,summary=summary,routes=digest(routes),
              sources={p.relative_to(root).as_posix():sha(p) for p in sorted(deps)},
              jobs={k:digest(j) for k,j in jobs.items()})
    if not paired and (out/"probe_plan.json").is_file():
        from .compatibility import previous_crossing
        plan = previous_crossing(plan, out)
    freeze(out/"routes.json",routes)
    freeze(out/"probe_plan.json",plan)
    return plan,jobs


def command(args, root, out, preset):
    if (args.preset!=preset["id"] or args.reference or args.dispatch_config
            or not out.is_relative_to((root/"native_banks").resolve())):
        raise ValueError("Isolated Track B output required")
    with exclusive(out):
        plan,jobs=design(root,out,preset)
        if args.stage=="plan":
            return plan["summary"]
        if args.stage=="evaluate":
            if preset["stage"]=="calibration":
                from ...evaluation.waterfront.replay import evaluate
                scoring=dict(plan,preset=dict(preset,stage="service"))
                freeze(out/"service_plan.json",scoring)
                return evaluate(out,jobs,scoring)
            from ...evaluation.waterfront.crossing import evaluate
            return evaluate(out,plan,jobs)
        if args.stage!="run":
            raise ValueError("Unknown stage")

        def branch(k):
            native=fuzimiao_wine.run_native if backend.WINE else backend.massmotion.run_native_job
            native(out/k,jobs[k],backend.PRODUCTS,backend.SIM/"native_sdk.py",backend.KEY)
            print(k,"sealed",flush=True)

        count=min(len(jobs),args.workers or plan["summary"]["workers"])
        if backend.WINE:
            if count > fuzimiao_wine.DEFAULT_WINE_WORKERS:
                fuzimiao_wine.run_pool(count,branch,jobs,slot_limit=count)
            else:
                fuzimiao_wine.run_pool(count,branch,jobs)
        else:
            with backend.reserve_workers(count,8),ThreadPoolExecutor(max_workers=count) as pool:
                list(pool.map(branch,jobs))
        return plan["summary"]
