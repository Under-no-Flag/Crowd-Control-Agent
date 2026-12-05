"""Stream frozen paired trials into a non-spatial, cohort-level certification report."""
from base64 import b64decode, b64encode
from collections import Counter
from datetime import datetime, timezone
from math import isfinite
from pathlib import Path
import json
import os
import shutil
import zlib

from ..experiments.urban_bank import require
from ..experiments.urban_heldout_truth import native_path
from ..provenance import digest, freeze, read, sha, write
from . import urban_heldout_truth as native
from .single_scene_bank import REGIMES
from .urban_oracle import _classify, classify_history


def now():
    return datetime.now(timezone.utc).isoformat(timespec="seconds")


def committed(path):
    import win32crypt

    box = read(path)
    compressed = win32crypt.CryptUnprotectData(b64decode(box["sealed"]), None, None, None, 1)[1]
    row = json.loads(zlib.decompress(compressed))
    require(digest(row) == box["content_sha256"], "Changed compact native score evidence")
    return row


def seal(path, row):
    import win32crypt

    if not path.exists():
        payload = zlib.compress(json.dumps(row, ensure_ascii=False, allow_nan=False).encode("utf8"))
        sealed = win32crypt.CryptProtectData(payload, "Native certification scores", None, None, None, 1)
        write(path, {"content_sha256": digest(row), "sealed": b64encode(sealed).decode("ascii")})
    require(committed(path) == row, "Compact score did not survive native score readback")


def score_group(folder, data, case, member, order, registration):
    history, seed = case.history, case.seeds[order]
    state = case.worlds[member]["state"]
    inputs = (data.scene, data.protocol, None, data.layout, data.capacity, {history["id"]: {"state": state}},
              {"scoring": data.settings})
    facts = native._score_group(folder, inputs, history, seed, data.contract["analysis"])
    quality = {"paired_inputs": facts["paired_preissue"], "prefix_compatible": True,
               "initialization_complete": True, "accounting_valid": True, "safety_complete": True,
               "cost_complete": True, "actuation_audited": True}
    scores, receipts = {}, []
    for option in data.scene["actions"]:
        arm = option["id"]
        row = facts["actions"][arm]
        branch = native_path(folder, history["id"], seed, arm)
        quality["initialization_complete"] &= row["initial_residents_unplaced_at_issue"] == 0
        quality["accounting_valid"] &= row["max_mass_residual"] == 0
        safety, safe = row["safety"], row["space_safe"]
        expected = False if safety["worst"] is not None else True if safety["complete"] else None
        require(safe is expected, "Inconsistent native capacity finding")
        quality["safety_complete"] &= type(safe) is bool
        cost = row["J_person_s"]
        cost_ok = type(cost) in (int, float) and isfinite(cost) and cost >= 0
        quality["cost_complete"] &= cost_ok
        quality["actuation_audited"] &= type(row["physical_effect"]) is bool and bool(row["control_checks"])
        # The oracle uses only the sign of a capacity violation. A known
        # exceedance establishes that sign even when its exact maximum is unknown.
        scores[arm] = {"margin": None if safe is None else int(not safe), "J": cost, "effective": row["physical_effect"]}
        receipts.append({"binding": facts["native_sources"][arm], "launch": read(branch/"gate1_launch.json"),
                         "files": read(branch/"gate1_files.json"), "process": row["engine_process"]})
        if "resident_initialization" in data.contract:
            start = read(branch/"resident_start.json")
            require(sha(branch/"resident_start.json") == receipts[-1]["launch"]["resident_start.json"] and
                    start["roster_sha256"] == facts["roster_sha256"]
                    and start["missing_at_issue"] == row["initial_residents_unplaced_at_issue"],
                    "Independent native initialization evidence differs from the paired replay")
            quality["initialization_complete"] &= start["quality_passed"]
            receipts[-1]["resident_start"] = start
    if "resident_initialization" in data.contract:
        for key in ("plan_sha256", "first_frame_positions_sha256", "cutoff_ids_sha256"):
            require(len({item["resident_start"][key] for item in receipts}) == 1,
                    "Paired native measures initialized different residents or positions")
    return {"registration": registration, "case": case.commitment, "member": member, "order": order,
            "seed": seed, "state_sha256": digest(state), "roster_sha256": facts["roster_sha256"],
            "public_prefix_sha256": facts["public_prefix_sha256"], "audited_receipts": receipts,
            "quality": quality, "scores": scores if all(quality.values()) else None}


