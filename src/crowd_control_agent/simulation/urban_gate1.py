"""Register and replay native OD-based urban route development trials."""

from collections import Counter
from itertools import accumulate
from math import isfinite
from numbers import Real
from pathlib import Path
import random
import sys

from ..provenance import digest, exclusive, freeze, read, sha
from .massmotion import run_native_job
from .urban_geometry import compile_scene


FPS = 5
PRODUCTS = ("people.mmdb", "ledger.csv", "events.csv", "trajectories.csv.gz", "observations.json")
ENVIRONMENT_KEY = "CROWD_CONTROL_URBAN_GATE1"
ACTIVITY_NODES = {"north_west_food_street": "N_WEST_HOLD", "north_east_food_street": "N_EAST_ALLEY"}
OD_SCALE_FIELDS = frozenset({"rate_scale_feature", "rate_scale_reference", "rate_scale_strength"})


def _finite_real(value):
    return isinstance(value, Real) and not isinstance(value, bool) and isfinite(value)


def extra_od_rate(item, future=None):
    """Resolve the shared native/macro rate; public forecasts are unmodulated."""
    rate = item["rate_people_min"]
    if not _finite_real(rate) or rate < 0:
        raise ValueError(f"Invalid rate_people_min in extra_od_flows: {rate}")
    if not OD_SCALE_FIELDS.intersection(item):
        return rate
    if not OD_SCALE_FIELDS <= item.keys():
        raise ValueError("Extra OD scaling requires feature, reference and strength together")
    feature, ref, strength = (item[k] for k in (
        "rate_scale_feature", "rate_scale_reference", "rate_scale_strength"))
    if (not isinstance(feature, str) or not feature.strip()
            or not _finite_real(ref) or ref <= 0 or not _finite_real(strength) or strength < 0):
        raise ValueError("Invalid extra OD rate scaling")
    if future is None:
        return rate
    value = future.get(feature)
    if not _finite_real(value) or value < 0:
        raise ValueError(f"Missing or invalid extra OD scaling feature: {feature}")
    scaled = rate * (1.0 + strength * (value - ref) / ref)
    if not isfinite(scaled):
        raise ValueError(f"Nonfinite scaled extra OD rate: {feature}")
    return max(0.0, scaled)


def extra_od_window(item, issue, end):
    start = int(issue if item.get("start_s") is None else item["start_s"])
    stop = int(end if item.get("stop_s") is None else item["stop_s"])
    if not 0 <= start <= stop <= end:
        raise ValueError(f"Invalid [start_s, stop_s] in extra_od_flows: [{start}, {stop}]")
    return start, stop


