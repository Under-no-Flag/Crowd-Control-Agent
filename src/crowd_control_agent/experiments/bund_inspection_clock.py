"""Preserve the ordinary stair-6 event at issue time when deployment is delayed."""
from copy import deepcopy
from pathlib import Path
from shutil import copyfile
import uuid
from xml.etree import ElementTree as ET

from crowd_control_agent.experiments.benchmark_sites import materialize
from crowd_control_agent.experiments.benchmark_threads import thread_count
from crowd_control_agent.provenance import digest, exclusive, freeze, read, sha


def build_models(ordinary, delayed_split, directory):
    with exclusive(directory):
        manifest=directory/"clocks.json"
        sources={str(path):sha(path) for path in (ordinary,delayed_split)}
        if not manifest.exists():
            copyfile(ordinary,directory/"both.mm")
            model=ET.parse(delayed_split)
            objects=model.find("Objects")
            event=deepcopy(ET.parse(ordinary).find("Objects/SixRestrictUp"))
            name="SixOrdinaryAtIssue"
            event.tag=name
            event.find("Name").set("v",name)
            event.find("GlobalID").set("v",str(uuid.uuid5(uuid.NAMESPACE_URL,"inspection/"+name)))
            event.find("ID").set("v",str(1+max(int(i.get("v")) for i in objects.findall("*/ID"))))
            objects.append(event)
            model.write(directory/"split.mm",encoding="utf-8",xml_declaration=True)
            freeze(manifest,dict(sources=sources,models={n:sha(directory/n) for n in ("both.mm","split.mm")}))
        frozen=read(manifest)
        if frozen["sources"]!=sources or any(sha(directory/n)!=v for n,v in frozen["models"].items()):
            raise ValueError("Delayed gate model or its original time schedule changed")
        return frozen["models"]


def delayed_branch(bank,store,site,h,state,action,rep):
    task=bank.task("test",site,h)
    delay=bank.design["delay_s"]
    threads=thread_count(bank.thread_policy,bank.design["id"],"test",site,h)
    spec=deepcopy(bank.base)
    spec["sites"][site].update(first_history_seed=task["seed"]-h+1,first_order=task["order"]+rep-h+1,
                               levels=[task["level"]])
    folder=store/"native"/site/f"h{h:02}"/digest(state)[:16]/f"r{rep}"/action
    with exclusive(folder):
        row=materialize(bank.root,store,spec,bank.templates,(site,h-1,int(digest(state)[:12],16),action),
                state=state,overrides={**task["overrides"],"control_at_s":bank.templates[site]["cut"]+delay,
                                       "simulation_threads":threads},folder=folder,gate_models=store/"models")
        for mode in ("run","audit"):
            if any(sha(folder/k)!=v for k,v in read(folder/(mode+"_files.json")).items()):
                raise ValueError("Delayed native archive changed")
        freeze(folder/"branch.json",dict(state=state,order=task["order"]+rep,threads=threads,
               result=sha(folder/"result.json"),database=row["database"],inspection=sha(folder/"inspection.json")))
    return row,folder
