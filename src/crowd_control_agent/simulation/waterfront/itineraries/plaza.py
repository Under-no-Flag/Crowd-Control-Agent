"""Common lower promenade walk before a choice of southern attractions."""
from collections import Counter
from . import distribute, guidance as through_guidance
from .. import population, demand as sites
from ..paths import prescreen
from ..geometry import compile_network
from ..rules import ACTIONS
from ....provenance import read


def visits(rows):
    result = distribute(rows)
    counts = Counter()
    for r in result:
        group = r["group"]
        j = counts[group]
        counts[group]+=1
        if group == "south":
            # Enter the plaza from the timber deck, mix lower-only and upper visits.
            # For a return toward the west, avoid backtracking through the same plaza step.
            route = (("aJS","bJS","b9","north"),("aJS","gallery","west"),
                     ("aJS","bJW","river","north"),("aJS","bJW","square","west"))[j%4]
            r.update(via=["WT_"+n for n in route[:-1]],goal="WT_"+route[-1])
        elif group in ("lo79","near9","up9"):
            r["goal"]="WT_a10"
    return result


def routes(root, m, seed, thin=1):
    net, polys = compile_network(*[read(root/"config/geometry"/k) for k in (
        "bund_behavior_layout.json","bund_v2041_surfaces.json")])
    worlds = [visits(population.make(m,polys,seed,w,thin)) for w in (range(4) if thin==1 else [3])]
    paths = prescreen(net,polys,sites.targets(polys),worlds[-1])
    return {f"w{i}/{a}":rows for a in ACTIONS for i,rows in enumerate(worlds)},paths


def guidance(paths, action):
    result = through_guidance(paths,action)
    if action == "u4":
        for key in paths:
            if key=="lo79>WT_b9":
                result[key]=["WT_bJN"]
    return result
