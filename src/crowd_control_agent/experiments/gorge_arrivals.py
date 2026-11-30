"""Development-only screening of arrivals meeting a group returning from the falls."""
from concurrent.futures import ThreadPoolExecutor
import csv
from pathlib import Path

from crowd_control_agent.evaluation.benchmark import comparison
from crowd_control_agent.experiments.benchmark_sites import materialize
from crowd_control_agent.experiments.benchmark_revision import RevisedBenchmark
from crowd_control_agent.experiments.serial_benchmark import frozen_source
from crowd_control_agent.orchestration.native_capacity import queued_worker
from crowd_control_agent.provenance import exclusive, freeze, read, sha


def bridge_load(folder, threshold):
    cfg = read(folder/"run_job.json")["config"]
    first_frame = cfg["fps"]*cfg["cutoff_s"]
    with (folder/"archive_counts.csv").open(newline="") as stream:
        peaks = [max(int(row[f"cell{i}"]) for i in range(5)) for row in csv.DictReader(stream)
                 if int(row["frame"])>=first_frame]
    if len(peaks)!=cfg["duration_s"]-cfg["cutoff_s"]:
        raise ValueError("Incomplete one-second scenic load trace")
    return dict(peak=max(peaks), seconds=sum(v>=threshold for v in peaks))


def useful_pair(base, ref, trial, folder, criteria):
    metrics = comparison("gorge",trial,base)
    before,after = [bridge_load(p,criteria["density_people_per_cell"]) for p in (ref,folder)]
    reduction = before["seconds"]-after["seconds"]
    peak_change = before["peak"]-after["peak"]
    return dict(**metrics, baseline=before, controlled=after, actual_closures=trial["closes"],
                useful=metrics["passes"] and (metrics["completed_change"]>0 or
                       reduction>=criteria["reduction_s"] or peak_change>=criteria["peak_reduction_people"]),
                baseline_database=base["database"],controlled_database=trial["database"])


def command(args,preset):
    if args.stage not in ("plan","run","report") or args.workers not in (None,1) or any(
            (args.config,args.initializer,args.assessment,args.bank_dir,args.policy)):
        raise ValueError("Register or run the gorge development screen")
    root=args.workspace.resolve()
    bank=RevisedBenchmark(root,args.out,read(root/preset["revision"]))
    threads=frozen_source(bank)["threads"]
    out=bank.store.parent/preset["id"]
    with exclusive(out/"registration"):
        freeze(out/"registration/design.json",dict(preset=preset,parent=sha(bank.store/"design/registration.json"),
               code=sha(Path(__file__)), native_threads=threads))
    jobs=[(i,k) for i in range(len(preset["candidates"])) for k in range(len(preset["development"]))]
    def run(job):
        i,k=job
        profile=preset["candidates"][i]
        h,order=preset["development"][k]
        state=dict(arrival=profile["arrival"],existing_residual_s=profile["existing"],
                   new_dwell_s=profile["new"],post_arrivals=profile["post"])
        bank.validate_state("gorge",state)
        spec={**bank.base,"sites":{**bank.base["sites"],"gorge":dict(bank.base["sites"]["gorge"],
              first_history_seed=h,first_order=order,levels=[profile["viewers"]])}}
        directory=out/f"c{i+1:02}"/f"h{k+1:02}"
        with exclusive(directory),queued_worker(threads):
            results=[]
            for a in ("two_way","meter"):
                folder=directory/a
                row=materialize(root,out,spec,bank.templates,("gorge",0,0,a),state=state,folder=folder,
                                overrides=dict(control_at_s=30,simulation_threads=threads,warm_arrivals=profile["warm"],
                                               post_arrivals=profile["post"]))
                results.append((row,folder))
            result=useful_pair(*results[0],*results[1],preset["spatial"])
            freeze(directory/"pair.json",result)
    if args.stage=="run":
        with exclusive(out/"run"),ThreadPoolExecutor(1) as pool:
            list(pool.map(run,jobs))
    return {str(f.relative_to(out)):read(f) for f in sorted(out.glob("c*/h*/pair.json"))}
