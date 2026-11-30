"""Release lane/access screens only after checking each native witness and gate history."""
from collections import Counter
import csv
import sqlite3

from crowd_control_agent.experiments.bund_window import paired_result
from crowd_control_agent.provenance import freeze, read, sha
from crowd_control_agent.simulation.bund_visits import visits


def verify_lane_gates(folder, cfg, directed):
    cut, stop = cfg["issue_s"], cfg["issue_s"]+cfg["control_s"]
    with sqlite3.connect((folder/"waterfront.mmdb").resolve().as_uri()+"?mode=ro", uri=True) as db:
        for stair, closed in (("Stair06","Ball"),("Stair06UpLane","Box")):
            for end in ("Ball","Box"):
                observed = {}
                for start,last,state in db.execute(
                        f"select FirstFrame,LastFrame,GateState from {end}GateStatesRTree "
                        "join ObjectDB using(ObjectID) where ObjectName=?", (stair,)):
                    observed.update(dict.fromkeys(range(int(start),int(last)+1),int(state)))
                if any(observed.get(t)!=(0 if directed and end==closed and cut<=t<stop else 2)
                       for t in range(cfg["end_s"])):
                    raise ValueError(f"Unexpected native gate state: {stair}/{end} in {folder}")


def verify_cell(folder):
    job = read(folder/"run_job.json")
    row = read(folder/"measurement.json")
    for mode in ("run","audit"):
        if not read(folder/(mode+"_receipt.json"))["success"] or any(
                sha(folder/name)!=value for name,value in read(folder/(mode+"_files.json")).items()):
            raise ValueError(f"Changed native products in {folder}")
    if row["database"]!=read(folder/"run_files.json")["waterfront.mmdb"]:
        raise ValueError("Measurement database differs")
    if "lane_entries" in row:
        verify_lane_gates(folder,job["config"],folder.name=="lanes")
    plan = visits(job["config"],job["world"],job["seed"])
    completed = Counter()
    with (folder/"visits.csv").open(newline="") as fh:
        for person in csv.DictReader(fh):
            if person["exit_s"]:
                visit = plan[int(person["visit"])]
                cohort = ("central" if visit["final"].startswith("Central") else "base",
                          visit["origin"], "view" if visit["view"] else "direct")
                completed["/".join(cohort)] += 1
    if sum(completed.values())!=row["exits"] or len(plan)!=row["births"]:
        raise ValueError("Visit accounting differs")
    return row,completed


def release(out,preset):
    design = read(out/"design.json")
    if design["preset"]!=preset:
        raise ValueError("Design differs")
    screens = {}
    cells = {}

    def cell(path):
        if path not in cells:
            cells[path] = verify_cell(path)
        return cells[path]

    for group,actions in design["groups"].items():
        dev = out/"development"/group/"h11r0"
        survivors = read(dev/"summary.json")["common"]
        orders = [(dev,actions)]
        if survivors:
            orders.extend((out/"independent"/group/f"h{h:02}r{rep}",survivors)
                          for h in range(1,len(preset["independent"])+1) for rep in range(preset["orders"]))
        for directory,registered in orders:
            summary = read(directory/"summary.json")
            if set(summary["pairs"])!=set(registered):
                raise ValueError("Missing control screen")
            screen = {}
            for action,records in summary["pairs"].items():
                measured = []
                for i,rec in enumerate(records):
                    path = directory/f"w{i:02}"
                    base,base_cohort = cell(path/"two_way")
                    trial,trial_cohort = cell(path/action)
                    if rec!={"world":i,**paired_result(trial,base)}:
                        raise ValueError("Pair differs")
                    measured.append(dict(world=i,passes=rec["passes"],baseline_spatial=base["spatial_pass"],
                        spatial=trial["spatial_pass"],base_peak=max(base["entrance_peaks"].values(),default=0),
                        peak=max(trial["entrance_peaks"].values(),default=0),
                        base_streak=base["local_streaks"].get("upper",0),streak=trial["local_streaks"].get("upper",0),
                        completed_change=rec["exits_change"],cost_change=rec["cost_change"],
                        cohort_change={k:trial_cohort[k]-base_cohort[k] for k in sorted(base_cohort.keys()|trial_cohort.keys())},
                        lane_entries=trial.get("lane_entries"),database=trial["database"]))
                flags = [m["passes"] for m in measured]
                common = action in summary["common"]
                if (not flags or not all(flags[:-1]) or common!=flags[-1]
                        or common and len(flags)!=len(preset["worlds"])):
                    raise ValueError("Invalid stop or incomplete positive")
                screen[action] = dict(common=common,measured=measured)
            screens[directory.relative_to(out).as_posix()] = screen
    result = dict(design=sha(out/"design.json"),geometry=design["geometry"],native_archives=len(cells),screens=screens)
    freeze(out/"release.json",result)
    return {"release":str(out/"release.json"),"archives":len(cells),"screens":len(screens)}
