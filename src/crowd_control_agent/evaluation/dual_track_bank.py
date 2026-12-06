"""Scene-agnostic, outcome-blind bank enrollment and offline certification.

Track A admits every quality-passed history; Track B is a separate diagnostic
funnel and never contributes to natural regime frequencies. All inputs are
abstract reviewed records and dimensionless score fixtures, not simulation
parameters. Registration and certification use independently bound streams.
"""
from collections import Counter
from copy import deepcopy
from math import copysign, hypot, isfinite, sqrt
from numbers import Real

from ..provenance import digest
from .urban_oracle_v2 import classify_history_v2, classify_panel_v2

TRACK_A = "natural_stratified_main"
TRACK_B = "macro_prescreened_stress"
TRACKS = (TRACK_A, TRACK_B)
SPLITS = ("calibration", "validation")
REGIMES = ("0", "I", "II", "III", "IV-a", "IV-b")
SCOPE = "abstract_no_geometry"
QUALITY = ("initialization_complete", "accounting_valid", "prefix_compatible", "paired_inputs")
STREAMS = ("search", "label_certification", "final_evaluation")
SOURCE_FIELDS = ("id", "track", "split", "source_stratum", "family",
                 "history_ref", "roster_ref", "prefix_ref", "reviewed")


def _require(condition, message):
    if not condition:
        raise ValueError(message)


def _fields(row, keys, message):
    _require(isinstance(row, dict) and set(row) == set(keys), message)


def _name(value):
    return isinstance(value, str) and bool(value.strip())


def _number(value, lower=None, upper=None):
    return (isinstance(value, Real) and not isinstance(value, bool) and isfinite(value)
            and (lower is None or value >= lower) and (upper is None or value <= upper))


def _positive_int(value):
    return type(value) is int and value > 0