def build_roster(scene, protocol, history, future=None, *, issue_anchored_resident_dwell=False):
    """Freeze arrival schedules, activity durations and destinations before any control is run."""
    issue = protocol["issue_s"]
    demand = history["demand"]
    prior, forecast = demand["preissue"], demand["future_forecast"]
    rates = prior["route_rates_people_min"]
    routes = {row["id"]: row for row in scene["routes"]}
    seed = history["history_seed"]
    prefix_rng = random.Random(seed)
    future_rng = random.Random(seed + 1)
    residents_rng = random.Random(seed + 2)
    plans = []

    def add(route_id, when, rng, initial=False, remaining=0):
        route = routes[route_id]
        activity, dwell = None, remaining
        if not initial and route.get("activity"):
            plan = scene["activities"][route["activity"]]
            pauses = rng.random() < plan["voluntary_pause_probability"]
            if route["arrival"] == "station_pulse" or pauses:
                activity = route["activity"]
            if pauses:
                dwell = rng.randint(*plan["complete_dwell_s"])
        destination = route["destination"]
        if route.get("alternate_destination") and rng.random() < .25:
            destination = route["alternate_destination"]
        plans.append(dict(route=route_id, arrival_frame=int(when*FPS), origin=route["origin"],
                          destination=destination, activity=activity, initial=initial, dwell_frames=dwell*FPS))

    stock = (future["north_blind_stock_people"] if future else
             round(.65*(rates["Q4a"]+rates["Q4b"])))
    share = rates["Q4a"] / max(1, rates["Q4a"]+rates["Q4b"])
    center = future["north_residual_dwell_s"] if future else max(15, prior["station_pulse_phase_s"]-18)
    for i in range(round(stock)):
        release = residents_rng.randint(max(1, round(.55*center)), max(1, round(1.45*center)))
        if issue_anchored_resident_dwell:
            release += issue
        add("Q4a" if i < round(stock*share) else "Q4b", 0, residents_rng, initial=True, remaining=release)

    def spread(route_id, start, stop, rate_at, rng):
        # Systematic sampling of the cumulative demand curve gives deterministic, unrounded rates.
        phase = rng.random()
        cumulative = list(accumulate((rate_at(s)/60 for s in range(start, stop)), initial=phase))
        for second, (left, right) in enumerate(zip(cumulative, cumulative[1:]), start):
            for n in range(int(right)-int(left)):
                add(route_id, second+(n+1)/(int(right)-int(left)+1), rng)

    prefix_pulse_phase = prior["station_pulse_phase_s"]
    prefix_period, width = prior["station_interval_s"], prior["station_pulse_width_s"]
    for route_id in ("Q1", "Q2", "Q3a", "Q3b", "Q5", "Q6"):
        def rate_at(second):
            if route_id in ("Q3a", "Q3b"):
                return (rates[route_id]*prefix_period/width
                        if (second-prefix_pulse_phase)%prefix_period < width else 0)
            peak = prior["south_short_peak_interval_s"]
            multiplier = (prior["south_short_peak_multiplier"] if route_id in ("Q1", "Q2") and peak
                          and peak[0] <= second < peak[1] else 1)
            return rates[route_id]*multiplier

        spread(route_id, 1, issue, rate_at, prefix_rng)

    for route_id in ("Q1", "Q2", "Q5", "Q6"):
        rate = (forecast["south_lateral_people_min"][route_id]["point"]
                if route_id in ("Q1", "Q2") else rates[route_id])
        if future and route_id in ("Q1", "Q2"):
            rate *= future["south_horizontal_rate_multiplier"]
        spread(route_id, issue, issue+forecast["horizon_s"], lambda _: rate, future_rng)

    pulse = round(future["station_pulse_people"] if future else forecast["station_pulse_people"]["point"])
    west = (future["station_share_to_north_west"] if future else forecast["station_share_to_north_west"]["point"])
    for start in range(issue+prefix_pulse_phase, issue+forecast["horizon_s"], forecast["station_interarrival_s"]):
        people = ["Q3a"]*round(pulse*west)+["Q3b"]*(pulse-round(pulse*west))
        future_rng.shuffle(people)
        for i, route_id in enumerate(people):
            add(route_id, start+width*(i+.5)/pulse, future_rng)

    ordered_base_end = issue + forecast["horizon_s"]
    extra_flows = (future.get("extra_od_flows") if isinstance(future, dict) else None) or forecast.get("extra_od_flows")
    if extra_flows:
        extra_rng = random.Random(seed + 3)
        for item in extra_flows:
            route_id = item["route"]
            if route_id not in routes:
                raise ValueError(f"Unknown route in extra_od_flows: {route_id}")
            origin = item["origin"]
            destination = item["destination"]
            activity = item.get("activity")
            if origin in ACTIVITY_NODES:
                raise ValueError(f"extra_od_flows cannot use activity floor as external origin: {origin}")
            if activity is not None and activity not in ACTIVITY_NODES:
                raise ValueError(f"Unknown activity in extra_od_flows: {activity}")
            rate = extra_od_rate(item, future)
            start_s, stop_s = extra_od_window(item, issue, ordered_base_end)
            if rate > 0 and stop_s > start_s:
                phase = extra_rng.random()
                cumulative = list(accumulate((float(rate) / 60.0 for _ in range(start_s, stop_s)), initial=phase))
                for second, (left, right) in enumerate(zip(cumulative, cumulative[1:]), start_s):
                    count = int(right) - int(left)
                    for n in range(count):
                        when = second + (n + 1) / (count + 1)
                        plans.append(dict(route=route_id, arrival_frame=int(when * FPS), origin=origin,
                                          destination=destination, activity=activity, initial=False, dwell_frames=0))

    ordered = sorted(plans, key=lambda row: row["arrival_frame"])
    return [dict(row, roster_index=i) for i, row in enumerate(ordered)]


def select_pilot(protocol, reference, pilot_id=None):
    pilot_id = pilot_id or protocol["pilot"][0]["id"]
    design = next((row for row in protocol["pilot"] if row["id"] == pilot_id), None)
    if design is None:
        raise ValueError(f"Unknown registered urban pilot: {pilot_id}")
    choice = protocol["pilot_contract"]["prefix_recipes"][design["prefix_group"]]
    history = next(row for row in reference["histories"] if row["id"] == choice["calibration_history"])
    if history["split"] != "calibration":
        raise ValueError("Gate 1 cannot use independent evaluation input")
    return history, design, choice["comparison_seed"]


