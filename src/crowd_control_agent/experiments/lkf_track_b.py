"""Opt-in local Track B adapter for the frozen Lan Kwai Fong v3 scene."""

from concurrent.futures import ProcessPoolExecutor, ThreadPoolExecutor
import os
from pathlib import Path
import ast
import sys
import xml.etree.ElementTree as ET

from ..evaluation import lkf_replay
from ..orchestration.native_capacity import MAX_WORKERS, THREADS, reserve_workers
from ..orchestration.wine_throughput import win
from ..provenance import digest, exclusive, freeze, read, sha
from ..simulation import lkf_scene, lkf_control_geometry, lkf_gate2_native as gates, massmotion
from . import track_b_regime_probe as probe

ADAPTER = "lkf_v3"
PACKAGE = Path(__file__).resolve().parents[1]
SDK_DIR = PACKAGE / "simulation"
PRODUCTS = ["people.mmdb", "ledger.csv", "events.csv", "trajectories.csv.gz", "observations.json", "verification.json"]


def _require(ok, message):
    if not ok:
        raise ValueError(message)


def branch_folder(out, candidate, corner, arm):
    return out / "n" / candidate / corner / arm


def path_preflight(out, candidates, actions):
    longest = max(
        ((branch_folder(out, c["id"], w["id"], a["id"]) / "people.mmdb").resolve()
         for c in candidates for w in c["corner_states"] for a in actions), key=lambda p: len(str(p)))
    _require(len(str(longest)) < 185, f"LKF resolved people.mmdb path must be < 185 characters: "
             f"{len(str(longest))} ({longest})")
    return str(longest)


def _verify_base_xml(path, scene, layout):
    xml = ET.parse(path)
    _require(xml.getroot().get("RuntimeVersion") == scene["engine_version"], "Wrong frozen LKF engine version")
    objects = xml.getroot().find("Objects")
    for row in layout["base_parts"]:
        obj = objects.find(row["id"])
        _require(obj is not None, f"Frozen LKF asset is missing {row['id']}")
        if row["role"] == "route":
            values = ast.literal_eval(obj.find("Body/Attributes/AttrCEActorGoalPointPositions/Data").get("v"))
            pts = [(values[i], values[i+2], values[i+1]) for i in range(0, len(values), 3)]
            _require(len(pts) == 4, "Expected two frozen LKF goal lines")
            a, b = layout["endpoints"][row["id"][6:]]["midpoints"]
            gates.match_endpoints(lkf_control_geometry.midpoint(pts[:2]),
                                  lkf_control_geometry.midpoint(pts[2:]), a, b, tolerance=.002)


