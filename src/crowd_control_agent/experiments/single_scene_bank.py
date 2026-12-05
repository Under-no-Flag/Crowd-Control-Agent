"""Unified CLI entry for the offline single-scene bank preflight and audit."""
from collections import Counter
from pathlib import Path

from ..config.experiment import identifier
from ..evaluation import single_scene_bank as admission
from ..evaluation import urban_oracle
from ..provenance import digest, exclusive, freeze, read, sha


def _source(root, relative):
    path = (root / relative).resolve()
    admission.require(path.is_relative_to(root) and path.is_file(), "Missing or external bank input")
    return path


def _check(path, expected):
    admission.require(path.is_file() and digest(read(path)) == digest(expected),
                      f"Changed or missing frozen bank input: {path}")


def command(args, preset):
    admission.require(args.workers in (None, 1) and all(getattr(args, name, None) is None
                      for name in ("config", "initializer", "policy", "assessment", "bank_dir")),
                      "Single-scene preflight is an offline data task; no model overrides or native workers")
    root = args.workspace.resolve()
    folder = (args.out or root / "artifacts/unified").resolve() / identifier(preset["id"])
    if preset["kind"] == "archive_diagnostic":
        admission.require(args.stage == "diagnose", "Use diagnose for the interrupted point-truth archive")
        archive = (root / preset["archive"]).resolve()
        admission.require(archive.is_relative_to(root) and not folder.is_relative_to(archive),
                          "Keep the diagnostic separate from the source archive")
        result = admission.audit_partial_truth(archive)
        with exclusive(folder):
            freeze(folder / "diagnostic.json", result)
        return {**result, "report": str(folder / "diagnostic.json")}

    admission.require(preset["kind"] == "abstract_preflight"
                      and args.stage in ("plan", "register", "evaluate", "verify"),
                      "Use plan, register, evaluate or verify for the non-spatial bank preflight")
    protocol_file = _source(root, preset["protocol"])
    index_file = _source(root, preset["reference_index"])
    protocol, reference = read(protocol_file), read(index_file)
    registry = admission.build_registry(protocol, reference)
    result = {"scene": registry["scene"], "scope": registry["scope"],
              "candidate_counts": dict(Counter(r["split"] for r in registry["records"])),
              "source_strata": {split: dict(Counter(r["source_stratum"] for r in registry["records"]
                                                    if r["split"] == split)) for split in admission.SPLITS},
              "quotas": registry["quotas"], "random_stream_lengths": admission.STREAMS,
              "registry_digest": digest(registry), "formal_benchmark_allowed": False,
              "native_branches_launched": 0}
    if args.stage == "plan":
        return result

    sources = {"preset": sha(_source(root, f"config/experiments/presets/{identifier(args.preset)}.json")),
               "protocol": sha(protocol_file), "reference_index": sha(index_file),
               "entry": sha(Path(__file__)), "admission": sha(Path(admission.__file__)),
               "oracle": sha(Path(urban_oracle.__file__))}
    frozen = {"protocol.json": protocol, "reference_index.json": reference,
              "registration.json": registry,
              "release.json": {"schema": 1, "status": "abstract_preflight_only", "sources": sources,
                               "registry_digest": digest(registry), "formal_benchmark_allowed": False}}
    with exclusive(folder):
        for name, content in frozen.items():
            if args.stage == "register":
                freeze(folder / name, content)
            else:
                _check(folder / name, content)
        if args.stage == "register":
            return {**result, "registration": str(folder / "registration.json")}
        evidence = read(args.reference)
        report = {**admission.preflight(registry, evidence), "registry_digest": digest(registry),
                  "label_evidence_digest": digest(evidence)}
        if args.stage == "evaluate":
            freeze(folder / "label_evidence.json", evidence)
            freeze(folder / "preflight.json", report)
        else:
            _check(folder / "label_evidence.json", evidence)
            _check(folder / "preflight.json", report)
        return {**report, "report": str(folder / "preflight.json"), "verified": args.stage == "verify"}
