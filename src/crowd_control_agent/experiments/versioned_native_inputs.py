"""Validate native demand revisions without importing an archived prefix operator."""

from collections import Counter
from math import isfinite
from pathlib import Path

from ..config.experiment import identifier
from ..orchestration.native_capacity import THREADS
from ..provenance import digest, read, sha
from ..simulation.urban_gate1 import ACTIVITY_NODES, OD_SCALE_FIELDS, extra_od_rate
from .urban_bank import ACTIONS, REPLICAS, ROUTES, require


def _rate(value):
    return type(value) in (int, float) and isfinite(value) and value >= 0


def read_design(root, preset):
    scene, protocol, document = (read(root / preset[k]) for k in ("scene_config", "protocol", "histories_file"))
    for key in ("model", "geometry"):
        require(sha(root / scene[key]) == scene[f"{key}_sha256"], f"Changed frozen {key}")
    require(document["version"] == protocol["version"] and protocol["schema"] == 2
            and tuple(a["id"] for a in scene["actions"]) == ACTIONS
            and scene["simulation_threads"] == THREADS, "Mismatched versioned native design")
    if "continuous_od_contract" in protocol:
        spec = protocol["continuous_od_contract"]
        stop = (protocol["issue_s"] + scene["control_assumptions"]["control_duration_s"]
                - scene["continuous_main_slope_od"]["north_approach_lag_s"]
                - scene["continuous_main_slope_od"]["withdrawal_margin_s"])
        require(protocol["issue_s"] == spec["start_s"] < spec["stop_s"] <= stop,
                "Continuous OD release violates the approach/withdrawal margin")
    splits = {"calibration": [], "validation": [], "ood": []}
    ids, seeds, families, prefixes = set(), set(), {}, set()
    for row in document["histories"]:
        ident, split, family = identifier(row["id"]), row["split"], identifier(row["family"])
        demand = row["demand"]
        fingerprint = digest(demand["preissue"])
        require(split in splits and ident not in ids and fingerprint not in prefixes
                and families.setdefault(family, split) == split,
                "Duplicate history or overlapping demand family/prefix")
        ids.add(ident)
        prefixes.add(fingerprint)
        stream = [row["history_seed"]]
        for role, size in REPLICAS.items():
            values = row[f"{role}_seeds"]
            require(len(values) == size, f"Unexpected {role} stream size for {ident}")
            stream.extend(values)
        require(all(type(n) is int and 0 < n < 2**31 for n in stream)
                and len(stream) == len(set(stream)) and seeds.isdisjoint(stream),
                f"Invalid or overlapping history seed in {ident}")
        seeds.update(stream)
        require(demand["network_variant"] == ("western_bypass_closed_at_issue" if split == "ood" else "base_v3"),
                f"Incorrect topology for {ident}")
        lateral = demand["preissue"]["route_rates_people_min"]
        require(set(lateral) == set(ROUTES) and all(map(_rate, lateral.values())), f"Invalid prefix rates in {ident}")
        if "continuous_od_contract" in protocol:
            _validate_continuous(demand, protocol, scene)
        splits[split].append(row)
    expected = {**protocol["track_a"]["expected_split_counts"], "ood": protocol["special"]["ood"]["count"]}
    require(Counter({k: len(rows) for k, rows in splits.items()}) == expected,
            "Frozen population differs from registered split counts")
    require(protocol["track_a"]["admission_rule"] == "zero_rejection_on_quality_pass"
            and protocol["track_b"]["included_in_main_denominator"] is False
            and protocol["track_b"]["formal_benchmark_allowed"] is False, "Invalid track isolation")
    return scene, protocol, splits


