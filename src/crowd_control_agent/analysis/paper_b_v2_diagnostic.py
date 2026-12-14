"""Read-only Paper B §5.1.4 replay on the sealed Itaewon one-order banks.

The native *label* order backs both charged diagnostic queries and scoring.
This is deliberately not the formal runner or an independent evaluation.
"""

from argparse import ArgumentParser
from collections import Counter, defaultdict
from collections.abc import Mapping
from concurrent.futures import ThreadPoolExecutor
from dataclasses import dataclass, fields, is_dataclass, replace
import json
from pathlib import Path
from random import Random
from statistics import correlation, mean, median
import tempfile
from time import perf_counter

from ..evaluation.open_scene_metrics import ActionFactV2, _facility_evidence, score_task_v2
from ..evaluation.urban_oracle_v2 import classify_panel_v2
from ..methods.assessment.paper_b_v2.adapters.itaewon import (
    NATIVE_STATION_PULSES, V21, ItaewonSceneAdapter, load_itaewon_task_from_bank,
)
from ..methods.assessment.paper_b_v2.contracts import (
    REGIMES, BenchmarkTask, BranchOutcome, ObservationPacket, WorldState,
)
from ..methods.assessment.paper_b_v2.decision import decision
from ..methods.assessment.paper_b_v2.deep_ens import (
    DeepEnsCalibrationRecord, _AlphaposeWorker, _binding, _encode, train_b5_deep_ensemble,
)
from ..methods.assessment.paper_b_v2.feedback import FeedbackCalibrationRecord, fit_b1_calibration
from ..methods.assessment.paper_b_v2.physres_active import PhysResActive
from ..methods.assessment.paper_b_v2.query_ledger import ArchiveTableBackend, _history_id, signed_archive_outcome
from ..methods.assessment.paper_b_v2.registry import builtin_method_registry
from ..provenance import digest, read, sha


BANKS = Path("D:/PHDResearch/Crowd-Control-Agent/native_banks")
DEFAULT_A = BANKS / "itaewon_v2_cal32_20261206/paper_b_itaewon_dual_track_v2_cal32"
DEFAULT_B = {
    tag: BANKS / folder / name for tag, folder, name in (
        ("R1", "itaewon_v2_track_b_probe_20261207", "paper_b_itaewon_track_b_regime_probe"),
        ("R2", "itaewon_v2_track_b_probe_r2_20261208", "paper_b_itaewon_track_b_regime_probe_r2"),
        ("R3", "itaewon_v2_track_b_probe_r3_20261208", "paper_b_itaewon_track_b_regime_probe_r3"),
        ("R4", "itaewon_v2_track_b_probe_r4_20261208", "paper_b_itaewon_track_b_regime_probe_r4"),
        ("R5b", "itw_r5b", "paper_b_itaewon_track_b_r5b"),
        ("R5c", "itw_r5c", "paper_b_itaewon_track_b_r5c"),
    )
}
REPORT = Path("doc/record/2026-12-08_梨泰院v2基准算法离线预诊断与实验设计合理性评估.md")
DATA = Path("doc/record/assets/2026-12-08_itaewon_v2_baseline_diagnostic.json")
DEFAULT_PILOT = Path("v21/i21s")
LITMUS_REPORT = Path("doc/record/2026-12-09_Ours与B1-B7梨泰院全封存库试金石对照评估.md")
LITMUS_DATA = Path("doc/record/assets/2026-12-09_ours_vs_b1_b7_litmus.json")
TRACK_NAMES = {"A": "natural_stratified_main", "B": "macro_prescreened_stress"}
QUALITY = frozenset(("initialization_complete", "accounting_valid", "prefix_compatible",
                     "paired_inputs", "safety_complete", "cost_complete", "actuation_audited"))
METHODS = {
    "Ours-v3": "ours_physres_active_v3",
    "u0": "status_quo", "B1": "b1_smoothed_feedback", "B2": "b2_macro_rmpc",
    "B3": "b3_map_crn", "B4": "b4_cvar_saa", "B5": "b5_pretrained_deep_ens",
    "Ours-v2.2": "ours_physres_active_v2_2",
    "B6": "b6_pure_cbo_sk", "B7": "b7_cocba_crn", "Ours": "ours_physres_active",
}
BUDGET_SCAN = ("B3", "B4", "B6", "B7")
ORDER = "o0"
BANNER = (
    "离线单次序诊断回放，非论文 B 独立留出结果。cal32 属于 calibration，"
    "与 Track B 探针一样，每个世界只有 o0；不存在五次序 validation 证据。"
    "搜索及复核的逻辑种子均映射至同一个封存 o0，同格跨种子返回完全相同的结果。"
    "账本仍按新 (世界, 措施, 逻辑种子) 收费；复核与评分不独立，重复不能估计种子噪声。"
)


@dataclass(frozen=True)
class ReplayHistory:
    task: BenchmarkTask
    track: str
    bank: str
    native_seed: int
    outcomes: Mapping
    classification: Mapping
    facts: Mapping
    extra_od_worlds: tuple = ()


def _json(value):
    if is_dataclass(value):
        return {f.name: _json(getattr(value, f.name)) for f in fields(value)}
    if isinstance(value, Mapping):
        return {str(k): _json(v) for k, v in value.items()}
    if isinstance(value, (tuple, list)):
        return [_json(v) for v in value]
    return value


def _require(condition, message):
    if not condition:
        raise ValueError(message)


def _panel(outcomes):
    return {w: {a: {"margin": r.margin, "J": r.J, "effective": r.effective}
                for a, r in arms.items()} for w, arms in outcomes.items()}


def build_history(task, track, bank, seed, outcomes, *, expected_regime=None,
                  verification=None, extra_od_worlds=()):
    """Validate one complete single-order panel and preserve its native safety/WES evidence."""
    _require(track in TRACK_NAMES and task.metadata.get("track") == track, "History track mismatch")
    _require(set(outcomes) == {w.world_id for w in task.pool}
             and all(set(row) == set(task.actions) for row in outcomes.values()),
             f"Incomplete world/action panel: {task.history_id}")
    # Infer the frozen facility menu from the complete panel. Any missing
    # facility within a cell, unresolved grid or sign mismatch fails closed.
    expected = {(r["facility"], r["metric"]) for row in outcomes.values() for arm in row.values()
                for r in (arm.facility_summaries or ())}
    facts = {}
    for w, row in outcomes.items():
        facts[w] = {}
        for a, arm in row.items():
            records = arm.facility_summaries or ()
            safety = _facility_evidence(records, expected)
            _require(safety.violated is not None and safety.violated == (not arm.safe),
                     f"Missing evidence/sign mismatch: {task.history_id}/{w}/{a}")
            facts[w][a] = ActionFactV2(safety, int(safety.violated), 0, arm.J, records, arm.effective)
    label = classify_panel_v2(_panel(outcomes), task.actions, task.hurdles,
                              task.centre.world_id, verification or {}, task.tau_cond)
    _require(expected_regime is None or label["regime"] == expected_regime,
             f"Recomputed regime differs from bank: {task.history_id}")
    return ReplayHistory(task, track, bank, seed, outcomes, label, facts, tuple(extra_od_worlds))


def _exact_score_inventory(root, expected_paths):
    paths = {p.relative_to(root).as_posix() for p in (root / "scores").rglob("*.json")}
    _require(paths == set(expected_paths), f"Unexpected/missing score paths in {root}")


def load_calibration_bank(root, adapter, *, bank="cal32"):
    """Verify release/manifests, bindings and recorded label; only calibration o0."""
    root = Path(root)
    reg_file, eval_file, release_file = (root / n for n in
                                        ("registration.json", "bank_evaluation.json", "release.json"))
    reg, evidence, release = map(read, (reg_file, eval_file, release_file))
    _require(release["registration_sha256"] == sha(reg_file)
             and release["evaluation_sha256"] == sha(eval_file)
             and release["score_sha256"] == evidence["score_sha256"]
             and release["formal_benchmark_allowed"] is False
             and reg["preset"]["certification_orders"] == 1
             and evidence["track_a"]["track"] == TRACK_NAMES["A"]
             and evidence["track_a"]["final_evaluation_used"] is False,
             "Expected sealed Track A calibration-only o0 release")
    registered = reg["track_a"]
    labels = {r["id"]: r for r in evidence["track_a"]["records"]}
    _require(len(registered) == len(labels) == evidence["track_a"]["quality_passed"],
             "Incomplete calibration label inventory")
    archive = ArchiveTableBackend.from_bank(root, adapter=adapter)
    histories, score_paths = [], []
    for row in registered:
        h = row["id"]
        _require(row["split"] == "calibration" and labels[h]["status"] == "certified",
                 "Non-calibration or uncertified Track A history")
        task = load_itaewon_task_from_bank(root, h, adapter=adapter)
        native_seed = row["streams"]["label_certification"][0]
        score_paths.extend(f"scores/{h}/o0/w{w.world_id}.json" for w in task.pool)
        outcomes = {w.world_id: {a: archive(h, w.world_id, a, native_seed) for a in task.actions}
                    for w in task.pool}
        history = build_history(task, "A", bank, native_seed, outcomes,
                                expected_regime=labels[h]["regime"], verification=row["verification"])
        for key in ("coverage_profile", "map_trap"):
            _require(history.classification[key] == labels[h][key], f"Changed {h}/{key}")
        histories.append(history)
    _exact_score_inventory(root, score_paths)
    return histories, {"path": str(root), "release_sha256": sha(release_file),
                       "registration_sha256": sha(reg_file), "evaluation_sha256": sha(eval_file),
                       "score_manifest_sha256": digest(release["score_sha256"]),
                       "pool_operator_history_ids": {
                           row["id"]: row["pool_spec"]["operator"]["history_ids"] for row in registered
                       }}


def load_probe_cell(path, binding, actions, *, duration_thresholds):
    """Verify compact score seals/binding and paired receipts, not transient databases."""
    box = read(path)
    seal = box.pop("content_sha256")
    _require(digest(box) == seal and box["binding"] == binding, f"Changed or misbound probe cell: {path}")
    _require(set(box["quality"]) == QUALITY and all(v is True for v in box["quality"].values())
             and all(set(box[k]) == set(actions) for k in ("scores", "receipts", "facility_summaries")),
             f"Quality failure or incomplete action panel: {path}")
    rosters = set()
    for row in box["receipts"].values():
        native, process = row["receipt"], row["process"]
        _require(native["success"] is True and native["sqlite_quick_check"] == "ok"
                 and native["seed"] == binding["seed"] and native["max_mass_residual"] == 0
                 and native["exit_errors"] == process["exit_code"] == 0
                 and native["simulation_threads"] == process["threads"] == 8
                 and len(process["other_console_pids_at_start"]) < 2 and native["roster_sha256"],
                 f"Invalid compact native receipt: {path}")
        rosters.add(native["roster_sha256"])
    _require(len(rosters) == 1, f"Mispaired native rosters: {path}")
    try:
        return {a: signed_archive_outcome(
            BranchOutcome(**box["scores"][a], facility_summaries=box["facility_summaries"][a]),
            duration_thresholds) for a in actions}, seal
    except ValueError as exc:
        raise ValueError(f"{path}: {exc}") from exc


def _probe_task(cand, protocol, adapter):
    # No causal camera packet or likelihood distances are published in the
    # probe format. Centre is the writer's declared corner 0, not a MAP fit.
    issue = protocol["issue_s"]
    observation = ObservationPacket(issue, (), adapter.feature_names, adapter.feature_bounds)
    pool = []
    for i, corner in enumerate(cand["corner_states"]):
        features = {k: corner["state"][k] for k in adapter.feature_names}
        pool.append(WorldState(i, features, tuple(features.values()), float(i != 0)))
    pre = cand["history"]["demand"]["preissue"]
    forecast = cand["history"]["demand"]["future_forecast"]
    resident = pre["route_rates_people_min"]
    release = resident["Q4a"] + resident["Q4b"]
    main = protocol["special"]["main_comparison"]
    n = protocol["random_streams"]["search"]
    search_seeds = tuple(s for s in range(n + 1) if s != cand["seed"])[:n]
    return BenchmarkTask(adapter.scene_id, _history_id(cand["id"]), adapter.actions, adapter.hurdles,
                         main.get("epsilon_loss", 0), protocol["tau_cond"], observation, pool,
                         search_seeds, (cand["seed"],), 24,
                         {"track": "B", "split": "stress", "sample_period_s": protocol["sample_period_s"],
                          "station_arrival_contract": NATIVE_STATION_PULSES,
                          "macro_preissue": pre, "macro_demand": {
                              "horizon_s": forecast["horizon_s"], "station_phase_s": pre["station_pulse_phase_s"],
                              "station_width_s": pre["station_pulse_width_s"],
                              "station_interval_s": forecast["station_interarrival_s"],
                              "south_rates_people_min": [forecast["south_lateral_people_min"][r]["point"]
                                                         for r in ("Q1", "Q2")],
                              "north_rates_people_min": [resident[r] for r in ("Q5", "Q6")],
                              "north_release_west_share": resident["Q4a"] / release if release else .5,
                          }})


