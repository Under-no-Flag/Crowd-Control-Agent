"""Canonical Paper B reporting projection layered above the SHA-256 frozen core.

This module intentionally does NOT alter any frozen execution or scoring logic
in ``open_scene_metrics_v3.py`` or ``paper_b_v4_evaluation_and_method_freeze.json``.
Instead, it provides a single-source-of-truth contract loader, method/scene
name resolver, and read-only metric projector so every experiment replay,
prospective holdout evaluation, table generator, and plotting script reports
the exact same standardized academic metrics and terminology as Chapter 5.
"""

from __future__ import annotations

from collections.abc import Sequence
from dataclasses import dataclass
from fractions import Fraction
from math import isfinite
from pathlib import Path
from statistics import mean
from typing import Any

from ..provenance import digest, read, sha
from .open_scene_metrics_v3 import Pair, Rule

CONTRACT_RELPATH = Path("config/experiments/protocols/paper_b_reporting_contract.json")
FREEZE_RELPATH = Path("config/experiments/protocols/paper_b_v4_evaluation_and_method_freeze.json")
V5_FREEZE_RELPATH = Path("config/experiments/protocols/paper_b_v5_freeze.json")
# Pin the protocol independently, including the champion settings and blind attestation.
V5_FREEZE_SHA256 = "57139b545857741cb10186396db874c937f0aec689d12696679b04a82866d261"
V5_REPORTING_LABELS = ("A5o", "V5", "V5a", "V4-OneShot")
V5_1_FREEZE_RELPATH = Path("config/experiments/protocols/paper_b_v5_1_freeze.json")
V5_1_FREEZE_SHA256 = "03c1d887c4cd6bc67c84b115f39f506e918d295b3442519294cf49111bef613b"
V5_1_REPORTING_LABELS = ("A5o", "V5", "V5a", "V5.1", "V5.1a", "V4-OneShot")


def _default_workspace() -> Path:
    return Path(__file__).resolve().parents[3]


def load_contract(workspace: Path | None = None) -> dict[str, Any]:
    root = _default_workspace() if workspace is None else Path(workspace)
    doc = read(root / CONTRACT_RELPATH)
    if doc.get("schema") != "paper_b_reporting_contract_v1":
        raise ValueError(f"Unexpected reporting contract schema: {doc.get('schema')}")
    return doc


def canonical_method_id(name: str, contract: dict[str, Any] | None = None) -> str:
    """Resolve an internal key or legacy/Chinese alias to its canonical method key."""
    doc = load_contract() if contract is None else contract
    methods = doc["methods"]
    if name in methods:
        return name
    matches = [
        key for key, spec in methods.items()
        if name in (spec.get("paper_en"), spec.get("paper_zh")) or name in spec.get("aliases", ())
    ]
    if matches:
        # The unversioned paper name remains the original primary, even if
        # the JSON members are reordered. V5 has explicit versioned aliases.
        return next((k for k in matches if methods[k].get("category") == "primary"), matches[0])
    raise KeyError(f"Unregistered Paper B method identifier or alias: {name!r}")


def method_display_name(
    name: str,
    *,
    lang: str = "zh",
    contract: dict[str, Any] | None = None,
) -> str:
    if lang not in ("zh", "en"):
        raise ValueError(f"Unsupported language {lang!r}; expected 'zh' or 'en'")
    doc = load_contract() if contract is None else contract
    key = canonical_method_id(name, doc)
    return doc["methods"][key][f"paper_{lang}"]


def method_category(name: str, contract: dict[str, Any] | None = None) -> str:
    doc = load_contract() if contract is None else contract
    key = canonical_method_id(name, doc)
    return doc["methods"][key]["category"]


def scene_spec(scene_key: str, contract: dict[str, Any] | None = None) -> dict[str, Any]:
    """Lookup scene metadata by short key (e.g. 'fzm') or full scene_id."""
    doc = load_contract() if contract is None else contract
    scenes = doc["scenes"]
    if scene_key in scenes:
        return scenes[scene_key]
    for spec in scenes.values():
        if spec.get("scene_id") == scene_key:
            return spec
    raise KeyError(f"Unregistered Paper B scene key: {scene_key!r}")


