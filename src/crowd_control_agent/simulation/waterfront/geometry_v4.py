"""Bund v4 walkable surfaces and portals in MassMotion X/Y/Z metres."""
from itertools import combinations
from math import dist

import shapely as s
from shapely.geometry import mapping, shape

from ...provenance import digest
from . import demand, geometry as g

OUTER_EXITS_V4 = ("WT_west", "WT_north", "WT_south", "WT_up_north", "WT_up_south")
CROSSINGS = ("BC_CrossNanjingNorth", "BC_CrossNanjingSouth")
ARCS = tuple(f"BC_ChenYiArc_{i}" for i in range(1, 6))
CHANNEL_V4 = {k: v for k, v in demand.CHANNEL.items() if v != "CY"}
CHANNEL_V4.update({name: f"CY{i}" for i, name in enumerate(ARCS, 1)})


def peace_hotel_building_footprint(overlay):
    """Inset the audit footprint by 0.50 m to exclude crowd compression at facade corners."""
    cut = overlay["peace_hotel_cutouts"]
    buildings = s.union_all([
        shape(cut["peace_hotel_north"]),
        shape(cut["peace_hotel_south"]),
        *(shape(v) for v in cut["peace_hotel_annexes"].values()),
    ])
    return mapping(buildings.buffer(-0.50))


def _footprint(link):
    points = link["vertices"]
    return s.Polygon([(points[i][0], points[i][2]) for i in (0, 1, 3, 2)])


def compile_network_v4(layout, overlay_surfaces, v4_overlay):
    network, polys = g.compile_network(layout, overlay_surfaces, revision=4)
    floors = {r["name"]: r for r in network["floors"]}
    links = {r["name"]: r for r in network["connections"]}
    hotel = v4_overlay["peace_hotel_cutouts"]
    original = polys[g.WEST]
    nj = g.major(original.difference(shape(hotel["cutout_union_buffered_015m"])), 100.0)
    buildings = [hotel["peace_hotel_north"], hotel["peace_hotel_south"],
                 *hotel["peace_hotel_annexes"].values()]
    if any(nj.intersection(shape(building)).area for building in buildings):
        raise ValueError("NJ_Ground overlaps the Peace Hotel")
    polys[g.WEST] = nj
    floors[g.WEST] = g.mesh(g.WEST, nj, g.LEVEL[g.WEST])

    del links["BC_ChenYiWestStair"]
    for key, names, width, ends in (
        ("crosswalks", CROSSINGS, 8.0, [g.WEST, g.EAST]),
        ("chenyi_arcs", ARCS, 10.2, [g.EAST, g.LOW]),
    ):
        rows = v4_overlay[key]
        if sorted(r["name"] for r in rows) != sorted(names):
            raise ValueError(f"Unexpected {key} set")
        for row in rows:
            name = row["name"]
            a, b = tuple(row["a"]), tuple(row["b"])
            if (row["kind"] != "ramp" or row["width"] != width
                    or [a[1], b[1]] != [g.LEVEL[f] for f in ends]):
                raise ValueError(f"Invalid ramp dimensions or levels for {name}")
            links[name] = g.segment(name, a, b, row["width"], row["kind"])

    north, south = [_footprint(links[k]) for k in CROSSINGS]
    bays = [_footprint(links[k]) for k in ARCS]
    gap = north.distance(south)
    if gap < 25 or any(a.distance(b) <= .20 for a, b in combinations(bays, 2)):
        raise ValueError("Insufficient crossing or ChenYi bay separation")
    if any(bay.distance(cross) <= 2 for bay in bays for cross in (north, south)):
        raise ValueError("Insufficient RiverRoad landing space")

    edges = {}
    for name, link in links.items():
        ends = [g.EAST, g.LOW] if name in ARCS else network["edges"][name]["ends"]
        lines = link["explicit_goal_lines"]
        edges[name] = dict(ends=ends, centers=list(map(g.center, lines)),
                           width=min(dist(*line) for line in lines))
        if name.startswith("Stair34"):
            continue
        minimum = .30 if name in CROSSINGS + ARCS else .24
        for floor, line in zip(ends, lines, strict=True):
            poly = polys[floor]
            for x, _, z in line:
                point = s.Point(x, z)
                if not poly.contains(point) or poly.boundary.distance(point) < minimum:
                    raise ValueError(f"Insufficient endpoint clearance for {name} on {floor}")

    metrics = dict(nj_ground_cutout_area_m2=original.area - nj.area,
                   crosswalk_clear_gap_m=gap,
                   chenyi_total_width_m=round(sum(edges[k]["width"] for k in ARCS), 8))
    network.update(revision="v4", v4_overlay_sha256=digest(v4_overlay), metrics=metrics,
                   floors=list(floors.values()), connections=list(links.values()), edges=edges,
                   area={name: round(poly.area, 2) for name, poly in polys.items()})
    return network, polys


def targets_v4(polys, v4_overlay):
    inherited = demand.targets(polys, revision=4)
    targets = {f"WT_{side}{ch}": inherited[f"WT_{side}{ch}"]
               for ch in (*range(2, 11), "JN", "JW", "JS") for side in "ab"}

    def add(name, floor, x, z, dx, dz):
        targets[name] = dict(floor=floor, xyz=[x, g.LEVEL[floor], z],
                             half_xz=[dx, dz], radius=max(dx, dz))

    add("WT_aN", g.WEST, -18.0, -21.0, 2.5, 3.5)
    add("WT_bN", g.EAST, 9.5, -25.4, 1.5, 3.0)
    add("WT_aS", g.WEST, -18.0, 12.8, 2.5, 3.5)
    add("WT_bS", g.EAST, 9.5, 8.8, 1.5, 3.0)
    for row in v4_overlay["chenyi_arcs"]:
        channel = CHANNEL_V4[row["name"]]
        # Keep the west boxes on the narrow flat strip between the two ramp sets.
        add("WT_a" + channel, g.EAST, 11.1, row["a"][2], .65, 2.0)
        add("WT_b" + channel, g.LOW, row["b"][0] + 4, row["b"][2], 1.5, 2.0)
    for name in OUTER_EXITS_V4:
        spot = v4_overlay["outer_exits"][name]
        targets[name] = dict(spot, radius=max(spot["half_xz"]))
    for name, spot in targets.items():
        x, y, z = spot["xyz"]
        floor = spot["floor"]
        dx, dz = spot.get("half_xz", [spot["radius"]] * 2)
        if y != g.LEVEL[floor] or not polys[floor].covers(s.box(x-dx, z-dz, x+dx, z+dz)):
            raise ValueError(f"Portal leaves floor: {name}")
    return targets