def load_probe_bank(root, bank, adapter):
    """Read one explicitly separate prescreened stress bank and verify every o0 cell."""
    root = Path(root)
    plan_path, eval_path = root / "probe_plan.json", root / "probe_evaluation.json"
    plan, evidence = map(read, (plan_path, eval_path))
    plan_digest = digest(plan)
    scene, protocol = plan["scene"], plan["protocol"]
    identity = adapter.benchmark_identity()
    _require(plan["schema"] == 2 and evidence["probe_sha256"] == plan_digest
             and all(doc["track"] == TRACK_NAMES["B"] and doc["included_in_main_denominator"] is False
                     and doc["formal_benchmark_allowed"] is False for doc in (plan, evidence))
             and identity["scene"] == digest({k: v for k, v in scene.items() if k not in ("model", "model_sha256")})
             and identity["capacity"] == digest(plan["capacity"])
             and {k: tuple(v) for k, v in protocol["feature_bounds"].items()} == adapter.feature_bounds,
             f"Changed or incompatible Track B plan: {root}")
    labels = {c["id"]: c for c in evidence["candidates"]}
    _require(len(labels) == len(plan["candidates"]) == len(evidence["candidates"]) and labels,
             f"Incomplete Track B candidate ledger: {root}")
    histories, seals = [], {}
    for cand in plan["candidates"]:
        task = _probe_task(cand, protocol, adapter)
        h = task.history_id
        outcomes, extra = {}, []
        _require(len(task.pool) == labels[h]["corners"] == 4, f"Not a four-corner probe: {h}")
        for i, corner in enumerate(cand["corner_states"]):
            payload = corner["state"]
            if corner.get("extra_od_flows"):
                extra.append(i)
            if "extra_od_flows" in corner:
                payload = {k: corner[k] for k in ("state", "extra_od_flows")}
            binding = {"probe_sha256": plan_digest, "candidate_id": h, "order": 0,
                       "member": i, "seed": cand["seed"], "corner_id": corner["id"],
                       "world_sha256": digest(payload)}
            rel = f"scores/{h}/o0/w{i}.json"
            outcomes[i], seals[rel] = load_probe_cell(root / rel, binding, task.actions,
                                                       duration_thresholds=adapter.duration_thresholds)
        history = build_history(task, "B", bank, cand["seed"], outcomes,
                                expected_regime=labels[h]["observed_regime"], extra_od_worlds=extra)
        _require(history.classification == labels[h]["classification"], f"Changed probe classification: {h}")
        histories.append(history)
    _exact_score_inventory(root, seals)
    return histories, {"path": str(root), "probe_plan_sha256": sha(plan_path),
                       "probe_binding": plan_digest, "evaluation_sha256": sha(eval_path),
                       "score_manifest_sha256": digest(seals)}


class SingleOrderReplay:
    """Only registered query keys are accessible, even though all truth is on disk."""

    def __init__(self, history):
        self.history = history
        self.calls = []

    def __call__(self, history_id, world_id, action, seed):
        task = self.history.task
        if history_id != task.history_id or type(seed) is not int or seed not in task.search_seeds:
            raise KeyError((history_id, world_id, action, seed))
        r = self.history.outcomes[world_id][action]
        self.calls.append((world_id, action, seed))
        return r

    def audit(self, result):
        cells = len({(w, a) for w, a, _ in self.calls})
        confirm = result.diagnostics.get("confirmation_seeds", ())
        phase1 = {(w, a) for w, a, s in self.calls if s not in confirm}
        phase2 = {(w, a) for w, a, s in self.calls if s in confirm}
        return {"charged_queries": len(self.calls), "unique_o0_cells": cells,
                "repeated_o0_queries": len(self.calls) - cells,
                "confirmation_o0_cells_already_in_search": len(phase1 & phase2),
                "confirmation_independent": False, "paid_keys": self.calls}


def _oracle(task, arms):
    winner = min((a for a in task.actions if arms[a].safe), key=lambda a: arms[a].J, default=None)
    return decision("diagnostic_oracle", action=winner or "u0", alert=winner is None, ranked=False)


def _world_score(history, world, d):
    task = history.task
    s = score_task_v2(history.facts[world], d.action, history.classification["regime"], None,
                      d.certified_baseline, d.alert, task.epsilon_loss, task.hurdles, d.queries_used,
                      d.first_counterexample, d.wall_s, track=history.track)
    return {k: s[k] for k in ("assigned", "effective", "active_spatial_failure", "pure_service_loss",
                             "adverse", "spatial_failure", "hit", "wes_pct", "wes_lower_bound_pct", "gain", "baseline_cost",
                             "regret", "npr_pct", "empty_feasible")} | {
        "world_id": world, "action": d.action, "alert": d.alert, "certified_baseline": d.certified_baseline}


def evaluate_decision(history, result=None, replay_audit=None):
    """Score a fixed decision at every possible hidden truth; None is the unranked o0 Oracle."""
    task = history.task
    scores = [_world_score(history, w, result or _oracle(task, arms)) for w, arms in history.outcomes.items()]
    centre = next(s for s in scores if s["world_id"] == task.centre.world_id)
    return {"id": task.history_id, "track": history.track, "bank": history.bank,
            "regime": history.classification["regime"], "decision": _json(result),
            "audit": replay_audit,
            "certified_baseline_refuted_in_pool": (result.certified_baseline and
                                                   any(not row["u0"].safe for row in history.outcomes.values()))
                                                  if result else None,
            "world_scores": scores, "centre_score": centre}


def _ratio(n, d):
    return n / d if d else None


def _weighted_quantile(values, q):
    """Exact discrete quantile under uniform-H, uniform-within-H weights."""
    threshold = q * sum(weight for _, weight in values)
    seen = 0.
    for value, weight in sorted(values):
        seen += weight
        if seen + 1e-12 >= threshold:
            return value
    return max(v for v, _ in values)


def summarize_replay(rows, mode="uniform"):
    """Equal history weight; unknown/empty masked denominators stay null."""
    _require(rows and len({r["track"] for r in rows}) == 1, "Cannot combine Track A and Track B")
    _require(mode in ("uniform", "centre", "worst"), "Unknown scoring view")
    worlds = [r.get("centre_scores", [r["centre_score"]]) if mode == "centre" else r["world_scores"] for r in rows]
    def values(k):
        return [(s[k], 1 / len(ws)) for ws in worlds for s in ws]
    def expected(k, worst=max, selected=None):
        candidates = worlds if selected is None else [worlds[i] for i in selected]
        if not candidates:
            return None
        return mean((worst if mode == "worst" else mean)(s[k] for s in ws) for ws in candidates)
    def conditional(k, regimes, worst=max):
        ix = [i for i, r in enumerate(rows) if r["regime"] in regimes]
        return {"n_histories": len(ix), "n_worlds": sum(len(worlds[i]) for i in ix),
                "rate": expected(k, worst, ix)}
    regret_rows = [(v, w) for v, w in values("regret") if v is not None]
    regret_coverage = sum(w for _, w in regret_rows) / len(rows)
    maxima = [max(r) for ws in worlds if (r := [s["regret"] for s in ws if s["regret"] is not None])]
    costs = [[min(ws, key=lambda s: s["gain"])] for ws in worlds] if mode == "worst" else worlds
    base = mean(mean(s["baseline_cost"] for s in ws) for ws in costs)
    net = expected("gain", min)
    q = [r["decision"]["first_counterexample"] for r in rows if r["decision"] is not None]
    spend = [r["decision"]["queries_used"] for r in rows if r["decision"] is not None]
    detected = [v for v in q if v is not None]
    q_audit = [r["audit"]["unique_o0_cells"] for r in rows if r["audit"] is not None]
    wes = [[s["wes_pct"] for s in ws] for ws in worlds]
    unknown_wes = sum(v is None for ws in wes for v in ws)
    lower = [[s["wes_pct"] if s["wes_pct"] is not None else s["wes_lower_bound_pct"]
              for s in ws] for ws in worlds]
    weights = ([(max(ws), 1) for ws in lower] if mode == "worst" else
               [(v, 1/len(ws)) for ws in lower for v in ws])
    lower_mean = mean((max if mode == "worst" else mean)(ws) for ws in lower)
    lower_p95 = _weighted_quantile(weights, .95)
    return {
        "histories": len(rows), "worlds": sum(map(len, worlds)),
        "AIAR": expected("adverse"), "AIAR_spatial": expected("active_spatial_failure"),
        "AIAR_pure_service_loss": expected("pure_service_loss"), "SVR": expected("spatial_failure"),
        "assignment_rate": expected("assigned"), "effect_rate": expected("effective", min),
        "eligible_hit_all": expected("hit", min),
        "WES_mean_pct": None if unknown_wes else lower_mean, "WES_p95_pct": None if unknown_wes else lower_p95,
        "WES_mean_lower_bound_pct": lower_mean, "WES_p95_lower_bound_pct": lower_p95,
        "WES_unknown_worlds": unknown_wes,
        "SEAR": conditional("hit", ("I", "III"), min), "OIR": conditional("assigned", ("0",)),
        "certified_u0_on_0": conditional("certified_baseline", ("0",), min),
        "Rec_IVa": conditional("alert", ("IV-a",), min), "Alert_IVb": conditional("alert", ("IV-b",), min),
        "FAR_0_I_III": conditional("alert", ("0", "I", "III")),
        "net_saving": net, "RDR_agg": _ratio(net, base),
        "Regret": (mean(maxima) if maxima else None) if mode == "worst" else
                  _ratio(sum(v*w for v, w in regret_rows), sum(w for _, w in regret_rows)),
        "regret_coverage": regret_coverage, "empty_feasible_rate": expected("empty_feasible"),
        "queries_used_mean": mean(spend) if spend else None,
        "unique_o0_cells_mean": mean(q_audit) if q_audit else None,
        "QFC_detected": len(detected) if q else None, "QFC_mean_if_detected": mean(detected) if detected else None,
        "QFC_censored_at": [n for v, n in zip(q, spend, strict=True) if v is None] if q else None,
    }


def _ranks(values):
    ranks = [0.] * len(values)
    indices = sorted(range(len(values)), key=values.__getitem__)
    i = 0
    while i < len(indices):
        j = i + 1
        while j < len(indices) and values[indices[j]] == values[indices[i]]:
            j += 1
        for k in indices[i:j]:
            ranks[k] = (i + j + 1) / 2
        i = j
    return ranks


def _corr(x, y):
    if len(set(x)) < 2 or len(set(y)) < 2:
        return None
    return correlation(x, y)


def fidelity(rows):
    """Safe is the positive class; false-safe is conditional on native unsafe."""
    if not rows:
        return None
    tp = sum(r["native_margin"] <= 0 and r["predicted_margin"] <= 0 for r in rows)
    tn = sum(r["native_margin"] > 0 and r["predicted_margin"] > 0 for r in rows)
    fp = sum(r["native_margin"] > 0 and r["predicted_margin"] <= 0 for r in rows)
    fn = len(rows) - tp - tn - fp
    result = {"n": len(rows), "TP_safe": tp, "TN_unsafe": tn, "FP_false_safe": fp, "FN_false_unsafe": fn,
              "accuracy": (tp+tn)/len(rows), "precision_safe": _ratio(tp, tp+fp), "recall_safe": _ratio(tp, tp+fn),
              "false_safe_rate": _ratio(fp, fp+tn), "false_unsafe_rate": _ratio(fn, fn+tp),
              "balanced_accuracy": ((tp/(tp+fn) + tn/(tn+fp))/2 if tp+fn and tn+fp else None)}
    for field in ("margin", "J"):
        x, y = ([r[f"{k}_{field}"] for r in rows] for k in ("native", "predicted"))
        result[field] = {"pearson": _corr(x, y), "spearman": _corr(_ranks(x), _ranks(y)),
                         "native_unique": len(set(x)),
                         "mae": mean(abs(a-b) for a, b in zip(x, y, strict=True)),
                         "bias_prediction_minus_native": mean(b-a for a, b in zip(x, y, strict=True))}
    return result


def _pred_row(h, w, action, margin, cost):
    fact, sealed = h.facts[w][action], h.outcomes[w][action]
    worst = fact.safety.worst
    return {"history": h.task.history_id, "track": h.track, "bank": h.bank, "world": w, "action": action,
            "extra_od_omitted": w in h.extra_od_worlds, "native_margin": sealed.margin, "native_J": sealed.J,
            "predicted_margin": margin, "predicted_J": cost, "dominant_native_failure":
                f"{worst.location}::{worst.unit}" if worst else None}


class _CountingMacro:
    """Collect the exact adapter outputs consumed by registered B2 (no second evaluation)."""

    def __init__(self, adapter, history):
        self.adapter, self.history, self.rows = adapter, history, []
        self.predictions = {}
        self.scene_id = adapter.scene_id
        self.actions = adapter.actions
        self.hurdles = adapter.hurdles
        self.feature_names = adapter.feature_names
        self.feature_bounds = adapter.feature_bounds

    def extract_feedback_signals(self, task):
        return self.adapter.extract_feedback_signals(task)

    def build_verification_rule(self, task, action, eligible_world_ids):
        return self.adapter.build_verification_rule(task, action, eligible_world_ids)

    def predict_macro(self, task, world, action):
        key = world.world_id, action
        if key not in self.predictions:
            pred = self.adapter.predict_macro(task, world, action)
            self.predictions[key] = pred
            self.rows.append(_pred_row(self.history, world.world_id, action, pred.margin, pred.J) | {
                "conservation_margin_lower_bound": pred.conservation_margin_lower_bound})
        return self.predictions[key]


