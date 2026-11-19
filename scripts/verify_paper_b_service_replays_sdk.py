"""Read-only MassMotionConsole replay check and export of the common synthetic sensor history."""
import csv
import gzip
import hashlib
import json
import os
import struct
import traceback
from pathlib import Path

import massmotion_11_0 as mm


def inspect(exp):
    cfg = json.loads((exp/"effective_config.json").read_text())
    summary = json.loads((exp/"summary.json").read_text())
    report = []
    for index, row in enumerate(summary):
        replay = exp/row["replay"]
        project = mm.Project.open(str(replay))
        try:
            run = project.get_simulation_run("AllocationReplay")
            assert run.is_connected() and project.get_frame_rate() == cfg["frame_rate"]
            db_file = Path(run.get_database_file_name())
            assert (replay.parent/db_file).resolve() == (replay.parent/"result.mmdb").resolve()
        finally:
            project.close()
        db = mm.Database.open(str(replay.parent/"result.mmdb"))
        public = None
        region_file = None
        try:
            assert db.get_agent_count() == row["births"]
            assert db.get_last_frame()+1 == row["final_second"]
            snapshots = {}
            checked = (0, cfg["cutoff_s"]//2, cfg["cutoff_s"]-1)
            frames = range(cfg["cutoff_s"]) if index == 0 else checked
            public_digest = hashlib.sha256()
            archived_samples = 0
            dynamic = bool(cfg.get("history_requests_per_side_s") or cfg.get("history_rates_per_side"))
            if dynamic:
                frames = range(cfg["cutoff_s"])
            if cfg.get("layout") == "buffer_corridor_receivers":
                frames = range(db.get_last_frame()+1)
                region_file = (replay.parent/"region_counts.csv").open("w",newline="",encoding="utf-8")
                region_writer = csv.writer(region_file)
                region_writer.writerow(["second","receiver_b","buffer_b","central_aisle","buffer_a","receiver_a","active"])
                goal_z = cfg["grid_rows"]*cfg["grid_spacing_m"]/2+15
                outer = goal_z-cfg["receiver_strip_depth_m"]
            if index == 0:
                public = gzip.open(str(exp/"public_positions.csv.gz"), "wt", newline="", encoding="utf-8")
                writer = csv.writer(public)
                writer.writerow(["available_second", "track", "x_m", "z_m"])
            previous_ids = {}
            next_track = 1
            for frame in frames:
                digest = hashlib.sha256()
                current_ids = {}
                data = sorted(db.get_frame_data(frame), key=lambda v: v.get_agent_id())
                regions = [0]*5
                for person in data:
                    pos = person.get_position()
                    aid = person.get_agent_id()
                    x, z = pos.get_x(), pos.get_z()
                    digest.update(struct.pack("<Idd", aid, x, z))
                    if region_file:
                        region = 0 if z <= -outer else 1 if z < -goal_z/2 else 4 if z >= outer else 3 if z > goal_z/2 else 2
                        regions[region] += 1
                    if (public or dynamic) and frame < cfg["cutoff_s"] and -20 <= x <= 20:
                        track = previous_ids.get(aid)
                        if track is None:
                            track = next_track
                            next_track += 1
                        current_ids[aid] = track
                        public_digest.update(struct.pack("<iIdd",frame+1,track,x,z))
                        archived_samples += 1
                        if public:
                            writer.writerow([frame+1, track, x, z])
                previous_ids = current_ids
                if region_file:
                    assert sum(regions) == len(data)
                    region_writer.writerow([frame+1,*regions,len(data)])
                if frame in checked:
                    snapshots[str(frame)] = digest.hexdigest()
        finally:
            db.close()
            if public:
                public.close()
            if region_file:
                region_file.close()
        result = dict(replay=row["replay"], connected=True, archived_positions=snapshots)
        if dynamic:
            result.update(public_archive_sha256=public_digest.hexdigest(), archived_public_rows=archived_samples)
        report.append(result)
    assert all(r["archived_positions"] == report[0]["archived_positions"] for r in report)
    if cfg.get("history_requests_per_side_s"):
        assert len({r["public_archive_sha256"] for r in report})==1 and report[0]["archived_public_rows"]>0
    return report


exp = Path(os.environ["PAPER_B_ALLOCATION_AUDIT"])
try:
    audit = dict(success=True, branches=inspect(exp))
except Exception:
    audit = dict(success=False, error=traceback.format_exc())
(exp/"replay_verification.json").write_text(json.dumps(audit, indent=2), encoding="utf-8")
