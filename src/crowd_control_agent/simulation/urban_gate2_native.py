"""Physically operate and observe directional and wave gates in a native urban run."""

from collections import Counter
from fractions import Fraction


MAIN = "main_slope"
SOUTH_MOUTH = "main_south_landing"
DIRECTIONS = ("south_to_north", "north_to_south")
CONTROL_ROUTES = {
    MAIN: ("floor_ALLEY_SOUTH", "floor_ALLEY_NORTH"),
    SOUTH_MOUTH: ("floor_S_CORE", "floor_ALLEY_SOUTH"),
}
DIVERSION_ROUTES = ("western_bypass", "eastern_bypass")
STATION = "station_exit_1_release"
BORROW = ("borrowed_west", "borrowed_east")
BORROW_FLOOR = "floor_BORROWED_LANE"


def wave_quota(frame, start, stop, fps, cycle_s, open_s, people_s):
    """Rasterize fractional persons/second into per-second integer service slots."""
    if not start <= frame < stop:
        return None
    age = ((frame - start) // fps) % cycle_s
    if age >= open_s:
        return 0
    rate = Fraction(str(people_s))
    return (age + 1) * rate // 1 - age * rate // 1


def _directions(mm, route, connection):
    box = connection.get_box_goal_line().get_midpoint()
    ball = connection.get_ball_goal_line().get_midpoint()
    position = (lambda point: point.get_y()) if route == MAIN else (lambda point: point.get_z())
    if abs(position(box) - position(ball)) < 1e-3:
        raise ValueError("The gate goal lines do not distinguish directions on " + route)
    definition = mm.ConnectionObjectDirection
    both = (definition.BOX_TO_BALL, definition.BALL_TO_BOX)
    return dict(zip(DIRECTIONS, both if position(box) < position(ball) else both[::-1]))


class NativeActuation:
    def __init__(self, mm, project, connections, action, start_frame, fps, duration_s, diversions=None, fifo=None,
                 layout=None, ports=None):
        self.action = action["id"]
        self.diversions = diversions
        self.fifo = fifo
        self.start_frame = start_frame
        self.stop_frame = start_frame + duration_s * fps
        self.fps = fps
        self.floor_names = {str(floor.get_id()): floor.get_name() for floor in project.get_floors()}
        self.floor_names.update({str(route.get_id()): route.get_name() for route in connections.values()})
        self.layout = layout
        self.route_floors = {**CONTROL_ROUTES, **(layout["connections"] if layout else {})}
        self.routes = {}
        for route in self.route_floors:
            connection = connections[route]
            connection.set_gated(True)
            self.routes[route] = (connection.get_id(), _directions(mm, route, connection))

        self.one_way = None
        self.wave = None
        self.borrow = False
        for mechanism in action["mechanisms"]:
            kind = mechanism["kind"]
            target = mechanism["target"]
            if kind == "one_way" and target == MAIN and mechanism["allowed"] in DIRECTIONS:
                self.one_way = next(direction for direction in DIRECTIONS if direction != mechanism["allowed"])
            elif kind == "wave_meter" and ((target == SOUTH_MOUTH and mechanism["direction"] == DIRECTIONS[0])
                                           or (layout and target == STATION and mechanism["direction"] == "station_outbound")):
                self.wave = mechanism
            elif kind == "lane_to_walkable_buffer" and layout and target == "station_buffer":
                self.borrow = True
            else:
                raise ValueError("Unmodeled native actuation: {} at {} for {}".format(kind, target, self.action))

        self.open = {}
        self.state_changes = []
        self.state_errors = []
        self.active_wave = {}
        self.wave_exceeded = []
        self.entries = []
        self.banned_entries = []
        self.requested_frame = None
        self.counts = Counter()
        self.waiting_surface_counts = Counter()
        self.waiting_people = set()
        self.approach_queue = set()
        self.waiting_outside_b = self.spillback_frames = 0
        self.borrow_traversals = set()
        self.borrowed_people = set()
        self.borrowed_peak = 0
        self.borrowed_waiting_at_end = 0
        self.borrowed_entry_outside_window = []
        self.transfer = layout.get("borrowed_transfer") if layout else None
        if self.transfer:
            self.mm = mm
            self.ports = ports
            self.transfer_approach = connections[self.transfer["approach_route"]].get_id()
            self.transfer_waypoints = tuple(ports[row[0]] for row in self.transfer["waypoints"])
            self.station_releases = set()
            self.transfer_orders = {}
            self.transfer_canceled = set()
            self.transfer_completed = set()
        self._active = False

    def _apply_gate(self, sim, frame, route, direction, opened):
        key = (route, direction)
        native_id, directions = self.routes[route]
        native_direction = directions[direction]
        if self.open.get(key) != opened:
            (sim.open_gate if opened else sim.close_gate)(native_id, native_direction)
            self.open[key] = opened
            self.state_changes.append([frame, route, direction, opened])
        actual = (sim.is_gate_open_to_all if opened else sim.is_gate_closed_to_all)(native_id, native_direction)
        if not actual:
            self.state_errors.append([frame, route, direction, opened])

    def _set_transfer_goal(self, person, row, waypoints=()):
        goal = row["activity"] or row["destination"]
        first, *remaining = (*waypoints, self.ports[goal])
        person.clear_tasks()
        person.add_task_as_active(self.mm.SeekPortalTask(first, True))
        for waypoint in remaining:
            person.add_task_as_last(self.mm.SeekPortalTask(waypoint, True))
        if row["activity"] is None:
            person.add_task_as_last(self.mm.ExitTask())

    def _assign_borrowed_transfer(self, frame, live, rows):
        if frame == self.stop_frame:
            for aid in self.transfer_orders.keys() & live.keys() - self.borrow_traversals:
                self._set_transfer_goal(live[aid], rows[aid])
                self.transfer_canceled.add(aid)
        if not self._active or self.stop_frame - frame < self.transfer["minimum_remaining_s"] * self.fps:
            return
        for aid in sorted(self.station_releases & live.keys() - self.transfer_orders.keys()):
            person = live[aid]
            if (self.floor_names[str(person.get_current_floor_id())] != self.route_floors[STATION][1]
                    or not person.has_target_waypoint() or person.get_target_waypoint_id() != self.transfer_approach):
                continue
            row = rows[aid]
            self._set_transfer_goal(person, row, self.transfer_waypoints)
            self.transfer_orders[aid] = {"frame": frame, "roster_id": row["roster_index"]}

    def apply(self, sim, frame_index, live, rows):
        frame = frame_index
        self.requested_frame = frame
        self._active = self.start_frame <= frame < self.stop_frame
        second = (frame - self.start_frame) // self.fps
        allowance = None
        if self.wave:
            allowance = wave_quota(frame, self.start_frame, self.stop_frame, self.fps,
                                   self.wave["cycle_s"], self.wave["open_s"], self.wave["open_capacity_people_s"])
            if allowance is not None:
                self.active_wave[second] = allowance
        fifo_open = self.fifo.apply(frame, live, allowance, self.counts[second]) if self.fifo else None
        for route in self.routes:
            for direction in DIRECTIONS:
                opened = True
                if self._active and route == MAIN and direction == self.one_way:
                    opened = False
                if route in BORROW and direction == DIRECTIONS[1]:
                    opened = self.borrow and self._active
                if self.wave and route == self.wave["target"] and direction == DIRECTIONS[0] and allowance is not None:
                    opened = fifo_open if self.fifo else self.counts[second] < allowance
                self._apply_gate(sim, frame, route, direction, opened)

        if self.borrow and self.transfer:
            self._assign_borrowed_transfer(frame, live, rows)
        if self._active and self.one_way and self.diversions:
            blocked = DIRECTIONS.index(self.one_way)
            entrance = CONTROL_ROUTES[MAIN][blocked]
            gate_id = self.routes[MAIN][0]
            for aid, person in live.items():
                if (self.floor_names.get(str(person.get_current_floor_id())) == entrance
                        and person.has_target_waypoint() and person.get_target_waypoint_id() == gate_id):
                    self.diversions.redirect(sim, frame, aid, person, rows[aid], uphill=blocked == 0)

        self.approach_queue.clear()
        if self.fifo:
            self.approach_queue.update(self.fifo.held)
            self.waiting_people.update(self.approach_queue)
            self.waiting_surface_counts[self.route_floors[self.wave["target"]][0]] += len(self.approach_queue)
            return
        if not self._active or not self.wave or self.open[(SOUTH_MOUTH, DIRECTIONS[0])]:
            return
        native_gate = self.routes[SOUTH_MOUTH][0]
        for aid, person in live.items():
            native_surface = str(person.get_current_floor_id())
            if self.floor_names.get(native_surface) != CONTROL_ROUTES[SOUTH_MOUTH][0]:
                continue
            if (person.has_target_waypoint() and person.get_target_waypoint_id() == native_gate
                    and person.get_distance_to_target_waypoint() <= 2.0):
                self.approach_queue.add(aid)
                self.waiting_people.add(aid)
                self.waiting_surface_counts[self.floor_names.get(native_surface, native_surface)] += 1

    def is_queued(self, agent_id):
        return agent_id in self.approach_queue

    @staticmethod
    def _on_queue_area(area, obj, x, y):
        # The registered areas are axis-aligned rectangles clipped by their native floor.
        xs, ys = zip(*area["polygon"])
        return obj == area["floor"] and min(xs) <= x <= max(xs) and min(ys) <= y <= max(ys)

    def is_buffer(self, obj, pos):
        return self.layout and (obj == BORROW_FLOOR or any(self._on_queue_area(b, obj, *pos[:2])
                                                           for b in self.layout["queue_areas"].values()))

    def inspect(self, sim, frame_index, live, rows, transitions):
        frame = self.requested_frame
        second = (frame - self.start_frame) // self.fps
        for event in transitions:
            aid, origin = event["aid"], event["from"]
            destination = event["to"]
            if self.borrow and self.transfer:
                if self._active and origin == "route_" + STATION and destination == self.route_floors[STATION][1]:
                    self.station_releases.add(aid)
                if (aid in self.transfer_orders and aid in self.borrow_traversals
                        and origin == "route_borrowed_west" and destination == self.route_floors["borrowed_west"][1]):
                    self.transfer_completed.add(aid)
            if not destination or not destination.startswith("route_"):
                continue
            route = destination[6:]
            if route not in (*self.route_floors, *DIVERSION_ROUTES):
                continue
            upstream = self.route_floors.get(route, ())
            direction = DIRECTIONS[upstream.index(origin)] if origin in upstream else None
            if route in self.route_floors and direction is None:
                raise ValueError("Unexpected controlled entry origin: {} -> {}".format(origin, destination))
            entry = {"frame": frame, "agent": aid, "route": route, "direction": direction,
                     "during_control": self._active}
            row = rows.get(aid, {})
            if "roster_index" in row:
                entry["roster_id"] = row["roster_index"]
            self.entries.append(entry)
            if self._active and route == MAIN and direction == self.one_way:
                self.banned_entries.append(entry)
            if route in BORROW and direction == DIRECTIONS[1]:
                if self._active and self.borrow:
                    self.borrow_traversals.add(aid)
                else:
                    self.borrowed_entry_outside_window.append(entry)
            if self._active and self.wave and route == self.wave["target"] and direction == DIRECTIONS[0]:
                self.counts[second] += 1
                if self.fifo:
                    self.fifo.observe_entry(frame, aid)
                if self.counts[second] > self.active_wave[second] or not self.open[(route, direction)]:
                    self.wave_exceeded.append(entry)
        if self.layout:
            on_lane = {aid for aid, agent in live.items() if self.floor_names[str(agent.get_current_floor_id())] == BORROW_FLOOR}
            self.borrowed_people.update(on_lane)
            self.borrowed_peak = max(self.borrowed_peak, len(on_lane))
            self.borrowed_waiting_at_end = len(on_lane)
            if self._active and self.wave:
                area = self.layout["queue_areas"][self.wave["target"]]
                spillback = False
                for aid in self.approach_queue & live.keys():
                    agent = live[aid]
                    point = agent.get_position()
                    name = self.floor_names[str(agent.get_current_floor_id())]
                    if not self._on_queue_area(area, name, point.get_x(), point.get_z()):
                        self.waiting_outside_b += 1
                        spillback |= point.get_z() < area["spillback_y_m"]
                self.spillback_frames += spillback

    def finish(self):
        result = {"action": self.action, "start_frame": self.start_frame, "stop_frame": self.stop_frame,
                "fps": self.fps, "state_changes": self.state_changes, "state_errors": self.state_errors,
                "route_entries": self.entries, "forbidden_new_entries": self.banned_entries,
                "approach_diversions": self.diversions.receipt() if self.diversions else None,
                "wave": {"target": self.wave["target"],
                         "throughput": [{"second": second, "limit": limit, "actual": self.counts[second]}
                                        for second, limit in sorted(self.active_wave.items())],
                         "capacity_or_phase_violations": self.wave_exceeded,
                         "waiting_people": len(self.waiting_people),
                         "waiting_frames_by_native_surface": dict(self.waiting_surface_counts),
                         **({"fifo": self.fifo.finish()} if self.fifo else {})} if self.wave else None}
        if self.layout:
            result["borrowed_lane"] = {"opened": self.borrow, "entered_during_control": len(self.borrow_traversals),
                                       "used_floor": len(self.borrowed_people), "peak": self.borrowed_peak,
                                       "entry_outside_window": self.borrowed_entry_outside_window,
                                       "occupancy_at_end": self.borrowed_waiting_at_end}
            if result["wave"]:
                result["wave"].update(waiting_outside_b_person_frames=self.waiting_outside_b,
                                      observed_spillback_frames=self.spillback_frames)
        if self.transfer:
            result["borrowed_lane"].update(transfer_orders=list(self.transfer_orders.values()),
                                           westbound_completions=len(self.transfer_completed),
                                           canceled_before_entry=len(self.transfer_canceled))
        return result


def setup_control(project, connections, ports, job):
    import massmotion_11_0 as mm

    diversions = None
    reroute = job.get("use_legal_rerouting")
    if reroute:
        from urban_gate2_diversion import ApproachDiversions
        mode = "graph" if reroute == "graph" else "sdk"
        diversions = ApproachDiversions(mm, project, ports, job, DIVERSION_ROUTES, mode)
    fifo = None
    layout = job.get("control_layout")
    if job.get("use_gate_fifo"):
        from urban_gate2_fifo import DirectedFifo
        target, = [row["target"] for row in job["action"]["mechanisms"] if row["kind"] == "wave_meter"]
        route_floors = {**CONTROL_ROUTES, **(layout["connections"] if layout else {})}
        upstream = project.get_floor(route_floors[target][0]).get_id()
        fifo = DirectedFifo(upstream, connections[target].get_id())
    return NativeActuation(mm, project, connections, job["action"], job["issue_frame"], job["fps"],
                           job["control_duration_s"], diversions=diversions, fifo=fifo, layout=layout, ports=ports)
