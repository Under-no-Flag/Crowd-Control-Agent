"""Audit transfer to the archived L3 holdout, then score the fixed service controls."""
import argparse
import csv
import math
import string
from pathlib import Path
from statistics import mean

from experiment_paper_b_baselines import load
from paper_b_pilot import ROOT, dump, sha


SPEC = ROOT / "config/paper_b_l3_dwell_action_cross.json"
ROLES = ("registered_regions", "queue_limits", "independent_queue_model", "within_cell_repeats")


def digest(value):
    return isinstance(value, str) and len(value) == 64 and all(c in string.hexdigits for c in value)


def positive(value):
    return type(value) in (float, int) and math.isfinite(value) and value > 0


def assess_applicability(scene_hash, issue_s, evidence):
    """A pass permits a native assessment; a safety action requires its separate final evidence.

    Each evidence record must describe the *same* L3 scene and be available at issue.
    Research floor polygons alone cannot supply registered queue boundaries/limits.
    """
    if not digest(scene_hash) or type(issue_s) is not int or issue_s < 0:
        raise ValueError("Missing L3 scene identity or decision issue time")
    reasons, records = {}, {}
    for role in ROLES:
        record = evidence.get(role)
        if not isinstance(record, dict):
            reasons[role] = "missing"
        elif record.get("scene_sha256") != scene_hash:
            reasons[role] = "different_scene"
        elif type(record.get("available_at_s")) is not int or not 0 <= record["available_at_s"] <= issue_s:
            reasons[role] = "not_available_at_issue"
        elif not digest(record.get("source_sha256")):
            reasons[role] = "unidentified_source"
        else:
            records[role] = record
    regions = records.get("registered_regions", {}).get("areas_m2")
    if "registered_regions" in records and (not isinstance(regions, dict) or not regions
            or any(not positive(v) for v in regions.values()) or not records["registered_regions"].get("approved_mapping")):
        reasons["registered_regions"] = "unverified_area_mapping"
    if "queue_limits" in records:
        limits = records["queue_limits"].get("max_people")
        if (not isinstance(regions, dict) or not isinstance(limits, dict) or set(regions) != set(limits)
                or not limits or not all(positive(x) for x in limits.values()) or not records["queue_limits"].get("basis")):
            reasons["queue_limits"] = "unmatched_region_or_basis"
    if "independent_queue_model" in records:
        model = records["independent_queue_model"]
        if (not digest(model.get("implementation_sha256")) or not digest(model.get("configuration_sha256"))
                or model.get("predicted_before_micro") is not True or not isinstance(regions, dict)
                or set(model.get("region_ids", [])) != set(regions)):
            reasons["independent_queue_model"] = "unverified_model_or_region"
    if "within_cell_repeats" in records:
        r = records["within_cell_repeats"]
        if (type(r.get("minimum_repeats")) is not int or r["minimum_repeats"] < 2 or
                r.get("paired_with_default") is not True or not digest(r.get("training_inventory_sha256"))):
            reasons["within_cell_repeats"] = "no_paired_within_cell_noise_estimate"
    return dict(decision="abstain" if reasons else "ready_for_native_validation",
                action=None, missing_or_invalid=reasons)


def sealed_file(path, seal):
    key = path.relative_to(ROOT).as_posix()
    if sha(path) != seal[key]:
        raise ValueError(f"Changed archived input {path}")


def public_decisions(config, history, archive, seal):
    prep = ROOT / history["panel"]
    seeds = [str(i) for group in history["test_seeds"].values() for i in group]
    training = {str(i) for group in history["calibration_seeds"].values() for i in group}
    assert len(seeds) == len(set(seeds)) == 6 and len(training) == 18 and not training.intersection(seeds)
    decisions = []
    for seed in seeds:
        root = prep / "native/test" / seed
        packet_path = root / "reference/two_way/observation_bundle.json"
        sealed_file(packet_path, seal)
        packet = load(packet_path)
        scene = packet["static_scene_sha256"]
        issue = packet["issue_time"]
        assert packet["global_identity_published"] is False and packet["records"]
        first = packet["state_time"] - packet["history_s"]
        cameras = set(packet["camera_ids"])
        assert len(cameras) == 23
        for row in packet["records"]:
            assert first <= row["observed_at"] <= packet["state_time"]
            assert row["observed_at"] <= row["available_at"] <= issue and row["camera_id"] in cameras
        # These are prebuilt synthetic research geometries; keep their inventory
        # separate from the signed public packet and from legal business-region areas.
        area_file = root / "geometry/research_areas.json"
        areas = load(area_file)
        assert all(positive(r["area_m2"]) for r in areas["areas"])
        decision = assess_applicability(scene, issue, packet.get("safety_evidence", {}))
        decisions.append(dict(seed=seed, issue_s=issue, scene_sha256=scene, public_sha=sha(packet_path),
                              camera_count=len(cameras), public_samples=len(packet["records"]),
                              provisional_areas=len(areas["areas"]), geometry_status=areas["status"],
                              geometry_sha256=sha(area_file), **decision))
    return dict(source="retrospective archive of held-out geometry histories", protocol_sha256=sha(SPEC),
                archive_seal=sha(archive / "seal.json"), calibration_histories=len(training),
                horizon_s=config["horizon"], service_material_person_s=config["material"], histories=decisions)


