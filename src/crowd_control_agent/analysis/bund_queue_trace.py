"""Read directional queue time series from sealed Bund archives in the native SDK."""
from collections import Counter, defaultdict
import csv
import json
import os
from pathlib import Path
import sys
import traceback


def trace(folder, layout):
    import massmotion_11_0 as mm
    from crowd_control_agent.analysis.bund_queue import entrance_queue
    from crowd_control_agent.analysis.bund_replay import changes

    cfg = json.loads((folder / "audit_job.json").read_bytes())["config"]
    network = layout["network"]
    channel = {name: number for number, group in network["channel_passages"].items()
               for name in group["connections"] if number in ("5", "6", "7")}
    ends = {}
    for row in network["connections"]:
        if row["name"] in channel and row.get("explicit_goal_lines"):
            ordered = sorted(row["explicit_goal_lines"], key=lambda line: sum(p[1] for p in line)/len(line))
            ends[row["name"]] = [[(p[0], p[2]) for p in line] for line in ordered]
    cut, end = cfg["issue_s"], cfg["end_s"]
    events = {"view": {}, "leave_view": {}}
    with (folder / "events.csv").open(newline="") as f:
        for r in csv.DictReader(f):
            if r["event"] in events:
                events[r["event"]][int(r["id"])] = int(r["second"])
    states = json.loads((folder / "archive_states.json").read_bytes())
    floors, targets = changes(states["floors"]), changes(states["targets"])
    surface, target = {}, {}
    result = {n+"_"+d: [] for n in ("5", "6", "7") for d in ("up", "down")}
    db = mm.Database.open(str(folder / "waterfront.mmdb"))
    if db.get_frame_rate() != 1 or db.get_last_frame()+1 < end:
        raise ValueError("Incompatible archive clock")
    for k in range(end):
        surface.update(floors[k])
        target.update(targets[k])
        if k < cut:
            continue
        approaching = defaultdict(list)
        for a in db.get_frame_data(k):
            aid = a.get_agent_id()
            floor, waypoint = surface[aid], target.get(aid)
            if (floor not in ("MainPlatform", "LowerPromenade") or waypoint not in ends or
                    events["view"].get(aid, end+1) <= k < events["leave_view"].get(aid, end+1)):
                continue
            p = a.get_position()
            approaching[waypoint, floor == "MainPlatform"].append((aid, p.get_x(), p.get_z(), a.get_speed()))
        counts = Counter()
        for (waypoint, down), agents in approaching.items():
            blocked, _ = entrance_queue(agents, ends[waypoint][int(down)], cfg)
            counts[channel[waypoint] + ("_down" if down else "_up")] += len(blocked)
        for name in result:
            result[name].append(counts[name])
    del db
    peaks = json.loads((folder / "result.json").read_bytes())["entrance_peaks"]
    if any(max(v) != peaks.get(k, 0) for k, v in result.items()):
        raise ValueError("Directional series disagrees with sealed peak")
    return result


if __name__ == "__main__":
    path = Path(os.environ["BUND_QUEUE_TRACE_JOB"])
    try:
        job = json.loads(path.read_bytes())
        sys.path.insert(0, job["src"])
        layout = json.loads(Path(job["layout"]).read_bytes())
        traces = {r["database"]: trace(Path(r["folder"]), layout) for r in job["branches"]}
        (path.parent / "queues.json").write_text(json.dumps(traces), "utf8")
        receipt = {"success": True}
    except Exception:
        receipt = {"success": False, "error": traceback.format_exc()}
    (path.parent / "probe_receipt.json").write_text(json.dumps(receipt), "utf8")
