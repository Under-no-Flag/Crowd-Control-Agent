"""Causal Qinhuai screening from public route schedules and directed paths."""

from math import exp, floor, hypot
from pathlib import Path
from statistics import pstdev

from .....provenance import read, sha
from .....simulation.fuzimiao import BRIDGES, RiverNetwork
from .....simulation.lkf_scene import blocked_directions
from ..contracts import BenchmarkTask, BranchOutcome, ObservationPacket, WorldState
from ..interfaces import ObservationModel, solve_observable_rectangle
from ..query_ledger import _history_id

FEATURES = ("crossing_people_min", "south_share")
TRACK_A = "fuzimiao_qinhuai_track_a_v1"
FEATURE_BOUNDS = {"crossing_people_min": (20., 220.), "south_share": (.15, .85)}
PUBLIC_FIELDS = ("occupancy_people", "forward_crossings_people", "reverse_crossings_people")
WEST_SLACK = 35  # Allow for admissions onto the west approach before exterior spillback.
_DECK_NAMES = {edge: bridge for bridge, edge in BRIDGES.items()}


def _leg_timing(network, edges, speed, elapsed, crossings):
    for edge in edges:
        elapsed += network.length[edge] / speed
        if edge in _DECK_NAMES:
            crossings.append((_DECK_NAMES[edge], elapsed))
    return elapsed


def _peak(streams, window):
    # A moving integral of constant-rate pulses is piecewise linear. A maximum
    # starts at a pulse start or ends at a pulse end.
    starts = [t for lo, hi, _ in streams for t in (lo, hi - window)]
    return max((sum(rate * max(0, min(t + window, hi) - max(t, lo)) / 60
                    for lo, hi, rate in streams) for t in starts), default=0.)


