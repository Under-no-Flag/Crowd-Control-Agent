"""Compile LKF control surfaces against the frozen v3 native mesh and footprints."""

from math import dist

from shapely.geometry import LineString, Point, Polygon, mapping
from shapely.ops import unary_union

from .urban_control_geometry import footprint
from .urban_geometry import compile_scene, floor_mesh, polygons

OVERLAP_M2 = 1e-5
GOAL_CLEARANCE_M = .21
RESERVE = "lkf_reserve"
RESERVE_LINKS = ("lkf_res_in", "lkf_res_out")


def midpoint(line):
    return tuple((a + b) / 2 for a, b in zip(*line, strict=True))


def _shape(points):
    polygon = Polygon(points)
    if not polygon.is_valid or polygon.area <= 0:
        raise ValueError("Invalid LKF control polygon")
    return polygon


def _check_clearance(shape, obstacles, label):
    overlap = shape.intersection(obstacles).area
    if overlap > OVERLAP_M2:
        raise ValueError(f"{label} overlaps obstacles by {overlap:.8f} m²")
    return overlap


def compile_layout(geometry, layout):
    """The only permitted connector overlaps are their two native landing tabs."""
    compiled, _ = compile_scene(geometry)
    parts = [p for p in compiled["pieces"] if p["role"] in {"floor", "route", "portal"}]
    surfaces = {p["id"]: footprint(p.get("native_geometry", p["geometry"]))
                for p in parts if p["role"] != "portal"}
    masks = {p["id"]: footprint(p["geometry"]) for p in parts if p["role"] != "portal"}
    buildings = unary_union([_shape(b["polygon"]) for b in geometry["buildings"]])
    reserve = _shape(layout["reserve"]["polygon"])
    walkable = unary_union(list(surfaces.values()))
    audit = {"reserve_area_m2": reserve.area, "buildings_checked": len(geometry["buildings"]),
             "reserve_building_overlap_m2": _check_clearance(reserve, buildings, RESERVE),
             "reserve_walk_overlap_m2": _check_clearance(reserve, walkable, RESERVE),
             "reserve_building_clearance_m": reserve.distance(buildings), "connectors": {}}
    levels = {**{n: xyz[2] for n, xyz in geometry["nodes"].items()}, RESERVE: layout["reserve"]["z_m"]}
    surfaces["floor_" + RESERVE] = masks["floor_" + RESERVE] = reserve
    extra = [{"id": "floor_" + RESERVE, "role": "floor",
              "geometry": floor_mesh(reserve, levels[RESERVE])}]
    if list(layout["reserve_links"]) != list(RESERVE_LINKS):
        raise ValueError("Require the ordered LKF reserve entry and discharge")
    links = [dict(e) for e in geometry["links"]]
    for name, row in layout["reserve_links"].items():
        a, b = row["a"], row["b"]
        floors = {"floor_" + a, "floor_" + b}
        if len(floors) != 2 or "floor_" + RESERVE not in floors:
            raise ValueError("Invalid reserve connector endpoints")
        goals = [[(*xy, levels[node] + .12) for xy in end]
                 for node, end in zip((a, b), row["goals_xy"], strict=True)]
        for node, end in zip((a, b), goals, strict=True):
            line = LineString([p[:2] for p in end])
            if not surfaces["floor_" + node].buffer(-GOAL_CLEARANCE_M).contains(line):
                raise ValueError(f"{name} goal does not lie inside floor_{node}")
        shape = _shape([point[:2] for end in goals for point in end])
        audit["connectors"][name] = {
            "area_m2": shape.area,
            "building_overlap_m2": _check_clearance(shape, buildings, name),
            "walk_overlap_excluding_landing_tabs_m2": _check_clearance(
                shape, unary_union([v for k, v in surfaces.items() if k not in floors]), name),
            "landing_tab_areas_m2": {k: shape.intersection(surfaces[k]).area for k in sorted(floors)},
        }
        extra.append({"id": "route_" + name, "role": "route", "goals": goals,
                      "native_kind": "link" if levels[a] == levels[b] else "ramp",
                      "geometry": {"vertices": [p for end in goals for p in end],
                                   "faces": [[0, 1, 2], [0, 2, 3]]}})
        links.append({"id": name, "a": a, "b": b, "width": min(dist(*end) for end in goals), "zone": "B"})
        masks["route_" + name] = shape
    if [(e["a"], e["b"]) for e in links[-2:]] != [
            ("stanley_diag", RESERVE), (RESERVE, "wellington_diag")]:
        raise ValueError("Reserve must connect the North approach to Wellington")
    if masks["route_" + RESERVE_LINKS[0]].intersection(masks["route_" + RESERVE_LINKS[1]]).area > OVERLAP_M2:
        raise ValueError("Reserve connectors overlap")

    # Actual footprint clipped to the surveyed band, and a finite signed tail.
    queues = {}
    for name, row in layout["queue_areas"].items():
        physical = unary_union([masks[k] for k in row["objects"]])
        region = physical.intersection(_shape(row["polygon"]))
        line = LineString(row["tail_line"])
        signed = signed_side(row["tail_line"], row["upstream_point"])
        if region.is_empty or line.length == 0 or region.intersection(line).length < 1 or abs(signed) < .01:
            raise ValueError(f"Invalid signed tail for queue {name}")
        queues[name] = {**row, "clip": mapping(region), "walkable_area_m2": region.area,
                        "upstream_sign": 1 if signed > 0 else -1}

    support_shapes = {}
    for collection, role in (("activities", "visit"), ("residents", "resident")):
        for name, row in layout[collection].items():
            node = row["node"]
            clipped = masks["floor_" + node].buffer(-.22).intersection(_shape(row["clip"]))
            shape = max(polygons(clipped), key=lambda p: p.area, default=Polygon())
            if shape.area < (3 if role == "visit" else .5):
                raise ValueError(f"Inadequate frontage {name}: {shape.area:.3f} m² ({shape.geom_type})")
            if any(shape.intersection(s).area > OVERLAP_M2 for s in support_shapes.values()):
                raise ValueError(f"Overlapping frontage {name}")
            if any(shape.intersection(footprint(p["geometry"])).area > OVERLAP_M2
                   for p in parts if p["role"] == "portal"):
                raise ValueError("Resident/activity frontage overlaps external portal")
            support_shapes[name] = shape
            extra.append({"id": "lkf_" + role + "_" + name, "role": role, "node": node, "key": name,
                          "geometry": floor_mesh(shape, levels[node]),
                          "area_m2": shape.area, "xy": list(shape.representative_point().coords[0])})
    for node, z in levels.items():
        floor = masks["floor_" + node]
        shape = floor.buffer(-.45)
        if node == RESERVE:
            # Complete the reserve waypoint near its discharge, across the
            # strip rather than at one coordinate or at the inlet.
            outlet = LineString(layout["reserve_links"]["lkf_res_out"]["goals_xy"][0])
            shape = shape.intersection(outlet.buffer(5))
        elif shape.area < 3:
            safe = floor.buffer(-.22)
            point = Point(geometry["nodes"][node][:2])
            if not safe.covers(point):
                point = safe.representative_point()
            shape = safe.intersection(point.buffer(1.2))
        shape = max(polygons(shape), key=lambda p: p.area, default=Polygon())
        if shape.area <= .2 or not floor.contains_properly(shape):
            raise ValueError(f"Missing internal routing goal for {node}")
        extra.append({"id": "lkf_wp_" + node, "role": "waypoint", "node": node,
                      "xy": list(shape.representative_point().coords[0]), "geometry": floor_mesh(shape, z)})

    # a/b are the actual compiled landing midpoint coordinates, not guessed
    # cardinal directions. Ensure each midpoint is nearer its own node.
    by_id = {p["id"]: p for p in [*parts, *extra]}
    endpoints = {}
    for edge in links:
        part = by_id["route_" + edge["id"]]
        points = [midpoint(line) for line in part["goals"]]
        for k, goal in zip(("a", "b"), part["goals"], strict=True):
            if not masks["floor_" + edge[k]].contains(LineString([p[:2] for p in goal])):
                raise ValueError(f"Reversed or displaced compiled goals on {edge['id']}")
        endpoints[edge["id"]] = {"nodes": [edge["a"], edge["b"]], "midpoints": points}
    return {"id": layout["id"], "base_parts": parts, "extra_parts": extra, "links": links,
            "endpoints": endpoints, "queues": queues, "reserve_audit": audit,
            "masks": {k: mapping(v) for k, v in masks.items()}}


def signed_side(line, point):
    (ax, ay), (bx, by) = line
    return (bx - ax) * (point[1] - ay) - (by - ay) * (point[0] - ax)