@dataclass(frozen=True)
class ProjectedPair:
    """Standardized read-only view of one frozen ``open_scene_metrics_v3.Pair``."""

    grade: str
    reasons: tuple[str, ...]
    feasible: bool | None
    hard_violated: bool | None
    any_violated: bool | None
    degraded_vs_baseline: bool | None
    legacy_harm: bool | None
    max_exceedance_ratio: float | None
    cost_delta: float
    relative_cost_change: float | None


def project_pair(pair: Pair, rule: Rule) -> ProjectedPair:
    """Project a frozen ``Pair`` into standardized physical and decision flags.

    Crucially, ``degraded_vs_baseline`` is strictly separated from
    ``hard_violated``: an intervention that reduces an existing hard violation
    without introducing any new exceedance, worsening any existing exceedance,
    or worsening a safe baseline sets ``hard_violated=True`` and
    ``degraded_vs_baseline=False``. ``legacy_harm`` preserves exact parity with
    frozen ``Pair.harm`` for backward CSV auditing.
    """
    grade, reasons = pair.classify(rule)
    feasible: bool | None = True if grade in ("C1", "C2") else (None if grade == "?" else False)

    if pair.hard:
        hard_violated: bool | None = True
    elif pair.action.missing:
        hard_violated = None
    else:
        hard_violated = False

    cost_worsened_safe_base = (
        pair.baseline.violated is False
        and pair.action.cost > pair.baseline.cost + pair.loss_tolerance
    )
    if pair.worse or cost_worsened_safe_base:
        degraded: bool | None = True
    elif pair.baseline.missing or pair.action.missing:
        degraded = None
    else:
        degraded = False

    base_cost = pair.baseline.cost
    cost_delta = pair.action.cost - base_cost
    rel_cost = (cost_delta / base_cost) if base_cost > 0 else None

    return ProjectedPair(
        grade=grade,
        reasons=reasons,
        feasible=feasible,
        hard_violated=hard_violated,
        any_violated=pair.action.violated,
        degraded_vs_baseline=degraded,
        legacy_harm=pair.harm,
        max_exceedance_ratio=pair.action.wes,
        cost_delta=cost_delta,
        relative_cost_change=rel_cost,
    )


@dataclass(frozen=True)
class DecisionRecord:
    """Instance-level evaluation record for canonical Paper B aggregation."""

    instance_id: str
    acted: bool
    has_opportunity: bool | None
    feasible: bool | None
    grade: str
    hard_violated: bool | None
    any_violated: bool | None
    degraded_vs_baseline: bool | None
    legacy_harm: bool | None
    max_exceedance_ratio: float | None = None
    baseline_cost: float | None = None
    actual_cost: float | None = None
    delay_increase_s: float | None = None
    exposure_reduction_s: float | None = None
    queries_used: int | None = None
    conditional_triggered: bool = False


def _pct(num: int, den: int) -> float | None:
    return (100.0 * num / den) if den > 0 else None


def _opt_mean(values: Sequence[float | None]) -> float | None:
    clean = [float(v) for v in values if v is not None and isfinite(v)]
    return mean(clean) if clean else None


