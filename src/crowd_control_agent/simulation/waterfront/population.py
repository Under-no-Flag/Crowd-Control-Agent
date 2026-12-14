"""Paired waterfront histories. Never use future arrivals to place residents."""
from math import ceil
import random
from collections import Counter
import shapely as s

from ...provenance import read
from .geometry import UP, LOW, SOUTH, WEST, JIN, LEVEL, compile_network
from .rules import ACTIONS

# Each group has a spatial origin, optional viewpoint, and an exit from the study area.
# The portals at the stair heads represent visits to the upper viewing terrace.
GROUPS = [
    ("up4", UP, 69,-53, "west", 36), ("up5", UP, 61,29, "west", 36),
    ("up6", UP, 62,78, "west", 36), ("up7", UP, 65,205, "west", 42),
    ("up8", UP, 78,254, "north", 30), ("up9", UP, 138,435, "south", 36),
    ("ups", UP, 72,216, "south", 24),
    ("lo4", LOW, 32,-61, "b4 north", 18), ("lo5", LOW, 38,8, "b5 west", 18),
    ("lo6", LOW, 36,91, "b6 west", 18), ("lo7", LOW, 42,111, "mid south", 22),
    ("lo79",LOW, 44,125, "b9 south", 26), ("lo8",LOW, 48,240, "b8 south", 18),
    ("walkN",LOW, 37,47, "north", 30), ("walkS", LOW, 42,176, "south", 30),
    ("near9",JIN, 105,402, "b9 south", 30), ("nearN", LOW, 41,-140, "west", 30)
]
EXTERNAL = {
    "henan": (WEST, -531.78,144.05, 30, 60, ["square north", "square south"]),
    "north": (LOW, 56,-423, 60, 180, ["bend west", "b4 west", "square south"]),
    "south": (SOUTH, 195,614, 90, 180, ["bJS b9 west", "bJS gallery west", "b8 west", "bJS river north"])
}
CLOCK = 5
CUT = 30*CLOCK


def make(m, polys, seed, world, thin=1):
    rng = random.Random(seed)
    for poly in polys.values():
        s.prepare(poly)
    used = set()
    rows = []

    def place(floor, x, z, radius, n):
        positions = []
        # Fixed lattice, deterministic shuffle, a metre of centre clearance.
        for i in range(round(x)-radius, round(x)+radius+1):
            for j in range(round(z)-radius, round(z)+radius+1):
                if (floor,i,j) not in used and polys[floor].contains(s.Point(i,j).buffer(.95)):
                    positions.append((floor,i,j))
        if len(positions) < n:
            raise ValueError(f"Insufficient starting area near {x} {z}")
        chosen = rng.sample(positions, n)
        used.update(chosen)
        return [[i, LEVEL[f], j] for f,i,j in chosen]

    def add(group, floor, pos, goals, at, release, kind):
        g = ["WT_"+key for key in goals.split()]
        rows.append(dict(group=group, origin=group, kind=kind, floor=floor, xyz=pos,
                         goal=g[-1], via=g[:-1], at=at, release=release))

    for group, floor, x, z, goals, size in GROUPS:
        n = ceil(size*m/thin)
        for j, pos in enumerate(place(floor,x,z,11,n)):
            change = group.startswith("up") and j % 2 == 0
            stagger = (j//2+.5)/ceil(n/2) if change else (j+.5)/n
            offset = (30+180*(world//2)+180*stagger) if change else 5+stagger*310
            if group.startswith("up"):
                kind = "return" if change else "upper"
            else:
                kind = "adjacent" if group.startswith("near") else "lower"
            add(group,floor,pos,goals,0,CUT+round(offset*CLOCK),kind)

    # These travellers are in progress during the shared 30-second prefix.
    for j, (x,z) in enumerate([(-98,2),(-142,10),(-190,21),(-260,47),(-316,68),(-388,94),(-445,111),(-482,128)]):
        n = ceil(15*m/thin)
        for i, pos in enumerate(place(WEST,x,z,8,n)):
            dest = ["b5 north","park south","mid south","b4 north","square south"][(i+j)%5]
            add("approach"+str(j), WEST, pos, dest, 0, 0, "approach")
    for name, (floor, x, z, size, stop, choices) in EXTERNAL.items():
        n = ceil(size*m/thin)
        starts = place(floor, x, z, 5, 20)
        for i in range(n):
            # High-south corners interlace a second stream without moving anyone in the first.
            add(name, floor, starts[(i*7)%20], choices[i%len(choices)],
                CUT+(i*stop*CLOCK)//n, 0, "boundary")
        if name == "south" and world % 2:
            for i in range(n):
                add(name, floor, starts[(i*7+3)%20], choices[i%len(choices)],
                    CUT+((2*i+1)*stop*CLOCK)//(2*n), 0, "boundary")
    if thin == 1:
        counts = Counter(r["kind"] for r in rows)
        if counts != {"return":120*m,"upper":120*m,"adjacent":60*m,"lower":180*m,
                      "approach":120*m,"boundary":(180+90*(world%2))*m}:
            raise ValueError(counts)
    return rows


def demand(root, m, seed, thin=1):
    net, polys = compile_network(*[read(root/"config/geometry"/k) for k in (
        "bund_behavior_layout.json","bund_v2041_surfaces.json")])
    worlds = [make(m, polys, seed, world, thin) for world in (range(4) if thin == 1 else [3])]
    from .paths import prescreen
    from .demand import targets
    routes = prescreen(net, polys, targets(polys), worlds[-1])
    return {f"w{i}/{action}": rows for action in ACTIONS for i, rows in enumerate(worlds)}, routes
