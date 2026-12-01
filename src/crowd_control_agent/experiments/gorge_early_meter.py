"""Compare physically enforced entrance thresholds against the same visitors on the gorge loop."""
from copy import deepcopy
import csv
from itertools import product
from pathlib import Path
from random import SystemRandom

from crowd_control_agent.analysis.benchmark_supplement import pedestrian_prefix
from crowd_control_agent.experiments.benchmark_sites import materialize
from crowd_control_agent.experiments.gorge_arrivals import useful_pair
from crowd_control_agent.experiments.publication_benchmark import PublicationBenchmark
from crowd_control_agent.orchestration.conditional_benchmark import prepare
from crowd_control_agent.orchestration.native_capacity import THREADS, queued_worker
from crowd_control_agent.provenance import digest, exclusive, freeze, read, sha, write


def enroll(bank, directory, spec, reference):
    prepare(bank)
    base = read(bank.root / bank.templates["gorge"]["model"])
    if (reference["design"]!=spec["id"] or spec["controls"]["two_way"] is not None or
            any(base["meter"][k]!=v for k,v in spec["controls"]["usual_meter"].items())):
        raise ValueError("The conventional threshold or the independent reference changed")
    with exclusive(directory/"registration"):
        private=directory/"curator/test.json"
        if not private.exists():
            rng=SystemRandom()
            n=len(reference["warm_arrivals"])
            freeze(private,[[s,100*o,w] for s,o,w in zip(rng.sample(range(82000000,82100000),n),
                        rng.sample(range(870000,871000),n), reference["warm_arrivals"],strict=True)])
        draws={"development":spec["development"],"test":read(private)}
        old=[bank.task(s,"gorge",h) for s in draws for h in range(1,bank.histories(s,"gorge")+1)]
        new=[r for split in draws.values() for r in split]
        seeds=[r[0] for r in new]+[r["seed"] for r in old]
        orders=[v+rep for v in [r[1] for r in new]+[r["order"] for r in old] for rep in reference["orders"]]
        if (len(set(seeds))!=len(seeds) or len(set(orders))!=len(orders)
                or [r[2] for r in draws["test"]]!=reference["warm_arrivals"]):
            raise ValueError("Duplicate or unregistered tour history")
        freeze(directory/"registration/design.json", dict(protocol=spec,reference=reference,
               parent=sha(bank.store/"design/registration.json"), native=read(bank.core.store/"design/registration.json")["native"],
               original_rules=base["meter"], spatial=bank.spec["gorge"]["spatial"], code=sha(Path(__file__)),
               threads=THREADS, test_commitment=sha(private)))
    return base,draws


def measure(bank, directory, spec, base, split, h, draw, rep, design):
    seed,order,warm=draw
    task=deepcopy(bank.base)
    task["sites"]["gorge"].update(first_history_seed=seed,first_order=order+rep,levels=[spec["initial_viewers"]])
    for w,(existing,new) in enumerate(product(spec["existing_residual_s"],spec["new_dwell_s"])):
        state=dict(arrival="convoy",existing_residual_s=existing,new_dwell_s=new,post_arrivals=spec["post_arrivals"])
        cell=directory/split/f"h{h:02}"/f"r{rep}"/f"w{w:02}"
        with exclusive(cell):
            if (cell/"seal.json").exists():
                if read(cell/"seal.json")!=dict(design=design,result=sha(cell/"pairs.json")):
                    raise ValueError("Changed gorge comparison")
                continue
            options=dict(**spec["timetable"], control_at_s=base["cutoff_s"], warm_arrivals=warm,
                         post_arrivals=spec["post_arrivals"],simulation_threads=THREADS)
            pairs={}
            with queued_worker(THREADS):
                for name,thresholds in spec["controls"].items():
                    action="two_way" if name=="two_way" else "meter"
                    folder=cell/name
                    override=options if thresholds is None else {**options,"meter":{**base["meter"],**thresholds}}
                    row=materialize(bank.root,directory,task,bank.templates,("gorge",0,w,action),state=state,
                                    overrides=override,folder=folder)
                    past=pedestrian_prefix(folder,"gorge",base["cutoff_s"])
                    with (folder/"archive_counts.csv").open(newline="") as stream:
                        entrance=[int(r["plaza_gate"]) for r in csv.DictReader(stream)
                                  if int(r["frame"])>=base["cutoff_s"]*base["fps"]]
                    if action=="two_way":
                        baseline,ref,prefix,plaza=row,folder,past,entrance
                        continue
                    if (past!=prefix or row["demand"]!=baseline["demand"] or row["arrived"]!=baseline["arrived"]
                            or row["public"]!=baseline["public"]):
                        raise ValueError("Entrance controls changed the assigned visitors or cutoff measurements")
                    p=useful_pair(baseline,ref,row,folder,bank.spec["gorge"]["spatial"])
                    clear=baseline["final"]==row["final"]==row["arrived"]
                    pairs[name]=dict(**p,cleared=clear,strict=bool(p["useful"] and p["actual_closures"] and clear),
                        arrived=row["arrived"],final=[baseline["final"],row["final"]],
                        plaza_peak=[max(plaza),max(entrance)],plaza_person_s_change=sum(entrance)-sum(plaza))
            freeze(cell/"pairs.json",dict(state=state,prefix=prefix,public=baseline["public"],pairs=pairs))
            freeze(cell/"seal.json",dict(design=design,result=sha(cell/"pairs.json")))