def _macro_summary(rows, labels):
    by_action, by_failure = defaultdict(list), defaultdict(list)
    for row in rows:
        by_action[row["action"]].append(row)
        if row["dominant_native_failure"] is not None:
            by_failure[row["dominant_native_failure"]].append(row)
    _require(len({r["track"] for r in rows}) <= 1, "Cannot pool fidelity across tracks")
    return {"overall": fidelity(rows), "by_action": {k: fidelity(v) for k, v in by_action.items()},
            "by_dominant_failure": {k: fidelity(v) for k, v in sorted(by_failure.items())},
            "regime_agreement": {"matches": sum(p == t for p, t in labels.values()), "n": len(labels),
                                 "per_history": {k: {"B2": p, "native": t} for k, (p, t) in labels.items()}},
            "predictions": rows}


def _loocv_feedback(adapter, train):
    return fit_b1_calibration(adapter, [
        FeedbackCalibrationRecord(h.task, "u0", arms) for h in train for arms in h.outcomes.values()
    ])


def _train_b5(train, checkpoint, adapter):
    # Equal round-robin over histories from a seeded world shuffle. Keep all
    # actions in each chosen world, so the 1,200 cap cannot exclude late histories.
    rng = Random(2026)
    worlds = []
    for h in train:
        ids = list(h.outcomes)
        rng.shuffle(ids)
        worlds.append(ids)
    records = (DeepEnsCalibrationRecord(h.task, w, a, h.native_seed, h.outcomes[w][a])
               for i in range(max(map(len, worlds)))
               for h, ids in zip(train, worlds, strict=True) if i < len(ids)
               for w in (ids[i],) for a in h.task.actions)
    runtime = train_b5_deep_ensemble(records, checkpoint, adapter=adapter)
    _require(set(runtime["calibration_histories"]) == {h.task.history_id for h in train},
             "DeepEns training cap excluded a registered calibration history")
    return {k: v for k, v in runtime.items() if k != "checkpoint"}


def _predict_b5(adapter, histories, model_paths):
    """Common out-of-sample branch safety/cost score, before any online adaptation."""
    bounds = {k: adapter.feature_bounds[k] for k in adapter.feature_names}
    results = {}
    with _AlphaposeWorker() as worker:
        previous = None
        for h in histories:
            task = h.task
            checkpoint = model_paths[task.history_id] if h.track == "A" else model_paths["Track-A-full"]
            features = [_encode(task, w, a, bounds) for w in task.pool for a in task.actions]
            if checkpoint != previous:
                worker.request("load", path=str(checkpoint), binding=_binding(adapter, bounds),
                               inputs=len(features[0]))
                previous = checkpoint
            posterior = worker.request("predict", features=features, arms=len(task.actions))
            rows = []
            for wi, w in enumerate(task.pool):
                for ai, a in enumerate(task.actions):
                    m, cost, _ = posterior["mean"][wi][ai]
                    sd = posterior["std"][wi][ai][0]
                    rows.append(_pred_row(h, w.world_id, a, m, cost) | {"margin_sd": sd, "margin_ucb": m+1.5*sd})
            results[task.history_id] = rows
    return results


def _b5_summary(histories, rows):
    selected = [r for h in histories for r in rows[h.task.history_id]]
    return {"posterior_mean": fidelity(selected),
            "margin_ucb": fidelity([dict(r, predicted_margin=r["margin_ucb"]) for r in selected]),
            "predictions": selected}


def _signed_margin_audit(histories):
    """Count only checked cells from the sealed loaders, without pooling scoring."""
    values = {"safe": [], "unsafe": []}
    for h in histories:
        for w, arms in h.outcomes.items():
            for a, outcome in arms.items():
                unsafe = h.facts[w][a].safety.violated
                _require(unsafe is not None and unsafe == (outcome.margin > 0)
                         and outcome.facility_margins
                         and outcome.margin == max(outcome.facility_margins.values()),
                         f"Signed margin audit failed: {h.task.history_id}/{w}/{a}")
                values["unsafe" if unsafe else "safe"].append(outcome.margin)
    def distribution(xs):
        return {"count": len(xs), "min": min(xs) if xs else None,
                "median": median(xs) if xs else None, "max": max(xs) if xs else None}
    n = sum(map(len, values.values()))
    return {"checked": n, "matched": n, "match_rate": 1. if n else None,
            **{key: distribution(xs) for key, xs in values.items()}}


def _screen_summary(histories, panels):
    """After adaptation, count paid-method screen passes against sealed truth.

    Nonpasses include uncertain cells; they are not necessarily predictions of
    a physical violation. Selection still needs effect, paired eligibility and
    (B6) separate priced confirmation.
    """
    by_id = {h.task.history_id: h for h in histories}
    keys = ("TP_safe", "TN_unsafe", "FP_false_safe", "FN_false_unsafe")
    out = {}
    for name, decisions in panels.items():
        if not name.startswith(("B5@", "B6@")):
            continue
        counts = dict.fromkeys(keys, 0)
        for d in decisions:
            passes = d["decision"]["diagnostics"]["screen_safe_worlds"]
            for w, arms in by_id[d["id"]].outcomes.items():
                for a, outcome in arms.items():
                    passed = w in passes[a]
                    key = (keys[0] if passed else keys[3]) if outcome.safe else (keys[2] if passed else keys[1])
                    counts[key] += 1
        tp, tn, fp, fn = (counts[k] for k in keys)
        recall_safe, recall_unsafe = _ratio(tp, tp+fn), _ratio(tn, tn+fp)
        out[name] = counts | {"balanced_accuracy": ((recall_safe + recall_unsafe) / 2
                                                       if recall_safe is not None and recall_unsafe is not None else None),
                              "false_unsafe_rate": _ratio(fn, tp+fn), "false_safe_rate": _ratio(fp, fp+tn)}
    return out


def _method_run(method, h, budget, adapter, registry, **settings):
    backend = SingleOrderReplay(h)
    task = replace(h.task, budget=budget)
    result = registry.run_method(METHODS[method], task, adapter, backend, **settings)
    audit = backend.audit(result)
    _require(audit["charged_queries"] == result.queries_used, "Replay lookup count disagrees with ledger")
    return evaluate_decision(h, result, audit)


def _section(histories, panels):
    track = histories[0].track
    _require(all(h.track == track for h in histories), "Cannot combine tracks")
    descriptions = []
    for h in histories:
        descriptions.append({
            "history_id": h.task.history_id, "bank": h.bank, "split": h.task.metadata["split"],
            "native_order": ORDER, "native_seed": h.native_seed, "online_alias_seeds": h.task.search_seeds,
            "worlds": len(h.task.pool), "centre": h.task.centre.world_id,
            "centre_basis": "registered MAP distance" if track == "A" else "registered first corner (not MAP)",
            "extra_od_worlds": h.extra_od_worlds, "n_causal_readings": len(h.task.observation.readings),
            **h.classification,
        })
    return {"track": TRACK_NAMES[track], "included_in_main_denominator": track == "A",
            "histories": descriptions, "branch_count": sum(len(h.task.pool)*len(h.task.actions) for h in histories),
            "regimes": {r: sum(h.classification["regime"] == r for h in histories) for r in REGIMES},
            "method_results": {
                key: {"ranked": key != "Oracle", "decisions": rows,
                      "summary": {view: summarize_replay(rows, view) for view in ("uniform", "centre", "worst")}}
                for key, rows in panels.items()
            }}


def _audit_conservation(history, predictions, threshold):
    """Audit every native branch, then require whole-pool proof to prune an action."""
    task = history.task
    _require(set(predictions) == {(w, a) for w in history.outcomes for a in task.actions},
             f"Incomplete conservation audit: {task.history_id}")
    by_action = {}
    for action in task.actions:
        n_safe = n_bounds = n_certified = false_prunes = 0
        min_bound = None
        for w, row in history.outcomes.items():
            native = row[action]
            bound = predictions[w, action].conservation_margin_lower_bound
            n_safe += native.safe
            if bound is None:
                continue
            n_bounds += 1
            n_certified += bound > threshold
            false_prunes += bound > threshold and native.safe
            min_bound = bound if min_bound is None else min(min_bound, bound)
            _require(not false_prunes, f"Conservation false prune: {task.history_id}/{w}/{action}")
            _require(bound <= native.margin, f"Conservation lower bound exceeds native: {task.history_id}/{w}/{action}")
        n = len(history.outcomes)
        by_action[action] = {"checked": n, "native_safe": n_safe, "native_unsafe": n-n_safe,
                             "bounds_emitted": n_bounds, "min_emitted_bound": min_bound,
                             "unsafe_branches_above_threshold": n_certified, "false_prunes": false_prunes}
    pruned = [a for a in task.actions[1:] if by_action[a]["unsafe_branches_above_threshold"] == len(task.pool)]
    return {"history_id": task.history_id, "regime": history.classification["regime"],
            "by_action": by_action, "pruned_actions": pruned, "queries_by_budget": {}}


def _conservation_queries(history, rows, budget, active, scene, registry):
    pruned = set(rows["pruned_actions"])
    _require(pruned == set(active["decision"]["diagnostics"]["pruned_actions"]),
             f"Conservation audit/action decision disagreement: {history.task.history_id}/{budget}")
    on = active["audit"]["paid_keys"]
    off = (_method_run("Ours", history, budget, scene, registry,
                       enable_preprune=False)["audit"]["paid_keys"] if pruned else on)
    _require(not any(a in pruned for _, a, _ in on), "A pre-pruned action was purchased")
    rows["queries_by_budget"][budget] = {
        "with_prepruning": len(on), "without_prepruning": len(off),
        "paid_queries_avoided_on_pruned_actions": sum(a in pruned for _, a, _ in off),
        "net_queries_saved": len(off) - len(on),
    }


def _conservation_summary(rows, threshold):
    cells = [a for row in rows for a in row["by_action"].values()]
    counts = {k: sum(a[k] for a in cells) for k in (
        "checked", "native_safe", "native_unsafe", "bounds_emitted", "unsafe_branches_above_threshold", "false_prunes")}
    totals = {b: {k: sum(r["queries_by_budget"][b][k] for r in rows) for k in keys}
              for b, keys in (rows[0]["queries_by_budget"].items() if rows else ())}
    return counts | {"preprune_margin": threshold,
                     "false_prune_rate_over_native_safe": _ratio(counts["false_prunes"], counts["native_safe"]),
                     "history_actions_pruned": sum(len(r["pruned_actions"]) for r in rows),
                     "queries_by_budget": totals, "histories": rows}