def summarize_decisions(records: Sequence[DecisionRecord]) -> dict[str, Any]:
    """Aggregate standardized 3-dimension Paper B metrics with explicit denominators.

    Enforces a single fixed formula for ``relative_cost_change_pct`` (per-instance
    mean over records with strictly positive baseline cost) and separates
    ``hard_violation_rate_pct`` from ``baseline_degradation_rate_pct``.
    """
    n_eval = len(records)
    n_acted = sum(1 for r in records if r.acted)
    n_opp = sum(1 for r in records if r.has_opportunity is True)
    n_no_opp = sum(1 for r in records if r.has_opportunity is False)
    n_opp_unknown = sum(1 for r in records if r.has_opportunity is None)

    n_feasible_acted = sum(1 for r in records if r.acted and r.feasible is True)
    n_c1_acted = sum(1 for r in records if r.acted and r.grade == "C1")
    n_c2_acted = sum(1 for r in records if r.acted and r.grade == "C2")
    n_acted_no_opp = sum(1 for r in records if r.acted and r.has_opportunity is False)

    n_hard_viol = sum(1 for r in records if r.hard_violated is True)
    n_hard_known = sum(1 for r in records if r.hard_violated is not None)
    n_any_viol = sum(1 for r in records if r.any_violated is True)
    n_any_known = sum(1 for r in records if r.any_violated is not None)

    n_degraded = sum(1 for r in records if r.acted and r.degraded_vs_baseline is True)
    n_legacy_harm = sum(1 for r in records if r.acted and r.legacy_harm is True)

    n_cond_trig = sum(1 for r in records if r.acted and r.conditional_triggered)
    n_cond_ok = sum(
        1 for r in records if r.acted and r.conditional_triggered and r.feasible is True
    )

    rel_cost_changes = [
        100.0 * (r.actual_cost - r.baseline_cost) / r.baseline_cost
        for r in records
        if r.baseline_cost is not None
        and r.actual_cost is not None
        and r.baseline_cost > 0
        and isfinite(r.baseline_cost)
        and isfinite(r.actual_cost)
    ]

    return {
        "counts": {
            "n_evaluated": n_eval,
            "n_acted": n_acted,
            "n_feasible_acted": n_feasible_acted,
            "n_c1_acted": n_c1_acted,
            "n_c2_acted": n_c2_acted,
            "n_opportunity": n_opp,
            "n_no_opportunity": n_no_opp,
            "n_opportunity_unknown": n_opp_unknown,
            "n_acted_without_opportunity": n_acted_no_opp,
            "n_hard_violated": n_hard_viol,
            "n_hard_known": n_hard_known,
            "n_any_violated": n_any_viol,
            "n_any_known": n_any_known,
            "n_degraded_vs_baseline": n_degraded,
            "n_conditional_triggered": n_cond_trig,
            "n_conditional_feasible": n_cond_ok,
        },
        "physical_outcomes": {
            "hard_violation_rate_pct": _pct(n_hard_viol, n_hard_known),
            "any_violation_rate_pct": _pct(n_any_viol, n_any_known),
            "mean_max_exceedance_ratio_pct": _opt_mean(
                [None if r.max_exceedance_ratio is None else 100.0 * r.max_exceedance_ratio for r in records]
            ),
            "mean_exposure_reduction_s": _opt_mean([r.exposure_reduction_s for r in records]),
            "mean_delay_increase_s": _opt_mean([r.delay_increase_s for r in records]),
            "relative_cost_change_pct": _opt_mean(rel_cost_changes),
            "n_positive_baseline_cost": len(rel_cost_changes),
        },
        "decision_quality": {
            "intervention_recall_pct": _pct(n_feasible_acted, n_opp),
            "intervention_precision_pct": _pct(n_feasible_acted, n_acted),
            "false_intervention_rate_pct": _pct(n_acted_no_opp, n_no_opp),
            "baseline_degradation_rate_pct": _pct(n_degraded, n_eval),
            "rule_density_pct": _pct(n_cond_ok, n_cond_trig),
        },
        "computation": {
            "mean_sim_queries": _opt_mean(
                [None if r.queries_used is None else float(r.queries_used) for r in records]
            ),
        },
        "legacy_audit_only": {
            "legacy_eir_pct": _pct(n_feasible_acted, n_eval),
            "legacy_hair_pct": _pct(n_legacy_harm, n_eval),
            "n_legacy_harm": n_legacy_harm,
        },
    }


def intervention_f1(counts: dict[str, int]) -> Fraction | None:
    """Exact fraction from summarize_decisions, independent of displayed precision.

    Keep derived comparisons outside the frozen CSV schema. An unsuitable
    action on an opportunity consumes an action and leaves the opportunity unmet.
    """
    acted, opp = counts["n_acted"], counts["n_opportunity"]
    ok = counts["n_feasible_acted"]
    if counts["n_opportunity_unknown"]:
        return None
    if not 0 <= ok <= min(acted, opp) or max(acted, opp) > counts["n_evaluated"]:
        raise ValueError("Inconsistent intervention counts")
    return Fraction(2 * ok, acted + opp) if acted + opp else None


def risk_adjusted_intervention_f1(
    counts: dict[str, int], penalty: int | Fraction = 1,
) -> Fraction | None:
    """Risk-adjusted F1 on complete decisions, adding penalty per degraded case.

    The extra penalty is in units of one unsuitable action or one missed
    opportunity.
    """
    if not isinstance(penalty, (int, Fraction)) or penalty < 0:
        raise ValueError("Expected a nonnegative integer or rational penalty")
    base = intervention_f1(counts)
    if base is None or not penalty:
        return base
    degraded = counts["n_degraded_vs_baseline"]
    if not 0 <= degraded <= counts["n_acted"]:
        raise ValueError("Invalid number of degraded interventions")
    denominator = counts["n_acted"] + counts["n_opportunity"] + penalty * degraded
    return Fraction(2 * counts["n_feasible_acted"], denominator)


