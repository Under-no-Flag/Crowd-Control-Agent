import csv
import json
import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
import audit_paper_b_receiver_crossings as reader


@pytest.mark.parametrize("changed, expected", [
    (None, None), ("second", "identity, side or second"),
    ("x_m", "coordinate disagreement"), ("late_archive", "before/after"),
    ("early_exit", "completion or population"),
])
def test_crossing_and_subsequent_exit_use_distinct_native_clocks(tmp_path, monkeypatch, changed, expected):
    agent, line = 170, 58
    coordinates = {1: {agent: (1, 57.5)}, 2: {agent: (1, 58.3)}}
    if changed == "late_archive":
        coordinates[2][agent] = (1, 57.9)
    def lookup(path, frames):
        assert frames == {1: {agent}, 2: {agent}}
        return coordinates
    monkeypatch.setattr(reader, "archived_positions", lookup)
    row = dict(second=3, agent_id=agent, side=0, x_m=1, z_m=58.3)
    if changed in row:
        row[changed] += 1
    with (tmp_path / "crossings.csv").open("w", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=list(row))
        writer.writeheader()
        writer.writerow(row)
    (tmp_path / "native.json").write_text(json.dumps(dict(births=6600, receiver_line_crossings=1, completions=[1, 0])))
    with (tmp_path / "frames.csv").open("w", newline="") as f:
        writer = csv.writer(f)
        writer.writerow(["second", "active", "completed_a", "completed_b"])
        for t in (3, 4, 5):
            exits = int(t >= (3 if changed == "early_exit" else 4))
            writer.writerow([t, 6600 - exits, exits, 0])
    counts = dict(candidates=[[agent, (3, 0)]], population=[(t, 6600-int(t >= 4)) for t in range(5)],
                  births=6600, minimum_walk_m=2.5, maximum_walk_m=2.5)
    task = dict(database=str(tmp_path / "result.mmdb"), line_m=line, issue=3, horizon=2, archive_counts=counts)
    if expected:
        with pytest.raises(ValueError, match=expected):
            reader.audit_branch(task)
    else:
        result = reader.audit_branch(task)
        assert (result["crossings"], result["by_side"], result["max_error_m"]) == (1, [1, 0], 0)
