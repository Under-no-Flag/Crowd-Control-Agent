"""Read-only endpoint, replay and aggregate floor occupancy checks, without hotspot coordinates."""
import collections
import csv
import json
import math
import os
import sqlite3
import traceback
from pathlib import Path

import massmotion_11_0 as mm


def load(path):
    return json.loads(Path(path).read_text(encoding="utf-8"))


def audit(branch, cfg):
    path = branch/"behavior.mmdb"
    replay = branch/"bund_behavior_replay.mm"
    project = mm.Project.open(str(replay))
    try:
        run = project.get_simulation_run("GuidedVisitReplay")
        assert run.is_connected() and (branch/run.get_database_file_name()).resolve() == path.resolve()
        assert not project.get_journeys() and project.get_frame_rate() == cfg["native_hz"]
    finally:
        project.close()
    db = sqlite3.connect(path.as_uri()+"?mode=ro", uri=True)
    try:
        floor_ids = {v for v, in db.execute(
            "SELECT ObjectID FROM ObjectDB WHERE ObjectName IN ('MainPlatform','LowerPromenade')")}
        assert len(floor_ids) == 2
        changes = collections.defaultdict(list)
        for aid, first, floor in load(branch/"archived_floor_changes.json"):
            # Superposed walkable surfaces remain separate in cell counts.
            changes[int(first)].append((int(aid),int(floor)))
        states = dict(db.execute("SELECT EndState,COUNT(*) FROM AgentInfo GROUP BY EndState"))
        pop = dict(db.execute("SELECT FrameNumber,PopulationCount FROM Population"))
        version = db.execute("SELECT Value FROM MMProperties WHERE Key='MMVersion'").fetchone()[0]
    finally:
        db.close()
    native = load(branch/"run_report.json")
    remaining = 2*cfg["initial_per_level"]-native["exits"]
    assert states.get(0,0) == remaining and states.get(1,0) == native["exits"]
    assert sum(states.values()) == 2*cfg["initial_per_level"]
    start = cfg["cutoff_s"]
    stop = start+cfg["horizon_s"]
    minimum = min(pop[t] for t in range(start,stop))
    assert minimum > cfg["minimum_active_exclusive"] and remaining > cfg["minimum_active_exclusive"]
    db = mm.Database.open(str(path))
    try:
        assert db.get_last_frame()+1 == stop and db.get_frame_rate() == 1
        current = {}
        peaks = []
        exposures = []
        for frame in range(stop):
            current.update(changes[frame])
            if frame < start:
                continue
            bins = collections.Counter()
            for person in db.get_frame_data(frame):
                level = current.get(person.get_agent_id())
                if level in floor_ids:
                    pos = person.get_position()
                    bins[level, math.floor(pos.get_x()/5), math.floor(pos.get_z()/5)] += 1
            peaks.append(max(bins.values(),default=0))
            exposures.append(sum(n for n in bins.values() if n>=25))
    finally:
        db.close()
    with (branch/"aggregate_cells.csv").open("w",newline="") as stream:
        writer = csv.writer(stream)
        writer.writerow(["archived_frame","peak_5m_cell_people","people_in_cells_with_at_least_25"])
        writer.writerows(zip(range(start,stop),peaks,exposures))
    return dict(database_ok=True, replay_connected=True, native_version=version, minimum_archived=minimum,
                final_active=remaining, archived_exits=states.get(1,0), peak_cell_people=max(peaks),
                occupied_cell_exposure_person_s=sum(exposures), valid_frames=len(peaks))


exp = Path(os.environ["BUND_EXPERIMENT"])
try:
    cfg = load(exp/"effective_config.json")
    data = {}
    for path in load(exp/"manifest.json")["branches"]:
        branch = Path(path).parent
        data[branch.parent.name+"/"+branch.name] = audit(branch,cfg)
    result = dict(success=True, branches=data)
except Exception:
    result = dict(success=False, error=traceback.format_exc())
(exp/"database_audit.json").write_text(json.dumps(result,indent=2),encoding="utf-8")