def run_litmus(track_a_bank=DEFAULT_A, track_b_banks=None, *, pilot_bank=None, workspace=None,
               b5_workers=4, progress=None):
    """Three disjoint replay denominators. Temporary B5 checkpoints only."""
    t0 = perf_counter()
    source_root = Path(__file__).resolve().parents[1]
    sources = (Path(__file__).resolve(), source_root/"analysis/facility_exceedance.py",
               source_root/"evaluation/open_scene_metrics.py", source_root/"evaluation/urban_oracle_v2.py",
               source_root/"evaluation/open_scene_metric_replay.py", source_root/"evaluation/urban_gate2_replay.py",
               source_root/"simulation/urban_gate1.py", source_root/"simulation/urban_gate1_sdk.py",
               source_root/"experiments/urban_native_controls.py",
               *sorted((source_root/"methods/assessment/paper_b_v2").rglob("*.py")))
    source_sha = {f.relative_to(source_root).as_posix(): sha(f) for f in sources}
    notify = progress or (lambda _: None)
    _require(type(b5_workers) is int and b5_workers >= 1, "b5_workers must be positive")
    workspace = Path(workspace or Path(__file__).resolve().parents[3])
    pilot_bank = workspace / DEFAULT_PILOT if pilot_bank is None else Path(pilot_bank)
    adapter = ItaewonSceneAdapter(workspace)
    a, a_manifest = load_calibration_bank(track_a_bank, adapter)
    pilot_registration = pilot_bank / "registration.json"
    _require(read(pilot_bank / "release.json")["registration_sha256"] == sha(pilot_registration),
             "Changed sealed pilot registration")
    pilot_reg = read(pilot_registration)
    pilot_protocol_digest = pilot_reg["candidate_identity"]["versioned_design"]["protocol_sha256"]
    pilot_adapter = ItaewonSceneAdapter(
        workspace, scene_id=V21, sealed_protocol=(pilot_reg["protocol"], pilot_protocol_digest))
    p, p_manifest = load_calibration_bank(pilot_bank, pilot_adapter, bank="v2.1-pilot")
    b, b_manifests = [], {}
    for label, root in (DEFAULT_B if track_b_banks is None else track_b_banks).items():
        items, b_manifests[label] = load_probe_bank(root, label, adapter)
        b.extend(items)
    for group, n, width in ((a, 10, 32), (b, 16, 4), (p, 4, 12)):
        _require(len(group) == n and len({h.task.history_id for h in group}) == n
                 and all(len(h.task.pool) == width and len(h.task.actions) == 6 for h in group),
                 "Unexpected sealed litmus bank dimensions or repeated history IDs")
    _require(all(h.task.metadata["macro_demand"].get("extra_od_flows") for h in p),
             "The v2.1 pilot must use the public continuous OD contract")
    notify("Verified three sealed banks separately: cal32=1920, probes=384, pilot=288 branches")
    groups = {"track_a_cal32": (a, adapter, (12, 16, 24, 32), a_manifest),
              "track_b_probes": (b, adapter, (12, 18), b_manifests),
              "track_a_v21_pilot": (p, pilot_adapter, (12, 18, 24, 32), p_manifest)}
    registry = builtin_method_registry()
    threshold = PhysResActive().preprune_margin
    sections = {}
    with tempfile.TemporaryDirectory(prefix="paper-b-v2-litmus-") as temporary, ThreadPoolExecutor(
            max_workers=b5_workers) as workers:
        folds = {name: {h.task.history_id: [t for t in group if t is not h] for h in group}
                 if name != "track_b_probes" else {"Track-A-full": a}
                 for name, (group, _, _, _) in groups.items()}
        models = {name: {key: Path(temporary) / f"{name}-{key}.pt" for key in split}
                  for name, split in folds.items()}
        training = {name: {key: workers.submit(_train_b5, train, models[name][key], groups[name][1])
                           for key, train in split.items()} for name, split in folds.items()}
        for name, (group, scene, budgets, manifest) in groups.items():
            panels, macro, macro_labels, conservation = defaultdict(list), {}, {}, {}
            for h in group:
                key = h.task.history_id if h.track == "A" else "Track-A-full"
                fit = _loocv_feedback(scene, folds[name][key])
                _require(h.task.history_id not in fit.history_ids, "B1 train/test history overlap")
                row = _method_run("B1", h, 0, scene, registry, calibration=fit)
                row["calibration"] = _json(fit)
                panels["B1"].append(row)
                panels["u0"].append(_method_run("u0", h, 0, scene, registry))
                counted = _CountingMacro(scene, h)
                row = _method_run("B2", h, 0, counted, registry)
                panels["B2"].append(row)
                macro[h.task.history_id] = counted.rows
                macro_labels[h.task.history_id] = (row["decision"]["regime_estimate"], h.classification["regime"])
                conservation[h.task.history_id] = bound_audit = _audit_conservation(h, counted.predictions, threshold)
                for method in (*BUDGET_SCAN, "Ours"):
                    for budget in budgets:
                        replayed = _method_run(method, h, budget, counted if method == "Ours" else scene, registry)
                        panels[f"{method}@{budget}"].append(replayed)
                        if method == "Ours":
                            _conservation_queries(h, bound_audit, budget, replayed, counted, registry)
                panels["Oracle"].append(evaluate_decision(h))
                notify(f"{name}: replayed non-neural methods for {h.task.history_id}")
            receipts = {k: job.result() for k, job in training[name].items()}

            def neural(h):
                key = h.task.history_id if h.track == "A" else "Track-A-full"
                return {f"B5@{n}": _method_run("B5", h, n, scene, registry, checkpoint=models[name][key])
                        for n in budgets}

            jobs = [workers.submit(neural, h) for h in group]
            for h, job in zip(group, jobs, strict=True):
                for key, row in job.result().items():
                    panels[key].append(row)
                notify(f"{name}: verified Alphapose B5 decisions for {h.task.history_id}")

            def summarize(subset):
                ids = {h.task.history_id for h in subset}
                selected = {k: [r for r in rows if r["id"] in ids] for k, rows in panels.items()}
                return _section(subset, selected) | {
                    "included_in_main_denominator": False, "budgets": budgets,
                    "signed_margin_audit": _signed_margin_audit(subset),
                    "conservation_preprune_audit": _conservation_summary(
                        [conservation[h.task.history_id] for h in subset], threshold),
                    "macro_fidelity": _macro_summary(
                        [r for h in subset for r in macro[h.task.history_id]],
                        {h.task.history_id: macro_labels[h.task.history_id] for h in subset}),
                }

            sections[name] = summarize(group) | {
                "manifest": manifest, "adapter": scene.benchmark_identity(), "B5_training": receipts}
            if name == "track_b_probes":
                sections[name]["r5b_r5c_subset"] = summarize([h for h in group if h.bank in ("R5b", "R5c")])
    _require(all(sha(source_root / f) == checksum for f, checksum in source_sha.items()),
             "Litmus source changed during replay")
    conservation_total = {k: sum(s["conservation_preprune_audit"][k] for s in sections.values())
                          for k in ("checked", "native_safe", "native_unsafe", "bounds_emitted",
                                    "unsafe_branches_above_threshold", "false_prunes", "history_actions_pruned")}
    _require(conservation_total["checked"] == 2592 and conservation_total["false_prunes"] == 0,
             "Expected zero false prunes across the complete 2,592-branch inventory")
    return _json({"schema": 2, "audit_kind": "three_bank_offline_single_order_litmus",
                  "banner": BANNER, "native_simulations_launched": 0, "formal_benchmark_allowed": False,
                  "sections": sections, "ours_settings": PhysResActive(), "seconds": perf_counter()-t0,
                  "conservation_preprune_total": conservation_total | {
                      "false_prune_rate_over_native_safe": _ratio(0, conservation_total["native_safe"])},
                  "source_sha256": source_sha})


def run_diagnostic(track_a_bank=DEFAULT_A, track_b_banks=None, *, workspace=None,
                   b5_workers=4, progress=None):
    """Return JSON-ready results; read banks/configs, train in disposable storage, never run native jobs.

    `track_b_banks` is a label-to-directory mapping. This API does not write
    reports; the CLI writes the two requested files under the workspace.
    """
    t0 = perf_counter()
    notify = progress or (lambda _: None)
    _require(type(b5_workers) is int and b5_workers >= 1, "b5_workers must be positive")
    adapter = ItaewonSceneAdapter(workspace)
    registry = builtin_method_registry()
    a, a_manifest = load_calibration_bank(track_a_bank, adapter)
    manifests, b = {}, []
    for label, root in (DEFAULT_B if track_b_banks is None else track_b_banks).items():
        items, manifests[label] = load_probe_bank(root, label, adapter)
        b.extend(items)
    _require(len(a) > 1 and b and len({h.task.history_id for h in a+b}) == len(a+b),
             "Require distinct histories in both tracks and at least two A folds")
    margin_audit = {name: _signed_margin_audit(group) for name, group in
                    (("track_a", a), ("track_b", b), ("overall", a+b))}
    if (Path(track_a_bank).resolve() == DEFAULT_A.resolve() and
            (track_b_banks is None or {k: Path(p).resolve() for k, p in track_b_banks.items()} ==
             {k: p.resolve() for k, p in DEFAULT_B.items()})):
        _require((margin_audit["track_a"]["checked"], margin_audit["track_b"]["checked"]) == (1920, 384),
                 "Unexpected signed-margin denominator for the default sealed banks")
    notify(f"Verified sealed o0 cohorts: A={len(a)}, B={len(b)}; signed margin signs "
           f"{margin_audit['overall']['matched']}/{margin_audit['overall']['checked']}")
    a_panels, b_panels, macro = defaultdict(list), defaultdict(list), {}
    macro_labels = {}
    split = {h.task.history_id: [t for t in a if t is not h] for h in a}
    split["Track-A-full"] = a
    with tempfile.TemporaryDirectory(prefix="paper-b-v2-diagnostic-") as temporary, ThreadPoolExecutor(
            max_workers=b5_workers) as workers:
        models = {k: Path(temporary) / f"{k}.pt" for k in split}
        training = {k: workers.submit(_train_b5, train, models[k], adapter) for k, train in split.items()}
        for group, panels in ((a, a_panels), (b, b_panels)):
            for h in group:
                track = h.track
                budgets = (12, 16, 24, 32) if track == "A" else (12, 18)
                panels["u0"].append(_method_run("u0", h, 0, adapter, registry))
                if track == "A":
                    fit = _loocv_feedback(adapter, split[h.task.history_id])
                    _require(h.task.history_id not in fit.history_ids, "B1 LOOCV self leakage")
                    scored = _method_run("B1", h, 0, adapter, registry, calibration=fit)
                    scored["calibration"] = _json(fit)
                    panels["B1"].append(scored)
                counted = _CountingMacro(adapter, h)
                r = _method_run("B2", h, 0, counted, registry)
                panels["B2"].append(r)
                macro[h.task.history_id] = counted.rows
                macro_labels[h.task.history_id] = (r["decision"]["regime_estimate"], h.classification["regime"])
                for method in BUDGET_SCAN:
                    for budget in budgets:
                        panels[f"{method}@{budget}"].append(_method_run(method, h, budget, adapter, registry))
                panels["Oracle"].append(evaluate_decision(h))
                notify(f"Replayed non-neural methods and macro panel: {h.task.history_id}")
        receipts = {k: future.result() for k, future in training.items()}

        def neural(h):
            key = h.task.history_id if h.track == "A" else "Track-A-full"
            budgets = (0, 12, 24, 32) if h.track == "A" else (0, 12, 24)
            return {f"B5@{n}": _method_run("B5", h, n, adapter, registry, checkpoint=models[key])
                    for n in budgets}

        jobs = [workers.submit(neural, h) for h in a+b]
        posterior_rows = _predict_b5(adapter, a+b, models)
        for h, job in zip(a+b, jobs, strict=True):
            panel = a_panels if h.track == "A" else b_panels
            for name, result in job.result().items():
                panel[name].append(result)
            notify(f"Verified Alphapose B5 decisions: {h.task.history_id}")

    def macro_report(group):
        return _macro_summary([r for h in group for r in macro[h.task.history_id]],
                              {h.task.history_id: macro_labels[h.task.history_id] for h in group})
    shift = [h for h in b if h.extra_od_worlds]
    standard = [h for h in b if not h.extra_od_worlds]
    shift_ids = {h.task.history_id for h in shift}
    a_section, b_section = _section(a, a_panels), _section(b, b_panels)
    for group, section in ((a, a_section), (b, b_section)):
        section["macro_fidelity"] = macro_report(group)
        section["B5_zero_shot"] = _b5_summary(group, posterior_rows)
    b_section["macro_by_od"] = {"standard": macro_report(standard), "extra_od_omitted": macro_report(shift)}
    b_section["B5_by_od"] = {name: _b5_summary(group, posterior_rows)
                             for name, group in (("standard", standard), ("extra_od", shift))}
    b_section["extra_od_decisions"] = {
        key: summarize_replay(rows) for key, panel in b_panels.items()
        if (rows := [r for r in panel if r["id"] in shift_ids])
    }
    for group, section, panels in ((a, a_section, a_panels), (b, b_section, b_panels)):
        section["surrogate_screen"] = _screen_summary(group, panels)
    b_section["extra_od_surrogate_screen"] = _screen_summary(shift, {
        name: [r for r in panel if r["id"] in shift_ids] for name, panel in b_panels.items()
    })
    report = {"schema": 2, "audit_kind": "offline_single_order_diagnostic_replay",
              "banner": BANNER, "native_simulations_launched": 0, "formal_benchmark_allowed": False,
              "units": {"rates": "proportion", "WES": "percent", "J": "person-seconds", "B_sim": "charged keys"},
              "adapter": adapter.benchmark_identity(), "banks": {"track_a": a_manifest, "track_b": manifests},
              "signed_margin_audit": {"definition": "max_relative_facility_intensity_or_duration",
                                      "duration_thresholds_s": adapter.duration_thresholds, **margin_audit},
              "effective_settings": {"B1_training": "all worlds of the other histories; previous_action=u0",
                  "B5_training": "seeded world shuffle, history round robin, all actions, cap 1200",
                  "B5_online": {"beta": 1.5, "epochs": 12, "lr": .001, "blocks_per_update": 4},
                  "B2_extra_od_supported": False, "reference_weighting": "equal histories; uniform worlds",
                  "actions": adapter.actions, "hurdles": adapter.hurdles, "epsilon_loss": a[0].task.epsilon_loss},
              "training": receipts, "track_a": a_section, "track_b": b_section,
              "seconds": perf_counter()-t0}
    root = Path(__file__).resolve().parents[1]
    report["source_sha256"] = {p.relative_to(root).as_posix(): sha(p) for p in [
        Path(__file__).resolve(), root/"analysis/facility_exceedance.py",
        root/"evaluation/open_scene_metrics.py", root/"evaluation/urban_oracle_v2.py",
        *sorted((root/"methods/assessment/paper_b_v2").rglob("*.py"))]}
    return _json(report)


def _num(value, digits=2):
    return "NA" if value is None else f"{value:.{digits}f}"


def _pct(value):
    return _num(value*100 if value is not None else None)


def _table(head, rows):
    return "\n".join(["| " + " | ".join(head) + " |",
                      "| " + " | ".join("---" for _ in head) + " |",
                      *("| " + " | ".join(map(str, row)) + " |" for row in rows)])


def _p01_snapshot(data):
    """Extract like-for-like rates and denominators, not rounded report cells."""
    result = {}
    for key, section in (("track_a", data["track_a"]), ("track_b", data["track_b"])):
        method = {m: r["summary"]["uniform"] for m, r in section["method_results"].items()}
        for scope, rows in (("", method), ("/R5b-R5c", section.get("extra_od_decisions", {}))):
            for m, r in rows.items():
                if m == "B2" or m.startswith(("B5@", "B6@")):
                    result.setdefault("decisions", {})[f"{key}{scope}/{m}"] = {
                        k: r[k] for k in ("SEAR", "FAR_0_I_III")}
        macro = {"": section["macro_fidelity"], **section.get("macro_by_od", {})}
        for scope, r in macro.items():
            if r["overall"]:
                result.setdefault("B2_margin", {})["/".join(filter(None, (key, scope)))] = {
                    k: r["overall"]["margin"][k] for k in ("pearson", "spearman", "native_unique")}
        for scope, r in (("", section["B5_zero_shot"]), *section.get("B5_by_od", {}).items()):
            for est in ("posterior_mean", "margin_ucb"):
                if r[est]:
                    result.setdefault("B5_zero_shot", {})["/".join(filter(None, (key, scope, est)))] = {
                        k: r[est][k] for k in ("n", "balanced_accuracy", "false_unsafe_rate",
                                               "false_safe_rate", "TP_safe", "FN_false_unsafe")}
    return result


