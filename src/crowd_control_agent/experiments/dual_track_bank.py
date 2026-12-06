"""Unified CLI for an abstract, independently sealed dual-track bank pilot."""
from pathlib import Path

from ..config.experiment import identifier
from ..evaluation import dual_track_bank as bank, urban_oracle_v2
from ..provenance import digest, exclusive, freeze, read, sha


def _source(root, relative):
    path = (root / relative).resolve()
    if not path.is_relative_to(root) or not path.is_file():
        raise ValueError("Missing or external bank input")
    return path


def _check(path, expected):
    if not path.is_file() or digest(read(path)) != digest(expected):
        raise ValueError(f"Changed or missing frozen bank input: {path}")


def command(args, preset):
    if (args.stage not in ("plan", "register", "evaluate", "verify")
            or args.workers not in (None, 1)
            or any(getattr(args, k, None) is not None for k in
                   ("config", "initializer", "policy", "assessment", "bank_dir", "frozen_workspace"))
            or preset.get("formal_benchmark_allowed") is not False
            or preset.get("kind") != "abstract_preflight"):
        raise ValueError("Dual-track pilot is offline only; use plan, register, evaluate or verify without overrides")
    root = args.workspace.resolve()
    protocol_file = _source(root, preset["protocol"])
    reference_file = _source(root, preset["reference_index"])
    protocol, reference = read(protocol_file), read(reference_file)
    registry = bank.build_dual_track_registry(protocol, reference)
    result = {"scope": registry["scope"], "registry_digest": digest(registry),
              "candidate_budget": protocol["candidate_budget"],
              "candidate_counts": {t: sum(r["track"] == t for r in registry["records"]) for t in bank.TRACKS},
              "formal_benchmark_allowed": False, "native_branches_launched": 0}
    if args.stage == "plan":
        return result
    if args.out is None:
        raise ValueError("Supply --out for the abstract pilot; no default native artifact directory")
    folder = (args.out.resolve() / identifier(preset["id"])).resolve()
    if folder.is_relative_to((root / "artifacts").resolve()):
        raise ValueError("Keep abstract pilot output outside artifacts/")
    if args.stage != "register" and not folder.is_dir():
        raise ValueError("Missing registered abstract pilot; register before evaluation or verification")
    sources = {"preset": sha(_source(root, f"config/experiments/presets/{identifier(args.preset)}.json")),
               "protocol": sha(protocol_file), "reference_index": sha(reference_file),
               "entry": sha(Path(__file__)), "bank": sha(Path(bank.__file__)),
               "oracle": sha(Path(urban_oracle_v2.__file__))}
    frozen = {"protocol.json": protocol, "reference_index.json": reference,
              "registration.json": registry,
              "release.json": {"schema": 2, "status": "abstract_preflight_only", "sources": sources,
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
        if not isinstance(evidence, dict) or set(evidence) != {
                "track_a", "track_b", "prescreen_log", "identifiability"}:
            raise ValueError("Require segregated track evidence, prescreen log and identifiability inputs")
        try:
            report = {**result, "evidence_digest": digest(evidence),
                      "track_a": bank.evaluate_track_a(registry, evidence["track_a"]),
                      "track_b": bank.register_track_b_funnel(registry, evidence["prescreen_log"], evidence["track_b"]),
                      "identifiability": bank.audit_identifiability_and_band(**evidence["identifiability"])}
        except (KeyError, TypeError) as exc:
            raise ValueError("Invalid offline evidence") from exc
        for name, content in (("label_evidence.json", evidence), ("evaluation.json", report)):
            if args.stage == "evaluate":
                freeze(folder / name, content)
            else:
                _check(folder / name, content)
        return {**report, "report": str(folder / "evaluation.json"), "verified": args.stage == "verify"}
