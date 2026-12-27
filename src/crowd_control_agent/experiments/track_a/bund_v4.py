"""Bund v4 Track A native driver, calibration gate and isolated OOD registration."""
from concurrent.futures import ProcessPoolExecutor
from math import ceil, floor
import multiprocessing
import os
from random import Random
import sys

import numpy as np
from shapely.geometry import LineString

from ...analysis import waterfront_v2_diagnostics as diagnostics
from ...evaluation import open_scene_metrics_v3 as metrics
from ...evaluation.waterfront import audit_v4
from ...methods.assessment.paper_b_v2 import rkhs_socp_v4
from ...methods.assessment.paper_b_v2.adapters.bund_v4 import (
    ACTIONS_V4, FEATURES_V4, PUBLIC_CAMERAS_V4, TRACK_A_V4, BundV4SceneAdapter,
)
from ...orchestration import fuzimiao_wine
from ...orchestration.native_capacity import MAX_WORKERS, THREADS
from ...provenance import digest, exclusive, freeze, read, sha
from ...simulation.waterfront import geometry, geometry_v4
from ..waterfront import real_v4, runner as backend
from . import bund, common, phase3_core as core
from .common import require

FPS = real_v4.FPS
MODEL_SHA = "90b7e03fe78abd72b5b66456dd6b894922df0d99043e8de975a52b50fec3ba25"
LEADS = (("pre_b1_apron", 24., -6., "WT_north", "C3"),
         ("pre_b23_foot", 45., 16., "WT_south", "C4"))


def _geometry(root, preset, adapter):
    model = (root / preset["model"]).resolve()
    require(model == (root / "models/bund/bund_v2041_v4.mm").resolve()
            and preset["model_sha256"] == adapter.capacity["model_sha256"] == MODEL_SHA == sha(model),
            "Invalid Bund v4 model")
    folder = root / "config/geometry"
    overlay = read(folder / "bund_v2041_v4_overlay.json")
    net, polys = geometry_v4.compile_network_v4(read(folder / "bund_behavior_layout.json"),
                                               adapter.scene, overlay)
    targets = geometry_v4.targets_v4(polys, overlay)
    require(digest(net) == adapter.capacity["network_sha256"]
            and digest(targets) == adapter.capacity["targets_sha256"], "Changed v4 network or targets")
    cameras = overlay["public_cameras_v4"]
    for i, name in enumerate(PUBLIC_CAMERAS_V4[:4], 1):
        cameras[f"C{i}"]["name"] = name
    for _, x, z, goal, key in LEADS:
        cam = cameras[key]
        axis = cam["axis"]
        start = (x, z)
        end = targets[goal]["xyz"][::2]
        fraction = (cam["line"] - start[axis]) / (end[axis] - start[axis])
        cross = tuple(u + fraction * (v-u) for u, v in zip(start, end))
        require(0 < fraction < 1 and start[axis] < cam["line"]
                and abs(cross[1-axis] - cam["center"]) < cam["half_width"]
                and polys[geometry.LOW].contains_properly(LineString([start, cross])),
                f"Invalid approach to {key}")
    return dict(model=model, net=net, polys=polys, targets=targets, cameras=cameras,
                hotel=geometry_v4.peace_hotel_building_footprint(overlay),
                guide_portals=real_v4._guide_portals(polys, targets),
                exit_portals={k: targets[k] for k in geometry_v4.OUTER_EXITS_V4})