def summary(rows, enrolled, size, actions, hurdles):
    complete, labels, stable = Counter(), {}, Counter()
    admissible, rejected_fields = 0, Counter()
    cost_total, cost_cells = 0.0, 0
    by_order = {}
    for (ci, oi, wi), group in rows.items():
        complete[oi] += 1
        by_order.setdefault((ci, oi), {})[wi] = group["scores"]
        if group["scores"] is None:
            rejected_fields.update(k for k, passed in group["quality"].items() if not passed)
        else:
            admissible += 1
            cost_total += sum(arm["J"] for arm in group["scores"].values())
            cost_cells += len(actions)
    first_reviews, quality_rejected, unresolved = 0, 0, 0
    for ci, case in enumerate(enrolled):
        panel = by_order.get((ci, 0), {})
        if len(panel) != size:
            continue
        first_reviews += 1
        if None in panel.values():
            quality_rejected += 1
            continue
        regime = _classify(panel, actions, hurdles, case["centre"], case["verification"])["regime"]
        labels[ci] = regime
        unresolved += regime is None
    tally = Counter(labels.values())
    follow = first_reviews == len(enrolled) and all(tally[key] > 0 for key in REGIMES)
    later = sum(count for order, count in complete.items() if order)
    require(follow or later == 0, "Later certification orders preceded five-class coverage")
    unstable, rejected_reviews = 0, 0
    if follow:
        for ci, case in enumerate(enrolled):
            parts = [by_order.get((ci, oi), {}) for oi in range(5)]
            if any(len(p) != size for p in parts):
                continue
            if any(None in p.values() for p in parts):
                rejected_reviews += 1
                continue
            panel = {wi: {a: {oi: p[wi][a] for oi, p in enumerate(parts)} for a in actions} for wi in range(size)}
            result = classify_history(panel, actions, hurdles, case["centre"], case["verification"], list(range(5)))
            if result["regime_stable"] and result["regime"] == labels[ci]:
                stable[labels[ci]] += 1
            else:
                unstable += 1
    return {"first_order_candidates": len(enrolled), "first_order_branches_planned": len(enrolled)*size*len(actions),
            "first_order_branches_scored": complete[0]*len(actions), "first_order_candidates_complete": first_reviews,
            "first_order_candidates_quality_rejected": quality_rejected, "first_order_candidates_unclassified": unresolved,
            "paired_groups_scored": len(rows), "paired_groups_quality_passed": admissible,
            "groups_with_quality_issue": dict(sorted(rejected_fields.items())),
            "pooled_mean_cost_person_s": cost_total/cost_cells if cost_cells else None,
            "provisional_by_regime": {k: tally[k] for k in REGIMES}, "followup_allowed": follow,
            "followup_branches_scored": later*len(actions), "stable_after_five": {k: stable[k] for k in REGIMES},
            "unstable_after_five": unstable, "quality_rejected_after_five": rejected_reviews,
            "formal_benchmark_allowed": False}


def _index(out, registration):
    index = read(out/"scoring_index.json")
    require(index["registration"] == registration, "Score index belongs to another study")
    return index


def _path(out, ci, oi, wi):
    return out/"scores"/f"c{ci:03}"/f"o{oi}"/f"w{wi:03}.json"


def _read_rows(out, index):
    rows = {}
    cases = index["cases"]
    for p in sorted((out/"scores").glob("c*/o*/w*.json")):
        ci, oi, wi = int(p.parents[1].name[1:]), int(p.parent.name[1:]), int(p.stem[1:])
        require(0 <= ci < len(cases) and 0 <= oi < 5 and 0 <= wi < index["size"] and
                p == _path(out, ci, oi, wi), "Unexpected paired score file")
        row = committed(p)
        require(row["registration"] == index["registration"] and row["case"] == cases[ci]["commitment"]
                and row["order"] == oi and row["member"] == wi and len(row["audited_receipts"]) == 6
                and all(x["process"]["threads"] == 8 and x["process"]["exit_code"] == 0 and
                        len(x["process"]["other_console_pids_at_start"]) < 2 for x in row["audited_receipts"]),
                "Invalid score provenance or native resource receipt")
        rows[ci, oi, wi] = row
    return rows


def _facts(rows, index):
    return summary(rows, index["cases"], index["size"], index["actions"], index["hurdles"])


