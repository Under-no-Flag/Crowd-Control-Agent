"""Read-only transport for time and exposure in the four archived Fuzimiao panels.

Only the standard library is needed on the archive host. Return a compressed byte
stream to the local experiment, never the native files, agent paths or observations.
"""

import hashlib
import json
import lzma
import math
from pathlib import Path


def _digest(obj):
    return hashlib.sha256(
        json.dumps(obj, ensure_ascii=False, sort_keys=True, separators=(",", ":"), allow_nan=False).encode()
    ).hexdigest()


def _checked(path, expected):
    raw = path.read_bytes()
    if hashlib.sha256(raw).hexdigest() != expected:
        raise ValueError(f"Changed archive {path.name}")
    return json.loads(raw)


def _parts(box):
    """Rows in action order u0..u5. Keep native sums until the local join."""
    out = []
    for i in range(6):
        a = f"u{i}"
        rec = box["receipts"][a]["receipt"]
        z = box["zone_metrics"][a]
        n = rec["born"]
        t = z["trip_person_s"]
        e = sum(z["excess_exposure_person_s"].values())
        pending = z["terminal_unserved"]
        j = box["scores"][a]["J"]
        total = t + e + 60 * pending
        if (
            rec["action"] != a
            or n <= 0
            or min(t, e, pending) < 0
            or not math.isclose(total, z["total_cost_person_s"], abs_tol=1e-6, rel_tol=0)
            or not math.isclose(total / n, j, abs_tol=1e-8, rel_tol=0)
        ):
            raise ValueError(
                f"Cost mismatch {a} {n} {t} {e} {pending} {total} {z['total_cost_person_s']} {j}"
            )
        out.append([n, t, e, pending])
    if len({x["receipt"]["seed"] for x in box["receipts"].values()}) != 1:
        raise ValueError("Unpaired seeds")
    return [box["receipts"]["u0"]["receipt"]["seed"], out]


def extract(bank_root, track_b, binding):
    data = {}
    for kind, index, n in (("pool", "track_a_evaluation.json", 32), ("truth", "truth_evaluation.json", 5)):
        base = Path(bank_root) / ("fzm_ta_val" if kind == "pool" else "fzm_ta_val_truth")
        files = _checked(base / index, binding[kind])["files"]
        data[kind] = {}
        for i in range(1, 25):
            hid = f"fzm1-v{i:02d}"
            group = []
            for j in range(n):
                key = f"scores/{hid}/o0/w{j}.json" if kind == "pool" else f"truth_scores/{hid}/o{j}.json"
                row = _checked(base / key, files[key])
                if row["history_id"] != hid:
                    raise ValueError("Invalid registration")
                group.append(_parts(row))
            data[kind][hid] = group
    for bank in ("fzm_p2_dev", "fzm_6r5o_vdi"):
        is_a = bank == "fzm_p2_dev"
        base = Path(bank_root) / bank if is_a else Path(track_b)
        inventory = {}
        data[bank] = {}
        for directory in [base] if is_a else [base / "fzm_6r3o", base / "fzm_6r5o_o34"]:
            for file in sorted((directory / "scores").glob("*/o*/w*.json")):
                row = json.loads(file.read_bytes())
                name = file.relative_to(base).as_posix()
                if is_a:
                    hid, order = row["history_id"], row["order_index"]
                    seal = _digest(row)
                else:
                    hid, order = file.parents[1].name.rsplit("_o", 1)
                    hid = "fzm-" + hid
                    seal = row.pop("content_sha256")
                    if _digest(row) != seal:
                        raise ValueError("Changed probe")
                inventory[name] = seal
                key = f"{int(order)}/{int(file.stem[1:])}"
                slots = data[bank].setdefault(hid, {})
                if key in slots:
                    raise ValueError("Repeated branch")
                slots[key] = _parts(row)
        if _digest(inventory) != binding[bank]:
            raise ValueError(f"Invalid score inventory for {bank}: {len(inventory)}")
    doc = dict(
        sources=binding,
        panels=data,
        fields=["born", "trip_person_s", "excess_exposure_person_s", "terminal_unserved"],
    )
    return lzma.compress(
        json.dumps(doc, sort_keys=True, separators=(",", ":"), allow_nan=False).encode(), preset=2
    )


def per_person(row, expected):
    n, t, e, pending = row
    if (
        n <= 0
        or min(t, e, pending) < 0
        or not math.isclose((t + e + 60 * pending) / n, expected, rel_tol=0, abs_tol=1e-8)
    ):
        raise ValueError("Incompatible time, exposure, or terminal cost")
    return t / n, e / n, 60 * pending / n


def price(components, alpha):
    """In travel seconds: preserves the physical scale of the original 15-second hurdle."""
    if not 0 < alpha <= 1:
        raise ValueError("Time weight out of range")
    t, e, p = components
    return t + (e + p) / alpha