def population_track_a_v4(polys, targets, history, state, seed, protocol, *, prefix_only=False):
    demand = history["demand"]
    pre, forecast = demand["preissue"].copy(), demand["future_forecast"]
    b1, b23, dwell, west, east = (state[k] for k in FEATURES_V4)
    b1, b23 = round(b1), round(b23)
    b2 = round(.68 * b23)
    pre["east_crossing_rate_people_min"] *= .5 + .5 * east / max(20., forecast["eastbound_people"]["point"])
    pre["west_crossing_rate_people_min"] *= .5 + .5 * west / max(.05, forecast["west_exit_scale"]["point"])
    cell = dict(demand, blind_upper_stock=dict(B1=b1, B2=b2, B3=b23-b2),
                upper_residual_dwell_s=dwell, west_exit_scale=west, eastbound_people=round(east))
    if prefix_only:
        cell.update(eastbound_people=0, lower_to_upper_people=0, westbound_extra_people=0,
                    promenade_lateral_people=0)
    prefix = protocol["issue_s"]
    cut = prefix * FPS
    # The probe owns the locked OD cycle, independent bay RNGs and release law.
    rows = real_v4.population_v4(polys, targets, cell, pre, seed, protocol)
    before = [r for r in rows if r["at"] < cut]
    for (group, x, z, goal, _), stock, slope in zip(LEADS, (b1, b23), ("stock_b1_slope", "stock_b23_slope")):
        n = round(pre[slope] * stock * prefix / 60)
        for i in range(n):
            before.append(dict(group=group, origin=group, kind="boundary", floor=geometry.LOW,
                               xyz=[x, geometry.LEVEL[geometry.LOW], z], goal=goal, via=[],
                               at=(2*i+1)*(prefix-10)*FPS//(2*n), release=0))
    return before + [r for r in rows if r["at"] >= cut]


def build_bund_benchmark_task(pool_doc, history, scene, protocol, adapter, *, noise, budget):
    d = history["demand"]
    metadata = {k: d[k] for k in ("crossing_window_s", "visible_upper_stock", "lower_to_upper_people",
                                   "eastbound_upper_share", "westbound_extra_people", "promenade_lateral_people")}
    return core.build_benchmark_task(pool_doc, history, scene, protocol, adapter, noise=noise, budget=budget,
                                     metadata=dict(metadata, track="A"))


def verify_receipt(receipt, seed, aid, threads, roster, platform):
    if platform == "win32" and threads == 4:
        real_v4._verify_receipt(receipt, seed, aid, threads, roster, platform)
    else:
        bund.verify_receipt(receipt, seed, aid, threads, roster, platform)
    native = receipt["receipt"]
    require(native["gate_checks"] == 16 * (180 + 900) * FPS and len(native["gate_ends"]) == 16,
            "Incomplete gate coverage")


def hidden_truth_state(history, protocol, *, mode="drawn_in_forecast") -> dict[str, float]:
    common.require(mode in ("drawn_in_forecast", "nominal"), "Invalid Bund truth mode")
    forecast = history["demand"]["future_forecast"]
    domain = common.forecast_domain_filtered(protocol["feature_bounds"], forecast)
    rng = Random(
        int(
            digest(
                dict(
                    namespace=protocol["draw_namespace"],
                    role="hidden_truth_state",
                    history_id=history["id"],
                    history_seed=int(history["history_seed"]),
                )
            ),
            16,
        )
    )
    state = {}
    for name in FEATURES_V4:
        lo, hi = domain[name]
        if mode == "nominal":
            value = float(forecast[name]["point"])
        elif name.endswith("_people"):
            value = float(rng.randint(ceil(lo), floor(hi)))
        else:
            value = round(rng.uniform(lo, hi), 6)
        common.require(lo <= value <= hi, f"Invalid Bund truth feature {name}")
        state[name] = value
    return state

def _prepare(ctx):
    geo = ctx.geometry
    evidence = dict(
        model_sha256=sha(geo["model"]),
        network_sha256=digest(geo["net"]),
        targets_sha256=digest(geo["targets"]),
        worker_sha256=sha(backend.SIM / "native_sdk_v4.py"),
        rules_sha256=sha(backend.SIM / "rules_v4.py"),
    )
    engine = os.environ["MM_CONSOLE"] if sys.platform == "linux" else backend.massmotion.CONSOLE
    evidence.update(engine_sha256=sha(engine), cameras_sha256=digest(geo["cameras"]),
                    driver_sha256=sha(__file__), population_sha256=sha(real_v4.__file__))
    require(evidence["engine_sha256"] == ctx.adapter.capacity["engine_sha256"], "Unregistered engine")
    freeze(ctx.out / "model_binding.json", evidence)
    mode = ctx.preset["stage_mode"]
    if mode != "prefix_calibration":
        # Include every origin/goal pair, including the new lower promenade sources.
        h = next(iter(ctx.histories.values()))
        state = {k: hi for k, (_, hi) in ctx.protocol["feature_bounds"].items()}
        sample = population_track_a_v4(geo["polys"], geo["targets"], h, state, 0, ctx.protocol)
        _, geo["orders"], lag = real_v4._screen_v4(geo["net"], geo["polys"], geo["targets"], sample)
        require(all(r["demand"]["crossing_window_s"] + max(lag.values()) / 1.25 + 30 < 600
                    for r in ctx.histories.values()), "Late crossing arrivals")
    if mode == "track_a_bank":
        path = ctx.path("prefix_archive") / "prefix_calibration.json"
        cal = read(path)
        common.require(
            read(path.with_suffix(".json.sha256")) == sha(path)
            and cal["identifiability_passed"] is True
            and cal["identifiability"]["zero_sensitivity_dims"] == ["upper_residual_dwell_s"]
            and cal["platform"] == sys.platform
            and cal["threads"] == ctx.threads
            and cal["model_binding_sha256"] == sha(ctx.out / "model_binding.json")
            and all(cal[k] == v for k, v in ctx.prov.items() if k.endswith("_sha256")),
            "Incompatible Bund prefix calibration",
        )
        geo["operator"] = cal["calibration"]
        evidence["prefix_calibration_sha256"] = sha(path)
    return evidence


def _job(ctx, hid, state, seed, aid, *, prefix_only=False):
    geo = ctx.geometry
    rows = population_track_a_v4(
        geo["polys"], geo["targets"], ctx.histories[hid], state, seed, ctx.protocol, prefix_only=prefix_only
    )
    return dict(
        mode="gate1",
        model=backend.native_path(geo["model"]),
        model_sha256=ctx.preset["model_sha256"],
        sdk_dir=backend.native_path(backend.SIM),
        fps=FPS,
        prefix=ctx.protocol["issue_s"],
        duration=0 if prefix_only else ctx.adapter.capacity["follow_up_s"],
        simulation_threads=ctx.threads,
        seed=seed,
        channels=geometry_v4.CHANNEL_V4,
        guide_portals=geo["guide_portals"], exit_portals=geo["exit_portals"],
        cameras=geo["cameras"], hotel=geo["hotel"],
        prefix_roster_digest=digest([r for r in rows if r["at"] < ctx.protocol["issue_s"] * FPS]),
        targets=geo["targets"],
        edges=geo["net"]["edges"],
        action={"id": aid},
        rows=rows,
        population_sha256=digest(rows),
        orders={} if prefix_only else geo["orders"][aid],
    )


def _run(folder, job):
    common.check_mmdb_paths([folder / "people.mmdb"])
    if sys.platform == "win32" and job["simulation_threads"] == 4:
        return real_v4._run_local_v4(folder, job)
    native = fuzimiao_wine.run_native if sys.platform == "linux" else backend.massmotion.run_native_job
    return native(folder, bund._native_job(job), backend.PRODUCTS, backend.SIM / "native_sdk_v4.py", backend.KEY)


def _observe(ctx, folder, job):
    _run(folder, job)
    native = read(folder / "gate1_receipt.json")
    seal = read(folder / "gate1_files.json")
    proc = read(folder / "gate1_process.json")
    if sys.platform == "win32" and ctx.threads == 4:
        require(proc["threads"] == native["simulation_threads"] == 4 and proc["exit_code"] == 0,
                "Invalid local prefix process")
    else:
        core.verify_process(
            dict(receipt=dict(native, seed=job["seed"]), process=proc), job["seed"], ctx.threads, sys.platform
        )
    common.require(
        digest(read(folder / "gate1_job.json")) == digest(bund._native_job(job))
        and seal == {k: sha(folder / k) for k in (*backend.PRODUCTS, "gate1_receipt.json")}
        and seal["people.mmdb"] == native["native_database_sha256"]
        and native["failed"] == 0 and len(native["gate_ends"]) == 16
        and real_v4._peace_hotel_hits(folder, job["hotel"]) == 0
        and native["gate_checks"] == 16 * job["prefix"] * FPS,
        "Invalid Bund prefix receipt",
    )
    return real_v4.extract_public_packet_v4(folder, job, ctx.protocol)


def _pilot_crossings(folder, job):
    """Count observed positive crossings by pilot roster ID, never by total flow."""
    data = np.fromfile(folder / "samples.bin", dtype=bund.measures.SAMPLES)
    result = {}
    for group, _, _, _, key in LEADS:
        cam = job["cameras"][key]
        roster = [i for i, r in enumerate(job["rows"]) if r["group"] == group]
        samples = data[np.isin(data["idx"], roster)]
        samples.sort(order=["idx", "frame"])
        old, new = samples[:-1], samples[1:]
        along, across = ("x", "z") if cam["axis"] == 0 else ("z", "x")
        hit = ((old["idx"] == new["idx"]) & (new["frame"] - old["frame"] == FPS)
               & (old[along] < cam["line"]) & (new[along] >= cam["line"])
               & (new[along] <= cam["line"] + cam["half_depth"])
               & (np.abs(new[across] - cam["center"]) <= cam["half_width"])
               & (old["y"] < cam["max_y"]) & (new["y"] < cam["max_y"]))
        result[key] = len(np.unique(new["idx"][hit]))
    return result


def _prefix(ctx, h):
    state = hidden_truth_state(h, ctx.protocol, mode=ctx.preset["truth_state_mode"])
    job = _job(ctx, h["id"], state, h["history_seed"], "u0", prefix_only=True)
    return _observe(ctx, ctx.scratch / "obs" / h["id"], job)


def prefix_calibration(args, ctx):
    p = ctx.preset
    common.require(
        type(ctx.workers) is int and 1 <= ctx.workers <= (48 if sys.platform == "linux" else MAX_WORKERS),
        "Invalid Bund prefix worker count",
    )
    items = []
    for index, (hid, h) in enumerate(ctx.histories.items()):
        forecast = h["demand"]["future_forecast"]
        for si in range(2):
            state = hidden_truth_state(h, ctx.protocol, mode="nominal")
            # Two complementary corners per history, with paired seeds.
            # Alternate the signs across histories to separate the four pilots.
            state["upper_residual_dwell_s"] = p["remaining_dwell_s"]
            for bit, key in enumerate((p["stock_feature"], FEATURES_V4[1], FEATURES_V4[3], FEATURES_V4[4])):
                side = si ^ ((index & bit).bit_count() % 2)
                state[key] = forecast[key]["range"][side]
            for oi in range(p["seeds_per_level"]):
                items.append((ctx.scratch / "p" / hid / f"s{si}_o{oi}", hid, h["search_seeds"][oi], state))
    summary = dict(
        id=p["id"],
        adapter=p["adapter"],
        stage_mode=p["stage_mode"],
        threads=ctx.threads,
        workers=ctx.workers,
        calibration_histories=len(ctx.histories),
        total_prefixes=len(items),
        model_sha256=p["model_sha256"],
        public_cameras=list(PUBLIC_CAMERAS_V4),
        retain_transient_native=ctx.protocol["retain_transient_native"],
        longest_mmdb_path=common.check_mmdb_paths(row[0] / "people.mmdb" for row in items),
    )
    if args.stage == "plan":
        return {**summary, **ctx.prov}
    common.require(args.stage == "run", "Use plan or run for Bund calibration")
    with exclusive(ctx.out):
        ctx.driver.prepare(ctx)
        summary.update(ctx.prov)
        path = ctx.out / "prefix_calibration.json"
        registration = digest(dict(preset=p, summary=summary))
        if path.exists():
            report = read(path)
            common.require(report["registration"] == registration, "Changed prefix registration")
        else:

            def record(item):
                folder, hid, seed, state = item
                job = _job(ctx, hid, state, seed, "u0", prefix_only=True)
                packet = _observe(ctx, folder, job)
                return dict(history=hid, seed=seed, state=state, packet=packet,
                            pilot_crossings=_pilot_crossings(folder, job))

            with ctx.driver.native_executor(min(ctx.workers, len(items))) as pool:
                records = list(pool.map(record, items))
            crossings = {k: sum(r["pilot_crossings"][k] for r in records) for k in ("C3", "C4")}
            require(all(crossings.values()), "No observed pilot crossings on C3 or C4")
            # Only the prefix audit uses fixed, unobservable dwell. Keep pool forecasts intact.
            loo_forecasts = {
                hid: {
                    **h["demand"]["future_forecast"],
                    "upper_residual_dwell_s": {
                        "point": p["remaining_dwell_s"],
                        "range": list(ctx.protocol["feature_bounds"]["upper_residual_dwell_s"]),
                    },
                }
                for hid, h in ctx.histories.items()
            }
            fit = common.fit_and_audit_prefixes(
                records,
                issue_s=ctx.protocol["issue_s"],
                bounds=ctx.protocol["feature_bounds"],
                forecasts=loo_forecasts,
                stock_feature=p["stock_feature"],
                ridge=p["ridge"],
                disc_shrinkage=p["disc_shrinkage"],
                identifiability_thresholds=p["identifiability_thresholds"],
                pool_size=ctx.pool_size,
            )
            require(fit["identifiability"]["zero_sensitivity_dims"] == ["upper_residual_dwell_s"]
                    or not fit["identifiability_passed"], "Unexpected dwell sensitivity")
            report = dict(summary, **fit, registration=registration, records_sha256=digest(records),
                          pilot_crossings=crossings)
            freeze(path, report)
        freeze(ctx.out / "prefix_calibration.json.sha256", sha(path))
        if not ctx.protocol["retain_transient_native"]:
            for folder, *_ in items:
                ctx.cleanup(folder)
        return report


def replay_track_a_branch(folder, job, cfg):
    job = bund._native_job(job)
    aid = job["action"]
    result, events, raw = audit_v4.verify_v4(folder, job, backend.PRODUCTS)
    # audit.verify reconciles every ledger row. Preserve its maximum residual
    # in the compact receipt after the transient database is removed.
    frames = np.loadtxt(folder / "frames.csv", skiprows=1, delimiter=",", dtype=int)
    residual = int(np.abs(frames[:, 1] - frames[:, 3:6].sum(axis=1)).max())
    integrity_ok = (
        result["failed"] == residual == 0
        and not bund._forbidden_anomalies(result["anomalies"])
        and result["alive"] >= 0
        and result["outside"] >= 0
        and result["exits"] + result["alive"] + result["outside"] == len(job["rows"])
        and result["born"] + result["outside"] == len(job["rows"])
        and (result["alive"] > 0 or not result["anomalies"].get("partial"))
    )
    common.require(integrity_ok, f"Invalid Bund branch {folder}")
    clean = (
        integrity_ok
        and result["alive"] == 0
        and result["outside"] == 0
        and not any(result["anomalies"].values())
    )
    hits = real_v4._peace_hotel_hits(folder, job["hotel"])
    require(hits == 0, "Peace Hotel overlap")
    require(all(r["goal"] in geometry_v4.OUTER_EXITS_V4 for r in job["rows"]), "Non-peripheral exit")
    packet = real_v4.extract_public_packet_v4(folder, job)
    # Atomic per-arm files live above the transient native folder. The last
    # finisher sees every earlier arm, even under parallel replay and pruning.
    evidence = dict(seed=job["seed"], roster=job["prefix_roster_digest"],
                    trajectory=result["prefix_sha256"], packet=digest(packet))
    freeze(folder.parent / f"prefix_{aid}.json", evidence)
    require(all(read(path) == evidence for path in folder.parent.glob("prefix_u*.json")),
            "Bund pre-issue roster, trajectory or observation mismatch")
    stats = bund._measure_branch(folder, job, events, raw, cfg)
    rows = bund._facility_rows(job, events, stats, cfg)
    common.require(len(rows) == 31, "Missing Bund facilities")
    score = dict(
        margin=int(any(r["exceedance"] for r in rows)),
        J=result["travel_s"] + cfg["primary_terminal_s"] * (result["alive"] + result["outside"]),
        effective=real_v4._effective_v4(aid, stats, events, result["anomalies"], cfg),
    )
    core.signed_archive_outcome(
        core.BranchOutcome(**score, facility_summaries=rows), {"spillback_people": cfg["persistence_s"]}
    )
    # The SDK receipt omits seed and action. Bind the reconciled job and
    # verified products explicitly, retaining the original receipt hash.
    native = read(folder / "gate1_receipt.json")
    native.pop("snapshots")
    native.pop("states")
    native.update(
        seed=job["seed"],
        action=aid,
        population_sha256=digest(job["rows"]),
        max_mass_residual=residual,
        anomalies=result["anomalies"],
    )
    receipt = dict(
        receipt=native,
        process=read(folder / "gate1_process.json"),
        products=read(folder / "gate1_files.json"),
        job_sha256=digest(job),
    )
    verify_receipt(
        receipt, job["seed"], aid, job["simulation_threads"], job["population_sha256"], sys.platform
    )
    return (
        core.plain(score),
        receipt,
        core.plain(rows),
        dict(
            clean=clean,
            peace_hotel_hits=hits,
            outer_exits_only=True,
            prefix_roster_digest=job["prefix_roster_digest"],
            packet_sha256=evidence["packet"],
            prefix_sha256=native["prefix_sha256"],
            channel_diagnostics=real_v4.channel_diagnostics(events),
            alive=result["alive"],
            outside=result["outside"],
            anomalies=result["anomalies"],
            max_mass_residual=residual,
            surface=stats["surface"],
            control_counts=stats["control_counts"],
            queues=stats["queues"],
        ),
    )


def run_native(ctx, folder, job):
    return _run(folder, job)


def replay_task(ctx, folder, job, _):
    return replay_track_a_branch, (folder, job, ctx.adapter.capacity)


def _cell(ctx, folder, job):
    _run(folder, job)
    return replay_track_a_branch(folder, job, ctx.adapter.capacity)


def _batch(ctx, jobs):
    workers = min(len(jobs), ctx.workers)
    with ctx.driver.native_executor(workers) as pool:
        list(pool.map(lambda pair: _run(*pair), jobs))
    with ProcessPoolExecutor(max_workers=workers, mp_context=multiprocessing.get_context("spawn")) as pool:
        futures = [pool.submit(replay_track_a_branch, folder, job, ctx.adapter.capacity) for folder, job in jobs]
        return [future.result() for future in futures]


def driver():
    return core.SceneDriver(
        "bund_v4",
        build_bund_benchmark_task,
        hidden_truth_state,
        verify_receipt,
        bund.expected_facilities,
        _job,
        _batch,
        _cell,
        lambda n: core.executor(fuzimiao_wine, n),
        _prepare,
        _prefix,
        bund._operator,
        run_native=run_native,
        replay_task=replay_task,
    )


GATES = dict(all_candidate_actions=ACTIONS_V4[1:], u0_hard_rate_min=.35, opp_rate_range=[.30, .80],
             no_opp_rate_min=.20, regime0_u0_optimal_rate_min=.08, infeasible_all_actions_rate_min=.10,
             within_history_opp_switch_rate_min=.30, min_actions_with_exclusive_opp=2,
             best_fixed_measure_coverage_max=.78, switching_coverage_gain_min=.20)


def _state_record(doc, adapter, rule):
    outcomes = {}
    menu = {(ch, "rolling_flow") for ch in adapter.capacity["service_reference_60s"]}
    menu.update((ch + side, "spillback_people") for ch, _ in tuple(menu) for side in "01")
    menu.update((name, "density_duration_s") for name in adapter.capacity["grid_surfaces"])
    for aid in ACTIONS_V4:
        branch = core.outcome(doc, aid)
        rows = branch.facility_summaries
        require(len(rows) == 31 and all(r["grid_complete"] for r in rows)
                and {(r["facility"], r["metric"]) for r in rows} == menu, "Incomplete facility evidence")
        signed = core.signed_archive_outcome(
            core.BranchOutcome(**doc["scores"][aid], facility_summaries=rows), adapter.duration_thresholds)
        require(signed.margin == branch.margin and signed.facility_margins == branch.facility_margins,
                "Calibration margin mismatch")
        outcomes[aid] = rkhs_socp_v4.outcome(branch)
    base = outcomes["u0"]
    soft = {key for y in outcomes.values() for key in y.events if key.endswith("::rolling_flow")}
    pairs = {a: metrics.Pair.compare(base, outcomes[a], adapter.hurdles[a], soft) for a in ACTIONS_V4[1:]}
    return dict(history_id=doc["history_id"], state_id=doc["world_index"],
                u0_hard=bool(base.events.keys() - soft), u0_soft=bool(base.events.keys() & soft),
                feasible_actions=[a for a, pair in pairs.items() if pair.classify(rule)[0] == "C1"],
                action_costs={a: y.cost for a, y in outcomes.items()},
                risk_transfer_actions=[a for a, pair in pairs.items() if pair.worse])


def evaluate_gate_c(records, audits, action_band):
    report = diagnostics.evaluate_discrimination_gates(records, GATES)
    m, checks = report["metrics"], report["gate_checks"]
    fields = {"occupancy_1hz_summary", "density_summary", "crossing_time_s", "flow_imbalance", "last_finish_s"}
    branches = [r for group in audits for r in group.values()]
    coverage = sum(all(fields <= set(r.get("channel_diagnostics", {}).get(ch, {})) for ch in ("N", "S"))
                   for r in branches)
    checks.update(
        complete_panel=len(records) == len(audits) == 320 and all(set(g) == set(ACTIONS_V4) for g in audits)
        and len({r["history_id"] for r in records}) == 10
        and all(0 <= r["state_id"] < 32 for r in records),
        reversal=m["within_history_feas_reversal_rate"] >= .20 or m["within_history_cost_reversal_rate"] >= .30,
        primary_exclusive=all(m["exclusive_opp_counts"][a] > 0 for a in ("u2", "u3")),
        peace_hotel=all(r.get("peace_hotel_hits") == 0 for r in branches),
        outer_exits=all(r.get("outer_exits_only") is True for r in branches),
        identical_prefix=all(len({r.get(k) for r in group.values()}) == 1 and all(r.get(k) for r in group.values())
                             for group in audits for k in ("prefix_roster_digest", "prefix_sha256", "packet_sha256")),
        channel_diagnostics=coverage == 1920,
        action_band=all(common.DEFAULT_ACTION_BAND["min_safe_rate"] <= action_band.get(a, {}).get("safe_rate", -1) <= 1
                        for a in ACTIONS_V4[1:]))
    failed = [k for k, passed in checks.items() if not passed]
    return dict(report, passed=not failed, failed_gates=failed, states=len(records), branches=len(branches),
                channel_diagnostics_branches=coverage, action_band_audit=action_band)


def track_a_gate_cal(bank, out, histories, adapter, freeze_doc):
    """Read the calibration index and only its exact 10 x 32 signed score files."""
    require(bank.name == "bund_v4_ta_cal", "Expected v4 calibration archive")
    index = bank / "track_a_evaluation.json"
    source = sha(index)
    require(read(index.with_suffix(".json.sha256")) == source, "Changed calibration index")
    report = read(index)
    cal_preset = read(adapter.workspace / "config/experiments/presets/bund_v4_ta_cal.json")
    inputs = {k: value for k, value in core.provenance(adapter.workspace, cal_preset, 1).items()
              if k.endswith("_sha256")}
    require(all(report.get(k) == value for k, value in inputs.items()), "Changed calibration inputs")
    require(report["id"] == bank.name and report["seed_stream"] == "search" and report["orders"] == 1
            and report["pool_size"] == 32 and report["actions"] == 6 and report["model_sha256"] == MODEL_SHA
            and set(report["results"]) == set(histories) and len(histories) == 10, "Wrong calibration panel")
    rule = metrics.Rule(**freeze_doc["evaluation_system"]["modes"]["M-Mitig"])
    records, audits, scores = [], [], []
    for hid, h in histories.items():
        require(h["split"] == "calibration", "Non-calibration history")
        for wi in range(32):
            rel = f"scores/{hid}/o0/w{wi}.json"
            require(sha(bank / rel) == report["files"][rel], "Changed calibration score")
            doc = core.checked(read(bank / rel), "score_sha256")
            require(doc["history_id"] == hid and doc["split"] == "calibration" and doc["world_index"] == wi
                    and doc["order_index"] == 0 and doc["seed"] == h["search_seeds"][0]
                    and set(doc["scores"]) == set(ACTIONS_V4), "Unpaired calibration score")
            records.append(_state_record(doc, adapter, rule))
            audits.append(doc["zone_metrics"])
            scores.append(doc["scores"])
    band = core.action_band(scores, ACTIONS_V4)
    require(band == report["action_band_audit"], "Changed safe rates")
    gate = dict(evaluate_gate_c(records, audits, band), calibration_sha256=source, scene_id=TRACK_A_V4,
                states_sha256=digest(records), model_sha256=MODEL_SHA, inputs=inputs)
    with exclusive(out):
        path = out / "gate_c_report.json"
        freeze(path, gate)
        freeze(path.with_suffix(".json.sha256"), sha(path))
    return gate


def require_gate_c(base, root=None):
    path = base / "bund_v4_ta_gate_cal/gate_c_report.json"
    require(path.is_file() and read(path.with_suffix(".json.sha256")) == sha(path), "Missing or changed Gate C")
    gate = read(path)
    if root is not None:
        preset = read(root / "config/experiments/presets/bund_v4_ta_cal.json")
        current = core.provenance(root, preset, 1)
        require(gate["inputs"] == {k: value for k, value in current.items() if k.endswith("_sha256")},
                "Gate C inputs changed")
    require(gate["passed"] is True and not gate["failed_gates"] and gate["scene_id"] == TRACK_A_V4
            and gate["model_sha256"] == MODEL_SHA and gate["branches"] == 1920
            and gate["calibration_sha256"] == sha(base / "bund_v4_ta_cal/track_a_evaluation.json"),
            "Gate C failed or stale")
    return gate


def _freeze_v4(root):
    from ..track_a_v4_blind import _freeze
    return _freeze(root, read(root / "config/experiments/presets/bund_v4_ta_val_v4_search.json"))


def command(args, preset):
    root = args.workspace.resolve()
    base = (args.out or root / "native_banks").resolve()
    out = base / preset["id"]
    mode = preset["stage_mode"]
    require(mode != "track_a_gate5_release", "Gate 5 is closed")
    adapter = BundV4SceneAdapter(root)
    protocol = read(root / preset["protocol"])
    require(adapter.track_a_protocol == protocol and adapter.scene == read(root / preset["scene_config"])
            and adapter.capacity == read(root / preset["capacity_config"]), "Bund v4 configuration mismatch")
    enrolled = common.validate_and_enroll(read(root / preset["histories_file"]), protocol,
                                          active_splits=preset["active_splits"])
    geo = _geometry(root, preset, adapter)
    frozen = _freeze_v4(root)
    wine = sys.platform == "linux"
    threads = 1 if wine else preset.get("simulation_threads", THREADS)
    limit = 48 if wine else 1 if threads == 4 else MAX_WORKERS
    workers = args.workers if args.workers is not None else limit
    require((wine or threads in (4, THREADS)) and 1 <= workers <= limit, "Invalid v4 native capacity")
    histories = {h["id"]: h for h in enrolled["splits"]["calibration"]}
    if args.stage != "plan" and (preset["active_splits"] == ["validation"] or mode == "track_a_calibrate_models"):
        require_gate_c(base, root)
    if preset["id"] == "bund_v4_ta_val_v4_fill" and args.stage == "run":
        # A collector may live outside the bank, including on another host.
        # Accept its collect.json via --config, resolving the manifest locally.
        path = getattr(args, "config", None) or base.parent / preset["collector_report"]
        report = read(path)
        manifest = path.parent / "missing_cells_bund_v4.json"
        require(report["within_quota"] is True and report["search_stream_only"] is True
                and report["eval_order_leaks"] == report["cert_order_leaks"] == 0
                and report["manifest_sha256"] == sha(manifest) and len(read(manifest)) == report["missing"]
                and report["addendum_sha256"] == sha(root / "config/experiments/protocols/paper_b_v4_bund_v4_addendum.json")
                and report["registration_sha256"] == digest(read(base / "bund_v4_ta_val_search/cache_registration.json")),
                "Invalid or stale v4 fill manifest")
        preset = dict(preset, missing_cells_file=str(manifest.resolve()))
    if mode == "ood_6stair":
        checks = [bund._verify_ood_connectivity(geo["net"], h["demand"]["closed_stair"])
                  for h in enrolled["splits"]["ood"]]
        stairs = sorted({r["closed_stair"] for r in checks})
        require(stairs == protocol["special"]["ood"]["closed_stairs"], "Changed OOD closures")
        return dict(id=preset["id"], stage_mode=mode, ood_histories=len(checks), closed_stairs_verified=stairs,
                    all_detours_connected=all(r["all_connected"] for r in checks), included_in_main_denominator=False,
                    formal_benchmark_allowed=False, longest_mmdb_path=0, native_runs=0)
    if mode == "track_a_gate_cal":
        if args.stage == "plan":
            return dict(id=preset["id"], stage_mode=mode, states=320, branches=1920, longest_mmdb_path=0)
        require(args.stage == "evaluate", "Gate C requires evaluate")
        require(preset["calibration_archive"] == "native_banks/bund_v4_ta_cal", "Wrong calibration path")
        return track_a_gate_cal(base / "bund_v4_ta_cal", out, histories, adapter, frozen)
    if mode == "prefix_calibration":
        core.load_frozen_method_suite(root, preset["freeze_config"],
                                      expected_freeze_sha256=preset["expected_freeze_sha256"])
        ctx = core.Stage(root, out, preset, adapter.scene, protocol, histories, geo, {}, workers, threads,
                         adapter, driver())
        return prefix_calibration(args, ctx)
    result = core.command(args, preset, root, out, adapter.scene, protocol, enrolled, geo, {}, workers,
                          threads, adapter=adapter, driver=driver())
    if args.stage == "run" and preset["active_splits"] == ["validation"] and mode in (
            "track_a_bank", "track_a_ground_truth"):
        name = "track_a_evaluation.json" if mode == "track_a_bank" else "truth_evaluation.json"
        return dict(id=preset["id"], blind=True, index_sha256=sha(out / name))
    if args.stage == "run" and mode == "track_a_calibrate_models":
        result.update(freeze_addendum(root, base, histories, adapter, frozen))
    return result


def freeze_addendum(root, base, histories, adapter, frozen):
    """Stage 2c. Fit only the sealed calibration bank, after B1 and B5."""
    from ...analysis.v4_cal_radius import _history_rates, summarize_rates

    bank, models = base / "bund_v4_ta_cal", base / "bund_v4_ta_cal_models"
    gate = require_gate_c(base, root)
    index = core.archive(bank, "track_a_evaluation.json", ("pools", "scores", "truth_coverage"))
    spec = frozen["scenes"]["bund"]
    samples = {}
    for hid, history in sorted(histories.items()):
        pool = core.checked(read(bank / "pools" / f"{hid}.json"), "pool_sha256")
        require(history["split"] == pool["split"] == "calibration" and len(pool["pool"]["worlds"]) == 32,
                "Changed calibration pool")
        task = build_bund_benchmark_task(pool, history, adapter.scene, adapter.track_a_protocol, adapter,
                                         noise=.15, budget=96)
        samples[hid] = _history_rates(bank, task, adapter, spec["soft"])
    audit = summarize_rates(samples, 192)
    require(audit["grid_complete_cells"] == 1920, "Incomplete radius calibration")
    radius = audit.pop("calibrated_radius")
    audit.update(cal_evaluation_sha256=gate["calibration_sha256"],
                 prefix_calibration_sha256=index["prefix_calibration_sha256"],
                 b1_calibration_sha256=sha(models / "b1_calibration.json"),
                 b5_checkpoint_sha256=sha(models / "b5_bund_v4_track_a.pt"))
    search = read(root / "config/experiments/presets/bund_v4_ta_val_v4_search.json")
    path = root / search["addendum_config"]
    monitors = {k: spec[k] for k in ("soft", "hard_metrics", "facility_registry", "expected_monitor_count")}
    monitors.update(actions=list(adapter.actions), hurdles={a: adapter.hurdles[a] for a in adapter.actions[1:]})
    doc = dict(schema="paper_b_v4_bund_v4_addendum_v1", scene="bund_v4", scene_id=TRACK_A_V4,
               source_freeze_v2_sha256=sha(root / search["freeze_config"]), source_freeze_v1_sha256=core.EXPECTED,
               model_sha256=MODEL_SHA, calibrated_radius=radius, calibration_audit=audit,
               monitors_and_actions=monitors, calibration_policy="scene_cal_only_Q90_higher",
               holdout_blind_attestation=dict(bund_validation_or_truth_viewed=False, gate5_released_for_holdout=False))
    with exclusive(models):
        freeze(path, doc)
        binding = dict(expected_addendum_sha256=sha(path), calibration_sha256=gate["calibration_sha256"])
        freeze(models / "stage_2c.json", binding)
    return dict(binding, calibrated_radius=radius)

