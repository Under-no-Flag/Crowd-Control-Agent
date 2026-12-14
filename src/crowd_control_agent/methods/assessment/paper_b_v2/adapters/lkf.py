"""Causal Lan Kwai Fong (LKF v3) scene adapter and multi-order task loader."""

from __future__ import annotations

from collections import defaultdict
from math import exp, hypot, isfinite
from pathlib import Path
from statistics import pstdev
from types import MappingProxyType

from shapely.geometry import shape

from .....evaluation import lkf_replay
from .....provenance import digest, read, sha
from .....simulation import lkf_control_geometry, lkf_gate2_native as gates, lkf_scene
from ..contracts import BenchmarkTask, BranchOutcome, ObservationPacket, WorldState
from ..interfaces import ObservationModel, solve_observable_rectangle
from ..query_ledger import _history_id

FEATURES = (
    "core_stock_people",
    "core_residual_dwell_s",
    "entry_surge_multiplier",
    "uphill_lkf_share",
    "queen_lateral_multiplier",
)
PUBLIC_FIELDS = ("occupancy_people", "forward_crossings_people", "reverse_crossings_people")
VERIFIABLE_HINTS = MappingProxyType({
    "core_stock_people": ("core_lower", "people"),
    "entry_surge_multiplier": ("north_tail", "multiplier"),
    "uphill_lkf_share": ("wyndham_receiving", "fraction"),
    "queen_lateral_multiplier": ("queen_wyndham_public", "multiplier"),
})
DEFAULT_DEMAND = MappingProxyType({
    "initial_core_people": 28,
    "initial_alley_people": 3,
    "preissue": {
        "W1": ((0, 180, 5.0),),
        "N1": ((0, 180, 3.0),),
        "S1": ((0, 180, 3.0),),
        "Q_EN": ((0, 180, 5.0),),
        "Q_NE": ((0, 180, 4.0),),
        "Q_SW": ((0, 180, 3.0),),
        "Q_WS": ((0, 180, 2.0),),
    },
    "future": {
        "E1": ((180, 235, 9.8982), (235, 428, 16.497)),
        "W1": ((180, 235, 21.996), (235, 460, 36.66)),
        "N1": ((180, 235, 18.6966), (235, 460, 31.161)),
        "S1": ((180, 235, 16.497), (235, 460, 27.495)),
        "R1": ((180, 235, 19.74), (235, 399, 32.9)),
        "Q_EN": ((180, 235, 3.384), (235, 575, 5.64)),
        "Q_NE": ((180, 235, 2.8764), (235, 575, 4.794)),
        "Q_SW": ((180, 235, 1.8048), (235, 575, 3.008)),
        "Q_WS": ((180, 235, 1.3536), (235, 575, 2.256)),
    },
})

# Direction-resolved flow widths and slope multipliers come straight from frozen layout/capacity.
_MIXED_FRICTION_CAP = 0.62


def _peak_window(streams, window_s: float) -> float:
    """Exact maximum 60 s integral of piecewise-constant arrival rate streams (people/min)."""
    if not streams:
        return 0.0
    events = sorted({t for lo, hi, _ in streams for t in (lo, hi - window_s)})
    best = 0.0
    for t in events:
        t_end = t + window_s
        total = 0.0
        for lo, hi, rate in streams:
            ov = min(t_end, hi) - max(t, lo)
            if ov > 0:
                total += rate * ov / 60.0
        if total > best:
            best = total
    return best


def _peak_bidir_window(fwd_streams, rev_streams, window_s: float) -> tuple[float, float]:
    """Return (peak_total, counterflow_minor_fraction_at_peak)."""
    combined = [*fwd_streams, *rev_streams]
    if not combined:
        return 0.0, 0.0
    events = sorted({t for lo, hi, _ in combined for t in (lo, hi - window_s)})
    best_total = 0.0
    best_minor = 0.0
    for t in events:
        t_end = t + window_s
        f = sum(r * max(0.0, min(t_end, hi) - max(t, lo)) / 60.0 for lo, hi, r in fwd_streams)
        b = sum(r * max(0.0, min(t_end, hi) - max(t, lo)) / 60.0 for lo, hi, r in rev_streams)
        tot = f + b
        if tot > best_total:
            best_total = tot
            best_minor = min(f, b) / tot if tot > 0 else 0.0
    return best_total, best_minor