def summary(directory,spec,reference,draws,design):
    report={}
    for split,histories in draws.items():
        orders=reference["orders"] if split=="test" else [0]
        cases={}
        for h in range(1,len(histories)+1):
            by_order={}
            prefixes=set()
            for r in orders:
                worlds=[]
                for w in range(len(spec["existing_residual_s"])*len(spec["new_dwell_s"])):
                    cell=directory/split/f"h{h:02}"/f"r{r}"/f"w{w:02}"
                    if read(cell/"seal.json")!=dict(design=design,result=sha(cell/"pairs.json")):
                        raise ValueError("A threshold comparison changed after acquisition")
                    record=read(cell/"pairs.json")
                    prefixes.add(record["prefix"])
                    worlds.append(record["pairs"])
                actions={}
                for a in worlds[0]:
                    rows=[w[a] for w in worlds]
                    values=[p["baseline"]["seconds"]-p["controlled"]["seconds"] for p in rows]
                    actions[a]=dict(common=all(p["passes"] for p in rows), strict=sum(p["strict"] for p in rows),
                        clear=sum(p["cleared"] for p in rows), closures=[p["actual_closures"] for p in rows],
                        extra_exits=[p["completed_change"] for p in rows],bridge_relief_s=values,
                        plaza_peak=[p["plaza_peak"] for p in rows],plaza_person_s_change=[p["plaza_person_s_change"] for p in rows])
                by_order[str(r)]=actions
            if len(prefixes)!=1:
                raise ValueError("Gorge futures do not share the native history")
            stable=[a for a in actions if all(o[a]["common"] and 2*o[a]["strict"]>=len(worlds) for o in by_order.values())]
            cases[f"h{h:02}"]=dict(orders=by_order,stable=stable,stable_all_clear=[
                a for a in stable if all(o[a]["clear"]==len(worlds) for o in by_order.values())])
        report[split]=dict(histories=len(cases),stable=sum(bool(c["stable"]) for c in cases.values()),
                           all_clear_stable=sum(bool(c["stable_all_clear"]) for c in cases.values()),cases=cases)
    return report


def command(args,spec):
    if (args.stage not in ("plan","register","run","evaluate","report","strata-report") or args.workers not in (None,1)
            or any((args.initializer,args.policy,args.assessment,args.bank_dir,args.config))):
        raise ValueError("Use the complete early-metering comparison")
    reference=read(args.workspace/spec["reference"])
    if args.stage=="evaluate" and (not args.reference or read(args.reference)!=reference):
        raise ValueError("Use the independently assigned early-metering histories")
    if args.stage=="plan":
        return dict(protocol=spec,reference=reference)
    bank=PublicationBenchmark(args.workspace,args.out,read(args.workspace/spec["source"]))
    directory=bank.store.parent/spec["id"]
    base,draws=enroll(bank,directory,spec,reference)
    design=sha(directory/"registration/design.json")
    if args.stage=="register":
        return dict(design=design,test_commitment=sha(directory/"curator/test.json"))
    if args.stage in ("run","evaluate"):
        split="test" if args.stage=="evaluate" else "development"
        with exclusive(directory/"acquisition"):
            for h,draw in enumerate(draws[split],1):
                for r in (reference["orders"] if split=="test" else [0]):
                    measure(bank,directory,spec,base,split,h,draw,r,design)
        return dict(split=split,histories=len(draws[split]))
    result=dict(design=design, **summary(directory,spec,reference,draws,design))
    if args.stage=="strata-report":
        freeze(directory/"release.json",result)
        write(bank.root/spec["record"],result)
    return result
