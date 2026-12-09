"""LKF OD graph, causal roster and walking-lag validation (no native engine)."""

from collections import defaultdict
from functools import lru_cache
from hashlib import sha256
from heapq import heappop, heappush
from math import dist, floor, isfinite, sqrt
from random import Random

from .lkf_control_geometry import RESERVE, RESERVE_LINKS, footprint
from shapely.geometry import Point


FEATURES = {"core_stock_people", "core_residual_dwell_s", "entry_surge_multiplier",
            "uphill_lkf_share", "queen_lateral_multiplier"}
EXTERNAL = frozenset(("queen_east", "queen_nw", "stanley_west", "wellington_west"))


def random_stream(seed, *keys):
    """Named streams prevent future draws from perturbing any prefix draw."""
    return Random(int.from_bytes(sha256(repr((seed, *keys)).encode("ascii")).digest()[:8], "big"))


def blocked_directions(action):
    return {edge: direction for m in action["mechanisms"] if m["kind"] == "one_way"
            for edge, direction in m["allowed"].items()}


class Network:
    def __init__(self, geometry, layout):
        self.adjacent = defaultdict(list)
        self.length = {}
        locations = geometry["nodes"]
        inc = layout["endpoints"][RESERVE_LINKS[0]]["midpoints"]
        out = layout["endpoints"][RESERVE_LINKS[1]]["midpoints"]
        reserve_points = [locations["stanley_diag"], *inc, *out, locations["wellington_diag"]]
        approach = [dist(a, b) for a, b in zip(reserve_points, reserve_points[1:])]
        reserve_costs = dict(zip(RESERVE_LINKS, (sum(approach[:3]), sum(approach[3:])), strict=True))
        for e in layout["links"]:
            a, b, name = e["a"], e["b"], e["id"]
            if name in reserve_costs:
                length = reserve_costs[name]
            else:
                points = [locations[a], *e.get("via", []), locations[b]]
                length = sum(dist(x, y) for x, y in zip(points, points[1:]))
            self.length[name] = length
            self.adjacent[a].append((b, name, "a_to_b", length))
            self.adjacent[b].append((a, name, "b_to_a", length))

    @lru_cache(maxsize=1024)
    def path(self, start, end, directed=(), closed=(), allow_reserve=False):
        allowed = dict(directed)
        queue = [(0., start, (), ())]
        visited = set()
        while queue:
            length, node, edges, nodes = heappop(queue)
            if node in visited:
                continue
            visited.add(node)
            if node == end:
                return length, edges, nodes
            for target, edge, direction, cost in self.adjacent[node]:
                if (edge in closed or (edge in RESERVE_LINKS and
                        (not allow_reserve or direction != "a_to_b"))
                        or allowed.get(edge, direction) != direction):
                    continue
                heappush(queue, (length + cost, target, (*edges, edge), (*nodes, target)))
        raise ValueError(f"No legal LKF route {start} -> {end}")


