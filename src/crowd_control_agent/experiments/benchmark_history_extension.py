"""Add independently registered pre-cutoff entry profiles to the gorge development library."""
from concurrent.futures import ThreadPoolExecutor
from copy import deepcopy
from pathlib import Path
import sys

from crowd_control_agent.provenance import digest, exclusive, freeze, read, sha
from .benchmark_sites import materialize, worlds


def extension(root, spec):
    extra = read(root/"config/experiments/protocols/trc_gorge_histories.json")
    site = spec["sites"][extra["site"]]
    if (extra["parent"] != spec["id"] or extra["first_history"] != site["histories"]+1
            or any(type(n) != int or not 1 <= n <= 30 for n in extra["warm_arrivals"])):
        raise ValueError("Invalid independent warm-up extension")
    return extra


def collect_extra(args, selection=None):
    root = args.workspace.resolve()
    spec = read(root/"config/experiments/protocols/trc_sites.json")
    extra = extension(root,spec)
    storage = (args.out or root/"artifacts/unified").resolve()/spec["id"]
    name = extra["site"]
    templates = {c["scene"]: c for c in read(root/spec["base_protocol"])["tasks"]}
    cfg = deepcopy(spec)
    site = cfg["sites"][name]
    base = site["controls"][0]
    first = site["histories"]
    site.update(history_parameter="warm_arrivals", levels=[None]*first+extra["warm_arrivals"])
    indices = range(first, len(site["levels"]))
    jobs = [(name,i,0,base) for i in indices]
    if selection:
        h,w,a = selection["history"],selection["world"],selection["control"]
        if (selection["site"] != name or type(h) != int or h-1 not in indices or type(w) != int or
                not 0 <= w < len(worlds(site)) or a not in site["controls"]):
            raise ValueError("Unknown extended history or cell")
        jobs = [(name,h-1,w,a)]
    sys.path.insert(0, str(root/"scripts"))
    with exclusive(storage):
        freeze(storage/"extra_history_registration.json", {"parent":sha(storage/"registration.json"),
               "extension":extra,"adapter":sha(Path(__file__))})
        with ThreadPoolExecutor(args.workers or 2) as pool:
            panel = list(pool.map(lambda j: materialize(root,storage,cfg,templates,j),jobs))
        for r in panel:
            path = storage/name/f'h{r["history"]:02d}'
            reference = path/"w00"/base
            if not (reference/"result.json").is_file():
                materialize(root,storage,cfg,templates,(name,r["history"]-1,0,base))
            if read(reference/"result.json")["public"] != r["public"] or not r["nonzero"]:
                raise ValueError("Extended cell lacks a common nonzero observation")
            for e,packet in read(reference/"observations.json").items():
                freeze(storage/"public"/name/e/(path.name+".json"),packet)
        if selection is None:
            freeze(storage/"extra_histories.json",panel)
        return {"extended_cells":len(panel), "registration":digest(extra)}
