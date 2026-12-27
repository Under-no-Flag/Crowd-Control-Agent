"""Shared Track A formal stages. Only Gate 5 joins decisions and validation outcomes."""

from __future__ import annotations

import multiprocessing
import os
import shutil
import sys
from collections import Counter, defaultdict
from collections.abc import Callable, Mapping
from concurrent.futures import Future, ProcessPoolExecutor, ThreadPoolExecutor, as_completed
from contextlib import ExitStack, contextmanager, nullcontext
from dataclasses import dataclass, fields, is_dataclass, replace
from inspect import signature
from itertools import product
from math import comb, erfc, sqrt
from pathlib import Path
from threading import Lock, Semaphore
from time import perf_counter

import numpy as np

from ...evaluation import monotone_certification as mcert
from ...evaluation import open_scene_metrics as metrics
from ...evaluation import urban_prefix_calibration as upc
from ...evaluation.urban_oracle_v2 import classify_panel_v2
from ...methods.assessment import paper_b_v2 as methods
from ...methods.assessment.paper_b_v2 import deep_ens
from ...methods.assessment.paper_b_v2.contracts import (
    BenchmarkTask,
    BranchOutcome,
    MethodDecision,
    ObservationPacket,
    SceneAdapterRegistry,
    WorldState,
)
from ...methods.assessment.paper_b_v2.interfaces import ObservationModel
from ...methods.assessment.paper_b_v2.physres_v3 import RESOLUTION_STATUSES
from ...methods.assessment.paper_b_v2.query_ledger import signed_archive_outcome
from ...methods.assessment.paper_b_v2.sampling import (
    maximin_latin_hypercube_worlds,
    normalize_features,
)
from ...observations.urban_compatibility import compatible_pool
from ...orchestration.native_capacity import MAX_WORKERS, THREADS, reserve_workers
from ...provenance import digest, exclusive, freeze, read, sha, write
from .common import DEFAULT_ACTION_BAND, check_mmdb_paths, require

FREEZE = "config/experiments/protocols/paper_b_primary_method_freeze.json"
EXPECTED = "21bb7728e2b52ed0a44e2e5d9e376a2a3247dae15aa9739a7b38a4e3a9d9d1a4"
_MAX_REPLAY_WORKERS = 16
BUDGETS = (96, 64, 48, 32, 24, 16, 12)
PRIMARY = "Ours-v3-hier"
CELL_FIELDS = ("noise_tag", "history_id", "world_index", "action", "seed")


def plain(obj):
    """Convert immutable method records (including mapping proxies) to JSON."""
    if is_dataclass(obj):
        return {f.name: plain(getattr(obj, f.name)) for f in fields(obj)}
    if isinstance(obj, Mapping):
        return {str(k): plain(v) for k, v in obj.items()}
    if isinstance(obj, (list, tuple)):
        return [plain(v) for v in obj]
    if isinstance(obj, (set, frozenset)):
        return sorted(map(plain, obj))
    if isinstance(obj, np.generic):
        return obj.item()
    if isinstance(obj, Path):
        return str(obj)
    return obj


def provenance(root, preset, threads):
    return {
        "formal_benchmark_allowed": preset.get("formal_benchmark_allowed", False),
        "platform": sys.platform,
        "simulation_threads": threads,
        "protocol_sha256": sha(root / preset["protocol"]),
        "histories_sha256": sha(root / preset["histories_file"]),
        "scene_sha256": sha(root / preset["scene_config"]),
        "capacity_sha256": sha(root / preset["capacity_config"]),
    }


def manifest(out, folders):
    return {
        p.relative_to(out).as_posix(): sha(p)
        for folder in folders
        for p in sorted((out / folder).rglob("*.json"))
    }


def seal_archive(out, name, report, folders):
    report["files"] = manifest(out, folders)
    freeze(out / name, report)
    freeze(out / (name + ".sha256"), sha(out / name))


def archive(out, name, folders):
    require(read(out / (name + ".sha256")) == sha(out / name), f"Changed {name}")
    report = read(out / name)
    require(report["files"] == manifest(out, folders), f"Changed evidence for {name}")
    return report


def add_signed(entry, aid, score, rows, adapter):
    signed = signed_archive_outcome(
        BranchOutcome(**score, facility_summaries=rows), adapter.duration_thresholds
    )
    entry.setdefault("signed_margin", {})[aid] = signed.margin
    entry.setdefault("facility_margins", {})[aid] = dict(signed.facility_margins)


def outcome(doc, aid):
    score = doc["scores"][aid]
    return BranchOutcome(
        doc["signed_margin"][aid],
        score["J"],
        aid != "u0" and bool(score["effective"]),
        doc["facility_margins"][aid],
        doc["facility_summaries"][aid],
    )


def action_band(rows, actions):
    result = {}
    for a in actions[1:]:
        safe = sum(r[a]["margin"] <= 0 for r in rows) / len(rows)
        rescue = sum(r[a]["margin"] <= 0 < r["u0"]["margin"] for r in rows) / len(rows)
        result[a] = {
            "safe_rate": safe,
            "rescue_rate": rescue,
            "passes_min_safe_rate": safe >= DEFAULT_ACTION_BAND["min_safe_rate"],
        }
    return result


def build_benchmark_task(
    pool_doc, history, scene, protocol, adapter, *, noise: float, budget: int, metadata=None
) -> BenchmarkTask:
    require(pool_doc["history_id"] == history["id"] and noise >= 0, "Pool identity/noise mismatch")
    suffix = "_clean" if noise == 0 else ""
    names = adapter.feature_names
    bounds = pool_doc["calibration"]["feature_bounds"]
    for k, (lo, hi) in bounds.items():
        require(
            adapter.feature_bounds[k][0] <= lo < hi <= adapter.feature_bounds[k][1], "Bad forecast domain"
        )
    packet = ObservationPacket(protocol["issue_s"], pool_doc["released_samples" + suffix], names, bounds)
    worlds = []
    for wi, row in enumerate(pool_doc["pool" + suffix]["worlds"]):
        features = {k: row["state"][k] for k in names}
        worlds.append(WorldState(wi, features, tuple(features.values()), row["distance"]))
    task = BenchmarkTask(
        adapter.scene_id,
        history["id"],
        adapter.actions,
        adapter.hurdles,
        float(protocol.get("special", {}).get("main_comparison", {}).get("epsilon_loss", 0.0)),
        float(protocol["tau_cond"]),
        packet,
        tuple(worlds),
        tuple(history["search_seeds"]),
        tuple(history["label_certification_seeds"]),
        budget,
        {
            "split": pool_doc["split"],
            "source_stratum": pool_doc["source_stratum"],
            "noise": noise,
            **(metadata or {}),
        },
    )
    SceneAdapterRegistry((adapter,)).for_task(task)
    return task


def load_frozen_method_suite(
    root,
    freeze_path,
    *,
    b1_cal_path=None,
    b5_checkpoint=None,
    include_b5=False,
    include_ablations=True,
    expected_freeze_sha256=EXPECTED,
    budgets=BUDGETS,
):
    path = Path(root) / freeze_path
    require(sha(path) == expected_freeze_sha256 == EXPECTED, "Method freeze SHA-256 mismatch")
    frozen_sources = {
        "physres_v3.py": "eb69b391067883c49cc818917f998370926e002cc498580e4e0efa297a1707be",
        "rkhs_socp.py": "fd50ba0021d3e7541debf00c27dba4f34a15a880c13b62ee5c3d29efb0c8e269",
    }
    for source, checksum in frozen_sources.items():
        require(sha(Path(methods.__file__).with_name(source)) == checksum, f"Changed frozen {source}")
    config = read(path)
    suite = [("u0", "status_quo", {}, False, (0,))]
    if b1_cal_path is not None:
        doc = read(Path(root) / b1_cal_path)
        doc["bands"] = {a: methods.FeedbackBand(**band) for a, band in doc["bands"].items()}
        suite.append(
            ("B1", "b1_smoothed_feedback", {"calibration": methods.B1Calibration(**doc)}, False, (0,))
        )
    suite.append(("B2", "b2_macro_rmpc", {}, False, (0,)))
    for label, mid in zip(
        ("B3", "B4", "B6", "B7"), ("b3_map_crn", "b4_cvar_saa", "b6_pure_cbo_sk", "b7_cocba_crn")
    ):
        suite.append((label, mid, {}, False, budgets))
    primary = config["primary_method"]
    for label, spec in {primary["label"]: primary, **config["fixed_references_and_ablations"]}.items():
        suite.append((label, spec["method_id"], spec["settings"], True, budgets))
    if include_ablations:
        suite.append(("Ours-v1-full", "ours_physres_active", {}, False, budgets))
        for i, key in enumerate(
            ("preprune", "physics_base", "active_search", "boundary_ocba", "early_veto", "confirmation"), 1
        ):
            suite.append((f"A{i}_wo_{key}", "ours_physres_active", {"enable_" + key: False}, False, budgets))
    if include_b5:
        require(b5_checkpoint is not None, "Missing B5 checkpoint")
        for label in ("B5", "B5+Cert"):
            suite.append(
                (
                    label,
                    "b5_pretrained_deep_ens",
                    {"checkpoint": b5_checkpoint, "enable_confirmation": label != "B5"},
                    False,
                    budgets,
                )
            )
    return suite


@dataclass(frozen=True)
class SceneDriver:
    """Scene-specific bindings. Native preparation runs only inside the archive lock."""

    tag: str
    build_benchmark_task: Callable
    hidden_truth_state: Callable
    verify_receipt: Callable
    expected_facilities: Callable
    job: Callable
    batch: Callable
    run_cell: Callable
    native_executor: Callable
    prepare: Callable | None = None
    prefix: Callable | None = None
    operator: Callable | None = None
    paired_cost: bool = False
    scratch_root: Callable = Path
    run_native: Callable | None = None
    replay_task: Callable | None = None
    _original_batch: Callable | None = None

    def __post_init__(self):
        # dataclasses.replace retains this binding when a caller overrides batch.
        if self._original_batch is None:
            object.__setattr__(self, "_original_batch", self.batch)


def _pin_replay_worker(cpus: tuple[int, ...]):
    if cpus and hasattr(os, "sched_setaffinity"):
        os.sched_setaffinity(0, cpus)


@contextmanager
def replay_executor(workers: int):
    cores = sorted(os.sched_getaffinity(0)) if hasattr(os, "sched_getaffinity") else []
    if len(cores) > workers:
        replay_cpus = tuple(cores[: len(cores) - workers])
        pool_size = min(_MAX_REPLAY_WORKERS, len(replay_cpus))
    else:
        replay_cpus = ()
        pool_size = min(_MAX_REPLAY_WORKERS, max(1, workers))
    with ProcessPoolExecutor(
        max_workers=pool_size,
        mp_context=multiprocessing.get_context("spawn"),
        initializer=_pin_replay_worker,
        initargs=(replay_cpus,),
    ) as pool:
        yield pool


