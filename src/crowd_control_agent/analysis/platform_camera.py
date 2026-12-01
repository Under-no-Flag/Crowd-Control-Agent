"""Read platform occupancy at the issue frame using only the native camera footprint."""
import json
import os
from pathlib import Path
import traceback


def inspect(database, camera):
    import massmotion_11_0 as mm
    db = mm.Database.open(database)
    try:
        hz = db.get_frame_rate()
        frame = int(hz * (camera["cut_s"] - camera["lag_s"])) - 1
        left, centre, right = camera["x_edges_m"]
        near, far = camera["abs_z_m"]
        west = east = 0
        for agent in db.get_frame_data(frame):
            p = agent.get_position()
            if near <= abs(p.get_z()) <= far and abs(p.get_y()) <= camera["max_abs_y_m"]:
                west += left <= p.get_x() < centre
                east += centre <= p.get_x() <= right
        return dict(frame=frame, hz=hz, west=west, east=east)
    finally:
        db.close()


if __name__ == "__main__":
    jobfile = Path(os.environ["STATION_PLATFORM_CAMERA"])
    job = json.loads(jobfile.read_bytes())
    try:
        counts = inspect(job["database"], job["camera"])
        (jobfile.parent / "counts.json").write_text(json.dumps(counts), encoding="utf8")
        receipt = {"success": True}
    except Exception:
        receipt = {"success": False, "error": traceback.format_exc()}
    (jobfile.parent / "probe_receipt.json").write_text(json.dumps(receipt), encoding="utf8")