def build_dual_track_registry(protocol, reference):
    """Register the entire fixed, pre-declared input-stratum sample.

    The protocol specifies exact track/split/stratum counts, not target regime
    quotas. Source rows cannot carry outcomes. Families may recur only within
    one track and split; fingerprints and all seeds are globally unique.
    """
    _fields(protocol, ("schema", "scope", "formal_benchmark_allowed", "draw_namespace",
                       "candidate_budget", "random_streams", "oracle_contract", "stop_rule"),
            "Invalid v2 protocol fields")
    _require(protocol["schema"] == 2 and protocol["scope"] == SCOPE
             and protocol["formal_benchmark_allowed"] is False
             and _name(protocol["draw_namespace"])
             and protocol["stop_rule"] == "fixed_input_strata_no_reroll",
             "Expected fixed abstract v2 protocol")
    streams = protocol["random_streams"]
    _fields(streams, STREAMS, "Require three independent random stream roles")
    _require(all(_positive_int(n) for n in streams.values()), "Invalid stream counts")
    contract = protocol["oracle_contract"]
    _fields(contract, ("actions", "hurdles", "world_count", "tau_cond"), "Invalid oracle contract")
    actions, hurdles = contract["actions"], contract["hurdles"]
    _require(isinstance(actions, list) and len(actions) >= 2 and all(_name(a) for a in actions)
             and len(set(actions)) == len(actions) and isinstance(hurdles, dict)
             and set(actions) == set(hurdles) and all(_number(v, 0) for v in hurdles.values())
             and _positive_int(contract["world_count"]) and _number(contract["tau_cond"], 0, 1)
             and contract["tau_cond"] > 0, "Invalid oracle dimensions, menu or thresholds")
    budgets = protocol["candidate_budget"]
    _fields(budgets, TRACKS, "Declare both track budgets separately")
    expected = {}
    for track in TRACKS:
        _fields(budgets[track], SPLITS, "Declare both split budgets separately")
        for split, strata in budgets[track].items():
            _require(isinstance(strata, dict) and all(_name(k) and _positive_int(n)
                     for k, n in strata.items()), "Invalid input strata")
            expected.update({(track, split, k): n for k, n in strata.items()})
    _require(any(t == TRACK_A for t, _, _ in expected), "Main bank cannot be empty")

    _fields(reference, ("schema", "scope", "formal_benchmark_allowed", "records"),
            "Invalid v2 reference index fields")
    _require(reference["schema"] == 2 and reference["scope"] == SCOPE
             and reference["formal_benchmark_allowed"] is False
             and isinstance(reference["records"], list), "Invalid reference scope")
    counts = Counter()
    unique = {k: set() for k in ("id", "history_ref", "roster_ref", "prefix_ref")}
    families, used_seeds, used_digests = {}, set(), set()
    records = []
    for row in reference["records"]:
        _fields(row, SOURCE_FIELDS, "Source records cannot contain outcome labels or prescreen results")
        _require(all(_name(row[k]) for k in SOURCE_FIELDS if k != "reviewed")
                 and row["reviewed"] is True, "Invalid or unreviewed source record")
        group = (row["track"], row["split"])
        stratum = (*group, row["source_stratum"])
        _require(stratum in expected, "Record outside pre-declared track/split/stratum")
        counts[stratum] += 1
        for key, seen in unique.items():
            _require(row[key] not in seen, f"Duplicate {key} across bank records")
            seen.add(row[key])
        _require(families.setdefault(row["family"], group) == group,
                 "Reference family crosses tracks or calibration/validation splits")
        source_digest = digest(row)
        _require(source_digest not in used_digests, "Duplicate source record digest")
        used_digests.add(source_digest)
        seed_streams = {
            role: [int(digest({"namespace": protocol["draw_namespace"], "track": row["track"],
                               "split": row["split"], "record": row["id"], "role": role,
                               "index": i})[:15], 16) for i in range(streams[role])]
            for role in STREAMS
        }
        seeds = [s for stream in seed_streams.values() for s in stream]
        _require(len(set(seeds)) == len(seeds) and not used_seeds.intersection(seeds),
                 "Random stream overlap")
        used_seeds.update(seeds)
        records.append({**row, "source_record_digest": source_digest, "streams": seed_streams})
    _require(counts == expected, "Reference counts differ from fixed input-stratum budgets")
    return {"schema": 2, "scope": SCOPE, "formal_benchmark_allowed": False,
            "protocol": deepcopy(protocol), "protocol_digest": digest(protocol),
            "reference_digest": digest(reference), "records": records}


def _registry_records(registry, track):
    # Public evaluation functions also validate the registry, not just the CLI.
    try:
        reference = {"schema": 2, "scope": SCOPE, "formal_benchmark_allowed": False,
                     "records": [{k: r[k] for k in SOURCE_FIELDS} for r in registry["records"]]}
        rebuilt = build_dual_track_registry(registry["protocol"], reference)
    except (KeyError, TypeError) as exc:
        raise ValueError("Invalid registered sources") from exc
    _require(rebuilt == registry, "Registry sources, digests or streams changed")
    return {r["id"]: r for r in registry["records"] if r["track"] == track}


def _evidence_rows(registry, enrolled, evidence, track):
    _fields(evidence, ("schema", "scope", "registry_digest", "track", "rows"),
            "Invalid certification evidence fields")
    _require(evidence["schema"] == 2 and evidence["scope"] == SCOPE
             and evidence["registry_digest"] == digest(registry)
             and evidence["track"] == track and isinstance(evidence["rows"], list),
             "Evidence does not match the registered track or digest")
    seen = {}
    for row in evidence["rows"]:
        _fields(row, ("id", "source_record_digest", "label_seeds", "quality",
                      "blocks", "centre", "verification", "order_changes"),
                "Invalid label evidence; final-evaluation outcomes are not permitted")
        key = row["id"]
        _require(_name(key) and key in enrolled and key not in seen,
                 "Unregistered, duplicated or cross-track certification ID")
        candidate = enrolled[key]
        _require(row["source_record_digest"] == candidate["source_record_digest"]
                 and row["label_seeds"] == candidate["streams"]["label_certification"],
                 "Certification source digest or label stream mismatch")
        _fields(row["quality"], QUALITY, "Require all four quality flags")
        _require(all(type(v) is bool for v in row["quality"].values()), "Quality flags must be boolean")
        seen[key] = row
    _require(set(seen) == set(enrolled), "Missing certification evidence for registered records")
    return seen