def _check_registration(scene, protocol, capacity, layout):
    _require(
        scene["adapter"] == ADAPTER and scene["engine_version"] == "11.0.12.0"
        and scene["simulation_threads"] == THREADS and scene["fps"] == 5
        and scene["issue_s"] == scene["control_assumptions"]["issue_s"] == protocol["issue_s"] == 180
        and scene["control_assumptions"]["control_duration_s"] == protocol["horizon_s"] == 540
        and scene["evaluation_window"]["after_issue_s"] == 1140 and protocol["schema"] == capacity["schema"] == 2
        and protocol["track"] == probe.TRACK and protocol["included_in_main_denominator"] is False
        and protocol["formal_benchmark_allowed"] is False and set(protocol["feature_bounds"]) == lkf_scene.FEATURES
        and probe._number(protocol["tau_cond"]) and 0 < protocol["tau_cond"] <= 1
        and scene["staff_posts_max"] == 12 and capacity["scene_id"] == scene["id"]
        and capacity["control_layout_id"] == layout["id"], "Invalid LKF scene/protocol registration")
    _require([a["id"] for a in scene["actions"]] == [f"u{i}" for i in range(6)], "Expected u0 through u5")
    directed_edges = {f"diag_s{i}" for i in range(1, 6)} | {
        "lkf_low", "lkf_up", "wyndham_s", "wyndham_m", "wyndham_n1", "wyndham_n2",
        "wingwah_1", "woon"}
    for action, posts, hurdle in zip(scene["actions"], (0, 6, 4, 9, 12, 10), (0, 240, 160, 360, 480, 400), strict=True):
        arm = action["id"]
        _require(action["staff_posts"] == posts and action["activation_hurdle"] == hurdle,
                 f"Changed LKF staffing or activation hurdle: {arm}")
        policy = gates.Policy(action, 180, 720, 1)
        expected_one_way = {e: "b_to_a" if e in {"woon", "wingwah_1"} else "a_to_b" for e in directed_edges}
        _require(policy.one_way == (expected_one_way if arm in ("u1", "u3", "u4", "u5") else {}),
                 f"Invalid LKF one-way menu in {arm}")
        _require(bool(policy.wave) == (arm in ("u2", "u3", "u4", "u5")) and bool(policy.reserve) == (arm == "u4"),
                 f"Invalid LKF physical mechanisms in {arm}")
        if policy.wave:
            wave = policy.wave
            open_s, rate, aggregate = (30, 3.5, 105) if arm == "u5" else (45, 4, 180)
            _require(wave["direction"] == "a_to_b" and tuple(wave["gated_approaches"]) == gates.APPROACHES
                     and wave["reserve_approach"] == gates.RESERVE_LINKS[1]
                     and set(policy.metered_approaches) <= layout["endpoints"].keys()
                     and wave["cycle_s"] == 60 and wave["open_s"] == open_s and
                     wave["open_capacity_people_s"] == rate and wave["aggregate_people_per_cycle"] == aggregate,
                     f"Invalid LKF wave menu in {arm}")
        if policy.reserve:
            _require(policy.reserve["approach"] == "diag_n2" and 0 < policy.reserve["minimum_remaining_s"] < 540
                     and type(policy.reserve["north_admission_stride"]) is int and policy.reserve["north_admission_stride"] >= 2,
                     "Invalid LKF reserve admission rule")
    names = scene["zones"]["A"]
    core_objects = ({"route_" + edge for edge in names["routes"]} |
                    {"floor_" + node for node in names["slope_turn_floors"] + names["flat_merge_floors"]})
    _require(set(scene["zones"]["B"]["queues"]) == set(layout["queues"]) and
             not set(names["slope_turn_floors"]) & set(names["flat_merge_floors"]) and
             all(f"route_{x}" in layout["masks"] for x in names["routes"]) and
             all(obj in layout["masks"] for obj in core_objects) and
             not any(core_objects.intersection(row["objects"]) for row in layout["queues"].values()),
             "Invalid LKF A/B zone references")
    for edge in gates.APPROACHES:
        queue, endpoints = layout["queues"][edge], layout["endpoints"][edge]
        _require(set(queue["objects"]) == {"route_" + edge, "floor_" + endpoints["nodes"][0]} and
                 lkf_control_geometry.signed_side(queue["tail_line"], endpoints["midpoints"][0][:2]) *
                 queue["upstream_sign"] < 0, f"LKF queue tail is not upstream of the {edge} gate")
    for c, keys in {"rolling_flow": ("window_s", "diagnostic_s", "balanced_people_min_m", "one_way_people_min_m"),
                    "density": ("grid_m", "slope_turn_people_m2", "flat_merge_people_m2", "min_duration_s"),
                    "low_speed": ("speed_m_s", "min_moving_people", "min_duration_s"),
                    "queue_storage": ("spillback_min_people", "spillback_min_duration_s", "queue_speed_m_s")}.items():
        _require(all(probe._number(capacity[c][k]) and capacity[c][k] > 0 for k in keys), "Invalid LKF redline")
    _require(len({s["id"] for k in ("public_sensors", "verification_only_sensors")
                  for s in scene["observations"][k]}) ==
             sum(len(scene["observations"][k]) for k in ("public_sensors", "verification_only_sensors")) and
             all(s["ref"] in layout["masks"] for k in ("public_sensors", "verification_only_sensors")
                 for s in scene["observations"][k]), "Invalid LKF sensor references")


