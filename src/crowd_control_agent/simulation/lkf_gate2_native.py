"""LKF native actuator policy, also importable without the MassMotion SDK.

Keep this module compatible with MassMotionConsole's embedded Python 3.7.
"""

from collections import Counter
from math import ceil, sqrt

DIRECTIONS = ("a_to_b", "b_to_a")
RESERVE = "lkf_reserve"
RESERVE_LINKS = ("lkf_res_in", "lkf_res_out")
APPROACHES = ("wellington_w", "diag_n2")
QUEUE_SPEED_M_S = 0.5


def distance(a, b):
    return sqrt(sum((u - v)**2 for u, v in zip(a, b)))


def match_endpoints(box, ball, a, b, tolerance=0.40):
    """Map logical a/b to physical BOX/BALL independent of slope/axis."""
    d_ab = max(distance(box, a), distance(ball, b))
    d_ba = max(distance(ball, a), distance(box, b))
    if d_ab < d_ba:
        min_d, other_d = d_ab, d_ba
        forward, reverse = "BOX_TO_BALL", "BALL_TO_BOX"
    else:
        min_d, other_d = d_ba, d_ab
        forward, reverse = "BALL_TO_BOX", "BOX_TO_BALL"
    # Allow the native goal inset without accepting a plausible opposite pairing.
    if not (min_d <= tolerance < other_d and other_d >= 1.0):
        raise ValueError(
            "BOX/BALL goals do not uniquely match the compiled LKF a/b coordinates "
            f"(d_ab={d_ab:.4f} m, d_ba={d_ba:.4f} m, tolerance={tolerance:.4f} m)"
        )
    return dict(zip(DIRECTIONS, (forward, reverse)))


def xyz(point):
    return point.get_x(), point.get_z(), point.get_y()


def polarity(obj, row):
    return match_endpoints(xyz(obj.get_box_goal_line().get_midpoint()),
                           xyz(obj.get_ball_goal_line().get_midpoint()), *row["midpoints"])


def side(line, p):
    (ax, ay), (bx, by) = line
    return (bx-ax)*(p[1]-ay) - (by-ay)*(p[0]-ax)


def crossing(line, old, new):
    """Direction of a crossing of a finite segment, with a half-open side rule."""
    a, b = side(line, old), side(line, new)
    if (a < 0) == (b < 0):
        return 0
    f = a / (a - b)
    x, y = (old[i] + f * (new[i] - old[i]) for i in range(2))
    p, q = line
    dx, dy = q[0] - p[0], q[1] - p[1]
    projection = (x-p[0])*dx + (y-p[1])*dy
    return (1 if a < 0 else -1) if 0 <= projection <= dx*dx + dy*dy else 0


def wave_quota(frame, start, stop, fps, wave):
    if wave is None or not start <= frame < stop:
        return None
    age = (frame - start) // fps % wave["cycle_s"]
    if age >= wave["open_s"]:
        return 0
    return ceil(wave["open_capacity_people_s"])


class Policy:
    def __init__(self, action, start, stop, fps):
        self.start, self.stop, self.fps = start, stop, fps
        self.one_way = {}
        self.wave = self.reserve = None
        for m in action["mechanisms"]:
            kind = m["kind"]
            if kind == "one_way" and not self.one_way:
                self.one_way = m["allowed"]
            elif kind == "wave_meter" and self.wave is None and m["target"] == "approach_b_gates":
                self.wave = m
            elif kind == "physical_reserve" and self.reserve is None and m["target"] == RESERVE:
                self.reserve = m
            else:
                raise ValueError("Unsupported LKF action mechanism: " + kind)
        self.metered_approaches = ()
        if self.wave:
            self.metered_approaches = tuple(self.wave["gated_approaches"])
            if self.reserve:
                self.metered_approaches += (self.wave["reserve_approach"],)

    def active(self, frame):
        return self.start <= frame < self.stop

    def reserve_admits(self, frame):
        return bool(self.reserve and self.active(frame) and
                    frame < self.stop - self.reserve["minimum_remaining_s"] * self.fps)

    def meters(self, edge, direction, frame):
        return direction == "a_to_b" and edge in self.metered_approaches and self.active(frame)

    def open(self, edge, direction, frame, permit=False, draining=False):
        active = self.active(frame)
        if edge == RESERVE_LINKS[0]:
            return direction == "a_to_b" and self.reserve_admits(frame)
        if edge == RESERVE_LINKS[1]:
            return (direction == "a_to_b" and self.reserve is not None
                    and ((active and (permit or not self.meters(edge, direction, frame)))
                         or (frame >= self.stop and draining)))
        if active and self.one_way.get(edge, direction) != direction:
            return False
        if self.meters(edge, direction, frame):
            return permit
        return True


