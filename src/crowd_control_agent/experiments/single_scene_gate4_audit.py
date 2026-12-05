"""Versioned read-only Gate 4 status snapshots via the unified CLI."""
from pathlib import Path

from ..config.experiment import identifier
from ..evaluation import point_truth_quality, single_scene_gate4_audit, single_scene_bank
from ..evaluation.single_scene_gate4_audit import report, require
from ..provenance import digest, exclusive, freeze, read, sha, write


def command(args, preset):
    require(args.stage in ("diagnose", "verify") and args.workers in (None, 1)
            and all(getattr(args, name, None) is None for name in ("config", "initializer", "policy", "assessment", "bank_dir")),
            "Use diagnose or verify for read-only single-scene evidence inventory")
    root = args.workspace.resolve()
    folder = (args.out or root / "artifacts/unified").resolve() / identifier(preset["id"])
    archives = [(root / preset[key]).resolve() for key in ("candidate_archive", "acceptance_archive",
                "development_prefix_archive", "development_projection_archive", "point_truth_archive")]
    require(not any(folder.is_relative_to(p) for p in archives), "Keep reports separate from archived evidence")
    data = {**report(root, preset), "audit_sources": {
        "preset": sha(root / "config/experiments/presets" / (identifier(args.preset) + ".json")),
        "entry": sha(Path(__file__)), "inventory": sha(Path(single_scene_gate4_audit.__file__)),
        "point_truth_audit": sha(Path(single_scene_bank.__file__)),
        "quality_mask": sha(Path(point_truth_quality.__file__)),
    }}
    snapshot = folder / "snapshots" / (digest(data) + ".json")
    with exclusive(folder):
        if args.stage == "diagnose":
            freeze(snapshot, data)
            write(folder / "current_status.json", {"snapshot": snapshot.relative_to(folder).as_posix(), "result": data})
        else:
            require(args.reference.resolve() == snapshot.resolve() and snapshot.is_file()
                    and digest(read(snapshot)) == digest(data), "Evidence changed or snapshot has not been recorded")
    return {**data, "snapshot": str(snapshot), "verified": args.stage == "verify"}