def _cell(values):
    _require(isinstance(values, list) and len(values) == 3
             and _number(values[0]) and _number(values[1], 0) and type(values[2]) is bool,
             "Invalid abstract score cell")
    return dict(zip(("margin", "J", "effective"), values))


def _certify(registry, candidate, row):
    result = {"id": candidate["id"], "track": candidate["track"], "split": candidate["split"],
              "source_stratum": candidate["source_stratum"], "family": candidate["family"],
              "source_record_digest": candidate["source_record_digest"],
              "evidence_digest": digest(row), "streams_digest": digest(candidate["streams"]),
              "regime": None, "seed_boundary": None}
    failed = [k for k in QUALITY if not row["quality"][k]]
    if failed:
        return {**result, "status": "quality_rejected", "failed_quality": failed}
    contract = registry["protocol"]["oracle_contract"]
    actions, seeds = contract["actions"], row["label_seeds"]
    n = contract["world_count"]
    panel = {}
    _require(isinstance(row["blocks"], list), "Missing abstract score blocks")
    for block in row["blocks"]:
        _fields(block, ("count", "scores"), "Invalid abstract score block")
        count = block["count"]
        _require(_positive_int(count) and len(panel) + count <= n
                 and isinstance(block["scores"], list) and len(block["scores"]) == len(actions),
                 "Invalid abstract panel dimensions")
        cells = [_cell(v) for v in block["scores"]]
        for world in range(len(panel), len(panel) + count):
            panel[world] = {a: {s: dict(c) for s in seeds} for a, c in zip(actions, cells)}
    _require(len(panel) == n and isinstance(row["order_changes"], list), "Incomplete abstract panel")
    changed = set()
    for change in row["order_changes"]:
        _fields(change, ("world", "arm", "order", "scores"), "Invalid order change")
        world, arm, order = change["world"], change["arm"], change["order"]
        _require(type(world) is int and world in panel and _name(arm) and arm in actions
                 and type(order) is int and 0 <= order < len(seeds)
                 and (world, arm, order) not in changed, "Invalid or duplicate order coordinate")
        changed.add((world, arm, order))
        panel[world][arm][seeds[order]] = _cell(change["scores"])
    _require(type(row["centre"]) is int and isinstance(row["verification"], dict)
             and all(isinstance(v, list) and all(type(w) is int for w in v)
                     for v in row["verification"].values()), "Invalid abstract verification metadata")
    label = classify_history_v2(panel, actions, contract["hurdles"], row["centre"],
                                row["verification"], seeds, contract["tau_cond"],
                                expected_worlds=n, expected_seeds=len(seeds))
    return {**result, "status": "certified", "regime": label["regime"],
            "seed_boundary": label["seed_boundary"], "classification": label}


def _counts(results):
    passed = [r for r in results if r["status"] == "certified"]
    return {"registered_count": len(results), "quality_passed": len(passed),
            "quality_rejected": len(results) - len(passed),
            "regime_counts": {label: sum(r["regime"] == label for r in passed) for label in REGIMES},
            "seed_boundary_count": sum(r["seed_boundary"] for r in passed)}


def _provenance(registry, evidence):
    return {"scope": SCOPE, "registry_digest": digest(registry),
            "reference_digest": registry["reference_digest"], "protocol_digest": registry["protocol_digest"],
            "evidence_digest": digest(evidence), "formal_benchmark_allowed": False,
            "native_branches_launched": 0, "final_evaluation_used": False}