def _add_p01_comparison(data, previous, previous_sha256):
    if previous["banks"] != data["banks"]:
        return
    for track in ("track_a", "track_b"):
        _require(previous[track]["histories"] == data[track]["histories"],
                 "Sealed history labels or regimes changed after margin projection")
    if "p0_1_comparison" in previous:
        old = previous["p0_1_comparison"]
        before, before_hash = old["before"], old["before_audit_sha256"]
        fixed_macro = old.get("B2_fixed_macro", {})
    elif previous["schema"] == 1:
        before, before_hash = _p01_snapshot(previous), previous_sha256
        fixed_macro = {}
        for key in ("track_a", "track_b"):
            old, new = previous[key], data[key]
            old_panels = {"": old["macro_fidelity"], **old.get("macro_by_od", {})}
            new_panels = {"": new["macro_fidelity"], **new.get("macro_by_od", {})}
            for scope, panel in new_panels.items():
                if not panel["predictions"]:
                    continue
                rows = []
                for a, b in zip(old_panels[scope]["predictions"], panel["predictions"], strict=True):
                    _require(all(a[k] == b[k] for k in ("history", "world", "action", "native_J"))
                             and (a["native_margin"] <= 0) == (b["native_margin"] <= 0),
                             "Sealed branch inputs or safety labels changed after margin projection")
                    rows.append(dict(b, predicted_margin=a["predicted_margin"]))
                bridge = fidelity(rows)["margin"]
                fixed_macro["/".join(filter(None, (key, scope)))] = {
                    k: bridge[k] for k in ("pearson", "spearman")}
    else:
        return
    data["p0_1_comparison"] = {"before_audit_sha256": before_hash, "before": before,
                             "after": _p01_snapshot(data), "B2_fixed_macro": fixed_macro}


def _p01_tables(data):
    proof = data["signed_margin_audit"]
    overall = proof["overall"]
    durations = proof["duration_thresholds_s"]
    stats = _table(("样本", "封存符号一致", "安全 n · min / median / max", "越限 n · min / median / max"),
                   ((k, f"{proof[k]['matched']:,}/{proof[k]['checked']:,}",
                     *(f"{s['count']:,} · " + " / ".join(_num(s[v], 6) for v in ("min", "median", "max"))
                       for s in (proof[k]["safe"], proof[k]["unsafe"])))
                    for k in ("track_a", "track_b", "overall")))
    sections = ["## P0-1 修复前后对照表",
                f"**封存安全符号一致 {overall['matched']:,}/{overall['checked']:,} "
                f"（{_pct(overall['match_rate'])}%）**。"
                f"冻结时长：密度 {durations['density_people_m2']:g} s、低速 "
                f"{durations['low_speed_m_s']:g} s、排队回溢 {durations['spillback_people']:g} s。"
                "按同一封存分支逐格核验；J、物理生效标记、设施证据与工况不变。"
                "余量为各设施/指标的无量纲最大值；不截顶已观测的越限强度或时长。"
                "封存的持续时间是已判合格的事件长度；未记录的短时过程不补算，"
                "因此安全侧仍有同值，不能把这一变换当作逐帧重测。",
                stats]
    comparison = data.get("p0_1_comparison")
    if comparison:
        before, after = comparison["before"], comparison["after"]
        def pair(a, b, fmt=_pct):
            return f"{fmt(a)} → {fmt(b)}"
        def rate(x, denominator):
            n = x[denominator]
            return f"{round(x['rate']*n)}/{n} ({_pct(x['rate'])}%)" if n else "NA (0)"
        sections.extend([
            f"同库修复前 JSON SHA-256：`{comparison['before_audit_sha256']}`。"
            "前 → 后；SEAR 按世界（每组历史世界数相同等权），FAR 按历史，空分母保留 NA。",
            _table(("分组/方法", "SEAR", "FAR"),
                   ((k, *(pair(before["decisions"][k][m], row[m], lambda x: rate(x, d))
                          for m, d in (("SEAR", "n_worlds"), ("FAR_0_I_III", "n_histories"))))
                    for k, row in after["decisions"].items())),
            "**B2**：宏观预测与封存原生余量的相关性（二值标签 → 连续物理余量；"
            "宏观侧保留原越限判据，补足相对储存/持续时间余量）。",
            _table(("分组", "Pearson", "Spearman", "原生余量唯一值数"),
                   ((k, *(pair(before["B2_margin"][k][m], row[m], lambda x: _num(x, 9))
                          for m in ("pearson", "spearman")),
                     pair(before["B2_margin"][k]["native_unique"], row["native_unique"], str))
                    for k, row in after["B2_margin"].items())),
            "**B5 零查询安全分类**：UCB 非通过计作假不安全（仅以实际安全分支为分母）；"
            "这不是在线方法的最终建议。",
            _table(("分组/估计量", "分支", "平衡准确率 %", "假不安全 %", "假安全 %"),
                   ((k, row["n"], *(pair(before["B5_zero_shot"][k][m], row[m])
                                    for m in ("balanced_accuracy", "false_unsafe_rate", "false_safe_rate")))
                    for k, row in after["B5_zero_shot"].items())),
        ])
        fixed_macro = comparison.get("B2_fixed_macro", {})
        if fixed_macro:
            sections.insert(-2, "**B2 归因对照**：固定修复前宏观预测，只替换原生目标为连续余量。"
                            "R5b/R5c 的旧宏观余量为常量，故这一对照的相关性仍为 NA。\n\n" +
                            _table(("分组", "Pearson", "Spearman"),
                                   ((k, _num(r["pearson"], 9), _num(r["spearman"], 9))
                                    for k, r in fixed_macro.items())))
    sections.extend([
        "**最终安全筛选**（修复后；包含已查反例否决；未通过不代表已证实越限）。"
        "安全通过也不等于措施生效、超过启用门槛或通过 B6 复核。",
        _table(("分组/方法", "实际安全且通过／实际安全", "假不安全 %", "假安全 %"),
               ((f"{tag}/{name}", f"{r['TP_safe']}/{r['TP_safe']+r['FN_false_unsafe']}",
                 _pct(r["false_unsafe_rate"]), _pct(r["false_safe_rate"]))
                for tag, all_rows in (("A", data["track_a"]["surrogate_screen"]),
                                      ("B", data["track_b"]["surrogate_screen"]),
                                      ("R5b/R5c", data["track_b"]["extra_od_surrogate_screen"]))
                for name, r in all_rows.items() if name in ("B5@24", "B5@32", "B6@18", "B6@32"))),
    ])
    b = data["track_b"]
    if (b["extra_od_surrogate_screen"]["B5@24"]["false_unsafe_rate"] == 1.
            and b["surrogate_screen"]["B5@24"]["false_unsafe_rate"] < 1.):
        residual = b["extra_od_surrogate_screen"]["B5@24"]
        ids = {h["history_id"] for h in b["histories"] if h["extra_od_worlds"]}
        runs = [r for r in b["method_results"]["B5@24"]["decisions"] if r["id"] in ids]
        coverage = "、".join(f"{r['id']}：{r['audit']['unique_o0_cells']} 格 / "
                              f"{r['decision']['diagnostics']['online_updates']} 次更新" for r in runs)
        sections.append(
            f"**P0-1 的剩余失败：** B5 消除了全 Track B 的全拒绝，但 R5b/R5c 仍有 "
            f"**0/{residual['FN_false_unsafe']}** 个实际安全分支通过最终 UCB。{coverage}。"
            "拒绝发生在安全余量筛选，不是生效判定删掉了安全分支。"
            "实现检查：生效头训练用 BCE-with-logits，筛选用 logit 下界 > 0；"
            "预训练和在线更新共用冻结的余量/成本标准化，推理还原量纲后计算 UCB。"
            "同一默认设置在合成工况 I 的回归测试能推荐安全且生效的措施。"
            "额外 OD 未编码进 B5 特征，且这一组余量具有长尾；本诊断不区分输入缺失、"
            "拟合误差和置信带的各自贡献。未调参、未用实测安全替换 B5 的后验上界。")
    return "\n\n".join(sections)


def _metric_table(summaries):
    def row(k, s):
        def sev(metric):
            result = s[f"WES_{metric}_pct"]
            return _num(result) if result is not None else "≥" + _num(s[f"WES_{metric}_lower_bound_pct"])
        return (k, *(_pct(s[m]) for m in ("AIAR", "AIAR_spatial", "AIAR_pure_service_loss", "SVR")),
                f"{sev('mean')} / {sev('p95')}", _pct(s["assignment_rate"]), _pct(s["eligible_hit_all"]),
                *(_pct(s[m]["rate"]) for m in ("SEAR", "OIR", "certified_u0_on_0", "Rec_IVa",
                                              "Alert_IVb", "FAR_0_I_III")),
                _num(s["net_saving"]), _pct(s["RDR_agg"]), _num(s["Regret"]), _pct(s["regret_coverage"]),
                _num(s["queries_used_mean"]), _num(s["unique_o0_cells_mean"]),
                f"{s['QFC_detected']}/{s['histories']} · {_num(s['QFC_mean_if_detected'])}"
                    if s["QFC_detected"] is not None else "NA")
    return _table(("方法", "AIAR", "空间分项", "服务分项", "SVR", "WES 均值/P95", "指派",
                   "所有工况有效命中", "SEAR", "OIR", "0 工况现状认证", "Rec IV-a", "Alert IV-b", "FAR",
                   "净节省", "RDR", "Regret", "Regret 覆盖", "实耗", "独立格", "QFC 检出 · 均值"),
                  (row(k, s) for k, s in summaries.items()))


def _history_table(section, methods):
    panels = {m: {d["id"]: d for d in section["method_results"][m]["decisions"]} for m in methods}
    def cell(d):
        if d["decision"] is None:
            counts = Counter(s["action"] + ("!" if s["alert"] else "") for s in d["world_scores"])
            return ", ".join(f"{a}×{n}" for a, n in sorted(counts.items()))
        r = d["decision"]
        return "/".join(map(str, (r["action"], int(r["alert"]), int(r["certified_baseline"]),
                                  r["queries_used"], r["first_counterexample"] or "—")))
    trap_name = "MAP trap" if section["included_in_main_denominator"] else "首角点陷阱"
    return _table(("历史", "银行", "原生工况", "p(u0 安全)", "max eligible", trap_name, *methods),
                  ((h["history_id"], h["bank"], h["regime"], _pct(h["coverage_profile"]["p_u0_safe"]),
                    _pct(h["coverage_profile"]["max_int_eligible_rate"]), int(h["map_trap"]["is_trap"]),
                    *(cell(panels[m][h["history_id"]]) for m in methods)) for h in section["histories"]))


def _fidelity_table(metrics):
    def row(name, x):
        return (name, x["n"], *(_num(x[k][coef], 3) for k in ("margin", "J") for coef in
                                   ("pearson", "spearman")),
                *(_pct(x[k]) for k in ("accuracy", "balanced_accuracy", "precision_safe", "recall_safe",
                                      "false_safe_rate", "false_unsafe_rate")),
                f"{x['TP_safe']}/{x['TN_unsafe']}/{x['FP_false_safe']}/{x['FN_false_unsafe']}",
                _num(x["J"]["mae"]), _num(x["J"]["bias_prediction_minus_native"]))
    return _table(("子集", "分支", "m Pearson", "m Spearman", "J Pearson", "J Spearman",
                   "准确率", "平衡准确率", "安全精确率", "安全召回", "假安全", "假不安全",
                   "TP/TN/FP/FN", "J MAE", "J 偏差"), (row(k, x) for k, x in metrics.items() if x))


def _regime_line(section):
    return "、".join(f"{r}：{n}" for r, n in section["regimes"].items())


def _macro_tables(section):
    m = section["macro_fidelity"]
    x = m["regime_agreement"]
    out = [f"**B2 工况一致：{x['matches']}/{x['n']}**。",
           _table(("历史", "宏观判定", "原生判定"),
                  ((h, r["B2"], r["native"]) for h, r in x["per_history"].items())),
           _fidelity_table({"全组": m["overall"], **m["by_action"]}),
           "**按原生主导失效设施/指标拆分**（最大已知相对超量，每个不安全分支只归入一个主导项）。",
           _fidelity_table(m["by_dominant_failure"])]
    return "\n\n".join(out)


def _split_view(section, methods):
    rows = []
    for m in methods:
        for view in ("centre", "worst"):
            s = section["method_results"][m]["summary"][view]
            rows.append((m, view, _pct(s["AIAR"]), _pct(s["SVR"]), _pct(s["SEAR"]["rate"]),
                         _num(s["WES_mean_lower_bound_pct"]), _num(s["net_saving"]),
                         _pct(s["RDR_agg"]), _num(s["Regret"]), _pct(s["regret_coverage"])))
    return _table(("方法", "视角", "AIAR", "SVR", "SEAR", "WES 均值下界", "净节省", "RDR",
                   "可评分 Regret", "Regret 世界覆盖"), rows)