class LKFSceneAdapter:
    """Macro physics screening & causal observation adapter for Lan Kwai Fong v3."""

    scene_id = "lkf_mode_b_v3"
    feature_names = FEATURES

    def __init__(self, workspace=None, *, root=None, scene_id="lkf_mode_b_v3"):
        if scene_id not in ("lkf_mode_b_v3", "lkf_mode_b_v3_track_a_v1"):
            raise ValueError(f"Unknown LKF scene {scene_id}")
        self.scene_id = scene_id
        self.workspace = Path(workspace or root or Path(__file__).resolve().parents[6])
        scenes = self.workspace / "config/experiments/scenes"
        protocols = self.workspace / "config/experiments/protocols"
        self.scene = read(scenes / "lkf_mode_b_v3.json")
        self.capacity = read(scenes / "lkf_gate3_capacity_v3.json")
        self.raw_layout = read(scenes / "lkf_gate2_layout_v3.json")
        self.protocol = read(protocols / "paper_b_lkf_track_b_v3.json" if scene_id == "lkf_mode_b_v3"
                             else protocols.parent / "lkf/protocol_track_a_v1.json")

        geometry_path = self.workspace / self.scene["geometry"]
        if sha(geometry_path) != self.scene["geometry_sha256"]:
            raise ValueError("Changed frozen LKF v3 geometry")
        self.geometry = read(geometry_path)
        self.layout = lkf_control_geometry.compile_layout(self.geometry, self.raw_layout)
        self.network, self.route_audit = lkf_scene.validate_network(self.scene, self.geometry, self.layout)
        self.stop_limits = lkf_scene.stop_limits(self.scene, self.route_audit)

        self.hurdles = MappingProxyType({a["id"]: float(a["activation_hurdle"]) for a in self.scene["actions"]})
        self.actions = tuple(a["id"] for a in self.scene["actions"])
        self.feature_bounds = MappingProxyType({
            k: (float(self.protocol["feature_bounds"][k][0]), float(self.protocol["feature_bounds"][k][1]))
            for k in FEATURES
        })
        self.duration_thresholds = MappingProxyType({
            "density_people_m2": float(self.capacity["density"]["min_duration_s"]),
            "low_speed_m_s": float(self.capacity["low_speed"]["min_duration_s"]),
            "spillback_people": float(self.capacity["queue_storage"]["spillback_min_duration_s"]),
        })
        self._public_sensors = frozenset(s["id"] for s in self.scene["observations"]["public_sensors"])
        self._zone_a_routes = tuple(self.scene["zones"]["A"]["routes"])
        self._slope_floors = tuple(self.scene["zones"]["A"]["slope_turn_floors"])
        self._flat_floors = tuple(self.scene["zones"]["A"]["flat_merge_floors"])
        self._queue_names = tuple(self.scene["zones"]["B"]["queues"])

        # Precompute link widths, slope factors, floor areas, and per-action route paths.
        self.lines = lkf_replay.flow_lines(self.scene, self.layout)
        self._link_width = {
            name: float(info["width_m"])
            for name, info in self.lines.items()
        }
        self._floor_area = {
            obj: float(shape(mask).area)
            for obj, mask in self.layout["masks"].items()
            if obj.startswith("floor_")
        }
        self._queue_area = {
            q: float(info["walkable_area_m2"])
            for q, info in self.layout["queues"].items()
        }
        self._routes_by_id = {r["id"]: r for r in self.scene["routes"]}
        self._policies = {
            a["id"]: gates.Policy(
                a,
                self.scene["issue_s"],
                self.scene["issue_s"] + self.scene["control_assumptions"]["control_duration_s"],
                1,
            )
            for a in self.scene["actions"]
        }
        self._route_paths = self._precompute_paths()

    def _precompute_paths(self):
        walk_v = float(self.scene.get("walking_speed_m_s", 1.25))
        paths = {}
        for action in self.scene["actions"]:
            arm = action["id"]
            rules = tuple(sorted(lkf_scene.blocked_directions(action).items()))
            by_route = {}
            for r in self.scene["routes"]:
                rid = r["id"]
                nodes = [n for n in (r["origin"], r["activity"], r["destination"]) if n]
                elapsed = 0.0
                edge_hits = []
                floor_hits = []
                approaches = []
                dwell_mean = 0.5 * sum(r["dwell_s"])
                for seg_idx, (src, dst) in enumerate(zip(nodes, nodes[1:])):
                    length, edges, step_nodes = self.network.path(src, dst, rules)
                    cur_node = src
                    for edge, nxt in zip(edges, step_nodes):
                        end_a, _ = self.layout["endpoints"][edge]["nodes"]
                        direction = 0 if cur_node == end_a else 1
                        seg_t = self.network.length[edge] / walk_v
                        edge_hits.append((edge, direction, elapsed, seg_t))
                        if edge in ("wellington_w", "diag_n2") and direction == 0:
                            approaches.append((edge, elapsed))
                        elapsed += seg_t
                        floor_hits.append((nxt, elapsed, max(4.0, seg_t * 0.45)))
                        cur_node = nxt
                    if r["activity"] is not None and dst == r["activity"] and seg_idx == 0:
                        floor_hits.append((dst, elapsed, dwell_mean))
                        elapsed += dwell_mean
                by_route[rid] = {
                    "travel_s": elapsed,
                    "edges": tuple(edge_hits),
                    "floors": tuple(floor_hits),
                    "approaches": tuple(approaches),
                    "group": r["group"],
                }
            paths[arm] = by_route
        return paths

    def benchmark_identity(self) -> dict[str, str]:
        return {
            "scene": digest(self.scene),
            "capacity": digest(self.capacity),
            "protocol": digest(self.protocol),
            "layout": digest(self.raw_layout),
        }

    def verifiable_feature_hints(self, task: BenchmarkTask | None = None) -> dict[str, tuple[str, str]]:
        return dict(VERIFIABLE_HINTS)

    def predict_macro(self, task: BenchmarkTask | None, world: WorldState, action: str) -> BranchOutcome:
        if action not in self.actions:
            raise ValueError(f"Unknown LKF action: {action}")
        stock, dwell, surge, share, queen_mult = (float(world.features[k]) for k in FEATURES)
        if self.scene_id == "lkf_mode_b_v3_track_a_v1":
            if task is None or not task.metadata.get("demand"):
                raise ValueError("Track A requires the history's public demand")
            demand = task.metadata["demand"]
        else:
            demand = (task.metadata.get("demand") if task is not None and isinstance(task.metadata, dict) else None) or DEFAULT_DEMAND

        issue = float(self.scene["issue_s"])
        ctrl_dur = float(self.scene["control_assumptions"]["control_duration_s"])
        ctrl_end = issue + ctrl_dur
        policy = self._policies[action]
        one_way = policy.one_way
        wave = policy.wave
        reserve = policy.reserve
        route_info = self._route_paths[action]

        fwd_streams: dict[str, list[tuple[float, float, float]]] = defaultdict(list)
        rev_streams: dict[str, list[tuple[float, float, float]]] = defaultdict(list)
        floor_loads: dict[str, list[tuple[float, float, float]]] = defaultdict(list)
        approach_streams: dict[str, list[tuple[float, float, float]]] = defaultdict(list)

        total_people = 0.0
        total_person_s = 0.0

        # 1. Resident releases from core and alley frontages after issue_s.
        init_core = float(demand.get("initial_core_people", 28))
        init_alley = float(demand.get("initial_alley_people", 3))
        eff_stock = min(stock, init_core)
        early_core = max(0.0, init_core - eff_stock) + init_alley
        res_exit_edges = ("lkf_low", "diag_s2", "diag_s1") if not one_way else ("lkf_up", "wyndham_n2", "diag_s4")
        if eff_stock > 0:
            lo = issue + 0.65 * dwell
            hi = max(lo + 5.0, issue + 1.35 * dwell)
            rate = eff_stock * 60.0 / (hi - lo)
            total_people += eff_stock
            total_person_s += eff_stock * (145.0 / float(self.scene.get("walking_speed_m_s", 1.25)))
            for edge in res_exit_edges:
                rev_streams[edge].append((lo, hi, rate * 0.55))
            for fl in ("diag_lkf_lower", "lkf_turn", "diag_lkf_upper"):
                floor_loads[fl].append((lo, hi, eff_stock / 3.0))
        if early_core > 0:
            rate = early_core * 60.0 / 14.0
            total_people += early_core
            total_person_s += early_core * (120.0 / float(self.scene.get("walking_speed_m_s", 1.25)))
            for edge in res_exit_edges:
                rev_streams[edge].append((issue + 2.0, issue + 16.0, rate * 0.45))

        # 2. Scheduled preissue + future route demand curves.
        scale_map = {
            "core": surge * share / 0.55,
            "return": surge * (1.0 - share) / 0.45,
            "queen": queen_mult,
            "local": 1.0,
        }
        for stage in ("preissue", "future"):
            stage_curves = demand.get(stage, {})
            for rid, segs in stage_curves.items():
                if rid not in route_info:
                    continue
                info = route_info[rid]
                factor = scale_map[info["group"]] if stage == "future" else 1.0
                for lo_raw, hi_raw, rate_raw in segs:
                    lo = float(lo_raw)
                    hi = float(hi_raw)
                    rate = float(rate_raw) * factor
                    if rate <= 0 or hi <= lo:
                        continue
                    count = rate * (hi - lo) / 60.0
                    total_people += count
                    total_person_s += count * info["travel_s"]
                    for edge, direction, lag, _ in info["edges"]:
                        if direction == 0:
                            fwd_streams[edge].append((lo + lag, hi + lag, rate))
                        else:
                            rev_streams[edge].append((lo + lag, hi + lag, rate))
                    for fl, lag, res_t in info["floors"]:
                        occ = rate * res_t / 60.0
                        floor_loads[fl].append((lo + lag, hi + lag + res_t, occ))
                    for app, lag in info["approaches"]:
                        if hi + lag > issue and lo + lag < ctrl_end:
                            approach_streams[app].append((max(issue, lo + lag), min(ctrl_end, hi + lag), rate))

        # 3. Wave metering & Zone B approach queue/spillback + u4 physical reserve relief.
        queue_margins: dict[str, float] = {}
        queue_delay_s = 0.0
        spill_limit = float(self.capacity["queue_storage"]["spillback_min_people"])
        approach_throughput_scale = 1.0
        if wave:
            cycle_s = float(wave["cycle_s"])
            open_s = float(wave["open_s"])
            red_s = cycle_s - open_s
            agg_cap_pm = float(wave["aggregate_people_per_cycle"]) * (60.0 / cycle_s)
            total_app_peak = sum(_peak_window(approach_streams[q], 60.0) for q in ("wellington_w", "diag_n2"))
            if total_app_peak > 1e-6:
                approach_throughput_scale = min(1.0, agg_cap_pm / total_app_peak)
            # Split shared gate budget proportionally across the two metered approaches.
            well_peak = _peak_window(approach_streams["wellington_w"], 60.0)
            diag_peak = _peak_window(approach_streams["diag_n2"], 60.0)
            reserve_diverted_peak = 0.0
            if reserve:
                # 1/north_admission_stride of diag_n2 core arrivals divert into lkf_reserve.
                stride = float(reserve["north_admission_stride"])
                reserve_diverted_peak = diag_peak / stride
                diag_peak_eff = diag_peak - reserve_diverted_peak
            else:
                diag_peak_eff = diag_peak

            denom = max(1e-6, well_peak + diag_peak_eff)
            well_cap = agg_cap_pm * (well_peak / denom) if well_peak > 0 else agg_cap_pm * 0.5
            diag_cap = agg_cap_pm * (diag_peak_eff / denom) if diag_peak_eff > 0 else agg_cap_pm * 0.5
            # Holding capacity inside each approach queue area before spillback tail line.
            for qname, peak_q, cap_q in (
                ("wellington_w", well_peak, well_cap),
                ("diag_n2", diag_peak_eff, diag_cap),
            ):
                red_accum = peak_q * (red_s / 60.0)
                excess_pm = max(0.0, peak_q - cap_q)
                backlog = red_accum + excess_pm * (ctrl_dur / 180.0)
                # Buffer threshold scaled gently by approach footprint before crossing tail line.
                buf_hold = 0.045 * self._queue_area[qname]
                spill_people = max(0.0, backlog - buf_hold)
                queue_margins[f"{qname}::spillback_people"] = (spill_people - spill_limit) / spill_limit
                # Cyclic red delay + queue backlog delay.
                q_people = sum(r * (hi - lo) / 60.0 for lo, hi, r in approach_streams[qname])
                queue_delay_s += q_people * (red_s * red_s / (2.0 * cycle_s)) + backlog * 30.0

            if reserve:
                res_hold = 0.25 * self._queue_area["lkf_reserve"]
                res_backlog = reserve_diverted_peak * (red_s / 60.0) + max(0.0, reserve_diverted_peak - agg_cap_pm * 0.35)
                res_spill = max(0.0, res_backlog - res_hold)
                queue_margins["lkf_reserve::spillback_people"] = (res_spill - spill_limit) / spill_limit
            else:
                queue_margins["lkf_reserve::spillback_people"] = -1.0
        else:
            for qname in self._queue_names:
                queue_margins[f"{qname}::spillback_people"] = -1.0

        total_person_s += queue_delay_s

        # 4. Zone A rolling flow margins across all 11 monitored links.
        window_s = float(self.capacity["rolling_flow"]["window_s"])
        bal_cap = float(self.capacity["rolling_flow"]["balanced_people_min_m"])
        ow_cap = float(self.capacity["rolling_flow"]["one_way_people_min_m"])
        slope_factors = self.capacity["rolling_flow"]["slope_factors"]
        margins: dict[str, float] = {}
        congestion_penalty_s = 0.0

        for route in self._zone_a_routes:
            peak_tot, minor_frac = _peak_bidir_window(fwd_streams[route], rev_streams[route], window_s)
            if wave and route in ("diag_s1", "diag_s2", "diag_s3", "diag_s4", "lkf_low", "lkf_up"):
                peak_tot *= approach_throughput_scale
            width_m = self._link_width[route]
            flow_pm_m = peak_tot / max(0.5, width_m)
            base_cap = (ow_cap if route in one_way else bal_cap) * float(slope_factors.get(route, 1.0))
            # Bidirectional counterflow friction reduces effective service on two-way slopes.
            if route not in one_way and minor_frac > 0.05:
                friction = 1.0 - min(0.32, 0.85 * minor_frac)
                eff_cap = max(_MIXED_FRICTION_CAP * base_cap, base_cap * friction)
            else:
                eff_cap = base_cap
            margin = (flow_pm_m - eff_cap) / eff_cap
            margins[f"{route}::rolling_flow_people_min_m"] = margin
            if margin > 0:
                congestion_penalty_s += window_s * max(0.0, peak_tot - eff_cap * width_m)

        # 5. Zone A slope-turn & flat-merge floor density margins.
        slope_lim = float(self.capacity["density"]["slope_turn_people_m2"])
        flat_lim = float(self.capacity["density"]["flat_merge_people_m2"])
        for fl in (*self._slope_floors, *self._flat_floors):
            lim = slope_lim if fl in self._slope_floors else flat_lim
            area = max(12.0, self._floor_area.get(f"floor_{fl}", 80.0))
            segs = floor_loads.get(fl, ())
            if segs:
                ts = sorted({t for lo, hi, _ in segs for t in (lo, hi)})
                peak_occ = max(
                    sum(occ for lo, hi, occ in segs if lo <= t < hi)
                    for t in ts
                )
            else:
                peak_occ = 0.0
            # Localized hotspot concentration factor (1 m grid peak vs whole-floor mean).
            hotspot = 2.6 if fl in self._slope_floors else 2.2
            if not one_way and fl in self._slope_floors:
                hotspot *= 1.18
            local_density = (peak_occ / area) * hotspot * (approach_throughput_scale if wave else 1.0)
            margins[f"floor_{fl}::density_people_m2"] = (local_density - lim) / lim

        margins.update(queue_margins)
        total_person_s += congestion_penalty_s
        overall = max(margins.values())
        if not isfinite(overall) or not isfinite(total_person_s) or total_person_s <= 0:
            raise ValueError(f"Nonfinite LKF macro prediction for {action}")
        return BranchOutcome(
            margin=float(overall),
            J=float(total_person_s),
            effective=(action != "u0"),
            facility_margins=margins,
            conservation_margin_lower_bound=None,
        )

    def extract_feedback_signals(self, task: BenchmarkTask) -> dict[str, float]:
        signals: dict[str, float] = {}
        last: dict[str, float] = {}
        for row in sorted(task.observation.readings, key=lambda r: r["observed_at"]):
            cam = row.get("camera")
            if cam not in self._public_sensors:
                continue
            for field in PUBLIC_FIELDS:
                val = row.get(field)
                if val is None:
                    continue
                key = f"{cam}/{field}"
                t = float(row["observed_at"])
                decay = exp(-(t - last[key]) / 15.0) if key in last else 0.0
                signals[key] = decay * signals.get(key, 0.0) + (1.0 - decay) * float(val)
                last[key] = t
        return signals

    def build_verification_rule(self, task: BenchmarkTask, action: str, eligible_world_ids) -> dict | None:
        if action not in self.actions[1:]:
            raise ValueError(f"Verification rule requires an intervention action, got {action}")
        valid_ids = {w.world_id for w in task.pool}
        eligible = set(eligible_world_ids)
        if not eligible <= valid_ids:
            raise ValueError("Eligible world IDs outside task pool")
        hints = self.verifiable_feature_hints(task)
        model = ObservationModel(tuple(hints))
        rect = solve_observable_rectangle(task.pool, eligible, tuple(hints), task.tau_cond, model)
        if not rect:
            return None
        covered = model.guaranteed_triggers(task.pool, rect)
        thresholds = {
            k: dict(lower=lo, upper=hi, sensor=hints[k][0], unit=hints[k][1])
            for k, (lo, hi) in rect.items()
        }
        return {
            "action": action,
            "require_all": True,
            "requires_fresh_field_verification": True,
            "thresholds": thresholds,
            "covered_world_ids": tuple(w.world_id for w in task.pool if w.world_id in covered),
            "coverage": len(covered) / len(task.pool),
            "pool_purity": 1.0,
        }


