"""Frozen Qinhuai geometry, OD audits and paired Track B arrivals."""

from collections import defaultdict
from math import dist, isfinite

from .lkf_control_geometry import midpoint
from .lkf_scene import Network, _arrivals, blocked_directions, random_stream
from .urban_control_geometry import footprint
from .urban_geometry import compile_scene, floor_mesh

BRIDGES = {"wende": "wende_deck_n", "wenyuan": "wenyuan_deck_n", "pingjiang": "pingjiang_bridge"}
SIGNS = ("wende_top", "wenyuan_top", "pingjiang_s_abutment", "pingjiang_n_abutment")


class RiverNetwork(Network):
    """Use the surveyed centreline nodes even within the single native forecourt."""

    def __init__(self, geometry):
        self.adjacent, self.length, self.floor = defaultdict(list), {}, {}
        xyz = geometry["nodes"]
        merged = geometry["public_surfaces"][0]
        self.floor.update({n: n for n in xyz})
        for link in geometry["links"]:
            a, b, edge = link["a"], link["b"], link["id"]
            if edge in merged["merge_links"]:
                self.floor[a] = self.floor[b] = merged["node"]
            points = [xyz[a], *link.get("via", ()), xyz[b]]
            cost = self.length[edge] = sum(dist(i, j) for i, j in zip(points, points[1:]))
            self.adjacent[a].append((b, edge, "a_to_b", cost))
            self.adjacent[b].append((a, edge, "b_to_a", cost))

    def tables(self, action, targets):
        result = {}
        allowed = tuple(sorted(blocked_directions(action).items()))
        for phase, rules in (("free", ()), ("directed", allowed)):
            table = {}
            for start in sorted(set(self.floor.values())):
                table[start] = {}
                for goal in sorted(targets):
                    _, edges, nodes = self.path(start, goal, rules)
                    # Link markers inside the merged plaza aren't native connections.
                    table[start][goal] = next(((e, self.floor[n]) for e, n in zip(edges, nodes)
                                               if self.floor[n] != start), (None, None))
            result[phase] = table
        return result

    def audit(self, scene):
        rows = {}
        for r in scene["routes"]:
            nodes = [n for n in (r["origin"], r["activity"], r["destination"]) if n]
            def itinerary(closed):
                legs = [self.path(a, b, closed=closed) for a, b in zip(nodes, nodes[1:])]
                return sum(l[0] for l in legs), [e for l in legs for e in l[1]]
            length, edges = itinerary(())
            info = rows[r["id"]] = dict(open_m=length, open_edges=edges)
            if not r["bridge"]:
                info["purpose"] = "pre_issue_photo" if r["activity"] == "wende_top" else "same_bank"
                continue
            deck = BRIDGES[r["bridge"]]
            bypass, other = itinerary((deck,))
            if deck not in edges or bypass <= length or len(edges) != len(set(edges)):
                raise ValueError("No positive simple bridge detour: " + r["id"])
            # Check both the upstream forks and the distance to the deck.
            for action in scene["actions"]:
                rules = tuple(sorted(blocked_directions(action).items()))
                directed = [self.path(a, b, rules) for a, b in zip(nodes, nodes[1:])]
                path = [e for travel in directed for e in travel[1]]
                info.setdefault("directed_m", {})[action["id"]] = sum(x[0] for x in directed)
                if "sign_inset_m" in scene:
                    # Two successive external links must never form an immediate U turn.
                    physical = [e for e in path if e not in ("square_forecourt", "square_access_e",
                                "gongyuan_weststreet_low", "gongyuan_corner", "gongyuan_centre")]
                    if any(x == y for x, y in zip(physical, physical[1:])):
                        raise ValueError("Immediate reverse at a native fork: " + r["id"])
            approach = sum(self.length[e] for e in edges[:edges.index(deck)])
            latest = scene["control_duration_s"] - max(120, approach / scene["walk_m_s"] + 30 + r["dwell_s"])
            if r["stop_s"] > latest:
                raise ValueError("Arrival tail reaches the bridge after release: " + r["id"])
            info.update(closed_m=bypass, detour_m=bypass-length, closed_edges=other,
                        approach_m=approach, latest_stop_s=latest)
        return rows


