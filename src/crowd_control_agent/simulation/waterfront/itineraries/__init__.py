"""Second OD design. Separate viewing visits from tools used to steer into an open route."""
from collections import Counter
from .. import population, demand as sites
from ..paths import prescreen
from ..geometry import compile_network
from ..rules import ACTIONS
from ....provenance import read


def distribute(rows):
    # Only the group and its stable ordinal matter. No action, seed outcome or
    # future volume informs this template. Entries, times and people are unchanged.
    counts = Counter()
    new = []
    for person in rows:
        r = dict(person,via=list(person["via"]))
        group = r["group"]
        j = counts[group]
        counts[group]+=1
        if group == "south":
            # A northbound visit to the plaza should not require a simultaneous
            # return through its single upper stair. Walk on to the west steps.
            route = (("b9","north"),("gallery","west"),("b8","north"),
                     ("bJS","bJW","river","north"))[j%4]
            r.update(via=["WT_"+n for n in route[:-1]],goal="WT_"+route[-1])
        if group in ("near9","lo79"):
            r["via"].append("WT_b10")
        if group in ("up4","up5","up6","up7") and j%5 in (0,3):
            r["goal"]="WT_north"
        if group == "nearN" and j%3==0:
            r["goal"]="WT_south"
        if group == "north" and j%3==1:
            r["goal"]="WT_south"
        new.append(r)
    return new


def routes(root, m, seed, thin=1):
    net, polys = compile_network(*[read(root/"config/geometry"/k) for k in (
        "bund_behavior_layout.json","bund_v2041_surfaces.json")])
    worlds = [distribute(population.make(m,polys,seed,w,thin)) for w in (range(4) if thin==1 else [3])]
    paths = prescreen(net,polys,sites.targets(polys),worlds[-1])
    return {f"w{i}/{a}":rows for a in ACTIONS for i,rows in enumerate(worlds)},paths


def guidance(paths, action):
    result = {}
    for key, row in paths.items():
        if action=="u0":
            break
        sequence = []
        for ch,d,_ in row["actions"][action]["wait_permitted"]["crossings"]:
            # Place a turning instruction only across a restricted choice.
            # Never require the whole approach to assemble at a point in front of a gate.
            if ch in ("N","S"):
                if action not in ("u3a","u3b","u4"):
                    continue
            elif ch in ("2","3","10"):
                if any((a,b)==(ch,d) for a,b,_ in row["open"]["crossings"]):
                    continue
            elif ch in ("4","5","6","7","8","9"):
                if ch=="9" and not d and action!="u4":
                    continue
                if action=="u1" and ch in ("4","8","9"):
                    continue
            else:
                continue
            target = "WT_"+("a" if d else "b")+ch
            if target not in key.split(">"):
                sequence.append(target)
        if sequence:
            result[key]=sequence
    return result