def observation_path(root: Path, cid: str, first_corner: str | None = None) -> Path:
    """Locate the sealed public observation file for an LKF Track B candidate."""
    root = Path(root)
    flat = root / "observations" / f"{cid}.json"
    if flat.is_file():
        return flat
    base = _history_id(cid)
    corners = [first_corner] if first_corner else ["c0", "w0"]
    for corner in corners:
        for rel in (
            Path("n") / cid / corner / "u0" / "observations.json",
            Path("n") / cid / corner / "observations.json",
            Path("n") / base / corner / "u0" / "observations.json",
            Path("n") / base / corner / "observations.json",
        ):
            cand = root / rel
            if cand.is_file():
                return cand
    # Fallback scan for arbitrary first corner folder name
    parent = root / "n" / cid
    if parent.is_dir():
        for match in sorted(parent.glob("*/u0/observations.json")):
            return match
    raise FileNotFoundError(f"Missing LKF public observations for {cid} under {root}")


def load_lkf_task_from_bank(
    bank_root: Path | str,
    history_id: str,
    *,
    adapter: LKFSceneAdapter | None = None,
    candidate_id: str | None = None,
    budget: int = 32,
) -> BenchmarkTask:
    """Load an LKF v3 BenchmarkTask from a sealed Track B probe archive."""
    root = Path(bank_root)
    adapter = adapter or LKFSceneAdapter()
    plan = read(root / "probe_plan.json")
    if (
        plan["scene"] != adapter.scene
        or plan["capacity"] != adapter.capacity
        or plan["protocol"] != adapter.protocol
    ):
        raise ValueError(f"LKF bank scene/capacity/protocol mismatch at {root}")

    base = history_id.removeprefix("lkf-")
    candidates = {c["id"]: c for c in plan["candidates"]}
    cid = candidate_id or (base if base in candidates else f"{base}_o0")
    if cid not in candidates:
        raise KeyError(f"Unknown LKF candidate {cid} in {root}")
    candidate = candidates[cid]

    first_corner = candidate["corner_states"][0]["id"]
    obs_file = observation_path(root, cid, first_corner=first_corner)
    obs_doc = read(obs_file)
    issue = float(adapter.scene["issue_s"])
    public_cams = {s["id"] for s in adapter.scene["observations"]["public_sensors"]}
    rows = obs_doc.get("observations") or []
    if (
        obs_doc.get("issue_time") != adapter.scene["issue_s"]
        or not rows
        or any(
            r.get("camera") not in public_cams
            or not (0 <= r["observed_at"] <= r["available_at"] <= issue)
            for r in rows
        )
    ):
        raise ValueError(f"Non-causal or leaked LKF observations in {obs_file}")

    packet = ObservationPacket(issue, tuple(rows), FEATURES, adapter.feature_bounds)
    points = [tuple(float(w["state"][k]) for k in FEATURES) for w in candidate["corner_states"]]
    if len(set(points)) != len(points):
        raise ValueError(f"Duplicate LKF corner feature vectors in {cid}")
    scales = [pstdev(col) or 1.0 for col in zip(*points)]
    origin = points[0]
    pool = tuple(
        WorldState(
            w["id"],
            dict(zip(FEATURES, pt)),
            pt,
            hypot(*((a - b) / s for a, b, s in zip(pt, origin, scales))),
        )
        for w, pt in zip(candidate["corner_states"], points)
    )
    return BenchmarkTask(
        scene_id=adapter.scene_id,
        history_id=history_id,
        actions=adapter.actions,
        hurdles=adapter.hurdles,
        epsilon_loss=0.0,
        tau_cond=float(plan["protocol"]["tau_cond"]),
        observation=packet,
        pool=pool,
        search_seeds=(int(candidate["seed"]),),
        certification_seeds=(),
        budget=budget,
        metadata={
            "track": "B",
            "scene_id": adapter.scene_id,
            "preset_id": plan["preset"]["id"],
            "demand": candidate["demand"],
        },
    )
