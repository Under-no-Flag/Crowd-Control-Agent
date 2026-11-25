"""Native instrumentation and physical admission at the modeled Bund entrance areas."""
import csv
from collections import Counter, deque


class Journal:
    def __init__(self, directory):
        self.files = []
        self.events = self.table(directory / "b5_events.csv", "second agent kind side origin target")
        self.capacity = self.table(directory / "b5_gates.csv", "second side edge control receiving admitted queue")

    def table(self, path, header):
        stream = path.open("w", newline="", encoding="utf8")
        self.files.append(stream)
        writer = csv.writer(stream)
        writer.writerow(header.split())
        return writer

    def event(self, second, person, kind, side, origin, target):
        self.events.writerow([second, person.get_id(), kind, side, origin, target])

    def close(self):
        for stream in self.files:
            stream.close()


class BundEntrances(Journal):
    def __init__(self, mm, cfg, layout, channels, floors, ports, directory):
        super().__init__(directory)
        self.mm, self.cfg, self.layout, self.channels = mm, cfg, layout, channels
        self.floors, self.ports = floors, ports
        self.moving = {}
        self.waiting = {(ch, side): deque() for ch in channels for side in range(2)}
        self.rerouted = [0, 0]
        self.region = {"LowerPromenade": "lower", "MainPlatform": "upper"}
        for ch, row in channels.items():
            for obj in row["connections"] + [layout["portals"][n]["floor"] for n in row["mid_portals"]]:
                self.region[obj] = str(ch)
        self.region_sizes = self.table(directory / "b5_regions.csv", "second region people")
        self.crossings = self.table(directory / "b5_crossings.csv", "second agent origin target")
        self.link_census = None
        if cfg["b5"].get("record_link_census"):
            self.link_census = self.table(directory / "b5_link_census.csv", "second side origin target people")

    def mode_limit(self, channel, side, mode):
        if channel != self.cfg["study_channel"]:
            return 2 * self.cfg["initial_per_level"]
        if mode == "closed" or (mode, side) in (("up_only", 1), ("down_only", 0)):
            return 0
        if mode == "metered":
            return self.cfg["b5"]["metered_slots_per_edge_s"]
        return 2 * self.cfg["initial_per_level"]

    def apply_native_gates(self, sim, gated, ids, build, mode):
        for object_id in ids.values():
            sim.open_gate(object_id)
        for side in range(2):
            if self.mode_limit(self.cfg["study_channel"], side, mode):
                continue
            obj = gated[0] if side == 0 else gated[-1]
            definition = self.mm.ConnectionObjectDirection
            up = getattr(definition, build["direction_map"][obj]["up"])
            opposite = definition.BALL_TO_BOX if up == definition.BOX_TO_BALL else definition.BOX_TO_BALL
            sim.close_gate(ids[obj], up if side == 0 else opposite)

    def tasks(self, person, names, exit_after):
        person.clear_tasks()
        for i, name in enumerate(names):
            task = self.mm.SeekPortalTask(self.ports[name], True)
            if i == 0:
                person.add_task_as_active(task)
            else:
                person.add_task_as_last(task)
        last = self.mm.ExitTask() if exit_after else self.mm.WaitForeverTask(self.mm.WaitStyle.stand_still())
        person.add_task_as_last(last)

    def approach(self, person, trip, target):
        side, ranked, final = trip
        name = self.channels[target][("low", "high")[side]]
        self.tasks(person, [name], False)
        self.moving[person.get_id()] = (person, trip, target, self.layout["portals"][name]["position"])

    def start(self, t, person, trip):
        side, ranked, _ = trip
        self.event(t, person, "start", side, ranked[0], ranked[0])
        self.approach(person, trip, ranked[0])

    def observe(self, t):
        radius2 = self.cfg["b5"]["tail_radius_m"] ** 2
        for aid, (person, trip, edge, xyz) in list(self.moving.items()):
            side, ranked, _ = trip
            pos = person.get_position()
            if (person.get_current_floor_id() != self.floors[side]
                    or (pos.get_x()-xyz[0])**2 + (pos.get_z()-xyz[2])**2 > radius2):
                continue
            del self.moving[aid]
            person.clear_tasks()
            person.add_task_as_active(self.mm.WaitForeverTask(self.mm.WaitStyle.stand_still()))
            self.waiting[edge, side].append((person, trip))
            self.event(t, person, "tail", side, ranked[0], edge)

    def serve(self, t, mode):
        for (edge, side), queue in self.waiting.items():
            control = self.mode_limit(edge, side, mode)
            receiving = self.cfg["b5"]["receiving_slots_per_edge_s"]
            if control == 0:
                while queue:
                    person, trip = queue.popleft()
                    ranked = trip[1]
                    target = next(ch for ch in ranked if self.mode_limit(ch, side, mode) > 0)
                    self.event(t, person, "divert", side, edge, target)
                    self.rerouted[side] += 1
                    self.approach(person, trip, target)
            admitted = min(len(queue), control, receiving)
            for _ in range(admitted):
                person, (_, ranked, final) = queue.popleft()
                row = self.channels[edge]
                entry, end = (("low", "high"), ("high", "low"))[side]
                mid = row["mid_portals"][:: -1 if side else 1]
                route = [row[entry], *mid, row[end]]
                if edge != ranked[0]:
                    route.append(self.channels[ranked[0]][end])
                route.append(self.layout["anchors"][final])
                self.tasks(person, route, True)
                self.event(t, person, "admit", side, edge, edge)
            self.capacity.writerow([t, side, edge, control, receiving, admitted, len(queue)])
        if self.link_census is not None:
            # Snapshot the active walking tasks after service, independently of event totals.
            counts = Counter((trip[0], trip[1][0], edge) for _, trip, edge, _ in self.moving.values()
                             if trip[1][0] != edge)
            origin = self.cfg["study_channel"]
            if any(source != origin for _, source, _ in counts):
                raise ValueError("Unregistered diversion link")
            for target in self.channels:
                if target != origin:
                    for side in range(2):
                        self.link_census.writerow([t, side, origin, target, counts[side, origin, target]])

    def transition(self, t, aid, old, new):
        origin, target = self.region.get(old, "other"), self.region.get(new, "other")
        if new is None:
            target = "outside"
        if origin != target:
            self.crossings.writerow([t, aid, origin, target])

    def stocks(self, t, per_floor):
        counts = Counter()
        for obj, size in per_floor.items():
            counts[self.region.get(obj, "other")] += size
        for region in sorted(set(self.region.values()) | {"other"}):
            self.region_sizes.writerow([t, region, counts[region]])