def _replay_pool(ctx):
    if (
        sys.platform == "linux"
        and ctx.workers >= 4
        and ctx.driver.run_native is not None
        and ctx.driver.replay_task is not None
    ):
        return replay_executor(ctx.workers)
    return nullcontext()


def executor(wine, workers):
    if sys.platform == "linux":
        return wine.wine_executor(workers, slot_limit=workers)
    return windows_executor(workers)


@contextmanager
def windows_executor(workers):
    with reserve_workers(workers, THREADS), ThreadPoolExecutor(max_workers=workers) as pool:
        yield pool


def _empty_pool(pool, split, size):
    if pool.get("status") in ("severe_mismatch", "no_released_observation"):
        require(split == "validation" and len(pool["worlds"]) == 0, "Incomplete compatible pool")
        return True
    require(len(pool["worlds"]) == size, "Incomplete compatible pool")
    return False


def _rejection(doc):
    return dict(
        split=doc["split"],
        source_stratum=doc["source_stratum"],
        status="quality_rejected",
        failed_quality=["prefix_compatible"],
        regime=None,
        classification=None,
        pruning_ledger=None,
        pool_status=doc["pool"]["status"],
        pool_clean_status=doc["pool_clean"].get("status"),
        lambda_star=doc["pool"].get("lambda_star"),
        lambda_star_clean=doc["pool_clean"].get("lambda_star"),
    )


@dataclass
class Stage:
    root: Path
    out: Path
    preset: dict
    scene: dict
    protocol: dict
    histories: dict
    geometry: dict
    layout: dict
    workers: int
    threads: int
    adapter: object
    driver: SceneDriver

    @property
    def pool_size(self):
        return int(self.preset.get("pool_size_override") or self.protocol["pool_size"])

    def path(self, key):
        return self.root / self.preset[key]

    @property
    def budgets(self):
        return tuple(sorted(self.preset.get("budgets", BUDGETS), reverse=True))

    @property
    def tracks(self):
        return {f"n{round(n * 100):02}": n for n in self.preset.get("noise_tracks", [0.0, 0.15])}

    @property
    def prov(self):
        result = provenance(self.root, self.preset, self.threads)
        binding = self.out / "model_binding.json"
        if self.driver.prepare and binding.is_file():
            result["model_binding_sha256"] = sha(binding)
        return result

    def suite(self, plan=False):
        mode = self.preset["stage_mode"]
        b5 = mode in ("track_a_b5_eval", "track_a_gate5_release")
        b1 = self.preset.get("b1_calibration")
        if mode == "track_a_gate5_release":
            b1 = self.path("cal_models_archive") / "b1_calibration.json"
        if mode == "track_a_online_cache":
            require(b1 or self.preset.get("allow_skip_b1") is True, "Missing B1 calibration")
        suite = load_frozen_method_suite(
            self.root,
            self.preset.get("freeze_config", FREEZE),
            b1_cal_path=None if plan else b1,
            b5_checkpoint=self.preset.get("b5_checkpoint"),
            include_b5=b5,
            include_ablations=self.preset.get("include_ablations", True),
            expected_freeze_sha256=self.preset.get("expected_freeze_sha256", EXPECTED),
            budgets=self.budgets,
        )
        if plan and b1:
            suite.insert(1, ("B1", "b1_smoothed_feedback", {}, False, (0,)))
        return [s for s in suite if mode != "track_a_b5_eval" or s[0].startswith("B5")]

    def job(self, hid, state, seed, aid):
        return self.driver.job(self, hid, state, seed, aid)

    def cleanup(self, folder):
        if self.protocol["retain_transient_native"] is False and folder.is_dir():
            shutil.rmtree(folder)

    def batch(self, jobs):
        return self.driver.batch(self, jobs)

    @property
    def scratch(self):
        return self.driver.scratch_root(self.out)

    def temp(self, key):
        tag, hid, wi, aid, seed = key
        si = self.histories[hid]["search_seeds"].index(seed)
        return self.scratch / "t" / tag / hid / f"s{si}" / f"w{wi}" / aid

    def _pools(self, folder):
        for hid, h in self.histories.items():
            doc = read(folder / "pools" / (hid + ".json"))
            require(doc["split"] == h["split"] and "truth_state" not in doc, "Wrong bank split or truth leak")
            if "pool_sha256" in doc:
                checked(doc, "pool_sha256")
            noisy = _empty_pool(doc["pool"], h["split"], self.pool_size)
            clean = _empty_pool(doc["pool_clean"], h["split"], self.pool_size)
            # Certification uses the noisy bank, so its rejection applies to every track.
            skipped = {tag for tag, noise in self.tracks.items() if noisy or (noise == 0 and clean)}
            yield hid, doc, noisy, skipped

    def rejected_histories(self, folder):
        return sorted(hid for hid, _, noisy, _ in self._pools(folder) if noisy)

    def empty_pool_by_track(self, folder, tasks=None):
        skipped = {tag: [] for tag in self.tracks}
        for hid, _, _, tags in self._pools(folder):
            for tag in tags:
                skipped[tag].append(hid)
        if tasks is not None:
            expected = {(tag, hid) for tag, ids in skipped.items() for hid in self.histories if hid not in ids}
            require(set(tasks) == expected, "Task coverage differs from compatible pools")
        return {tag: sorted(ids) for tag, ids in skipped.items()}

    def tasks(self, folder):
        tasks = {}
        for hid, doc, _, skipped in self._pools(folder):
            h = self.histories[hid]
            for tag, noise in self.tracks.items():
                if tag in skipped:
                    continue
                task = self.driver.build_benchmark_task(
                    doc, h, self.scene, self.protocol, self.adapter, noise=noise, budget=0
                )
                require(len(task.pool) == self.pool_size, "Wrong pool size")
                tasks[tag, hid] = task
        return tasks


def classify_bank_panel(pooled, task, adapter):
    action_ids, hurdles = task.actions, task.hurdles
    verification = {}
    for aid in action_ids[1:]:
        eligible = [
            wi
            for wi, row in pooled.items()
            if row[aid]["margin"] <= 0
            and row[aid]["effective"]
            and (row["u0"]["margin"] > 0 or row["u0"]["J"] - row[aid]["J"] > hurdles[aid])
        ]
        rule = adapter.build_verification_rule(task, aid, eligible)
        if rule:
            verification[aid] = rule["covered_world_ids"]
    return classify_panel_v2(
        pooled,
        action_ids,
        hurdles,
        task.centre.world_id,
        verification,
        task.tau_cond,
        expected_worlds=len(task.pool),
    )


def truth_facts(ctx, folder, hid, state_hash, platform, threads):
    seeds = ctx.histories[hid]["final_evaluation_seeds"]
    actions = ctx.adapter.actions
    branches = {a: [] for a in actions}
    paired = {}
    expected = ctx.driver.expected_facilities(ctx)
    for oi, seed in enumerate(seeds):
        doc = checked(read(folder / "truth_scores" / hid / f"o{oi}.json"), "order_sha256")
        require(
            doc["seed"] == seed
            and doc["history_id"] == hid
            and doc["truth_state_sha256"] == state_hash
            and doc["platform"] == platform
            and doc["simulation_threads"] == threads
            and set(doc["scores"]) == set(actions),
            "Changed truth order",
        )
        paired[seed] = {}
        for a in actions:
            ctx.driver.verify_receipt(doc["receipts"][a], seed, a, threads, doc["roster_sha256"][a], platform)
            row = paired[seed][a] = outcome(doc, a)
            records = doc["facility_summaries"][a]
            require(
                sorted((r["facility"], r["metric"]) for r in records) == expected,
                "Incomplete facility menu",
            )
            require(
                all(r["grid_complete"] for r in records) or any(r["exceedance"] for r in records),
                "Indeterminate truth branch safety",
            )
            branches[a].append(
                metrics.NativeOrderV2(
                    seed, doc["roster_sha256"][a], tuple(records), row.J, a != "u0" and row.effective
                )
            )
    return metrics.paired_facts_v2(branches, seeds, expected_facilities=expected), paired


_STAGE_BATCH = Stage.batch


@contextmanager
def _group_stream(ctx):
    driver = ctx.driver
    if getattr(ctx.batch, "__func__", None) is not _STAGE_BATCH or driver.batch is not driver._original_batch:
        yield None
        return
    with _replay_pool(ctx) as replay_pool, ExitStack() as stack:
        if replay_pool is None:
            yield None
            return
        # Only coordinators wait on futures. Open native slots lazily on a partial resume.
        lock = Lock()
        native_pool = None
        # Bound live rosters while keeping a second wave ready during replay.
        with ThreadPoolExecutor(max_workers=2 * ctx.workers) as callers:

            def submit(spec):
                nonlocal native_pool
                with lock:
                    if native_pool is None:
                        native_pool = stack.enter_context(driver.native_executor(ctx.workers))
                return callers.submit(_run_group, ctx, spec, native_pool, replay_pool)

            yield submit


def _group_jobs(ctx, spec):
    parent, hid, state, seed, arms = spec
    return [(parent / a, ctx.job(hid, state, seed, a)) for a in arms]


def _run_group(ctx, spec, native_pool, replay_pool):
    driver = ctx.driver
    jobs = _group_jobs(ctx, spec)
    work = dict(jobs)
    baseline = spec[0] / "u0" if driver.paired_cost else None
    extra = driver.paired_cost and baseline not in work
    if extra:
        work = {baseline: dict(jobs[0][1], action=ctx.scene["actions"][0]), **work}
    native = {f: native_pool.submit(driver.run_native, ctx, f, j) for f, j in work.items()}

    def replay(folder, receipt):
        fn, args = driver.replay_task(ctx, folder, work[folder], receipt)
        return replay_pool.submit(fn, *args)

    # Itaewon needs the baseline distance trace even after u0 becomes unsafe.
    if driver.paired_cost:
        u0_native = native.pop(baseline).result()
        score, receipt, rows, audit = replay(baseline, u0_native).result()
        receipt = receipt.copy()
        reference = receipt.pop("paired_reference")
        base_result = score, receipt, rows, audit
    pending = {future: folder for folder, future in native.items()}
    replays = {}
    for future in as_completed(pending):
        folder = pending[future]
        receipt = future.result()
        if driver.paired_cost:
            work[folder]["reference"] = reference
        replays[folder] = replay(folder, receipt)
    results = []
    for folder, job in jobs:
        result = base_result if folder == baseline else replays[folder].result()
        if extra:
            result[3]["paired_u0_launch"] = u0_native["launch"]
        results.append(((folder, job), result))
    return results, tuple(work)


def _groups(ctx, specs, submit):
    """Yield completed groups in arm order. The caller freezes each before cleanup."""
    if not specs:
        return
    if submit is None:
        jobs = [pair for spec in specs.values() for pair in _group_jobs(ctx, spec)]
        pairs = iter(list(zip(jobs, ctx.batch(jobs), strict=True)))
        for key, spec in specs.items():
            yield key, [next(pairs) for _ in spec[-1]]
        for folder, _ in jobs:
            ctx.cleanup(folder)
        return
    futures = {submit(spec): key for key, spec in specs.items()}
    for future in as_completed(futures):
        pairs, folders = future.result()
        yield futures.pop(future), pairs
        for folder in folders:
            ctx.cleanup(folder)