def _snapshot(out, rows, index):
    manifest = {f"{ci}/{oi}/{wi}": digest(row) for (ci, oi, wi), row in rows.items()}
    return {"registration": index["registration"], "index_sha256": digest(index), "score_digests": manifest,
            "summary": _facts(rows, index)}


def report(out, reference=None):
    registration = sha(out/"release.json")
    index = _index(out, registration)
    if reference is None:
        status = read(out/"progress.json")
        require(status["registration"] == registration, "Progress belongs to another registration")
        return status
    envelope = read(reference)
    require(reference.resolve() == (out/"snapshots"/(digest(envelope)+".json")).resolve()
            and envelope["registration"] == registration and envelope["index_sha256"] == digest(index),
            "Use this cohort's sealed nonspatial scoring snapshot")
    rows = _read_rows(out, index)
    chosen = {tuple(map(int, k.split("/"))): v for k, v in envelope["score_digests"].items()}
    require(all(k in rows and digest(rows[k]) == v for k, v in chosen.items()), "Missing or changed native score receipt")
    require(_snapshot(out, {k: rows[k] for k in chosen}, index) == envelope, "Score summary differs on replay")
    return {"verified": True, **envelope["summary"]}


def run(root, out, data, workers, first_group_only=False):
    from ..experiments.frozen_native_panel import collect_group

    registration = sha(out/"release.json")
    actions = [a["id"] for a in data.scene["actions"]]
    index = {"registration": registration, "size": data.contract["pool_size"], "actions": actions,
             "hurdles": {a["id"]: a["activation_hurdle"] for a in data.scene["actions"]},
             "cases": [{"commitment": c.commitment, "centre": c.centre, "verification": c.verification} for c in data.cases]}
    freeze(out/"scoring_index.json", index)
    rows = _read_rows(out, index)
    facts = _facts(rows, index)
    scratch = (out/"temporary_native").resolve()
    latest = None

    def publish(phase, in_flight_seals=0):
        write(out/"progress.json", {"registration": registration, "pid": os.getpid(), "updated_at": now(),
              "phase": phase, "threads_per_simulation": data.contract["native_threads"], "worker_limit": workers,
              "current_group_native_receipts": in_flight_seals, "last_snapshot": latest, **facts})

    def snapshot():
        nonlocal latest
        packet = _snapshot(out, rows, index)
        path = out/"snapshots"/(digest(packet)+".json")
        freeze(path, packet)
        latest = path.relative_to(out).as_posix()

    def unit(ci, oi, wi):
        nonlocal facts
        case = data.cases[ci]
        key = ci, oi, wi
        pilot = key == (0, 0, 0)
        folder = out/"pilot" if pilot else scratch/f"c{ci:03}-o{oi}-w{wi:03}"
        owner = {"registration": registration, "case": ci, "order": oi, "member": wi}
        marker = folder/"score_work_owner.json"
        require(not folder.exists() or marker.is_file() and read(marker) == owner, "Unowned native working directory")
        if key not in rows:
            freeze(marker, owner)
            publish("native_collection")
            collect_group(root, folder, data, case, wi, oi, workers, lambda n: publish("native_collection", n))
            publish("paired_scoring", len(actions))
            scored = score_group(folder, data, case, wi, oi, registration)
            seal(_path(out, ci, oi, wi), scored)
            rows[key] = scored
            facts = _facts(rows, index)
            # Preserve a first verified snapshot, then one per complete candidate.
            if len(rows) == 1 or wi == index["size"]-1 or first_group_only:
                snapshot()
            publish("paired_score_sealed")
        if not pilot and marker.exists():
            target = folder.resolve()
            require(target.parent == scratch and scratch.parent == out.resolve() and not folder.is_symlink()
                    and not folder.is_junction() and read(marker) == owner and
                    committed(_path(out, ci, oi, wi)) == rows[key], "Temporary native evidence is not safe to retire")
            # Retain interrupted attempts for diagnosis. Pre-existing archives are never work directories.
            if not any(target.rglob("interrupted_*")):
                shutil.rmtree(target)

    snapshot()
    publish("starting")
    try:
        for oi in range(5):
            if oi and not facts["followup_allowed"]:
                break
            for ci in range(len(data.cases)):
                for wi in range(index["size"]):
                    unit(ci, oi, wi)
                    if first_group_only:
                        publish("partial_complete")
                        return facts
        snapshot()
        publish("certification_review_complete")
        return facts
    except BaseException:
        snapshot()
        publish("interrupted")
        raise