def validate_freeze_alignment(workspace: Path | None = None) -> dict[str, Any]:
    """Verify SHA-256 freeze integrity and 1-to-1 coverage in reporting contract."""
    root = _default_workspace() if workspace is None else Path(workspace)
    contract = load_contract(root)
    freeze = read(root / FREEZE_RELPATH)

    mismatched_hashes: dict[str, dict[str, str]] = {}
    for rel, expected in freeze.get("frozen_sources", {}).items():
        target = root / rel
        actual = sha(target) if target.is_file() else "<missing>"
        if actual != expected:
            mismatched_hashes[rel] = {"expected": expected, "actual": actual}

    if mismatched_hashes:
        raise AssertionError(f"Frozen SHA-256 mismatch detected: {mismatched_hashes}")

    for key, fscene in freeze["scenes"].items():
        if key not in contract["scenes"]:
            raise AssertionError(f"Frozen scene {key!r} missing from reporting contract")
        cscene = contract["scenes"][key]
        if cscene["scene_id"] != fscene["scene_id"]:
            raise AssertionError(
                f"Scene ID mismatch for {key}: {cscene['scene_id']} != {fscene['scene_id']}"
            )
        if cscene["actions"] != fscene["actions"]:
            raise AssertionError(
                f"Action menu mismatch for {key}: {cscene['actions']} != {fscene['actions']}"
            )

    primary_label = freeze["methods"]["primary"]["label"]
    if canonical_method_id(primary_label, contract) != primary_label:
        raise AssertionError(f"Primary label {primary_label!r} not canonical in reporting contract")
    if method_category(primary_label, contract) != "primary":
        raise AssertionError(f"Primary label {primary_label!r} must have category='primary'")

    for item in freeze["methods"]["incremental_suite"]:
        canonical_method_id(item["label"], contract)

    return {
        "freeze_sources_verified": len(freeze.get("frozen_sources", {})),
        "scenes_verified": sorted(freeze["scenes"].keys()),
        "primary_method": {
            "internal_label": primary_label,
            "paper_en": method_display_name(primary_label, lang="en", contract=contract),
            "paper_zh": method_display_name(primary_label, lang="zh", contract=contract),
        },
    }


def _verify_sha256(path: Path, expected: str) -> str:
    actual = sha(path) if not path.is_symlink() and path.is_file() else "<missing or linked>"
    if actual != expected:
        raise AssertionError(f"Frozen SHA-256 mismatch for {path}: expected {expected}, got {actual}")
    return actual


def validate_v5_freeze_alignment(workspace: Path | None = None) -> dict[str, Any]:
    """Verify the V4 chain, the V5 release and any locally supplied 70-history archive."""
    v4 = validate_freeze_alignment(workspace)
    if v4["freeze_sources_verified"] != 8 or v4["primary_method"]["internal_label"] != "A5o":
        raise AssertionError("Expected the eight-source V4 freeze with primary A5o")

    from .paper_b_v5_freeze import ARCHIVE, FILES, MANIFEST

    root = _default_workspace() if workspace is None else Path(workspace)
    protocol = root / V5_FREEZE_RELPATH
    protocol_sha = _verify_sha256(protocol, V5_FREEZE_SHA256)
    freeze = read(protocol)
    upstream = freeze["upstream_v4_freeze"]
    v4_sha = _verify_sha256(root / FREEZE_RELPATH, upstream["sha256"])
    for rel, expected in freeze["frozen_v5_sources"].items():
        _verify_sha256(root / rel, expected)

    contract = load_contract(root)
    registered = {key: contract["methods"].get(key) for key in V5_REPORTING_LABELS}
    if digest(registered) != freeze["reporting_methods_sha256"]:
        raise AssertionError("V5 reporting contract registration mismatch")
    method_id = freeze["method_id"]
    for alias, key in (("PhysRes-Active", "A5o"), (method_id, "V5"), (f"{method_id}:V5a", "V5a")):
        if canonical_method_id(alias, contract) != key:
            raise AssertionError(f"Incorrect reporting alias for {key}")

    # A source-only checkout is valid. A partial local archive must fail closed.
    scope = freeze["validation_scope_70h"]
    manifest_sha = None
    if (root / ARCHIVE).is_symlink():
        raise AssertionError("Linked V5 archive directory")
    if (root / ARCHIVE).exists():
        manifest_sha = _verify_sha256(root / MANIFEST, scope["sealed_archive_manifest_sha256"])
        manifest = read(root / MANIFEST)
        if set(manifest["files"]) != set(FILES):
            raise AssertionError("Incomplete V5 archive manifest")
        for name in FILES:
            _verify_sha256(root / ARCHIVE / name, manifest["files"][name])

    return {
        "upstream_v4": v4,
        "upstream_v4_sha256": v4_sha,
        "v5_freeze_sha256": protocol_sha,
        "v5_sources_verified": len(freeze["frozen_v5_sources"]),
        "primary_method": {
            "internal_label": freeze["champion_spec"]["variant"],
            "method_id": method_id,
            "paper_en": method_display_name("V5", lang="en", contract=contract),
            "paper_zh": method_display_name("V5", lang="zh", contract=contract),
        },
        "sealed_archive_verified": manifest_sha is not None,
        "sealed_archive_manifest_sha256": manifest_sha,
        "sealed_files_verified": len(FILES) if manifest_sha else 0,
    }


