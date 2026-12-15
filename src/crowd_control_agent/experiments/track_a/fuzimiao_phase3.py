"""Fuzimiao bindings and backwards-compatible Phase 3 API."""

import sys
from concurrent.futures import ProcessPoolExecutor, ThreadPoolExecutor
from contextlib import contextmanager
from dataclasses import dataclass, field

from ...methods.assessment.paper_b_v2.adapters.fuzimiao import FuzimiaoSceneAdapter
from ...orchestration import fuzimiao_wine
from . import fuzimiao as fzm
from . import phase3_core as core
from .common import require
from .phase3_core import *  # noqa: F403
from .phase3_core import _CacheMissError, _holm, _ranks, _wilcoxon

build_fuzimiao_benchmark_task = core.build_benchmark_task


def facility_menu(cap):
    return sorted(
        [
            ("boundary", "outside_pending_people"),
            *((k, "rolling_flow") for k in cap["rolling_people"]),
            *(
                (k, m)
                for k in cap["occupancy_people"]
                if k not in cap["buffer_facilities"]
                for m in ("occupancy_people", "density_duration_s", "low_speed_duration_s")
            ),
        ]
    )


def verify_receipt(receipt, seed, aid, threads, roster, platform):
    native, process = receipt["receipt"], receipt["process"]
    require(
        native["seed"] == seed
        and native["action"] == aid
        and native["success"] is True
        and native["simulation_threads"] == threads == process["threads"]
        and native["population_sha256"] == roster
        and native["formal_benchmark_allowed"] is True
        and process["exit_code"] == 0
        and (platform != "linux" or "affinity" in process),
        "Native receipt identity or platform mismatch",
    )


@contextmanager
def native_executor(workers):
    if sys.platform == "linux":
        with fuzimiao_wine.wine_executor(workers, slot_limit=workers) as pool:
            yield pool
    else:
        with fzm.reserve_workers(workers, fzm.THREADS), ThreadPoolExecutor(max_workers=workers) as pool:
            yield pool


def job(self, hid, state, seed, aid):
    action = next(a for a in self.scene["actions"] if a["id"] == aid)
    return fzm.build_job(
        self.root,
        self.scene,
        self.geometry,
        self.layout,
        self.histories[hid],
        state,
        seed,
        action,
        wine=sys.platform == "linux",
        threads=self.threads,
        formal_benchmark_allowed=True,
    )


def batch(self, jobs):
    fzm._run_jobs([(folder, job) for folder, job in jobs], wine=sys.platform == "linux", workers=self.workers)
    with ProcessPoolExecutor(max_workers=min(self.workers, len(jobs))) as pool:
        futures = [
            pool.submit(fzm.replay_track_a_branch, folder, job, self.adapter.capacity) for folder, job in jobs
        ]
        return [future.result() for future in futures]


def run_native(ctx, folder, job):
    run = fuzimiao_wine.run_native if sys.platform == "linux" else fzm.massmotion.run_native_job
    run(folder, job, fzm.PRODUCTS, fzm.WORKER, fzm.KEY)


def replay_task(ctx, folder, job, _):
    return fzm.replay_track_a_branch, (folder, job, ctx.adapter.capacity)


def run_cell(ctx, folder, job):
    run_native(ctx, folder, job)
    return fzm.replay_track_a_branch(folder, job, ctx.adapter.capacity)


def driver():
    return core.SceneDriver(
        "fuzimiao",
        build_fuzimiao_benchmark_task,
        fzm.hidden_truth_state,
        verify_receipt,
        lambda ctx: facility_menu(ctx.adapter.capacity),
        job,
        batch,
        run_cell,
        native_executor,
        run_native=run_native,
        replay_task=replay_task,
    )


@dataclass
class Stage(core.Stage):
    driver: core.SceneDriver = field(default_factory=driver)


def command(args, preset, root, out, scene, protocol, enrolled, geometry, layout, workers, threads):
    adapter = FuzimiaoSceneAdapter(root, scene_id=scene["id"])
    return core.command(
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
        adapter=adapter,
        driver=driver(),
    )
