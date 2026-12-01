"""Test the fixed east gate decision on the enrolled light station histories."""
from crowd_control_agent.analysis.benchmark_supplement import pedestrian_prefix
from crowd_control_agent.evaluation.benchmark import comparison
from crowd_control_agent.orchestration.conditional_benchmark import prepare
from crowd_control_agent.orchestration.native_capacity import THREADS, queued_worker
from crowd_control_agent.provenance import digest, exclusive, freeze, read, sha


def diagnose(bank):
    prepare(bank)
    cases={}
    for split in ("development","test"):
        release=read(bank.store/"release"/(split+".json"))["station"]
        if release["registered"]!=release["complete"]:
            raise ValueError("Complete both directions before testing the fixed east decision")
        for h in range(1,1+bank.histories(split,"station")):
            task=bank.task(split,"station",h)
            if task["group"]!=0:
                continue
            side=sorted({s["west_percent"] for s in task["states"]})
            for rep in (bank.test["replicates"] if split=="test" else [0]):
                key=f"{split}/h{h:02}/r{rep}"
                path=bank.store/"oracle"/split/"station"/f"h{h:02}"/f"r{rep}.json"
                row=read(path)
                if release["histories"][f"h{h:02}"][str(rep)]["certificate"]!=sha(path):
                    raise ValueError("Fixed-east diagnosis encountered a changed history certificate")
                fail=row["failures"]["open_east"]
                item=dict(west_percent=side, common=row["common"], certificate=sha(path))
                if fail:
                    i=fail[0]
                    item.update(east_passes_all=False, failure_world=i, database=row["databases"][f"{i}/open_east"])
                elif "open_east" in row["common"]:
                    item.update(east_passes_all=True, worlds=len(task["states"]))
                else:
                    extra=[]
                    with queued_worker(THREADS):
                        for i,state in enumerate(task["states"]):
                            base,ref=bank.branch(split,"station",h,state,"usual",rep)
                            east,folder=bank.branch(split,"station",h,state,"open_east",rep)
                            cut=bank.templates["station"]["cut"]
                            past=pedestrian_prefix(ref,"station",cut)
                            if (past!=pedestrian_prefix(folder,"station",cut) or base["demand"]!=east["demand"] or
                                    digest(read(ref/"observations.json")["0"])!=row["clean_prefix"]):
                                raise ValueError("Direction check changed the paired history or passenger demand")
                            pair=comparison("station",east,base)
                            ok=pair["passes"] and read(folder/"capacity.json")["passes"]
                            extra.append(dict(world=i, passes=ok, prefix=past, baseline=base["database"],database=east["database"]))
                            if not ok:
                                break
                    item.update(east_passes_all=all(p["passes"] for p in extra),extra=extra)
                cases[key]=item
    target=bank.store/"release/station_fixed_east.json"
    with exclusive(bank.store/"station_direction"):
        freeze(target,cases)
    return dict(cases=cases,release=sha(target))