def validate_network(scene, geometry, layout):
    external = {p["node"] for p in geometry["portals"]}
    supports = {p["key"]: p["node"] for p in layout["extra_parts"] if p["role"] == "resident"}
    activities = {p["key"]: p["node"] for p in layout["extra_parts"] if p["role"] == "visit"}
    if external != EXTERNAL or external & (set(supports.values()) | set(activities.values())):
        raise ValueError("External origins and activity/resident floors must be disjoint")
    network = Network(geometry, layout)
    menu = scene["actions"]
    core = set(scene["zones"]["A"]["routes"])
    audits = {}
    for route in scene["routes"]:
        origin, goal, destination = (route[k] for k in ("origin", "activity", "destination"))
        if not {origin, destination} <= external or (goal and goal not in activities):
            raise ValueError("Invalid declared LKF external route")
        stops = [origin, *([activities[goal]] if goal else []), destination]
        arms = {}
        for action in menu:
            directed = tuple(sorted(blocked_directions(action).items()))
            arms[action["id"]] = [network.path(a, b, directed) for a, b in zip(stops, stops[1:])]
        free = arms["u0"]
        if not goal and core.intersection(free[0][1]):
            raise ValueError(f"Perimeter flow {route['id']} passes through the core")
        audit = {"arms": {a: [dict(length_m=round(d, 3), links=list(e)) for d, e, _ in legs]
                          for a, legs in arms.items()},
                 "approach_m": max(legs[0][0] for legs in arms.values())}
        u4 = []
        for length, edges, nodes in arms["u4"]:
            if any(edges[i:i+2] == ("diag_n2", "diag_s1") and nodes[i] == "wellington_diag"
                   for i in range(len(edges))):
                length += sum(network.length[e] for e in RESERVE_LINKS) - network.length["diag_n2"]
                i = edges.index("diag_n2")
                edges = (*edges[:i], *RESERVE_LINKS, *edges[i+1:])
            u4.append((length, edges))
        audit["u4_with_reserve"] = [dict(length_m=round(d, 3), links=list(e)) for d, e in u4]
        audit["approach_m"] = max(audit["approach_m"], u4[0][0])
        if goal:
            # Remove each main-slope edge separately: this records the actual
            # target approach and net cost of its shortest alternative.
            detours = []
            for (a, b), (base, edges, _) in zip(zip(stops, stops[1:]), free, strict=True):
                result = {}
                for edge in sorted(core.intersection(edges)):
                    try:
                        alternative, alternate_edges, _ = network.path(a, b, closed=(edge,))
                    except ValueError:
                        result[edge] = None
                    else:
                        result[edge] = {"delta_m": round(alternative - base, 3), "links": list(alternate_edges)}
                detours.append(result)
            audit["closed_edge_detours"] = detours
        audits[route["id"]] = audit
    for row in scene["residents"]:
        for dest in row["destinations"]:
            if dest not in external:
                raise ValueError("Resident exit is not an external portal")
            for action in menu:
                network.path(supports[row["id"]], dest, tuple(sorted(blocked_directions(action).items())))
    return network, audits


def _segments(demand, routes, stage, issue, end, stop_bounds):
    for name, rows in demand[stage].items():
        if name not in routes or not isinstance(rows, list) or not rows:
            raise ValueError(f"Unknown or empty LKF demand curve: {name}")
        route = routes[name]
        lo, hi = (0, issue) if stage == "preissue" else (issue, end)
        previous = lo
        for start, stop, rate in rows:
            if not (type(start) is int and type(stop) is int and
                    max(previous, route["earliest_s"]) <= start < stop <= hi and
                    type(rate) in (float, int) and isfinite(rate) and rate >= 0):
                raise ValueError(f"Invalid {stage} demand for {name}")
            if stage == "future" and rate and name in stop_bounds and stop > stop_bounds[name]:
                raise ValueError(f"{name} stop_s={stop} exceeds walking-lag cutoff {stop_bounds[name]}")
            previous = stop
            yield route, start, stop, rate


def stop_limits(scene, audits):
    control = scene["control_assumptions"]
    end = control["issue_s"] + control["control_duration_s"]
    return {r["id"]: floor(end - audits[r["id"]]["approach_m"] / control["walking_speed_m_s"]
                           - r["dwell_s"][1] - control["recovery_margin_s"])
            for r in scene["routes"] if r["activity"] is not None}


def _arrivals(rng, start, stop, rate, fps):
    """Randomized regular arrival clock (no artificial simultaneous platoons)."""
    if rate:
        index = rng.random()
        while (t := start + index * 60 / rate) < stop:
            yield floor(t * fps)
            index += 1