def design(root, out, preset):
    wine = sys.platform == "linux"
    scene, capacity, protocol, raw_layout = [read(root / preset[k]) for k in
                                             ("scene_config", "capacity_config", "protocol", "layout_config")]
    longest = path_preflight(out, preset["candidates"], scene["actions"])
    _require(len(longest) + (2 if wine else 0) < 185,
             f"LKF resolved people.mmdb path must be < 185 characters: {len(longest) + (2 if wine else 0)}")
    _require(isinstance(preset["id"], str) and len(preset["id"]) <= 20 and
             all(len(c["id"]) <= 20 for c in preset["candidates"]), "Use short LKF preset and candidate IDs")
    if preset.get("engine_sha256") is not None:
        console = Path(os.environ["MM_CONSOLE"]) if wine else massmotion.CONSOLE
        _require(sha(console) == preset["engine_sha256"], "Unexpected MassMotion engine for LKF")
    _require(sha(root/scene["model"]) == scene["model_sha256"] and
             sha(root/scene["geometry"]) == scene["geometry_sha256"], "Frozen LKF asset SHA-256 mismatch")
    geo = read(root/scene["geometry"])
    compiled = lkf_control_geometry.compile_layout(geo, raw_layout)
    _verify_base_xml(root/scene["model"], scene, compiled)
    _check_registration(scene, protocol, capacity, compiled)
    lines = lkf_replay.flow_lines(scene, compiled)
    _, routes = lkf_scene.validate_network(scene, geo, compiled)
    limits = lkf_scene.stop_limits(scene, routes)
    candidates = []
    for candidate in preset["candidates"]:
        prefixes, records = set(), []
        for corner in candidate["corner_states"]:
            state = corner["state"]
            probe.check_state_bounds(state, protocol["feature_bounds"])
            payload = lkf_scene.build_roster(scene, compiled, candidate["demand"], state, candidate["seed"], limits)
            prefix = [row for row in payload["roster"] if row["arrival_frame"] < scene["issue_s"] * scene["fps"]]
            prefixes.add(digest(prefix))
            records.append({**corner, "planned_population_sha256": digest(payload),
                            "planned_arrivals": len(payload["roster"])})
        _require(len(prefixes) == 1, "An LKF future state changed its registered pre-issue roster")
        candidates.append({**candidate, "target_regime": candidate.get("target_regime"), "corner_states": records,
                           "preissue_roster_sha256": prefixes.pop()})
    sources = {key: sha(root / preset[key]) for key in ("scene_config", "capacity_config", "protocol", "layout_config")}
    src_files = [
        "experiments/lkf_track_b.py", "experiments/track_b_regime_probe.py",
        "evaluation/lkf_replay.py", "evaluation/urban_oracle_v2.py", "simulation/urban_geometry.py",
        "simulation/urban_control_geometry.py", "simulation/massmotion.py", "simulation/urban_gate1_sdk.py",
        "simulation/lkf_scene.py", "simulation/lkf_control_geometry.py", "simulation/lkf_control_geometry_sdk.py",
        "simulation/lkf_gate2_native.py", "simulation/lkf_gate1_sdk.py",
    ]
    if wine:
        src_files.extend(("orchestration/lkf_wine.py", "orchestration/fuzimiao_wine.py", "orchestration/wine_throughput.py"))
    for rel in src_files:
        sources[rel] = sha(PACKAGE / rel)
    result = {
        "schema": 2, "adapter": ADAPTER, "scene": scene, "capacity": capacity, "protocol": protocol,
        "layout": compiled, "lines": lines, "routes": routes, "stop_limits_s": limits,
        "preset": ({**preset, "dispatch_resources": {**preset["dispatch_resources"], "threads": 1}} if wine else preset),
        "candidates": candidates, "people_mmdb_max_path": longest,
        "benchmark": probe.BENCHMARK, "track": probe.TRACK, "included_in_main_denominator": False,
        "formal_benchmark_allowed": False, "sources": sources,
    }
    if wine:
        result.update(wine=True, threads=1)
    return result


def _portals(layout):
    raw = {p["node"]: p for p in layout["base_parts"] if p["role"] == "portal"}
    portals = {}
    for node, part in raw.items():
        xy = [sum(axis) / len(axis) for axis in zip(*part["geometry"]["vertices"])][:2]
        portals[node] = dict(id=part["id"], node=node, xy=xy, geometry=part["geometry"])
    for p in layout["extra_parts"]:
        if p["role"] == "visit":
            portals[p["key"]] = dict(id=p["id"], node=p["node"], xy=p["xy"], geometry=p["geometry"])
        if p["role"] == "waypoint":
            portals["wp:" + p["node"]] = dict(id=p["id"], node=p["node"])
    return portals


def routing_tables(network, action, portals):
    menu = lkf_scene.blocked_directions(action)
    tables = {}
    for phase, allowed in (("free", ()), ("directed", tuple(sorted(menu.items()))), ("reserve", tuple(sorted(menu.items())))):
        table = {}
        for node in sorted(network.adjacent):
            rows = {}
            for goal, data in portals.items():
                if goal.startswith("wp:"):
                    continue
                target = data["node"]
                if node == target:
                    rows[goal] = (None, None)
                elif node == gates.RESERVE:
                    # A committed walker drains downstream even after admission closes.
                    rows[goal] = (gates.RESERVE_LINKS[1], "wellington_diag")
                else:
                    _, edges, nodes = network.path(node, target, allowed)
                    if phase == "reserve" and node == "stanley_diag" and edges[:2] == ("diag_n2", "diag_s1"):
                        rows[goal] = (gates.RESERVE_LINKS[0], gates.RESERVE)
                    else:
                        rows[goal] = edges[0], nodes[0]
            table[node] = rows
        tables[phase] = table
    return tables


