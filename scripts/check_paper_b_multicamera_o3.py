"""Re-evaluate frozen L3 O3 observation gates and the shared-history directional counts."""
import argparse
import csv
from collections import Counter
from pathlib import Path

from experiment_paper_b_baselines import digest, load
from experiment_paper_b_bund_o3_transfer import summarize
from package_paper_b_scene_bank import add_track
from paper_b_multicamera_match import CameraCell, match_cameras
from paper_b_pilot import ROOT, dump


LAYER = ROOT / "artifacts/paper_b_scene_bank/v1/L3"
CONFIG = ROOT / "config/paper_b_l3_o3_recalibration.json"
DEFAULT = ROOT / "artifacts/paper_b_baselines/residual_o3_20261123_v1/results.json"
FEATURES = [("mean_visible","people"), ("mean_horizontal_speed","m/s")]
COUNTS = [("visible_people","n","people"), ("negative_to_positive","pos","crossings/1s"),
          ("positive_to_negative","neg","crossings/1s")]


def check(ok, message):
    if not ok:
        raise ValueError(message)


def compact(result):
    common = result["comparisons"]
    return {k:v for k,v in result.items() if k != "comparisons"} | dict(
        common_cameras=sorted({r["camera"] for r in common}),
        common_by_metric=dict(Counter(r["metric"] for r in common)),
        outside=sum(not r["within"] for r in common))


def checked_packet(path, fingerprint):
    check(digest(path) == fingerprint, f"Changed O3 packet: {path}")
    data = load(path)
    check(len(set(data["camera_ids"])) == len(data["camera_ids"]) == 23 and
          data["sample_hz"] == 1 and not data["global_identity_published"], "Unexpected camera protocol")
    first = data["state_time"] - data["history_s"]
    # Archived packets are already cut at issue. Reject an invalid signed input rather
    # than interpreting a partially released camera frame as an observed empty frame.
    for r in data["records"]:
        check(first <= r["observed_at"] <= data["state_time"] and
              r["observed_at"] <= r["available_at"] <= data["issue_time"], "Noncausal O3 record")
    return data


def terminal_cells(packet, protocol, work):
    width, blocks = protocol["block_s"], protocol["blocks"]
    check(packet["history_s"] >= width*blocks-1 and packet["state_time"] == packet["issue_time"],
          "Insufficient predecision history")
    table = summarize(packet, width, blocks)
    cells, widths = [], {}
    for camera, measurements in table.items():
        for j,(metric,unit) in enumerate(FEATURES):
            values = [r[j] for r in measurements]
            known = all(v is not None for v in values) if work else values[-1] is not None
            if work:
                # Legacy calibration treats partial availability across its three
                # source windows as a mismatch. Both templates have stable masks.
                check(known or all(v is None for v in values), "Unstable registered work mask")
            cell = CameraCell(camera, 1-width, 0, metric, unit, 0, known, values[-1] if known else None)
            cells.append(cell)
            if work and known:
                widths[cell.key] = max(protocol["minimum_width"][j],
                                       *(abs(a-b) for a,b in zip(values,values[1:])))
    return cells, widths


def leave_out():
    spec = load(CONFIG)
    archive = ROOT / spec["panel"]
    seal = load(archive / "calibration_seal.json")
    check(all(digest(archive/p) == h for p,h in seal.items()), "Calibration seal changed")
    registration = load(archive/"registration.json")
    input_hashes = {Path(k):h for k,h in registration["hashes"].items()}
    check(spec == registration["spec"] and digest(CONFIG) == input_hashes[CONFIG.relative_to(ROOT)],
          "O3 registration changed")
    parent_path = Path(spec["parent"])
    check(digest(ROOT/parent_path) == input_hashes[parent_path], "Parent registration changed")
    parent = load(ROOT/parent_path)
    gate_path = Path(parent["observation_gate"])
    check(digest(ROOT/gate_path) == input_hashes[gate_path], "Feature widths changed")
    protocol = load(ROOT/gate_path)
    templates = {}
    for family in spec["work_histories"]:
        path = Path(parent["work_initial"])/family/"reference/two_way/observation_bundle.json"
        templates[family] = terminal_cells(checked_packet(ROOT/path,input_hashes[path]), protocol, True)
    calibration = load(archive/"calibration_scores.json")
    thresholds = load(archive/"thresholds.json")
    train_ids = {seed for group in spec["calibration_seeds"].values() for seed in group}
    test_ids = {seed for group in spec["test_seeds"].values() for seed in group}
    check(len(train_ids) == 18 and len(test_ids) == 6 and train_ids.isdisjoint(test_ids), "Date/seed split changed")
    for family, threshold in thresholds.items():
        samples = [r["checks"][family] for r in calibration if r["family"] == family]
        check(len(samples) == 9 and all(r["observed"] and not r["mask_mismatch"] for r in samples) and
              max(r["largest_scaled_error"] for r in samples) == threshold, "Invalid frozen ninth rank")
    projection = load(archive/"native/test_projection/visibility/report.json")
    hashes = {Path(r["path"]):r["observation_sha256"] for r in projection["branches"]}
    decisions = []
    for family, seeds in spec["test_seeds"].items():
        for seed in seeds:
            folder = archive/"native/test"/str(seed)/"reference/two_way"
            packet = checked_packet(folder/"observation_bundle.json", hashes[folder])
            data,_ = terminal_cells(packet, protocol, False)
            decisions.append(dict(seed=seed, family=family, observation_sha256=hashes[folder],
                                  records=len(packet["records"]), calibrated={}, registered_unit_width={}))
            for work,(template,widths) in templates.items():
                for field,threshold in (("calibrated", thresholds[work]), ("registered_unit_width", 1.0)):
                    result = match_cameras(template, data, issue_s=0, widths=widths, threshold=threshold)
                    decisions[-1][field][work] = compact(result)
    coverage = {}
    for variant in ("calibrated","registered_unit_width"):
        known = [r for r in decisions if r["family"] in templates]
        outside = [r for r in decisions if r["family"] not in templates]
        coverage[variant] = dict(known_retained=sum(r[variant][r["family"]]["accepted"] for r in known),
                                 known_total=len(known),
                                 other_family_admitted_for_known=sum(any(v["accepted"] for w,v in r[variant].items()
                                 if w != r["family"]) for r in known),
                                 outside_accepted=sum(any(v["accepted"] for v in r[variant].values()) for r in outside),
                                 outside_total=len(outside))
    return dict(calibration_seal_sha256=digest(archive/"calibration_seal.json"), output_thresholds=thresholds,
                calibration_seeds=sorted(train_ids), window_s=protocol["block_s"], work_blocks=protocol["blocks"],
                registered_floor=protocol["minimum_width"], metrics=FEATURES, camera_count=23,
                mask="Registered terminal-block gate uses NA when that camera supplied no track samples.",
                held_out=decisions, coverage=coverage)


