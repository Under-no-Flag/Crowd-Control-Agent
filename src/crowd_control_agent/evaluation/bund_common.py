"""Check native archives, observation cutoffs and all-world decision evidence."""
from collections import Counter
import csv
from functools import lru_cache
from pathlib import Path

from crowd_control_agent.experiments.bund_common import POLICIES, frame_prefix, packet, verify_reopen
from crowd_control_agent.experiments.bund_controls import verify_neighbour
from crowd_control_agent.experiments.bund_window import paired_result
from crowd_control_agent.provenance import digest, freeze, read, sha
from crowd_control_agent.simulation.bund_visits import visits


def passage_counts(folder,start,stop):
    counts=Counter()
    with (folder/"crossings.csv").open(newline="") as fh:
        for entry in csv.DictReader(fh):
            if start <= int(entry["second"])-1 < stop:
                counts[entry["channel"]+"_"+entry["side"]]+=1
    return dict(counts)


def score(args,spec):
    root=args.workspace.resolve()
    out=(args.out or root/"artifacts/unified").resolve()/spec["id"]
    ref=read(root/spec["reference"])
    design=read(out/"design.json")
    if (spec!=design["spec"] or ref!=read(args.reference) or
            any(sha(root/f)!=h for f,h in design["inputs"].items()) or
            any(sha(out/"models"/(f+".mm"))!=h for f,h in design["models"].items())):
        raise ValueError("Common-control registration differs")

    @lru_cache(maxsize=None)
    def archive(folder):
        for mode in ("run","audit"):
            manifest=read(folder/(mode+"_files.json"))
            if not read(folder/(mode+"_receipt.json"))["success"] or any(sha(folder/f)!=h for f,h in manifest.items()):
                raise ValueError(f"Damaged native archive in {folder}")
        job=read(folder/"run_job.json")
        c=job["config"]
        a=read(folder/"audit_receipt.json")
        expected_threads=spec.get("simulation_threads",4)
        if c["history_seed"] in spec.get("retained_four_thread_histories",[]):
            expected_threads=4
        if c["simulation_threads"]!=expected_threads or read(folder/"run_receipt.json")["simulation_threads"]!=expected_threads:
            raise ValueError("Unexpected thread configuration")
        row=read(folder/"measurement.json")
        roster=visits(c,job["world"],job["seed"])
        costs={str(w):a["service"].get("blocked",0)+w*a["snapshots"][str(c["end_s"])]["blocked"] for w in (30,60,120)}
        expected=dict(physical_history=a["history_sha256"],public=a["history_sha256"],births=len(roster),
                      exits=a["exits"],order=job["seed"],database=read(folder/"run_files.json")["waterfront.mmdb"],
                      demand=digest([job["world"],roster]),cost_by_terminal_weight=costs,
                      entrance_peaks=a["entrance_queue_peaks"],local_streaks=a["longest"],
                      spatial_pass=max(a["entrance_queue_peaks"].values(),default=0)<=45 and a["longest"].get("upper",0)<10)
        if a["births"]!=len(roster) or any(row[k]!=v for k,v in expected.items()):
            raise ValueError("Native outcome differs from scored measurement")
        return job,row

    screens={}
    for group,policies in POLICIES.items():
        dev=out/"development"/group/"h11r0"
        orders=[(dev,*spec["development"],policies)]
        active=read(dev/"summary.json")["useful_common"]
        if active:
            orders.extend((out/"independent"/group/f"h{i:02}r{r}",seed,first+r,active)
                          for i,(seed,first) in enumerate(ref["histories"],1) for r in range(ref["repeats"]))
        for directory,seed,order,candidates in orders:
            summary=read(directory/"summary.json")
            if set(summary["measured"])!=set(candidates) or (summary["history"],summary["order"])!=(seed,order):
                raise ValueError("Unregistered history, order or policies")
            screen={}
            prefixes=set()
            for policy,rows in summary["measured"].items():
                outcomes=[]
                for i,r in enumerate(rows):
                    base=Path(r["baseline_folder"])
                    trial=Path(r["trial_folder"])
                    bj,b=archive(base)
                    tj,t=archive(trial)
                    share,dwell,multiplier=spec["worlds"][i]
                    for job in (bj,tj):
                        c=job["config"]
                        if (c["history_seed"]!=seed or job["seed"]!=order or c["shifted_lower_fractions"][0]!=share
                                or c["view_durations_s"]["long"][-1]!=dwell or c["future_arrival_probability"]!=c["arrival_probability"]*multiplier):
                            raise ValueError("Wrong world, history or order")
                    prefixes.add(b["physical_history"])
                    result=paired_result(t,b)
                    if r["world"]!=i or any(r[k]!=v for k,v in result.items()) or r["base_peak"]!=max(b["entrance_peaks"].values(),default=0):
                        raise ValueError("Paired re-score differs")
                    if group=="repair":
                        for f,key in ((base,"routine_reopen_s"),(trial,"clearance_s")):
                            verify_reopen(f,spec["repair"][key],600)
                        window=[spec["repair"]["clearance_s"],spec["repair"]["routine_reopen_s"]]
                        counts={name:passage_counts(f,*window) for name,f in (("routine",base),("early",trial))}
                        if counts["routine"].get("6_down",0) or counts["routine"].get("6_up",0):
                            raise ValueError("Routine branch admitted visitors before scheduled reopening")
                    else:
                        for f,j in ((base,bj),(trial,tj)):
                            verify_neighbour(f,j["config"],j["control"]=="up_only")
                        source=Path(r["signal_source"])
                        sj,s=archive(source)
                        review=spec[policy]["review"]
                        obs=packet(source,review,spec["sensor"])
                        tag=(("long" if obs["high"] else "short") if policy=="extend" else
                             ("late" if obs["high"] else "usual"))
                        if (s["demand"]!=b["demand"] or r["review"]!=review or obs!=r["signal"]
                                or tag!=r["branch"] or max(obs["available_s"])>review
                                or frame_prefix(source,review)!=r["review_prefix"] or frame_prefix(trial,review)!=r["review_prefix"]):
                            raise ValueError("Noncausal continuation")
                    outcomes.append(dict(world=i,branch=r["branch"],base_exits=b["exits"],exits=t["exits"],
                        base_peak=r["base_peak"],peak=max(t["entrance_peaks"].values(),default=0),
                        base_streak=b["local_streaks"].get("upper",0),streak=t["local_streaks"].get("upper",0),
                        cost_change=result["cost_change"],completed_change=result["exits_change"],
                        passes=result["passes"],baseline_spatial_pass=b["spatial_pass"],signal=r.get("signal"),
                        baseline_database=b["database"],trial_database=t["database"]))
                    outcomes[-1]["cost_change_by_terminal_weight"]={
                        key:v-b["cost_by_terminal_weight"][key] for key,v in t["cost_by_terminal_weight"].items()}
                    if group=="repair":
                        outcomes[-1]["passages_during_extra_opening"]=counts
                flags=[v["passes"] for v in outcomes]
                if not flags or not all(flags[:-1]) or flags[-1] and len(flags)!=len(spec["worlds"]):
                    raise ValueError("Invalid screen stop")
                useful=all(flags) and any(v["cost_change"]<0 or v["completed_change"]>0 or not v["baseline_spatial_pass"] for v in outcomes)
                if all(flags)!=(policy in summary["common"]) or useful!=(policy in summary["useful_common"]):
                    raise ValueError("Unsupported common classification")
                screen[policy]=dict(common=all(flags),useful_common=useful,outcomes=outcomes)
            if len(prefixes)!=1:
                raise ValueError("World prefix mismatch")
            screens[directory.relative_to(out).as_posix()]=screen
    result=dict(design=sha(out/"design.json"),archives=archive.cache_info().currsize,screens=screens)
    freeze(out/"release.json",result)
    return {"archives":result["archives"],"screens":len(screens),"release":str(out/"release.json")}
