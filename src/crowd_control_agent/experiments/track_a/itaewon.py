"""Seoul Itaewon v2.1 bindings for the formal Track A protocol."""

import sys
from collections import Counter, defaultdict
from concurrent.futures import ProcessPoolExecutor
from math import ceil, floor, isfinite
from pathlib import Path
from random import Random
from tempfile import gettempdir

from ...evaluation import urban_heldout_truth as scoring
from ...evaluation import urban_prefix_calibration as calibration
from ...methods.assessment.paper_b_v2.adapters.itaewon import (
    FEATURES,
    NATIVE_STATION_PULSES,
    V21,
    ItaewonSceneAdapter,
    issue_time_demands,
)
from ...orchestration import urban_wine
from ...orchestration.native_capacity import MAX_WORKERS, THREADS
from ...provenance import digest, freeze, read, sha
from ...simulation import resident_placement
from .. import calibration_v2_probe, urban_native_controls, versioned_native_inputs
from .. import native_dual_track_bank as bank
from .. import urban_prefix_calibration as prefixes
from ..urban_gate2_reversal import forecast_support
from . import phase3_core as core
from .common import require


def enroll(document, protocol, active_splits=("calibration", "validation")):
    require(
        protocol["draw_namespace"] == "paper_b_itaewon_dual_track_v2_1"
        and protocol["random_streams"] == {"search": 8, "label_certification": 5, "final_evaluation": 5},
        "Changed Itaewon stream design",
    )
    rows = document["histories"]
    historical = {
        seed
        for h in rows
        for k, v in h.items()
        if k.endswith("_seeds") or k == "history_seed"
        for seed in (v if isinstance(v, list) else [v])
    }
    splits = {k: [h for h in rows if h["split"] == k] for k in ("calibration", "validation")}
    require(
        {k: len(v) for k, v in splits.items()} == protocol["track_a"]["expected_split_counts"],
        "Wrong split counts",
    )
    registered = bank.enroll_native_dual_track(splits, protocol)["track_a"]
    streams = {r["id"]: r["streams"] for r in registered}
    fresh = [s for stream in streams.values() for seeds in stream.values() for s in seeds]
    require(
        len(set(fresh)) == len(fresh) and historical.isdisjoint(fresh),
        "Overlapping historical or formal seeds",
    )
    for split, histories in splits.items():
        splits[split] = [
            {
                **{k: v for k, v in h.items() if not k.endswith("_seeds")},
                **{role + "_seeds": seeds for role, seeds in streams[h["id"]].items()},
            }
            for h in histories
        ]
    return dict(
        splits=splits,
        enrolled=[r for r in registered if r["split"] in active_splits],
        stratum_counts={
            k: dict(Counter(r["source_stratum"] for r in registered if r["split"] == k))
            for k in active_splits
        },
    )


def hidden_truth_state(history, protocol, *, mode="drawn_in_forecast"):
    require(mode in ("drawn_in_forecast", "nominal"), "Unknown truth state mode")
    forecast = history["demand"]["future_forecast"]
    bounds = calibration.forecast_domain(protocol["feature_bounds"], forecast)
    stock, dwell, pulse, west, lateral = FEATURES
    if mode == "nominal":
        state = prefixes.state_at_forecast(history, round(sum(bounds[stock]) / 2), sum(bounds[dwell]) / 2)
    else:
        key = digest(
            dict(
                namespace=protocol["draw_namespace"],
                role="hidden_truth_state",
                history_id=history["id"],
                history_seed=history["history_seed"],
            )
        )
        rng = Random(int(key, 16))
        counts = [
            (n, ceil(n * bounds[west][0] - 1e-9), floor(n * bounds[west][1] + 1e-9))
            for n in range(ceil(bounds[pulse][0]), floor(bounds[pulse][1]) + 1)
        ]
        feasible = [r for r in counts if r[0] > 0 and r[1] <= r[2]]
        require(feasible, "No feasible integer pulse split")
        total, lo, hi = rng.choice(feasible)
        state = {
            pulse: total,
            west: rng.randint(lo, hi) / total,
            lateral: rng.uniform(*bounds[lateral]),
            stock: rng.randint(ceil(bounds[stock][0]), floor(bounds[stock][1])),
            dwell: rng.uniform(*bounds[dwell]),
        }
    require(
        not forecast_support(state, history) and all(lo <= state[k] <= hi for k, (lo, hi) in bounds.items()),
        "Hidden truth outside physical support",
    )
    return {k: state[k] for k in FEATURES}