def evaluate_track_a(registry, evidence):
    """Admit all passed histories, including IV-b and seed disagreements.

    Missing, malformed or misbound evidence invalidates certification rather
    than introducing an additional rejection criterion. Failed quality flags
    remain in the fixed registered denominator.
    """
    enrolled = _registry_records(registry, TRACK_A)
    rows = _evidence_rows(registry, enrolled, evidence, TRACK_A)
    results = [_certify(registry, c, rows[k]) for k, c in enrolled.items()]
    counts = _counts(results)
    counts["admitted_count"] = counts["quality_passed"]
    return {**_provenance(registry, evidence), "track": TRACK_A, **counts,
            "denominator": len(results), "admitted_ids": [r["id"] for r in results if r["status"] == "certified"],
            "by_split": {s: _counts([r for r in results if r["split"] == s]) for s in SPLITS},
            "by_input_stratum": {
                s: {k: _counts([r for r in results if r["split"] == s and r["source_stratum"] == k])
                    for k in registry["protocol"]["candidate_budget"][TRACK_A][s]} for s in SPLITS},
            "records": results}


def register_track_b_funnel(registry, prescreen_log, evidence):
    """Count all registered scans, prescreen survivors and certified panels.

    The log must enumerate every scanned Track B ID exactly once, including
    rejected screens. Only the prescreen survivors may supply labels.
    """
    enrolled = _registry_records(registry, TRACK_B)
    _fields(prescreen_log, ("schema", "scope", "registry_digest", "rows"), "Invalid prescreen log")
    _require(prescreen_log["schema"] == 2 and prescreen_log["scope"] == SCOPE
             and prescreen_log["registry_digest"] == digest(registry)
             and isinstance(prescreen_log["rows"], list), "Prescreen registry mismatch")
    seen = {}
    for row in prescreen_log["rows"]:
        _fields(row, ("id", "source_record_digest", "search_seeds", "prescreened"), "Invalid prescreen row")
        key = row["id"]
        _require(_name(key) and key in enrolled and key not in seen,
                 "Unregistered, duplicated or cross-track prescreen ID")
        _require(row["source_record_digest"] == enrolled[key]["source_record_digest"]
                 and row["search_seeds"] == enrolled[key]["streams"]["search"]
                 and type(row["prescreened"]) is bool, "Invalid prescreen provenance")
        seen[key] = row
    _require(set(seen) == set(enrolled), "Incomplete scan log")
    screened = {k: c for k, c in enrolled.items() if seen[k]["prescreened"]}
    rows = _evidence_rows(registry, screened, evidence, TRACK_B)
    results = [_certify(registry, c, rows[k]) for k, c in screened.items()]

    def funnel(split=None):
        scans = [k for k, c in enrolled.items() if split is None or c["split"] == split]
        counts = _counts([r for r in results if split is None or r["split"] == split])
        return {"scanned": len(scans), "prescreened": counts["registered_count"],
                "quality_passed": counts["quality_passed"], "quality_rejected": counts["quality_rejected"],
                "confirmed_by_regime": counts["regime_counts"], "seed_boundary_count": counts["seed_boundary_count"]}

    return {**_provenance(registry, evidence), "track": TRACK_B,
            "prescreen_log_digest": digest(prescreen_log), **funnel(),
            "by_split": {s: funnel(s) for s in SPLITS}, "records": results,
            "scan_records": deepcopy(prescreen_log["rows"]), "included_in_main_denominator": False}


def _jacobi_singular_values(matrix):
    """Symmetric Jacobi eigensolver for the scaled Gram matrix J.T @ J."""
    n = len(matrix[0])
    gram = [[sum(row[i] * row[j] for row in matrix) for j in range(n)] for i in range(n)]
    tolerance = 2.22e-16 * max(abs(gram[i][i]) for i in range(n))
    for _ in range(max(1, 100 * n * n)):
        p, q = max(((i, j) for i in range(n) for j in range(i + 1, n)),
                   key=lambda pair: abs(gram[pair[0]][pair[1]]), default=(0, 0))
        if p == q or abs(gram[p][q]) <= tolerance:
            break
        off = gram[p][q]
        theta = (gram[q][q] - gram[p][p]) / (2 * off)
        t = copysign(1, theta) / (abs(theta) + hypot(1, theta))
        c = 1 / hypot(1, t)
        s = t * c
        gram[p][p] -= t * off
        gram[q][q] += t * off
        gram[p][q] = gram[q][p] = 0.0
        for k in range(n):
            if k not in (p, q):
                x, y = gram[k][p], gram[k][q]
                gram[k][p] = gram[p][k] = c * x - s * y
                gram[k][q] = gram[q][k] = s * x + c * y
    else:
        raise ValueError("Jacobi eigensolver did not converge")
    return sorted((sqrt(max(0, gram[i][i])) for i in range(n)), reverse=True)[:min(len(matrix), n)]


