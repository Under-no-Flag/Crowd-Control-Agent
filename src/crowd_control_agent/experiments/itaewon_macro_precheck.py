"""Prospective Itaewon macro response check; neither enrollment nor a native oracle."""

from collections import Counter
from itertools import product

from ..evaluation.urban_oracle_v2 import classify_panel_v2
from ..methods.assessment.paper_b_v2.adapters.itaewon import FEATURES, V21, ItaewonSceneAdapter, issue_time_demands
from ..methods.assessment.paper_b_v2.contracts import (
    BenchmarkTask, ObservationPacket, WorldState, select_minimax_regret,
)
from .native_dual_track_bank import enroll_native_dual_track
from .versioned_native_inputs import read_design


def screening_task(adapter, protocol, enrollment, history):
    """Forecast point plus an unweighted factorial sensitivity grid, no issued camera packet."""
    macro, prefix = issue_time_demands(history, allow_extra=True)
    forecast = history["demand"]["future_forecast"]
    pulse = forecast["station_pulse_people"]
    share = forecast["station_share_to_north_west"]
    stock, dwell = 65., 120.
    vectors = [(stock, dwell, pulse["point"], share["point"], 1.)]
    vectors += [(n, dwell, p, w, 1.) for n, p, w in product(
        protocol["feature_bounds"][FEATURES[0]], pulse["range"], share["range"])]
    worlds = tuple(WorldState(i, dict(zip(FEATURES, v, strict=True)), v, float(i > 0))
                   for i, v in enumerate(vectors))
    issue = protocol["issue_s"]
    bounds = {k: tuple(v) for k, v in protocol["feature_bounds"].items()}
    streams = enrollment["streams"]
    main = protocol["special"]["main_comparison"]
    return BenchmarkTask(adapter.scene_id, history["id"], adapter.actions, adapter.hurdles,
                         main.get("epsilon_loss", 0), protocol["tau_cond"],
                         ObservationPacket(issue, (), FEATURES, bounds), worlds,
                         streams["search"], streams["label_certification"], main["online_budget"],
                         {"track": "A", "split": "calibration", "sample_period_s": protocol["sample_period_s"],
                          "macro_demand": macro, "macro_preissue": prefix})


def diagnose(root, preset):
    scene, protocol, splits = read_design(root, preset)
    if scene["id"] != V21:
        raise ValueError("This macro pre-check requires Itaewon v2.1 inputs")
    adapter = ItaewonSceneAdapter(root, scene_id=V21)
    enrollment = enroll_native_dual_track(splits, protocol, ("calibration",))["track_a"]
    histories = {h["id"]: h for h in splits["calibration"]}
    rows = []
    for entry in enrollment:
        task = screening_task(adapter, protocol, entry, histories[entry["id"]])
        panel = {w.world_id: {a: adapter.predict_macro(task, w, a) for a in task.actions} for w in task.pool}
        eligibility = select_minimax_regret(task, panel)
        verification = {}
        for a, ids in eligibility.eligible_worlds.items():
            rule = adapter.build_verification_rule(task, a, ids)
            if rule:
                verification[a] = rule["covered_world_ids"]
        label = classify_panel_v2({w: {a: {"margin": x.margin, "J": x.J, "effective": x.effective}
                                         for a, x in arms.items()} for w, arms in panel.items()},
                                  task.actions, task.hurdles, task.centre.world_id, verification, task.tau_cond)
        rows.append({
            "history_id": task.history_id, "stratum": entry["source_stratum"], "macro_regime": label["regime"],
            "forecast_rates_people_min": adapter.task_context_features(task), "macro_map_trap": label["map_trap"],
            "centre_main_slope_margins": {a: x.facility_margins["main_slope"] for a, x in panel[0].items()},
            "centre_worst_margins": {a: x.margin for a, x in panel[0].items()},
            "coverage_profile": label["coverage_profile"],
            "max_abs_mass_residual_people": max(x.facility_summaries[0]["max_abs_mass_residual_people"]
                                                for arms in panel.values() for x in arms.values()),
        })
    return {
        "kind": "macro_precheck_only", "native_runs": 0, "admission_uses_macro_results": False,
        "worlds_per_history": 9,
        "grid": "centre plus full blind-stock bounds × registered station pulse range × registered west share range;"
                " dwell=120 s and south lateral multiplier=1",
        "camera_packet": "none; warm start from registered pre-issue demand only",
        "stratum_counts": dict(Counter(row["stratum"] for row in rows)),
        "macro_regime_counts": dict(Counter(row["macro_regime"] for row in rows)),
        "histories": rows,
    }
