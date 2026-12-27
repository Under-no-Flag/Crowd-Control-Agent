"""Shared Track A enrollment, prefix calibration, identifiability audit, and CLI router."""

from __future__ import annotations

from collections import Counter
from itertools import product
from math import isfinite
from pathlib import Path
import sys

from ...config.experiment import identifier
from ...evaluation import dual_track_bank as bank
from ...evaluation import urban_prefix_calibration as calibration
from ...observations.urban_compatibility import compatible_pool
from ...orchestration.native_capacity import MAX_WORKERS, THREADS
from ...provenance import digest, freeze, read

BENCHMARK = "paper_b_multiscene_track_a"
SPLITS = ("calibration", "validation", "ood")
DEFAULT_IDENTIFIABILITY = {"min_rank": 3, "max_zero_dims": 1, "max_disc_share": 0.80}
DEFAULT_ACTION_BAND = {"min_safe_rate": 0.30}


def require(ok: bool, why: str) -> None:
    if not ok:
        raise ValueError(why)


def _finite(value) -> bool:
    return type(value) in (int, float) and isfinite(value)


def forecast_domain_filtered(bounds: dict, forecast: dict) -> dict:
    """Restrict feature bounds using only issue-time forecast entries that declare a range."""
    filtered = {
        k: v
        for k, v in forecast.items()
        if k in bounds and isinstance(v, dict) and "range" in v
    }
    if not filtered:
        return dict(bounds)
    return calibration.forecast_domain(bounds, filtered)


def validate_protocol(protocol: dict) -> None:
    """Verify Gate 4 / Tier D Track A protocol invariants."""
    require(protocol.get("schema") == 2, "Track A protocol requires schema == 2")
    require(isinstance(protocol.get("draw_namespace"), str) and bool(protocol["draw_namespace"]), "Missing draw_namespace")
    require(protocol.get("stop_rule") == "fixed_input_strata_zero_rejection", "Invalid stop_rule")
    track_a = protocol.get("track_a") or {}
    require(track_a.get("admission_rule") == "zero_rejection_on_quality_pass", "Track A requires zero rejection")
    require(track_a.get("oracle_version") == 2, "Track A requires oracle_version == 2")
    require(track_a.get("mece_regimes") == ["0", "I", "II", "III", "IV-a", "IV-b"], "MECE regime list mismatch")
    track_b = protocol.get("track_b") or {}
    require(track_b.get("included_in_main_denominator") is False, "Track B must stay excluded from main denominator")
    require(track_b.get("formal_benchmark_allowed") is False, "Track B must not enter formal benchmark")
    require(type(protocol.get("pool_size")) is int and protocol["pool_size"] >= 12, "Invalid pool_size")
    require(_finite(protocol.get("tau_cond")) and 0 < protocol["tau_cond"] <= 1, "Invalid tau_cond")
    require(_finite(protocol.get("pool_noise_fraction", 0.15)) and 0 <= protocol.get("pool_noise_fraction", 0.15) <= 1,
            "Invalid pool_noise_fraction")
    require(type(protocol.get("retain_transient_native")) is bool, "retain_transient_native must be explicit bool")
    streams = protocol.get("random_streams") or {}
    require(set(streams) == set(bank.STREAMS) and all(type(v) is int and v >= 3 for v in streams.values()),
            "random_streams must specify search, label_certification, final_evaluation >= 3")
    bounds = protocol.get("feature_bounds") or {}
    require(len(bounds) >= 4 and all(len(v) == 2 and _finite(v[0]) and _finite(v[1]) and v[0] < v[1]
                                     for v in bounds.values()), "Invalid feature_bounds")
    strata = protocol.get("load_strata") or []
    require(len(strata) >= 4, "Require at least 4 physical load strata")
    names = set()
    for s in strata:
        require(set(s) == {"name", "feature", "min_inclusive", "max_exclusive"}, "Invalid stratum fields")
        name = identifier(s["name"])
        lo, hi = s["min_inclusive"], s["max_exclusive"]
        require(name not in names and (lo is None or _finite(lo)) and (hi is None or _finite(hi))
                and (lo is None or hi is None or lo < hi), f"Invalid stratum {name}")
        names.add(name)


