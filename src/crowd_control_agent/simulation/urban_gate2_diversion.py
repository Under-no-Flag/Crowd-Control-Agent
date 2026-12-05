"""Choose a legal parallel way only when an agent reaches a prohibited approach."""

import json
from collections import defaultdict
from heapq import heappop, heappush
from math import isfinite, sqrt
from pathlib import Path


class ApproachDiversions:
    def __init__(self, mm, project, ports, job, alternatives, mode):
        self.mm = mm
        self.ports = ports
        self.mode = mode
        self.choices = {}
        self.ends = {}
        self.orders = {}
        self.no_path = set()
        data = json.loads(Path(job["geometry"]).read_bytes())
        self.nodes = data["nodes"]
        self.goal_nodes = job["activity_nodes"]
        self.graph = defaultdict(list)
        self.distances = {}
        for row in data["links"]:
            route = row["id"]
            if route in job["closed_links"]:
                continue
            a, b = sorted((row["a"], row["b"]), key=lambda name: self.nodes[name][2])
            length = sqrt(sum((p-q)**2 for p,q in zip(self.nodes[a], self.nodes[b])))
            if route == "main_slope":
                self.entrance = (a, b)
                continue
            self.graph[a].append((b, length))
            self.graph[b].append((a, length))
            if route in alternatives:
                self.ends[route] = (a, b)
                self.choices[route] = (self._portal(project, a), self._portal(project, b), length)

    def _portal(self, project, node):
        x, y, z = self.nodes[node]
        name = "ControlDetour_" + node
        corners = [self.mm.Vec2d(x+dx, y+dy) for dx,dy in ((-.5,-.5),(.5,-.5),(.5,.5),(-.5,.5))]
        portal = project.create_portal(name, self.mm.MeshGeometry.create_flat_polygon(z, corners))
        portal.set_visible(False)
        self.ports[name] = portal.get_id()
        center = self.mm.Vec3d(x, z, y)
        return portal.get_id(), center, project.get_floor("floor_"+node).get_id()

    def _distance(self, start, end):
        if start not in self.distances:
            frontier = [(0, start)]
            distances = {}
            while frontier:
                cost, current = heappop(frontier)
                if current not in distances:
                    distances[current] = cost
                    for neighbour, length in self.graph[current]:
                        if neighbour not in distances:
                            heappush(frontier, (cost+length, neighbour))
            self.distances[start] = distances
        return self.distances[start].get(end, float("inf"))

    def _graph_cost(self, route, uphill, point, original_goal, crossing_m):
        side = 0 if uphill else 1
        source = self.entrance[side]
        near, far = self.ends[route][side], self.ends[route][1-side]
        goal_node = self.goal_nodes.get(original_goal, original_goal)
        current = (point.get_x(), point.get_z(), point.get_y())
        approach = sqrt(sum((p-q)**2 for p,q in zip(self.nodes[source], current)))
        return approach + self._distance(source, near) + crossing_m + self._distance(far, goal_node)

    @staticmethod
    def _sdk_cost(sim, agent, near, far, goal, crossing_m):
        target, point, floor = far
        at, floor_at = agent.get_position(), agent.get_current_floor_id()
        if not sim.exists_path_to(near[0], at, floor_at) or not sim.exists_path_to(goal, point, floor):
            return float("inf")
        return (sim.get_distance_along_path_to(near[0], at, floor_at) + crossing_m
                + sim.get_distance_along_path_to(goal, point, floor))

    def redirect(self, sim, frame, aid, agent, row, uphill):
        if aid in self.orders or not agent.has_current_goal():
            return
        goal = agent.get_current_goal_id()
        destination = self.ports[row["destination"]]
        activity = self.ports.get(row["activity"])
        if goal != destination and goal != activity:
            return
        original_goal = row["destination"] if goal == destination else row["activity"]
        options = {}
        ordered = {}
        for route, (south, north, crossing_m) in self.choices.items():
            near, far = (south, north) if uphill else (north, south)
            if self.mode == "graph":
                distance = self._graph_cost(route, uphill, agent.get_position(), original_goal, crossing_m)
            else:
                distance = self._sdk_cost(sim, agent, near, far, goal, crossing_m)
            if isfinite(distance) and distance >= crossing_m:
                options[route] = distance
                ordered[route] = (near[0], far[0])
        if not options:
            self.no_path.add(aid)
            return
        route = min(options, key=lambda name: (options[name], name))
        near, far = ordered[route]
        agent.clear_tasks()
        agent.add_task_as_active(self.mm.SeekPortalTask(near, True))
        agent.add_task_as_last(self.mm.SeekPortalTask(far, True))
        agent.add_task_as_last(self.mm.SeekPortalTask(goal, True))
        if goal == destination:
            agent.add_task_as_last(self.mm.ExitTask())
        self.orders[aid] = {"frame": frame, "roster_id": row["roster_index"],
                            "route": route, "candidate_lengths_m": options,
                            "restored_goal": original_goal}

    def receipt(self):
        return {"strategy": self.mode, "orders": list(self.orders.values()),
                "agents_without_legal_path": len(self.no_path)}
