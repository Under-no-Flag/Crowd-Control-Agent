"""Itaewon v2 public input adapter and conservative fluid-queue approximation.

Macro margins are queue/flow screening proxies, not local grid evidence or
calibrated estimates of native safety. All times in the model are relative to
issue; no branch outcome or hidden reference state enters a prediction.
"""

from collections import deque
from collections.abc import Iterable
from itertools import combinations
from math import ceil, dist, exp, fsum
from pathlib import Path
from types import MappingProxyType

from .....provenance import digest, read, sha
from .....simulation.urban_gate1 import FPS, extra_od_rate, extra_od_window
from ..contracts import BenchmarkTask, BranchOutcome, ObservationPacket, WorldState, finite
from ..query_ledger import _history_id


FEATURES = (
    "north_blind_stock_people", "north_residual_dwell_s", "station_pulse_people",
    "station_share_to_north_west", "south_horizontal_rate_multiplier",
)
PUBLIC_FIELDS = ("occupancy_people", "forward_crossings_people", "reverse_crossings_people")
MINUTE_S = 60
PUBLISHED_MINUTES = 3
FEEDBACK_EMA_TAU_S = 15
MAIN, WEST, EAST = LINKS = ("main_slope", "western_bypass", "eastern_bypass")
V2 = "itaewon_2022_v2_cal"
V21 = "itaewon_2022_v2_1"
SCENE_SUFFIX = {V2: "v2", V21: "v2_1"}
CONTINUOUS_OD = {"Q3a": ("S_STATION", "N_WEST"), "Q4a": ("N_WEST", "S_STATION")}
# A public schedule contract, not a claim that a point forecast is guaranteed
# in live use. The sealed bank writer uses these exact pulses in every world.
NATIVE_STATION_PULSES = "urban_gate1_registered_station_pulses"
VERIFIABLE = {
    FEATURES[0]: ("north_blind_approach", "people at activation"),
    FEATURES[2]: ("station_upstream", "people per arriving pulse"),
}
# Explicit uncalibrated defaults for standalone/synthetic tasks. A bank task
# overrides every one of these values with its issue-time demand registration.
DEFAULT_DEMAND = {
    "horizon_s": 360, "station_phase_s": 35, "station_width_s": 18, "station_interval_s": 170,
    "south_rates_people_min": (55.0, 50.0), "north_rates_people_min": (17.0, 15.0),
    "north_release_west_share": .5,
}


def _prefix_inputs(task, published):
    """Causal prefix demand rates and OD mix; no latent roster or future state."""
    pre = task.metadata.get("macro_preissue", {})
    rates = {r: pre.get("route_rates_people_min", {}).get(r, 0.0)
             for r in ("Q1", "Q2", "Q3a", "Q3b", "Q5", "Q6")}
    phase = pre.get("station_pulse_phase_s", 0)
    period = pre.get("station_interval_s", 1)
    width = pre.get("station_pulse_width_s", 1)
    peak = pre.get("south_short_peak_interval_s")
    multiplier = pre.get("south_short_peak_multiplier", 1.0)
    if (any(not finite(x, nonnegative=True) for x in (*rates.values(), multiplier))
            or any(type(x) is not int for x in (phase, period, width))
            or phase < 0 or not 0 < width <= period
            or peak is not None and (len(peak) != 2 or not 0 <= peak[0] < peak[1])):
        raise ValueError("Invalid registered pre-issue demand")
    issue = task.observation.issue_s
    if (pre or published) and (issue < 0 or int(issue) != issue):
        raise ValueError("Itaewon macro prefix requires a nonnegative whole-second issue time")
    length = int(issue) if pre or published else 0
    prefix_west = rates["Q3a"] / (rates["Q3a"] + rates["Q3b"]) if rates["Q3a"] + rates["Q3b"] else .5
    return length, rates, phase, period, width, peak, multiplier, prefix_west


def _mixed_capacity(width_factor, forward, reverse, one_way, balanced):
    """Directional mix r = 2 min(q+, q-) / (q+ + q-); result people/min."""
    volume = forward + reverse
    r = 2 * max(0.0, min(forward, reverse)) / volume if volume > 0 else 0.0
    return width_factor * (one_way - (one_way - balanced) * r)


def _remove(queue, amount):
    """Serve all nonnegative components proportionally, retaining remainders."""
    total = sum(queue)
    scale = min(1.0, amount / total) if total else 0.0
    moved = [scale * x for x in queue]
    for i, x in enumerate(moved):
        queue[i] -= x
    return moved


def _station_outside_margin(pulse_frames, *, control_frames, birth_ceiling, people, duration_s):
    """Conserve due but not yet admitted station passengers, frame for frame.

    At tick t, Q[t] = Q[t-1] + due[t] - admitted[t]. Starting at zero, ignoring
    prefix passengers and other OD, and allowing the largest legal birth batch
    on every tick gives a lower envelope of the scored outside-domain queue.
    No assumption about packing, travel time or congestion inside the domain.
    """
    minimum_ticks = ceil(duration_s * FPS)
    backlog = length = run_peak = 0
    bound = None
    for frame in range(control_frames):
        backlog = max(0, backlog + pulse_frames.get(frame, 0) - birth_ceiling)
        if backlog < people:
            length = run_peak = 0
            continue
        length += 1
        run_peak = max(run_peak, backlog)
        if length >= minimum_ticks:
            # Same normalization and qualified-event guard as signed_facility_margins.
            bound = max(bound or 0., (run_peak - people) / people,
                        (length / FPS - duration_s) / duration_s, 1e-4)
    return bound