def ground_truth(ctx):
    states, reports = {}, {}
    pending = []
    mode = ctx.preset["truth_state_mode"]
    freeze(ctx.out / "registration.json", {**ctx.prov, "truth_state_mode": mode})
    for hid, h in ctx.histories.items():
        state = ctx.driver.hidden_truth_state(h, ctx.protocol, mode=mode)
        states[hid] = digest(state)
        for oi, seed in enumerate(h["final_evaluation_seeds"]):
            path = ctx.out / "truth_scores" / hid / f"o{oi}.json"
            if path.exists():
                checked(read(path), "order_sha256")
                continue
            pending.append((hid, oi, seed, state))

    orders_per_batch = max(1, ctx.workers // len(ctx.adapter.actions))
    progress_lock = Lock()
    done = 0
    with _group_stream(ctx) if pending else nullcontext() as submit:
        if submit:
            pending.reverse()
        step = len(pending) if submit else orders_per_batch
        for start in range(0, len(pending), step):
            specs = {
                (hid, oi, seed): (ctx.scratch / "b" / hid / f"o{oi}", hid, state, seed, ctx.adapter.actions)
                for hid, oi, seed, state in pending[start : start + step]
            }
            for (hid, oi, seed), paired in _groups(ctx, specs, submit):
                path = ctx.out / "truth_scores" / hid / f"o{oi}.json"
                doc = {
                    "history_id": hid,
                    "seed": seed,
                    "truth_state_sha256": states[hid],
                    "platform": sys.platform,
                    "simulation_threads": ctx.threads,
                    "scores": {},
                    "receipts": {},
                    "facility_summaries": {},
                    "roster_sha256": {},
                    "zone_metrics": {},
                }
                for (_, job), (score, receipt, rows, audit) in paired:
                    a = job["action"]["id"]
                    add_signed(doc, a, score, rows, ctx.adapter)
                    doc["scores"][a], doc["receipts"][a] = score, receipt
                    doc["facility_summaries"][a], doc["zone_metrics"][a] = rows, audit
                    doc["roster_sha256"][a] = job["population_sha256"]
                require(len(set(doc["roster_sha256"].values())) == 1, "Mispaired truth roster")
                doc["signed_margins"] = doc["signed_margin"]
                freeze(path, sealed(doc, "order_sha256"))
                with progress_lock:
                    done += 1
                    if done % orders_per_batch == 0 or done == len(pending):
                        print(
                            f"=== TRACK_A_TRUTH_BATCH done={done}/{len(pending)} ===",
                            file=sys.stderr,
                            flush=True,
                        )

    for hid in ctx.histories:
        facts, _ = truth_facts(ctx, ctx.out, hid, states[hid], sys.platform, ctx.threads)
        reports[hid] = {
            "truth_state_sha256": states[hid],
            "expected_facilities": ctx.driver.expected_facilities(ctx),
            "facts_summary": {
                a: {"cost": f.cost, "violated": f.safety.violated, "effective": f.effective}
                for a, f in facts.items()
            },
        }
    report = dict(
        **ctx.prov,
        truth_state_mode=mode,
        sealed_for_final_evaluation_only=True,
        streams_used="final_evaluation",
        truth_states_sha256=digest(states),
        results=reports,
    )
    seal_archive(ctx.out, "truth_evaluation.json", report, ("truth_scores",))
    return report


def calibrate(ctx):
    bank = ctx.path("calibration_archive")
    report = archive(bank, "track_a_evaluation.json", ("pools", "scores", "truth_coverage"))
    require(
        len(ctx.histories) == 10
        and set(ctx.histories) == set(report["results"])
        and all(h["split"] == "calibration" for h in ctx.histories.values())
        and report["seed_stream"] == "search"
        and report.get("pool_size", ctx.pool_size) == ctx.pool_size
        and report["orders"] == 1,
        "Require ten calibration histories",
    )
    tasks = ctx.tasks(bank)
    feedback, training = [], []
    for wi, hid in product(range(ctx.pool_size), sorted(ctx.histories)):
        task = tasks["n15", hid]
        doc = read(bank / "scores" / hid / "o0" / f"w{wi}.json")
        require(
            doc["split"] == "calibration"
            and doc["history_id"] == hid
            and doc["world_index"] == wi
            and doc["seed"] == task.search_seeds[0]
            and doc["state"] == task.pool[wi].features,
            "Invalid calibration branch",
        )
        rows = {a: outcome(doc, a) for a in task.actions}
        feedback.append(methods.FeedbackCalibrationRecord(task, "u0", rows))
        training.extend(
            methods.DeepEnsCalibrationRecord(task, wi, a, doc["seed"], rows[a]) for a in task.actions
        )
    source = sha(bank / "track_a_evaluation.json")
    if ctx.preset["fit_b1"]:
        model = methods.fit_b1_calibration(ctx.adapter, feedback)
        path = ctx.out / "b1_calibration.json"
        freeze(path, plain(model))
        freeze(
            ctx.out / "b1_receipt.json",
            {"sha256": sha(path), "records": len(feedback), "bank_sha256": source},
        )
    if ctx.preset["train_b5"]:
        path = ctx.out / f"b5_{ctx.driver.tag}_track_a.pt"
        receipt = ctx.out / "b5_training_receipt.json"
        if receipt.exists():
            prev = read(receipt)
            require(
                prev["checkpoint_sha256"] == sha(path)
                and prev["bank_sha256"] == source
                and prev["seed"] == ctx.preset["b5_seed"]
                and prev["max_training_runs"] == ctx.preset["max_training_runs"],
                "Changed B5 training",
            )
        else:
            require(not path.exists(), "Unregistered B5 checkpoint")
            record = methods.train_b5_deep_ensemble(
                training,
                path,
                adapter=ctx.adapter,
                max_training_runs=ctx.preset["max_training_runs"],
                epochs=100,
                width=64,
                learning_rate=0.003,
                seed=ctx.preset["b5_seed"],
            )
            freeze(receipt, dict(record, bank_sha256=source))
    return {"calibration_pairs": len(feedback), "bank_sha256": source}


class _CacheMissError(LookupError):
    pass


def checked(doc, field):
    expected = doc[field]
    require(expected == digest({k: v for k, v in doc.items() if k != field}), f"Invalid {field}")
    return doc


def sealed(doc, field):
    return {**doc, field: digest(doc)}


def cell_path(out, key):
    tag, hid, wi, aid, seed = key
    return out / "cache" / tag / hid / f"s{seed}" / f"w{wi}_{aid}.json"


def cell_dict(key):
    return dict(zip(CELL_FIELDS, key, strict=True))


def cache_result(doc):
    score = doc["score"]
    return BranchOutcome(
        doc["signed_margin"],
        score["J"],
        doc["action"] != "u0" and bool(score["effective"]),
        doc["facility_margins"],
        doc["facility_summaries"],
    )


class CacheOnlyBackend:
    """The cache registration belongs to the simulation host, even for local replay."""

    replay_executor = None

    def __init__(self, ctx, tasks, *, create=False):
        self.ctx, self.tasks = ctx, tasks
        self.lock = Lock()
        self.memory, self.inflight = {}, {}
        self.missing = set()
        self.hits = 0
        self.created = 0
        self.pools_hash = digest(manifest(ctx.path("val_bank_archive"), ("pools",)))
        path = ctx.out / "cache_registration.json"
        spec = {**ctx.prov, "pools_sha256": self.pools_hash, "formal_benchmark_allowed": True}
        if create:
            # The simulation registration contains no labels or validation outcomes.
            bank_registration = ctx.path("val_bank_archive") / "bank_registration.json"
            if bank_registration.exists():
                bank = read(bank_registration)
                require(
                    all(bank[k] == v for k, v in ctx.prov.items() if k != "formal_benchmark_allowed")
                    and bank["formal_benchmark_allowed"] is True
                    and bank["seed_stream"] == "label_certification",
                    "Search and validation platform or registration mismatch",
                )
            freeze(path, spec)
        self.registration = read(path)
        require(
            all(
                self.registration[k] == v
                for k, v in spec.items()
                if k not in ("platform", "simulation_threads")
            ),
            "Stale cache registration",
        )
        self.binding = digest(self.registration)

    def validate(self, key):
        tag, hid, wi, a, seed = key
        task = self.tasks.get((tag, hid))
        require(
            task is not None
            and type(wi) is int
            and 0 <= wi < len(task.pool)
            and a in task.actions
            and type(seed) is int
            and seed in task.search_seeds,
            f"Invalid search cell or seed leak {key}",
        )

    def load(self, key):
        self.validate(key)
        path = cell_path(self.ctx.out, key)
        if not path.exists():
            return None
        doc = checked(read(path), "cell_sha256")
        require(
            doc["registration"] == self.binding
            and all(doc[k] == v for k, v in cell_dict(key).items())
            and all(doc[k] == self.registration[k] for k in ("platform", "simulation_threads")),
            "Cache platform or cell mismatch",
        )
        self.ctx.driver.verify_receipt(
            doc["receipt"], key[4], key[3], doc["simulation_threads"], doc["roster_sha256"], doc["platform"]
        )
        return doc

    def submit(self, key):
        self.missing.add(key)
        raise _CacheMissError(key)

    def get(self, key):
        self.validate(key)
        owner = False
        with self.lock:
            if key in self.memory:
                self.hits += 1
                return self.memory[key]
            if key in self.inflight:
                self.hits += 1
                future = self.inflight[key]
            else:
                doc = self.load(key)
                if doc is not None:
                    self.memory[key] = doc
                    self.hits += 1
                    return doc
                owner = self.replay_executor is not None
                future = self.inflight[key] = Future() if owner else self.submit(key)
                self.created += 1
        if owner:
            try:
                doc = self.run_split(key)
                with self.lock:
                    self.memory[key] = doc
                future.set_result(doc)
                return doc
            except BaseException as exc:
                future.set_exception(exc)
                raise
            finally:
                with self.lock:
                    self.inflight.pop(key, None)
        if self.replay_executor is not None:
            return future.result()
        doc = future.result()
        with self.lock:
            self.memory[key] = doc
            self.inflight.pop(key, None)
        return doc


class DiskCachedNativeBackend(CacheOnlyBackend):
    def __init__(self, ctx, tasks, executor, replay_executor=None):
        super().__init__(ctx, tasks, create=True)
        self.executor = executor
        if replay_executor is not None and ctx.driver.run_native is not None and ctx.driver.replay_task is not None:
            self.replay_executor = replay_executor

    def prepare(self, key):
        tag, hid, wi, a, seed = key
        state = dict(self.tasks[tag, hid].pool[wi].features)
        return self.ctx.temp(key), self.ctx.job(hid, state, seed, a)

    def save(self, key, job, replay):
        score, receipt, rows, _ = replay
        times = receipt["process"]
        wall = (times["finished_unix_ns"] - times["started_unix_ns"]) / 1e9
        signed = signed_archive_outcome(
            BranchOutcome(**score, facility_summaries=rows), self.ctx.adapter.duration_thresholds
        )
        doc = sealed(
            dict(
                **cell_dict(key),
                registration=self.binding,
                platform=sys.platform,
                simulation_threads=self.ctx.threads,
                sim_wall_s=wall,
                score=score,
                signed_margin=signed.margin,
                facility_margins=dict(signed.facility_margins),
                facility_summaries=rows,
                receipt=receipt,
                roster_sha256=job["population_sha256"],
            ),
            "cell_sha256",
        )
        freeze(cell_path(self.ctx.out, key), doc)
        self.ctx.cleanup(self.ctx.temp(key))
        return doc

    def get(self, key):
        self.validate(key)
        if self.ctx.driver.paired_cost and key[3] != "u0":
            # Only the scorer reads the paired trajectory. Methods must still
            # purchase u0 explicitly to access its outcome.
            super().get((*key[:3], "u0", key[4]))
        return super().get(key)

    def _prepare_cell(self, key):
        folder, job = self.prepare(key)
        if self.ctx.driver.paired_cost and key[3] != "u0":
            baseline = self.load((*key[:3], "u0", key[4]))
            job["reference"] = baseline["receipt"]["paired_reference"]
        return folder, job

    def run_split(self, key):
        folder, job = self._prepare_cell(key)
        driver = self.ctx.driver
        native = self.executor.submit(driver.run_native, self.ctx, folder, job).result()
        fn, args = driver.replay_task(self.ctx, folder, job, native)
        replay = self.replay_executor.submit(fn, *args).result()
        return self.save(key, job, replay)

    def run_cell(self, key):
        folder, job = self._prepare_cell(key)
        return self.save(key, job, self.ctx.driver.run_cell(self.ctx, folder, job))

    def submit(self, key):
        return self.executor.submit(self.run_cell, key)


def fill(ctx, tasks):
    with _replay_pool(ctx) as replay_pool:
        backend = DiskCachedNativeBackend(ctx, tasks, None, replay_executor=replay_pool)
        return _fill(ctx, backend)


def _fill(ctx, backend):
    keys = set()
    for row in read(ctx.path("missing_cells_file")):
        require(set(row) == set(CELL_FIELDS), "Invalid miss manifest")
        key = tuple(row[k] for k in CELL_FIELDS)
        if backend.load(key) is None:
            keys.add(key)
    pending = sorted(keys)
    if pending and (ctx.driver.paired_cost or backend.replay_executor is not None):
        callers_count = ctx.workers + (_MAX_REPLAY_WORKERS if backend.replay_executor is not None else 0)
        with ctx.driver.native_executor(ctx.workers) as pool, ThreadPoolExecutor(callers_count) as callers:
            backend.executor = pool
            list(callers.map(backend.get, pending))
        result = {"filled": len(pending)}
        if ctx.driver.paired_cost:
            result["new_branches"] = backend.created
        return result
    for i in range(0, len(pending), ctx.workers):
        batch = pending[i : i + ctx.workers]
        jobs = [backend.prepare(k) for k in batch]
        for key, (_, job), replay in zip(batch, jobs, ctx.batch(jobs), strict=True):
            backend.save(key, job, replay)
    return {"filled": len(pending)}


class _CachedMacroAdapter:
    """Share frozen macro outcomes within one online run, independently of paid queries."""

    def __init__(self, adapter, tasks, max_concurrent_misses=1):
        if type(max_concurrent_misses) is not int or max_concurrent_misses < 1:
            raise ValueError("max_concurrent_misses must be a positive integer")
        self._adapter = adapter._adapter if isinstance(adapter, _CachedMacroAdapter) else adapter
        self._tasks = {self._task_key(task): task for task in tasks}
        self._by_pool = defaultdict(list)
        for key in self._tasks:
            self._by_pool[key[:2]].append(key)
        self._lock = Lock()
        self._values = {}
        self._inflight = {}
        # Bound Python rollouts so native launch threads can still acquire the GIL.
        self._compute = Semaphore(max_concurrent_misses)

    def __getattr__(self, name):
        return getattr(self._adapter, name)

    # Runtime protocol checks use static attribute lookup on Python 3.12.
    scene_id = property(lambda self: self._adapter.scene_id)
    actions = property(lambda self: self._adapter.actions)
    hurdles = property(lambda self: self._adapter.hurdles)
    feature_names = property(lambda self: self._adapter.feature_names)
    feature_bounds = property(lambda self: self._adapter.feature_bounds)

    def extract_feedback_signals(self, *args, **kwargs):
        return self._adapter.extract_feedback_signals(*args, **kwargs)

    def build_verification_rule(self, *args, **kwargs):
        return self._adapter.build_verification_rule(*args, **kwargs)

    @staticmethod
    def _task_key(task):
        return (
            id(task.pool), id(task.observation), id(task.metadata), id(task.hurdles),
            task.scene_id, task.history_id, task.actions, task.epsilon_loss,
            task.tau_cond, task.search_seeds,
        )

    def _registered_key(self, task):
        key = self._task_key(task)
        base = self._tasks.get(key)
        if (base is not None and task.pool is base.pool and task.observation is base.observation
                and task.metadata is base.metadata and task.hurdles is base.hurdles):
            return key
        # replace() re-freezes both mappings in BenchmarkTask.__post_init__.
        # Only accept a public copy with one unambiguous registration.
        match = None
        if not task.certification_seeds:
            for candidate in self._by_pool.get(key[:2], ()):
                base = self._tasks[candidate]
                if (key[4:] == candidate[4:] and task.metadata == base.metadata
                        and task.hurdles == base.hurdles):
                    if match is not None:
                        return None
                    match = candidate
        return match

    def predict_macro(self, task, world, action):
        if (not isinstance(task, BenchmarkTask) or not isinstance(world, WorldState)
                or type(world.world_id) is not int or not isinstance(action, str)
                or not isinstance(world.feature_vector, tuple)):
            return self._adapter.predict_macro(task, world, action)
        try:
            task_key = self._registered_key(task)
            key = (task_key, world.world_id, tuple(world.features.items()), world.distance, action)
            hash(key)
        except TypeError:
            task_key = None
        if task_key is None:
            return self._adapter.predict_macro(task, world, action)

        with self._lock:
            if key in self._values:
                return self._values[key]
            fut = self._inflight.get(key)
            owner = fut is None
            if owner:
                fut = self._inflight[key] = Future()
        if not owner:
            return fut.result()
        try:
            with self._compute:
                result = self._adapter.predict_macro(task, world, action)
        except BaseException as exc:
            with self._lock:
                del self._inflight[key]
            fut.set_exception(exc)
            raise
        with self._lock:
            self._values[key] = result
            del self._inflight[key]
        fut.set_result(result)
        return result


def run_decision(ctx, backend, tag, task, spec, budget, worker, *, adapter=None, registry=methods):
    active = ctx.adapter if adapter is None else adapter
    _, mid, settings, needs_obs, _ = spec
    settings = dict(settings)
    # The complete registration is retained for offline audits only.
    public = replace(task, budget=budget, certification_seeds=())
    if needs_obs:
        settings["obs_model"] = ObservationModel(tuple(active.verifiable_feature_hints(public)))
    if worker is not None:
        settings.update(checkpoint=ctx.path("b5_checkpoint"), replay_worker=worker)
    paid, cells = [], []
    waiting = 0.0

    def query(hid, wi, aid, seed):
        nonlocal waiting
        start = perf_counter()
        require(hid == task.history_id and seed in public.search_seeds, "Search stream violation")
        doc = backend.get((tag, hid, wi, aid, seed))
        waiting += perf_counter() - start
        paid.append((wi, aid, seed))
        cells.append(doc)
        return cache_result(doc)

    decision = registry.run_method(mid, public, active, query, **settings)
    require(len(paid) == len(set(paid)) == decision.queries_used <= budget, "Paid ledger mismatch")
    return {
        "history_id": task.history_id,
        "budget": budget,
        "decision": plain(decision),
        "queries_used": len(paid),
        "first_counterexample": decision.first_counterexample,
        "solver_wall_s": max(0.0, decision.wall_s - waiting),
        "sim_wall_s": sum(d["sim_wall_s"] for d in cells),
        "paid_keys": paid,
        "cell_hashes": [d["cell_sha256"] for d in cells],
        "eval_order_leaks": 0,
        "cert_order_leaks": 0,
        "search_stream_only": True,
    }


def seal_path(out, tag, label):
    return out / "seals" / tag / (label + ".seal.json")


def online(ctx, tasks):
    skipped = ctx.empty_pool_by_track(ctx.path("val_bank_archive"), tasks)
    b5 = ctx.preset["stage_mode"] == "track_a_b5_eval"
    readonly = b5 or ctx.preset.get("cache_only", False)
    suite = ctx.suite()
    macro_adapter = _CachedMacroAdapter(ctx.adapter, tasks.values())
    # Legacy decision hooks accept only the original seven positional arguments.
    # Check once before dispatch so a TypeError inside a method is never retried.
    options = {"adapter": macro_adapter}
    try:
        signature(run_decision).bind_partial(**options)
    except TypeError:
        options = {}
    rows = defaultdict(list)
    with (
        nullcontext() if readonly else _replay_pool(ctx) as replay_pool,
        nullcontext() if readonly else ctx.driver.native_executor(ctx.workers) as executor,
        deep_ens._AlphaposeWorker() if b5 else nullcontext() as worker,
    ):
        backend = CacheOnlyBackend(ctx, tasks) if readonly else DiskCachedNativeBackend(
            ctx, tasks, executor, replay_executor=replay_pool
        )

        def one(item):
            tag, task, spec = item
            result = []
            for budget in spec[-1]:
                try:
                    row = run_decision(ctx, backend, tag, task, spec, budget, worker, **options)
                except _CacheMissError:
                    continue
                result.append(((tag, spec[0]), row))
            return result

        if b5:
            work = [(tag, task, spec) for (tag, _), task in tasks.items() for spec in suite]
            limit = 1
        else:
            # Start heavier histories first in each method pass. Only callers wait on shared cells.
            histories = list(reversed(tasks.items()))
            ordered_suite = sorted(suite, key=lambda spec: spec[1] == "b2_macro_rmpc")
            work = [(tag, task, spec) for spec in ordered_suite for (tag, _), task in histories]
            limit = min(len(work), max(64, ctx.workers * 4))
        with ThreadPoolExecutor(max_workers=max(1, limit)) as pool:
            for batch in pool.map(one, work):
                for key, row in batch:
                    rows[key].append(row)
    if readonly:
        path = ctx.out / ("b5_missing_cells.json" if b5 else "missing_cells.json")
        write(path, [cell_dict(k) for k in sorted(backend.missing)])
        if backend.missing:
            return {
                "status": "cache_misses",
                "missing_count": len(backend.missing),
                "missing_cells_file": str(path),
            }
    counts = Counter()
    seals = {}
    hist_rank = {hid: i for i, hid in enumerate(ctx.histories)}
    for tag, (label, mid, settings, _, budgets) in product(ctx.tracks, suite):
        budget_rank = {b: i for i, b in enumerate(budgets)}
        decisions = sorted(
            rows[tag, label], key=lambda r: (hist_rank[r["history_id"]], budget_rank[r["budget"]])
        )
        admitted = sum((tag, hid) in tasks for hid in ctx.histories)
        require(len(decisions) == admitted * len(budgets), "Incomplete decisions")
        counts[label] += sum(r["queries_used"] for r in decisions)
        path = seal_path(ctx.out, tag, label)
        doc = {
            "noise_tag": tag,
            "label": label,
            "method_id": mid,
            "settings": plain(settings),
            "freeze_sha256": sha(ctx.path("freeze_config")),
            "pools_sha256": backend.pools_hash,
            "registration": backend.binding,
            "decisions": plain(decisions),
        }
        if skipped[tag]:
            doc["empty_pool_histories"] = skipped[tag]
        if path.exists():
            previous = checked(read(path), "seal_sha256")

            def stable(d):
                return [
                    {k: v for k, v in r.items() if k not in ("solver_wall_s", "decision")}
                    | {"decision": {k: v for k, v in r["decision"].items() if k != "wall_s"}}
                    for r in d["decisions"]
                ]

            require(
                stable(previous) == stable(doc)
                and all(previous[k] == v for k, v in doc.items() if k != "decisions"),
                "Changed replay decision",
            )
        else:
            freeze(path, sealed(doc, "seal_sha256"))
        seals[f"{tag}/{label}"] = sha(path)
    summary = {
        "unique_cached_branches": sum(1 for _ in (ctx.out / "cache").rglob("*.json")),
        "cache_hits": backend.hits,
        "new_branches": backend.created,
        "queries": dict(counts),
        "eval_order_leaks": 0,
        "cert_order_leaks": 0,
        "search_stream_only": True,
        "seals": seals,
    }
    if any(skipped.values()):
        summary["empty_pool_histories"] = sorted(set().union(*skipped.values()))
    if ctx.driver.paired_cost:
        paid = {
            (tag, row["history_id"], w, a, s)
            for (tag, _), decisions in rows.items()
            for row in decisions
            for w, a, s in row["paid_keys"]
        }
        summary["paired_u0_support_cells"] = len({(tag, h, w, "u0", s) for tag, h, w, _, s in paid} - paid)
    write(ctx.out / ("b5_summary.json" if b5 else "online_cache_summary.json"), summary)
    return summary


def command(
    args, preset, root, out, scene, protocol, enrolled, geometry, layout, workers, threads, *, adapter, driver
):
    mode = preset["stage_mode"]
    require(
        scene == adapter.scene
        and protocol == getattr(adapter, "track_a_protocol", adapter.protocol)
        and read(root / preset["capacity_config"]) == adapter.capacity,
        "Adapter configuration mismatch",
    )
    if driver.prepare:
        load_frozen_method_suite(
            root, preset["freeze_config"], expected_freeze_sha256=preset["expected_freeze_sha256"]
        )
        if args.out:
            # Keep all relative stage dependencies together for custom output roots.
            preset = {
                k: str(args.out.resolve() / Path(v).relative_to("native_banks"))
                if isinstance(v, str) and v.startswith("native_banks/")
                else v
                for k, v in preset.items()
            }
    if mode == "track_a_bank":
        return track_a_bank(
            args,
            preset,
            root,
            out,
            scene,
            protocol,
            enrolled,
            geometry,
            layout,
            workers,
            threads,
            adapter,
            driver,
        )
    calibration = mode == "track_a_calibrate_models"
    split = "calibration" if calibration else "validation"
    require(preset["active_splits"] == [split], "Wrong Phase 3 split")
    histories = {h["id"]: h for h in enrolled["splits"][split]}
    if mode in ("track_a_b5_eval", "track_a_cache_fill"):
        out = (root / preset["search_archive"]).resolve()
    ctx = Stage(
        root, out, preset, scene, protocol, histories, geometry, layout, workers, threads, adapter, driver
    )
    summary = {
        "id": preset["id"],
        "stage_mode": mode,
        "histories": len(histories),
        "workers": workers,
        "threads": threads,
        "longest_mmdb_path": 0,
    }
    if "pool_size_override" in preset:
        require(ctx.pool_size > 2 * len(adapter.feature_names), "Invalid pool size")
        summary["pool_size"] = ctx.pool_size
    if mode in ("track_a_ground_truth", "track_a_cache_fill") or (
        mode == "track_a_online_cache" and not preset.get("cache_only")
    ):
        require(
            type(workers) is int and 1 <= workers <= (48 if sys.platform == "linux" else MAX_WORKERS),
            "Invalid native worker count for the active platform",
        )
    if mode == "track_a_gate5_release" and not preset.get("allow_non_linux_for_test"):
        require(
            ctx.budgets == BUDGETS
            and ctx.tracks == {"n00": 0.0, "n15": 0.15}
            and preset["primary_budget"] == 32
            and preset["bootstrap_resamples"] == 10000
            and preset["bootstrap_seed"] == 20261215,
            "Changed formal Gate 5 protocol",
        )
    if mode == "track_a_ground_truth":
        require(preset["formal_benchmark_allowed"] is True, "Truth archive requires formal registration")
        require(
            preset["evaluation_orders"] == protocol["random_streams"]["final_evaluation"] == 5
            and preset["truth_state_mode"] == "drawn_in_forecast",
            "Invalid truth protocol",
        )
        summary.update(
            total_branches=len(histories) * 5 * len(adapter.actions),
            longest_mmdb_path=check_mmdb_paths(
                ctx.scratch / "b" / hid / f"o{oi}" / a / "people.mmdb"
                for hid, oi, a in product(histories, range(5), adapter.actions)
            ),
        )
    elif calibration:
        require(all(type(preset[k]) is bool for k in ("fit_b1", "train_b5")), "Invalid training flags")
        summary.update(
            fit_b1=preset["fit_b1"],
            train_b5=preset["train_b5"],
            max_training_runs=preset["max_training_runs"],
        )
    elif mode in ("track_a_online_cache", "track_a_b5_eval", "track_a_cache_fill", "track_a_gate5_release"):
        require(
            set(ctx.tracks.values()) <= {0.0, protocol["pool_noise_fraction"]}
            and len(set(ctx.budgets)) == len(ctx.budgets)
            and all(type(b) is int and b > 0 for b in ctx.budgets),
            "Unregistered noise or budget",
        )
        summary.update(
            tasks=len(histories) * len(ctx.tracks),
            budgets=ctx.budgets,
            methods=[s[0] for s in ctx.suite(plan=True)] if mode != "track_a_cache_fill" else [],
        )
        if mode in ("track_a_online_cache", "track_a_cache_fill"):
            # All seed/order and world components are decimal indices. Check
            # the longest component combination for every tag, history and arm.
            summary["longest_mmdb_path"] = check_mmdb_paths(
                ctx.scratch / "t" / tag / hid / f"s{si}" / f"w{wi}" / a / "people.mmdb"
                for tag, hid, si, wi, a in product(
                    ctx.tracks, histories, [7], [ctx.pool_size - 1], adapter.actions
                )
            )
    else:
        raise ValueError(f"Unsupported Shared Track A stage_mode: {mode}")
    if args.stage == "plan":
        return summary
    require(args.stage == "run", "Phase 3 requires plan or run")
    if (
        (calibration and preset["train_b5"])
        or mode == "track_a_b5_eval"
        or (mode == "track_a_gate5_release" and preset.get("include_b5_proxy"))
    ):
        require(
            deep_ens.alphapose_python().resolve() == Path(deep_ens.DEFAULT_ALPHAPOSE).resolve(),
            "Phase 3 requires the registered Alphapose interpreter",
        )
    with exclusive(out):
        if driver.prepare and (
            mode in ("track_a_ground_truth", "track_a_cache_fill")
            or (mode == "track_a_online_cache" and not preset.get("cache_only"))
        ):
            driver.prepare(ctx)
        if calibration:
            return calibrate(ctx)
        if mode == "track_a_ground_truth":
            return ground_truth(ctx)
        tasks = ctx.tasks(ctx.path("val_bank_archive"))
        if mode == "track_a_cache_fill":
            return fill(ctx, tasks)
        if mode == "track_a_gate5_release":
            return release(ctx, tasks)
        return online(ctx, tasks)


def _ranks(values):
    order = np.argsort(values)
    ranks = np.empty(len(order))
    i = 0
    while i < len(order):
        j = i + 1
        while j < len(order) and values[order[j]] == values[order[i]]:
            j += 1
        ranks[order[i:j]] = (i + 1 + j) / 2
        i = j
    return ranks


def _wilcoxon(diff):
    if not np.any(diff):
        return 1.0
    try:
        from scipy.stats import wilcoxon
    except ImportError:
        nonzero = diff[diff != 0]
        ranks = _ranks(abs(nonzero))
        z = np.dot(np.sign(nonzero), ranks) / np.linalg.norm(ranks)
        return erfc(abs(z) / sqrt(2))
    return float(wilcoxon(diff, alternative="two-sided").pvalue)


def _holm(rows):
    ordered = sorted((row for row in rows if row["p"] is not None), key=lambda r: r["p"])
    adjusted = 0.0
    for i, row in enumerate(ordered):
        adjusted = max(adjusted, min(1.0, (len(ordered) - i) * row["p"]))
        row["p_holm"] = adjusted


def paired_statistics(panels, resamples, seed):
    """Paired history resampling, including ratio-of-sums and common feasible regret."""
    primary = panels[PRIMARY]
    indices = np.random.default_rng(seed).integers(len(primary), size=(resamples, len(primary)))
    binary = {
        "AIAR": "adverse",
        "SVR": "spatial_failure",
        "SEAR": "hit",
        "OIR": "assigned",
        "Rec_IVa": "alert",
        "FAR_0_I_III": "alert",
    }
    continuous = {"NetSaving": "gain", "Regret": "regret", "WES": "wes_pct", "queries": "queries"}
    masks = {"SEAR": ("I", "III"), "OIR": ("0",), "Rec_IVa": ("IV-a",), "FAR_0_I_III": ("0", "I", "III")}
    result, families = {}, defaultdict(list)
    for label in ("u0", "B1", "B2", "B3", "B4", "B5", "B6", "B7", "Ours-v2.2", "Ours-v3"):
        if label not in panels:
            continue
        comparison = panels[label]
        require(list(primary) == list(comparison), "Unpaired histories")
        entry = result[label] = {"n": len(primary), "bootstrap": {}, "mcnemar": {}, "wilcoxon": {}}
        for metric, field in {**binary, **continuous, "RDR_agg": "gain"}.items():
            pairs = [(r, comparison[h]) for h, r in primary.items()]
            valid = np.array(
                [
                    (metric not in masks or r["regime"] in masks[metric])
                    and r[field] is not None
                    and s[field] is not None
                    for r, s in pairs
                ]
            )
            diff = np.array(
                [float(r[field]) - float(s[field]) if ok else 0.0 for (r, s), ok in zip(pairs, valid)]
            )
            x = diff[valid]
            if metric in binary:
                b, c = int((x > 0).sum()), int((x < 0).sum())
                p = min(1.0, 2 * sum(comb(b + c, j) for j in range(min(b, c) + 1)) / 2 ** (b + c))
                test = {"n": len(x), "b": b, "c": c, "p": p if len(x) else None, "p_holm": None}
                entry["mcnemar"][metric] = test
                families["mcnemar", metric].append(test)
            elif metric in continuous:
                test = {"n": len(x), "p": _wilcoxon(x) if len(x) else None, "p_holm": None}
                entry["wilcoxon"][metric] = test
                families["wilcoxon", metric].append(test)
            if metric in ("Rec_IVa", "FAR_0_I_III"):
                continue
            denominator = valid.astype(float)
            if metric == "RDR_agg":
                denominator *= [r["baseline_cost"] for r, _ in pairs]
            if metric in binary or metric == "RDR_agg":
                diff *= 100
            den = denominator[indices].sum(axis=1)
            draws = diff[indices].sum(axis=1)[den > 0] / den[den > 0]
            entry["bootstrap"]["WES_mean" if metric == "WES" else metric] = {
                "n": len(x),
                "valid_draws": len(draws),
                "mean_difference": float(diff.sum() / denominator.sum()) if denominator.sum() else None,
                "ci95": np.percentile(draws, [2.5, 97.5]).tolist() if len(draws) else None,
            }
    for rows in families.values():
        _holm(rows)
    return result


def fidelity(truth, prediction):
    truth, prediction = np.asarray(truth), np.asarray(prediction)
    result = {"n_total": len(truth)}
    for suffix, mask in (("all", np.ones(len(truth), bool)), ("critical", abs(truth) <= 0.15)):
        y, yhat = truth[mask], prediction[mask]
        if suffix == "critical":
            result["n_critical"] = len(y)
        unsafe = y > 0
        result["rmse_" + suffix] = float(np.sqrt(np.mean((y - yhat) ** 2))) if len(y) else None
        result["false_safe_rate_" + suffix] = float(np.mean(yhat[unsafe] <= 0)) if unsafe.any() else None
        result["spearman_rho_" + suffix] = (
            float(np.corrcoef(_ranks(y), _ranks(yhat))[0, 1])
            if len(y) and np.ptp(y) and np.ptp(yhat)
            else None
        )
    return result


def proxy_requests(ctx, task, cells, samples):
    adapter = ctx.adapter
    bounds = adapter.feature_bounds
    features = [deep_ens._encode(task, w, a, bounds, deep_ens._context(adapter, task)) for w, a in cells]
    yield "load", dict(path=str(ctx.path("b5_checkpoint").resolve()),
                       binding=deep_ens._binding(adapter, bounds), inputs=len(features[0]))
    if samples:
        yield "update", dict(records=[(features[i], deep_ens._target(row)) for i, row in samples],
                             epochs=12, lr=0.001)
    yield "predict", dict(features=features, arms=len(task.actions))


def deep_proxy(ctx, worker, task, cells, samples):
    requests = proxy_requests(ctx, task, cells, samples)
    command, data = next(requests)
    loaded = worker.request(command, **data)
    meta = loaded["metadata"]
    require(
        meta["split"] == "calibration" and task.history_id not in meta["calibration_histories"],
        "Checkpoint overlap",
    )
    for command, data in requests:
        posterior = worker.request(command, **data)
    return [v[0] for arms in posterior["mean"] for v in arms]


def proxy_design(ctx, backend, hid, counts):
    task = replace(backend.tasks["n15", hid], certification_seeds=())
    cells = list(product(task.pool, task.actions))
    available = []
    # B4 buys this whole design at the largest budget. Restrict sampling to
    # these cells so adaptive purchases and B5 miss-fills cannot affect selection.
    design = maximin_latin_hypercube_worlds(task, max(ctx.budgets) // len(task.actions))
    candidates = [
        w.world_id * len(task.actions) + j for w in design for j in range(len(task.actions))
    ]
    for i in sorted(candidates, key=lambda i: digest([hid, i]))[: max(counts)]:
        w, a = cells[i]
        key = ("n15", hid, w.world_id, a, task.search_seeds[0])
        doc = backend.load(key)
        require(doc is not None, f"Missing B4 design cell: {key}")
        available.append((i, cache_result(doc)))
    require(len(available) == max(counts), f"{hid}: need 24 first-search cells for proxy")
    return task, cells, available


def proxy_table(ctx, backend, *, proxy_worker=None):
    truth, predictions, sample_keys = [], defaultdict(list), {}
    use_b5 = ctx.preset.get("include_b5_proxy") and ctx.preset.get("b5_checkpoint")
    counts = (8, 16, 24)
    with (proxy_worker if proxy_worker is not None else
          deep_ens._AlphaposeWorker() if use_b5 else nullcontext()) as worker:
        for hid in ctx.histories:
            if ("n15", hid) not in backend.tasks:
                continue
            task, cells, available = proxy_design(ctx, backend, hid, counts)
            sample_keys[hid] = [i for i, _ in available]
            features = [
                normalize_features(w.features, task.observation.feature_bounds)
                + tuple(float(a == b) for b in task.actions)
                for w, a in cells
            ]
            macro = [ctx.adapter.predict_macro(task, w, a).margin for w, a in cells]
            if worker:
                predictions["Pretrained-DeepEns", 0].extend(deep_proxy(ctx, worker, task, cells, []))
            for k in counts:
                samples = available[:k]
                predictions["Macro", k].extend(macro)
                for label, trend in (("Pure-SK", [0.0] * len(cells)), ("PhysRes-SK", macro)):
                    model = methods.StochasticKriging().fit(
                        (features[i], [row.margin - trend[i]]) for i, row in samples
                    )
                    predictions[label, k].extend(
                        model.predict(x).mean + trend[i] for i, x in enumerate(features)
                    )
                if worker:
                    predictions["Pretrained-DeepEns", k].extend(deep_proxy(ctx, worker, task, cells, samples))
            for w in task.pool:
                doc = read(ctx.path("val_bank_archive") / "scores" / hid / "o0" / f"w{w.world_id}.json")
                require(
                    doc["seed"] == ctx.histories[hid]["label_certification_seeds"][0]
                    and doc["state"] == w.features
                    and doc["history_id"] == hid
                    and doc["world_index"] == w.world_id,
                    "Misaligned proxy labels",
                )
                truth.extend(doc["signed_margin"][a] for a in task.actions)
    table = defaultdict(dict)
    for (name, k), values in predictions.items():
        table[name][str(k)] = fidelity(truth, values)
    return {
        "metrics": dict(table),
        "sample_indices": sample_keys,
        "sample_counts": counts,
        "noise": 0.15,
        "sample_design": "B4 largest-budget first seed, SHA-256 order",
        "false_safe_denominator": "unsafe",
        "critical_abs_margin": 0.15,
    }


def audit_seals(ctx, backend):
    """Audit every paid key against the physical inventory before opening held outcomes."""
    out = backend.ctx.out
    suite = ctx.suite()
    required = {seal_path(out, tag, s[0]) for tag, s in product(ctx.tracks, suite)}
    require(set((out / "seals").rglob("*.seal.json")) == required, "Incomplete or extra method seals")
    cells, rosters = {}, {}
    for path in (out / "cache").rglob("*.json"):
        doc = read(path)
        key = tuple(doc[k] for k in CELL_FIELDS)
        require(cell_path(out, key) == path and backend.load(key) is not None, "Misfiled cache entry")
        tag, hid, wi, _, seed = key
        roster = doc["roster_sha256"]
        require(rosters.setdefault((tag, hid, wi, seed), roster) == roster, "Mismatched search roster")
        cells[key] = doc["cell_sha256"], doc["sim_wall_s"]
    indexed, hashes = {}, {}
    skipped = ctx.empty_pool_by_track(ctx.path("val_bank_archive"), backend.tasks)
    for tag, (label, mid, settings, _, budgets) in product(ctx.tracks, suite):
        path = seal_path(out, tag, label)
        doc = checked(read(path), "seal_sha256")
        hashes[f"{tag}/{label}"] = sha(path)
        require(
            doc["freeze_sha256"] == sha(ctx.path("freeze_config"))
            and doc["pools_sha256"] == backend.pools_hash
            and doc["registration"] == backend.binding
            and doc["settings"] == plain(settings)
            and doc["method_id"] == mid
            and doc["noise_tag"] == tag
            and doc["label"] == label,
            "Changed method registration",
        )
        require(doc.get("empty_pool_histories", []) == skipped[tag], "Changed empty pool ledger")
        admitted = [hid for hid in ctx.histories if (tag, hid) in backend.tasks]
        expected = set(product(admitted, budgets))
        for row in doc["decisions"]:
            hid, budget = row["history_id"], row["budget"]
            require((hid, budget) in expected, "Unregistered or duplicate decision")
            expected.remove((hid, budget))
            decision = MethodDecision(**row["decision"])
            paid = [tuple(k) for k in row["paid_keys"]]
            require(
                row["eval_order_leaks"] == row["cert_order_leaks"] == 0
                and row["search_stream_only"] is True
                and all(seed in ctx.histories[hid]["search_seeds"] for _, _, seed in paid),
                "Seed leak in seal",
            )
            require(
                decision.method_id == mid
                and decision.ranked
                and decision.action in ctx.adapter.actions
                and decision.queries_used == row["queries_used"] == len(set(paid)) == len(paid) <= budget
                and decision.first_counterexample == row["first_counterexample"],
                "Invalid decision ledger",
            )
            keys = [(tag, hid, *k) for k in paid]
            require(
                all(k in cells for k in keys)
                and row["cell_hashes"] == [cells[k][0] for k in keys]
                and row["sim_wall_s"] == sum(cells[k][1] for k in keys),
                "Changed paid evidence",
            )
            if label.startswith("B5"):
                require(
                    decision.diagnostics["checkpoint_sha256"] == sha(ctx.path("b5_checkpoint")),
                    "Changed checkpoint",
                )
            indexed[tag, label, hid, budget] = row
        require(not expected, "Incomplete method coverage")
    inventory = {}
    for name in ("online_cache_summary.json", "b5_summary.json"):
        inventory.update(read(out / name)["seals"])
    require(inventory == hashes, "Changed seal inventory")
    return indexed, hashes, digest(sorted(c[0] for c in cells.values()))


def audit_inputs(ctx, backend):
    spec = backend.registration
    platform, threads = spec["platform"], spec["simulation_threads"]
    require(
        (platform, threads) == ("linux", 1) or ctx.preset.get("allow_non_linux_for_test") is True,
        "Formal release requires Linux Wine platform",
    )
    all_seeds = []
    for h in ctx.histories.values():
        for stream, n in (("search", 8), ("label_certification", 5), ("final_evaluation", 5)):
            seeds = h[stream + "_seeds"]
            require(len(seeds) == n, "Wrong stream length")
            all_seeds.extend(seeds)
    require(len(all_seeds) == len(set(all_seeds)), "Overlapping seed streams")
    decisions, seals, cache_hash = audit_seals(ctx, backend)
    # Only now open the independent archives.
    bank, vault = ctx.path("val_bank_archive"), ctx.path("truth_archive")
    validation = archive(bank, "track_a_evaluation.json", ("pools", "scores", "truth_coverage"))
    truth = archive(vault, "truth_evaluation.json", ("truth_scores",))
    if ctx.driver.prepare and not ctx.preset.get("allow_non_linux_for_test"):
        bindings = [
            read(folder / "model_binding.json")
            for folder in (bank, vault, backend.ctx.out, ctx.path("cal_archive"))
        ]
        require(
            all(b == bindings[0] for b in bindings)
            and spec["model_binding_sha256"] == sha(bank / "model_binding.json"),
            "Native model or worker mismatch",
        )
    for doc in (validation, truth):
        require(
            all(doc[k] == v for k, v in spec.items() if k != "pools_sha256")
            and doc["truth_state_mode"] == "drawn_in_forecast"
            and set(doc["results"]) == set(ctx.histories),
            "Bank platform or provenance mismatch",
        )
    require(
        truth["sealed_for_final_evaluation_only"] is True
        and truth["streams_used"] == "final_evaluation"
        and validation["seed_stream"] == "label_certification"
        and validation["orders"] == 3
        and validation["lossless_monotone_pruning"] is True,
        "Invalid archive streams",
    )
    require(validation.get("pool_size", ctx.pool_size) == ctx.pool_size, "Wrong validation pool size")
    states = {}
    for hid, h in ctx.histories.items():
        pool = read(bank / "pools" / (hid + ".json"))
        label = validation["results"][hid]
        if label.get("status") == "quality_rejected":
            require(not pool["pool"]["worlds"] and label == _rejection(pool), "Invalid pool rejection")
        else:
            require(("n15", hid) in backend.tasks, "Missing noisy task or rejection")
        states[hid] = digest(ctx.driver.hidden_truth_state(h, ctx.protocol))
        require(
            "truth_state" not in pool
            and pool["truth_state_sha256"] == states[hid] == truth["results"][hid]["truth_state_sha256"],
            "Truth state mismatch",
        )
    require(digest(states) == truth["truth_states_sha256"], "Changed truth states")
    observed = defaultdict(lambda: defaultdict(dict))
    for path in (bank / "scores").rglob("w*.json"):
        row = read(path)
        if "score_sha256" in row:
            checked(row, "score_sha256")
        hid, oi, wi = row["history_id"], row["order_index"], row["world_index"]
        require(
            path == bank / "scores" / hid / f"o{oi}" / f"w{wi}.json"
            and 0 <= oi < 3
            and 0 <= wi < ctx.pool_size
            and row["platform"] == platform
            and row["simulation_threads"] == threads
            and row["seed"] == ctx.histories[hid]["label_certification_seeds"][oi]
            and ("n15", hid) in backend.tasks
            and row["state"] == backend.tasks["n15", hid].pool[wi].features,
            "Changed validation order",
        )
        roster = None
        for a, score in row["scores"].items():
            require(a in ctx.adapter.actions, "Unexpected candidate")
            receipt = row["receipts"][a]
            roster = roster or receipt["receipt"].get(
                "population_sha256", receipt["receipt"].get("roster_sha256")
            )
            ctx.driver.verify_receipt(receipt, row["seed"], a, threads, roster, platform)
            projection = signed_archive_outcome(
                BranchOutcome(**score, facility_summaries=row["facility_summaries"][a]),
                ctx.adapter.duration_thresholds,
            )
            require(
                row["signed_margin"][a] == projection.margin
                and row["facility_margins"][a] == projection.facility_margins,
                "Changed proxy target",
            )
            observed[hid][wi, a][row["seed"]] = score
    for hid, history in ctx.histories.items():
        if validation["results"][hid].get("status") == "quality_rejected":
            continue
        task = backend.tasks["n15", hid]
        panel, ledger = mcert.aggregate_pruned_panel(
            range(len(task.pool)), task.actions, history["label_certification_seeds"][:3], observed[hid]
        )
        classification = classify_bank_panel(panel, task, ctx.adapter)
        label = validation["results"][hid]
        require(
            label["regime"] == classification["regime"]
            and label["classification"] == plain(classification)
            and label["pruning_ledger"] == ledger,
            "MECE or pruning audit mismatch",
        )
    provenance_map = {
        "freeze_sha256": sha(ctx.path("freeze_config")),
        "seals": seals,
        "truth_sha256": sha(vault / "truth_evaluation.json"),
        "pools_sha256": backend.pools_hash,
        "validation_sha256": sha(bank / "track_a_evaluation.json"),
        "cache_sha256": cache_hash,
        "search_registration": spec,
        "preset_sha256": digest(ctx.preset),
    }
    if "cal_archive" in ctx.preset:
        cal, models = ctx.path("cal_archive"), ctx.path("cal_models_archive")
        calibration = archive(cal, "track_a_evaluation.json", ("pools", "scores", "truth_coverage"))
        source = sha(cal / "track_a_evaluation.json")
        require(
            calibration["platform"] == platform
            and calibration["simulation_threads"] == threads
            and calibration["truth_state_mode"] == "drawn_in_forecast"
            and calibration.get("pool_size", ctx.pool_size) == ctx.pool_size
            and all(
                calibration.get(k) == v
                for k, v in spec.items()
                if k not in ("pools_sha256", "formal_benchmark_allowed") and k in calibration
            )
            and calibration["orders"] == 1
            and len(calibration["results"]) == 10
            and all(r["split"] == "calibration" for r in calibration["results"].values())
            and calibration["prefix_calibration_sha256"] == validation["prefix_calibration_sha256"]
            and calibration["seed_stream"] == "search",
            "Calibration provenance mismatch",
        )
        b1, b5 = read(models / "b1_receipt.json"), read(models / "b5_training_receipt.json")
        require(
            b1["bank_sha256"] == b5["bank_sha256"] == source
            and b1["records"] == 10 * ctx.pool_size
            and b5["training_runs"] == 1200
            and b5["seed"] == 2026
            and b5["split"] == "calibration"
            and set(b5["calibration_histories"]) == set(calibration["results"])
            and set(read(models / "b1_calibration.json")["history_ids"]) == set(calibration["results"])
            and b1["sha256"] == sha(models / "b1_calibration.json")
            and b5["checkpoint_sha256"] == sha(ctx.path("b5_checkpoint")),
            "Changed calibrated model",
        )
        provenance_map.update(
            calibration_sha256=source,
            b1_sha256=b1["sha256"],
            b5_sha256=b5["checkpoint_sha256"],
            receipts=manifest(models, (".",)),
        )
    return decisions, validation["results"], states, provenance_map


def release(ctx, tasks, *, proxy_worker=None):
    search = ctx.path("search_archive")
    with exclusive(search):
        backend = CacheOnlyBackend(replace(ctx, out=search), tasks)
        decisions, labels, states, evidence = audit_inputs(ctx, backend)
        rejected = sorted(hid for hid, label in labels.items() if label.get("status") == "quality_rejected")
        skipped = {}
        spec = backend.registration
        facts, oracles = {}, {}
        for hid, h in ctx.histories.items():
            if hid in rejected:
                continue
            facts[hid], paired = truth_facts(
                ctx, ctx.path("truth_archive"), hid, states[hid], spec["platform"], spec["simulation_threads"]
            )
            oracles[hid] = plain(
                methods.omniscient_oracle(
                    tasks["n15", hid], paired, expected_evaluation_seeds=h["final_evaluation_seeds"]
                )
            )
        summaries, statistics = {}, {}
        methods_budgets = {s[0]: s[-1] for s in ctx.suite()}
        oracle = "Omniscient Oracle"
        methods_budgets[oracle] = (0,)
        for tag in ctx.tracks:
            summaries[tag] = {}
            admitted = [hid for hid in ctx.histories if (tag, hid) in tasks]
            skipped[tag] = sorted(ctx.histories.keys() - set(admitted))
            if not admitted:
                statistics[tag] = {}
                continue
            for budget in ctx.budgets:
                panels = {}
                group = summaries[tag][str(budget)] = {}
                for label, budgets in methods_budgets.items():
                    panel = panels[label] = {}
                    statuses = Counter()
                    solver, sim = [], []
                    for hid in admitted:
                        task = tasks[tag, hid]
                        row = (
                            {"decision": oracles[hid], "solver_wall_s": 0.0, "sim_wall_s": 0.0}
                            if label == oracle
                            else decisions[tag, label, hid, 0 if budgets == (0,) else budget]
                        )
                        d = row["decision"]
                        if label == PRIMARY:
                            statuses[d["diagnostics"]["resolution_status"]] += 1
                        solver.append(row["solver_wall_s"])
                        sim.append(row["sim_wall_s"])
                        panel[hid] = metrics.score_task_v2(
                            facts[hid],
                            d["action"],
                            labels[hid]["regime"],
                            facts[hid][d["action"]].effective,
                            d["certified_baseline"],
                            d["alert"],
                            task.epsilon_loss,
                            task.hurdles,
                            d["queries_used"],
                            d["first_counterexample"],
                            solver[-1] + sim[-1],
                            track="A",
                        )
                    by_regime = {}
                    for regime in ctx.protocol["track_a"]["mece_regimes"]:
                        subset = [r for r in panel.values() if r["regime"] == regime]
                        by_regime[regime] = metrics.summarize_v2(subset) if subset else None
                    group[label] = {
                        "summary": metrics.summarize_v2(panel.values()),
                        "by_regime": by_regime,
                        "solver_wall_s": sum(solver),
                        "sim_wall_s": sum(sim),
                        "ranked": label != oracle,
                    }
                    if label == PRIMARY:
                        group[label]["resolution_status"] = {
                            k: statuses[k]
                            for k in RESOLUTION_STATUSES
                        }
                if budget == ctx.preset["primary_budget"]:
                    statistics[tag] = paired_statistics(
                        panels, ctx.preset["bootstrap_resamples"], ctx.preset["bootstrap_seed"]
                    )
        result = plain(
            {
                "provenance": evidence,
                "labels": labels,
                "summaries": summaries,
                "statistics": statistics,
                "primary_budget": ctx.preset["primary_budget"],
                "bootstrap_seed": ctx.preset["bootstrap_seed"],
                "bootstrap_resamples": ctx.preset["bootstrap_resamples"],
                "proxy_fidelity": proxy_table(ctx, backend, proxy_worker=proxy_worker),
            }
        )
        if any(skipped.values()):
            fields = ("status", "pool_status", "pool_clean_status", "lambda_star", "lambda_star_clean")
            result["empty_pool_audit"] = {
                "denominator": len(ctx.histories),
                "admitted_count": len(ctx.histories) - len(rejected),
                "quality_rejected": len(rejected),
                "empty_pool_rate": len(rejected) / len(ctx.histories),
                "rejected_histories": {hid: {k: labels[hid][k] for k in fields} for hid in rejected},
                "by_track": skipped,
            }
        freeze(ctx.out / "release.json", sealed(result, "release_sha256"))
        return {
            "status": "released",
            "release_sha256": sha(ctx.out / "release.json"),
            "histories": len(ctx.histories),
        }


def _pool(ctx, h, packet, registration, stratum):
    hid, seed = h["id"], h["history_seed"]
    driver = ctx.driver
    state = driver.hidden_truth_state(h, ctx.protocol, mode=ctx.preset["truth_state_mode"])
    issue = ctx.protocol["issue_s"]
    operator = driver.operator(ctx, h)
    doc = dict(
        history_id=hid,
        split=h["split"],
        source_stratum=stratum,
        packet=packet,
        calibration=operator,
        truth_state_sha256=digest(state),
        registration=registration,
    )
    coverage = {"truth_state_sha256": digest(state)}
    for suffix, tag, noise in (("", "noisy", ctx.protocol["pool_noise_fraction"]), ("_clean", "clean", 0.0)):
        rows = upc.summarize(packet, issue, noise=noise, seed=seed)
        pool = compatible_pool(rows, issue, operator, size=ctx.pool_size, seed=seed)
        empty = _empty_pool(pool, h["split"], ctx.pool_size)
        doc["released_samples" + suffix] = upc.public_samples(packet, issue, noise=noise, seed=seed)
        doc["released_summaries" + suffix] = rows
        doc["pool" + suffix] = pool
        coverage["contains_truth_" + tag] = not empty and upc.contains_state(rows, issue, operator, pool, state)
        coverage["min_mahalanobis_" + tag] = (
            None if empty and pool.get("minimum_squared") is None else sqrt(max(0, pool["minimum_squared"]))
        )
    if h["split"] == "validation":
        freeze(ctx.out / "truth_coverage" / f"{hid}.json", coverage)
    doc = sealed(doc, "pool_sha256")
    freeze(ctx.out / "pools" / f"{hid}.json", doc)
    return doc


def _certify(ctx, h, doc, summary, submit=None):
    hid, actions = h["id"], ctx.adapter.actions
    seeds = h[summary["seed_stream"] + "_seeds"][: summary["orders"]]
    worlds = doc["pool"]["worlds"]
    ids = range(ctx.pool_size)
    observed = defaultdict(dict)
    for oi, seed in enumerate(seeds):
        pending = (
            mcert.pending_cells_for_order(ids, actions, observed, seed)
            if summary["lossless_monotone_pruning"]
            else product(ids, actions, (seed,))
        )
        menu = defaultdict(list)
        for wi, aid, _ in pending:
            menu[wi].append(aid)
        specs, missing = {}, {}
        for wi, arms in menu.items():
            path = ctx.out / "scores" / hid / f"o{oi}" / f"w{wi}.json"
            header = dict(
                history_id=hid,
                split=h["split"],
                source_stratum=doc["source_stratum"],
                order_index=oi,
                seed=seed,
                world_index=wi,
                registration=doc["registration"],
                pool_sha256=doc["pool_sha256"],
                platform=sys.platform,
                simulation_threads=ctx.threads,
                state=worlds[wi]["state"],
            )
            if path.exists():
                saved = checked(read(path), "score_sha256")
                require(
                    all(saved[k] == v for k, v in header.items()) and set(saved["scores"]) == set(arms),
                    "Stale bank score",
                )
                for aid in arms:
                    observed[wi, aid][seed] = saved["scores"][aid]
                continue
            missing[wi] = (path, header)
            parent = ctx.scratch / "b" / hid / f"o{oi}" / f"w{wi}"
            specs[wi] = parent, hid, header["state"], seed, arms
        for wi, pairs in _groups(ctx, specs, submit):
            path, header = missing[wi]
            entry = dict(header, scores={}, facility_summaries={}, zone_metrics={}, receipts={})
            for (folder, _), (score, receipt, rows, audit) in pairs:
                aid = folder.name
                add_signed(entry, aid, score, rows, ctx.adapter)
                observed[wi, aid][seed] = entry["scores"][aid] = score
                entry["facility_summaries"][aid] = rows
                entry["zone_metrics"][aid] = audit
                entry["receipts"][aid] = receipt
            freeze(path, sealed(entry, "score_sha256"))
    panel, ledger = mcert.aggregate_pruned_panel(ids, actions, seeds, observed)
    task = ctx.driver.build_benchmark_task(
        doc, h, ctx.scene, ctx.protocol, ctx.adapter, noise=ctx.protocol["pool_noise_fraction"], budget=0
    )
    cls = classify_bank_panel(panel, task, ctx.adapter)
    result = dict(
        split=h["split"],
        source_stratum=doc["source_stratum"],
        regime=cls["regime"],
        classification=cls,
        pruning_ledger=ledger,
    )
    freeze(ctx.out / "history_summary" / f"{hid}.json", result)
    return result, panel


def track_a_bank(
    args, preset, root, out, scene, protocol, enrolled, geometry, layout, workers, threads, adapter, driver
):
    stream = preset.get("seed_stream", "label_certification")
    orders = preset["certification_orders"]
    split = "calibration" if stream == "search" else "validation"
    require(
        stream in ("search", "label_certification")
        and preset["active_splits"] == [split]
        and 0 < orders <= protocol["random_streams"][stream]
        and preset["truth_state_mode"] in ("nominal", "drawn_in_forecast")
        and type(preset["lossless_monotone_pruning"]) is bool
        and (
            not preset["formal_benchmark_allowed"]
            or (
                split == "validation"
                and orders == 3
                and preset["lossless_monotone_pruning"]
                and preset["truth_state_mode"] == "drawn_in_forecast"
            )
        ),
        "Invalid bank protocol",
    )
    require(1 <= workers <= (48 if sys.platform == "linux" else MAX_WORKERS), "Invalid worker count")
    histories = {h["id"]: h for h in enrolled["splits"][split]}
    ctx = Stage(
        root, out, preset, scene, protocol, histories, geometry, layout, workers, threads, adapter, driver
    )
    require(ctx.pool_size > 2 * len(adapter.feature_names), "Invalid pool size")
    paths = [ctx.scratch / "obs" / hid / "people.mmdb" for hid in histories]
    # Decimal indices are widest at the upper endpoints.
    paths.extend(
        ctx.scratch / "b" / hid / f"o{orders - 1}" / f"w{ctx.pool_size - 1}" / a / "people.mmdb"
        for hid, a in product(histories, adapter.actions)
    )
    summary = dict(
        id=preset["id"],
        adapter=preset["adapter"],
        stage_mode=preset["stage_mode"],
        **ctx.prov,
        threads=threads,
        seed_stream=stream,
        truth_state_mode=preset["truth_state_mode"],
        histories=len(histories),
        pool_size=ctx.pool_size,
        orders=orders,
        actions=len(adapter.actions),
        total_branches=len(histories) * orders * ctx.pool_size * len(adapter.actions),
        longest_mmdb_path=check_mmdb_paths(paths),
        stratum_counts=enrolled["stratum_counts"],
        lossless_monotone_pruning=preset["lossless_monotone_pruning"],
        retain_transient_native=protocol["retain_transient_native"],
    )
    if args.stage == "plan":
        return summary
    require(args.stage == "run", "Use plan or run for Track A")
    with exclusive(out):
        summary.update(driver.prepare(ctx))
        summary.update(ctx.prov)
        registration = digest(summary)
        freeze(out / "bank_registration.json", summary)
        pending = [h for hid, h in histories.items() if not (out / "pools" / (hid + ".json")).exists()]
        if pending:
            with driver.native_executor(min(workers, len(pending))) as pool:
                packets = dict(
                    zip(
                        (h["id"] for h in pending),
                        pool.map(lambda h: driver.prefix(ctx, h), pending),
                        strict=True,
                    )
                )
        docs, results = {}, {}
        rejected = []
        for rec in enrolled["enrolled"]:
            hid = rec["id"]
            path = out / "pools" / (hid + ".json")
            if path.exists():
                doc = checked(read(path), "pool_sha256")
                require(
                    doc["registration"] == registration
                    and doc["history_id"] == hid
                    and "truth_state" not in doc,
                    "Stale pool",
                )
            else:
                doc = _pool(ctx, histories[hid], packets[hid], registration, rec["source_stratum"])
            ctx.cleanup(ctx.scratch / "obs" / hid)
            _empty_pool(doc["pool_clean"], split, ctx.pool_size)
            if _empty_pool(doc["pool"], split, ctx.pool_size):
                rejected.append(hid)
                results[hid] = _rejection(doc)
                freeze(out / "history_summary" / f"{hid}.json", results[hid])
            else:
                docs[hid] = doc
        calibration = []
        futures = {}
        with _group_stream(ctx) as submit:
            if submit and docs:
                with ThreadPoolExecutor(max_workers=len(docs)) as outer:
                    futures = {
                        hid: outer.submit(_certify, ctx, histories[hid], docs[hid], summary, submit)
                        for hid in reversed(docs)
                    }
        for hid, doc in docs.items():
            results[hid], panel = futures[hid].result() if futures else _certify(ctx, histories[hid], doc, summary)
            if split == "calibration":
                calibration.extend(panel.values())
        report = dict(summary, histories_evaluated=len(results), results=results)
        if rejected:
            report.update(
                denominator=len(histories),
                admitted_count=len(docs),
                quality_rejected=len(rejected),
                empty_pool_histories=sorted(rejected),
            )
        if driver.paired_cost:
            report["additional_u0_replays"] = sum(
                any("paired_u0_launch" in audit for audit in read(path)["zone_metrics"].values())
                for path in (out / "scores").rglob("w*.json")
            )
        if calibration:
            report["action_band_audit"] = action_band(calibration, adapter.actions)
        seal_archive(out, "track_a_evaluation.json", report, ("pools", "scores", "truth_coverage"))
        return report


def verify_process(receipt, seed, threads, platform):
    native, process = receipt["receipt"], receipt["process"]
    require(
        native["success"] is True
        and native["seed"] == seed
        and process["exit_code"] == 0
        and native["simulation_threads"]
        == process["threads"]
        == threads
        == (1 if platform == "linux" else THREADS)
        and (platform != "linux" or process["affinity"]["last_mask"] == [process["affinity"]["cpu"]]),
        "Native process, seed or platform mismatch",
    )