def score_archived(config, archive, predictions):
    manifest = load(archive / "verification.json")["files"]
    if sha(archive / "cells.json") != manifest["cells.json"]:
        raise ValueError("Archived evaluation cells changed")
    lookup = {(r["seed"], r["state"], r["action"]): r for r in load(archive / "cells.json")}
    by_seed = {r["seed"]: r for r in predictions["histories"]}
    assert len(lookup) == 36 and set(by_seed) == {k[0] for k in lookup}
    cells = []
    for (seed, state, action), r in lookup.items():
        prefix = by_seed[seed]
        assert r["public_sha"] == prefix["public_sha"] and r["minimum"] > 5000
        f = archive / "native" / seed / state / "reference" / action / "frames.csv"
        with f.open(newline="") as stream:
            rows = [row for row in csv.DictReader(stream)
                    if prefix["issue_s"] < int(row["second"]) <= prefix["issue_s"] + config["horizon"]]
        assert [int(row["second"]) for row in rows] == list(range(prefix["issue_s"]+1, prefix["issue_s"]+config["horizon"]+1))
        assert min(int(row["active"]) for row in rows) == r["minimum"]
        pending = [int(row["unfinished_first_trips"]) for row in rows]
        charge = 2 * config["switch_cost"] if action != "two_way" else 0
        assert sum(pending) + charge == r["net"] and pending[-1] == r["pending"]
        delta = r["net"] - lookup[seed, state, "two_way"]["net"]
        cells.append(dict(seed=seed, state=state, action=action, J=r["net"], service_delta=delta,
                          active_minimum=r["minimum"], pending_end=pending[-1]))
    alternatives = [r for r in cells if r["action"] != "two_way"]
    assert len(alternatives) == 24 and len({(r["seed"], r["state"]) for r in cells}) == 12
    signs = {}
    for r in alternatives:
        signs.setdefault((r["seed"], r["action"]), []).append(r["service_delta"])
    assert len(signs) == 12 and all(len(v) == 2 for v in signs.values())
    return dict(cells=cells, native_cells=len(cells), observed_repeats_per_history_state_action=1,
                minimum_active=min(c["active_minimum"] for c in cells),
                public_histories=len(by_seed), surviving_requests_window_end=[min(c["pending_end"] for c in cells),
                                                                            max(c["pending_end"] for c in cells)],
                direct_safety_recommendations=sum(p["action"] is not None for p in by_seed.values()),
                within_material_service_band=sum(abs(r["service_delta"]) <= config["material"] for r in alternatives),
                alternative_cells=len(alternatives), mean_alternative_service_delta=mean(r["service_delta"] for r in alternatives),
                delta_range=[min(r["service_delta"] for r in alternatives), max(r["service_delta"] for r in alternatives)],
                strict_service_sign_reversals=sum(min(v) < 0 < max(v) for v in signs.values()),
                local_safety_outcome=None, conditional_harm_rate=None,
                fallback_action="two_way", fallback_service_delta=0, fallback_safety_outcome=None)


def run(out):
    cfg = load(SPEC)
    history_file = ROOT / cfg["histories"]
    history = load(history_file)
    archive = ROOT / cfg["panel"]
    seal = {k.replace(chr(92), "/"): v for k,v in load(archive / "seal.json").items()}
    sealed_file(SPEC, seal)
    sealed_file(history_file, seal)
    out.mkdir(parents=True, exist_ok=True)
    predictions = public_decisions(cfg, history, archive, seal)
    decision_file = out / "decisions.json"
    if decision_file.exists() and load(decision_file) != predictions:
        raise FileExistsError("Use a new directory for different L3 decisions")
    if not decision_file.exists():
        dump(decision_file, predictions)
    signed = sha(decision_file)
    # Outcomes first opened here. Both this scope check and the independent
    # recalibration panel are retrospective on the current date.
    results = score_archived(cfg, archive, load(decision_file))
    if sha(decision_file) != signed:
        raise ValueError("L3 decision file changed during scoring")
    dump(out / "results.json", dict(decision_sha256=signed, code_sha256=sha(Path(__file__)),
                                    cells_sha256=sha(archive / "cells.json"), **results))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("output_dir", type=Path)
    run(parser.parse_args().output_dir)