def compile_layout(scene, geometry, network):
    parts = compile_scene(geometry)[0]["pieces"]
    floors = {p["id"][6:]: p for p in parts if p["role"] == "floor"}
    links = {e["id"]: e for e in geometry["links"]}
    targets = {r["destination"] for r in scene["routes"]}
    visits = {r["activity"] for r in scene["routes"] if r["activity"]}
    portals, endpoints, lines = {}, {}, {}
    for p in parts:
        if p["role"] == "route":
            k = p["id"][6:]
            endpoints[k] = dict(nodes=[network.floor[links[k][d]] for d in ("a", "b")],
                                midpoints=[midpoint(line) for line in p["goals"]])
            lines[k] = [midpoint([a[:2], b[:2]]) for a, b in zip(p["goals"][0], reversed(p["goals"][1]))]
        elif p["role"] in ("portal", "test_portal"):
            node = p["node"]
            if p["role"] == "test_portal" and node not in visits and node not in SIGNS:
                continue
            vertices = p["geometry"]["vertices"]
            key = "wp:" + node if node in SIGNS else node
            portals[key] = dict(id=p["id"], node=node, geometry=p["geometry"],
                                xy=[sum(axis)/len(vertices) for axis in zip(*vertices)][:2])
            if node in SIGNS and "sign_inset_m" in scene:
                # Signing the whole usable landing avoids an artificial point queue.
                if node in visits:
                    portals[node] = portals[key]
                strip = footprint(floors[node]["geometry"]).buffer(-scene["sign_inset_m"])
                if strip.is_empty or strip.geom_type != "Polygon" or strip.area < 2:
                    raise ValueError("Invalid bridge waypoint surface")
                portals[key] = dict(id="sign_"+node, node=node,
                                    geometry=floor_mesh(strip, geometry["nodes"][node][2]))
    external = sorted(p["node"] for p in geometry["portals"])
    for r in scene["routes"]:
        if (r["origin"] not in external or r["destination"] not in external or
                r["activity"] in external or not -scene["issue_s"] <= r["start_s"] < r["stop_s"] or
                r["stop_s"] > scene["control_duration_s"] - 120):
            raise ValueError("Invalid exterior route or arrival window")
    sensors = [dict(id=k, ref="route_" + k, public=group == "public", line=lines[k])
               for group in ("public", "verification") for k in scene["observations"][group]]
    return dict(portals=portals, endpoints=endpoints, external_nodes=external, sensors=sensors,
                routing={a["id"]: network.tables(a, targets | visits) for a in scene["actions"]})


def population(scene, seed, state):
    if set(state) != {"south_share", "crossing_people_min"} or any(
            type(v) not in (int, float) or not isfinite(v) for v in state.values()):
        raise ValueError("Invalid Fuzimiao state")
    share, rate = state["south_share"], state["crossing_people_min"]
    if not 0 < share < 1 or not 0 < rate <= 500:
        raise ValueError("Both continuous directions must be present")
    rates = {"south": share*rate, "north": (1-share)*rate}
    fps, issue = scene["fps"], scene["issue_s"]
    roster = []
    for r in scene["routes"]:
        rng = random_stream(seed, "fzm", r["id"])
        arrivals = list(_arrivals(rng, issue+r["start_s"], issue+r["stop_s"], rates.get(r["rate"], r["rate"]), fps))
        if r["rate"] in rates and len(arrivals) < 2:
            raise ValueError("Missing sustained river arrivals")
        for frame in arrivals:
            roster.append(dict(route=r["id"], origin=r["origin"], destination=r["destination"],
                               activity=r["activity"], dwell_frames=r["dwell_s"]*fps,
                               initial=False, arrival_frame=frame))
    roster.sort(key=lambda row: (row["arrival_frame"], row["route"]))
    for index, row in enumerate(roster):
        row["roster_index"] = index
    return {"roster": roster, "resident_release_frames": {}}