def build_itaewon_benchmark_task(pool_doc, history, scene, protocol, adapter, *, noise, budget):
    demand, pre = issue_time_demands(history, allow_extra=True)
    return core.build_benchmark_task(
        pool_doc,
        history,
        scene,
        protocol,
        adapter,
        noise=noise,
        budget=budget,
        metadata={
            "track": "A",
            "sample_period_s": protocol["sample_period_s"],
            "macro_demand": demand,
            "macro_preissue": pre,
            "future_forecast": history["demand"]["future_forecast"],
            "station_arrival_contract": NATIVE_STATION_PULSES,
        },
    )


def _prepare(ctx):
    archive = ctx.path("native_archive")
    model = archive / "model/controls.mm"
    controls = read(archive / "release.json")
    layout = controls["layout"]
    require(
        sha(model) == read(model.parent / "build_files.json")[model.name]
        and layout["id"] == ctx.adapter.capacity["control_layout_id"]
        and controls["native_threads"] in (ctx.threads, THREADS)
        and ctx.preset["initial_resident_method"] == resident_placement.METHOD,
        "Invalid Itaewon controls",
    )
    versioned_native_inputs.verify_control_layout(ctx.root, ctx.scene, controls)
    scene = dict(ctx.scene, model=str(model), model_sha256=sha(model), simulation_threads=ctx.threads)
    evidence = dict(
        native_release_sha256=sha(archive / "release.json"),
        model_sha256=sha(model),
        worker_sha256=sha(resident_placement.WORKER),
    )
    ctx.layout.update(layout)
    ctx.geometry.update(scene=scene, placement=resident_placement.policy(model), sources=dict(evidence))
    freeze(ctx.out / "model_binding.json", evidence)
    if ctx.preset["stage_mode"] == "track_a_bank":
        # Reuse the versioned binding, calibrated physical scales, identifiability
        # gate and projected operators. Only the new hidden state drives the prefix.
        reg = bank._design(ctx.root, ctx.preset)
        release = ctx.path("prefix_archive") / "release.json"
        require(
            all(
                read(release.parent / name / "gate1_job.json")["simulation_threads"] == ctx.threads
                for name in read(release)["plans"]
            ),
            "Prefix calibration platform mismatch",
        )
        ctx.geometry["operators"] = {r["id"]: r["pool_spec"]["operator"] for r in reg["track_a"]}
        evidence.update(
            prefix_calibration_sha256=reg["sources"]["prefix_release"],
            prefix_records_sha256=reg["sources"]["prefix_records"],
            operator_sha256=digest(reg["operator"]),
        )
    return evidence


def _prefix(ctx, h):
    folder = ctx.scratch / "obs" / h["id"]
    state = hidden_truth_state(h, ctx.protocol, mode=ctx.preset["truth_state_mode"])
    job = prefixes.prefix_job(
        ctx.root, folder, ctx.geometry["scene"], ctx.protocol, h, state, h["history_seed"], ctx.layout
    )
    job["collection_role"] = "bank_public_prefix"
    placement = ctx.geometry["placement"]
    job = resident_placement.prepare_job(job, placement)
    bank._run_branch(folder, job, placement)
    prefixes.verify_prefix(
        folder, job, ctx.protocol["issue_s"], {r["id"] for r in ctx.scene["observations"]["public_sensors"]}
    )
    return read(folder / "observations.json")


def _job(ctx, hid, state, seed, aid):
    action = next(a for a in ctx.scene["actions"] if a["id"] == aid)
    return dict(history_id=hid, state=state, seed=seed, action=action)


