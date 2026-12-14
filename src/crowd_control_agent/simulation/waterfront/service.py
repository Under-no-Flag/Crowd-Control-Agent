"""Independent open-gate discharge trials, excluded from the two corner panels."""
import numpy as np
import shapely as s
from .geometry import compile_network
from ...provenance import read


def trials(root, spots):
    _, polys = compile_network(*[read(root/"config/geometry"/k) for k in (
        "bund_behavior_layout.json","bund_v2041_surfaces.json")])
    cases = {}
    for ch in ("4","5","6","7","8","9","N","S"):
        for side in ("ab","ba"):
            source, goal = ["WT_"+d+ch for d in side]
            floor = spots[source]["floor"]
            x,y,z = spots[source]["xyz"]
            grid = np.arange(-45,45.01,.8)
            a,b = np.meshgrid(grid,grid)
            poly = polys[floor].buffer(-.85)
            ix = s.contains_xy(poly,x+a,z+b)
            values = sorted(zip((a*a+b*b)[ix],a[ix],b[ix]))
            # Independent bursts on each approach. The achieved rolling service
            # rate is a reference exposure, not an estimate of field capacity.
            size = 520
            if len(values) < size:
                raise ValueError("Not enough staging area "+ch)
            cases["ref"+ch+side[0]+"/open"] = [
                dict(group="service"+ch, origin=source, kind="calibration", floor=floor,
                     xyz=[round(x+float(dx),3),y,round(z+float(dz),3)], goal=goal, at=0,release=0)
                for _,dx,dz in values[:size]]
    return cases