def render_report(data):
    """Render the exact scores without reading either bank again."""
    a, b = data["track_a"], data["track_b"]
    am, bm = a["method_results"], b["method_results"]
    ordered_a = ("u0", "B1", "B2", "B3@32", "B4@32", "B5@32", "B6@32", "B7@32", "Oracle")
    ordered_b = ("u0", "B2", "B3@18", "B4@18", "B5@0", "B5@12", "B5@24", "B6@18", "B7@18", "Oracle")
    def summaries(results, order):
        return {k: results[k]["summary"]["uniform"] for k in order}
    def action_counts(method):
        counts = Counter(row["decision"]["action"] for row in am[method]["decisions"])
        return "、".join(f"{k}×{v}" for k, v in sorted(counts.items()))
    def scan_order(m, main):
        return tuple(k for k in m if k not in main)
    def query_audit(results):
        return _table(("方法", "已付费键", "重复 o0", "搜索/复核重叠格", "QFC 检出", "右删失次数"),
                      ((name, sum(x["charged_queries"] for x in audits),
                        sum(x["repeated_o0_queries"] for x in audits),
                        sum(x["confirmation_o0_cells_already_in_search"] for x in audits),
                        r["summary"]["uniform"]["QFC_detected"],
                        str(r["summary"]["uniform"]["QFC_censored_at"]))
                       for name, r in results.items() if
                       (audits := [d["audit"] for d in r["decisions"] if d["audit"] is not None])))
    def selected_probes(regime):
        ids = [x["history_id"] for x in b["histories"] if x["regime"] == regime]
        return _table(("方法", *ids), ((m, *(
            f"{d['decision']['action']} / {_pct(mean(s['hit'] for s in d['world_scores']))}% SEAR"
            if regime == "I" else f"{d['decision']['action']} / 告警={int(d['decision']['alert'])}"
            for d in bm[m]["decisions"] if d["id"] in ids)) for m in ordered_b if m != "Oracle"))
    ma, mb = a["macro_fidelity"]["overall"], b["macro_fidelity"]["overall"]
    means = {"A LOOCV": a["B5_zero_shot"]["posterior_mean"],
             "B R1–R4": b["B5_by_od"]["standard"]["posterior_mean"],
             "B R5b/R5c": b["B5_by_od"]["extra_od"]["posterior_mean"]}
    aucb = a["B5_zero_shot"]["margin_ucb"]
    bucb = b["B5_by_od"]["extra_od"]["margin_ucb"]
    id_pred, shift = means["A LOOCV"], means["B R5b/R5c"]
    delta = (shift["accuracy"]-id_pred["accuracy"])*100
    balanced_delta = (shift["balanced_accuracy"]-id_pred["balanced_accuracy"])*100
    u0 = am["u0"]["summary"]["uniform"]
    b1 = am["B1"]["summary"]["uniform"]
    b3 = am["B3@32"]["summary"]["uniform"]
    map_traps = sum(h["map_trap"]["is_trap"] for h in a["histories"])
    native_unsafe = ma["FP_false_safe"]+ma["TN_unsafe"]
    pdfs = ", ".join(f"{tag}={sum(h['bank'] == tag for h in b['histories'])}" for tag in data["banks"]["track_b"])
    source_link = f"[逐世界分数、逐笔查询、拟合收据与输入摘要](assets/{DATA.name})"
    return "\n\n".join([
        "# 梨泰院 v2 基准算法离线预诊断与实验设计合理性评估",
        "> **" + data["banner"] + "**",
        f"2026-12-08 · 新启动 MassMotion：**{data['native_simulations_launched']}**。"
        f"审计墙钟 {_num(data['seconds'],1)} s（读封存结果、宏观近似、算法和训练；不代表上线仿真延迟）。{source_link}。",
        _p01_tables(data),
        "## 1. 验收范围与计分口径",
        f"- Track A 为 **{len(a['histories'])} 个标定历史 / {a['branch_count']:,} 格**；"
        f"Track B（{pdfs}）实收 **{len(b['histories'])} 个探针 / {b['branch_count']:,} 格**，"
        f"原生 IV-a **{b['regimes']['IV-a']}** 个。给定的 17 个 / 408 格 / 3 个 IV-a 与指定目录不符，"
        "没有用未指定的 R5 或其他目录补数。Track B 的 `included_in_main_denominator = false`。\n"
        "- A 复核 release、登记/评估文件 SHA-256、池和格清单、质量与工况；B 复核各计划摘要、"
        "每格自封存摘要、精确绑定、配对 roster、紧凑运行回执与重新判定工况。"
        "不需要打开原生数据库，不修改任何银行、配置或稿件。\n"
        "- 每个方法对每段历史只做一个方法决策，再在每个封存世界评分。先按历史内等权枚举，"
        "再对历史等权；比率分母另行标注。Oracle 每世界事后选最低成本安全措施（不要求生效或节省门槛）；"
        "无可行措施时记 u0 并告警。**Oracle 不排名，是可行成本参照，不是 SEAR 或工况告警上界**。\n"
        "- WES 来自原生已保存的合格事件，不把 legacy 二值 margin 当严重度；缺测且已有事件时，严重度只报下界（≥），"
        "仍可判定空间失败。不是对新版表 5-2 独立重放。P95 为离散等权分布分位。"
        "净节省与 Regret 单位为等效人秒；表中比率均为 %，无分母为 NA。"
        "后悔只在所选措施安全且可比较时评分，必须同看覆盖。服务恶化分项按当前 v2 实现，可与空间分项重叠，"
        "总 AIAR 去重；安全救回不计服务恶化。最坏列逐指标在每段历史取不利世界（不必同一世界），"
        "RDR 用净节省最小世界及其配对基准成本；后悔仍仅限可评分世界。",
        "## 2. Track A：自然分层标定组（实验 A）",
        f"原生工况：{_regime_line(a)}。B1 逐历史留一，训练使用另外九段的全部世界，历史初始动作 u0。"
        "B5 逐历史留一，按历史轮转抽样、每世界保留全部措施，其他九段最多抽 1,200 格训练。"
        "留一仅发生在 B1/B5 的拟合：封存相容池的观测算子已用全部 10 段标定历史，"
        "本审计原样读入，不能宣称从观测算子到决策的整个流水线都独立。"
        "真实 Alphapose PyTorch，五个残差 MLP（保存训练种子、轮数、模型哈希及查询记录）；表中 @0 不在线更新。",
        _metric_table(summaries(am, ordered_a)),
        "### A：预算扫描（补充预算，含 B5）",
        _metric_table(summaries(am, scan_order(am, ordered_a))),
        "### A：逐历史决策矩阵",
        "单元格为 **措施 / 告警 / 认证 u0 / 实耗 / QFC**；— 表示未检出，按实耗右删失。"
        "认证为方法原始输出，不具独立复核证明；Oracle 单元格为全池选择分布，! 表示告警。",
        _history_table(a, ordered_a),
        "### A：中心世界与逐历史不利世界",
        _split_view(a, ordered_a),
        "### A：计费与重复次序",
        "B3 在一个中心重复名义配对种子；B4 首先在多个世界购完整六措施配对组，"
        "B6/B7 将名义种子拆为搜索/确认。确认命中新世界-动作格有探索价值，命中旧格只是同一 o0 重查。"
        "QFC 是首次查询到不安全**候选措施**，不包括 u0 越限；零预算方法未尝试搜索，不应按 QFC 排快慢。",
        query_audit(am),
        "## 3. Track A：B2 宏观保真（实验 B，独立 A 表）",
        f"原生连续余量与封存 verdict 同号（unsafe {native_unsafe}/{ma['n']}）。"
        "相关性比较宏观代理与封存设施余量，不能代替对局部指标的校验。安全为正类；"
        "假安全=FP/原生不安全；假不安全=FN/原生安全。常量或无分母为 NA。",
        _macro_tables(a),
        "## 4. Track B：压力与 OD 偏移（实验 C，独立 B 表）",
        f"原生工况：{_regime_line(b)}。每探针 4 角点 × 6 措施 = 24 格，并非 96 世界。"
        "封存探针未附带可用的因果相机包或后验距离；B1 不可比，不用零人数补观测；"
        "B3 使用原探针声明的第 0 角点（不是真正的 MAP），B2 只用登记需求和现有五维角点，"
        "缺失相机读数不填零。B2 不支持额外 OD，故所有带额外 OD 的 B2 数字均为**明确省略该输入的外推诊断**。",
        _metric_table(summaries(bm, ordered_b)),
        "### B：12 次预算补充表",
        _metric_table(summaries(bm, scan_order(bm, ordered_b))),
        "### B：逐探针决策矩阵",
        _history_table(b, ordered_b),
        "### B：中心与最坏、查询重复",
        _split_view(b, ordered_b),
        query_audit(bm),
        "### B：原生工况 I 的 SEAR（不是预筛目标标签）",
        selected_probes("I"),
        "### B：原生工况 IV-a 的告警（实际 2 个）",
        selected_probes("IV-a"),
        "### B：只看 R5b/R5c 额外 OD 的决策结果",
        _metric_table(b["extra_od_decisions"]),
        "### B：B2 保真（全 B，另列有/无额外 OD）",
        _macro_tables(b),
        _fidelity_table({k: v["overall"] for k, v in b["macro_by_od"].items()}),
        "### B5：零次在线查询的分支安全预测与 OD 偏移",
        "A 的外样本是留一标定历史；B 的同一模型仅用全部 A 标定资料训练（1,200 格），"
        "不读取 B 标签来训练。零样本对照先按后验均值的符号预测分支安全；部署筛选使用上置信界与其余条件，"
        "因此分支准确率与任务 SEAR 不是同一指标。B5 特征是五维角点加措施 one-hot，不编码额外 OD。",
        "A（仅 A 的分母）：",
        _fidelity_table({"后验均值": id_pred, "安全 UCB": aucb}),
        "B（仅 B 的分母）：",
        _fidelity_table({"R1–R4 后验均值": means["B R1–R4"], "R5b/R5c 后验均值": shift,
                         "R5b/R5c 安全 UCB": bucb}),
        f"R5b/R5c 相对 A：准确率差 **{delta:+.2f} 个百分点**，平衡准确率差 "
        f"**{balanced_delta:+.2f} 个百分点**；表中同时给出假安全率与 J 误差，避免将标签基率变化等同于校准退化。"
        "B5@12/@24 的任务指标见 B 与额外 OD 两张决策表。",
        "## 5. 审稿式结论与验证启动前的优先项（实验 D）",
        f"1. **cal32 的辨识力有限，不能作为主验证的先验结论。** "
        f"I={a['regimes']['I']}、III={a['regimes']['III']}、MAP trap={map_traps}/{len(a['histories'])}。"
        f"u0 的 AIAR={_pct(u0['AIAR'])}%，但 SVR={_pct(u0['SVR'])}%；"
        f"B1（{action_counts('B1')}）的 AIAR/SVR={_pct(b1['AIAR'])}%/{_pct(b1['SVR'])}%，"
        f"B3@32（{action_counts('B3@32')}）为 {_pct(b3['AIAR'])}%/{_pct(b3['SVR'])}%。"
        "A 的机会工况为空，SEAR 不能报零，更不能据此认定只选 u0 是最优。"
        f"额外 OD 组 u0 与 B3@18 的 SEAR 为 {_pct(b['extra_od_decisions']['u0']['SEAR']['rate'])}% 和 "
        f"{_pct(b['extra_od_decisions']['B3@18']['SEAR']['rate'])}%；B1 缺相机包，不能定量外推。\n"
        f"2. **B2 不能以整体准确率替代物理核验。** A 假安全 {_pct(ma['false_safe_rate'])}%"
        f"（{ma['FP_false_safe']}/{ma['FP_false_safe']+ma['TN_unsafe']}），B 全组 "
        f"{_pct(mb['false_safe_rate'])}%（{mb['FP_false_safe']}/{mb['FP_false_safe']+mb['TN_unsafe']}）。"
        "设施表区分漏掉的局部锁死、坡道混合流与排队回溢；额外 OD 子组还存在模型输入缺项，"
        "不能把误差全归因于连续微观动力学。本审计能检验 RQ2/RQ3 的前提，不能证明 Ours 或某一机制因果占优。\n"
        "3. **不要把算法实现存在等同于本样本上的强对照。** 对照预算表与矩阵核对相同动作、告警及不同实际格数；"
        "B3 的增预算可能只重读中心，B4 的增预算可扩大覆盖，B6/B7 的确认不具有独立次序。"
        "B5 必须同时比较分类、落地决策与在线改善，不能只挑一种有利指标；R5b/R5c 是目的性设计的少量压力案例，"
        "不足以估计真实外推总体差值或区分 OD 输入缺失与难度变化。\n"
        f"4. **两个可被单指标奖励的退化策略。** u0 可机械地得到 AIAR=0、OIR=0，却对 I 不干预、对 IV-a 不报警；"
        f"恒告警 u0 在 B 会得 Rec IV-a={b['regimes']['IV-a']}/{b['regimes']['IV-a']}，"
        f"同时 FAR={b['regimes']['0']+b['regimes']['I']+b['regimes']['III']}/"
        f"{b['regimes']['0']+b['regimes']['I']+b['regimes']['III']}。应联报三类告警、SVR/WES、"
        "SEAR、指派与生效率、基准认证反证，以及有覆盖的成本/后悔；QFC 不奖励零查询或反复发现同一格。\n"
        "5. **P0：先冻结可证伪的放行门槛，再启动 24 段独立验证。** 保留 A 固定输入分层、零拒收，"
        "不按原生结果挑留出集；在开发库先验证有正反样本、可辨识的中心陷阱和安全挽救。"
        "B 单列原生验证的机会、反转和稀缺度；补足有效 IV-a、真正 III 与有/无持续双向 OD 的匹配设计，"
        "特别核对撤控回弹。若不满足就缩窄 RQ 与主张，不把空分母当通过。\n"
        "6. **P0：验证接口与计量合同。** 冻结观测可用时间、公开 OD 预测、可验证字段和五次序资格/评估定义；"
        "严格区分搜索、独立确认、最终隐藏世界的配对次序。核验原生严重度是否满足表 5-2 的持续条件，"
        "修补缺测并保留陈旧版本标签；分别锁定 B2 的 OD 支持、B5 输入合同与公平训练/测试条件。"
        "明确告警不得抵消实际空间失效，全样本安全与有条件后悔双报。\n"
        "7. **P1：小规模独立校验后再扩算。** 先在预登记小样本检验 B2 的分设施假安全、"
        "B5 对等预算与成对 OD 改变、B6/B7 的独立确认是否减少真实反例遗漏。"
        "按历史分组做区间和配对分析；报告绝对分母、失败和跨次序标签稳定性，不把 4 个角点或 32 个相容世界当独立历史。",
        "## 6. 复跑",
        "```powershell\n$env:PYTHONPATH = 'src'\npython -m crowd_control_agent.analysis.paper_b_v2_diagnostic --b5-workers 6\n```",
        f"Python 编排需 NumPy（封存公开观测噪声重建）；神经训练/推理解释器："
        f"`{data['training']['Track-A-full']['interpreter']}`，"
        f"PyTorch `{data['training']['Track-A-full']['torch_version']}`。"
        "每次训练保存摘要，临时权重随运行退出清理。JSON 同时保留评分口径、分母、全预算矩阵和来源哈希。",
    ]) + "\n"


