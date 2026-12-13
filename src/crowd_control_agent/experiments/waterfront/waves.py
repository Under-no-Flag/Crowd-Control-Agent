"""Two registered, non-overlapping arrival periods on the R3b crossing network."""
from pathlib import Path

from ...provenance import read, sha
from ...simulation.waterfront import crossing

HERE = Path(__file__).resolve()
VERSION = "wt-v2041-r3c"


def verify_parent(cfg, parent_path):
    """Bind every model, decision, observation and scoring field to R3b."""
    parent = read(parent_path)
    expected = dict(parent, version=VERSION, itineraries="paired_crossing_waves",
                    parent_protocol_sha256=sha(parent_path))
    if cfg != expected:
        raise ValueError("Two-wave registration changed the R3b protocol")


def validate(preset, cfg):
    waves = preset["waves"]
    if (cfg["version"] != VERSION or preset.get("navigation") != "lower20"
            or preset["stage"] not in {"validation", "corners", "pool"}
            or not isinstance(waves, list) or len(waves) != len(preset["worlds"])):
        raise ValueError("Expected one pair of waves per R3c world")
    for pair, total in zip(waves, preset["worlds"]):
        if not isinstance(pair, list) or len(pair) != 2:
            raise ValueError("Expected two registered arrival waves")
        for period in pair:
            if (not isinstance(period, list) or len(period) != 4
                    or any(type(t) is not int for t in period)
                    or min(period[:2]) <= 0 or period[3] - period[2] < 120):
                raise ValueError("Expected positive two-way flows over at least 120 seconds")
        a, b = pair
        if a[3] > b[2] or total != [a[0] + b[0], a[1] + b[1], a[2], b[3]]:
            raise ValueError("Overlapping waves or inconsistent totals")


def roster(initial, pair):
    # Keep the complete first manifest in order. The second set is not due until
    # its registered start, including in the platform and gate replay ledgers.
    return crossing.roster(initial, pair[0]) + crossing.roster([], pair[1])
