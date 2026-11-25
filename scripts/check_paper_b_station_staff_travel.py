"""Pair the short device response with a geometry-based central staff travel time."""
import argparse
from concurrent.futures import ThreadPoolExecutor
import math
from pathlib import Path
import shutil

from paper_b_station_policy import acceptable
from run_paper_b_station_receivers import MODEL, PRESET, audit, folder, read, register, run_console, sha, write
from run_paper_b_station_sustained import EXTENSION, freeze


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--paired",required=True,type=Path)
    parser.add_argument("--out",required=True,type=Path)
    parser.add_argument("--workers",type=int,default=3)
    args = parser.parse_args()
    source,root = args.paired.resolve(),args.out.resolve()
    base,follow = read(PRESET),read(EXTENSION)
    root.mkdir(exist_ok=True,parents=True)
    # From the centre of the distributing concourse, via stair foot and landing,
    # to the operating point at the same side's gateline. Units are metres.
    stations = [(0,0),(31.15,0),(44.85,5),(58,5)]
    distance = sum(math.dist(a,b) for a,b in zip(stations,stations[1:]))
    speed = 1.2
    effective = math.ceil(distance/speed)+base["policy"]["staff_walk_s"]
    frozen = {"polyline_x_elevation_m":stations,"distance_m":distance,"unimpeded_speed_m_s":speed,
              "travel_plus_switch_s":effective,"source":sha(Path(__file__)),"model":sha(MODEL),
              "paired_scores":{h["id"]:sha(source/h["id"]/"reference_scores.json") for h in follow["histories"]}}
    # Tuples are serialized as JSON arrays both on first registration and on recovery.
    frozen["polyline_x_elevation_m"] = [list(p) for p in stations]
    freeze(root/"registration.json",frozen)
    tasks,configs = [],{}
    for hist in follow["histories"]:
        name = hist["id"]
        h = root/name
        h.mkdir(exist_ok=True)
        if not (h/"station.mm").exists():
            shutil.copyfile(MODEL,h/"station.mm")
        if sha(h/"station.mm")!=sha(MODEL):
            raise ValueError("Changed station geometry")
        cfg = read(source/name/"registration.json")["config"]
        cfg["policy"] = {**cfg["policy"],"staff_walk_s":effective}
        register(h,cfg)
        configs[name] = cfg
        for cell in read(source/name/"reference_scores.json")["cells"]:
            for action in ("field_dispatch","sustained_dispatch"):
                tasks.append((name,cell,action))
    def run(task):
        name,cell,action = task
        seed,p = cell["seed"],cell["west_probability"]
        directory = folder(root/name,"reference",seed,p,action)
        cfg = configs[name]
        run_console(root/name,cfg,directory,"run",seed=seed,west_probability=p,action=action)
        slow = audit(directory,cfg,action)
        fast,usual = cell["actions"][action],cell["actions"]["usual"]
        if (slow["pulse_sha256"]!=usual["pulse_sha256"] or slow["public_sha256"]!=usual["public_sha256"]
            or slow["decision"]["ordered_at"]!=fast["decision"]["ordered_at"] or slow["decision"]["side"]!=fast["decision"]["side"]):
            raise ValueError("Unpaired passengers or different staff orders")
        sensors = run_console(root/name,cfg,directory,"sensors")
        return {"history":name,"seed":seed,"west_probability":p,"action":action,
                "slow":slow,"passed":acceptable(slow,usual,cfg["screen"]),"sensors":sensors["samples"]}
    with ThreadPoolExecutor(max_workers=args.workers) as pool:
        result = list(pool.map(run,tasks))
    write(root/"scores.json",result)


if __name__=="__main__":
    main()