def validate_and_enroll(document: dict, protocol: dict, *, active_splits=("calibration", "validation")) -> dict:
    """Validate frozen histories file and enroll Track A / OOD records with zero leakage."""
    validate_protocol(protocol)
    require(document.get("version") == protocol.get("version"), "Histories and protocol version mismatch")
    strata = protocol["load_strata"]
    streams = protocol["random_streams"]
    bounds = protocol["feature_bounds"]
    splits = {s: [] for s in SPLITS}
    seen_ids, seen_prefixes, seen_seeds, family_split = set(), set(), set(), {}
    enrolled = []

    for row in document.get("histories", []):
        hid = identifier(row["id"])
        split = row["split"]
        family = identifier(row["family"])
        require(split in splits and hid not in seen_ids, f"Invalid or duplicate history {hid}")
        require(family_split.setdefault(family, split) == split, f"Family {family} crosses splits")
        demand = row["demand"]
        prefix_fp = digest(demand["preissue"])
        require(prefix_fp not in seen_prefixes, f"Duplicate preissue demand fingerprint in {hid}")
        seen_ids.add(hid)
        seen_prefixes.add(prefix_fp)

        # Validate disjoint 32-bit positive random seeds
        h_seeds = [row["history_seed"]]
        for role in bank.STREAMS:
            vals = row[f"{role}_seeds"]
            require(len(vals) == streams[role], f"{hid}: expected {streams[role]} {role}_seeds")
            h_seeds.extend(vals)
        require(all(type(s) is int and 0 < s < 2**31 for s in h_seeds)
                and len(h_seeds) == len(set(h_seeds)) and seen_seeds.isdisjoint(h_seeds),
                f"Overlapping or non-32-bit seeds in {hid}")
        seen_seeds.update(h_seeds)

        # Validate forecast ranges sit inside feature bounds and belong to exactly one stratum
        forecast = demand["future_forecast"]
        for feat, entry in forecast.items():
            if feat in bounds and isinstance(entry, dict) and "range" in entry:
                lo, hi = entry["range"]
                blo, bhi = bounds[feat]
                pt = entry["point"]
                require(_finite(lo) and _finite(hi) and _finite(pt) and blo <= lo <= pt <= hi <= bhi,
                        f"{hid}: forecast {feat} outside bounds {bounds[feat]}")
        matched = []
        for s in strata:
            pt = forecast[s["feature"]]["point"]
            require(_finite(pt), f"{hid}: nonfinite stratum feature {s['feature']}")
            lo, hi = s["min_inclusive"], s["max_exclusive"]
            if (lo is None or pt >= lo) and (hi is None or pt < hi):
                matched.append(s["name"])
        require(len(matched) == 1, f"{hid}: must match exactly one load stratum, got {matched}")

        splits[split].append(row)
        if split in active_splits:
            enrolled.append({
                "id": hid,
                "split": split,
                "family": family,
                "preissue_fingerprint": prefix_fp,
                "track": bank.TRACKS[0] if split != "ood" else bank.TRACKS[1],
                "source_stratum": matched[0],
                "history_seed": row["history_seed"],
                "streams": {role: list(row[f"{role}_seeds"]) for role in bank.STREAMS},
            })

    expected = dict(protocol["track_a"]["expected_split_counts"])
    if "ood" in protocol.get("special", {}):
        expected["ood"] = protocol["special"]["ood"]["count"]
    actual_counts = {k: len(splits[k]) for k in expected}
    require(actual_counts == expected, f"Split count mismatch: actual={actual_counts} expected={expected}")
    return {
        "splits": splits,
        "enrolled": enrolled,
        "stratum_counts": {
            s: dict(Counter(r["source_stratum"] for r in enrolled if r["split"] == s))
            for s in active_splits
        },
    }


