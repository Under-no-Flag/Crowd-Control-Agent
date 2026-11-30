"""Curator-side held-out evaluation of an immutable participant decision."""
from math import ceil, floor

from crowd_control_agent.config.experiment import identifier
from crowd_control_agent.evaluation.benchmark import comparison
from crowd_control_agent.provenance import digest, freeze, read, sha
from .conditional_operations import prefix


def compatible(measured,clean,error):
    if [r[:3] for r in clean]!=[r[:3] for r in measured]:
        raise ValueError("Observation sensors or clocks do not match")
    return all(ceil(p[-1]*(1-error)-0.5)<=m[-1]<=floor(p[-1]*(1+error)+0.5)
               for m,p in zip(measured,clean))


def score(bank,name):
    directory = bank.store/"participants"/identifier(name)
    reg = read(directory/"registration.json")
    decision = read(directory/"decision.json")
    ledger = directory/"ledger.json"
    if (reg["split"]!="test" or reg["design"]!=sha(bank.store/"design/registration.json")
            or reg.get("rules")!=sha(bank.store/"evaluation_design/v2/registration.json")
            or decision["registration"]!=sha(directory/"registration.json")
            or decision["ledger"]!=digest(read(ledger) if ledger.exists() else {})):
        raise ValueError("Expected a sealed held-out decision and unchanged query ledger")
    site,h = reg["site"],reg["history"]
    controls = bank.base["sites"][site]["controls"]
    a,delay = decision["control"],decision["delay_s"]
    support = bank.task("test",site,h)["states"]
    results = []
    for rep in bank.test["replicates"]:
        for index,state in enumerate(support):
            b,ref = bank.branch("test",site,h,state,controls[0],rep)
            if digest(read(ref/"observations.json")[reg["track"]]) != reg["public"]:
                raise ValueError("Scoring world does not reproduce the registered public history")
            if delay and not compatible(read(directory/"inspection.json")["at_inspection"],
                    read(ref/"inspection.json")["0"],reg["sensor_error"]):
                continue
            arms = controls if a=="capacity_alert" else [a]
            spatial = {}
            for arm in arms:
                r,folder = bank.branch("test",site,h,state,arm,rep,delay)
                if delay and prefix(folder,site,bank.templates[site]["cut"]+delay)!=prefix(ref,site,bank.templates[site]["cut"]+delay):
                    raise ValueError("Counterfactual changed the observation used to act")
                physical = (read(folder/"capacity.json")["passes"] if site=="station" else
                            max(r["streak"])<10 if site=="gorge" else r["spatial_pass"])
                spatial[arm] = physical
                if a!="capacity_alert":
                    metric = comparison(site,r,b)
                    results.append(dict(replicate=rep,world=index,physical_pass=physical,
                        new_action=a!=controls[0],admissible=physical and metric["passes"] if a!=controls[0] else None,metrics=metric,
                        baseline=b["database"],executed=r["database"]))
            if a=="capacity_alert":
                results.append(dict(replicate=rep,world=index,all_controls_overloaded=not any(spatial.values())))
    summary = dict(trial=name,site=site,history=h,conditional=bool(delay),world_replicates=len(results),
                   all_compatible_pass=(all(r.get("all_controls_overloaded",r.get("admissible")) for r in results)
                         if results and a!=controls[0] else None),outcomes=results)
    freeze(bank.store/"scores"/(name+".json"),summary)
    return summary