def make_job(root, folder, scene, protocol, history, design, seed, threads=None, closed=(), *,
             issue_anchored_resident_dwell=False):
    model, geometry = (root/scene[name] for name in ("model", "geometry"))
    for file, name in ((model, "model"), (geometry, "geometry")):
        if sha(file) != scene[f"{name}_sha256"]:
            raise ValueError(f"Changed urban {name}: {file}")
    threads = threads if threads is not None else scene["simulation_threads"]
    if threads not in (6, 8) and not (sys.platform == "linux" and threads == 1):
        raise ValueError("Unexpected registered native thread count")
    compiled, _ = compile_scene(read(geometry))
    parts = [part for part in compiled["pieces"] if part["role"] in {"floor","route","portal","test_portal"}]
    issue = protocol["issue_s"]
    roster = build_roster(scene, protocol, history, design,
                          issue_anchored_resident_dwell=issue_anchored_resident_dwell)
    if set(Counter(row["route"] for row in roster)) != {row["id"] for row in scene["routes"]}:
        raise ValueError("Development roster did not activate all registered flows")
    worker = Path(__file__).with_name("urban_gate1_sdk.py")
    stop = (issue+scene["evaluation_window"]["after_issue_s"])*FPS
    if roster[-1]["arrival_frame"] >= stop:
        raise ValueError("The arrival schedule extends past the registered evaluation window")
    job = dict(mode="gate1", folder=str(folder.resolve()), model=str(model.resolve()),
                geometry=str(geometry.resolve()), model_sha256=scene["model_sha256"],
                geometry_sha256=scene["geometry_sha256"], engine_version=scene["engine_version"],
                driver_sha256=sha(Path(__file__)), worker_sha256=sha(worker), seed=seed,
                history_id=history["id"], pilot_id=design["id"] if design else None,
                simulation_threads=threads, closed_links=list(closed), fps=FPS, issue_frame=issue*FPS,
                duration_frames=stop, sample_period_s=protocol["sample_period_s"],
                control_duration_s=scene["control_assumptions"]["control_duration_s"],
                issue_anchored_resident_dwell=issue_anchored_resident_dwell,
                source_dir=str((root/"src/crowd_control_agent/simulation").resolve()),
                roster=roster, roster_sha256=digest(roster), activity_nodes=ACTIVITY_NODES,
                pieces=parts, zone_a_refs=scene["zones"]["A"]["geometry_refs"],
                zone_b_refs=scene["zones"]["B"]["geometry_refs"],
                camera_lag_s=scene["observations"]["base_latency_s"])
    if sys.platform == "linux":
        from ..orchestration.urban_wine import wine_job
        return wine_job(job)
    return job


def run_trial(folder, job):
    worker = Path(__file__).with_name("urban_gate1_sdk.py")
    with exclusive(folder):
        run_native_job(folder, job, PRODUCTS, worker, ENVIRONMENT_KEY)
        launch = folder / "gate1_launch.json"
        evidence = ["gate1_job.json", "gate1.log", "gate1_files.json"]
        if job.get("control_layout") and (not launch.exists() or "gate1_process.json" in read(launch)):
            evidence.extend(("gate1_process.json", "UrbanODLog.txt"))
        freeze(launch, {name: sha(folder/name) for name in evidence})
        return verify_trial(folder)


def verify_trial(folder):
    for name, checksum in read(folder/"gate1_launch.json").items():
        if sha(folder/name) != checksum:
            raise ValueError(f"Changed launch evidence: {name}")
    files = read(folder/"gate1_files.json")
    if set(files) != {*PRODUCTS, "gate1_receipt.json"} or any(sha(folder/name) != value for name,value in files.items()):
        raise ValueError(f"Changed native route evidence in {folder}")
    receipt = read(folder/"gate1_receipt.json")
    job = read(folder/"gate1_job.json")
    if receipt["roster_sha256"] != digest(job["roster"]) or receipt["simulation_threads"] != job["simulation_threads"]:
        raise ValueError("Route pilot did not replay the registered roster and thread count")
    return receipt


def run_gate1(root, folder, scene, protocol, reference, threads=None):
    history, design, seed = select_pilot(protocol, reference)
    cases = {"u0": (), "west_detour": ("main_slope",), "east_detour": ("main_slope", "western_bypass")}
    results = {}
    for case, closed in cases.items():
        branch = folder/case
        job = make_job(root, branch, scene, protocol, history, design, seed, threads, closed)
        results[case] = run_trial(branch, job)
    return assess_gate1(results)


def assess_gate1(results):
    base = results["u0"]
    signatures = {(r["roster_sha256"],r["seed"],r["simulation_threads"]) for r in results.values()}
    pair = ("Q3a", "Q4a")
    required_bypass = {"west_detour":"western_bypass", "east_detour":"eastern_bypass"}
    audits = {
        "paired_inputs": len(signatures) == 1,
        "natural_main_shortcut": all(base["route_passages"].get(flow, {}).get("main_slope",0) >
                                     base["departed_by_flow"].get(flow,0)/2 for flow in pair),
        "natural_counterflow": base["main_counterflow_frames"] >= base["fps"],
        "voluntary_dwell_observed": all(r["voluntary_dwell_frames"] > 0 for r in results.values()),
        "diverted_people_complete": all(all(results[case]["route_passages"].get(flow,{}).get(link,0) > 0
                                          for flow in pair) for case,link in required_bypass.items()),
        "no_closed_crossings": all(not any(r["closed_entries"].values()) for r in results.values()),
        "conservation_and_full_clearance": all(r["max_mass_residual"] == 0 and r["desired_arrivals"] == r["departed"]
                                               and r["exit_errors"] == 0 and r["pending_outside"] == 0
                                               and r["pending_at_initial_frame"] == 0
                                               for r in results.values()),
    }
    return dict(pass_gate=all(audits.values()), checks=audits, branches=results)
