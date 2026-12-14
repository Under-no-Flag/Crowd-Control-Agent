"""Derive the v2.041 walkable overlay in MassMotion's X / elevation / Z coordinates."""
from math import dist, hypot
import shapely as s
from shapely.geometry import shape

UP, LOW, JIN, WEST, EAST = "MainPlatform", "LowerPromenade", "Landing09", "NJ_Ground", "RiverRoad"
SOUTH = "PromenadeSouth"
LEVEL = {SOUTH: .13, UP: 3.108, LOW: .13, JIN: 1.148, WEST: -1.04, EAST: -1.17}


def top(row):
    v = row["vertices"]
    h = max(p[2] for p in v)
    return s.union_all([s.Polygon([(v[i][0], -v[i][1]) for i in face]) for face in row["faces"]
                        if min(v[i][2] for i in face) > h - .005]).buffer(0)


def major(poly, minimum):
    # Remove disconnected paving fragments, preserve holes, snap sub-centimetre seams.
    p = poly.buffer(.035, join_style=2).buffer(-.035, join_style=2)
    parts = [x for x in s.get_parts(s.set_precision(p, .005)) if x.area >= minimum]
    if not parts:
        raise ValueError("No walkable component")
    return s.union_all(parts).simplify(.025, preserve_topology=True)


def mesh(name, poly, y):
    triangles = s.get_parts(s.constrained_delaunay_triangles(poly))
    vertices, faces = [], []
    for triangle in triangles:
        start = len(vertices)
        vertices.extend([x, y, z] for x, z in s.orient_polygons(triangle, exterior_cw=True).exterior.coords[:3])
        faces.append([start, start + 1, start + 2])
    return dict(kind="floor", name=name, vertices=vertices, faces=faces)


def segment(name, a, b, width, kind="stair"):
    x, z = b[0]-a[0], b[2]-a[2]
    t = width / (2*hypot(x, z))
    lines = [[[p[0]+i*z*t, p[1], p[2]-i*x*t] for i in (1, -1)] for p in (a, b)]
    return dict(name=name, kind=kind, vertices=lines[0]+lines[1], faces=[[0, 1, 3], [3, 2, 0]],
                explicit_goal_lines=lines)


def center(line):
    return [sum(v)/len(v) for v in zip(*line)]