def validate_v5_1_freeze_alignment(workspace: Path | None = None) -> dict[str, Any]:
    """Check both upstream releases and reject any unpinned local V5.1 archive."""
    from .paper_b_v5_1_freeze import ARCHIVE, FILES, MANIFEST

    root = _default_workspace() if workspace is None else Path(workspace)
    protocol = root / V5_1_FREEZE_RELPATH
    protocol_sha = _verify_sha256(protocol, V5_1_FREEZE_SHA256)
    freeze = read(protocol)
    v5 = validate_v5_freeze_alignment(root)
    for version, path, actual in (
        ("v4", FREEZE_RELPATH, v5["upstream_v4_sha256"]),
        ("v5", V5_FREEZE_RELPATH, v5["v5_freeze_sha256"]),
    ):
        link = freeze[f"upstream_{version}_freeze"]
        if link["path"] != path.as_posix() or link["sha256"] != actual:
            raise AssertionError(f"V5.1 upstream {version} freeze mismatch")
    for rel, expected in freeze["frozen_v5_1_sources"].items():
        _verify_sha256(root / rel, expected)

    contract = load_contract(root)
    registered = {key: contract["methods"].get(key) for key in V5_1_REPORTING_LABELS}
    if digest(registered) != freeze["reporting_methods_sha256"]:
        raise AssertionError("V5.1 reporting contract registration mismatch")
    for key in ("V5.1", "V5.1a"):
        for alias in registered[key]["aliases"]:
            if canonical_method_id(alias, contract) != key:
                raise AssertionError(f"Incorrect reporting alias for {key}")

    scope = freeze["validation_scope_70h"]
    manifest_sha = None
    archive = root / ARCHIVE
    if archive.is_symlink():
        raise AssertionError("Linked V5.1 archive directory")
    if archive.exists():
        expected = scope["sealed_archive_manifest_sha256"]
        if not expected:
            raise AssertionError("Unpinned V5.1 archive: manifest.json SHA-256 is pending")
        manifest_sha = _verify_sha256(root / MANIFEST, expected)
        files = read(root / MANIFEST)["files"]
        if set(files) != set(FILES) or {p.name for p in archive.iterdir()} != {*FILES, MANIFEST.name}:
            raise AssertionError("Unexpected V5.1 archive file set")
        for name in FILES:
            _verify_sha256(archive / name, files[name])

    return {
        "upstream_v4": v5["upstream_v4"],
        "upstream_v4_sha256": v5["upstream_v4_sha256"],
        "upstream_v5": v5,
        "upstream_v5_sha256": v5["v5_freeze_sha256"],
        "v5_1_freeze_sha256": protocol_sha,
        "v5_1_sources_verified": len(freeze["frozen_v5_1_sources"]),
        "primary_method": {
            "internal_label": freeze["champion_spec"]["variant"],
            "method_id": freeze["method_id"],
            "paper_en": method_display_name("V5.1", lang="en", contract=contract),
            "paper_zh": method_display_name("V5.1", lang="zh", contract=contract),
        },
        "sealed_archive_verified": manifest_sha is not None,
        "sealed_archive_manifest_sha256": manifest_sha,
        "sealed_files_verified": len(FILES) if manifest_sha else 0,
    }
