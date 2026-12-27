"""Seal the closed V5 replay without accessing simulation banks or held-out truth."""

import csv
import json
from collections import defaultdict
from dataclasses import asdict
from itertools import product
from pathlib import Path
from shutil import copyfile
from tempfile import TemporaryDirectory
from typing import Any

from ..provenance import read, sha, write
from . import paper_b_reporting as reporting

SOURCE = Path("out/step0-20261224/v5-champ-closed")
ARCHIVE = Path("out/paper_b_v5_sealed_70h")
MANIFEST = ARCHIVE / "manifest.json"
FILES = (
    "histories.csv",
    "summary.csv",
    "mcnemar.csv",
    "missing_keys.json",
    "run.json",
    "report.md",
)
SCENES = {"fzm": 24, "itw": 22, "lkf": 24}
ENDPOINTS = (
    "recall",
    "false_intervention",
    "hard_violated",
    "any_violated",
    "degraded_vs_baseline",
)


def _rows(folder, name):
    with (folder / name).open(encoding="utf-8", newline="") as stream:
        yield from csv.DictReader(stream)


def _check_panels(folder, run):
    """Require one row per key, not just the right total number of rows."""
    axes = ("track", "budget", "taxonomy", "delivery", "variant")
    slices = list(
        product(
            run["tracks"],
            map(str, run["budgets"]),
            run["taxonomies"],
            run["deliveries"],
            run["variants"],
        )
    )
    counts = {**SCENES, "pooled": sum(SCENES.values())}
    groups = {(scene, *s) for scene, s in product(counts, slices)}

    def group(row):
        key = (row["scene"], *(row[k] for k in axes))
        if key not in groups or row["mode"] != run["mode"] or row["ranked"] != "True":
            raise ValueError(f"Unexpected V5 panel: {key}")
        return key

    histories = defaultdict(set)
    ids = defaultdict(set)
    traces = {}
    for row in _rows(folder, "histories.csv"):
        key = group(row)
        scene, history = row["scene"], row["history"]
        if scene not in SCENES or not history or history in histories[key]:
            raise ValueError(f"Invalid or duplicate history: {key}, {history}")
        if (
            row["cache_closed"] != "True"
            or row["cache_misses"] != "0"
            or json.loads(row["missing_keys"]) != []
            or not json.loads(row["result"])
            or not json.loads(row["reference"])
        ):
            raise ValueError(f"Unclosed V5 history: {key}, {history}")
        paid = sum(json.loads(row["search_by_action"]).values()) + int(
            row["confirmation_queries"]
        )
        if paid != int(row["queries_used"]) or not 0 < paid <= int(row["budget"]):
            raise ValueError(f"Inconsistent query ledger: {key}, {history}")
        # Taxonomy and delivery are four projections of one paid decision.
        decision = scene, history, row["track"], row["budget"], row["variant"]
        trace = row["search_by_action"], row["confirmation_queries"], row["attempts"]
        if traces.setdefault(decision, trace) != trace:
            raise ValueError(f"Inconsistent V5 decision trace: {decision}")
        histories[key].add(history)
        ids[scene].add(history)

    for scene, n in SCENES.items():
        if len(ids[scene]) != n or any(
            histories[scene, *s] != ids[scene] for s in slices
        ):
            raise ValueError(f"Incomplete V5 history grid: {scene}")

    summaries = set()
    for row in _rows(folder, "summary.csv"):
        key = group(row)
        n = counts[row["scene"]]
        if (
            key in summaries
            or row["missing_histories"] != "0"
            or row["cache_misses"] != "0"
            or any(
                int(row[k]) != n
                for k in (
                    "histories",
                    "scored",
                    "closed_histories",
                    "cache_closed_histories",
                )
            )
        ):
            raise ValueError(f"Duplicate or unclosed V5 summary: {key}")
        summaries.add(key)
    if summaries != groups:
        raise ValueError("Incomplete V5 summary grid")

    tests = set()
    for row in _rows(folder, "mcnemar.csv"):
        key = group(row), row["endpoint"]
        if key in tests or row["endpoint"] not in ENDPOINTS:
            raise ValueError(f"Unexpected or duplicate V5 endpoint: {key}")
        tests.add(key)
    if len(tests) != len(groups) * len(ENDPOINTS):
        raise ValueError("Incomplete V5 McNemar grid")
    return len(traces), {
        "histories.csv": sum(map(len, histories.values())),
        "summary.csv": len(summaries),
        "mcnemar.csv": len(tests),
    }