def _attach_litmus_before(data, previous, previous_sha, *, preserve_original=True):
    """Keep the original baseline on reruns, never compare the current run to itself."""
    if preserve_original and "before" in previous:
        before = previous["before"]
    else:
        _require(previous["audit_kind"] == data["audit_kind"] and previous["native_simulations_launched"] == 0,
                 "Expected the original read-only litmus reference")
        before = {"artifact_sha256": previous_sha, "source_sha256": previous["source_sha256"],
                  "ours_settings": previous["ours_settings"], "sections": {}}
        for name, section in previous["sections"].items():
            before["sections"][name] = {
                "manifest": section["manifest"], "adapter": section["adapter"], "budgets": section["budgets"],
                "histories": section["histories"],
                "summaries": {method: row["summary"] for method, row in section["method_results"].items()},
                "ours_decisions": {method: [{"id": d["id"], "action": d["decision"]["action"],
                                             "alert": d["decision"]["alert"],
                                             "certified_baseline": d["decision"]["certified_baseline"],
                                             "certified_baseline_refuted_in_pool": d["certified_baseline_refuted_in_pool"],
                                             "queries_used": d["decision"]["queries_used"],
                                             "first_counterexample": d["decision"]["first_counterexample"],
                                             "conditional": d["decision"]["conditional_thresholds"] is not None,
                                             "search_trace": d["decision"]["diagnostics"]["search_trace"],
                                             "search_paid_keys": d["audit"]["paid_keys"][
                                                 :d["decision"]["diagnostics"]["search_queries"]],
                                             "pruned_actions": d["decision"]["diagnostics"]["pruned_actions"]}
                                            for d in row["decisions"]]
                                  for method, row in section["method_results"].items() if method.startswith("Ours@")},
            }
    _require(set(before["sections"]) == set(data["sections"]), "Before/after bank scope differs")
    for name, section in data["sections"].items():
        ref = before["sections"][name]
        _require(all(ref[k] == section[k] for k in ("adapter", "budgets", "histories"))
                 and _manifest_content(ref["manifest"]) == _manifest_content(section["manifest"]),
                 f"Before/after sealed input binding differs: {name}")
        _require(set(ref["summaries"]) == set(section["method_results"]), f"Before/after methods differ: {name}")
    data["before"] = before


def _manifest_content(manifest):
    return {k: _manifest_content(v) if isinstance(v, dict) else v
            for k, v in manifest.items() if k != "path"}


def _render_conservation(sections, titles):
    audits = {k: v["conservation_preprune_audit"] for k, v in sections.items()}
    n = sum(r["checked"] for r in audits.values())
    safe = sum(r["native_safe"] for r in audits.values())
    false = sum(r["false_prunes"] for r in audits.values())
    lines = ["## 守恒下界与预剪枝审计", "",
             f"逐格比较全部 **{n:,}** 个分支。原生安全分支误剪 **{false}/{safe:,}（{_pct(_ratio(false, safe))}%）**；"
             "每个已给出的下界另与原生连续余量比较，不只核对安全符号。"
             "只有同一措施在全部相容世界的下界都严格大于 0.1 才剪除。", "",
             "1 号口站外队列按每帧守恒：只计公开登记的确定性脉冲，不计切点积压和附加 OD，"
             "每帧都允许出生程序通过几何和同帧间距所容许的最大批量。"
             "下界人数必须达到原生人数阈值并持续到原生时长阈值，才转成无量纲余量。"
             "原生程序没有强制站内实时最大库存；规划密度不是库存硬上限。"
             "南口和绕行也没有公开 OD 保证的必经截面。因此不把预测流量、名义存储或原生已知超限倒填为证明。", "",
             _table(("库", "分支", "原生安全", "下界非空", "证实超阈值分支", "误剪", "整臂剪除"),
                    ((titles[k], a["checked"], a["native_safe"], a["bounds_emitted"],
                      a["unsafe_branches_above_threshold"], a["false_prunes"], a["history_actions_pruned"])
                     for k, a in audits.items())), "",
             _table(("高压历史", "原生全池超限的候选措施", "预剪除", "按预算少查的被剪措施 / 净少查"),
                    ((h["history_id"], ", ".join(k for k, a in h["by_action"].items()
                                                 if k != "u0" and a["native_unsafe"] == a["checked"]) or "—",
                      ", ".join(h["pruned_actions"]) or "0",
                      "；".join(f'{b}: {r["paid_queries_avoided_on_pruned_actions"]}/{r["net_queries_saved"]}'
                               for b, r in h["queries_by_budget"].items()))
                     for k in ("track_b_probes", "track_a_v21_pilot") for h in audits[k]["histories"]
                     if h["regime"] == "IV-a")), "",
             "查询节省以修复后的 Ours 仅关闭预剪枝的同预算回放为反事实。被剪措施上少查的次数可能转用于其他措施；"
             "两者不是同一指标。没有剪枝的历史，开关不会改变查询。", ""]
    if not sum(r["bounds_emitted"] for r in audits.values()):
        lines.extend(["**本次三库没有分支触发可用的下界。** "
                      "零误剪不是正样本验证：不能据此声称已剪除 c07/c09 或 IV-a 的任何措施，也没有因预剪枝省调用。", ""])
    return lines


def _ours_before_after(data, titles):
    rows = []
    for name, section in data["sections"].items():
        before = data["before"]["sections"][name]
        n = len(section["histories"])
        for b in section["budgets"]:
            method = f"Ours@{b}"
            old = before["ours_decisions"][method]
            new = section["method_results"][method]["decisions"]
            before_full = sum(len({a for _, a, _ in d["search_paid_keys"]}) == 6 for d in old)
            after_full = sum(len({a for _, a, _ in d["audit"]["paid_keys"][
                :d["decision"]["diagnostics"]["search_queries"]]}) == 6 for d in new)
            old_total = sum(d["queries_used"] for d in old)
            new_total = sum(d["decision"]["queries_used"] for d in new)
            old_qfc = before["summaries"][method]["uniform"]["QFC_detected"]
            new_qfc = section["method_results"][method]["summary"]["uniform"]["QFC_detected"]
            rows.append((titles[name], b, f"{before_full}/{n} → {after_full}/{n}",
                         f"{old_total} → {new_total}", f"{old_qfc}/{n} → {new_qfc}/{n}"))
    return ["## Ours 修复前后对比：搜索覆盖与计费", "",
            f"修复前 JSON SHA-256：`{data['before']['artifact_sha256']}`；已核对三库封存摘要与历史清单一致。", "",
            "“六措施已测”按搜索阶段实际收费的措施种类（含 u0）计；确认不算入覆盖。"
            "调用数为搜索与确认的精确合计，不是原生运行次数。", "",
            _table(("库", "预算", "六措施已测历史", "逻辑查询总数", "QFC 检出历史"), rows), ""]


def _litmus_interpretation(data):
    sections = data["sections"]
    b, p, a = (sections[k] for k in ("track_b_probes", "track_a_v21_pilot", "track_a_cal32"))
    n = b["budgets"][-1]

    def score(section, method):
        return section["method_results"][method]["summary"]["uniform"]

    tradeoffs = "、".join(f'{m} {_pct(score(b, f"{m}@{n}")["SEAR"]["rate"])}%'
                         for m in ("Ours", "B6", "B4", "B7"))
    recalls = "、".join(f'{m} {_pct(score(b, f"{m}@{n}")["Rec_IVa"]["rate"])}%'
                        for m in ("Ours", "B6", "B4", "B7"))
    before = data.get("before", {}).get("sections", {})
    refutations = []
    if before:
        old = before["track_a_cal32"]
        key = f"Ours@{a['budgets'][0]}"
        bad_before = sum(r["certified_baseline_refuted_in_pool"] for r in old["ours_decisions"][key])
        bad_after = sum(r["certified_baseline_refuted_in_pool"] for r in a["method_results"][key]["decisions"])
        before_alert = old["summaries"][key]["uniform"]["Alert_IVb"]["rate"]
        after_alert = score(a, key)["Alert_IVb"]["rate"]
        refutations.append(f"- cal32 的 {key}：同库反驳的现状认证从 {bad_before} 变为 {bad_after}，"
                           f"IV-b 告警率从 {_pct(before_alert)}% 变为 {_pct(after_alert)}%。"
                           "更窄的余量区间不能当作安全证明。")
    return ["## 本次修复能说明什么", "",
            f"- Track B 在 B_sim={n} 时，机会工况 SEAR 为 {tradeoffs}；IV-a 告警召回为 {recalls}。"
            "覆盖改善不能代替正确干预，低 AIAR 也可能来自少派措施；必须与 SVR、SEAR、告警和成本同看。",
            f"- cal32 只有 {a['regimes']['I']+a['regimes']['III']} 个 I/III 历史，"
            f"v2.1 pilot 有 {p['regimes']['I']+p['regimes']['III']} 个；NA 不等于 0%，这两个库都不能评价机会工况干预率。",
            *refutations,
            "- 同一 o0 的逻辑种子复查可确认代码路径和计费，不能检验随机种子间的可靠性或 UCB 在原生重复中的覆盖率。"
            "较小的残差带不是校准证明；这些结果不是独立留出集，也不能推广到其它场景。", ""]


