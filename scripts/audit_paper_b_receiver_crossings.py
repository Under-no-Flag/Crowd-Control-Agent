"""Reconstruct receiving-line crossings from the saved MassMotion replay and compare the signed ledgers."""
import csv
import json
import math
import os
import sqlite3
from collections import Counter, defaultdict
from pathlib import Path


REQUEST = "PAPER_B_RECEIVER_REPLAY_REQUEST"


def require(condition, message):
    if not condition:
        raise ValueError(message)


def archived_positions(database, frames):
    """Return selected agent coordinates at integer replay frames through the native SDK."""
    import massmotion_11_0 as mm
    db = mm.Database.open(str(database))
    try:
        require(db.get_frame_rate() == 1 and db.get_first_frame() == 0, "Unexpected native clock")
        result = {}
        for frame, ids in sorted(frames.items()):
            require(0 <= frame <= db.get_last_frame(), "Crossing falls outside the native replay")
            positions = {}
            for agent in db.get_frame_data(frame):
                agent_id = agent.get_agent_id()
                if agent_id in ids:
                    pos = agent.get_position()
                    positions[agent_id] = (pos.get_x(), pos.get_z())
            require(set(positions) == ids, "Missing crossing agent in replay at frame {}".format(frame))
            result[frame] = positions
        return result
    finally:
        db.close()


def database_counts(database, line):
    # The host Python ships with the SQLite RTree extension used by MassMotion.
    with sqlite3.connect(database.resolve().as_uri() + "?mode=ro", uri=True) as conn:
        ends = dict(conn.execute("SELECT AgentID, DistanceTraveled FROM AgentInfo WHERE EndState=1"))
        times = dict(conn.execute("SELECT AgentID, LastFrame FROM AgentLifetimes"))
        population = dict(conn.execute("SELECT FrameNumber, PopulationCount FROM Population ORDER BY FrameNumber"))
        footprints = conn.execute(
            "SELECT AgentID, MIN(MinZ), MAX(MaxZ) FROM AgentBoxesRTree "
            "WHERE MinZ <= ? OR MaxZ >= ? GROUP BY AgentID", (-line, line)).fetchall()
    # Derive the identity, side and terminal frame from the database before reading the event CSV.
    candidates = {}
    for agent, low, high in footprints:
        agent = int(agent)
        require((low <= -line) != (high >= line), "One trajectory reached both receiving lines")
        second = int(times[agent])
        side = int(low <= -line)
        candidates[agent] = (second, side)
    require(set(candidates) == set(ends), "Database receiving-line visitors differ from successful exits")
    require(candidates and min(ends.values()) > 0, "Missing native walking to the receivers")
    return dict(candidates=list(candidates.items()), population=list(population.items()), births=len(times),
                minimum_walk_m=min(ends.values()), maximum_walk_m=max(ends.values()))


def audit_branch(task):
    database = Path(task["database"])
    line, counts = task["line_m"], task["archive_counts"]
    candidates = {agent: tuple(v) for agent, v in counts["candidates"]}
    population = dict(counts["population"])
    frames = defaultdict(set)
    for agent, (second, side) in candidates.items():
        frames[second - 2].add(agent)
        frames[second - 1].add(agent)
    positions = archived_positions(database, frames)
    with (database.parent / "crossings.csv").open(newline="", encoding="utf8") as stream:
        rows = list(csv.DictReader(stream))
    require(len(rows) == len(candidates) == len({int(row["agent_id"]) for row in rows}),
            "Unexpected crossing event count or duplicate ID")
    events = Counter()
    max_coordinate_error = 0
    for row in rows:
        agent, second, side = (int(row[key]) for key in ("agent_id", "second", "side"))
        require(candidates.get(agent) == (second, side), "Crossing identity, side or second disagrees with database")
        sign = 1 if side == 0 else -1
        # SDK frame 0 stores positions after the first one-second native step.
        # The subsequent ExitTask ends the archived lifetime at frame "second".
        require(sign * positions[second - 2][agent][1] < line <= sign * positions[second - 1][agent][1],
                "Archive has no before/after pair: {}, agent {}, frame {}, line {}, prior {}, current {}, recorded {}"
                .format(database, agent, second, line, positions[second - 2][agent], positions[second - 1][agent], row))
        error = max(abs(positions[second - 1][agent][index] - float(row[key]))
                    for index, key in enumerate(("x_m", "z_m")))
        require(math.isfinite(float(row["x_m"])) and math.isfinite(float(row["z_m"])) and error <= 1e-4,
                "Crossing coordinate disagreement {} m: {} frame {}, archived {}, event {}"
                .format(error, agent, second, positions[second-1][agent], row))
        max_coordinate_error = max(max_coordinate_error, error)
        events[second, side] += 1

    native = json.loads((database.parent / "native.json").read_text(encoding="utf8"))
    with (database.parent / "frames.csv").open(newline="", encoding="utf8") as stream:
        ledger = {int(r["second"]): r for r in csv.DictReader(stream)}
    end = task["issue"] + task["horizon"]
    require(list(population) == list(range(end)) and list(ledger) == list(range(task["issue"], end + 1)),
            "Missing database or branch ledger frame")
    require(counts["births"] == native["births"] and len(candidates) == native["receiver_line_crossings"],
            "Native birth or crossing receipt mismatch")
    completed = [0, 0]
    for second in range(end + 1):
        for side in (0, 1):
            # For a crossing recorded at step t, the live completion count increases at t+1.
            completed[side] += events[second - 1, side]
        active = counts["births"] - sum(completed)
        require(active > 5000, "Receiver replay population fell below the experiment floor")
        if second in population:
            require(population[second] == active, "Native population disagrees with crossing and exit times")
        if second in ledger:
            r = ledger[second]
            require(int(r["active"]) == active and
                    [int(r["completed_a"]), int(r["completed_b"])] == completed,
                    "Per-side completion or population ledger differs from archived positions")
    require(completed == native["completions"], "Terminal exits differ from native completion receipt")
    return dict(crossings=len(candidates), by_side=completed, minimum_population=min(population.values()),
                native_population_frames=len(population), ledger_seconds=len(ledger), max_error_m=max_coordinate_error,
                minimum_walk_m=counts["minimum_walk_m"], maximum_walk_m=counts["maximum_walk_m"])