class FuzimiaoSceneAdapter:
    scene_id = "fuzimiao_qinhuai_b3"
    feature_names = FEATURES
    feature_bounds = FEATURE_BOUNDS

    def __init__(self, workspace=None, *, root=None, scene_id="fuzimiao_qinhuai_b3"):
        if scene_id not in (self.scene_id, TRACK_A):
            raise ValueError(f"Unknown Qinhuai scene: {scene_id}")
        self.scene_id = scene_id
        self.workspace = Path(workspace or root or Path(__file__).resolve().parents[6])
        config = self.workspace / "config/experiments/fuzimiao"
        suffix = "track_a_v1" if scene_id == TRACK_A else "b3"
        self.scene = read(config / f"scene_{suffix}.json")
        self.capacity = read(config / "cap_b3.json")
        self.protocol = read(config / f"protocol_{suffix}.json")
        self.duration_thresholds = {
            "density_people_m2": self.capacity["density_duration_s"],
            "low_speed_m_s": self.capacity["low_speed_duration_s"],
        }
        if scene_id == TRACK_A:
            from .....experiments.track_a.fuzimiao import (
                FEATURES as TRACK_A_FEATURES, RESIDENT_DESTINATIONS, RESIDENT_NODE,
            )
            self.feature_names = TRACK_A_FEATURES
            self.feature_bounds = {k: tuple(self.protocol["feature_bounds"][k]) for k in self.feature_names}
            u5 = next(a for a in self.scene["actions"] if a["id"] == "u5")
            meter = next(m for m in u5["mechanisms"] if m["kind"] == "wave_meter")
            self._west_rate = meter["open_capacity_people_s"] * meter["open_s"] / meter["cycle_s"] * 60
            self._resident_paths = {}
        geometry = self.workspace / self.scene["geometry"]
        if sha(geometry) != self.scene["geometry_sha256"]:
            raise ValueError("Changed Track A geometry" if scene_id == TRACK_A else "Changed B3 geometry")
        network = RiverNetwork(read(geometry))
        audit = network.audit(self.scene)
        self.hurdles = {a["id"]: a["activation_hurdle"] for a in self.scene["actions"]}
        self.actions = tuple(self.hurdles)
        self._paths = {}
        for action in self.scene["actions"]:
            arm = action["id"]
            rules = tuple(sorted(blocked_directions(action).items()))
            paths = []
            for r in self.scene["routes"]:
                info = audit[r["id"]]
                length = info.get("directed_m", {}).get(arm, info["open_m"])
                nodes = [n for n in (r["origin"], r["activity"], r["destination"]) if n]
                elapsed, crossings = 0., []
                for start, end in zip(nodes, nodes[1:]):
                    # Same-bank trips and the pre-issue photo use the open itinerary.
                    edges = network.path(start, end, rules if r["bridge"] else ())[1]
                    elapsed = _leg_timing(network, edges, self.scene["walk_m_s"], elapsed, crossings)
                    if end == r["activity"]:
                        elapsed += r["dwell_s"]
                paths.append((r, length / self.scene["walk_m_s"], crossings))
            self._paths[arm] = paths
            if scene_id == TRACK_A:
                self._resident_paths[arm] = []
                for destination, share in RESIDENT_DESTINATIONS:
                    _, edges, _ = network.path(RESIDENT_NODE, destination, rules)
                    crossings = []
                    elapsed = _leg_timing(network, edges, self.scene["walk_m_s"], 0., crossings)
                    self._resident_paths[arm].append((share, elapsed, crossings))

    def predict_macro(self, task: BenchmarkTask, world: WorldState, action: str) -> BranchOutcome:
        track_a = self.scene_id == TRACK_A
        if track_a:
            stock, dwell, q, share, multiplier = world.feature_vector
        else:
            q, share = world.feature_vector
        rates = {"south": q * share, "north": q * (1 - share)}
        streams = {k: [] for k in BRIDGES}
        duration = self.scene["control_duration_s"]
        arrivals = person_s = west = guaranteed = 0
        if track_a:
            # Times are relative to issue. As in native scoring, dwell delays
            # bridge arrivals but is excluded from trip cost.
            arrivals += stock
            for fraction, travel, crossings in self._resident_paths[action]:
                count = stock * fraction
                person_s += count * travel
                for bridge, lag in crossings:
                    streams[bridge].append((.7*dwell+lag, 1.3*dwell+lag, 60*count/(.6*dwell)))
        for r, travel, crossings in self._paths[action]:
            rate = rates.get(r["rate"], r["rate"])
            if track_a and r["rate"] not in rates:
                rate *= multiplier
            start, stop = r["start_s"], r["stop_s"]
            count = rate * (stop - start) / 60
            arrivals += count
            person_s += count * travel
            if track_a and action == "u5" and r["origin"] == "west_outer":
                # Fluid FIFO at the cycle-average rate. Stretch the departure
                # pulse until the queue drains, conserving all arrivals.
                if rate > self._west_rate:
                    west += (rate - self._west_rate) * (stop - start) / 60
                    rate = self._west_rate
                    finish = start + 60*count/rate
                    person_s += .5*count*(finish-stop)
                    stop = finish
            elif action == "u5" and r["origin"] == "west_outer" and 0 <= start < stop <= duration:
                # B3 has one post-issue west pulse wholly inside the closure.
                # A randomized regular clock supplies at least floor(count).
                west += count
                guaranteed += floor(count)
                person_s += count * (duration - (start + stop) / 2)
                # After release, discharge at the incoming rate on the open route.
                start, stop = duration, duration + stop - start
            for bridge, lag in crossings:
                streams[bridge].append((start + lag, stop + lag, rate))
        window = self.capacity["flow_window_s"]
        margins = {}
        for bridge, limit in self.capacity["rolling_people"].items():
            peak = _peak(streams[bridge], window)
            margins[bridge + "::rolling_flow"] = (peak - limit) / limit
            person_s += window * max(0., peak - limit)
        slots = self.capacity["outside_pending_people"]
        pending = max(0., west - WEST_SLACK)
        margins["boundary::outside_pending_people"] = (pending - slots) / slots
        person_s += window * max(0., pending - slots)
        bound = (guaranteed - WEST_SLACK - slots) / slots if guaranteed > WEST_SLACK + slots else None
        return BranchOutcome(max(margins.values()), person_s / arrivals, action != "u0", margins,
                             conservation_margin_lower_bound=bound)

    def extract_feedback_signals(self, task):
        signals, last = {}, {}
        for row in sorted(task.observation.readings, key=lambda r: r["observed_at"]):
            for field in PUBLIC_FIELDS:
                if row.get(field) is None:
                    continue
                key = f"{row['camera']}/{field}"
                t = row["observed_at"]
                decay = exp(-(t - last[key]) / 15) if key in last else 0.
                signals[key] = decay * signals.get(key, 0.) + (1 - decay) * row[field]
                last[key] = t
        return signals

    def verifiable_feature_hints(self, task):
        if self.scene_id == TRACK_A:
            stock, flow = self.protocol["special"]["condition_verification"]["sensors"]
            return {"square_blind_stock_people": (stock, "people"),
                    "crossing_people_min": (flow, "people/min")}
        return {"crossing_people_min": "Count both approaches over one minute",
                "south_share": "Divide southbound arrivals by both approach counts"}

    def build_verification_rule(self, task, action, eligible_world_ids):
        ids = set(eligible_world_ids)
        eligible = [w for w in task.pool if w.world_id in ids]
        if action not in self.actions[1:] or len(eligible) != len(ids):
            raise ValueError("Invalid action or verification subset")
        if len(ids) < task.tau_cond * len(task.pool):
            return None
        hints = self.verifiable_feature_hints(task)
        if self.scene_id == TRACK_A:
            obs = ObservationModel(tuple(hints))
            rect = solve_observable_rectangle(task.pool, ids, tuple(hints), task.tau_cond, obs)
            if not rect:
                return None
            covered = obs.guaranteed_triggers(task.pool, rect)
            thresholds = {k: dict(lower=lo, upper=hi, sensor=hints[k][0], unit=hints[k][1])
                          for k, (lo, hi) in rect.items()}
            return dict(action=action, require_all=True, requires_fresh_field_verification=True,
                        thresholds=thresholds, covered_world_ids=tuple(w.world_id for w in eligible
                                                                     if w.world_id in covered),
                        coverage=len(covered)/len(task.pool), pool_purity=1.)
        thresholds = {}
        for name, unit in zip(FEATURES, ("people/min", "fraction")):
            values = [w.features[name] for w in eligible]
            thresholds[name] = dict(lower=min(values), upper=max(values), unit=unit, sensor=hints[name])
        if any(w.world_id not in ids and all(t["lower"] <= w.features[k] <= t["upper"]
                                             for k, t in thresholds.items()) for w in task.pool):
            return None
        return dict(action=action, require_all=True, requires_fresh_field_verification=True,
                    thresholds=thresholds, covered_world_ids=tuple(w.world_id for w in eligible),
                    coverage=len(ids) / len(task.pool), pool_purity=1.)


