"""Read two local camera footprints from a recorded MassMotion 11 database."""
import json
import os
import traceback
from collections import defaultdict, deque
from pathlib import Path


def measure(job):
    import massmotion_11_0 as mm
    floor_changes = defaultdict(list)
    for frame, agent, floor in job["floor_changes"]:
        floor_changes[frame].append((agent, floor))
    cfg = job["camera"]
    view, receiving = job["view"], job["receiving"]
    floors = {}
    previous = set()
    flow = deque(maxlen=job["flow_window_s"])
    output = {}
    db = mm.Database.open(job["database"])
    try:
        if db.get_frame_rate() != 1 or db.get_last_frame() < job["end_s"]-1:
            raise ValueError("Incomplete native one-second camera recording")
        for frame in range(job["end_s"]):
            floors.update(floor_changes[frame])
            inside = set()
            departures = stock = 0
            for person in db.get_frame_data(frame):
                aid = person.get_agent_id()
                floor = floors[aid]
                pos = person.get_position()
                x, z = pos.get_x(), pos.get_z()
                if floor == receiving["floor"]:
                    dx, dz = x-receiving["position"][0], z-receiving["position"][2]
                    stock += dx*dx + dz*dz <= cfg["receiving_radius_m"]**2
                if floor == view["floor"]:
                    dx, dz = x-view["position"][0], z-view["position"][2]
                    radius2 = dx*dx + dz*dz
                    if radius2 <= cfg["inner_radius_m"]**2:
                        inside.add(aid)
                    elif radius2 <= cfg["visible_radius_m"]**2 and aid in previous:
                        departures += 1
            previous = inside
            flow.append(departures)
            output[str(frame+1)] = {"view_outward": sum(flow), "six_receiving": stock}
    finally:
        db.close()
    return output


if __name__ == "__main__":
    path = Path(os.environ["INSPECTION_CAMERA_JOB"])
    try:
        data = measure(json.loads(path.read_bytes()))
        (path.parent/"counts.json").write_text(json.dumps(data), encoding="utf8")
        receipt = {"success": True, "seconds": len(data)}
    except Exception:
        receipt = {"success": False, "error": traceback.format_exc()}
    (path.parent/"probe_receipt.json").write_text(json.dumps(receipt), encoding="utf8")
