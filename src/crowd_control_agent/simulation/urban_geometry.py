"""Compile georeferenced street drawings into partitioned pedestrian meshes."""
import argparse
from collections import defaultdict
import heapq
import json
from math import atan, degrees, hypot, isfinite
from pathlib import Path
import re

from pyproj import CRS, Transformer
from shapely import constrained_delaunay_triangles, orient_polygons, set_precision, transform, union_all
from shapely.geometry import LineString, Point, Polygon, mapping

GRID = 0.00001
LANDING = 0.41


def write(path, payload):
    path.write_text(json.dumps(payload, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


def polygons(shape):
    if shape.is_empty:
        return
    if shape.geom_type == "Polygon":
        yield orient_polygons(shape)
    elif hasattr(shape, "geoms"):
        for part in shape.geoms:
            yield from polygons(part)


def mesh(triangles):
    vertices, indexes, faces = [], {}, []
    for triangle in triangles:
        face = []
        for vertex in triangle:
            key = tuple(round(v, 6) for v in vertex)
            if key not in indexes:
                indexes[key] = len(vertices)
                vertices.append(key)
            face.append(indexes[key])
        if len(set(face)) != 3:
            raise ValueError(f"Collapsed face: {triangle}")
        faces.append(face)
    return {"vertices": vertices, "faces": faces}


def floor_mesh(polygon, z):
    triangles = orient_polygons(constrained_delaunay_triangles(polygon))
    return mesh([[(x, y, z) for x, y in list(tri.exterior.coords)[:3]] for tri in triangles.geoms])


def prism(polygon, low, high):
    top = floor_mesh(polygon, high)
    side = []
    for ring in [polygon.exterior, *polygon.interiors]:
        points = list(ring.coords)
        for (x, y), (u, v) in zip(points, points[1:]):
            a, b = (x, y, low), (u, v, low)
            c, d = (u, v, high), (x, y, high)
            side.extend([(a, b, c), (a, c, d)])
    cap = [[top["vertices"][i] for i in face] for face in top["faces"]]
    bottom = [[(x, y, low) for x, y, _ in tri[::-1]] for tri in cap]
    return mesh(cap + side + bottom)


class Street:
    def __init__(self, row, nodes, public_edge=None):
        self.row = row
        self.id, self.a, self.b = (row[key] for key in ("id", "a", "b"))
        self.start, self.end = nodes[self.a], nodes[self.b]
        dx, dy = (self.end[i] - self.start[i] for i in range(2))
        self.length = hypot(dx, dy)
        if self.length < 1.2 or self.a == self.b:
            raise ValueError(f"{self.id}: zero or very short connector")
        self.ux, self.uy = dx / self.length, dy / self.length
        self.stations = row.get("stations", [(0, row["width"]), (1, row.get("width_end", row["width"]))])
        if (self.stations[0][0] != 0 or self.stations[-1][0] != 1
                or any(a[0] >= b[0] for a, b in zip(self.stations, self.stations[1:]))
                or any(not isfinite(w) or w <= 0.75 for _, w in self.stations)):
            raise ValueError(f"{self.id}: invalid width stations")
        if not .20 <= row.get("goal_inset", .31) <= .5:
            raise ValueError(f"{self.id}: invalid goal line inset")
        self.cut = {self.a: 0.0, self.b: 0.0}
        self.line = LineString([self.start[:2], self.end[:2]])
        self.public_edge = public_edge
        self.side_stations = public_edge["stations"] if public_edge else ()
        if public_edge and (len(self.side_stations) < 2
                            or self.side_stations[0][0] != 0
                            or self.side_stations[-1][0] != 1
                            or any(a[0] >= b[0] for a, b in zip(self.side_stations, self.side_stations[1:]))
                            or any(not isfinite(v) or v < 0 for _, left, right in self.side_stations
                                   for v in (left, right))):
            raise ValueError(f"{self.id}: invalid public street-edge stations")
        self.footprint = self.strip(0, self.length)

    def width(self, d):
        f = d / self.length
        for (a, wa), (b, wb) in zip(self.stations, self.stations[1:]):
            if f <= b + 1e-10:
                return wa + (wb - wa) * (f - a) / (b - a)
        return self.stations[-1][1]

    def public_extra(self, d):
        if not self.side_stations:
            return 0.0, 0.0
        f = min(1.0, max(0.0, d/self.length))
        for (a, left_a, right_a), (b, left_b, right_b) in zip(self.side_stations, self.side_stations[1:]):
            if f <= b:
                ratio = (f-a)/(b-a)
                return left_a + (left_b-left_a)*ratio, right_a + (right_b-right_a)*ratio
        return self.side_stations[-1][1:]

    def section(self, d, z=0, *, public=True):
        x, y = self.start[0] + self.ux*d, self.start[1] + self.uy*d
        w = self.width(d) / 2
        left, right = self.public_extra(d) if public else (0.0, 0.0)
        return [(x-self.uy*(w+left), y+self.ux*(w+left), z),
                (x+self.uy*(w+right), y-self.ux*(w+right), z)]

    def distances(self, a, b, *, public=True):
        fractions = {station[0] for station in self.stations[1:-1]}
        if public:
            fractions.update(station[0] for station in self.side_stations[1:-1])
        # Station coordinates that coincide with a landing split share one edge.
        return [a, *(f*self.length for f in sorted(fractions) if a+1e-6 < f*self.length < b-1e-6), b]

    def strip(self, a, b, *, public=True):
        sections = [self.section(d, public=public) for d in self.distances(a, b, public=public)]
        ring = [line[1][:2] for line in sections] + [line[0][:2] for line in reversed(sections)]
        return set_precision(Polygon(ring), GRID)

    def distance_at(self, x, y, node):
        d = (x-self.start[0])*self.ux + (y-self.start[1])*self.uy
        return d if node == self.a else self.length-d

    def surface(self, a, b, *, landing=0.0, lift=0.0):
        first, last = self.start[2], self.end[2]
        breaks = sorted(set(self.distances(a-landing, b+landing) + [a, b]))
        sections = [self.section(d, first + (last-first)*min(1, max(0, (d-a)/(b-a))) + lift)
                    for d in breaks]
        if landing:
            for i in (0, -1):
                p, q = sections[i]
                inset = min(self.row.get("goal_inset", .31), self.width(breaks[i])*.22)
                sections[i] = [(p[0]+self.uy*inset, p[1]-self.ux*inset, p[2]),
                               (q[0]-self.uy*inset, q[1]+self.ux*inset, q[2])]
        triangles = []
        for (p, q), (r, s) in zip(sections, sections[1:]):
            triangles.extend([(p, q, s), (p, s, r)])
        return mesh(triangles), [sections[0][::-1], sections[-1]]


def route(streets, start, end, closed):
    graph = defaultdict(list)
    for street in streets:
        if street.id not in closed:
            distance = hypot(street.length, street.end[2]-street.start[2])
            graph[street.a].append((street.b, distance, street.id))
            graph[street.b].append((street.a, distance, street.id))
    queue, seen = [(0, start, [])], set()
    while queue:
        distance, node, path = heapq.heappop(queue)
        if node == end:
            return distance, path
        if node not in seen:
            seen.add(node)
            for other, cost, key in graph[node]:
                if other not in seen:
                    heapq.heappush(queue, (distance+cost, other, path+[key]))
    raise ValueError(f"No route from {start} to {end} with {closed} closed")


def fixed_context(data, clearance):
    features = [Polygon(row["polygon"]) for category in ("water", "buildings")
                for row in data.get(category, [])]
    if clearance:
        features = [shape.buffer(clearance) for shape in features]
    return union_all(features, grid_size=GRID)


def public_street_edges(data, streets):
    active = [street for street in streets if street.public_edge]
    if not active:
        return []
    fixed = fixed_context(data, 0.0)
    changes = []
    for street in active:
        row = street.public_edge
        added = street.footprint.difference(street.strip(0, street.length, public=False), grid_size=GRID)
        conflict = fixed.intersection(added, grid_size=GRID).area
        if conflict > .02:
            raise ValueError(f"Public street edge {row['id']} overlaps mapped building/water by {conflict:.3f} m²")
        if added.area <= .02:
            raise ValueError(f"Public street edge {row['id']} has zero added area")
        changes.append((added, {"role": "public_edge", "id": row["id"], "name": row["name"],
                                "zone": row["zone"], "link": street.id,
                                "profile_area_m2": round(added.area, 3)}))
    return changes


def open_space_floors(data, streets, junctions, cores):
    """Attach verified outdoor polygons to their own same-level native floor."""
    rows = data.get("public_surfaces", [])
    owner = {node: node for node in junctions}
    if not rows:
        return junctions, owner, set(), []
    street_by_id = {street.id: street for street in streets}
    closed = {link for check in data.get("checks", []) for link in check.get("closed", [])}
    absorbed = {}
    for row in rows:
        node = row["node"]
        if node not in owner or owner[node] != node:
            raise ValueError(f"Public surface must name an existing owner floor: {row}")
        pending = set(row.get("merge_links", []))
        found = {node}
        while pending:
            adjacent = {key for key in pending
                        if found & {street_by_id[key].a, street_by_id[key].b}}
            if not adjacent:
                raise ValueError(f"{row['id']}: disconnected same-level plaza links {pending}")
            for key in adjacent:
                street = street_by_id[key]
                if (key in closed or key in absorbed or street.row.get("kind") in {"ramp", "bridge"}
                        or street.start[2] != street.end[2]
                        or street.start[2] != data["nodes"][node][2]):
                    raise ValueError(f"{row['id']}: invalid absorbed link {key}")
                absorbed[key] = node
                found.update((street.a, street.b))
            pending -= adjacent
        for other in found:
            if owner[other] not in {node, other}:
                raise ValueError(f"{other}: assigned to two public floor groups")
            owner[other] = node

    original = defaultdict(list)
    for node, shape in junctions.items():
        original[owner[node]].append(shape)
    for key, node in absorbed.items():
        original[node].append(cores[key])
    groups, merged_owners = {}, set()
    for node, parts in original.items():
        polygon = union_all(parts, grid_size=GRID)
        if len(parts) > 1:
            merged_owners.add(node)
            tolerance = GRID*4
            polygon = polygon.buffer(tolerance, join_style="mitre").buffer(-tolerance, join_style="mitre")
            polygon = polygon.simplify(.002, preserve_topology=True)
            polygon = union_all([Polygon(part.exterior, [ring for ring in part.interiors
                                  if Polygon(ring).area > .001]) for part in polygons(polygon)], grid_size=GRID)
        shapes = list(polygons(set_precision(polygon, GRID)))
        if len(shapes) != 1:
            raise ValueError(f"Public floor group {node} is disconnected")
        groups[node] = shapes[0]

    fixed = fixed_context(data, .13)
    unchanged_routes = union_all([shape for key, shape in cores.items() if key not in absorbed],
                                 grid_size=GRID)
    changes = []
    ids = set()
    for row in rows:
        key, node = row["id"], row["node"]
        if key in ids or not re.fullmatch(r"[A-Za-z][A-Za-z0-9_]*", key):
            raise ValueError(f"Invalid public surface ID {key}")
        ids.add(key)
        requested = Polygon(row["polygon"])
        if not requested.is_valid:
            raise ValueError(f"{key}: invalid outdoor footprint")
        base = groups[node]
        # Preserve goal-line-controlled transitions and keep extensions clear of
        # other floors, the remaining routes and physical obstructions.
        foreign = union_all([unchanged_routes, *(g for n, g in groups.items() if n != node)],
                            grid_size=GRID)
        available = requested.difference(fixed.union(foreign.buffer(.055)))
        available = available.buffer(-.025).buffer(.025).simplify(.012, preserve_topology=True)
        attached = [shape for shape in polygons(available)
                    if shape.area > .5 and shape.intersection(base).area > .03]
        if not attached:
            raise ValueError(f"{key}: outdoor footprint has no usable connection to {node}")
        joined = union_all([base, *attached], grid_size=GRID)
        if node in merged_owners:
            # Separate coincident interfaces below one millimetre. Native goal
            # lines still land on the receiving surface by the full overlap tab.
            joined = joined.simplify(.001, preserve_topology=True).difference(foreign.buffer(.00032))
            joined = set_precision(joined.simplify(.00012, preserve_topology=True), GRID)
        combined = list(polygons(joined))
        if len(combined) != 1:
            raise ValueError(f"{key}: addition disconnected from {node}")
        groups[node] = combined[0]
        added = combined[0].difference(base, grid_size=GRID)
        if added.area < 1:
            raise ValueError(f"{key}: less than 1 m² of additional connected outdoor floor")
        changes.append((added, {"role": "public_surface", "id": key, "name": row["name"],
                                "floor": node, "zone": row["zone"],
                                "source_area_m2": round(requested.area, 3),
                                "added_area_m2": round(added.area, 3),
                                "merged_links": row.get("merge_links", [])}))
    return groups, owner, set(absorbed), changes


def compile_scene(data):
    nodes = data["nodes"]
    crs = CRS.from_epsg(data["epsg"])
    if not crs.is_projected or any(a.unit_name != "metre" for a in crs.axis_info):
        raise ValueError("Scene CRS must be projected in metres")
    xy = Transformer.from_crs(4326, crs, always_xy=True).transform(*data["origin_wgs84"])
    to_gps = Transformer.from_crs(crs, 4326, always_xy=True)
    source_extent = crs.area_of_use.bounds
    lon, lat = data["origin_wgs84"]
    if not (source_extent[0] <= lon <= source_extent[2] and source_extent[1] <= lat <= source_extent[3]):
        raise ValueError("Origin outside CRS area of use")
    public_edges = {row["link"]: row for row in data.get("public_edges", [])}
    if (len(public_edges) != len(data.get("public_edges", []))
            or len({row["id"] for row in public_edges.values()}) != len(public_edges)):
        raise ValueError("Duplicate public street-edge link or ID")
    streets = [Street(row, nodes, public_edges.get(row["id"])) for row in data["links"]]
    if not set(public_edges) <= {street.id for street in streets}:
        raise ValueError("Public street edge references an unknown link")
    if any(street.public_edge and street.row.get("kind") == "bridge" for street in streets):
        raise ValueError("Street-edge extensions must not change bridge geometry")
    public_edge_features = public_street_edges(data, streets)
    portals = {row["id"]: row for row in data["portals"]}
    if len(portals) != len(data["portals"]) or len({s.id for s in streets}) != len(streets):
        raise ValueError("Duplicate object ID")
    identifiers = [data["id"], *nodes, *portals, *(s.id for s in streets),
                   *(row["id"] for row in public_edges.values())]
    if data.get("revision"):
        identifiers.append(data["revision"])
    if any(not re.fullmatch(r"[A-Za-z][A-Za-z0-9_]*", key) for key in identifiers):
        raise ValueError("Object IDs must be safe ASCII identifiers")
    if any(len(p) != 3 or not all(isfinite(v) for v in p) for p in nodes.values()):
        raise ValueError("Invalid node coordinate")
    incident = defaultdict(list)
    for street in streets:
        incident[street.a].append(street)
        incident[street.b].append(street)
    if set(nodes) != set(incident):
        raise ValueError("Isolated node")
    radii = {node: .26 for node in nodes}
    for portal in portals.values():
        node = portal["node"]
        radii[node] = min(1.18, min(s.width(0 if s.a == node else s.length) for s in incident[node]) * .47)
    for street in streets:
        for node in street.cut:
            street.cut[node] = max(.73, radii[node] + .09)
    for i, first in enumerate(streets):
        for second in streets[i+1:]:
            shared = set(first.cut) & set(second.cut)
            # A non-adjacent footprint can clip a bend; the centerlines still must not cross.
            if not shared:
                if first.line.intersects(second.line):
                    raise ValueError(f"Unconnected centerline crossing: {first.id} / {second.id}")
                continue
            if len(shared) != 1:
                raise ValueError(f"Duplicate edge: {first.id} / {second.id}")
            node, = shared
            overlap = first.footprint.intersection(second.footprint, grid_size=GRID)
            for polygon in polygons(overlap):
                if polygon.area < 0.0005:
                    continue
                for street in (first, second):
                    furthest = max(street.distance_at(x, y, node) for x, y in polygon.exterior.coords)
                    street.cut[node] = max(street.cut[node], furthest + .14)
    pieces, features, junctions, cores = [], [], {}, {}
    for street in streets:
        a, b = street.cut[street.a], street.length-street.cut[street.b]
        if b-a < .62:
            raise ValueError(f"{street.id}: {street.length:.2f} m centerline leaves {b-a:.2f} m after junction cuts "
                             f"({a:.2f} m + {street.length-b:.2f} m)")
        landing = min(LANDING, a-.28, street.length-b-.28)
        # Blend and native objects share the same physical walk profile; the SDK
        # receives short level overlap tabs so goal lines project onto each floor.
        blend_mesh, _ = street.surface(a, b)
        native_mesh, goals = street.surface(a, b, landing=landing, lift=.12)
        cores[street.id] = street.strip(a, b)
        grade = abs(street.end[2]-street.start[2])/(b-a)
        pieces.append({"id": "route_"+street.id, "role": "route", "label": street.row["name"],
                       "kind": street.row.get("kind", "street"), "zone": street.row.get("zone"),
                       "geometry": blend_mesh, "native_geometry": native_mesh, "goals": goals,
                       "native_kind": "ramp" if grade > 0.0005 else "link"})
        props = {**street.row, "centerline_m": round(street.length, 3), "between_landings_m": round(b-a, 3),
                 "width_min_m": min(w for _, w in street.stations), "between_landings_grade_pct": round(grade*100, 3),
                 "between_landings_slope_deg": round(degrees(atan(grade)), 3)}
        features.append((street.line, {"role": "centerline", **props}))
        features.append((cores[street.id], {"role": "walk", **props}))

    for node, (x, y, z) in nodes.items():
        land = [Point(x, y).buffer(radii[node], quad_segs=3)]
        for street in incident[node]:
            if street.a == node:
                land.append(street.strip(0, street.cut[node]))
            else:
                land.append(street.strip(street.length-street.cut[node], street.length))
        shapes = list(polygons(union_all([set_precision(p, GRID) for p in land], grid_size=GRID)))
        if len(shapes) != 1:
            raise ValueError(f"Disconnected junction {node}")
        junctions[node] = shapes[0]
    junctions, owners, absorbed, added = open_space_floors(data, streets, junctions, cores)
    for node, shape in junctions.items():
        z = nodes[node][2]
        pieces.append({"id": "floor_"+node, "role": "floor", "label": node,
                       "geometry": floor_mesh(shape, z)})
        features.append((shape, {"role": "floor", "id": node, "z_m": z}))
    for part in pieces:
        if part["role"] == "route" and part["id"][6:] in absorbed:
            part["role"] = "route_marker"
    features = [(shape, ({**p, "role": "route_marker"} if p["role"] == "walk" and p["id"] in absorbed else p))
                for shape, p in features]
    features.extend(added)
    features.extend(public_edge_features)
    for street in streets:
        if street.id not in absorbed and owners[street.a] == owners[street.b]:
            raise ValueError(f"{street.id}: connection has both ends on a merged floor")
    walk = list(junctions.items()) + [(key, shape) for key, shape in cores.items() if key not in absorbed]
    for i, (key, geometry) in enumerate(walk):
        for other, candidate in walk[i+1:]:
            overlap = geometry.intersection(candidate, grid_size=GRID).area
            if overlap > 0.018:
                raise ValueError(f"Walk surfaces overlap {key} / {other}: {overlap:.3f} m²")
    outline = union_all([g for _, g in walk], grid_size=GRID)
    join_tolerance = .0005 if absorbed else .00008
    if len(list(polygons(outline.buffer(join_tolerance)))) != 1:
        raise ValueError("Disconnected outline")
    for street in streets:
        for node, line in zip((street.a, street.b), next(p for p in pieces if p["id"] == "route_"+street.id)["goals"]):
            goal = LineString([point[:2] for point in line])
            if street.id in absorbed:
                continue
            floor = junctions[owners[node]]
            clearance = goal.distance(floor.boundary)
            if not floor.contains(goal) or clearance < .201:
                raise ValueError(f"Native goal for {street.id} at {node}: {clearance:.3f} m boundary clearance")

    for key, row in portals.items():
        node = row["node"]
        x, y, z = nodes[node]
        polygon = Point(x, y).buffer(radii[node]*.78, quad_segs=2)
        pieces.append({"id": "portal_"+key, "role": "portal", "label": row["name"],
                       "node": node, "geometry": floor_mesh(polygon, z)})
        features.append((Point(x, y), {"role": "portal", "z_m": z, **row}))
    for index, node in enumerate(nodes):
        if node not in {row["node"] for row in portals.values()}:
            x, y, z = nodes[node]
            landing = junctions[owners[node]]
            point = Point(x, y)
            r = min(.7, point.distance(landing.boundary)*.9)
            polygon = point.buffer(r, quad_segs=2)
            pieces.append({"id": "test_"+node, "role": "test_portal", "label": node,
                           "node": node, "geometry": floor_mesh(polygon, z)})
        if index:
            route(streets, next(iter(nodes)), node, set())

    for row in data.get("buildings", []):
        source = Polygon(row["polygon"])
        if not source.is_valid:
            raise ValueError(f"Invalid building {row['id']}")
        clipped = source.difference(outline.buffer(.12))
        for i, shape in enumerate(polygons(clipped)):
            if shape.area < 2.5 or shape.minimum_clearance < GRID:
                continue
            center = shape.representative_point()
            closest = min(streets, key=lambda s: s.line.distance(center))
            level = closest.line.project(center)/closest.length
            ground = closest.start[2] + level*(closest.end[2]-closest.start[2])
            low = min(closest.start[2], closest.end[2], ground-.25)
            pieces.append({"id": f"building_{row['id']}_{i}", "role": "building",
                           "label": row.get("name", row["id"]),
                           "geometry": prism(shape, low, ground+row["height"])})
            features.append((shape, {"role": "building", "id": row["id"], "height_m": row["height"]}))
    for row in data.get("water", []):
        shape = orient_polygons(Polygon(row["polygon"]))
        if not shape.is_valid:
            raise ValueError(f"Invalid water geometry {row['id']}")
        pieces.append({"id": "water_"+row["id"], "role": "water", "label": row["id"],
                       "geometry": prism(shape, row["z"]-.38, row["z"])})
        features.append((shape, {"role": "water", "id": row["id"], "z_m": row["z"]}))
    routes = []
    for check in data.get("checks", []):
        closed = set(check.get("closed", []))
        if not closed <= {s.id for s in streets}:
            raise ValueError(f"Unknown closed street in {check}")
        waypoints = [check["start"], *check.get("via", []), check["end"]]
        waypoints = [portals[n]["node"] if n in portals else n for n in waypoints]
        distance, path = 0.0, []
        for start, end in zip(waypoints, waypoints[1:]):
            d, edges = route(streets, start, end, closed)
            distance += d
            path.extend(edges)
        routes.append({**check, "nodes": waypoints, "length_m": round(distance, 3), "path": path})

    def georef(x, y):
        return to_gps.transform(x+xy[0], y+xy[1])

    from_gps = Transformer.from_crs(4326, crs, always_xy=True)
    for x, y, _ in nodes.values():
        point = (x, y)
        gps = to_gps.transform(xy[0]+point[0], xy[1]+point[1])
        projected = from_gps.transform(*gps)
        if hypot(projected[0]-xy[0]-point[0], projected[1]-xy[1]-point[1]) > .001:
            raise ValueError("CRS roundtrip exceeded one millimetre")
    vector = {"type": "FeatureCollection", "features": [
        {"type": "Feature", "properties": props, "geometry": mapping(transform(shape, georef, interleaved=False))}
        for shape, props in features]}
    result = {"id": data["id"], "title": data["title"], "epsg": data["epsg"],
              "origin_wgs84": data["origin_wgs84"], "origin_projected_m": xy,
              "axes": "X east, Y north, Z up; relative vertical datum",
              "bounds_xy_m": outline.bounds, "walk_area_m2": round(outline.area, 3),
              "streets": [p for _, p in features if p["role"] == "centerline"],
              "public_surface_changes": [properties for _, properties in added],
              "public_edge_changes": [properties for _, properties in public_edge_features],
              "revision": data.get("revision"),
              "checks": routes, "pieces": pieces}
    return result, vector


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("input", type=Path)
    parser.add_argument("output", type=Path)
    args = parser.parse_args()
    scene, vector = compile_scene(json.loads(args.input.read_bytes()))
    args.output.mkdir(exist_ok=True, parents=True)
    write(args.output / "meshes.json", scene)
    write(args.output / "geometry_wgs84.geojson", vector)
    write(args.output / "geometry_qa.json", {k: v for k, v in scene.items() if k != "pieces"})


if __name__ == "__main__":
    main()