def _manifest(root, folder):
    from ..methods.assessment.paper_b_v2 import physres_v5, v5_gate

    run = read(folder / "run.json")
    upstream = root / reporting.FREEZE_RELPATH
    expected = {
        "preset": "paper_b_v5_champion_eval",
        "scenes": SCENES,
        "tracks": ["n15", "n00"],
        "budgets": list(reversed(physres_v5.BUDGETS)),
        "taxonomies": ["Tax-S", "Tax-H"],
        "mode": "M-Mitig",
        "deliveries": ["仅直接下发", "含即时条件触发"],
        "variants": {v: asdict(v5_gate.VARIANTS[v]) for v in physres_v5.ACTIVE},
        "new_simulations": 0,
        "freeze_sha256": sha(upstream),
        "verified": 8,
        "skipped_baseline_seals": [],
    }
    for key, value in expected.items():
        if run.get(key) != value:
            raise ValueError(f"Unexpected V5 run metadata: {key}")
    empty = {"count": 0, "keys": [], "by_scene_track_seed": []}
    bucket = dict.fromkeys((*physres_v5.ACTIVE, "union"), empty)
    if read(folder / "missing_keys.json") != {"B32": bucket, "all": bucket}:
        raise ValueError("Incomplete V5 cache closure in missing_keys.json")

    decisions, rows = _check_panels(folder, run)
    return {
        "schema": "paper_b_v5_sealed_70h_v1",
        "frozen_date": "2026-12-25",
        "source": SOURCE.as_posix(),
        "scenes": SCENES,
        "total_histories": sum(SCENES.values()),
        "budgets": sorted(run["budgets"]),
        "tracks": run["tracks"],
        "taxonomies": run["taxonomies"],
        "deliveries": run["deliveries"],
        "variants": list(physres_v5.ACTIVE),
        "mode": run["mode"],
        "unique_decisions": decisions,
        "row_counts": rows,
        "cache_misses": 0,
        "missing_histories": 0,
        "upstream_v4_freeze": {
            "path": reporting.FREEZE_RELPATH.as_posix(),
            "sha256": run["freeze_sha256"],
            "frozen_sources": read(upstream)["frozen_sources"],
        },
        # This is the contract used at replay time, before the V5 aliases were added.
        "reporting_sha256_at_run": run["reporting_sha256"],
        "files": {name: sha(folder / name) for name in FILES},
    }


def seal_v5_70h_archive(workspace: Path | None = None) -> dict[str, Any]:
    """Check the staged bytes, then publish once. Never overwrite a prior seal."""
    root = reporting._default_workspace() if workspace is None else Path(workspace)
    source, dest = root / SOURCE, root / ARCHIVE
    if dest.exists() or dest.is_symlink():
        raise FileExistsError(f"V5 archive already exists: {dest}")
    reporting.validate_v5_freeze_alignment(root)
    scope = read(root / reporting.V5_FREEZE_RELPATH)["validation_scope_70h"]
    if source.is_symlink() or not source.is_dir():
        raise ValueError(f"Expected the V5 replay directory at {source}")
    with TemporaryDirectory(dir=dest.parent) as tmp:
        stage = Path(tmp) / dest.name
        stage.mkdir()
        for name in FILES:
            src = source / name
            if src.is_symlink() or not src.is_file():
                raise ValueError(f"Expected a regular replay file: {src}")
            copyfile(src, stage / name)
        manifest = _manifest(root, stage)
        if manifest["files"] != {name: sha(source / name) for name in FILES}:
            raise ValueError("V5 replay changed during copy")
        write(stage / MANIFEST.name, manifest)
        if sha(stage / MANIFEST.name) != scope["sealed_archive_manifest_sha256"]:
            raise ValueError("Replay differs from the frozen V5 archive")
        for path in stage.iterdir():
            path.chmod(0o444)
        stage.rename(dest)
    return manifest