class WaveMeter:
    """All upstream gates share a budget, consumed only by observed entries."""

    def __init__(self, policy):
        self.policy = policy
        self.second_used = Counter()
        self.cycle_used = Counter()
        self.approach_used = Counter()
        self.boundaries = []

    def period(self, frame):
        second = (frame - self.policy.start) // self.policy.fps
        return second, second // self.policy.wave["cycle_s"]

    def allows(self, frame):
        p = self.policy
        quota = wave_quota(frame, p.start, p.stop, p.fps, p.wave)
        if not quota:
            return False
        second, cycle = self.period(frame)
        return (self.second_used[second] < quota and
                self.cycle_used[cycle] < p.wave["aggregate_people_per_cycle"])

    def record_frame(self, frame, counts):
        if not counts:
            return
        if not self.allows(frame):
            raise ValueError("LKF metered entries on a closed gate frame")
        second, cycle = self.period(frame)
        p = self.policy
        count = sum(counts.values())
        second_before, cycle_before = self.second_used[second], self.cycle_used[cycle]
        self.second_used[second] += count
        self.cycle_used[cycle] += count
        self.approach_used.update(counts)
        second_excess = max(0, self.second_used[second] - wave_quota(frame, p.start, p.stop, p.fps, p.wave))
        cycle_excess = max(0, self.cycle_used[cycle] - p.wave["aggregate_people_per_cycle"])
        # The next movement frame can close the gates. Report only the
        # simultaneous excess in the frame that first consumed the quota.
        if second_excess or cycle_excess:
            self.boundaries.append(dict(frame=frame, second=second, cycle=cycle,
                                        entries_by_approach=dict(counts), second_used_before=second_before,
                                        cycle_used_before=cycle_before, second_excess=second_excess,
                                        cycle_excess=cycle_excess))

    def summary(self):
        return dict(wave_entries_by_second={str(k): v for k, v in self.second_used.items()},
                    wave_entries_by_cycle={str(k): v for k, v in self.cycle_used.items()},
                    wave_approach_admissions=dict(self.approach_used),
                    wave_gate_closure_boundaries=self.boundaries)


class NativeGates:
    """Apply directional gate state before native target selection and movement."""

    def __init__(self, mm, connections, endpoints, policy, disabled=()):
        self.policy = policy
        self.disabled = frozenset(disabled)
        self.gates = {}
        self.current = {}
        for edge in sorted(connections):
            if edge in self.disabled:
                continue
            obj = connections[edge]
            mapping = {k: getattr(mm.ConnectionObjectDirection, v)
                       for k, v in polarity(obj, endpoints[edge]).items()}
            # Reserve direction never reverses. A portal inside the reserve
            # must not be reached via its cheaper outbound-only link.
            if edge in RESERVE_LINKS:
                obj.set_direction(mapping["a_to_b"])
                self.current[edge, "b_to_a"] = False  # Audit reverse entries without a native gate.
            else:
                obj.set_direction(mm.ConnectionObjectDirection.TWO_WAY)
            obj.set_gated(True)
            self.gates[edge] = obj.get_id(), mapping
        self.wave = WaveMeter(policy)
        self.wave_entries = Counter()
        self.denied_approaches = Counter()
        self.entries = Counter()
        self.reserve_users = set()
        self.reserve_exits = set()
        self.state_changes = []
        self.state_errors = []
        self.forbidden_entries = []
        self.unissued = []
        self.red_entries = 0

    def prepare(self, sim, frame, draining):
        """Apply scheduled directions before the engine chooses its waypoints."""
        wave_open = self.wave.allows(frame)
        for edge, (native_id, mapping) in self.gates.items():
            # The SDK only accepts the configured direction of a one-way link.
            directions = ("a_to_b",) if edge in RESERVE_LINKS else DIRECTIONS
            for direction in directions:
                key = edge, direction
                opened = self.policy.open(edge, direction, frame, permit=wave_open, draining=draining)
                method = sim.is_gate_open_to_all if opened else sim.is_gate_closed_to_all
                if self.current.get(key) != opened:
                    (sim.open_gate if opened else sim.close_gate)(native_id, mapping[direction])
                    self.current[key] = opened
                    self.state_changes.append([frame, edge, direction, opened])
                if not method(native_id, mapping[direction]):
                    self.state_errors.append([frame, edge, direction, opened])

    def wave_closed(self, frame, edge):
        return self.policy.meters(edge, "a_to_b", frame) and not self.current[edge, "a_to_b"]

    def observe_entry(self, frame, edge, direction, track_id):
        self.entries[edge + ":" + direction] += 1
        entry = [frame, edge, direction, track_id]
        opened = self.current.get((edge, direction), False)
        if not opened:
            self.forbidden_entries.append(entry)
        if self.policy.meters(edge, direction, frame):
            if opened:
                self.wave_entries[edge] += 1
            else:
                self.unissued.append(entry)
                p = self.policy
                self.red_entries += wave_quota(frame, p.start, p.stop, p.fps, p.wave) == 0
        if edge == RESERVE_LINKS[0] and direction == "a_to_b":
            self.reserve_users.add(track_id)
        if edge == RESERVE_LINKS[1] and direction == "a_to_b":
            self.reserve_exits.add(track_id)

    def finish_frame(self, frame):
        self.wave.record_frame(frame, self.wave_entries)
        self.wave_entries.clear()

    def finish(self):
        return dict(disabled_connections=sorted(self.disabled),
                    state_changes=self.state_changes, state_errors=self.state_errors,
                    forbidden_entries=self.forbidden_entries, unauthorized_wave_entries=self.unissued,
                    route_entries=dict(self.entries), **self.wave.summary(),
                    wave_red_phase_entries=self.red_entries,
                    wave_approach_denied_frames=dict(self.denied_approaches),
                    reserve_entries=sorted(self.reserve_users), reserve_discharges=sorted(self.reserve_exits),
                    wave_held_at_end=0)  # No per-agent manual holds.