def audit_identifiability_and_band(J_obs, latent_names, obs_trace=None, disc_trace=None, sim_trace=None,
                                   action_summaries=None, *, min_rank=None, max_zero_dims=0,
                                   max_disc_share=1.0, min_safe_rate=0.5, rtol=None):
    """Audit response sensitivity, numerical rank and optional calibration band.

    Default relative rank tolerance is sqrt(machine epsilon) times the larger
    matrix dimension: conservative for both SVD and Gram/Jacobi backends.
    Missing optional traces or action calibration are explicitly unassessed.
    """
    try:
        names = list(latent_names)
        matrix = [list(r) for r in J_obs]
    except TypeError as exc:
        raise ValueError("Invalid observation matrix or latent names") from exc
    n = len(names)
    _require(n > 0 and all(_name(k) for k in names) and len(set(names)) == n
             and bool(matrix) and all(len(row) == n and all(_number(v) for v in row) for row in matrix),
             "Require finite rectangular observation matrix and unique latent names")
    min_rank = n if min_rank is None else min_rank
    _require(type(min_rank) is int and 0 <= min_rank <= n
             and type(max_zero_dims) is int and 0 <= max_zero_dims <= n
             and _number(max_disc_share, 0, 1) and _number(min_safe_rate, 0, 1)
             and (rtol is None or _number(rtol, 0, 1)), "Invalid audit thresholds")
    scale = max(abs(v) for row in matrix for v in row)
    scaled = [[float(v / scale) if scale else 0.0 for v in row] for row in matrix]
    try:
        import numpy as np
    except ImportError:
        singular = _jacobi_singular_values(scaled)
    else:
        singular = np.linalg.svd(np.asarray(scaled), compute_uv=False).tolist()
    relative = sqrt(2.22e-16) * max(len(matrix), n) if rtol is None else rtol
    cutoff = singular[0] * relative
    rank = sum(v > cutoff for v in singular)
    norms = [hypot(*(row[i] for row in scaled)) for i in range(n)]
    zero_dims = [k for k, norm in zip(names, norms) if norm <= cutoff]
    traces = (obs_trace, disc_trace, sim_trace)
    share = None
    if any(t is not None for t in traces):
        _require(all(_number(t, 0) for t in traces), "Supply all three nonnegative covariance traces")
        trace_scale = max(traces)
        if trace_scale:
            share = (disc_trace / trace_scale) / sum(t / trace_scale for t in traces)
    inactive = None
    if action_summaries is not None:
        _require(isinstance(action_summaries, dict) and bool(action_summaries),
                 "Expected nonempty per-action calibration summaries")
        inactive = []
        for action, row in action_summaries.items():
            _require(_name(action) and isinstance(row, dict)
                     and _number(row.get("safe_rate"), 0, 1) and _number(row.get("rescue_rate"), 0, 1),
                     "Invalid action calibration rates")
            if row["rescue_rate"] == 0 and row["safe_rate"] < min_safe_rate:
                inactive.append(action)
    return {"singular_values": [float(v * scale) for v in singular], "effective_rank": rank,
            "column_l2_norms": {k: float(v * scale) for k, v in zip(names, norms)},
            "zero_sensitivity_dims": zero_dims, "discrepancy_trace_share": share,
            "identifiability_pass": rank >= min_rank and len(zero_dims) <= max_zero_dims
            and (share is None or share <= max_disc_share),
            "inactive_rescue_actions": inactive, "action_band_pass": None if inactive is None else not inactive,
            "rank_tolerance": float(cutoff * scale),
            "thresholds": {"min_rank": min_rank, "max_zero_dims": max_zero_dims,
                           "max_disc_share": max_disc_share, "min_safe_rate": min_safe_rate, "rtol": relative}}


