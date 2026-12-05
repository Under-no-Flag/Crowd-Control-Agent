"""Probe an installed SDK inside MassMotionConsole without changing the input model.

The host owns embedded SDK initialization. Standalone use initializes/finalizes
the SDK explicitly. MASSMOTION_RUNTIME_PROBE_JOB names the JSON input document.
This worker uses Python 3.7 syntax for MassMotion 11.0's embedded interpreter.
"""

import hashlib
import json
import os
from pathlib import Path
import sys
import time
import traceback


def inspect_database(mm, filename):
    database = mm.Database.open(str(filename))
    try:
        first, last = database.get_first_frame(), database.get_last_frame()
        counts, identities, sample = [], set(), None
        for frame in range(first, last + 1):
            agents = database.get_frame_data(frame)
            counts.append(len(agents))
            for agent in agents:
                identities.add(int(agent.get_agent_id()))
                if sample is None:
                    position = agent.get_position()
                    sample = {"frame": frame, "agent_id": int(agent.get_agent_id()),
                              "position": [position.get_x(), position.get_y(), position.get_z()]}
        if not identities:
            raise ValueError("The probe database contains no observable agents")
        return {"path": str(filename), "frame_rate": database.get_frame_rate(),
                "first_frame": first, "last_frame": last, "frames_read": len(counts),
                "agent_frame_observations": sum(counts), "unique_agents": len(identities),
                "peak_population": max(counts), "sample": sample}
    finally:
        database.close()


def probe(job):
    import massmotion_11_0 as mm

    if job["threads"] != 8:
        raise ValueError("The platform probe requires eight simulation threads")
    output = Path(job["database"])
    if output.exists():
        raise FileExistsError("Refusing to overwrite an earlier probe database")
    output.parent.mkdir(parents=True, exist_ok=True)
    embedded = mm.Sdk.is_embedded()
    initialized = False
    project = None
    simulation = None
    try:
        if not embedded:
            initialized = mm.Sdk.init()
            if not initialized:
                raise RuntimeError("SDK initialization failed")
        project = mm.Project.open(job["model"])
        project.set_working_directory(str(output.parent))
        options = mm.SimulationOptions()
        options.set_thread_count(job["threads"])
        options.set_random_seed(job["seed"])
        started = time.monotonic()
        simulation = mm.Simulation.create(project, "RuntimeProbe", str(output), options)
        steps, created, deleted = 0, 0, 0
        while not simulation.is_done():
            summary = simulation.step()
            steps += 1
            created += len(summary.get_created_agents())
            deleted += len(summary.get_deleted_agents())
        elapsed = time.monotonic() - started
        simulation = None
        project.close()
        project = None
        databases = [inspect_database(mm, output)]
        databases.extend(inspect_database(mm, name) for name in job.get("read_databases", []))
        return {"success": True, "embedded_sdk": embedded, "python_version": sys.version,
                "seed": job["seed"], "simulation_threads": job["threads"], "steps": steps,
                "created": created, "deleted": deleted, "simulation_elapsed_s": elapsed,
                "model_sha256": hashlib.sha256(Path(job["model"]).read_bytes()).hexdigest(),
                "databases": databases}
    finally:
        if simulation is not None:
            if not simulation.is_done():
                simulation.stop()
            simulation = None
        if project is not None:
            project.close()
        if initialized:
            mm.Sdk.fini()


if __name__ == "__main__":
    job_path = Path(os.environ["MASSMOTION_RUNTIME_PROBE_JOB"])
    job = json.loads(job_path.read_text(encoding="utf-8"))
    receipt_path = Path(job["receipt"])
    if receipt_path.exists():
        raise FileExistsError("Refusing to overwrite an earlier probe receipt")
    receipt_path.parent.mkdir(parents=True, exist_ok=True)
    try:
        result = probe(job)
    except Exception:
        result = {"success": False, "error": traceback.format_exc()}
        receipt_path.write_text(json.dumps(result, indent=2), encoding="utf-8")
        raise
    receipt_path.write_text(json.dumps(result, indent=2), encoding="utf-8")
    print(json.dumps(result, indent=2))
