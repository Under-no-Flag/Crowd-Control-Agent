"""Allocate already present visitors to booked trips and the camera-blind cohort."""
import hashlib
import json
import random


def order_at_cutoff(remaining, visitors, cfg, world, out):
    spec = json.loads((out.parent.parent/"cohort.json").read_text(encoding="utf8"))
    rng = random.Random(cfg["postcutoff_order_seed"])
    rng.shuffle(remaining)
    duration = cfg["internal_request_window_s"]
    booked = spec["booked"]
    size = spec["hidden_rate"] * duration
    candidates = [i for i in remaining if abs(visitors[i].get_position().get_x()) > spec["camera_half_width_m"]]
    if len(candidates) < size:
        raise ValueError("Too few unrequested visitors in the unobserved wings")
    group = candidates[:size]
    group_set = set(group)
    ordinary = [i for i in remaining if i not in group_set]
    side = spec["destination"][world]
    slots = spec["hidden_rate"]
    ordered = []
    cursor = 0
    for t in range(duration):
        for j, n in enumerate(booked):
            ordered.extend(ordinary[cursor:cursor+n])
            cursor += n
            if j == side:
                ordered.extend(group[t*slots:(t+1)*slots])
    if cursor != duration*sum(booked):
        raise ValueError("Booked visitor count mismatch")
    ordered.extend(ordinary[cursor:])
    if len(ordered) != len(remaining) or set(remaining) != set(ordered):
        raise ValueError("A visitor was duplicated or lost during destination allocation")
    remaining[:] = ordered
    def ids(indices):
        return [visitors[i].get_id() for i in indices]
    blob = json.dumps(ids(ordinary[:cursor]),separators=(",",":")).encode()
    records = [[visitors[i].get_id(), visitors[i].get_position().get_x(), visitors[i].get_position().get_z()] for i in group]
    (out/"cohort_ids.json").write_text(json.dumps(dict(agents=records, destination=side, booked=booked,
        selection_second=cfg["cutoff_s"], booked_source_sha256=hashlib.sha256(blob).hexdigest())), encoding="utf8")
