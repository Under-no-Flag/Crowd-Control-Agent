"""Geometry, public camera counts and visitor inputs for the scenic gorge experiment."""
from dataclasses import dataclass
import random


# Width and longitudinal edges of the five fixed monitoring cells on the timber bridge.
BRIDGE_WIDTH = 2.0
CELL_EDGES = (-12.5, -7.5, -2.5, 2.5, 7.5, 12.5)
PHOTO_POINTS = [(x, z) for z in (-2.0, 1.5, 5.0, 8.5) for x in (22.5, 26.5, 30.5)]
FLOORS = ("EntryPlaza", "WestLanding", "FallsDeck", "RidgeTrail")
LINKS = ("EntryGate", "TimberBridge", "RidgeUp", "RidgeDown")
CONTROLS = ("two_way", "loop", "meter", "loop_meter")


@dataclass(frozen=True)
class Visitor:
    at: int
    initial: bool
    x: float
    z: float
    photo: int
    dwell: int


def validate(cfg):
    if set(cfg) != set("scene cutoff_s duration_s fps initial_viewers warm_arrivals post_arrivals convoy_starts_s_after_cutoff convoy_duration_s arrival_patterns dwell_s seeds controls meter evaluation capture cameras".split()):
        raise ValueError("Unexpected gorge experiment inputs")
    if (cfg["fps"] != 5 or cfg["controls"] != list(CONTROLS) or cfg["arrival_patterns"] != ["even","convoy"]
            or not 0 < cfg["warm_arrivals"] <= cfg["cutoff_s"] < cfg["duration_s"]):
        raise ValueError("Invalid experiment clock, demand or controls")
    bins = len(cfg["convoy_starts_s_after_cutoff"]) * cfg["convoy_duration_s"]
    if not bins or cfg["post_arrivals"] % bins:
        raise ValueError("Convoy visitor count must be integral at every second")
    starts = cfg["convoy_starts_s_after_cutoff"]
    if not starts or starts[0] < 0 or any(b-a < cfg["convoy_duration_s"] for a,b in zip(starts,starts[1:])):
        raise ValueError("Invalid convoy spacing")
    if not 0 < cfg["initial_viewers"] <= 60 or len(cfg["seeds"]) != len(set(cfg["seeds"])):
        raise ValueError("Invalid initial deck occupancy or duplicate seeds")
    for lo,hi in cfg["dwell_s"].values():
        if not 0 < lo <= hi:
            raise ValueError("Invalid dwell duration")
    m = cfg["meter"]
    if (not 0 < m["reopen_bridge_cell"] < m["close_bridge_cell"]
            or not 0 < m["reopen_mouth_cell"] < m["close_mouth_cell"]
            or min(m["sample_period_s"],m["report_lag_s"]) < 1):
        raise ValueError("Meter needs positive delays and separate open and close thresholds")


def visitors(cfg, arrival, dwell, seed):
    """Use separate streams so changing dwell or batching preserves the other visitor traits."""
    if arrival not in cfg["arrival_patterns"] or dwell not in cfg["dwell_s"]:
        raise ValueError("Unregistered demand pattern")
    space = random.Random(seed)
    stay = random.Random(seed+100000)
    lo,hi = cfg["dwell_s"][dwell]
    cut = cfg["cutoff_s"]
    rows = []
    for i in range(cfg["initial_viewers"]):
        x = 20.5+(i%10)*1.24
        z = -2.75+(i//10)*2.15
        rows.append(Visitor(0,True,x,z,0,stay.randint(lo,hi)))
    times = list(range(cut-cfg["warm_arrivals"],cut))
    if arrival == "even":
        times.extend(range(cut,cut+cfg["post_arrivals"]))
    else:
        length = cfg["convoy_duration_s"]
        per_second = cfg["post_arrivals"]//(length*len(cfg["convoy_starts_s_after_cutoff"]))
        for start in cfg["convoy_starts_s_after_cutoff"]:
            times.extend(cut+start+t for t in range(length) for _ in range(per_second))
    for t in times:
        rows.append(Visitor(t,False,space.uniform(-51,-46),space.uniform(-6,6),
                            space.randrange(len(PHOTO_POINTS)),stay.randint(lo,hi)))
    return rows


def bridge_cell(x, z):
    if abs(z) > BRIDGE_WIDTH/2 or not CELL_EDGES[0] <= x < CELL_EDGES[-1]:
        return None
    return int((x-CELL_EDGES[0])//5)


def camera_counts(positions):
    """Count physical polygons visible to fixed cameras; no goals, dwell times or visitor IDs."""
    cells = [0]*5
    west = east = plaza = 0
    for x,y,z in positions:
        if not 3.5 <= y <= 4.6:
            continue
        i = bridge_cell(x,z)
        if i is not None:
            cells[i] += 1
        if -2 <= z < 2:
            west += int(-25 <= x < -20)
            east += int(17 <= x < 22)
            plaza += int(-40.5 <= x < -35.5)
    return cells,west,east,plaza


def meter_state(closed, bridge_peak, west, east, rules):
    if closed:
        return not (bridge_peak <= rules["reopen_bridge_cell"] and max(west,east) <= rules["reopen_mouth_cell"])
    return bridge_peak >= rules["close_bridge_cell"] or max(west,east) >= rules["close_mouth_cell"]
