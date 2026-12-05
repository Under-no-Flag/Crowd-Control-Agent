"""Run, seal and independently score a common native bank across registered sites."""
from concurrent.futures import ThreadPoolExecutor, as_completed
from datetime import datetime, timezone
from itertools import product, zip_longest
import json
from pathlib import Path
from threading import Lock

from crowd_control_agent.config.experiment import identifier, seeds
from crowd_control_agent.provenance import digest, exclusive, freeze, read, sha
from crowd_control_agent.simulation.comparison import ADAPTERS, acquire
from crowd_control_agent.simulation.massmotion import CONSOLE
from .native_capacity import MAX_WORKERS


def config(root, preset):
    definition=read(root/"config/experiments/presets"/(identifier(preset)+".json"))
    spec=read(root/"config/experiments/protocols"/(identifier(definition["comparison"])+".json"))
    if len({c["id"] for c in spec["tasks"]})!=len(spec["tasks"]):
        raise ValueError("Duplicate decision history")
    seeds(spec["search_orders"]+spec["confirmation_orders"])
    for c in spec["tasks"]:
        if (c["scene"] not in ADAPTERS or len(c["features"])!=len(c["worlds"])
                or len(set(c["controls"]))!=len(c["controls"]) or not 0<c["lag"]<c["cut"]<c["check"]):
            raise ValueError("Invalid site protocol")
        for n in [c["id"],*c["controls"],*c["worlds"]]:
            identifier(n)
    return spec


def native_identity(workspace,spec):
    package=workspace/"src/crowd_control_agent"
    # Physical adapters used by the comparison protocol. Independent lane construction
    # and post-hoc ramp analysis have their own registrations.
    modules = {
        "simulation": ("__init__", "bund", "bund_native", "bund_visits", "comparison",
                       "festival_streets", "massmotion", "paired_history", "playback", "runner", "streets"),
        "analysis": ("__init__", "bund_legacy", "bund_queue", "bund_replay", "series", "streets"),
        "provenance": ("__init__",), "contracts": ("__init__",),
    }
    files = {package/group/(name+".py") for group, names in modules.items() for name in names}
    files.update(workspace/c["model"] for c in spec["tasks"])
    files.update(workspace/p for p in ["config/geometry/bund_behavior_layout.json","artifacts/bund_behavior/bund_behavior.mm"])
    files.update((workspace/"models").rglob("*.mm"))
    for name in ["paper_b_station_native_sdk","paper_b_station_policy","run_paper_b_station_receivers",
                 "build_paper_b_station_sdk","paper_b_scenic_gorge_native_sdk","paper_b_scenic_gorge",
                 "build_paper_b_scenic_gorge_sdk","run_paper_b_scenic_gorge","score_paper_b_scenic_gorge",
                 "audit_paper_b_gorge_return","paper_b_festival_streets_native_sdk","paper_b_festival_streets",
                 "build_paper_b_festival_streets_sdk","reference_camera_sdk","reference_network_sdk"]:
        files.add(workspace/"scripts"/(name+".py"))
    from .native_source_profile import source_digests
    return {"protocol":spec,"engine":sha(CONSOLE),"inputs":source_digests(workspace,files)}


def branch_dir(storage, phase, site, world, action, order):
    return storage/phase/site/world/action/str(order)