def exact_directional_replay():
    bank = LAYER.parent
    hashes = load(bank/"manifest.json")["sha256"]
    public = LAYER/"public"
    def sealed(path):
        expected = hashes[path.relative_to(bank).as_posix()]
        check(digest(path) == expected, f"Changed L3 history: {path}")
        return expected
    sealed(public/"contract.json")
    sealed(public/"O1_counts.csv")
    contract = load(public/"contract.json")
    first, issue = contract["start_s"], contract["issue_s"]
    sensors = set(contract["active_synthetic_sensors"])
    axes = {c["name"]:c["target"][0] for c in load(ROOT/"config/bund_reference.json")["cameras"]}
    check(set(axes) == sensors and len(sensors) == 23, "Camera coverage changed")
    with (public/"O1_counts.csv").open(newline="") as stream:
        o1 = list(csv.DictReader(stream))
    grid = {(c,t) for c in sensors for t in range(first,issue+1)}
    check({(r["sensor"],int(r["observed_at_s"])) for r in o1} == grid and len(o1)==len(grid),
          "A signed synthetic camera frame is missing")
    observed = [CameraCell(r["sensor"],int(r["observed_at_s"]),int(r["observed_at_s"]),metric,unit,
                           int(r["available_at_s"]),True,int(r[metric]))
                for r in o1 for metric,_,unit in COUNTS]
    widths = {c.key:0 for c in observed}
    packets = [public/"O3_bundle.json"] + sorted(LAYER.glob("future_*/two_way/observation_bundle.json"))
    check(len(packets) == 3, "Expected two native branches and their common public O3 packet")
    sources = []
    for path in packets:
        fingerprint = sealed(path)
        packet = checked_packet(path, fingerprint)
        check(set(packet["camera_ids"]) == sensors and packet["state_time"] == issue and
              packet["history_s"] == issue-first and packet["issue_time"] == issue, "Clock or camera identity changed")
        counts, previous = Counter(), {}
        for r in packet["records"]:
            t, cam = r["observed_at"], r["camera_id"]
            check((cam,t) in grid, "Unknown camera frame")
            add_track(counts, previous, t, cam, r["track_id"], r["position_m"][0]-axes[cam])
        # Zero is explicit for a valid, fully observed synthetic image in this contract.
        candidate = [CameraCell(cam,t,t,metric,unit,t,True,counts[t,cam,kind])
                     for cam,t in grid for metric,kind,unit in COUNTS]
        result = match_cameras(candidate, observed, issue_s=issue, widths=widths, threshold=0)
        check(result["accepted"] and result["common"] == len(grid)*len(COUNTS), "Directional archive mismatch")
        sources.append(dict(source=path.relative_to(LAYER).as_posix(),sha256=fingerprint,
                            tracks=len(packet["records"]), **compact(result)))
    return dict(histories=1, cameras=23, camera_frames=len(grid), time_range_s=[first,issue],
                metrics=[(m,u) for m,_,u in COUNTS], sources=sources,
                cameras_with_visible_tracks=len({r["sensor"] for r in o1 if int(r["visible_people"]) > 0}),
                observed_crossings={m:sum(int(r[m]) for r in o1) for m,_,_ in COUNTS[1:]},
                definition="Per camera, signed crossings use consecutive local track positions across its registered x axis. Counts include overlapping camera views and cannot be added as unique pedestrians.")


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--output",type=Path,default=DEFAULT)
    args = p.parse_args()
    results = dict(held_out=leave_out(), directional_shared_history=exact_directional_replay(),
                   evidence="Public predecision O3 observations only. These synthetic visibility tests do not score field safety, intervention effects or physical feasibility.")
    dump(args.output,results)
    print(results["held_out"]["coverage"])