class _Persistent:
    """Relative-intensity proxy with a signed duration slack before qualification."""

    def __init__(self, duration, *, included=False):
        self.duration, self.included = duration, included
        self.length = 0
        self.longest = 0
        self.peak = -1.
        self.run_peak = self.qualified_peak = 0.

    def update(self, margin):
        self.peak = max(self.peak, margin)
        if margin > 0 or self.included and margin == 0:
            self.length += 1
            self.longest = max(self.longest, self.length)
            self.run_peak = max(self.run_peak, margin)
            if self.length >= self.duration:
                self.qualified_peak = max(self.qualified_peak, self.run_peak)
        else:
            self.length = 0
            self.run_peak = 0.

    def result(self):
        if self.longest >= self.duration:
            return max((self.longest - self.duration) / self.duration, self.qualified_peak, 1e-4)
        if self.longest:
            return min((self.longest - self.duration) / self.duration, -1e-4)
        return -.5 + .5 * min(self.peak, 0.)


class ItaewonSceneAdapter:
    feature_names = FEATURES

    def __init__(self, workspace=None, *, scene_id=V2, sealed_protocol=None):
        if isinstance(workspace, str) and workspace in SCENE_SUFFIX:
            scene_id, workspace = workspace, None
        suffix = SCENE_SUFFIX[scene_id]
        self.workspace = Path(workspace) if workspace is not None else Path(__file__).resolve().parents[6]
        configs = self.workspace / "config/experiments/scenes"
        scene_file = configs / f"itaewon_mode_b_{suffix}.json"
        capacity_file = configs / f"itaewon_gate3_capacity_{suffix}.json"
        scene, capacity = read(scene_file), read(capacity_file)
        # The bank embeds the parsed inputs; this identity is independent of
        # Git's LF/CRLF checkout settings. The native runner substitutes only
        # the compiled model path and its hash.
        self._scene_digest = _scene_digest(scene)
        self._capacity_digest = digest(capacity)
        if scene["id"] != scene_id or scene_id != capacity["scene_id"]:
            raise ValueError("Mismatched Itaewon scene and capacity profile")
        self.duration_thresholds = MappingProxyType({
            "density_people_m2": float(scene["zones"]["A"]["density_duration_s"]),
            "low_speed_m_s": float(scene["zones"]["A"]["low_speed_duration_s"]),
            "spillback_people": float(capacity["queue_storage"]["spillback_min_duration_s"]),
        })
        self.scene_id = scene["id"]
        protocol = read(configs.parent / f"protocols/paper_b_itaewon_dual_track_{suffix}.json")
        if sealed_protocol is not None:
            sealed, expected_digest = sealed_protocol
            if scene_id != V21 or sealed["id"] != protocol["id"]:
                raise ValueError("Mismatched sealed Itaewon protocol")
            # A replay uses the sealed population and normalization bounds,
            # not a later recipe with the same scene and different loads.
            protocol = {**sealed, "pool_size": protocol["pool_size"]}
            if digest(protocol) != expected_digest:
                raise ValueError("Changed sealed Itaewon protocol or nominal pool size")
        self.feature_bounds = MappingProxyType({k: tuple(protocol["feature_bounds"][k]) for k in FEATURES})
        self._protocol_digest = digest(protocol)
        self._default_pool_size = protocol["pool_size"]
        self.actions = tuple(a["id"] for a in scene["actions"])
        self.hurdles = MappingProxyType({a["id"]: a["activation_hurdle"] for a in scene["actions"]})
        self._mechanisms = {a["id"]: {m["kind"]: m for m in a["mechanisms"]} for a in scene["actions"]}
        self._sensors = frozenset(s["id"] for s in scene["observations"]["public_sensors"])
        if self.actions != ("u0", "u1a", "u1b", "u2", "u3", "u4"):
            raise ValueError("Unexpected Itaewon v2 menu")
        self._control_s = scene["control_assumptions"]["control_duration_s"]
        evaluation = scene["evaluation_window"]
        self._steps = evaluation["after_issue_s"]
        self._tail_weight = evaluation["terminal_unserved_weight_s"]
        self._speed = evaluation["conservative_walking_speed_m_s"]
        lengths = scene["topology"]["station_to_north_west_centerline_m"]
        self._delays = tuple(ceil(lengths[a] / self._speed) for a in LINKS)
        self._detour_s = tuple((lengths[a] - lengths[MAIN]) / self._speed for a in LINKS)
        geometry = read(self.workspace / scene["geometry"])
        self._geometry_digest = digest(geometry)
        geometry_links = {link["id"]: link for link in geometry["links"]}
        flow = capacity["rolling_flow"]
        self._widths = tuple(self._width_at(geometry_links[a], flow["sections"][a]["chainage_fraction"])
                             for a in LINKS)
        self._factors = tuple(w * flow["sections"][a]["slope_factor"] for w, a in zip(self._widths, LINKS))
        self._rolling_s = flow["window_s"]
        self._flow_limits = flow["one_way_people_min_m"], flow["balanced_people_min_m"]
        self._north_width = geometry_links["food_street_north_mouth"]["width"]
        self._south_width = geometry_links["station_buffer"]["width"]
        self._storage_density = capacity["queue_storage"]["people_m2"]
        layout = read(configs / "itaewon_gate2_layout.json")
        self._layout_digest = digest(layout)
        if layout["id"] != capacity["control_layout_id"]:
            raise ValueError("Mismatched frozen Itaewon buffer layout")
        # clear_point in urban_gate1_sdk places same-tick births at least
        # 0.70 m apart. Every .49 m square of the flat departure portal has
        # diagonal < .70 m; allow one birth per square (or all 64 candidates,
        # whichever is less). This is NOT a cap on live station-floor stock:
        # the SDK does not re-enforce spawn spacing after people start moving.
        spawn_x, spawn_y = zip(*layout["station_departure_portal"])
        self._station_birth_ceiling = min(64, ceil((max(spawn_x)-min(spawn_x)) / .49)
                                         * ceil((max(spawn_y)-min(spawn_y)) / .49))
        self._spillback_people = capacity["queue_storage"]["spillback_min_people"]
        lane = layout["new_floors"]["BORROWED_LANE"]
        lane_length = dist(lane[0], lane[1])
        self._borrowed_width = layout["borrowed_lane_width_m"]
        self._borrowed_delay = ceil(lane_length / self._speed)
        self._transfer_cutoff = max(self._borrowed_delay, layout["borrowed_transfer"]["minimum_remaining_s"])
        self._ordinary_delay = self._borrowed_delay  # shared approach length proxy
        # Table 5-2 v2 macro thresholds; the frozen calibration replay used
        # different episode minima and is not reinterpreted as final truth.
        self._south_area, self._station_area = 25.8684, 65.6208
        self._borrowed_area = lane_length * self._borrowed_width
        settings = scene.get("continuous_main_slope_od", {})
        self._north_approach_s = settings.get("north_approach_lag_s", 0)
        self._service_to_redline = settings.get("macro_service_to_rolling_redline", 1.0)
        self.context_bounds = MappingProxyType({
            k: tuple(v) for k, v in protocol.get("task_context_bounds", {}).items()})

    def task_context_features(self, task):
        self._check(task)
        if not self.context_bounds:
            return {}
        demand = task.metadata["macro_demand"]
        q1, q2 = demand["south_rates_people_min"]
        q5, q6 = demand["north_rates_people_min"]
        rates = {"Q1": q1, "Q2": q2, "Q5": q5, "Q6": q6, "Q3a": 0., "Q4a": 0.}
        for flow, _, _ in self._extra_schedule(task, demand):
            rates[flow["route"]] += extra_od_rate(flow)
        return rates

    def _extra_schedule(self, task, demand):
        issue = task.observation.issue_s
        horizon = demand["horizon_s"]
        flows = []
        for item in demand.get("extra_od_flows", ()):
            if (self.scene_id != V21
                    or CONTINUOUS_OD.get(item["route"]) != (item["origin"], item["destination"])
                    or item.get("activity") != "north_west_food_street"
                    or item.get("dwell_frames", 0) != 0):
                raise ValueError("Unsupported extra OD route in the Itaewon macro model")
            start, stop = extra_od_window(item, issue, issue + horizon)
            if not issue <= start < stop:
                raise ValueError("Macro extra OD must fall within the post-issue demand window")
            flows.append((item, int(start - issue), int(stop - issue)))
        return flows

    def benchmark_identity(self):
        return {"scene": self._scene_digest, "capacity": self._capacity_digest,
                "protocol": self._protocol_digest, "geometry": self._geometry_digest,
                "layout": self._layout_digest}

    @staticmethod
    def _width_at(link, fraction):
        stations = link.get("stations")
        if not stations:
            return link["width"]
        for (a, aw), (b, bw) in zip(stations, stations[1:]):
            if a <= fraction <= b:
                return aw + (bw - aw) * (fraction - a) / (b - a)
        raise ValueError("Section lies beyond registered width stations")

    def _check(self, task):
        if (task.scene_id != self.scene_id or task.actions != self.actions or task.hurdles != self.hurdles
                or task.observation.feature_names != self.feature_names):
            raise ValueError("Expected an Itaewon v2 benchmark task")

    def published_observations(self, task):
        """Same right-closed minute windows as the registered public operator.

        Raw counts are already filtered by available_at in ObservationPacket.
        Missing readings are not zero counts; all-missing channels stay absent.
        """
        buckets = {}
        start = task.observation.issue_s - MINUTE_S * PUBLISHED_MINUTES
        for row in task.observation.readings:
            camera, at = row.get("camera"), row["observed_at"]
            if camera not in self._sensors or not start < at <= task.observation.issue_s:
                continue
            minute = ceil((at - start) / MINUTE_S) - 1
            for field in PUBLIC_FIELDS:
                value = row.get(field)
                if value is None:
                    continue
                if value < 0:
                    raise ValueError("Negative public pedestrian count")
                buckets.setdefault((minute, camera, field), []).append(value)
        return {key: fsum(buckets[key]) / (len(buckets[key]) if key[2] == PUBLIC_FIELDS[0] else 1)
                for key in sorted(buckets)}

    def extract_feedback_signals(self, task):
        self._check(task)
        ema, previous = {}, {}
        for (minute, camera, field), value in self.published_observations(task).items():
            if field == PUBLIC_FIELDS[0]:
                key = f"{camera}/occupancy_people"
            else:
                key = f"{camera}/{field.split('_', 1)[0]}_people_s"
                value /= MINUTE_S
            decay = exp(-(minute - previous[key]) * MINUTE_S / FEEDBACK_EMA_TAU_S) if key in previous else 0
            ema[key] = decay * ema.get(key, 0.0) + (1 - decay) * value
            previous[key] = minute
        return ema

    def verifiable_feature_hints(self, task):
        self._check(task)
        return dict(VERIFIABLE)

    def build_verification_rule(self, task, action, eligible_world_ids: Iterable):
        """Return the largest pure, actionable threshold box found on the task pool.

        Numeric thresholds require fresh independent on-site measurements;
        coverage/purity are in-pool diagnostics, not external certification.
        """
        self._check(task)
        ids = frozenset(eligible_world_ids)
        if action not in self.actions[1:] or not ids <= {w.world_id for w in task.pool}:
            raise ValueError("Unknown intervention or eligible world")
        if len(ids) / len(task.pool) < task.tau_cond:
            return None
        eligible = [w for w in task.pool if w.world_id in ids]
        best, covered = None, ()

        def consider(bounds):
            nonlocal best, covered
            inside = tuple(w.world_id for w in task.pool if all(
                lo <= w.features[name] <= hi for name, (lo, hi) in bounds.items()))
            if len(inside) > len(covered) and ids.issuperset(inside):
                best, covered = bounds, inside

        # Prefer one sensor on equal coverage; shorten one-dimensional
        # intervals by splitting at any observed ineligible value.
        for name in VERIFIABLE:
            ordered = sorted(task.pool, key=lambda w: w.features[name])
            start = stop = None
            for w in ordered:
                if w.world_id in ids:
                    stop = w.features[name]
                    start = stop if start is None else start
                elif start is not None:
                    consider({name: (start, stop)})
                    start = stop = None
            if start is not None:
                consider({name: (start, stop)})
        for names in combinations(VERIFIABLE, 2):
            consider({name: (min(w.features[name] for w in eligible), max(w.features[name] for w in eligible))
                      for name in names})
        if best is None or len(covered) / len(task.pool) < task.tau_cond:
            return None
        return {
            "action": action, "require_all": True, "requires_fresh_field_verification": True,
            "thresholds": {k: {"lower": lo, "upper": hi, "unit": VERIFIABLE[k][1],
                               "sensor": VERIFIABLE[k][0]} for k, (lo, hi) in best.items()},
            "covered_world_ids": covered, "coverage": len(covered) / len(task.pool), "pool_purity": 1.0,
        }

    def predict_macro(self, task: BenchmarkTask, world: WorldState, action: str) -> BranchOutcome:
        self._check(task)
        if action not in self.actions or tuple(world.features) != FEATURES:
            raise ValueError("Unknown Itaewon action or incompatible world")
        if not any(w.world_id == world.world_id and w.features == world.features for w in task.pool):
            raise ValueError("World is not in the registered pool")
        stock, dwell, pulse, west, south_multiplier = world.feature_vector
        if min(stock, pulse, south_multiplier) < 0 or dwell <= 0 or not 0 <= west <= 1:
            raise ValueError("Itaewon features lie outside the physical domain")
        demand = {**DEFAULT_DEMAND, **task.metadata.get("macro_demand", {})}
        horizon, phase, width, interval = (demand[k] for k in (
            "horizon_s", "station_phase_s", "station_width_s", "station_interval_s"))
        north_west = demand["north_release_west_share"]
        if (any(type(x) is not int for x in (horizon, phase, width, interval))
                or not 0 < horizon <= self._steps or phase < 0 or not 0 < width <= interval
                or not finite(north_west) or not 0 <= north_west <= 1):
            raise ValueError("Invalid issue-time macro demand schedule")
        rates = [tuple(demand[k]) for k in ("south_rates_people_min", "north_rates_people_min")]
        if any(len(pair) != 2 or any(not finite(x, nonnegative=True) for x in pair) for pair in rates):
            raise ValueError("Expected two nonnegative public demand rates per lateral street")
        north_a, north_b = (x / 60 for x in rates[1])
        extra_schedule = [(item["route"], start, stop, extra_od_rate(item, world.features) / 60)
                          for item, start, stop in self._extra_schedule(task, demand)]
        mechanisms = self._mechanisms[action]
        one_way = mechanisms.get("one_way", {}).get("allowed")
        wave = mechanisms.get("wave_meter")
        borrowing = "lane_to_walkable_buffer" in mechanisms
        published = self.published_observations(task)
        prefix, pre_rates, pre_phase, pre_period, pre_width, peak, peak_multiplier, pre_west = (
            _prefix_inputs(task, published))
        stop = prefix + self._steps
        # Delays are full route travel kernels, not instantaneous diversion.
        # Each direction shares its link's capacity but retains its destination.
        pipe = [[[0.0, 0.0] for _ in LINKS] for _ in range(stop + max(self._delays))]
        north_approach = [0.0] * (stop + self._north_approach_s) if extra_schedule else None
        # West-destination subset of main-slope upflow, not additional mass.
        main_west_pipe = [0.0] * len(pipe) if extra_schedule else None
        main_west_wait = main_west_north = 0.0
        extra_people = {"Q3a": 0.0, "Q4a": 0.0}
        link_up_delay = tuple(delay - self._ordinary_delay for delay in self._delays)
        transfers = [[0.0, 0.0] for _ in range(stop + max(self._ordinary_delay, self._borrowed_delay))]
        borrowed_pipe = [0.0] * len(transfers)
        approach_queue = [0.0, 0.0]  # retain prefix/post-issue west/east OD through the station pipeline
        borrowed_in_transit = 0.0
        link_q = [[0.0, 0.0] for _ in LINKS]  # up, down
        rolling = [deque() for _ in LINKS]
        count_up, count_down, flow_margin = [0.0]*3, [0.0]*3, [-1.0]*3
        # These queue proxies retain their own screening rules, not the frozen
        # native density/low-speed/spillback verdict rules.
        spill_s, north_risk = _Persistent(5, included=True), _Persistent(10)
        station_margin = -1.
        station_q, station_outside = [0.0, 0.0], [0.0, 0.0]
        south_wait = [0.0, 0.0]  # west/east station-bound north trips
        north_q = [0.0]*7  # lateral x2, resident departures west/east, arrivals from each of 3 links
        south_q = [0.0]*5  # lateral x2, arrivals from each link
        admitted = completed = 0.0
        diverted = metered = borrowed = 0.0
        peak_south = peak_station = peak_north = peak_outside = 0.0
        wait_cost = congestion_cost = detour_cost = dwell_released = 0.0
        in_transit = max_residual = 0.0
        station_storage = self._station_area * self._storage_density
        south_storage = self._south_area * self._storage_density
        pulse_end = phase + ((horizon - 1 - phase) // interval) * interval + width if phase < horizon else 0
        for tick in range(stop):
            t = tick - prefix
            warm = t < 0
            prefix_minute = PUBLISHED_MINUTES + t // MINUTE_S
            if t == 0:
                # A minute mean is a proxy, not the instantaneous queue truth.
                # Reconcile only excess relative to existing modeled visible
                # stock; never count the same people in both queue and pipe.
                initial_waiting = (sum(south_q) + sum(north_q) + sum(south_wait)
                                   + sum(approach_queue) + sum(station_q) + sum(station_outside)
                                   + sum(sum(q) for q in link_q))
                initial_link_people = sum(u + d for frame in pipe[tick:] for u, d in frame)
                initial_transfer_people = sum(map(sum, transfers[tick:]))
                initial_in_transit = initial_link_people + initial_transfer_people
                max_residual = max(abs(in_transit - initial_in_transit),
                                   abs(admitted - completed - initial_in_transit - initial_waiting))
                visible = (sum(south_q) + sum(approach_queue) + initial_transfer_people
                           + sum(south_wait) + sum(q[0] for q in link_q))
                occupied = published.get((PUBLISHED_MINUTES - 1, "south_street", PUBLIC_FIELDS[0]))
                if occupied is not None:
                    gap = max(0.0, occupied - visible)
                    south_q[0] += gap
                    initial_waiting += gap
                # Exclude departed prefix pedestrians and count the world's
                # issue-time blind stock separately from this visible replay.
                admitted, completed = stock + initial_waiting + initial_in_transit, 0.0
            controlled = 0 <= t < self._control_s
            block_up = controlled and one_way == "north_to_south"
            block_down = controlled and one_way == "south_to_north"
            if warm:
                peak_factor = peak_multiplier if peak and peak[0] <= tick < peak[1] else 1.0
                lateral = tuple(pre_rates[r] * (peak_factor if i < 2 else 1) / 60
                                for i, r in enumerate(("Q1", "Q2", "Q5", "Q6"))) if tick else (0.,) * 4
                arrival = ((pre_rates["Q3a"] + pre_rates["Q3b"]) * pre_period / (60 * pre_width)
                           if tick > 0 and (tick - pre_phase) % pre_period < pre_width else 0.0)
                arrival_west = pre_west
            else:
                lateral = (rates[0][0] * south_multiplier / 60, rates[0][1] * south_multiplier / 60,
                           north_a, north_b) if t < horizon else (0.,) * 4
                arrival = (pulse / width if phase <= t < pulse_end and (t - phase) % interval < width else 0.0)
                arrival_west = west
            south_q[0] += lateral[0]
            south_q[1] += lateral[1]
            north_q[0] += lateral[2]
            north_q[1] += lateral[3]
            admitted += sum(lateral)
            admitted += arrival
            station_outside[0] += arrival * arrival_west
            station_outside[1] += arrival * (1 - arrival_west)
            if extra_schedule and not warm:
                for route, first, last, rate in extra_schedule:
                    if first <= t < last:
                        admitted += rate
                        extra_people[route] += rate
                        if route == "Q3a":
                            station_outside[0] += rate
                        else:
                            north_approach[tick+self._north_approach_s] += rate
                            in_transit += rate
                north_q[2] += north_approach[tick]
                in_transit -= north_approach[tick]
            for i, n in enumerate(_remove(station_outside, max(0.0, station_storage - sum(station_q)))):
                station_q[i] += n
            if not warm:
                outside = sum(station_outside)
                # When there is no backlog outside the domain, measure the
                # remaining share of frontage storage rather than returning 0.
                station = (outside / station_storage if outside > 0 else
                           min(0., sum(station_q) / station_storage - 1.))
                station_margin = max(station_margin, station)
            station_cap = self._south_width * self._flow_limits[0] / 60
            south_cap = float("inf")
            if controlled and wave:
                cap = wave["open_capacity_people_s"] if t % wave["cycle_s"] < wave["open_s"] else 0.0
                if wave["target"] == "station_exit_1_release":
                    metered += max(0.0, min(sum(station_q), station_cap) - cap)
                    station_cap = min(station_cap, cap)
                else:
                    south_cap = cap
            for i, n in enumerate(_remove(station_q, station_cap)):
                approach_queue[i] += n
            borrowed_in_transit -= borrowed_pipe[tick]
            for i, n in enumerate(transfers[tick]):
                in_transit -= n
                south_wait[i] += n
            if south_cap != float("inf"):
                metered += max(0.0, sum(south_wait) - south_cap)
            up_w, up_e = _remove(south_wait, south_cap)
            if block_up:
                link_q[1][0] += up_w
                link_q[2][0] += up_e
                diverted += up_w + up_e
            else:
                link_q[0][0] += up_w + up_e
                if main_west_pipe is not None:
                    main_west_wait += up_w

            # Release around the registered residual dwell (same 0.55–1.45
            # envelope as the native roster). Voluntary dwell is not waiting.
            released = 0.0 if warm else stock * min(1.0, max(0.0, (t + 1 - .55*dwell) / (.90*dwell)))
            increment = released - dwell_released
            dwell_released = released
            north_q[2] += increment * north_west
            north_q[3] += increment * (1 - north_west)
            for i, (up, down) in enumerate(pipe[tick]):
                north_q[i+4] += up
                south_q[i+2] += down
                in_transit -= up + down
                if warm and i == 0:
                    # Reverse crossings are observed at the *south* mouth:
                    # those pedestrians are reaching the receiving corridor,
                    # not entering the main slope at the north end now.
                    observed = published.get((prefix_minute, "south_slope_mouth", PUBLIC_FIELDS[2]), 0.) / MINUTE_S
                    extra = max(0., observed - down)
                    south_q[i+2] += extra
                    admitted += extra
            # Main-slope arrivals retain the registered west/east OD mix at
            # the T-junction; the two bypasses approach from opposite arms.
            mix = pre_west if warm else west
            if main_west_pipe is None:  # retain the frozen v2 arithmetic
                north_cap = _mixed_capacity(self._north_width, north_q[0]+north_q[2]+mix*north_q[4]+north_q[5],
                                            north_q[1]+north_q[3]+(1-mix)*north_q[4]+north_q[6],
                                            *self._flow_limits) / 60
            else:
                main_west_north += main_west_pipe[tick]
                north_cap = _mixed_capacity(self._north_width, north_q[0]+north_q[2]+main_west_north+north_q[5],
                                            north_q[1]+north_q[3]+max(0., north_q[4]-main_west_north)+north_q[6],
                                            *self._flow_limits) / 60
                north_main_before = north_q[4]
            lat_a, lat_b, down_w, down_e, *north_done = _remove(north_q, north_cap)
            if main_west_pipe is not None:
                main_west_north = (main_west_north * north_q[4] / north_main_before if north_main_before else 0.)
            completed += lat_a + lat_b + sum(north_done)
            if block_down:
                link_q[1][1] += down_w
                link_q[2][1] += down_e
                diverted += down_w + down_e
            else:
                link_q[0][1] += down_w + down_e
            for i in range(3):
                queue = link_q[i]
                up_before = queue[0]
                service = _mixed_capacity(self._factors[i], *queue, *self._flow_limits) / 60
                # The v2.1 screening red line is not a hard physical service ceiling.
                # Use separate service headroom to let sustained flows cross it.
                if extra_schedule and not warm:
                    service *= self._service_to_redline
                moved = _remove(queue, service)
                if warm and i == 0:
                    # Prefer the observed directional crossing rate when it
                    # exceeds modeled admission. Draw from modeled queues first;
                    # any residual is observation-inferred prefix inflow.
                    observed = published.get((prefix_minute, "south_slope_mouth", PUBLIC_FIELDS[1]), 0.) / MINUTE_S
                    extra = max(0., observed - moved[0])
                    from_queue = min(extra, queue[0])
                    queue[0] -= from_queue
                    admitted += extra - from_queue
                    moved[0] += extra
                up, down = moved
                if i == 0 and main_west_pipe is not None:
                    served = min(up, up_before)
                    served_west = main_west_wait * served / up_before if up_before else 0.
                    main_west_wait -= served_west
                    main_west_pipe[tick+link_up_delay[i]] += served_west + (up - served) * pre_west
                pipe[tick+link_up_delay[i]][i][0] += up
                pipe[tick+self._delays[i]][i][1] += down
                in_transit += up + down
                ring = rolling[i]
                ring.append((up, down))
                count_up[i] += up
                count_down[i] += down
                if len(ring) > self._rolling_s:
                    old_up, old_down = ring.popleft()
                    count_up[i] -= old_up
                    count_down[i] -= old_down
                if not warm and len(ring) == self._rolling_s:
                    limit = _mixed_capacity(self._factors[i], count_up[i], count_down[i], *self._flow_limits)
                    volume = (count_up[i] + count_down[i]) * 60 / self._rolling_s
                    excess = volume / limit - 1
                    flow_margin[i] = max(flow_margin[i], 0.0 if abs(excess) < 1e-12 else excess)
            if borrowing and controlled and self._control_s - t >= self._transfer_cutoff:
                lane_cap = self._borrowed_width * self._flow_limits[0] / 60
                moved = _remove(approach_queue, lane_cap)
                in_lane = sum(moved)
                for i, n in enumerate(moved):
                    transfers[tick+self._borrowed_delay][i] += n
                borrowed_pipe[tick+self._borrowed_delay] = in_lane
                borrowed_in_transit += in_lane
                in_transit += in_lane
            south_cap = _mixed_capacity(self._south_width, south_q[0] + sum(approach_queue),
                                        sum(south_q[1:]), *self._flow_limits) / 60
            # Station traffic and lateral/return flows compete on the
            # regular corridor; the temporarily borrowed lane is separate.
            south_q.extend(approach_queue)
            south_done = _remove(south_q, south_cap)
            approach_queue, south_q = south_q[-2:], south_q[:-2]
            for i, n in enumerate(south_done[-2:]):
                transfers[tick+self._ordinary_delay][i] += n
                in_transit += n
            south_done = south_done[:-2]
            completed += sum(south_done)
            if warm:
                continue
            detour_cost += sum((north_done[i] + south_done[i+2])*self._detour_s[i] for i in (1, 2))

            south = sum(approach_queue) + sum(south_wait) + sum(q[0] for q in link_q)
            north = sum(north_q) + sum(q[1] for q in link_q)
            extra_storage = self._borrowed_area * self._storage_density if borrowing and controlled else 0.0
            if extra_storage:
                borrowed += max(0.0, borrowed_in_transit)
            extra_storage = max(0.0, extra_storage - borrowed_in_transit) if extra_storage else 0.0
            outside_south = max(0.0, south - south_storage - extra_storage)
            spill_s.update(outside_south / 3 - 1)
            # Conservative junction queue-density proxy over one throat-width square;
            # it cannot certify the native 1 m grid or the local speed criterion.
            north_risk.update(north / (4 * self._north_width**2) - 1)
            peak_south = max(peak_south, outside_south)
            peak_station = max(peak_station, sum(station_q))
            peak_north = max(peak_north, north)
            peak_outside = max(peak_outside, sum(station_outside))
            buf_wait = south + sum(station_q) + sum(station_outside)
            cong_wait = north + sum(south_q)
            wait_cost += buf_wait
            congestion_cost += cong_wait
            residual = admitted - completed - buf_wait - cong_wait - in_transit - (stock - dwell_released)
            max_residual = max(max_residual, abs(residual))

        travelling = sum(u + d for frame in pipe[stop:] for u, d in frame) + sum(map(sum, transfers[stop:]))
        if north_approach is not None:
            travelling += sum(north_approach[stop:])
        waiting = (sum(south_q) + sum(north_q) + sum(south_wait) + sum(station_q) + sum(station_outside)
                   + sum(sum(q) for q in link_q) + sum(approach_queue))
        unserved = waiting + travelling
        still_dwelling = stock - dwell_released
        residual = admitted - completed - unserved - still_dwelling
        max_residual = max(max_residual, abs(residual), abs(in_transit - travelling))
        if max_residual > 1e-7 * max(1.0, admitted):
            raise ArithmeticError(f"Itaewon macro mass balance failed: {max_residual}")
        margins = dict(zip(LINKS, flow_margin))
        margins.update(north_t_junction=north_risk.result(), south_spillback=spill_s.result(),
                       station_outside_domain=station_margin)
        terminal_cost = self._tail_weight * unserved
        summary = {
            "kind": "macro_mass_and_cost_audit", "demand_people": admitted, "completed_people": completed,
            "initial_waiting_people": initial_waiting, "initial_in_transit_people": initial_in_transit,
            "initial_link_people": initial_link_people, "initial_transfer_people": initial_transfer_people,
            "unserved_people": unserved, "waiting_people": waiting, "in_transit_people": travelling,
            "voluntary_dwell_people": still_dwelling, "mass_residual_people": residual,
            "max_abs_mass_residual_people": max_residual,
            "wait_person_s": wait_cost, "congestion_person_s": congestion_cost,
            "detour_person_s": detour_cost, "terminal_person_s": terminal_cost,
            "diverted_people": diverted, "peak_south_spillback_people": peak_south,
            "peak_station_queue_people": peak_station, "peak_station_outside_people": peak_outside,
            "peak_north_queue_people": peak_north, "borrowed_buffer_person_s": borrowed,
            "station_meter_target": wave["target"] if wave else None,
        }
        if north_approach is not None:
            summary.update(extra_od_people=extra_people, north_approach_in_transit_people=sum(north_approach[stop:]))
        effect = action != "u0" and (not one_way or diverted > 0) and (not wave or metered > 0)
        effect = effect and (not borrowing or borrowed > 0)
        return BranchOutcome(
            max(margins.values()), wait_cost + congestion_cost + detour_cost + terminal_cost,
            effect, margins, (summary,),
            conservation_margin_lower_bound=self._conservation_bound(task, wave, pulse, horizon, phase, width,
                                                                    interval))

    def _conservation_bound(self, task, wave, pulse, horizon, phase, width, interval):
        if (not wave or wave["target"] != "station_exit_1_release"
                or task.metadata.get("station_arrival_contract") != NATIVE_STATION_PULSES):
            return None
        # Discharge quota + a hard bound on all in-domain upstream storage
        # could tighten this inequality. The polygon's operating density is
        # not such a bound, and a queue elsewhere inside the source floor may
        # not be counted as native spillback. Do not substitute either proxy.
        # South-mouth/bypass routing is also not a mandatory cut for public OD.
        issue = int(task.observation.issue_s)
        if issue != task.observation.issue_s:
            return None
        frames = self._control_s * FPS
        schedule = {}
        count = round(pulse)
        for start in range(issue + phase, issue + min(horizon, self._control_s), interval):
            for i in range(count):
                # Match the native roster/frame ledger: requests scheduled
                # in frame f are accounted in the end-of-step sample f+1.
                frame = int((start + width * (i+.5) / count) * FPS) - issue * FPS
                if frame >= frames:
                    break
                schedule[frame] = schedule.get(frame, 0) + 1
        if max(schedule.values(), default=0) <= self._station_birth_ceiling:
            return None
        return _station_outside_margin(schedule, control_frames=frames,
                                       birth_ceiling=self._station_birth_ceiling, people=self._spillback_people,
                                       duration_s=self.duration_thresholds["spillback_people"])


def _scene_digest(scene):
    return digest({k: v for k, v in scene.items() if k not in ("model", "model_sha256")})


def issue_time_demands(history, *, allow_extra=False):
    """One public demand projection for native bank tasks and macro planning."""
    demand = history["demand"]
    pre, forecast = demand["preissue"], demand["future_forecast"]
    resident = pre["route_rates_people_min"]
    resident_rate = resident["Q4a"] + resident["Q4b"]
    public = {
        "horizon_s": forecast["horizon_s"], "station_phase_s": pre["station_pulse_phase_s"],
        "station_width_s": pre["station_pulse_width_s"], "station_interval_s": forecast["station_interarrival_s"],
        "south_rates_people_min": [forecast["south_lateral_people_min"][r]["point"] for r in ("Q1", "Q2")],
        "north_rates_people_min": [resident[r] for r in ("Q5", "Q6")],
        "north_release_west_share": resident["Q4a"] / resident_rate if resident_rate else .5,
    }
    if forecast.get("extra_od_flows"):
        if not allow_extra:
            raise ValueError("Extra OD routes require a matching macro demand adapter")
        public["extra_od_flows"] = forecast["extra_od_flows"]
    prefix = {k: pre[k] for k in ("route_rates_people_min", "station_pulse_phase_s",
                                 "station_pulse_width_s", "station_interval_s",
                                 "south_short_peak_interval_s", "south_short_peak_multiplier") if k in pre}
    return public, prefix


def load_itaewon_task_from_bank(bank_dir, history_id, *, adapter=None, budget=None, epsilon_loss=None):
    """Read the public side of a sealed native bank, never its outcome rows.

    Use ArchiveTableBackend.from_bank(bank_dir) separately for *offline*
    certification evidence. Track A enrollment is the only native pool format
    currently emitted by the dual-track writer; external Track B is separate.
    """
    history_id = _history_id(history_id)
    root = Path(bank_dir)
    reg_path = root / "registration.json"
    reg = read(reg_path)
    adapter = adapter if adapter is not None else ItaewonSceneAdapter(scene_id=reg["scene"]["id"])
    bank_scene = reg["scene"]
    if bank_scene.get("simulation_threads") == 1:
        bank_scene = {**bank_scene, "simulation_threads": 8}
    if (reg["schema"] != 2 or _scene_digest(bank_scene) != adapter._scene_digest
            or digest(reg["capacity"]) != adapter._capacity_digest):
        raise ValueError("Bank registration does not match the frozen Itaewon v2 adapter")
    rows = {r["id"]: r for r in reg["track_a"]}
    row = rows[history_id]
    path = root / "pools" / f"{history_id}.json"
    if (root / "release.json").is_file():
        release = read(root / "release.json")
        if (release["registration_sha256"] != sha(reg_path)
                or release["score_sha256"].get(path.relative_to(root).as_posix()) != sha(path)):
            raise ValueError("Changed or unlisted native bank registration/pool")
    box = read(path)
    data, spec = box["data"], row["pool_spec"]
    if box["sha256"] != digest(data) or data["spec_sha256"] != digest(spec):
        raise ValueError("Changed or misbound native pool")
    packet = spec["packet"]
    if packet is None:
        prefix = root / "prefixes" / history_id
        proof = data["prefix_receipt"]
        if (proof["launch"] != sha(prefix / "gate1_launch.json")
                or proof["products"] != sha(prefix / "gate1_files.json")):
            raise ValueError("Changed native public prefix provenance")
        packet = read(prefix / "observations.json")
    elif data["prefix_receipt"] is not None:
        raise ValueError("Unexpected native prefix receipt for a registered packet")
    protocol = reg["protocol"]
    if adapter.scene_id == V21 and digest({**protocol, "pool_size": adapter._default_pool_size}) != adapter._protocol_digest:
        raise ValueError("Bank protocol does not match the registered Itaewon v2.1 public contract")
    if {k: tuple(v) for k, v in protocol["feature_bounds"].items()} != adapter.feature_bounds:
        raise ValueError("Bank physical feature bounds do not match the Itaewon adapter")
    issue, cadence = protocol["issue_s"], protocol["sample_period_s"]
    if packet["issue_time"] != issue or data["packet_sha256"] != digest(packet):
        raise ValueError("Changed or misbound public packet")
    # Only whitelisted camera fields may reach online code. Missing and late
    # readings stay missing. The pool writer's noise seed is not exposed.
    readings = [{k: r[k] for k in ("camera", "observed_at", "available_at", *PUBLIC_FIELDS) if k in r}
                for r in packet["observations"] if r["camera"] in adapter._sensors]
    if spec["noise"]:
        from .....evaluation.urban_prefix_calibration import public_samples

        readings = public_samples({"issue_time": issue, "observations": readings}, issue,
                                  noise=spec["noise"], seed=spec["noise_seed"])
    observation = ObservationPacket(issue, readings, FEATURES, spec["operator"]["feature_bounds"])
    pool_rows = data["pool"]["worlds"]
    if len(pool_rows) != spec["size"] or len(pool_rows) != protocol["pool_size"]:
        raise ValueError("Incomplete native compatible pool")
    pool = tuple(WorldState(i, {k: w["state"][k] for k in FEATURES},
                            tuple(w["state"][k] for k in FEATURES), w["distance"], w.get("support"))
                 for i, w in enumerate(pool_rows))
    streams = row["streams"]
    if set(streams["final_evaluation"]) & set(streams["search"] + streams["label_certification"]):
        raise ValueError("Overlapping final-evaluation and online/label streams")
    public_demand, prefix_demand = issue_time_demands(row["history"], allow_extra=adapter.scene_id == V21)
    main = protocol["special"]["main_comparison"]
    return BenchmarkTask(adapter.scene_id, history_id, adapter.actions, adapter.hurdles,
                         main.get("epsilon_loss", 0) if epsilon_loss is None else epsilon_loss,
                         protocol["tau_cond"], observation, pool, streams["search"], streams["label_certification"],
                         main["online_budget"] if budget is None else budget,
                         {"track": "A", "split": row["split"], "sample_period_s": cadence,
                          "macro_demand": public_demand, "macro_preissue": prefix_demand,
                          "station_arrival_contract": NATIVE_STATION_PULSES})
