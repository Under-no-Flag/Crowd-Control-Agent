"""Qinhuai Track A MassMotion 11 console adapter (Embedded Python 3.7).

Extends the frozen Qinhuai walkable v3 model with dynamic benchmark flags,
optional OOD link closure (e.g. wenyuan_deck_n disabled at issue), and full
support for initial blind-zone residents on floor_square_inner.
"""

from contextlib import closing
import json
import os
from pathlib import Path
import sqlite3
import sys
import traceback


def simulate(job, folder):
    import massmotion_11_0 as mm
    import lkf_gate1_sdk as engine
    import lkf_gate2_native as native
    from urban_gate1_sdk import checksum, content_digest, mesh

    for key in ("model", "geometry"):
        if checksum(job[key]) != job[key + "_sha256"]:
            raise ValueError("Qinhuai Track A input mismatch: " + key)
    if content_digest(job["population"]) != job["population_sha256"]:
        raise ValueError("Population digest mismatch")
    db = folder / "people.mmdb"
    if len(str(db.resolve())) >= 185:
        raise ValueError("Qinhuai database path too long")
    engine.PASS_THROUGH = frozenset(
        node for node in job["routing"]["free"] if "wp:" + node not in job["portals"]
    )
    native.APPROACHES = ("west_staging",)
    project = mm.Project.open(job["model"])
    try:
        for journey in project.get_journeys():
            journey.set_enabled(False)
        portals = {}
        for key, p in job["portals"].items():
            if key in job["external_nodes"]:
                obj = project.get_portal(p["id"])
            else:
                obj = project.create_portal(p["id"], mesh(p["geometry"]))
                obj.set_visible(False)
            portals[key] = obj.get_id()
        connections = {obj.get_name()[6:]: obj for obj in [*project.get_links(), *project.get_ramps()]}
        floors = {x.get_name(): x.get_id() for x in project.get_floors()}
        names = {str(x.get_id()): x.get_name() for x in project.get_objects()}
        if set(connections) != set(job["endpoints"]):
            raise ValueError("Changed Qinhuai native connections")
        policy = native.Policy(job["action"], job["issue_frame"], job["stop_frame"], job["fps"])
        controlled = {k: connections[k] for k in job["gate_inventory"]}
        gates = native.NativeGates(mm, controlled, job["endpoints"], policy)
        for k in connections.keys() - controlled.keys():
            for direction in native.DIRECTIONS:
                gates.current[k, direction] = True
        project.set_working_directory(str(folder))
        project.set_start_time_in_seconds(0)
        project.set_frame_rate(job["fps"])
        project.set_duration_in_seconds(job["frames"] // job["fps"])
        opts = mm.SimulationOptions()
        opts.set_thread_count(job["simulation_threads"])
        opts.set_random_seed(job["seed"])
        opts.add_extra_goals(list(portals.values()))
        sim = mm.Simulation.create(project, "QinhuaiTrackA", str(db), opts)
        try:
            if not sim.is_valid():
                raise ValueError(str([e.get_description() for e in sim.get_issues()]))
            result = engine.trace(
                mm, sim, project.get_profile("Pedestrians").get_id(), job, folder,
                names, floors, portals, gates,
            )
            if not sim.is_done():
                sim.stop()
        finally:
            del sim
    finally:
        project.close()
    with closing(sqlite3.connect(str(db))) as conn:
        if conn.execute("PRAGMA quick_check").fetchone() != ("ok",):
            raise ValueError("Corrupt native database")
    return dict(
        result,
        success=True,
        sqlite_quick_check="ok",
        native_database_sha256=checksum(db),
        included_in_main_denominator=bool(job.get("included_in_main_denominator", False)),
        formal_benchmark_allowed=bool(job.get("formal_benchmark_allowed", False)),
    )


if __name__ == "__main__":
    path = Path(os.environ["CROWD_CONTROL_FZM_TA"])
    try:
        job = json.loads(path.read_bytes())
        sys.path.insert(0, job["source_dir"])
        result = simulate(job, path.parent)
    except Exception:
        result = {"success": False, "traceback": traceback.format_exc()}
    (path.parent / "gate1_receipt.json").write_text(json.dumps(result), encoding="utf-8")
    if not result["success"]:
        raise RuntimeError(result["traceback"])
