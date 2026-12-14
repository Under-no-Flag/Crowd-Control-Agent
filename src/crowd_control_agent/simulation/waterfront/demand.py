"""Stable Bund OD keys. Positions are in metres, X/Z on a named surface."""
from .geometry import UP, LOW, SOUTH, JIN, WEST, EAST, LEVEL
import shapely as s

# Each pair sits outside the corresponding gate, not on a connection.
PAIRS = {
    "2": ((LOW, 68, -352), (UP, 108, -368)),
    "3": ((LOW, 74, -232), (UP, 92, -204)),
    "4": ((LOW, 39, -80), (UP, 66, -79)),
    "5": ((LOW, 46, 21), (UP, 47, 46)),
    "6": ((LOW, 45, 80), (UP, 48, 50)),
    "7": ((LOW, 46, 112), (UP, 61, 215)),
    "8": ((LOW, 66, 262.2), (UP, 66, 241)),
    "9": ((JIN, 116, 419), (UP, 133, 444)),
    "10": ((SOUTH, 183, 568), (UP, 148, 464)),
    "N": ((WEST, -20, 0), (EAST, 7, -5)),
    "S": ((WEST, -20, 13), (EAST, 7, 11)),
    "JN": ((LOW, 56, 257), (JIN, 62, 275)),
    "JW": ((LOW, 44, 287), (JIN, 67, 286)),
    "JS": ((SOUTH, 89, 412), (JIN, 110, 408)),
    "CY": ((EAST, 6, 2), (LOW, 33, 1)),
}
CHANNEL = {"Stair%02d" % n: str(n) for n in [2,4,5,6,8,9]}
CHANNEL.update({"Stair03A":"3", "Stair03B":"3", "BC_CrossNanjingNorth":"N",
                "BC_CrossNanjingSouth":"S", "JN_North":"JN", "JN_West":"JW",
                "JN_South":"JS", "BC_ChenYiWestStair":"CY"})
for num in (7, 10):
    for j in range(1,4):
        CHANNEL[f"BC_Ramp{num:02d}_{j}"] = str(num)


R4_PORTAL_OVERRIDES = {
    "WT_bN": (EAST, 10.2, -3.5),
    "WT_bS": (EAST, 10.2, 8.5),
    "WT_aCY": (EAST, 10.2, 1.5),
    # Relocate WT_aJS south of widened JN_South to eliminate the 5.8 m northward overshoot & hairpin U-turn.
    "WT_aJS": (SOUTH, 97.0, 424.0),
}
R4_HALF_XZ = {
    "WT_aJS": (2.5, 1.5),
    "WT_b6": (3.5, 1.5),
    "WT_bJW": (1.5, 3.0),
    "WT_bJN": (3.0, 1.5),
    "WT_a5": (2.5, 1.5),
}


def targets(polys, *, revision=1):
    if revision not in (1, 4):
        raise ValueError(f"Unsupported waterfront demand revision: {revision}")
    coords = {f"WT_{side}{ch}": p for ch, pair in PAIRS.items() for side, p in zip("ab", pair)}
    coords.update(WT_west=(WEST, -186, 20), WT_north=(LOW, 49, -191), WT_south=(SOUTH, 129, 475),
                  WT_park=(UP, 65, 118), WT_mid=(UP, 69, 196), WT_gallery=(UP, 96, 305),
                  WT_bend=(UP, 76, -125), WT_square=(LOW, 36, -19), WT_river=(LOW, 39, 185))
    if revision == 4:
        coords.update(R4_PORTAL_OVERRIDES)
    out = {}
    for name, (floor, x, z) in coords.items():
        if revision == 4 and name in R4_HALF_XZ:
            dx, dz = R4_HALF_XZ[name]
            if not polys[floor].covers(s.box(x - dx, z - dz, x + dx, z + dz)):
                raise ValueError("R4 wide portal leaves floor: " + name)
            out[name] = dict(floor=floor, xyz=[x, LEVEL[floor], z], radius=max(dx, dz), half_xz=[dx, dz])
        else:
            radius = .7 if name == "WT_a8" else 1.15
            if not polys[floor].covers(s.box(x-radius, z-radius, x+radius, z+radius)):
                raise ValueError("Portal leaves floor: "+name)
            out[name] = dict(floor=floor, xyz=[x, LEVEL[floor], z], radius=radius)
    return out


def smoke(spots):
    rows = []
    for n, ch in enumerate(PAIRS):
        for d in (0,1):
            source, goal = [f"WT_{side}{ch}" for side in ("ab" if d == 0 else "ba")]
            rows.append(dict(group="check"+ch, origin=source, floor=spots[source]["floor"],
                             xyz=spots[source]["xyz"], goal=goal, at=5*(2*n+d), release=0))
    return rows