def observation_path(root, cid):
    folder = root / "n" / _history_id(cid) / "w0"
    for path in (root / "observations" / f"{cid}.json", folder / "observations.json",
                 folder / "u0/observations.json"):
        if path.is_file():
            return path
    raise ValueError(f"Missing public observations for {cid}")


def load_fuzimiao_task_from_bank(bank_root, history_id, *, adapter=None, candidate_id=None):
    root = Path(bank_root)
    adapter = adapter or FuzimiaoSceneAdapter()
    plan = read(root / "probe_plan.json")
    if (plan["scene"] != adapter.scene or plan["capacity"] != adapter.capacity
            or plan["protocol"] != adapter.protocol):
        raise ValueError("Changed Fuzimiao B3 inputs")
    candidates = {c["id"]: c for c in plan["candidates"]}
    base = history_id.removeprefix("fzm-")
    cid = candidate_id or (base if base in candidates else base + "_o0")
    candidate = candidates[cid]
    packet = read(observation_path(root, cid))
    issue = adapter.scene["issue_s"]
    rows = packet["observations"]
    if (packet["issue_time"] != issue or not rows or any(
            r["camera"] not in adapter.scene["observations"]["public"]
            or not 0 <= r["observed_at"] <= r["available_at"] <= issue for r in rows)):
        raise ValueError("Invalid public observation or release time")
    public = [{k: r[k] for k in ("camera", "observed_at", "available_at", *PUBLIC_FIELDS) if k in r}
              for r in rows]
    obs = ObservationPacket(issue, public, FEATURES, FEATURE_BOUNDS)
    corners = candidate["corner_states"]
    points = [tuple(w["state"][k] for k in FEATURES) for w in corners]
    if (not points or len(set(points)) != len(points)
            or any(w["id"] != f"w{i}" or set(w["state"]) != set(FEATURES) for i, w in enumerate(corners))):
        raise ValueError("Require distinct ordered B3 worlds starting at w0")
    scales = [pstdev(column) or 1. for column in zip(*points)]
    pool = tuple(WorldState(w["id"], dict(zip(FEATURES, point)), point,
                            hypot(*((x - c) / s for x, c, s in zip(point, points[0], scales))))
                 for w, point in zip(corners, points))
    return BenchmarkTask(adapter.scene_id, history_id, adapter.actions, adapter.hurdles, 0.,
                         plan["protocol"]["tau_cond"], obs, pool, (candidate["seed"],), (),
                         metadata={"track": "B", "scene_id": adapter.scene_id, "preset_id": plan["preset"]["id"]})