def _model(root, out, design, run):
    folder = out/"m"
    model = folder/"controls.mm"
    scene, layout = design["scene"], design["layout"]
    wine = bool(design.get("wine"))
    path_fn = win if wine else str
    worker = SDK_DIR / "lkf_control_geometry_sdk.py"
    job = {"mode": "build", "model": path_fn(root/scene["model"]), "base_sha256": scene["model_sha256"],
           "source_dir": path_fn(SDK_DIR),
           "layout": {k: layout[k] for k in ("base_parts", "extra_parts", "endpoints")},
           "source_sha256": {k: design["sources"][k] for k in ("simulation/lkf_control_geometry_sdk.py",
                                                                  "simulation/lkf_gate2_native.py",
                                                                  "simulation/urban_gate1_sdk.py")}}
    if run:
        if wine:
            from ..orchestration import lkf_wine
            receipt = lkf_wine.run_build(folder, job, ["controls.mm"], worker, "CROWD_CONTROL_LKF_GEOMETRY")
        else:
            receipt = massmotion.run_native_job(folder, job, ["controls.mm"], worker, "CROWD_CONTROL_LKF_GEOMETRY")
    else:
        receipt, _ = _read_native(folder, job, ["controls.mm"])
    _require(receipt["success"] and receipt["model_sha256"] == sha(model) and
             set(receipt["native_polarities"]) == set(layout["endpoints"]), "Invalid LKF derived-model readback receipt")
    return model, receipt["model_sha256"]


def _job(root, design, model, data, history, action, network):
    scene, layout = design["scene"], design["layout"]
    wine = bool(design.get("wine"))
    path_fn = win if wine else str
    threads = int(design.get("threads", THREADS))
    fps, issue = scene["fps"], scene["issue_s"]
    portals = _portals(layout)
    cameras = [{**cam, "public": key == "public_sensors",
                "line": design["lines"].get(cam["ref"][6:], {}).get("line") if cam["ref"].startswith("route_") else None}
               for key in ("public_sensors", "verification_only_sensors") for cam in scene["observations"][key]]
    return dict(mode="gate1", source_dir=path_fn(SDK_DIR), model=path_fn(model[0]), model_sha256=model[1],
                geometry=path_fn(root/scene["geometry"]),
                included_in_main_denominator=False, formal_benchmark_allowed=False,
                geometry_sha256=scene["geometry_sha256"], action=action, simulation_threads=threads, seed=history["seed"],
                fps=fps, issue_frame=issue*fps, stop_frame=(issue+scene["control_assumptions"]["control_duration_s"])*fps,
                frames=(issue+scene["evaluation_window"]["after_issue_s"])*fps,
                population=data, population_sha256=digest(data), portals=portals, external_nodes=sorted(lkf_scene.EXTERNAL),
                resident_nodes={p["key"]: p["node"] for p in layout["extra_parts"] if p["role"] == "resident"},
                endpoints=layout["endpoints"], lines=design["lines"], routing=routing_tables(network, action, portals),
                sensors=cameras, sample_s=scene["observations"]["sample_s"], lags=scene["observations"]["base_latency_s"],
                source_sha256={k: v for k, v in design["sources"].items() if k.startswith("simulation/")})


def _read_native(folder, job, products):
    mode = job["mode"]
    receipt = mode + "_receipt.json"
    files = read(folder/(mode + "_files.json"))
    _require(digest(read(folder/(mode + "_job.json"))) == digest(job) and
             set(files) == {*products, receipt} and all(sha(folder/k) == v for k, v in files.items()),
             f"Changed sealed native LKF files at {folder}")
    return read(folder/receipt), files


def _check_smoke_clearance(receipt):
    # The replay has already checked exact conservation and scores every
    # unserved walker; this smoke-only gate tolerates a small tail at horizon.
    departed, desired = receipt["departed"], receipt["desired_arrivals"]
    _require(desired > 0 and 100 * departed >= 95 * desired,
             f"Incomplete LKF smoke clearance: {departed}/{desired} departed (requires >= 95%)")


