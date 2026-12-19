"""Read-only projection of sealed development banks. No engine or solver imports."""

import gzip
import hashlib
import json
from pathlib import Path


def checked_file(path, expected):
    buf = path.read_bytes()
    if hashlib.sha256(buf).hexdigest() != expected:
        raise ValueError(f"Changed archive file: {path}")
    return json.loads(buf)


def project_order(doc, menu, actions, hid):
    if doc["history_id"] != hid or set(doc["scores"]) != actions:
        raise ValueError(f"Wrong history or action menu: {hid}")
    if doc["simulation_threads"] != 1 or doc["platform"] != "linux":
        raise ValueError(f"Unexpected simulation settings: {hid}")
    out = {}
    for a, score in doc["scores"].items():
        rows = doc["facility_summaries"][a]
        found = set()
        missing, events = [], []
        for row in rows:
            key = row["facility"] + "/" + row["metric"]
            if key not in menu or key in found:
                raise ValueError(f"Unexpected monitor {hid}/{a}/{key}")
            found.add(key)
            if not row["grid_complete"]:
                missing.append(key)
            if row["exceedance"]:
                if row["first_exceed_s"] is None or row["max_continuous_s"] <= 0:
                    raise ValueError(f"Missing timing evidence {hid}/{a}/{key}")
                events.append(
                    [
                        key,
                        row["value"],
                        row["threshold"],
                        row.get("below", row["metric"] == "low_speed_m_s"),
                        row["max_continuous_s"],
                        row["cumulative_s"],
                    ]
                )
        if bool(events) != (score["margin"] > 0):
            raise ValueError(f"Event/score mismatch {hid}/{a}")
        out[a] = [
            score["J"],
            score["effective"],
            events,
            sorted(set(missing) | (menu - found)),
        ]
    return {"seed": doc["seed"], "actions": out}


def project(root, panels):
    """Validate index and file SHA-256 before discarding trajectories and receipts."""
    data = {}
    for scene, cfg in panels.items():
        if scene not in ("itw", "fzm"):
            raise ValueError("Only the two retrospective banks may be opened")
        bank, truth = (
            Path(root) / (scene + "_ta_val" + suffix) for suffix in ("", "_truth")
        )
        a = checked_file(bank / "track_a_evaluation.json", cfg["pool"])
        b = checked_file(truth / "truth_evaluation.json", cfg["truth"])
        if (
            a["seed_stream"] != "label_certification"
            or b["streams_used"] != "final_evaluation"
            or a["pool_size"] != 32
            or a["orders"] != 3
            or any(
                a[key] != b[key]
                for key in ("histories_sha256", "scene_sha256", "protocol_sha256")
            )
        ):
            raise ValueError("Unexpected archive binding")
        histories = {}
        for hid, record in a["results"].items():
            lab = record.get("classification")
            if not lab:
                continue
            info = b["results"][hid]
            menu = {"/".join(k) for k in info["expected_facilities"]}
            actions = {"u0", *cfg["hurdles"]}
            worlds, orders = [], []
            for wi in range(32):
                rel = f"scores/{hid}/o0/w{wi}.json"
                row = checked_file(bank / rel, a["files"][rel])
                if (
                    row["order_index"] != 0
                    or row["world_index"] != wi
                    or row["split"] != "validation"
                ):
                    raise ValueError(f"Wrong panel key {rel}")
                worlds.append(
                    {**project_order(row, menu, actions, hid), "features": row["state"]}
                )
            for oi in range(5):
                rel = f"truth_scores/{hid}/o{oi}.json"
                row = checked_file(truth / rel, b["files"][rel])
                if row["truth_state_sha256"] != info["truth_state_sha256"]:
                    raise ValueError(f"Wrong hidden state {rel}")
                orders.append(project_order(row, menu, actions, hid))
            histories[hid] = dict(
                worlds=worlds,
                truth=orders,
                coverage=lab["coverage_profile"],
                reversals=lab.get("reversals", []),
                menu=sorted(menu),
                facts=info["facts_summary"],
                stratum=record["source_stratum"],
            )
        data[scene] = dict(
            pool=cfg["pool"],
            truth=cfg["truth"],
            histories=histories,
            rejected=sorted(set(a["results"]) - set(histories)),
        )
    payload = json.dumps(
        data, allow_nan=False, sort_keys=True, separators=(",", ":")
    ).encode()
    return gzip.compress(payload, compresslevel=6, mtime=0)