def _placements(layout, seed, counts):
    """Place t=0 residents on actual non-overlapping level frontage mesh."""
    placed = []
    by_key = {p["key"]: p for p in layout["extra_parts"] if p["role"] == "resident"}
    for name, count in counts.items():
        mesh = by_key[name]["geometry"]
        area = footprint(mesh)
        rng = random_stream(seed, "support", name)
        triangles = [[mesh["vertices"][i] for i in face] for face in mesh["faces"]]
        weights = [abs((v[0]-u[0])*(w[1]-u[1]) - (v[1]-u[1])*(w[0]-u[0]))
                   for u, v, w in triangles]
        slots = []
        for u, v, w in rng.choices(triangles, weights=weights, k=3000):
            if len(slots) == count:
                break
            a, b = sqrt(rng.random()), rng.random()
            xyz = tuple((1-a)*u[i] + a*(1-b)*v[i]+a*b*w[i] for i in range(3))
            if (area.boundary.distance(Point(xyz[:2])) >= .08 and
                    all(abs(xyz[2] - q[2]) >= .8 or dist(xyz[:2], q[:2]) >= .58 for _, q in placed)):
                slots.append(xyz)
                placed.append((name, xyz))
        if len(slots) != count:
            raise ValueError(f"{name}: cannot place {count} t=0 residents on its frontage")
    return placed


def build_roster(scene, layout, demand, state, seed, limits):
    fps = scene["fps"]
    issue = scene["issue_s"]
    end = issue + scene["evaluation_window"]["after_issue_s"]
    if set(demand) != {"preissue", "future", "initial_core_people", "initial_alley_people"}:
        raise ValueError("Invalid LKF demand fields")
    if set(state) != FEATURES:
        raise ValueError("Invalid LKF latent dimensions")
    stock, n, alley = state["core_stock_people"], demand["initial_core_people"], demand["initial_alley_people"]
    if not (type(n) is int and type(alley) is int and 0 <= alley <= 3 and
            int(stock) == stock and 0 <= stock <= n <= 56):
        raise ValueError("Hidden long-dwell stock outside its t=0 placement envelope")
    routes = {r["id"]: r for r in scene["routes"]}
    residents = {r["id"]: r for r in scene["residents"]}
    core_names = ("RES_LOW", "RES_LKF", "RES_UP_CURVE", "RES_UP")
    alley_names = ("RES_WW_TURN", "RES_WW", "RES_WO")
    counts = {k: n // 4 + int(i < n % 4) for i, k in enumerate(core_names)}
    counts.update({k: int(i < alley) for i, k in enumerate(alley_names)})
    rows, releases = [], {}
    placements = _placements(layout, seed, counts)
    # Shuffle commitment order independent of the hidden stock count, so
    # larger stock extends a nested subset and still spans all frontages.
    ranks = random_stream(seed, "resident-rank").sample(range(n), k=n)
    for i, (origin, xyz) in enumerate(placements):
        rng = random_stream(seed, "resident", i)
        destinations = residents[origin]["destinations"]
        rows.append(dict(arrival_frame=0, initial=True, route=origin, origin=origin, position=list(xyz),
                         destination=rng.choice(destinations), activity=None, dwell_frames=issue*fps))
        hold = (state["core_residual_dwell_s"] * (.65 + .70 * rng.random())
                if i < n and ranks[i] < stock else 2 + 14 * rng.random())
        releases[str(i)] = (issue * fps) + round(hold * fps)

    for stage in ("preissue", "future"):
        for route, start, stop, rate in _segments(demand, routes, stage, issue, end, limits):
            name = route["id"]
            rng = random_stream(seed, stage, name, start)
            if stage == "future":
                group = route["group"]
                share = state["uphill_lkf_share"]
                factor = ({"core": state["entry_surge_multiplier"] * share / .55,
                           "return": state["entry_surge_multiplier"] * (1 - share) / .45,
                           "queen": state["queen_lateral_multiplier"], "local": 1})[group]
                rate *= factor
            for frame in _arrivals(rng, start, stop, rate, fps):
                a, b = route["dwell_s"]
                rows.append(dict(arrival_frame=frame, route=name, initial=False, origin=route["origin"],
                                 destination=route["destination"], activity=route["activity"],
                                 dwell_frames=rng.randint(a*fps, b*fps)))
    # The prefix (and its roster indices) cannot depend on future state.
    rows.sort(key=lambda r: (r["arrival_frame"], not r["initial"], r["route"] if not r["initial"] else ""))
    for index, row in enumerate(rows):
        row["roster_index"] = index
    return {"roster": rows, "resident_release_frames": releases}

