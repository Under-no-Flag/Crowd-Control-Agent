"""Public observation and fluid load model for the v4 Bund network."""
from math import exp
from pathlib import Path

from .....provenance import read
from .....simulation.waterfront.rules_v4 import ACTIONS_V4
from ..contracts import BranchOutcome
from .bund import BundSceneAdapter

TRACK_A_V4 = "bund_v2041_v4_track_a_v1"
FEATURES_V4 = ("blind_b1_stock_people", "blind_b23_stock_people", "upper_residual_dwell_s",
               "west_exit_scale", "eastbound_people")
PUBLIC_CAMERAS_V4 = ("NJ_Crossing_North", "NJ_Crossing_South", "ChenYi_Apron", "Stair05_Foot",
                     "Upper_V1", "Upper_V2", "Upper_V3")


class BundV4SceneAdapter(BundSceneAdapter):
    scene_id = TRACK_A_V4
    actions = ACTIONS_V4
    feature_names = FEATURES_V4

    def __init__(self, workspace=None, *, root=None, scene_id=TRACK_A_V4):
        if scene_id != TRACK_A_V4:
            raise ValueError(scene_id)
        self.workspace = Path(workspace or root or Path(__file__).resolve().parents[6])
        folder = self.workspace / "config/experiments/waterfront"
        self.scene = read(self.workspace / "config/geometry/bund_v2041_surfaces.json")
        self.protocol = self.capacity = read(folder / "bund_v2041_v4_capacity.json")
        self.track_a_protocol = read(folder / "protocol_track_a_v4.json")
        self.feature_bounds = {k: tuple(v) for k, v in self.track_a_protocol["feature_bounds"].items()}
        self.hurdles = {k: float(v * self.capacity["person_seconds_per_unit"])
                        for k, v in self.capacity["resource_units"].items()}
        self.duration_thresholds = dict.fromkeys(
            ("density_people_m2", "low_speed_m_s", "spillback_people"), float(self.capacity["persistence_s"]))

    def verifiable_feature_hints(self, task):
        return {FEATURES_V4[0]: ("B1_Patrol_Spot", "people"),
                FEATURES_V4[1]: ("Stair05_Foot", "people"),
                FEATURES_V4[3]: ("ChenYi_Apron", "share"),
                FEATURES_V4[4]: ("NJ_Crossing_North", "people")}

    def extract_feedback_signals(self, task):
        signals, last = {}, {}
        for row in sorted(task.observation.readings, key=lambda r: r["observed_at"]):
            camera = row.get("camera")
            if (camera not in PUBLIC_CAMERAS_V4 or
                    row.get("available_at", row["observed_at"]) > getattr(task.observation, "issue_s", 180)):
                continue
            fields = ("occupancy_people",)
            if camera in PUBLIC_CAMERAS_V4[:4]:
                fields += ("forward_crossings_people", "reverse_crossings_people")
            for field in fields:
                if row.get(field) is None:
                    continue
                key, t = f"{camera}/{field}", row["observed_at"]
                decay = exp(-(t - last[key]) / 15) if key in last else 0.
                signals[key] = decay * signals.get(key, 0.) + (1 - decay) * row[field]
                last[key] = t
        return signals

    def predict_macro(self, task, world, action):
        """Estimate peak loads in people per cycle and cost in person-seconds.

        Approach storage and mixing factors are surrogate assumptions. Only
        native replay supplies facility episodes for certification.
        """
        if action not in self.actions:
            raise ValueError(action)
        b1, b23, dwell, scale, east = (world.features[k] for k in FEATURES_V4)
        m, cfg = task.metadata, self.capacity
        window = m.get("crossing_window_s", 240)
        lower = m.get("lower_to_upper_people", 0)
        visible = m.get("visible_upper_stock", {})
        viewers = b1 + b23 + sum(visible.values())
        west = m.get("westbound_extra_people", 0) + scale * (
            .45 * (b1 + visible.get("V1", 0)) + .37 * b23 +
            .50 * visible.get("V2", 0) + .30 * visible.get("V3", 0))
        climb = east * m.get("eastbound_upper_share", .75) + lower / 2
        balanced, drain = action in ("u2", "u4"), action in ("u3", "u5")
        green = 20 if action in ("u1", "u4", "u5") else 30
        north = .60 if balanced else .30
        cycle = 60 / window
        # Dispersal over the approach adds a minute to the release interval.
        descent = .85 * b1 * 60 / (1.2 * dwell + 60)
        south = (1 - north) * climb * cycle
        transfer = descent if balanced else 0.
        conflict = 0. if balanced or drain else min(descent, climb * cycle)
        service = cfg["service_reference_60s"]
        storage = cfg["queue_tail_m"] * cfg["platform_cell_m"] * cfg["platform_density_per_m2"]
        # Red-phase accumulation plus carryover from opposing stair traffic.
        queue = south * (60 - green) / 60 + .25 * conflict + .10 * transfer
        cross = (east + west) * cycle
        deck = (4 * cfg["approach_radius_m"] * self.track_a_protocol["special"]["fk_upper_grid"]["cell_m"]
                * cfg["platform_density_per_m2"])
        pressure = (b1 + b23 + east + lower) / deck
        # Peak occupancy is concentrated at the busier approach. Use the
        # proportion beyond its width share to account for unbalanced climbs.
        width_share = 3.80 / (5.59 + 3.80)
        drain_factor = (1 - width_share) / .5 if drain else 1.
        imbalance = max(0., (1 - north) - width_share) * climb
        loads = {
            "N::rolling_flow": north * cross * 30 / green / service["N"],
            "S::rolling_flow": (1 - north) * cross * 30 / green / service["S"],
            "4::rolling_flow": ((0 if balanced else descent) + (0 if drain else north * climb * cycle)
                                + .5 * conflict) / (service["4"] * drain_factor),
            "5::rolling_flow": (transfer + .5 * b23 * cycle + conflict) / service["5"],
            "7::rolling_flow": (south + lower * cycle / 2) / service["7"],
            "S0::spillback_people": queue / (storage / 2),
            "NJ_Ground::density_duration_s": (queue + .15 * cross) / (.7 * storage),
            "RiverRoad::density_duration_s": cross / (service["N"] + service["S"]) * 30 / green,
            "LowerPromenade::density_duration_s": (transfer + .4 * cross + .25 * b23 * cycle +
                m.get("promenade_lateral_people", 0) / 10) / (service["5"] + service["6"]),
            "MainPlatform::density_duration_s": pressure + (imbalance + .1 * west * cycle) / deck,
        }
        margins = {k: v - 1 for k, v in loads.items()}
        detour_m = (65 * .85 * b1 if balanced else 48.5 * .30 * climb if drain else 0.)
        delay = (east + west) * (60 - green)**2 / 120
        delay += (conflict + transfer * .25) * max(0., pressure - .4) * window
        delay += sum(max(0., x)**2 for x in margins.values()) * storage * window / 2
        cost = (viewers * dwell + 300 * (viewers + east + lower + m.get("westbound_extra_people", 0))
                + detour_m / 1.25 + delay)
        return BranchOutcome(max(margins.values()), cost, action != "u0", margins)