def render_litmus(data):
    sections = data["sections"]
    titles = {"track_a_cal32": "1. Track A v2 · cal32",
              "track_b_probes": "2. Track B v2 · R1–R5c",
              "track_a_v21_pilot": "3. Track A v2.1 · pilot"}
    lines = ["# Ours 与 B1–B7：梨泰院三个封存库试金石对照", "", data["banner"], "",
             "**原生仿真新启动 0 次。** 三库分别计算；R5b/R5c 是 Track B 的子表，不是额外样本。"
             "每段历史等权，历史内每个世界等权。Oracle 按每格原生结果事后选安全且最低成本的措施，不参与排名。", "",
             "B1/B5 在各自 Track A 库留一历史标定；Track B 仅用 v2 cal32 标定，不读探针结果训练。"
             "Track B 没有因果相机帧，B1 按原规则保留上一步 u0；不能据此评价其有视频时的能力。"
             "B5 实际运行 Alphapose PyTorch，训练回执见 JSON；v2.1 每折仅 216 个可用分支，不能代表论文规定的 1,200 次训练规模。", "",
             "Ours 拟合余量、成本、配对成本差、生效四个通道。GP 核幅度以两个先验伪观测池化物理尺度与按世界计的残差平方和，"
             "单一世界及其复测不能提供跨世界残差自由度。单世界拟合外推现状认证时，"
             "复核余量若超过预测上界，即使仍未越限，也不认证未覆盖的世界。"
             "所有未剪枝措施先共用一个高风险世界和一次基准查询。先补空间覆盖，再对实测临界格复测；"
             "若余下只是不具边界信息的重复查询，则保留预算。未对封存结果调参。", "",
             "表中比率单位为 %，成本单位为人·秒。QFC 为检出历史数 / 全部历史数、检出历史平均首次反例查询序号；"
             "未检出历史按实耗右删失（逐历史值见 JSON）。只比较条件均值会偏向少数易检出样本。"
             "SEAR 仅看 I/III；现状认证仅看 0；FAR 仅看 0/I/III。NA 表示该库没有相应工况或指标不适用。", ""]

    def emit(section, title):
        lines.extend([f"## {title}", "",
                      f"{len(section['histories'])} 段历史/探针，{section['branch_count']} 分支。"
                      f"工况数：{_regime_line(section)}。", ""])
        results = section["method_results"]
        section_name = next((k for k, v in sections.items() if v is section), None)
        before = data.get("before", {}).get("sections", {}).get(section_name)
        if before:
            lines.extend(["**Ours 修复前后对比（各预算同库同分母）**", ""])
        for i, budget in enumerate(section["budgets"]):
            order = (["u0", "B1", "B2"] if i == 0 else []) + [
                f"{m}@{budget}" for m in ("B3", "B4", "B5", "B6", "B7", "Ours")
            ] + (["Oracle"] if i == 0 else [])
            if before:
                order.insert(order.index(f"Ours@{budget}"), f"Ours@{budget} 修复前")

            def stats(key):
                if key.endswith(" 修复前"):
                    original = key.removesuffix(" 修复前")
                    return (before["summaries"][original]["uniform"], before["ours_decisions"][original])
                return results[key]["summary"]["uniform"], results[key]["decisions"]

            lines.extend([f"### B_sim = {budget}" + ("（后续档位沿用此表的零预算参照与 Oracle）" if i == 0 else ""),
                          "", _table(
                ("方法", "AIAR", "SVR", "SEAR", "0 认证", "Rec IV-a", "Alert IV-b", "FAR",
                 "净节省", "Regret", "QFC 检出 · 均值", "查询均值", "II 输出数"),
                ((k + " 修复后" if before and k == f"Ours@{budget}" else k,
                  _pct(s["AIAR"]), _pct(s["SVR"]), *(_pct(s[key]["rate"]) for key in
                  ("SEAR", "certified_u0_on_0", "Rec_IVa", "Alert_IVb", "FAR_0_I_III")),
                  _num(s["net_saving"]), _num(s["Regret"]),
                  "NA" if s["QFC_detected"] is None else
                  f'{s["QFC_detected"]}/{s["histories"]} · {_num(s["QFC_mean_if_detected"])}',
                  _num(s["queries_used_mean"]),
                  sum(r["decision"]["conditional_thresholds"] is not None for r in decisions)
                  if k != "Oracle" and not k.endswith(" 修复前") else
                  sum(r["conditional"] for r in decisions) if k.endswith(" 修复前") else "NA")
                 for k in order for s, decisions in (stats(k),))), ""])
        refuted = {n: sum(r["certified_baseline_refuted_in_pool"] is True for r in row["decisions"])
                   for n, row in results.items()}
        lines.extend(["现状认证被同库某个世界反驳的次数：" +
                      ("；".join(f"{n}={count}" for n, count in refuted.items() if count) or "未见") + "。", ""])

    if "before" in data:
        lines.extend(_ours_before_after(data, titles))
    for key, title in titles.items():
        section = sections[key]
        emit(section, title)
        if "r5b_r5c_subset" in section:
            emit(section["r5b_r5c_subset"], "2a. R5b/R5c（仅子集，不加回分母）")
    lines.extend(_render_conservation(sections, titles))
    lines.extend(_litmus_interpretation(data))
    lines.extend(["## B2 连续余量保真度", "",
                  "漏报率 = 宏观判安全而原生越限 / 原生越限分支；括号内为分子/分母。"
                  "v2.1 的 B2 与 Ours 共用适配器的连续双向 OD 输入；"
                  "v2 Track B 的 R5b/R5c 额外 OD 不在旧适配器的公开输入中。"
                  "不同工况构成、容量配置和样本数一起变化，不能从此跨库比较估计加入 OD 的因果收益。", "",
                  _table(("库", "分支数", "余量 Pearson", "余量 Spearman", "越限漏报率", "成本平均偏差"),
                         ((title, m["n"], _num(m["margin"]["pearson"], 4), _num(m["margin"]["spearman"], 4),
                           f'{_pct(m["false_safe_rate"])}% ({m["FP_false_safe"]}/{m["FP_false_safe"] + m["TN_unsafe"]})',
                           _num(m["J"]["bias_prediction_minus_native"]))
                          for key, title in titles.items()
                          for m in (sections[key]["macro_fidelity"]["overall"],))), "",
                  f"[机器可读结果与训练回执](assets/{LITMUS_DATA.name})包含各库完整逐历史、逐世界结果、"
                  "查询轨迹、删失、FAR/SEAR 分母、额外评分视图及输入/源码摘要。"])
    return "\n".join(lines) + "\n"


def _resolve_bank_adapter(bank_root, workspace):
    """Resolve the registered SceneAdapter and task loader from a sealed bank."""
    plan = Path(bank_root) / "probe_plan.json"
    if not plan.is_file() and not (Path(bank_root) / "registration.json").is_file():
        manifest = Path(bank_root) / "multi_order_parts.json"
        if manifest.is_file():
            plan = Path(bank_root) / read(manifest)["parts"][0] / "probe_plan.json"
        else:
            plan = next(iter(sorted(Path(bank_root).glob("*/probe_plan.json"))), plan)
    if plan.is_file():
        loaded = read(plan)
        if loaded["preset"].get("adapter") == "bund_v2041":
            from ..methods.assessment.paper_b_v2.adapters import BundSceneAdapter, load_bund_task_from_order
            return BundSceneAdapter(workspace), load_bund_task_from_order
        if loaded.get("scene", {}).get("adapter") == "lkf_v3":
            from ..methods.assessment.paper_b_v2.adapters import LKFSceneAdapter, load_lkf_task_from_bank
            return LKFSceneAdapter(workspace), load_lkf_task_from_bank
        from ..methods.assessment.paper_b_v2.adapters import FuzimiaoSceneAdapter, load_fuzimiao_task_from_bank
        _require(loaded["scene"]["adapter"] == "fzm_v3", "Unsupported multi-order probe adapter")
        return FuzimiaoSceneAdapter(workspace), load_fuzimiao_task_from_bank
    reg_file = Path(bank_root) / "registration.json"
    release_file = Path(bank_root) / "release.json"
    _require(read(release_file)["registration_sha256"] == sha(reg_file),
             f"Changed sealed bank registration: {bank_root}")
    reg = read(reg_file)
    scene_id = reg["scene"]["id"]
    if scene_id == V21:
        protocol_digest = reg["candidate_identity"]["versioned_design"]["protocol_sha256"]
        adapter = ItaewonSceneAdapter(
            workspace, scene_id=V21, sealed_protocol=(reg["protocol"], protocol_digest),
        )
        return adapter, load_itaewon_task_from_bank
    if scene_id == "itaewon_2022_v2_cal":
        return ItaewonSceneAdapter(workspace), load_itaewon_task_from_bank
    raise ValueError(f"Unsupported multi-order bank scene_id: {scene_id!r}")


def _multi_bank_report(results):
    from .paper_b_v2_multi_order import render_multi_order

    if len(results) == 1:
        return results[0], render_multi_order(results[0])
    summary = []
    for result in results:
        manifest = result["manifest"]
        summary.append({
            "scene_id": manifest["scene_id"], "track": manifest.get("track", "A"),
            "path": manifest["path"], "histories": len(result["histories"]),
            "regimes": result["regimes"], "branches": result["branch_count"],
            "metrics": {name: row["summary"]["uniform"] for name, row in result["method_results"].items()},
        })
    lines = ["# 论文 B 多场景多次序诊断", "", "各库独立标定和评分。工况按各库合并次序后的实测分类统计。", "",
             _table(("库", "场景", "轨道", "历史数", "分支数", *REGIMES),
                    ((i, s["scene_id"], s["track"], s["histories"], s["branches"],
                      *(s["regimes"][r] for r in REGIMES)) for i, s in enumerate(summary, 1))), "",
             _table(("库", "场景", "轨道", "方法", "AIAR (%)", "SVR (%)", "净节省", "Regret"),
                    ((i, s["scene_id"], s["track"], name, _pct(m["AIAR"]), _pct(m["SVR"]),
                      _num(m["net_saving"]), _num(m["Regret"]))
                     for i, s in enumerate(summary, 1) for name, m in s["metrics"].items())), ""]
    for i, result in enumerate(results, 1):
        lines.extend([f"## 库 {i} · {result['manifest']['path']}", "",
                      render_multi_order(result).replace("# ", "## ", 1), ""])
    return ({"schema": 1, "audit_kind": "paper_b_v2_multi_scene_replay", "native_simulations_launched": 0,
             "summary": summary, "banks": results}, "\n".join(lines))


def main(argv=None):
    parser = ArgumentParser(description=__doc__)
    parser.add_argument("--workspace", type=Path, default=Path(__file__).resolve().parents[3])
    parser.add_argument("--track-a", type=Path, default=DEFAULT_A)
    parser.add_argument("--track-b", action="append", metavar="LABEL=PATH")
    parser.add_argument("--litmus", action="store_true", help="Replay the three banks and write new litmus artifacts")
    parser.add_argument("--multi-order", action="store_true",
                        help="Run strict 3-way seed-isolated multi-order replay on a sealed M>=3 bank")
    parser.add_argument("--bank", type=Path, action="append",
                        help="Repeat for independently calibrated multi-order banks")
    parser.add_argument("--budgets", type=str, default="12,16,24,32",
                        help="Comma-separated B_sim budgets (with --multi-order)")
    parser.add_argument("--report", type=Path, help="Override Markdown report output path (with --multi-order)")
    parser.add_argument("--data", type=Path, help="Override JSON output path (with --multi-order)")
    parser.add_argument("--pilot", type=Path, help="v2.1 sealed pilot directory (with --litmus)")
    parser.add_argument("--before", type=Path, help="Pre-fix litmus reference (default: existing litmus JSON)")
    parser.add_argument("--b5-workers", type=int, default=4)
    parser.add_argument("--protocol", choices=("auto", "m3", "m5"), default="auto")
    parser.add_argument("--m5-ordered-confirm", action="store_true")
    parser.add_argument("--v3", "--include-v3", action="store_true")
    parser.add_argument("--v22", "--include-v22", action="store_true", help="Stage 1 multi-order comparison")
    parser.add_argument("--skip-b5", action="store_true", help="Development replay without neural training")
    args = parser.parse_args(argv)
    if args.v3 or args.v22 or args.protocol != "auto" or args.m5_ordered_confirm:
        args.multi_order = True
    if args.skip_b5 and not args.multi_order:
        parser.error("--skip-b5 requires multi-order replay")
    if args.litmus and args.multi_order:
        parser.error("--litmus and --multi-order are mutually exclusive")
    if args.multi_order:
        from .paper_b_v2_multi_order import (
            MULTI_ORDER_DATA, MULTI_ORDER_REPORT, run_multi_order,
        )
        if args.v3:
            MULTI_ORDER_REPORT = Path("doc/record/2026-12-14_PhysRes-v3开发集回放.md")
            MULTI_ORDER_DATA = Path("doc/record/assets/2026-12-14_physres_v3.json")
        elif args.v22:
            MULTI_ORDER_REPORT = Path("doc/record/2026-12-13_PhysRes-v22开发集回放.md")
            MULTI_ORDER_DATA = Path("doc/record/assets/2026-12-13_physres_v22.json")
        banks = [args.workspace / p for p in (args.bank or [Path("v21/i21m")])]
        report_path = (args.report if args.report is not None else args.workspace / MULTI_ORDER_REPORT).resolve()
        data_path = (args.data if args.data is not None else args.workspace / MULTI_ORDER_DATA).resolve()
        for output in (report_path, data_path):
            if any(output.is_relative_to(bank.resolve()) for bank in banks):
                parser.error("Refusing to write an audit artifact into an input bank")
        budgets = tuple(int(part.strip()) for part in args.budgets.split(",") if part.strip())
        results = []
        for bank in banks:
            adapter, task_loader = _resolve_bank_adapter(bank, args.workspace)
            results.append(run_multi_order(
                bank, adapter, task_loader=task_loader, budgets=budgets, b5_workers=args.b5_workers,
                protocol=args.protocol, m5_ordered_confirm=args.m5_ordered_confirm,
                include_v22=args.v22, **({"include_v3": True} if args.v3 else {}), **({"enable_b5": False} if args.skip_b5 else {}),
                bank_label=bank.name, progress=lambda msg: print(msg, flush=True),
            ))
        data, markdown = _multi_bank_report(results)
        report_path.parent.mkdir(parents=True, exist_ok=True)
        data_path.parent.mkdir(parents=True, exist_ok=True)
        data_path.write_text(json.dumps(data, indent=1, ensure_ascii=False, allow_nan=False) + "\n", encoding="utf-8")
        report_path.write_text(markdown, encoding="utf-8")
        print(report_path)
        print(data_path)
        return
    probes = None
    if args.track_b:
        probes = {}
        for item in args.track_b:
            label, sep, value = item.partition("=")
            if not sep or not label or not value or label in probes:
                parser.error("--track-b requires unique LABEL=PATH entries")
            probes[label] = Path(value)
    if (args.pilot is not None or args.before is not None) and not args.litmus:
        parser.error("--pilot and --before require --litmus")
    report_path, data_path = ((args.workspace / p).resolve() for p in
                              ((LITMUS_REPORT, LITMUS_DATA) if args.litmus else (REPORT, DATA)))
    banks = [args.track_a, *(DEFAULT_B if probes is None else probes).values()]
    pilot = args.pilot or args.workspace / DEFAULT_PILOT
    if args.litmus:
        banks.append(pilot)
    for output in (report_path, data_path):
        if any(output.is_relative_to(Path(bank).resolve()) for bank in banks):
            parser.error("Refusing to write an audit artifact into an input bank")
    settings = {"workspace": args.workspace, "b5_workers": args.b5_workers,
                "progress": lambda msg: print(msg, flush=True)}
    if args.litmus:
        ref = args.before or data_path
        before = (read(ref), sha(ref)) if args.before is not None or ref.is_file() else None
        data = run_litmus(args.track_a, probes, pilot_bank=pilot, **settings)
        if before:
            _attach_litmus_before(data, *before, preserve_original=args.before is None)
        markdown = render_litmus(data)
    else:
        data = run_diagnostic(args.track_a, probes, **settings)
        if data_path.is_file():
            _add_p01_comparison(data, read(data_path), sha(data_path))
        markdown = render_report(data)
    data_path.parent.mkdir(parents=True, exist_ok=True)
    data_path.write_text(json.dumps(data, indent=1, ensure_ascii=False, allow_nan=False)+"\n", encoding="utf-8")
    report_path.write_text(markdown, encoding="utf-8")
    print(report_path)
    print(data_path)


if __name__ == "__main__":
    main()