def _verify_and_replay_branch(folder, job, layout, capacity, scene, smoke, wine):
    receipt, files = _read_native(folder, job, PRODUCTS)
    _require(receipt["native_database_sha256"] == files["people.mmdb"] and
             receipt["public_observation_sha256"] == files["observations.json"], "Invalid LKF native receipt")
    obs = read(folder/"observations.json")
    public = {s["id"] for s in scene["observations"]["public_sensors"]}
    _require(obs["issue_time"] == scene["issue_s"] and bool(obs["observations"]) and all(
        x["camera"] in public and 0 <= x["observed_at"] <= x["available_at"] <= scene["issue_s"]
        for x in obs["observations"]), "Non-causal or leaked LKF public observations")
    result = lkf_replay.replay_branch(folder, job, layout, capacity, scene, receipt, smoke=smoke)
    if smoke:
        _check_smoke_clearance(receipt)
    process = read(folder/"gate1_process.json")
    expected_threads = 1 if wine else THREADS
    slot_limit = process.get("host_slot_limit", 24) if wine else MAX_WORKERS
    _require(type(receipt["simulation_threads"]) is int and receipt["simulation_threads"] == expected_threads
             and type(process["threads"]) is int and process["threads"] == expected_threads
             and process["exit_code"] == 0 and isinstance(process["other_console_pids_at_start"], list)
             and (not wine or (type(slot_limit) is int and 1 <= slot_limit <= 48
                               and process["affinity"]["samples"] >= 1
                               and process["affinity"]["last_mask"] == [process["affinity"]["cpu"]]))
             and len(process["other_console_pids_at_start"]) < slot_limit,
             "LKF process receipt differs from registered native capacity")
    return result, {"receipt": receipt, "process": process, "products": files, "job_sha256": digest(job)}


def _replay_task(item):
    key, folder, job, layout, capacity, scene, smoke, wine = item
    result, compact = _verify_and_replay_branch(folder, job, layout, capacity, scene, smoke, wine)
    return key, result, compact


def _collect(root, out, design, probe_digest, workers, *, run):
    scene, layout = design["scene"], design["layout"]
    wine = bool(design.get("wine"))
    model = _model(root, out, design, run)
    network = lkf_scene.Network(read(root/scene["geometry"]), layout)
    worker = SDK_DIR / "lkf_gate1_sdk.py"
    smoke = design["preset"]["id"] == "lkf_g2"
    actions = [a["id"] for a in scene["actions"]]

    # Pre-build all (history, corner, action) jobs so Linux/Wine runs saturate 24-48 pinned cores.
    work = []
    for history in design["candidates"]:
        for member, corner in enumerate(history["corner_states"]):
            data = lkf_scene.build_roster(scene, layout, history["demand"], corner["state"],
                                          history["seed"], design["stop_limits_s"])
            _require(digest(data) == corner["planned_population_sha256"], "LKF roster differs from plan")
            jobs_by_arm = {}
            for action in scene["actions"]:
                arm = action["id"]
                folder = branch_folder(out, history["id"], corner["id"], arm)
                jobs_by_arm[arm] = (folder, _job(root, design, model, data, history, action, network))
            work.append((history, member, corner, jobs_by_arm))

    if run and wine:
        from ..orchestration import lkf_wine
        flat = [(folder, job) for _, _, _, jobs_by_arm in work for folder, job in jobs_by_arm.values()]
        def run_wine_item(item):
            folder, job = item
            lkf_wine.run_native(folder, job, PRODUCTS, worker, "CROWD_CONTROL_LKF_GATE1")
        if workers > lkf_wine.DEFAULT_WINE_WORKERS:
            lkf_wine.run_pool(workers, run_wine_item, flat, slot_limit=workers)
        else:
            lkf_wine.run_pool(workers, run_wine_item, flat)

    replayed_map = {}
    if wine:
        replay_items = [
            ((history["id"], member, arm), folder, job, layout, design["capacity"], scene, smoke, True)
            for history, member, _, jobs_by_arm in work
            for arm, (folder, job) in jobs_by_arm.items()
        ]
        with ProcessPoolExecutor(max_workers=min(workers, len(replay_items))) as pool:
            for key, result, compact in pool.map(_replay_task, replay_items):
                replayed_map[key] = (result, compact)

    count = 0
    observed_by_history = {}
    for history, member, corner, jobs_by_arm in work:
        observed_prefixes = observed_by_history.setdefault(history["id"], set())
        path = probe._score_path(out, history["id"], member)
        binding = probe._binding(probe_digest, history, member, corner)

        if wine:
            records = [(a["id"], *replayed_map[history["id"], member, a["id"]]) for a in scene["actions"]]
        else:
            def branch(action):
                arm = action["id"]
                folder, job = jobs_by_arm[arm]
                if run:
                    massmotion.run_native_job(folder, job, PRODUCTS, worker, "CROWD_CONTROL_LKF_GATE1")
                result, compact = _verify_and_replay_branch(folder, job, layout, design["capacity"], scene, smoke, False)
                return arm, result, compact

            with ThreadPoolExecutor(max_workers=min(workers, len(scene["actions"]))) as executor:
                records = list(executor.map(branch, scene["actions"]))
        receipts = {arm: compact for arm, _, compact in records}
        prefix = {(r["receipt"]["preissue_state_sha256"], r["receipt"]["public_observation_sha256"])
                  for r in receipts.values()}
        _require(len(prefix) == 1, "LKF paired branch prefixes disagree")
        observed_prefixes.update(prefix)
        _require(len(observed_prefixes) == 1, "LKF causal prefixes disagree across hidden corners")
        payload = {"binding": binding, "quality": dict.fromkeys(sorted(lkf_replay.QUALITY), True),
                   "scores": {a: {k: res[k] for k in ("margin", "J", "effective")} for a, res, _ in records},
                   "facility_summaries": {a: res["facility_summaries"] for a, res, _ in records},
                   "zone_metrics": {a: {k: res[k] for k in ("peak_zone_people", "zone_person_s", "terminal_unserved")}
                                    for a, res, _ in records},
                   "receipts": receipts, "included_in_main_denominator": False, "formal_benchmark_allowed": False}
        if wine:
            payload["dispatch_provenance"] = {"node": "vdi-linux"}
        sealed = {**payload, "content_sha256": digest(payload)}
        if run:
            freeze(path, sealed)
        verified = probe.verify_sealed_record(path, binding, actions, wine=wine)
        _require(digest(verified) == digest(payload) and set(verified["quality"]) == lkf_replay.QUALITY and
                 all(verified["quality"].values()), "LKF sealed quality/score differs from the measured evidence")
        count += 1
    return count