_PRESCREEN_TARGETS = frozenset({
    "scarce_counterexample",
    "regime_iii_reversal",
    "regime_iii_criterion_split",
    "regime_ii_verifiable",
    "map_trap_reversal",
    "envelope_boundary",
})


def prescreen_macro_candidates(registry, macro_panels, targets):
    """Prescreen registered Track B candidates using fast macro-surrogate panels.

    Evaluates each registered Track B candidate with `classify_panel_v2` on
    inexpensive macro-conservation / analytic queue-envelope estimates and
    returns a provenance-bound `prescreen_log` directly consumable by
    `register_track_b_funnel`, plus per-target diagnostic hit counts.
    """
    enrolled = _registry_records(registry, TRACK_B)
    target_set = tuple(dict.fromkeys(targets))
    _require(bool(target_set) and all(t in _PRESCREEN_TARGETS for t in target_set),
             "Invalid or empty Track B prescreening targets")
    _require(isinstance(macro_panels, dict) and set(macro_panels) == set(enrolled),
             "Macro panels must cover every registered Track B candidate exactly once")
    contract = registry["protocol"]["oracle_contract"]
    actions, hurdles = contract["actions"], contract["hurdles"]
    world_count, tau_cond = contract["world_count"], contract["tau_cond"]
    rows, target_hits, diagnostics = [], Counter(), {}
    for key, candidate in enrolled.items():
        entry = macro_panels[key]
        _require(isinstance(entry, dict) and {"panel", "centre", "verification"} <= entry.keys(),
                 f"Invalid macro surrogate entry for {key}")
        cls = classify_panel_v2(entry["panel"], actions, hurdles, entry["centre"],
                                entry["verification"], tau_cond, expected_worlds=world_count)
        matched = []
        if "scarce_counterexample" in target_set and any(t == "high" for t in cls["scarcity_tier"].values()):
            matched.append("scarce_counterexample")
        if "regime_iii_reversal" in target_set and cls["regime"] == "III":
            matched.append("regime_iii_reversal")
        if ("regime_iii_criterion_split" in target_set and cls["regime"] == "III"
                and cls["minimax_regret"] != cls["equal_weight_mean"]):
            matched.append("regime_iii_criterion_split")
        if ("regime_ii_verifiable" in target_set and cls["regime"] == "II"
                and bool(cls["field_verification"]["verifiable_actions"])):
            matched.append("regime_ii_verifiable")
        if "map_trap_reversal" in target_set and cls["map_trap"]["is_trap"]:
            matched.append("map_trap_reversal")
        if ("envelope_boundary" in target_set
                and 0 < cls["coverage_profile"]["p_u0_safe"] < 1
                and cls["coverage_profile"]["p_any_int_eligible"] > 0):
            matched.append("envelope_boundary")
        for t in matched:
            target_hits[t] += 1
        rows.append({
            "id": key,
            "source_record_digest": candidate["source_record_digest"],
            "search_seeds": list(candidate["streams"]["search"]),
            "prescreened": bool(matched),
        })
        diagnostics[key] = {"macro_regime": cls["regime"], "matched_targets": matched}
    prescreen_log = {
        "schema": 2,
        "scope": SCOPE,
        "registry_digest": digest(registry),
        "rows": rows,
    }
    return {
        "track": TRACK_B,
        "scanned": len(rows),
        "prescreened": sum(r["prescreened"] for r in rows),
        "target_hits": {t: target_hits[t] for t in target_set},
        "prescreen_log": prescreen_log,
        "diagnostics": diagnostics,
    }
