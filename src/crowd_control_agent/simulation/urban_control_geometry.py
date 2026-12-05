"""Plan and validate the additive synthetic geometry for the urban controls."""

from math import isclose

from shapely.geometry import LineString, Polygon
from shapely.ops import unary_union

from .urban_geometry import compile_scene, floor_mesh


STATION = "station_exit_1_release"
STATION_SOURCE = "STATION_QUEUE_SOURCE"
RESERVE = "BORROWED_LANE"
BORROW_LINKS = ("borrowed_west", "borrowed_east")


def footprint(geometry):
    vertices = geometry["vertices"]
    shapes = [Polygon([vertices[index][:2] for index in face]) for face in geometry["faces"]]
    return unary_union([shape for shape in shapes if shape.area > 1e-9])


def compile_layout(data, layout):
    compiled, _ = compile_scene(data)
    source = {row["id"]: footprint(row["geometry"]) for row in compiled["pieces"]
              if row["role"] in ("route", "floor", "building")}
    existing = unary_union(list(source.values()))
    parts, floors, links = [], {}, {}
    require_floors = {STATION_SOURCE, RESERVE}
    if set(layout["new_floors"]) != require_floors or set(layout["links"]) != {STATION, *BORROW_LINKS}:
        raise ValueError("The station floor, the borrowed floor and their three links must be registered")
    for node, points in layout["new_floors"].items():
        shape = Polygon(points)
        previous = unary_union([existing, *floors.values()])
        if not shape.is_valid or shape.area <= 0 or shape.intersection(previous).area > 1e-5:
            raise ValueError(f"The new floor {node} overlaps existing geometry")
        floors[node] = shape
        parts.append({"role": "floor", "id": "floor_" + node, "geometry": floor_mesh(shape, 0)})
    reserve = floors[RESERVE]
    if not isclose(reserve.bounds[3] - reserve.bounds[1], layout["borrowed_lane_width_m"], abs_tol=1e-8):
        raise ValueError("The reserve lane does not have its registered width")

    native_floors = {**source, **{"floor_" + node: shape for node, shape in floors.items()}}
    for name, row in layout["links"].items():
        x1, x2 = row["x_m"]
        south, north = row["south_y_m"], row["north_y_m"]
        if x2 - x1 < .4 or south >= north or row["south_floor"] == row["north_floor"]:
            raise ValueError(f"Invalid widths or floor pair for {name}")
        goals = [[(x1, south, .12), (x2, south, .12)], [(x2, north, .12), (x1, north, .12)]]
        shape = Polygon(goals[0] + goals[1])
        for side, goal in zip(("south", "north"), goals, strict=True):
            floor = native_floors["floor_" + row[side + "_floor"]]
            if not floor.buffer(-.22).covers(LineString([point[:2] for point in goal])):
                raise ValueError(f"The {side} goal of {name} misses its native floor")
        if any(shape.intersection(v).area > 1e-5 for k, v in source.items() if k.startswith("building_")):
            raise ValueError(f"{name} crosses a building")
        parts.append({"role": "route", "id": "route_" + name, "goals": goals,
                      "geometry": {"vertices": goals[0] + goals[1], "faces": [[0,1,2],[0,2,3]]}})
        links[name] = ["floor_" + row["south_floor"], "floor_" + row["north_floor"]]

    terminal = Polygon(layout["station_departure_portal"])
    if not floors[STATION_SOURCE].buffer(-.2).covers(terminal):
        raise ValueError("Station source portal is outside its physical floor")
    parts.append({"role": "portal", "id": "portal_synthetic_station_departure", "node": STATION_SOURCE,
                  "geometry": floor_mesh(terminal, 0)})
    transfer = layout["borrowed_transfer"]
    for name, node, x, y in transfer["waypoints"]:
        waypoint = Polygon([(x-.25, y-.25), (x+.25, y-.25), (x+.25, y+.25), (x-.25, y+.25)])
        if not native_floors["floor_" + node].buffer(-.2).covers(waypoint):
            raise ValueError(f"Borrowed-lane waypoint {name} is outside its floor")
        parts.append({"role": "control_waypoint", "id": "portal_" + name, "node": name,
                      "geometry": floor_mesh(waypoint, 0)})
    boundaries = {}
    for name, item in layout["queue_areas"].items():
        floor = native_floors["floor_" + item["floor"]]
        shape = floor.intersection(Polygon(item["polygon"]))
        line = LineString(item["spillback_line"])
        if not shape.is_valid or shape.area <= 0 or floor.intersection(line).length == 0:
            raise ValueError(f"Invalid waiting area or spillback line for {name}")
        boundaries[name] = {**item, "floor": "floor_" + item["floor"],
                            "walkable_area_m2": round(shape.area, 4),
                            "spillback_y_m": item["spillback_line"][0][1]}
    return {"id": layout["id"], "extra_pieces": parts, "connections": links, "queue_areas": boundaries,
            "borrowed_transfer": transfer,
            "borrowed_walkable_area_m2": reserve.area,
            "station_floor_area_m2": floors[STATION_SOURCE].area}
