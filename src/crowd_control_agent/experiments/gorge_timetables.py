"""Develop group-arrival histories with a published coach timetable and a subsequent clearance window."""
from copy import deepcopy
from itertools import product
from pathlib import Path

from crowd_control_agent.experiments.benchmark_revision import RevisedBenchmark
from crowd_control_agent.experiments.benchmark_sites import materialize
from crowd_control_agent.experiments.gorge_arrivals import useful_pair
from crowd_control_agent.experiments.serial_benchmark import frozen_source
from crowd_control_agent.orchestration.native_capacity import THREADS, queued_worker
from crowd_control_agent.provenance import exclusive, freeze, read, sha


def command(args, spec):
    if args.stage not in ("run","plan","report") or args.workers not in (None,1) or any(
            (args.config,args.policy,args.assessment,args.initializer,args.bank_dir)):
        raise ValueError("Use the registered development timetable screen")
    root=args.workspace.resolve()
    source=RevisedBenchmark(root,args.out,read(root / spec["revision"]))
    frozen_source(source)
    store=source.store.parent / spec["id"]
    with exclusive(store/"registration"):
        freeze(store/"registration/design.json",dict(spec=spec, threads=THREADS, code=sha(Path(__file__)),
               scorer=sha(Path(__file__).with_name("gorge_arrivals.py")),
               source=sha(source.store/"design/registration.json")))
    if args.stage=="run":
        with exclusive(store/"run"):
            for i,(profile,load) in enumerate(product(spec["profiles"],spec["loads"]),1):
                if profile["post"] % (len(profile["starts"])*profile["duration"]):
                    raise ValueError("The coach schedule would truncate arriving visitors")
                state=dict(arrival="convoy",post_arrivals=profile["post"],
                           existing_residual_s=load["existing"],new_dwell_s=spec["new_dwell_s"])
                for h,(seed,order) in enumerate(spec["development"],1):
                    path=store / f"c{i:02}" / f"h{h:02}"
                    if (path/"seal.json").exists():
                        if read(path/"seal.json")["pair"]!=sha(path/"pair.json"):
                            raise ValueError("The development comparison changed")
                        continue
                    base=deepcopy(source.base)
                    base["sites"]["gorge"].update(first_history_seed=seed,first_order=order,levels=[load["viewers"]])
                    options=dict(control_at_s=30,warm_arrivals=load["warm"],post_arrivals=profile["post"],
                        convoy_starts_s_after_cutoff=profile["starts"],convoy_duration_s=profile["duration"],
                        simulation_threads=THREADS)
                    with exclusive(path), queued_worker(THREADS):
                        pair=[]
                        for action in ("two_way","meter"):
                            folder=path/action
                            row=materialize(root,store,base,source.templates,("gorge",0,0,action),
                                state=state,overrides=options,folder=folder)
                            pair.append((row,folder))
                        result=useful_pair(*pair[0],*pair[1],spec["spatial"])
                        freeze(path/"pair.json",result)
                        freeze(path/"seal.json",dict(pair=sha(path/"pair.json"),registration=sha(store/"registration/design.json")))
    return {str(f.relative_to(store)):read(f) for f in sorted(store.glob("c*/h*/pair.json"))}