def compile_network(layout, overlay, *, revision=1):
    if revision not in (1, 4):
        raise ValueError(f"Unsupported waterfront geometry revision: {revision}")
    old = layout["network"]
    floors = {r["name"]: {k: r[k] for k in ("kind", "name", "vertices", "faces")} for r in old["floors"]}
    polys = {r["name"]: shape(r["polygon"]) for r in old["floors"]}
    links = {r["name"]: {k: r[k] for k in ("kind", "name", "vertices", "faces", "explicit_goal_lines")}
             for r in old["connections"] if r["name"] != "Stair09Access"}
    meshes = overlay["meshes"]
    surf = {k: top(r) for k, r in meshes.items() if k != "07号_连续缓坡"}
    patch = s.box(24, 103, 82, 231)
    main = polys[UP].difference(patch).union(patch.intersection(
        surf["平台_上层与通道汇合平台"].union(surf["七号端部_平台补隙"])))
    # Level 7 is continuous across the square. Remove both the raised paving and
    # the six lower tread footprints from the previous lower deck.
    jin = {k: v for k, v in surf.items() if k.startswith("金牛广场_")}
    if len(jin) != 21:
        raise ValueError("Incomplete Jinniu mesh set")
    square = major(s.union_all([v for k, v in jin.items() if k.endswith(("L07", "木面接合"))]), 20)
    footprint = s.union_all(list(jin.values())).buffer(.05).buffer(-.05)
    lower = polys[LOW].difference(footprint).difference(main.intersection(patch))
    # Only the two continuous, accessible promenade sections connect to the
    # public square. Omit dead-end underlays along the old plaza perimeter.
    parts = [p for p in s.get_parts(lower.buffer(-.24)) if p.area > 1000]
    if len(parts) != 2:
        raise ValueError("Unexpected promenade separation")
    lower = s.union_all(parts).buffer(.24).difference(square.buffer(.06))
    for name, p in ((LOW, major(lower, 1000)), (UP, major(main, 100)), (JIN, square)):
        polys[name] = p
        floors[name] = mesh(name, p, LEVEL[name])
    north, south = sorted(s.get_parts(polys[LOW]), key=lambda p: p.bounds[1])
    for name, poly in ((LOW, north), (SOUTH, south)):
        polys[name] = poly
        floors[name] = mesh(name, poly, .13)
    # Insert three landing spans from horizontal sections through real treads.
    north = s.union_all([p for k, p in jin.items() if "北端接入口" in k])
    if revision == 4:
        polys[EAST] = major(polys[EAST], 100)
        floors[EAST] = mesh(EAST, polys[EAST], LEVEL[EAST])
        links["JN_North"] = segment("JN_North", (60.5, .13, 262.0),
                                    (60.5, 1.148, 270.2), 8.0)
        span_w = s.union_all([p for k, p in jin.items() if "北段长阶" in k]).intersection(s.LineString([(0, 288), (150, 288)]))
        links["JN_West"] = segment("JN_West", (span_w.bounds[0]-1.8, .16, 288+.8),
                                   (span_w.bounds[2]+1.8, 1.178, 288-.8), 10.0)
        links["JN_South"] = segment("JN_South", (92.62, .16, 411.56),
                                    (101.19, 1.178, 407.02), 12)
        links["BC_ChenYiWestStair"] = segment("BC_ChenYiWestStair", (13.25, -1.17, 0.0),
                                              (27.0, .13, 0.0), 8.0, "stair")
    else:
        links["JN_North"] = segment("JN_North", (58, .13, north.bounds[1]-2.5),
                                    (59, 1.148, north.bounds[3]+3), 6)
        for name, group, z, width in [("JN_West", "北段长阶", 275, 4), ("JN_South", "南段长阶", 417, 4)]:
            span = s.union_all([p for k, p in jin.items() if group in k]).intersection(s.LineString([(0, z), (150, z)]))
            links[name] = segment(name, (span.bounds[0]-1.8, .16, z+.8),
                                  (span.bounds[2]+1.8, 1.178, z-.8), width)
    v = meshes["07号_连续缓坡"]["vertices"]
    axes = [center([[v[i][0], v[i][2], -v[i][1]] for i in pair])
            for pair in [(0, 1), (3, 2), (9, 8), (13, 12), (17, 16), (21, 20), (25, 24), (29, 28)]]
    a, b = axes[0], axes[-1]
    dx, dz = b[0]-a[0], b[2]-a[2]
    length = hypot(dx, dz)

    def at(t):
        z = a[2]+t*dz
        h = a[1] if t <= 0 else b[1] if t >= 1 else next(
            p[1]+(q[1]-p[1])*(z-p[2])/(q[2]-p[2]) for p, q in zip(axes, axes[1:]) if p[2] <= z <= q[2])
        return [a[0]+t*dx, h, z]

    for i in (1, 2):
        name = "BC_Ramp07Mid"+str(i)
        bridge = segment(name, at(i/3-1.6/length), at(i/3+1.6/length), 4.5)
        polys[name] = s.Polygon([(bridge["vertices"][j][0], bridge["vertices"][j][2]) for j in (0, 1, 3, 2)])
        floors[name] = mesh(name, polys[name], at(i/3)[1])
    for i in range(3):
        name = "BC_Ramp07_"+str(i+1)
        start = at(-2.45/length if not i else i/3)
        end = at(1+2.45/length if i == 2 else (i+1)/3)
        links[name] = segment(name, start, end, 3.8, "ramp")
    name = "BC_CrossNanjingNorth"
    if revision == 4:
        # Shorten both Nanjing crossing ramps to X=8 on RiverRoad, opening a 4.17 m flat apron west of ChenYi stair.
        links[name] = segment(name, (-12, -1.04, 1), (8, -1.17, -3), 6, "ramp")
        links["BC_CrossNanjingSouth"] = segment("BC_CrossNanjingSouth", (-12, -1.04, 12), (8, -1.17, 8), 6, "ramp")
    else:
        links[name] = segment(name, (-12, -1.04, 1), (12, -1.17, -3), 6, "ramp")
    # Replace only the two crossings at Nanjing. Beijing remains a legal bypass.
    if polys[LOW].intersection(polys[JIN]).area > .001:
        raise ValueError("Duplicate raised-square walking surface")
    edges = {}
    for n, row in links.items():
        if n.startswith("Stair34"):
            ends = [UP, "Platform34Raised"]
        elif n.startswith("BC_Ramp"):
            ch, step = n[7:9], int(n[-1])
            stack = [SOUTH if ch == "10" else LOW, "BC_Ramp"+ch+"Mid1", "BC_Ramp"+ch+"Mid2", UP]
            ends = stack[step-1:step+1]
        elif n.startswith("BC_CrossNanjing"):
            ends = [WEST, EAST]
        elif n.startswith("JN_"):
            ends = [SOUTH if n == "JN_South" else LOW, JIN]
        else:
            ends = {"Stair03A": [LOW, "Landing03"], "Stair03B": ["Landing03", UP],
                    "Stair09": [JIN, UP], "BC_ChenYiWestStair": [EAST, LOW],
                    "BC_NorthSidewalkJoin": [WEST, "BC_WestNorthSidewalk"],
                    "BC_CrossBeijing": ["BC_WestNorthSidewalk", LOW]}.get(n, [LOW, UP])
        if n == "JN_North" or (revision == 4 and n == "BC_ChenYiWestStair"):
            row["explicit_goal_lines"] = [[[x, y+.01, z] for x,y,z in line] for line in row["explicit_goal_lines"]]
        lines = row["explicit_goal_lines"]
        edges[n] = dict(ends=ends, centers=list(map(center, lines)), width=min(dist(*line) for line in lines))
        for line, floor in zip(lines, ends):
            p = center(line)
            if polys[floor].distance(s.Point(p[0], p[2])) > .16:
                raise ValueError(f"Disconnected endpoint {n} {floor} {p}")
            if revision == 4 and not n.startswith("Stair34"):
                for end_pt in line:
                    ep = s.Point(end_pt[0], end_pt[2])
                    if not polys[floor].contains(ep) or polys[floor].boundary.distance(ep) < .24:
                        raise ValueError(f"R4 goal-line endpoint clearance <0.24m: {n} {floor} {end_pt}")
    result = dict(floors=list(floors.values()), connections=list(links.values()), edges=edges,
                  source=overlay["source_sha256"], axis07=axes,
                  area={k: round(poly.area, 2) for k, poly in polys.items()})
    if revision == 4:
        res = {f["name"]: "20cm" for f in result["floors"]}
        res[WEST] = "50cm"
        for mid in ("BC_Ramp07Mid1", "BC_Ramp07Mid2", "BC_Ramp10Mid1", "BC_Ramp10Mid2"):
            if mid in res:
                res[mid] = "10cm"
        result["revision"] = 4
        result["surface_resolutions"] = res
    return result, polys
