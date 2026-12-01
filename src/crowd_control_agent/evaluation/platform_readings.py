"""Oracle information value of a simultaneous count, including integer rounding at both noise bounds."""
from collections import defaultdict
from itertools import product
from math import ceil, floor
from pathlib import Path
from random import Random

from crowd_control_agent.experiments.station_platform_inspection import conditions
from crowd_control_agent.provenance import digest, freeze, read, sha, write


def possible_packets(row, error):
    counts = (row["platform"]["west"],row["platform"]["east"])
    bounds = [range(max(0,ceil(n*(1-error)-0.5)),floor(n*(1+error)+0.5)+1) for n in counts]
    return product(*bounds)


def near_majority(state):
    return (state["west_percent"] > 50) == (state["berth"] == "west")


def information_value(rows, actions, error):
    def common(indices):
        return sorted(a for a in actions if all(rows[i]["results"][a]["passes"] for i in indices))

    ordinary = common(range(len(rows)))
    compatible = defaultdict(list)
    for i,row in enumerate(rows):
        for packet in possible_packets(row,error):
            compatible[packet].append(i)
    groups = []
    for indices in sorted({tuple(v) for v in compatible.values()}):
        packets = [p for p,ids in compatible.items() if tuple(ids)==indices]
        groups.append(dict(packets=sorted(packets), compatible_world_orders=len(indices), common=common(indices)))
    can_act = [bool(g["common"]) for g in groups]
    # Different integer packets have no assumed probability distribution.
    return dict(halls_only=ordinary, added_camera=groups, any_packet=any(can_act), every_packet=all(can_act),
                recovered_some=not ordinary and any(can_act), recovered_all=not ordinary and all(can_act))


def enrolled_rows(directory,spec,split,h,orders,design):
    rows=[]
    for order in orders:
        for w,state in enumerate(conditions(spec)):
            cell=directory/split/f"h{h:02}"/f"r{order}"/f"w{w:02}"
            if read(cell/"seal.json")!=dict(registration=design,result=sha(cell/"measurements.json")):
                raise ValueError("Changed native station measurements")
            row=read(cell/"measurements.json")
            if row["state"]!=state:
                raise ValueError("Station measurements belong to a different operating condition")
            rows.append(row)
    if len({digest(r["halls"]) for r in rows}) != 1:
        raise ValueError("The two stopping positions are distinguishable through the registered hall packet")
    return rows


def summarize(root,directory,spec,draws,reference,design,publish):
    policy = dict(design=design, evaluation=sha(Path(__file__)), tracks=spec["tracks"],
                  menus={"all":["open_west","open_east","field_dispatch","sustained_dispatch"],
                         "fixed_side":["open_west","open_east"]},
                  criterion="same action on all compatible worlds and orders; enumerate every rounded count pair")
    freeze(directory/"evaluation/registration.json",policy)
    expected=sum(len(draws[s])*len(reference["orders"] if s=="test" else spec["development_orders"])
                 for s in draws)*len(conditions(spec))
    complete=sum(1 for s in draws for _ in (directory/s).glob("h*/r*/w*/seal.json"))
    if complete != expected:
        if publish:
            raise ValueError("Both enrolled splits and every world order must be complete")
        return dict(completed_world_orders=complete, expected=expected, scoring=sha(directory/"evaluation/registration.json"))
    totals = {}
    detail = {}
    example = {}
    for split, participants in draws.items():
        orders = reference["orders"] if split=="test" else spec["development_orders"]
        histories = {}
        stats = {}
        for h in range(1,len(participants)+1):
            rows = enrolled_rows(directory,spec,split,h,orders,design)
            history = {}
            for condition in spec["service_conditions"]:
                cohort = rows if condition=="independent_direction" else [r for r in rows if near_majority(r["state"])]
                for menu,actions in policy["menus"].items():
                    for error in spec["tracks"]:
                        key=f"{condition}/{menu}/{error}"
                        v=information_value(cohort,actions,error)
                        history[key]=v
                        count=stats.setdefault(key,dict(histories=0,halls=0,any_packet=0,every_packet=0,
                                                        recovered_some=0,recovered_all=0))
                        count["histories"]+=1
                        count["halls"]+=bool(v["halls_only"])
                        for name in ("any_packet","every_packet","recovered_some","recovered_all"):
                            count[name]+=v[name]
            histories[f"h{h:02}"]=history
            if split=="development" and h==1:
                example=history
        detail[split]=histories
        totals[split]=stats
    freeze(directory/"release/curator.json",detail)
    result=dict(design=design, scoring=sha(directory/"evaluation/registration.json"),
                evidence=sha(directory/"release/curator.json"), counts=totals, development_example=example,
                world_orders=complete, branches=complete*(1+len(policy["menus"]["all"])))
    if publish:
        freeze(directory/"release/summary.json",result)
        write(root/spec["record"],result)
    return result


def inspect(directory,spec,draws,request):
    if set(request)!={"split","history","sensors","condition","error"}:
        raise ValueError("Select a split, history, sensor configuration, service condition and error bound")
    split,h = request["split"],request["history"]
    error = request["error"]
    if (split not in draws or type(h) is not int or not 1<=h<=len(draws[split])
            or request["sensors"] not in ("halls","halls_and_platform") or error not in spec["tracks"]
            or request["condition"] not in spec["service_conditions"]):
        raise ValueError("Unregistered inspection")
    worlds = conditions(spec)
    eligible = [w for w,s in enumerate(worlds) if request["condition"]=="independent_direction" or near_majority(s)]
    seed = draws[split][h-1][0]
    w=eligible[int(digest(["platform",seed])[:12],16)%len(eligible)]
    cell=directory/split/f"h{h:02}"/"r0"/f"w{w:02}"
    if read(cell/"seal.json")!=dict(registration=sha(directory/"registration/design.json"),result=sha(cell/"measurements.json")):
        raise ValueError("Realized inspection does not have a valid native receipt")
    row=read(cell/"measurements.json")
    track=next(str(e) for e in spec["tracks"] if e==error)
    packet=list(row["halls"][track])
    cut=spec["platform_camera"]["cut_s"]
    if request["sensors"]=="halls_and_platform":
        for side in ("west","east"):
            sensor="platform_"+side
            measured=round(row["platform"][side]*(1+Random(f"{seed}/{cut}/{sensor}").uniform(-error,error)))
            packet.append([cut,cut,sensor,measured])
    return dict(issue_s=cut,at_issue=packet)
