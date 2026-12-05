"""Derived native geometry for the station outage and the permitted Bund reopening."""
import json
import xml.etree.ElementTree as ET

from ..experiments.bund_common import reopening_model
from ..provenance import read


def new_outages(reference):
    for i,(seed,order) in enumerate(reference["new_repair_histories"],5):
        yield "bund_waterfront",[f"br{i:02}","ood","repair",0.4,320],seed,order,"bund_routine"
    for i,(side,width,seed,order) in enumerate(reference["station_outages"],1):
        yield "station",[f"so{i:02}","ood","outage",2,160],seed,order,f"station_{side}_{width:g}"


def narrow_stair(source, target, side, width):
    tree = ET.parse(source)
    body = tree.find("Objects/"+side.title()+"Stair/Body")
    # The native mesh and its two four-point goal lines must agree.
    for path in ("Attributes/AttrCEActorGoalPointPositions/Data","Geometry/Geometry0/Vertices"):
        node = body.find(path)
        values = json.loads(node.attrib["v"])
        if len(values)!=12 or set(values[2::3])!={-2.5,2.5} or not 0<width<5:
            raise ValueError("Changed station stair geometry")
        values[2::3] = [z if z<0 else -2.5+width for z in values[2::3]]
        node.set("v",json.dumps(values,separators=(",",":")))
    target.parent.mkdir(parents=True,exist_ok=True)
    tree.write(target,encoding="utf-8",xml_declaration=True)


def verify_outage_prefix(folder, model, orders, seed):
    if model=="bund_routine":
        from ..experiments.bund_controls import neighbour_states
        for side,intervals in neighbour_states(folder/"waterfront.mmdb").items():
            values = {i:v for a,b,v in intervals for i in range(a,min(120,b+1))}
            if any(values.get(i)!=0 for i in range(120)):
                raise ValueError(f"Stair 6 was open before permission at {side}")
        return {"stair6_closed_before_s":120}
    side,width,_,_ = next(v for v in orders if v[2]==seed)
    tree = ET.parse(folder/"playback.mm")
    regular = ET.parse(folder.parent/"s01/playback.mm")
    widths,goals = {},{}
    for name in ("West","East"):
        path = f"Objects/{name}Stair/Body/"
        mesh = json.loads(tree.find(path+"Geometry/Geometry0/Vertices").get("v"))[2::3]
        widths[name] = max(mesh)-min(mesh)
        goal = "Attributes/AttrCEActorGoalPointPositions/Data"
        transverse = json.loads(tree.find(path+goal).get("v"))[2::3]
        baseline = json.loads(regular.find(path+goal).get("v"))[2::3]
        goals[name] = max(transverse)-min(transverse)
        if name.lower()==side:
            if not 0<goals[name]<max(baseline)-min(baseline):
                raise ValueError("The native connection width did not decrease on the affected side")
        elif transverse!=baseline:
            raise ValueError("The opposite native connection width also changed")
        if abs(widths[name]-(width if name.lower()==side else 5))>1e-6:
            raise ValueError("Reopened native stair mesh differs from its registered width")
    return {"playback_mesh_widths_m":widths,"playback_goal_line_widths_m":goals}


def models(root, folder, heldout):
    station = root/"models/anonymous_station/station.mm"
    outputs = {}
    for side,width,_,_ in heldout["station_outages"]:
        name = f"station_{side}_{width:g}"
        target = folder/(name+".mm")
        narrow_stair(station,target,side,width)
        outputs[name] = target
    base = root/read(root/"config/experiments/bund_waterfront.json")["model"]
    for key,second in (("routine",300),("early",120)):
        path = folder/("bund_"+key+".mm")
        reopening_model(base,path,second,600)
        outputs["bund_"+key] = path
    # In the directional variant 6 opens downwards only for 90 seconds.
    # The early model already has one opening event per direction.
    src = outputs["bund_early"]
    tree = ET.parse(src)
    objects = tree.find("Objects")
    up = objects.find("SixRestrictUp")
    if up.find("Attributes/AttrGateEventCommand/Data/EnumString").get("v") != "CommandOpen":
        raise ValueError("Expected the registered upward opening event")
    trigger = up.find("Attributes/AttrEventTriggerRange/Data")
    for edge in ("TriggerStart","TriggerEnd"):
        trigger.find(edge+"/TimeReference/TimeInSeconds").set("v","00:03:30")
    target = folder/"bund_early_directional.mm"
    tree.write(target,encoding="utf-8",xml_declaration=True)
    outputs["bund_early_directional"] = target
    return outputs


def check_directional_reopening(root,store,parent,templates):
    """One independent engineering probe of the new two-stage gate sequence."""
    import csv
    from collections import Counter
    from types import SimpleNamespace
    from ..contracts import Branch, ExtendedInitialState, ObservationBundle
    from ..experiments.bund_controls import neighbour_states
    from ..orchestration.native_capacity import THREADS,queued_worker
    from ..provenance import freeze,sha
    from .bund import BundRunner

    folder = store/"geometry_probe"
    model = store/"models/bund_early_directional.mm"
    if sha(model)!=read(store/"models/identity.json")["bund_early_directional"]:
        raise ValueError("Different directional reopening model")
    cfg = read(root/templates["bund_waterfront"]["model"])
    city = parent["sites"]["bund_waterfront"]
    cfg.update(model=str(model),end_s=212,issue_s=120,control_s=90,arrivals_until_s=210,
               arrival_probability=.4,activity_portals=city["activity_portals"],south_od=city["south_od"],
               local_exits=city["north_exits"],history_seed=126038100,simulation_threads=THREADS)
    runner = BundRunner(SimpleNamespace(native_config=cfg,workspace=root))
    runner.worker = root/"src/crowd_control_agent/experiments/bund_event_worker.py"
    with queued_worker(THREADS):
        runner.run(Branch("balanced_ordinary","up_only",126039500),
                   ExtendedInitialState((),(),ObservationBundle(())),folder,None)
    for side,intervals in neighbour_states(folder/"waterfront.mmdb").items():
        states = {t:v for a,b,v in intervals for t in range(a,min(b+1,212))}
        opens = 210 if side=="Ball" else 120
        if any(states.get(t)!=(0 if t<opens else 2) for t in range(212)):
            raise ValueError(f"Unexpected stair 6 gate sequence at {side}")
    with (folder/"crossings.csv").open(newline="") as stream:
        counts = Counter((r["channel"],r["side"]) for r in csv.DictReader(stream) if 120<=int(r["second"])-1<210)
    if counts["6","up"] or counts["7","down"]:
        raise ValueError("Passage in a prohibited direction")
    result = dict(history_seed=cfg["history_seed"],database_sha256=sha(folder/"waterfront.mmdb"),
                  tested_seconds=212,window_s=[120,210],simulation_threads=THREADS,
                  passages={f"{k}_{s}":counts[k,s] for k in ("6","7") for s in ("up","down")})
    freeze(folder/"verification.json",result)
    return result