def audit(manifest, family_dir, check_only=False):
    import tempfile
    from build_paper_b_residual_bank import publish
    from experiment_paper_b_baselines import load
    from paper_b_pilot import CONSOLE, sha
    from summarize_paper_b_bund_direction import command

    source = family_dir / (manifest + ".json")
    formal = manifest in ("search", "confirmation", "reference")
    if manifest == "reference":
        seal = sha(family_dir / "decision_seal.json")
        require(load(source)["decision_sha256"] == seal, "Reference decision seal mismatch")
    record = load(source)
    cells = record["rows"] if formal else record
    tasks = []
    expected = {}
    for row in cells:
        database, frames = Path(row["database"]), Path(row["frames"])
        require(database.parent == frames.parent and database.parent.name == row["action"]
                and database.parent.parent.name == row["world"], "Wrong files for branch")
        crossings = database.parent / "crossings.csv"
        hashes = {k: sha(f) for k, f in (("crossings", crossings), ("database", database), ("frames", frames))}
        require(all(hashes[k] == row[k + "_sha256"] for k in ("database", "frames")), "Changed reference source")
        if formal:
            require(Path(row["crossings"]) == crossings and hashes["crossings"] == row["crossings_sha256"],
                    "Unregistered or changed crossing ledger")
        cfg = load(Path(row["config_path"]))
        key = str(database)
        require(key not in expected and cfg["receiver_line_abs_z_m"] > 0, "Duplicate branch or invalid receiver")
        expected[key] = dict(event=row.get("event"), world=row["world"], action=row["action"],
                             history_seed=row["history_seed"], order_seed=row["order_seed"], sha256=hashes)
        tasks.append(dict(database=key, line_m=cfg["receiver_line_abs_z_m"],
                          archive_counts=database_counts(database, cfg["receiver_line_abs_z_m"]),
                          issue=cfg["cutoff_s"], horizon=cfg["evaluation_s"]))
    with tempfile.TemporaryDirectory() as temp:
        request = Path(temp) / "request.json"
        request.write_text(json.dumps(tasks), encoding="utf8")
        log = Path(temp) / "replay.log"
        try:
            command([CONSOLE, "--project", CONSOLE.parent / "Examples/Journey_Simple.mm",
                     "--scriptfile", Path(__file__).resolve()], log, dict(os.environ, **{REQUEST: str(request)}))
        except RuntimeError as exc:
            raise RuntimeError(log.read_text(encoding="utf8", errors="replace").replace("\x00", "")[-4000:]) from exc
        response = request.with_suffix(".response.json")
        if not response.is_file():
            raise RuntimeError(log.read_text(encoding="utf8", errors="replace").replace("\x00", "")[-4000:])
        found = load(response)
    require(set(found) == set(expected), "Incomplete native replay response")
    out = dict(manifest=manifest, manifest_sha256=sha(source), reader_sha256=sha(Path(__file__)),
               coordinate_tolerance_m=1e-4, total_crossings=sum(r["crossings"] for r in found.values()),
               branches=[dict(**expected[key], **data) for key, data in found.items()])
    if not check_only:
        publish(family_dir / ("receiver_crossings_" + manifest + ".json"), out)
    return out


if REQUEST in os.environ:
    request_path = Path(os.environ[REQUEST])
    tasks = json.loads(request_path.read_text(encoding="utf8"))
    results = {task["database"]: audit_branch(task) for task in tasks}
    request_path.with_suffix(".response.json").write_text(json.dumps(results), encoding="utf8")
elif __name__ == "__main__":
    import argparse
    from paper_b_pilot import ROOT
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("manifest", choices=("development_entrance_line_1", "development_entrance_line_2",
                                            "search", "confirmation", "reference"))
    parser.add_argument("--directory", type=Path, default=ROOT / "artifacts/paper_b_baselines/branch_regret_compromise_20261123_v1")
    parser.add_argument("--check-only", action="store_true")
    opts = parser.parse_args()
    result = audit(opts.manifest, opts.directory, opts.check_only)
    print(opts.manifest, len(result["branches"]), "native replays,", result["total_crossings"], "receiving-line crossings")