def _run(ctx, folder, spec):
    h = ctx.histories[spec["history_id"]]
    job = urban_native_controls.branch_job(
        ctx.root,
        folder,
        ctx.geometry["scene"],
        ctx.protocol,
        h,
        dict(spec["state"], id="track_a"),
        spec["seed"],
        ctx.layout,
        spec["action"],
    )
    placement = ctx.geometry["placement"]
    job = resident_placement.prepare_job(job, placement)
    spec["population_sha256"] = job["roster_sha256"]
    receipt = bank._run_branch(folder, job, placement)
    receipt["action"] = spec["action"]["id"]
    return receipt


def _pair(receipt):
    return {
        k: receipt["resident_start"][k]
        for k in ("plan_sha256", "first_frame_positions_sha256", "cutoff_ids_sha256", "preissue_state_sha256")
    }


def _inputs(ctx, folder, specs, receipts):
    first = specs[0]
    h = ctx.histories[first["history_id"]]
    scene = dict(ctx.geometry["scene"], actions=[s["action"] for s in specs])
    inputs = (
        scene,
        ctx.protocol,
        None,
        ctx.layout,
        ctx.adapter.capacity,
        {h["id"]: {"state": first["state"]}},
        {"scoring": dict(scene["scoring"], facility_exceedance_summary=True)},
    )
    return folder, inputs, h, first["seed"], ctx.geometry["sources"], receipts, first.get("reference")


def _replay(item):
    folder, inputs, h, seed, source, receipts, reference = item
    group = scoring._score_group(
        folder, inputs, h, seed, source, branch_folder=folder, paired_reference=reference
    )
    paired = reference["resident"] if reference else _pair(receipts["u0"])
    require(
        group["paired_preissue"] is True and all(_pair(r) == paired for r in receipts.values()),
        "Unpaired native inputs",
    )
    result = {}
    for aid, receipt in receipts.items():
        fact = group["actions"][aid]
        safe, cost, effect = fact["space_safe"], fact["J_person_s"], fact["physical_effect"]
        safety = fact["safety"]
        expected = False if safety["worst"] is not None else True if safety["complete"] else None
        require(
            group["native_sources"][aid] == {k: receipt[k] for k in ("launch", "products")}
            and type(safe) is bool
            and safe is expected
            and isfinite(cost)
            and cost >= 0
            and type(effect) is bool
            and fact["control_checks"]
            and fact["max_mass_residual"] == 0
            and fact["initial_residents_unplaced_at_issue"]
            == receipt["resident_start"]["missing_at_issue"]
            == 0
            and receipt["resident_start"]["quality_passed"] is True,
            "Failed Itaewon native quality gate",
        )
        rows = calibration_v2_probe.facility_summary(fact)
        result[aid] = (
            dict(margin=int(not safe), J=cost, effective=effect),
            receipt,
            rows,
            {k: fact[k] for k in ("control_checks", "unserved_at_end", "detour_person_s")},
        )
    return result


def run_native(ctx, folder, job):
    return _run(ctx, folder, job)


def replay_task(ctx, folder, job, receipt):
    aid = job["action"]["id"]
    item = _inputs(ctx, folder.parent, [job], {aid: receipt})
    return _replay_cell, (item, aid, folder, job["history_id"], job["seed"], job["population_sha256"])


def _cell(ctx, folder, job):
    fn, args = replay_task(ctx, folder, job, run_native(ctx, folder, job))
    return fn(*args)


def _replay_cell(item, aid, folder, history_id, seed, population_sha256):
    result = _replay(item)[aid]
    receipt = result[1]
    if aid == "u0":
        measured = read(folder / "measurement.json")["measurement"]
        receipt["paired_reference"] = dict(
            history_id=history_id,
            seed=seed,
            roster_sha256=population_sha256,
            public_prefix_sha256=receipt["receipt"]["public_observation_sha256"],
            resident=_pair(receipt),
            **{k: measured[k] for k in ("completed_roster_ids", "distance_m_by_roster")},
        )
    return result


