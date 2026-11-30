"""Paired operating-window experiment with a frozen development and confirmation split."""
from copy import deepcopy
import csv
from itertools import product
from pathlib import Path

from crowd_control_agent.evaluation.benchmark import comparison
from crowd_control_agent.orchestration.native_capacity import queued_worker
from crowd_control_agent.provenance import digest, exclusive, freeze, read, sha, write
from .benchmark_revision import RevisedBenchmark
from .benchmark_sites import materialize
from .bund_controls import paired_gate_model


SITE = "bund_waterfront"


def peak_times(folder, entrance):
    """All times consistent with the measured entrance peak and whole-site queue."""
    peak = read(folder/"result.json")["entrance_peaks"][entrance]
    with (folder/"archive_counts.csv").open(newline="") as stream:
        cut = read(folder/"run_job.json")["config"]["issue_s"]
        times = [int(r["second"]) for r in csv.DictReader(stream)
                 if int(r["second"]) > cut and int(r["blocked"]) >= peak]
    if not times:
        raise ValueError("Entrance peak exceeds the archived site queue")
    return {"peak":peak,"possible_seconds":times}


def paired_result(row, baseline):
    if row["physical_history"] != baseline["physical_history"] or row["births"] != baseline["births"]:
        raise ValueError("Different native histories or visitor totals")
    metric = comparison(SITE,row,baseline)
    return dict(passes=metric["passes"],exits_change=metric["completed_change"],
                cost_change=metric["service_cost_change_person_s"]["60"],
                peaks=row["entrance_peaks"],local_streaks=row["local_streaks"],
                spatial_pass=row["spatial_pass"],baseline_spatial_pass=baseline["spatial_pass"],
                baseline=baseline["database"],database=row["database"])


def run_order(bank, out, preset, phase, index, seed, order, rep, states, indices, threads):
    directory = out/phase/f"h{index:02}"/f"r{rep}"
    path = directory/"pairs.json"
    cut = bank.templates[SITE]["cut"]
    if phase == "original":
        initial = bank.task("development",SITE,index)
        level = initial["level"]
    else:
        level = preset["load"]
    spec = deepcopy(bank.base)
    spec["sites"][SITE].update(first_history_seed=seed-index+1,first_order=order-index+1,levels=[level])

    def branch(w, action, duration):
        if phase == "original" and duration == 90:
            return bank.branch("development",SITE,index,states[w],action,rep)[0]
        folder = directory/digest(states[w])/f"{action}_{duration}"
        return materialize(bank.root,out,spec,bank.templates,(SITE,index-1,w,action),
                           state=states[w],folder=folder,gate_models=out/"models"/str(duration),
                           overrides=dict(simulation_threads=threads,control_s=duration,control_at_s=cut))

    active = [90,preset["duration_s"]]
    pairs = {}
    with exclusive(directory):
        for w in indices:
            with queued_worker(threads):
                base = branch(w,"two_way",90)
                for duration in active.copy():
                    row = branch(w,"split",duration)
                    result = paired_result(row,base)
                    pairs.setdefault(str(duration),{})[str(w)] = result
                    if not result["passes"]:
                        active.remove(duration)
            write(path,dict(complete=False,registered_worlds=len(states),pairs=pairs))
            if not active:
                break
        summary = dict(complete=True,registered_worlds=len(states),common_durations=active,pairs=pairs)
        write(path,summary)
        return summary


def command(args,preset):
    if (args.stage not in ("plan","run","evaluate","report") or args.workers not in (None,1)
            or any((args.config,args.assessment,args.initializer,args.policy,args.bank_dir))):
        raise ValueError("Use the registered Bund window preset with one worker")
    reference = read(args.workspace/preset["reference"])
    if args.stage=="evaluate" and read(args.reference)!=reference:
        raise ValueError("Independent schedule differs from the registered schedule")
    if reference["experiment"] != preset["id"]:
        raise ValueError("Independent schedule identifier differs")
    bank = RevisedBenchmark(args.workspace,args.out,read(args.workspace/preset["parent_revision"]))
    out = bank.store.parent/preset["id"]
    if args.stage=="report":
        return {p.relative_to(out).as_posix():{k:v for k,v in read(p).items() if k!="pairs"}
                for p in sorted(out.glob("*/h*/r*/pairs.json"))}
    bank.prepare()
    history = preset["history"]
    task = bank.task("development",SITE,history)
    diagnostic = preset["diagnostic_world"]
    model = read(bank.root/bank.templates[SITE]["model"])
    with exclusive(out/"registration"):
        for duration in (90,preset["duration_s"]):
            for split in (False,True):
                target = out/"models"/str(duration)/("split.mm" if split else "both.mm")
                if not target.exists():
                    cut = bank.templates[SITE]["cut"]
                    paired_gate_model(bank.root/model["model"],target,cut,cut+duration,restrict=split)
        freeze(out/"registration/design.json",dict(preset=preset,reference=reference,
               algorithm=sha(Path(__file__)),parent=sha(bank.store/"design/registration.json"),
               models={p.relative_to(out).as_posix():sha(p) for p in sorted((out/"models").glob("*/*.mm"))}))
    if args.stage == "plan":
        return {"design":str(out/"registration/design.json")}
    axes = preset["axes"]
    states = [dict(zip(axes,vals)) for vals in product(*axes.values())]
    if args.stage=="run":
        audited = {}
        for a in ("two_way","split"):
            _,folder = bank.branch("development",SITE,history,task["states"][diagnostic],a)
            audited[a] = peak_times(folder,"6_down")
        freeze(out/"diagnosis.json",audited)
        indices = [diagnostic]+[i for i in range(len(task["states"])) if i!=diagnostic]
        run_order(bank,out,preset,"original",history,task["seed"],task["order"],0,task["states"],indices,1)
        schedule = preset["development"]
        reps = [0]
        phase = "development"
    else:
        for h in range(1,len(preset["development"])+1):
            if not read(out/"development"/f"h{h:02}"/"r0/pairs.json")["complete"]:
                raise ValueError("Complete the registered development screen first")
        schedule = reference["histories"]
        reps = reference["orders"]
        phase = "independent"
    for h,(seed,first) in enumerate(schedule,1):
        for rep in reps:
            run_order(bank,out,preset,phase,h,seed,first+rep,rep,states,range(len(states)),4)
    return {"phase":phase,"histories":len(schedule),"orders":reps}