def collect(workspace,storage,spec,phases,workers):
    lock=Lock()
    launches=storage/"launches.jsonl"
    per_site=[]
    for c in spec["tasks"]:
        per_site.append([(phase,c,w,a,s) for phase,orders in phases.items() for s,w,a in
                         product(orders,c["worlds"],c["controls"])])
    jobs=[j for interleaved in zip_longest(*per_site) for j in interleaved if j is not None]
    def run(j):
        phase,c,w,a,s=j
        out=branch_dir(storage,phase,c["id"],w,a,s)
        def charge():
            with lock, launches.open("a",encoding="utf8") as stream:
                stream.write(json.dumps([datetime.now(timezone.utc).isoformat(),phase,c["id"],w,a,s])+"\n")
        if (out/"verified.json").is_file():
            seal=read(out/"verified.json")
            if any(sha(out/f)!=h for f,h in seal.items()):
                raise ValueError(f"Invalid branch seal {out}")
        else:
            acquire(workspace,c,w,a,s,out,spec["public_period_s"],charge)
            files=["outcome.json","public.json","run_job.json","run_files.json"]
            audit="sensors" if c["scene"]=="station" else "audit"
            files.extend([audit+"_job.json",audit+"_files.json"])
            freeze(out/"verified.json",{p:sha(out/p) for p in files})
        return c["id"],phase
    pool=ThreadPoolExecutor(max_workers=workers)
    futures={pool.submit(run,j):j for j in jobs}
    try:
        for i,f in enumerate(as_completed(futures),1):
            site,phase=f.result()
            if i<=5 or i%10==0 or i==len(jobs):
                print(f"{phase} {site}: {i}/{len(jobs)} native branches verified",flush=True)
    except BaseException:
        for f in futures:
            f.cancel()
        raise
    finally:
        pool.shutdown(wait=True,cancel_futures=True)
    for phase,orders in phases.items():
        for c in spec["tasks"]:
            case_id=c["id"]
            history=None
            records=[]
            for w,s in product(c["worlds"],orders):
                pairs=set()
                for a in c["controls"]:
                    p=branch_dir(storage,phase,case_id,w,a,s)
                    row=read(p/"outcome.json")
                    pairs.add(row["demand"])
                    if history is None:
                        history=row["public"]
                        freeze(storage/"public"/(case_id+".json"),read(p/"public.json"))
                    if row["public"]!=history or row["public"]!=digest(read(storage/"public"/(case_id+".json"))):
                        raise ValueError(f"Different released observations in {p}")
                    records.append({"world":w,"control":a,"order":s,"verified":sha(p/"verified.json")})
                if len(pairs)!=1:
                    raise ValueError(f"Unpaired visitors in {case_id} {w} {s}")
            freeze(storage/phase/case_id/"index.json",records)


def command(args):
    workspace=args.workspace.resolve()
    spec=config(workspace,args.preset)
    if args.config or any(getattr(args,x) for x in ("assessment","policy","initializer","bank_dir")):
        raise ValueError("This comparison fixes its methods and screens in the registered protocol")
    storage=(args.out or workspace/"artifacts/unified").resolve()/spec["id"]
    workers=args.workers if args.workers is not None else MAX_WORKERS
    if not 1 <= workers <= MAX_WORKERS:
        raise ValueError(f"Use up to {MAX_WORKERS} local MassMotion workers")
    phases={"search":spec["search_orders"],"confirmation":spec["confirmation_orders"]}
    if args.stage=="plan":
        return {"protocol":spec,"storage":str(storage),"design_branches":sum(len(orders)*len(c["worlds"])*len(c["controls"])
                for c in spec["tasks"] for orders in phases.values())}
    from crowd_control_agent.evaluation.comparison import method_registration
    if args.stage in ("register","run","evaluate"):
        with exclusive(storage/"method_lock"):
            method_registration(workspace,storage,spec)
    if args.stage=="register":
        return {"registered":sha(storage/"method_registration.json"),"storage":str(storage)}
    with exclusive(storage):
        freeze(storage/"native_registration.json",native_identity(workspace,spec))
        if args.stage=="collect":
            collect(workspace,storage,spec,phases,workers)
            return {"design_bank":"complete"}
        from crowd_control_agent.evaluation.comparison import seal_methods, score
        if args.stage=="run":
            collect(workspace,storage,spec,phases,workers)
            return seal_methods(workspace,storage,spec)
        if args.stage!="evaluate":
            raise ValueError("Unsupported comparison stage")
        if not (storage/"decisions.json").is_file():
            raise ValueError("Seal the methods before opening the reference")
        seal_methods(workspace,storage,spec)
        ref=read(args.reference)
        if digest(ref)!=spec["reference_digest"] or ref["protocol"]!=spec["id"]:
            raise ValueError("Reference commitment mismatch")
        orders=seeds(ref["orders"])
        if set(orders)&set(spec["search_orders"]+spec["confirmation_orders"]):
            raise ValueError("Reference orders overlap design")
        freeze(storage/"reference_registration.json",{"decisions":sha(storage/"decisions.json"),"reference":ref})
        collect(workspace,storage,spec,{"evaluation":orders},workers)
        return score(workspace,storage,spec,orders)