def _validate_continuous(demand, protocol, scene):
    spec, forecast = protocol["continuous_od_contract"], demand["future_forecast"]
    pre = demand["preissue"]
    horizon, period = forecast["horizon_s"], forecast["station_interarrival_s"]
    phase, width, pre_period = (pre[k] for k in ("station_pulse_phase_s", "station_pulse_width_s",
                                                "station_interval_s"))
    require(all(type(n) is int for n in (horizon, phase, width, pre_period, period))
            and 0 <= phase < horizon <= scene["evaluation_window"]["after_issue_s"]
            and 0 < width <= min(pre_period, period), "Invalid forecast horizon or station schedule")
    for key in ("station_pulse_people", "station_share_to_north_west"):
        start, end = forecast[key]["range"]
        low, high = protocol["feature_bounds"][key]
        require(low <= start <= forecast[key]["point"] <= end <= high, f"Invalid {key} forecast support")
    for key in ("Q1", "Q2"):
        row = forecast["south_lateral_people_min"][key]
        start, end = row["range"]
        require(all(map(_rate, (row["point"], start, end))) and start <= row["point"] <= end
                and row["point"] <= protocol["task_context_bounds"][key][1], f"Invalid {key} forecast")
    expected = spec["flows"]
    flows = forecast["extra_od_flows"]
    require(len(flows) == len(expected) and {row["route"] for row in flows} == set(expected)
            and spec["stop_s"] <= protocol["issue_s"] + forecast["horizon_s"], "Invalid continuous OD menu")
    lo, hi = spec["north_lateral_people_min"]
    require(all(lo <= demand["preissue"]["route_rates_people_min"][r] <= hi for r in ("Q5", "Q6")),
            "North lateral demand exceeds the registered band")
    total = 0
    for flow in flows:
        route = flow["route"]
        require(all(flow[k] == v for k, v in expected[route].items())
                and flow["origin"] not in ACTIVITY_NODES and flow["activity"] in scene["activities"]
                and flow["activity"] == spec["activity"] and flow["dwell_frames"] == 0
                and flow["start_s"] == spec["start_s"] and flow["stop_s"] == spec["stop_s"]
                and OD_SCALE_FIELDS <= flow.keys(), "Invalid continuous OD path or arrival window")
        rate = extra_od_rate(flow)
        require(0 < rate <= protocol["task_context_bounds"][route][1], "Invalid observable continuous OD rate")
        feature = flow["rate_scale_feature"]
        for bound in protocol["feature_bounds"][feature]:
            extra_od_rate(flow, {feature: bound})
        total += rate
    require(forecast[spec["load_feature"]]["point"] == total, "Physical load must equal the public OD forecast sum")


def prefix_binding(scene, protocol, histories, resident_method):
    """Bind a dedicated prefix release to the exact registered history recipes."""
    return {"scene_sha256": digest(scene), "protocol_sha256": digest(protocol),
            "calibration_histories_sha256": digest(histories),
            "initial_resident_method": resident_method}


def verify_control_layout(root, scene, release):
    if "continuous_main_slope_od" in scene:
        from ..simulation.urban_control_geometry import compile_layout

        path = root / "config/experiments/scenes/itaewon_gate2_layout.json"
        compiled = compile_layout(read(root / scene["geometry"]), read(path))
        # The binary model is independently sealed; mesh triangle ordering can
        # differ by Shapely version. Match all derived non-tessellation fields.
        require(release["layout_sha256"] == sha(path)
                and all(release["layout"].get(k) == v for k, v in compiled.items() if k != "extra_pieces"),
                "The versioned native control layout differs from the public macro layout")


def archive_override(args, preset):
    """Allow only relocation of the read-only controls archive for versioned runs."""
    if getattr(args, "config", None) is None:
        return preset
    require(preset.get("histories_file"), "Native archive relocation requires a versioned design")
    overlay = read(args.config)
    require(isinstance(overlay, dict) and set(overlay) == {"native_archive"}
            and isinstance(overlay["native_archive"], str) and overlay["native_archive"].strip(),
            "Only native_archive may be overridden for this versioned design")
    return {**preset, **overlay}


def check_mmdb_paths(folders):
    longest = max((len(str((Path(p) / "people.mmdb").resolve())) for p in folders), default=0)
    require(longest < 185, f"Longest planned people.mmdb path is {longest} characters; use a shorter --out (< 185)")
    return longest