def _batch(ctx, jobs):
    groups = defaultdict(list)
    for folder, job in jobs:
        groups[folder.parent].append(job)
    # A pruned u0 cannot win, but its distance trace still defines the
    # same-roster detour cost of any surviving arm.
    extra = []
    for folder, specs in groups.items():
        if not any(j["action"]["id"] == "u0" for j in specs):
            specs.insert(0, dict(specs[0], action=ctx.scene["actions"][0]))
            extra.append(folder / "u0")
    work = [(folder / j["action"]["id"], j) for folder, specs in groups.items() for j in specs]
    with core.executor(urban_wine, ctx.workers) as pool:
        receipts = dict(zip((f for f, _ in work), pool.map(lambda pair: _run(ctx, *pair), work), strict=True))
    items = [
        _inputs(ctx, f, specs, {j["action"]["id"]: receipts[f / j["action"]["id"]] for j in specs})
        for f, specs in groups.items()
    ]
    with ProcessPoolExecutor(min(ctx.workers, len(items))) as pool:
        scored = dict(zip(groups, pool.map(_replay, items), strict=True))
    for folder in extra:
        for aid, (_, receipt, _, audit) in scored[folder.parent].items():
            audit["paired_u0_launch"] = receipts[folder]["launch"]
        ctx.cleanup(folder)
    return [scored[f.parent][f.name] for f, _ in jobs]


def expected_facilities(ctx):
    cap = ctx.adapter.capacity
    sections = cap["rolling_flow"]["sections"]
    return sorted(
        [
            (name, m)
            for name in (*sections, "north_t_junction")
            for m in ("density_people_m2", "low_speed_m_s")
        ]
        + [(name, "rolling_flow_people_min") for name in sections]
        + [
            (name, "spillback_people")
            for name in (
                "south_queue_beyond_boundary",
                "station_queue_beyond_boundary",
                "station_upstream_outside_domain",
            )
        ]
    )


def verify_receipt(receipt, seed, aid, threads, roster, platform):
    core.verify_process(receipt, seed, threads, platform)
    native = receipt["receipt"]
    require(
        receipt["action"] == aid
        and native["roster_sha256"] == roster
        and native["sqlite_quick_check"] == "ok"
        and native["max_mass_residual"] == native["exit_errors"] == 0
        and receipt["resident_start"]["quality_passed"] is True
        and receipt["resident_start"]["roster_sha256"] == roster,
        "Invalid Itaewon receipt",
    )


def _scratch(out):
    # Use the archive itself wherever the host permits a short path.
    if len(str(out)) <= 80:
        return out
    return Path(gettempdir()) / ("itw-" + digest(str(out))[:20])


def driver():
    return core.SceneDriver(
        "itaewon",
        build_itaewon_benchmark_task,
        hidden_truth_state,
        verify_receipt,
        expected_facilities,
        _job,
        _batch,
        _cell,
        lambda n: core.executor(urban_wine, n),
        _prepare,
        _prefix,
        lambda ctx, h: ctx.geometry["operators"][h["id"]],
        paired_cost=True,
        scratch_root=_scratch,
        run_native=run_native,
        replay_task=replay_task,
    )


def command(args, preset):
    root = args.workspace.resolve()
    out = ((args.out or root / "native_banks") / preset["id"]).resolve()
    scene, protocol, _ = versioned_native_inputs.read_design(root, preset)
    enrolled = enroll(read(root / preset["histories_file"]), protocol, preset["active_splits"])
    adapter = ItaewonSceneAdapter(root, scene_id=V21)
    adapter.scene, adapter.protocol, adapter.capacity = (
        scene,
        protocol,
        read(root / preset["capacity_config"]),
    )
    require(
        scene == read(root / "config/experiments/scenes/itaewon_mode_b_v2_1.json")
        and adapter.benchmark_identity()["capacity"] == digest(adapter.capacity)
        and adapter.benchmark_identity()["protocol"] == digest(protocol)
        and scene["id"] == V21,
        "Itaewon design mismatch",
    )
    wine = sys.platform == "linux"
    return core.command(
        args,
        preset,
        root,
        out,
        scene,
        protocol,
        enrolled,
        {},
        {},
        args.workers or (24 if wine else MAX_WORKERS),
        1 if wine else THREADS,
        adapter=adapter,
        driver=driver(),
    )
