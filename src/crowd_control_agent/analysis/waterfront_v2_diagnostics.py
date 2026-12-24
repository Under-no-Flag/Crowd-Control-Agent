"""Independent Bund R4 draft diagnostics. No native runs or frozen scoring imports."""

from __future__ import annotations

import hashlib
import json
from collections import Counter, defaultdict
from collections.abc import Iterable, Mapping
from itertools import accumulate, combinations, groupby
from math import inf, isclose
from pathlib import PureWindowsPath
from statistics import fmean, median

RAMP_AREA_M2 = 122.3765
_FLOW = ("eastbound_people", "westbound_people")
_PRE = ("east_crossing_rate_people_min", "west_crossing_rate_people_min",
        "promenade_rate_people_min", "stock_apron_slope")


def _times(values: list[float]) -> dict:
    return dict(count=len(values), median=median(values) if values else None,
                p95=_percentile(values, 95), max=max(values, default=None))


def _percentile(values: list[float], p: int) -> float | None:
    if not values:
        return None
    ordered = sorted(values)
    i, remainder = divmod((len(values) - 1) * p, 100)
    if not remainder:
        return ordered[i]
    return ordered[i] + (ordered[i + 1] - ordered[i]) * remainder / 100


def compute_channel_retention_diagnostics(
    passages: Iterable[Mapping | tuple], *, channels=("N", "S"), ramp_area_m2=RAMP_AREA_M2,
    fps=5, horizon_s=1500, control_end_s=600, density_thresholds=(2.0, 2.5),
) -> dict:
    """Sample [entry, finish) at whole seconds. Durations exclude the terminal snapshot.

    Rolling flow is the net change over (t-60, t], with zero inventory before issue.
    Only completed passages enter travel-time statistics.
    """
    if fps <= 0 or not 0 < control_end_s <= horizon_s or ramp_area_m2 <= 0:
        raise ValueError("Invalid sampling, control window or area")
    events = {ch: Counter() for ch in channels}
    times = {ch: [[], []] for ch in events}
    last = {}
    for row in passages:
        if isinstance(row, Mapping):
            ch = row.get("ch", row.get("channel"))
            side, start, end = row["side"], row["entry_frame"], row["finish_frame"]
        else:
            _, ch, side, start, end = row
        if ch not in events:
            continue
        start, side = int(start), int(side)
        if side not in (0, 1) or not 0 <= start <= horizon_s * fps:
            raise ValueError("Invalid passage entry or side")
        events[ch][start] += 1
        if end is not None:
            end = int(end)
            if not start <= end <= horizon_s * fps:
                raise ValueError("Invalid passage finish")
            events[ch][end] -= 1
            times[ch][side].append((end - start) / fps)
            last[ch] = max(last.get(ch, 0), end / fps)

    result = {}
    for ch, changes in events.items():
        delta = [0] * (horizon_s + 1)
        for frame, change in changes.items():
            delta[(frame + fps - 1) // fps] += change
        occ = list(accumulate(delta))
        rolling = [x - (occ[t - 60] if t >= 60 else 0) for t, x in enumerate(occ)]
        peak = max(occ)
        occupancy = dict(peak_people=peak, peak_time_s=occ.index(peak),
                         mean_during_control=fmean(occ[:control_end_s]),
                         at_control_end=int(occ[control_end_s]))
        density = dict(ramp_area_m2=ramp_area_m2, peak_density_p_m2=peak / ramp_area_m2)
        for t in (300, 600):
            value = int(occ[t]) if t <= horizon_s else None
            occupancy[f"at_{t}s"] = value
            density[f"density_at_{t}s_p_m2"] = None if value is None else value / ramp_area_m2
        for limit in density_thresholds:
            suffix = str(float(limit)).replace(".", "_")
            above = [x >= limit * ramp_area_m2 for x in occ[:-1]]
            runs = (sum(1 for _ in run) for high, run in groupby(above) if high)
            density[f"sustained_s_ge_{suffix}"] = max(runs, default=0)
            density[f"cumulative_s_ge_{suffix}"] = sum(above)
        values = times[ch][0] + times[ch][1]
        stats = _times(values)
        stats.update(mean=fmean(values) if values else None,
                     p90=_percentile(values, 90),
                     by_side={str(i): _times(v) for i, v in enumerate(times[ch])})
        for limit in (60, 120):
            count = sum(t > limit for t in values)
            stats[f"count_gt_{limit}s"] = count
            stats[f"share_gt_{limit}s"] = count / len(values) if values else None
        flow = dict(max_rolling_60s_in_minus_out=max(rolling),
                    max_rolling_60s_time_s=rolling.index(max(rolling)),
                    peak_cumulative_in_minus_out=peak,
                    cumulative_in_minus_out_at_600s=occupancy["at_600s"])
        result[ch] = dict(completed_passages=len(values), unfinished_at_horizon=int(occ[-1]),
                          occupancy_1hz_summary=occupancy, density_summary=density,
                          crossing_time_s=stats, flow_imbalance=flow, last_finish_s=last.get(ch))
    return result


def summarize_crossings_csv_rows(rows: Iterable[Mapping], *, ramp_area_m2=RAMP_AREA_M2) -> list[dict]:
    """Flag either high snapshot density, 20 retained people or a severe duration."""
    if ramp_area_m2 <= 0:
        raise ValueError("Invalid area")
    result = []
    for row in rows:
        a, b = (int(row[f"inside_at_{t}s"]) for t in (300, 600))
        result.append(dict(row, density_at_300s_p_m2=a / ramp_area_m2,
                           density_at_600s_p_m2=b / ramp_area_m2,
                           stagnation_flag=max(a, b) >= 2 * ramp_area_m2 or b >= 20
                           or float(row.get("max_s") or 0) > 120))
    return result


def _history_flags(group: list[tuple]) -> tuple[bool, bool, bool]:
    """Require opposing feasible choices, or strict opposite costs on the same pair."""
    sets = [actions for actions, _ in group]
    reversal = any(a - b and b - a for a, b in combinations(sets, 2))
    orders = set()
    for actions, costs in group:
        for a, b in combinations(actions.intersection(costs), 2):
            if costs[a] != costs[b]:
                orders.add((a, b) if costs[a] < costs[b] else (b, a))
    return any(sets) and not all(sets), reversal, any((b, a) in orders for a, b in orders)


def _coverage(sets: list[set]) -> tuple:
    opportunities = sum(map(bool, sets))
    counts = Counter(a for actions in sets for a in actions)
    best = min(counts, key=lambda a: (-counts[a], a), default=None)
    hits = counts[best]
    return (best, hits / opportunities, (opportunities - hits) / opportunities) if opportunities else (None, 0., 0.)


def evaluate_discrimination_gates(state_records: Iterable[dict], gates_cfg: dict) -> dict:
    """Feasible lists denote qualifying interventions. Coverage is conditional on Opp.

    Safe means neither hard nor soft. Regime 0 optimal requires safety and no Opp.
    History rates include singleton histories. Seed comparisons require complete
    panels with at least two replicates. Missing evidence cannot pass stability.
    """
    rows = list(state_records)
    n = len(rows)
    if len({(r["history_id"], r["state_id"]) for r in rows}) != n:
        raise ValueError("Duplicate history/state")
    histories = defaultdict(list)
    candidates = set(gates_cfg.get("all_candidate_actions", []))
    pooled, panels = [], []
    for r in rows:
        actions = set(r["feasible_actions"]) - {"u0"}
        pooled.append(actions)
        histories[r["history_id"]].append((actions, r.get("action_costs", {})))
        candidates.update(r.get("all_candidate_actions", []))
        candidates.update(actions)
        candidates.update(r.get("risk_transfer_actions", []))
        panel = {str(k): frozenset(v) - {"u0"} for k, v in r.get("by_seed_feasible", {}).items()}
        panels.append(panel)
        candidates.update(*panel.values())
    candidates.discard("u0")
    primary = set(gates_cfg.get("primary_actions", candidates))
    safe = [not (r["u0_hard"] or r["u0_soft"]) for r in rows]
    opp = sum(map(bool, pooled))
    exclusive = Counter(next(iter(s)) for s in pooled if len(s) == 1)
    shares = {a: exclusive[a] / (opp or 1) for a in sorted(candidates)}
    counts = {a: sum(a in s for s in pooled) for a in shares}
    best, coverage, gain = _coverage(pooled)
    flags = [_history_flags(g) for g in histories.values()]
    seeds = sorted(set().union(*panels))
    complete = len(seeds) >= 2 and all(len(p) == len(seeds) for p in panels)
    agreements = sum(len(set(p.values())) == 1 for p in panels)
    gains = {k: _coverage([p[k] for p in panels])[2] for k in seeds} if complete else {}
    size = n or 1
    hard = sum(r["u0_hard"] for r in rows)
    metrics = dict(
        u0_hard_rate=hard / size, u0_safe_rate=sum(safe) / size,
        u0_soft_only_rate=(n - hard - sum(safe)) / size,
        opp_rate=opp / size, no_opp_rate=(n - opp) / size,
        regime0_u0_optimal_rate=sum(ok and not s for ok, s in zip(safe, pooled)) / size,
        infeasible_all_actions_rate=sum(r["u0_hard"] and not s for r, s in zip(rows, pooled)) / size,
        risk_transfer_state_rate=sum(bool(r.get("risk_transfer_actions")) for r in rows) / size,
        exclusive_opp_counts={a: exclusive[a] for a in shares}, exclusive_opp_shares=shares,
        per_action_feas_counts=counts, dead_actions=[a for a in counts if not counts[a]],
        best_fixed_action=best, best_fixed_measure_coverage=coverage, switching_coverage_gain=gain,
        multi_seed_exact_feas_agreement=agreements / size if complete else None,
        seed_boundary_state_rate=(n - agreements) / size if complete else None,
        per_seed_switching_gains=gains,
    )
    for i, key in enumerate(("opp_switch", "feas_reversal", "cost_reversal")):
        metrics[f"within_history_{key}_rate"] = sum(f[i] for f in flags) / (len(flags) or 1)

    checks = {"nonempty_states": bool(n)}
    for key, limit in gates_cfg.items():
        if key in ("all_candidate_actions", "primary_actions"):
            continue
        if key.startswith("forbid_"):
            checks[key] = limit is True
        elif key == "min_actions_with_exclusive_opp":
            checks[key] = len(exclusive) >= limit
        elif key == "min_primary_actions_with_5pct_exclusive_opp":
            checks[key] = sum(shares.get(a, 0) >= .05 for a in primary) >= limit
        elif key == "max_dead_actions_zero_feas":
            checks["dead_actions"] = len(metrics["dead_actions"]) <= limit
        elif key == "per_seed_switching_gain_min":
            checks["per_seed_switching_gain"] = bool(gains) and min(gains.values()) >= limit
        else:
            name, op = key.rsplit("_", 1)
            value = metrics[name]
            if op == "range":
                checks[name] = limit[0] <= value <= limit[1]
            elif op in ("min", "max"):
                checks[name] = value is not None and (value >= limit if op == "min" else value <= limit)
            else:
                raise ValueError(f"Unknown gate {key}")
    failed = [k for k, passed in checks.items() if not passed]
    return dict(passed=not failed, failed_gates=failed, metrics=metrics, gate_checks=checks)


def build_causal_preissue_signature(history: dict, future_state: dict) -> str:
    """Hash the 18 ten-second boundary intervals, independent of post-issue draws."""
    pre = history["demand"]["preissue"]
    rates = {key: float(pre[key]) for key in _PRE}
    schedule = [(t, t + 10, rates) for t in range(0, 180, 10)]
    data = json.dumps(schedule, sort_keys=True, separators=(",", ":"), allow_nan=False)
    return hashlib.sha256(data.encode()).hexdigest()

def _inside(x: float, rule: dict) -> bool:
    return (rule.get("min_inclusive", -inf) <= x <= rule.get("max_inclusive", inf)
            and rule.get("min_exclusive", -inf) < x < rule.get("max_exclusive", inf))


def _seeds(history: dict) -> list[int]:
    return [history["history_seed"], *history["search_seeds"],
            *history["label_certification_seeds"], *history["final_evaluation_seeds"]]


def audit_v2_draft_bundle(protocol_doc: dict, histories_doc: dict, pilot_doc: dict,
                          v1_histories_doc: dict, *, work_root="D:/bund_v2") -> dict:
    """Static draft checks only. Path estimates use the Track A and timing layouts."""
    errors, summary = [], {}

    def check(condition, message):
        if not condition:
            errors.append(message)

    p, pilot = protocol_doc, pilot_doc
    try:
        rows = histories_doc["histories"]
        old = v1_histories_doc["histories"]
        splits = Counter(h["split"] for h in rows)
        expected = dict(calibration=10, validation=24, ood=12)
        summary.update(history_count=len(rows), split_counts=dict(splits))
        check(splits == expected and p["track_a"]["expected_split_counts"] ==
              {"calibration": 10, "validation": 24}, "split counts")
        check(p["id"] == histories_doc["protocol_id"] == "paper_b_bund_r4_dual_track_v2_draft"
              and p["schema"] == 2 and p["version"] == "2.0-draft"
              and p["status"] == histories_doc["status"] == "draft_pending_small_scale_verification"
              and pilot["status"] == "draft_pending_approval", "draft identity")
        check(p["issue_s"] == 180 and p["sample_period_s"] == 10 and p["controls_s"] == 600
              and p["follow_up_s"] == 1500 and p["retain_transient_native"] is False
              and p["stop_rule"] == "fixed_input_strata_zero_rejection"
              and p["track_a"]["admission_rule"] == "zero_rejection_on_quality_pass"
              and p["independent_diagnostics"]["modify_frozen_scoring"] is False, "protocol isolation")
        causal = p["causal_isolation"]
        check(causal["preissue_window_s"] == 180 and causal["post_lateral_duration_s"] == 600
              and all(causal[k] is True for k in (
                  "freeze_preissue_roster", "freeze_preissue_trajectories", "freeze_preissue_cameras",
                  "forbid_future_to_past_ratio_scaling", "decouple_post_lateral_from_crossing_window",
                  "blind_upper_deck_elevation_gt_camera_max_m")), "causal isolation")
        check(pilot["track"] == "B" and pilot["retain_transient_native"] is False
              and all(doc[k] is False for doc in (p["track_b"], pilot)
                      for k in ("formal_benchmark_allowed", "included_in_main_denominator")),
              "Track B quarantine")
        check(Counter(h["replaces_v1_id"] for h in rows) == Counter(h["id"] for h in old)
              and len({h["id"] for h in rows}) == 46, "v1 replacement coverage")
        bases = dict(calibration=950000000, validation=960000000, ood=970000000)
        blocks = {k: [base + 100, base + 100 * expected[k]] for k, base in bases.items()}
        blocks["track_b_pilot"] = [98122401, 98122405]
        check(p["seed_blocks"] == blocks and p["draw_namespace"] == "paper_b_bund_r4_dual_track_v2"
              and p["retired_blind_holdout"]["id"] == "bund_v2041_r4_track_a_v1", "seed registration")
        check(pilot["id"] == "bund_r4_v2_pilot_draft"
              and pilot["benchmark"] == "paper_b_bund_v2_pilot_draft"
              and pilot["protocol_draft"] == "config/experiments/waterfront/protocol_track_a_v2_draft.json"
              and pilot["histories_draft"] == "config/experiments/waterfront/histories_track_a_v2_draft.json"
              and pilot["preissue_fixed"] == dict(zip(_PRE, (45, 45, 18, 0))), "pilot linkage")
        gates = p["pre_bank_discrimination_gates"]
        check(gates["forbid_method_ranking_selection"] is True
              and gates["forbid_post_hoc_threshold_tuning"] is True, "outcome neutrality")
        offsets = dict(search=1, label_certification=21, final_evaluation=41)
        streams = dict(search=8, label_certification=5, final_evaluation=5)
        check(p["random_streams"] == streams, "stream lengths")
        pilot_seeds = pilot["seeds"] + pilot["stability_extra_seeds"]
        check(pilot_seeds == list(range(98122401, 98122406)) and len(pilot["seeds"]) == 3,
              "pilot seeds")
        seeds = pilot_seeds + [s for h in rows for s in _seeds(h)]
        forbidden = set(range(94122401, 94122404)).union(*map(_seeds, old))
        summary["seed_overlap"] = sorted(forbidden.intersection(seeds))
        check(not summary["seed_overlap"] and len(seeds) == len(set(seeds)), "seed isolation")
        strata = {s["name"]: s for s in p["load_strata"]}
        bounds = p["feature_bounds"]
        ext = p["extended_boundary_parameters"]
        rules = p["forecast_band_rules"]
        fields = (*_FLOW, "upper_blind_stock_people", "upper_residual_dwell_s",
                  "promenade_lateral_multiplier")
        check(set(bounds) == set(fields) and len(strata) == 5, "feature or stratum schema")
        limits = [rules[k + "_max_rel_half_width"] for k in
                  ("directional_flow", "offpeak_directional_flow", "stock", "dwell", "lateral")]
        check(limits == [.25, .4, .5, .75, .25], "forecast rules")

        def boundary(d, label, pilot_cell=False):
            windows = ext["crossing_window_s"]["options"]
            if pilot_cell:
                windows = windows + ext["crossing_window_s"]["track_b_extra"]
            check(d["crossing_window_s"] in windows, label + " crossing window")
            for key in ("peak_offset_s", "downstream_egress_multiplier", "eastbound_upper_share"):
                lo, hi = ext[key]["bounds"]
                check(lo <= d[key] <= hi, label + " " + key)

        for h in rows:
            hid, split, d = h["id"], h["split"], h["demand"]
            idx = int(hid[-2:])
            seed = bases[split] + 100 * idx
            check(hid == f"bnd4v2-{split[0]}{idx:02}" and 1 <= idx <= expected[split]
                  and h["replaces_v1_id"] == hid.replace("4v2-", "4-"), hid + " mapping")
            check(h["history_seed"] == seed and all(
                h[k + "_seeds"] == list(range(seed + start, seed + start + streams[k]))
                for k, start in offsets.items()), hid + " seed offsets")
            boundary(d, hid)
            f = d["future_forecast"]
            check(set(f) == {*fields, "total_crossing_people"} and set(d["preissue"]) == set(_PRE)
                  and all(d["preissue"][k] >= 0 for k in _PRE[:3]), hid + " demand schema")
            east, west = (f[k]["point"] for k in _FLOW)
            total = east + west
            rule = strata[h["load_stratum"]]
            low = rule["name"] == "offpeak_promenade"
            check(total == f["total_crossing_people"]["point"] and _inside(total, rule)
                  and _inside(east / total, rule.get("east_share", {}))
                  and d["crossing_window_s"] in rule.get("crossing_window_s", [300]), hid + " stratum")
            if split == "ood":
                stair = ("Stair05", "Stair06", "Stair08")[(idx - 1) % 3]
                check(d["closed_stair"] == stair and d["network_variant"] == stair + "_closed_at_issue"
                      and 240 <= f[fields[2]]["point"] <= 400 and 1000 <= total <= 1560
                      and d["crossing_window_s"] in (270, 300), hid + " OOD")
            else:
                check("closed_stair" not in d and d["network_variant"] == "bund_v2041_r4",
                      hid + " unexpected closure")
            flow_limit = limits[int(low)]
            for key, limit in zip(fields, (flow_limit, flow_limit, *limits[2:])):
                lo, hi = f[key]["range"]
                x = f[key]["point"]
                # Width is relative to the declared point, including asymmetric dwell bands.
                check(bounds[key][0] <= lo < x < hi <= bounds[key][1]
                      and hi - lo <= 2 * limit * x + 1e-9, hid + " forecast " + key)
            signature = build_causal_preissue_signature(h, {})
            for i in (0, 1):
                state = {k: v[i] for k, v in bounds.items()}
                state.update({k: v["bounds"][i] for k, v in ext.items() if "bounds" in v})
                state["crossing_window_s"] = ext["crossing_window_s"]["options"][-i]
                check(signature == build_causal_preissue_signature(h, state), hid + " causal signature")

        one = pilot["phase_v1_full_menu_audit"]
        two = pilot["phase_v2_band_and_sensitivity"]
        three = pilot["phase_v3_cal_pilot"]
        menu = p["actions"]["candidate_track_a_v2_menu"]
        check(one["actions"] == p["actions"]["v1_full_menu_audit_actions"]
              and len(set(one["actions"])) == 8 and len(set(menu)) == 6
              and set(one["actions"]) - set(menu) == {"u2", "u3b"}, "menu")
        common, sens = two["common_band_reversal_cells"], two["sensitivity_cells"]
        cells = one["cells"] + common + sens
        ids = {c["id"] for c in cells}
        check(len(ids) == 26 and len(one["cells"]) == 8 and len(common) == 10
              and len(sens) == 8 and one["total_branches_planned"] == 192, "pilot cells")
        for c in cells:
            boundary(c, c["id"], True)
            check(all(lo <= c[k] <= hi for k, (lo, hi) in bounds.items()), c["id"] + " bounds")
        check({c["band_id"] for c in common} == set(two["common_bands"]) ==
              {"band_bal_270", "band_east_300", "band_west_270"}, "common bands")
        check({-60, -30, 30, 60} <= {c["peak_offset_s"] for c in sens}
              and {.75, .85} <= {c["downstream_egress_multiplier"] for c in sens}
              and any(c["promenade_lateral_multiplier"] == 1.6 for c in sens), "sensitivity coverage")
        for c in common:
            for key in _FLOW:
                band = two["common_bands"][c["band_id"]][key]
                lo, hi = band["range"]
                check(lo <= c[key] <= hi and isclose(lo, .78 * band["point"])
                      and isclose(hi, 1.22 * band["point"]),
                      c["id"] + " common band")
        extra = set(two["boundary_cells"] + [two["paired_reference_cell"]])
        check(len(extra) == 3 and extra <= {c["id"] for c in common}
              and two["actions_after_v1_lock"] == 6 and two["total_branches_planned"] == 360,
              "phase V2 budget")
        check(three["blind_validation_untouched"] is True and three["calibration_histories"] == 10
              and three["states_per_history"] == 8 and three["actions"] == 6 and three["seeds"] == 3
              and three["prefix_runs"] == 40 and three["total_branches_planned"] == 1480,
              "phase V3 budget or blind isolation")
        root = PureWindowsPath(work_root)
        paths = [root / "t" / cid / str(seed) / a / "people.mmdb"
                 for cid in ids for seed in pilot_seeds for a in one["actions"]]
        paths.extend(root / "o" / h["id"] / "o7" / "w31" / a / "people.mmdb"
                     for h in rows for a in menu)
        summary["longest_mmdb_path"] = max(len(str(path)) for path in paths)
        check(summary["longest_mmdb_path"] < 185, "people.mmdb path >= 185")
    except (KeyError, IndexError, TypeError, ValueError, AttributeError, ZeroDivisionError) as exc:
        errors.append(f"Malformed draft: {exc}")
    return dict(passed=not errors, errors=errors, summary=summary)