def check_mmdb_paths(paths) -> int:
    from ...orchestration.wine_throughput import win

    def length(path):
        resolved = Path(path).resolve()
        n = len(str(resolved))
        return max(n, len(win(resolved))) if sys.platform == "linux" else n

    longest = max(map(length, paths), default=0)
    require(longest < 185, f"Longest people.mmdb path is {longest} chars (>= 185)")
    return longest


def fit_and_audit_prefixes(
    records: list[dict],
    *,
    issue_s: int,
    bounds: dict,
    forecasts: dict[str, dict],
    stock_feature: str,
    ridge: float = 1e-4,
    disc_shrinkage: float = 0.25,
    identifiability_thresholds: dict | None = None,
    pool_size: int = 32,
) -> dict:
    """Fit multivariate observation operator and run Gate 4 identifiability + LOO coverage audit."""
    thresholds = {**DEFAULT_IDENTIFIABILITY, **(identifiability_thresholds or {})}
    fitted = calibration.fit_multivariate(
        records,
        issue_s,
        bounds,
        ridge=ridge,
        identifiability_thresholds=thresholds,
        disc_shrinkage=disc_shrinkage,
    )
    # Leave-one-history-out screening audit across clean and 15% noisy readings
    loo_cases = []
    for history_id in sorted(forecasts):
        train = [r for r in records if r["history"] != history_id]
        test = [r for r in records if r["history"] == history_id]
        if len({r["history"] for r in train}) < 3 or not test:
            continue
        loo_fit = calibration.fit_multivariate(
            train,
            issue_s,
            bounds,
            ridge=ridge,
            identifiability_thresholds=thresholds,
            disc_shrinkage=disc_shrinkage,
        )
        loo_fit["feature_bounds"] = forecast_domain_filtered(loo_fit["feature_bounds"], forecasts[history_id])
        for rec in test:
            for noise in (0.0, 0.15):
                seed = int(rec["seed"]) + int(round(rec["state"][stock_feature]))
                rows = calibration.summarize(rec["packet"], issue_s, noise=noise, seed=seed)
                pool = compatible_pool(rows, issue_s, loo_fit, size=pool_size, seed=seed)
                covered = calibration.contains_state(rows, issue_s, loo_fit, pool, rec["state"])
                loo_cases.append({
                    "history": history_id,
                    "seed": rec["seed"],
                    "stock": rec["state"][stock_feature],
                    "noise": noise,
                    "pool_size": len(pool["worlds"]),
                    "status": pool["status"],
                    "covered": covered,
                })
    covered_rate = sum(c["covered"] for c in loo_cases) / len(loo_cases) if loo_cases else 0.0
    return {
        "calibration": fitted,
        "identifiability": fitted["identifiability"],
        "identifiability_passed": bool(fitted["identifiability"]["identifiability_pass"]),
        "loo_cases": len(loo_cases),
        "loo_coverage_rate": round(covered_rate, 4),
        "loo_nonempty_rate": round(
            sum(c["pool_size"] == pool_size for c in loo_cases) / len(loo_cases), 4
        ) if loo_cases else 0.0,
    }


def command(args, preset: dict) -> dict:
    """Dispatch unified Track A stages to the scene-specific implementation."""
    adapter = preset.get("adapter")
    if preset.get("stage_mode") == "trajectory_replay":
        from . import trajectory_replay as impl
    elif adapter == "fzm_v3":
        from . import fuzimiao as impl
    elif adapter == "itaewon_v2_1":
        from . import itaewon as impl
    elif adapter == "lkf_v3":
        from . import lkf as impl
    elif adapter == "bund_v2041_r4":
        from . import bund as impl
    elif adapter == "bund_v2041_v4":
        from . import bund_v4 as impl
    else:
        raise ValueError(f"Unsupported Track A adapter: {adapter}")
    return impl.command(args, preset)