def command(args, root, out, preset, summary):
    if getattr(args, "dispatch_config", None) is not None:
        raise ValueError("LKF v3 is local/VDI-only; no remote dispatch bundle is registered")
    if getattr(args, "reference", None) is not None:
        raise ValueError("LKF v3 has no independent field-verification release")
    resolved = probe._design(root, preset, out=out)
    wine = bool(resolved.get("wine"))
    threads = int(resolved.get("threads", THREADS))
    default_workers = 24 if wine else MAX_WORKERS
    _require(out.is_relative_to((root/"native_banks").resolve()), "Keep LKF Track B outputs under native_banks/")
    summary = {**summary, "adapter": ADAPTER, "output": str(out),
               "threads_per_branch": threads, "max_workers": default_workers,
               "people_mmdb_max_chars": len(resolved["people_mmdb_max_path"]) + (2 if wine else 0),
               "people_mmdb_max_path": resolved["people_mmdb_max_path"],
               "stop_limits_s": resolved["stop_limits_s"], "reserve_geometry": resolved["layout"]["reserve_audit"],
               "planned_arrivals": {c["id"]: {w["id"]: w["planned_arrivals"] for w in c["corner_states"]}
                                    for c in resolved["candidates"]}}
    if args.stage == "plan":
        return summary
    plan_digest = digest(resolved)
    plan = out/"probe_plan.json"
    with exclusive(out):
        if args.stage == "run":
            if wine:
                _require(preset.get("engine_sha256") is not None, "Set engine_sha256 for Linux/Wine LKF runs")
            freeze(plan, resolved)
            workers = args.workers or default_workers
            if wine:
                count = _collect(root, out, resolved, plan_digest, workers, run=True)
            else:
                with reserve_workers(workers, THREADS):
                    count = _collect(root, out, resolved, plan_digest, workers, run=True)
            return {**summary, "probe_sha256": plan_digest, "scored_world_groups": count,
                    "sealed_native_branches": count * 6}
        _require(plan.is_file() and digest(read(plan)) == plan_digest, "Missing or changed LKF probe_plan.json")
        _collect(root, out, resolved, plan_digest, args.workers or default_workers, run=False)
        report = probe._evaluate(out, resolved, plan_digest)
        freeze(out/"probe_evaluation.json", report)
        return report

