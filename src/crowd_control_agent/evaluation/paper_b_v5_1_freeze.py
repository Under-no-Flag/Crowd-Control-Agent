"""Validate and publish one closed V5.1 replay, without opening banks or truth."""

from dataclasses import asdict
from pathlib import Path
from shutil import copyfile
from tempfile import TemporaryDirectory
from typing import Any

from ..provenance import read, sha, write
from . import paper_b_reporting as reporting
from .paper_b_v5_freeze import FILES, SCENES, _check_panels

SOURCE = Path("out/step0-20261224/v5_1-champ-closed")
ARCHIVE = Path("out/paper_b_v5_1_sealed_70h")
MANIFEST = ARCHIVE / "manifest.json"


def _manifest(root, folder, freeze):
    from ..methods.assessment.paper_b_v2 import physres_v5_1 as method

    run = read(folder / "run.json")
    scope = freeze["validation_scope_70h"]
    expected = {
        "preset": "paper_b_v5_1_champion_eval",
        "scenes": SCENES,
        "tracks": scope["tracks"],
        "budgets": list(reversed(method.BUDGETS)),
        "taxonomies": scope["taxonomies"],
        "mode": scope["mode"],
        "deliveries": scope["deliveries"],
        "variants": {v: asdict(method.VARIANTS[v]) for v in method.ACTIVE},
        "fallback_rule_limit": method.FALLBACK_RULE_LIMIT,
        "new_simulations": 0,
        "freeze_sha256": freeze["upstream_v4_freeze"]["sha256"],
        "verified": 8,
        "v5_freeze_sha256": freeze["upstream_v5_freeze"]["sha256"],
        "v5_sources_verified": 4,
        "v5_1_sources_verified": len(freeze["frozen_v5_1_sources"]),
        "reporting_sha256": sha(root / reporting.CONTRACT_RELPATH),
        "skipped_baseline_seals": [],
    }
    # A byte-identical reproduction retains the pre-seal protocol hash in run.json.
    # Once pinned, the manifest authenticates those bytes, including run.json.
    if scope["sealed_archive_manifest_sha256"] is None:
        expected["v5_1_freeze_sha256"] = reporting.V5_1_FREEZE_SHA256
    for key, value in expected.items():
        if run.get(key) != value:
            raise ValueError(f"Unexpected V5.1 run metadata: {key}")
    empty = {"count": 0, "keys": [], "by_scene_track_seed": []}
    bucket = dict.fromkeys((*method.ACTIVE, "union"), empty)
    if read(folder / "missing_keys.json") != {"B32": bucket, "all": bucket}:
        raise ValueError("Incomplete V5.1 cache closure in missing_keys.json")

    # The two releases have the same grid, ledger and paired endpoint invariants.
    decisions, rows = _check_panels(folder, run)
    return {
        "schema": "paper_b_v5_1_sealed_70h_v1",
        "frozen_date": freeze["frozen_date"],
        "source": SOURCE.as_posix(),
        "scenes": SCENES,
        "total_histories": sum(SCENES.values()),
        "budgets": sorted(run["budgets"]),
        "tracks": run["tracks"],
        "taxonomies": run["taxonomies"],
        "deliveries": run["deliveries"],
        "variants": list(method.ACTIVE),
        "mode": run["mode"],
        "unique_decisions": decisions,
        "row_counts": rows,
        "cache_misses": 0,
        "missing_histories": 0,
        "upstream_v4_freeze": {
            **freeze["upstream_v4_freeze"],
            "frozen_sources": read(root / reporting.FREEZE_RELPATH)["frozen_sources"],
        },
        "upstream_v5_freeze": freeze["upstream_v5_freeze"],
        "v5_1_freeze_sha256_at_run": run["v5_1_freeze_sha256"],
        "reporting_sha256_at_run": run["reporting_sha256"],
        "files": {name: sha(folder / name) for name in FILES},
    }


def seal_v5_1_70h_archive(workspace: Path | None = None) -> dict[str, Any]:
    """Publish once. Pin the initial manifest and protocol digests before validation."""
    root = reporting._default_workspace() if workspace is None else Path(workspace)
    source, dest = root / SOURCE, root / ARCHIVE
    if dest.exists() or dest.is_symlink():
        raise FileExistsError(f"V5.1 archive already exists: {dest}")
    reporting.validate_v5_1_freeze_alignment(root)
    freeze = read(root / reporting.V5_1_FREEZE_RELPATH)
    expected = freeze["validation_scope_70h"]["sealed_archive_manifest_sha256"]
    if source.is_symlink() or not source.is_dir():
        raise ValueError(f"Expected the V5.1 replay directory at {source}")
    with TemporaryDirectory(dir=dest.parent) as tmp:
        stage = Path(tmp) / dest.name
        stage.mkdir()
        for name in FILES:
            src = source / name
            if src.is_symlink() or not src.is_file():
                raise ValueError(f"Expected a regular replay file: {src}")
            copyfile(src, stage / name)
        manifest = _manifest(root, stage, freeze)
        if manifest["files"] != {name: sha(source / name) for name in FILES}:
            raise ValueError("V5.1 replay changed during copy")
        write(stage / MANIFEST.name, manifest)
        if expected is not None and sha(stage / MANIFEST.name) != expected:
            raise ValueError("Replay differs from the frozen V5.1 archive")
        for path in stage.iterdir():
            path.chmod(0o444)
        stage.rename(dest)
    return manifest
