"""Public R3b crossing model. All costs are total person-seconds."""

from math import exp, hypot
from pathlib import Path
from statistics import pstdev

from .....provenance import read
from ..contracts import BenchmarkTask, BranchOutcome, ObservationPacket, WorldState
from ..interfaces import ObservationModel, solve_observable_rectangle


class BundSceneAdapter:
    scene_id = "bund_v2041_crossing_r3b"
    actions = ("u0", "east40", "west40", "u1", "u2", "u3b")
    feature_names = ("east_people", "west_people", "duration_s")
    feature_bounds = {"east_people": (40., 900.), "west_people": (40., 900.), "duration_s": (120., 570.)}

    def __init__(self, workspace=None, *, root=None):
        self.workspace = Path(workspace or root or Path(__file__).resolve().parents[6])
        self.protocol = read(self.workspace / "config/experiments/waterfront/bund_v2041_r3b.json")
        self.hurdles = {a: units * self.protocol["person_seconds_per_unit"]
                        for a, units in self.protocol["resource_units"].items()}

    def verifiable_feature_hints(self, task):
        return {"east_people": ("eastbound_approach", "people over arrival window"),
                "west_people": ("westbound_approach", "people over arrival window"),
                "duration_s": ("arrival_window_duration", "seconds")}

    def predict_macro(self, task, world, action):
        """Fluid queues with uniform arrivals and residual red time R²/(2 cycle).

        Assume equal N/S routing unless forced, one stair trip per resident
        over the control horizon, and one approach radius per diversion.
        Opposing streams share space in proportion to their paired fraction.
        """
        if action not in self.actions:
            raise ValueError(action)
        cfg = self.protocol
        capacity = cfg["service_reference_60s"]
        east, west, duration = (world.features[k] for k in self.feature_names)
        counts = east, west
        rates = [n * 60 / duration for n in counts]
        residents = 480
        resident_rate = residents * 60 / cfg["controls_s"]
        split = action == "u3b"
        priority = action in ("east40", "west40")
        cycle = 60 if priority else 120
        greens = {"east40": (40, 20), "west40": (20, 40)}.get(action, (60, 60))
        paired = 2 * min(counts) / sum(counts)
        # Opposing movements overlap for the shorter green on priority cycles.
        overlap = 0 if split else min(greens) / max(greens)
        # One of the two pedestrians yields during a head-on encounter.
        friction = 1 + paired * overlap / 2
        travel = cfg["approach_radius_m"] / cfg["slow_m_s"]
        cost = travel * (sum(counts) + residents)
        ratios = {"N": 0., "S": 0.}
        queues = {"N": 0., "S": 0.}
        for i, (q, green) in enumerate(zip(rates, greens)):
            channels = (("S", "N")[i],) if split else ("N", "S")
            red = cycle - green
            service = sum(capacity[ch] for ch in channels) * green / cycle / friction
            excess = max(0., q - service) * duration / 60
            cost += counts[i] * (red**2 / (2 * cycle) + (friction - 1) * cfg["persistence_s"])
            cost += excess * (duration + excess * 60 / service) / 2
            for ch in channels:
                ratios[ch] += q / len(channels) * cycle / green * friction / capacity[ch]
                queues[ch] += (q * red / 60 + excess) / len(channels)
        if split:
            cost += sum(counts) * travel / 2

        # Direction-specific usable capacity under the stair admission cycles.
        stairs = [str(i) for i in range(4, 10)]
        if action == "u1":
            stair_caps = [sum(capacity[k] for k in stairs if k != blocked) for blocked in ("5", "7")]
        elif action in ("u2", "u3b"):
            stair_caps = [capacity["9"] + (capacity["6"] + capacity["7"]) / 2,
                          sum(capacity[k] for k in ("4", "5", "8", "9"))]
        else:
            stair_caps = [sum(capacity[k] for k in stairs)] * 2
        stair_load = [q + resident_rate / 2 for q in rates]
        detour = [1 - c / sum(capacity[k] for k in stairs) for c in stair_caps]
        delay = sum(q * d * travel for q, d in zip(stair_load, detour))
        cost += delay * duration / 60
        # Queue storage is one grid cell wide. Platform occupancy uses a
        # two-sided approach strip and Little's law for delayed walkers.
        storage = cfg["queue_tail_m"] * cfg["platform_cell_m"] * cfg["platform_density_per_m2"]
        platform = 2 * cfg["approach_radius_m"] * cfg["platform_cell_m"] * cfg["platform_density_per_m2"]
        margins = {f"{ch}::rolling_flow": ratio - 1 for ch, ratio in ratios.items()}
        margins.update({"stairs::rolling_flow": max(q / c for q, c in zip(stair_load, stair_caps)) - 1,
                        "crossing::queue_spill": max(queues.values()) / storage - 1,
                        "platform::density": (residents + delay / 60 + sum(queues.values())) / platform - 1})
        return BranchOutcome(max(margins.values()), cost, action != "u0", margins)

    def extract_feedback_signals(self, task):
        signals, last = {}, {}
        for row in sorted(task.observation.readings, key=lambda r: r["observed_at"]):
            for key in ("visible_viewers", "west_in"):
                if row.get(key) is None:
                    continue
                t = row["observed_at"]
                decay = exp(-(t - last[key]) / 15) if key in last else 0.
                signals[key] = decay * signals.get(key, 0.) + (1 - decay) * row[key]
                last[key] = t
        return signals

    def build_verification_rule(self, task, action, eligible_world_ids):
        if action not in self.actions[1:]:
            raise ValueError(action)
        hints = self.verifiable_feature_hints(task)
        model = ObservationModel(tuple(hints))
        rect = solve_observable_rectangle(task.pool, eligible_world_ids, tuple(hints), task.tau_cond, model)
        if not rect:
            return None
        covered = model.guaranteed_triggers(task.pool, rect)
        thresholds = {k: dict(lower=l, upper=h, sensor=hints[k][0], unit=hints[k][1])
                      for k, (l, h) in rect.items()}
        return dict(action=action, require_all=True, requires_fresh_field_verification=True,
                    thresholds=thresholds, covered_world_ids=tuple(w.world_id for w in task.pool if w.world_id in covered),
                    coverage=len(covered) / len(task.pool), pool_purity=1.)


def load_bund_task_from_order(root, history_id="bund-balance", *, adapter=None):
    adapter = adapter or BundSceneAdapter()
    root = Path(root)
    plan, results = read(root/"probe_plan.json"), read(root/"results.json")
    preset = plan["preset"]
    group = history_id.removeprefix("bund-")
    indices = preset["groups"][group]
    visible = results["branches"][f"w{indices[0]}/u0"]["visible"]
    rows = [dict(channel="visible", **{k: r[k] for k in ("observed_at", "available_at", "visible_viewers", "west_in")
                                       if k in r}) for r in visible]
    obs = ObservationPacket(0, rows, adapter.feature_names, adapter.feature_bounds)
    points = [(e, w, stop-start) for e, w, start, stop in (preset["worlds"][i] for i in indices)]
    scales = [pstdev(col) or 1 for col in zip(*points)]
    pool = tuple(WorldState(f"w{i}", dict(zip(adapter.feature_names, point)), point,
                            hypot(*((x-y)/scale for x, y, scale in zip(point, points[0], scales))))
                 for i, point in zip(indices, points))
    return BenchmarkTask(adapter.scene_id, f"bund-{group}", adapter.actions, adapter.hurdles, 0.,
                         plan["protocol"]["conditional_fraction"], obs, pool, (preset["seed"],), (),
                         metadata={"track": "B", "scene_id": adapter.scene_id, "preset_id": preset["id"]})
