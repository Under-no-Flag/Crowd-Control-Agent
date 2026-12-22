"""Track A v4 calibration from sealed, single-order calibration banks only."""

from pathlib import Path

import numpy as np

from ..experiments.track_a import bund, lkf
from ..experiments.track_a import phase3_core as core
from ..methods.assessment.paper_b_v2.rkhs_socp_v4 import LayeredModel
from ..provenance import read, sha
from .v4_diagnostics import rates


def summarize_rates(samples, cells_per_history):
    """Fit the pooled radius and evaluate full-history holdouts, weighted by complete cells."""
    samples = {key: np.asarray(values, dtype=float) for key, values in samples.items()}
    if len(samples) < 2 or any(
        x.ndim != 1 or len(x) > cells_per_history or not np.isfinite(x).all() for x in samples.values()
    ):
        raise ValueError("Invalid calibration samples")

    def radius(exclude=None):
        train = np.concatenate([x for key, x in samples.items() if key != exclude])
        if not train.size:
            raise ValueError("No complete training cells")
        value = float(np.quantile(train, 0.90, method="higher"))
        if not 0 < value <= 4:
            raise ValueError("Calibration out of supported range")
        return value

    loo = {key: radius(key) for key in samples}
    covered = sum(int((x <= loo[key]).sum()) for key, x in samples.items())
    complete = sum(map(len, samples.values()))
    total = cells_per_history * len(samples)
    return {
        "calibrated_radius": radius(),
        "histories": len(samples),
        "total_cells": total,
        "grid_complete_cells": complete,
        "missing_cells": total - complete,
        "loo_covered_cells": covered,
        "loo_coverage_rate": covered / complete,
        "per_history_loo_radii": loo,
        "quantile": 0.9,
        "quantile_method": "higher",
    }


def _history_rates(bank, task, adapter, soft):
    observed = {}
    macro = {}
    for world in task.pool:
        wi = world.world_id
        row = read(bank / "scores" / task.history_id / "o0" / f"w{wi}.json")
        if not (
            row["split"] == "calibration"
            and row["history_id"] == task.history_id
            and row["order_index"] == 0
            and row["seed"] == task.search_seeds[0]
            and row["world_index"] == wi
            and row["state"] == world.features
            and set(row["scores"]) == set(task.actions)
        ):
            raise ValueError("Calibration branch mismatch")
        macro[wi] = {}
        for action in task.actions:
            signed = core.signed_archive_outcome(
                core.BranchOutcome(
                    **row["scores"][action], facility_summaries=row["facility_summaries"][action]
                ),
                adapter.duration_thresholds,
            )
            y = core.outcome(row, action)
            if signed.margin != y.margin or signed.facility_margins != y.facility_margins:
                raise ValueError("Calibration margin mismatch")
            observed[wi, action, 0] = y
            macro[wi][action] = adapter.predict_macro(task, world, action)
    return rates(LayeredModel(task, macro, soft=soft), observed)


def compute_scene_cal_radius(root, scene, cal_archive=None):
    """Reconstruct n15 calibration tasks, without opening any other bank."""
    root = Path(root).absolute()
    if scene not in ("lkf", "bund"):
        raise ValueError("Unsupported calibration scene")
    name = f"{scene}_ta_cal"
    bank = root / "native_banks" / name
    if cal_archive is not None and root / cal_archive != bank:
        raise ValueError("Expected the scene calibration archive")
    report = core.archive(bank, "track_a_evaluation.json", ("pools", "scores"))
    config = root / "config/experiments"
    preset = read(config / "presets" / f"{name}.json")
    spec = read(config / "protocols/paper_b_v4_evaluation_and_method_freeze.json")["scenes"][scene]
    for field, key in (
        ("protocol", "protocol"),
        ("histories_file", "histories"),
        ("scene_config", "scene"),
        ("capacity_config", "capacity"),
    ):
        if sha(root / preset[field]) != report[key + "_sha256"]:
            raise ValueError(f"Changed calibration input: {field}")
    histories = {
        h["id"]: h
        for h in read(root / preset["histories_file"])["histories"]
        if h["split"] == "calibration"
    }
    if not (
        report["id"] == name
        and report["seed_stream"] == "search"
        and report["orders"] == 1
        and len(histories) == 10
        and set(report["results"]) == set(histories)
        and report["pool_size"] == 32
        and report["actions"] == 6
    ):
        raise ValueError("Expected ten calibration histories with one 32x6 order")
    adapter_cls, build = (
        (bund.BundSceneAdapter, bund.build_bund_benchmark_task)
        if scene == "bund"
        else (lkf.LKFSceneAdapter, lkf.build_lkf_benchmark_task)
    )
    adapter = adapter_cls(root, scene_id=spec["scene_id"])
    protocol = read(root / preset["protocol"])
    geometry = read(root / preset["scene_config"])
    samples = {}
    for hid, history in sorted(histories.items()):
        pool = read(bank / "pools" / f"{hid}.json")
        if pool["split"] != "calibration" or len(pool["pool"]["worlds"]) != 32:
            raise ValueError("Invalid calibration pool")
        task = build(pool, history, geometry, protocol, adapter, noise=0.15, budget=96)
        samples[hid] = _history_rates(bank, task, adapter, spec["soft"])
    return summarize_rates(samples, 32 * 6)
