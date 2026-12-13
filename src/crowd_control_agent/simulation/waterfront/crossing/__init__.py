"""R3: mirrored gate timing at two parallel crossings, paired visitor histories."""
from .. import population
from ..geometry import WEST, EAST, LEVEL
from ..itineraries import guidance
from ..paths import prescreen


MENU = ("u0", "east40", "west40", "u1", "u2", "u3b")
# Upstream staging strips are distinct from every resident's start floor.
STRIPS = {"east": (WEST, -123, -6), "west": (EAST, 15, -115)}
GOALS = ("square","b4","river","park","bend","mid","a5","square")


def residents(polys, seed):
    """Same placement as R2. Keep the viewing endpoints clear of the plaza turn."""
    rows = []
    for p in population.make(1, polys, seed, 0):
        if p["kind"] in ("approach", "boundary"):
            continue
        g = p["group"]
        if g.startswith("up"):
            p["goal"] = "WT_north" if g in ("up4","up5") else "WT_river"
        elif g in ("lo79","near9"):
            p.update(via=[], goal="WT_gallery")
        elif g.startswith("lo"):
            p.update(via=[], goal={"lo4":"WT_bend","lo5":"WT_park","lo6":"WT_park",
                                   "lo7":"WT_mid","lo8":"WT_gallery"}[g])
        elif g in ("nearN","walkN"):
            p["goal"]="WT_river"
        else:
            p["goal"]="WT_a8"
        rows.append(p)
    if len(rows)!=480 or set(r["floor"] for r in rows)&{WEST,EAST}:
        raise ValueError("Unexpected resident count or source")
    return rows


def boundary(name, n, start, stop):
    f,x,z = STRIPS[name]
    for j in range(n):
        lane = (j*7)%22
        offset = (2*j+1)*(stop-start)*5//(2*n)
        a,b = lane%11-5,lane//11
        xx,zz = (x-b,z+a) if name=="east" else (x+a,z-b)
        yield dict(group=name, origin=name, kind="boundary", floor=f, xyz=[xx,LEVEL[f],zz],
                   at=population.CUT+5*start+offset, release=0, via=[],
                   goal="WT_"+(GOALS[j%len(GOALS)] if name=="east" else "west"))


def roster(initial, coords):
    # East and west counts belong to the same elapsed window in seconds.
    east, west, start, stop = coords
    return initial + list(boundary("east",east,start,stop)) + list(boundary("west",west,start,stop))


def screen(net, polys, targets, initial, worlds):
    import shapely as s
    samples = roster(initial, (88,88,0,300))
    for r in samples:
        x,_,z = r["xyz"]
        if not polys[r["floor"]].covers(s.Point(x,z).buffer(.6)):
            raise ValueError("Start outside approach "+r["group"])
    routes = prescreen(net,polys,targets,samples)
    lag={}
    for name in STRIPS:
        legs=[r for k,r in routes.items() if k.startswith(name+">")]
        for r in legs:
            ch,side,_=r["open"]["crossings"][0]
            if ch not in ("N","S") or side!=int(name=="west") or r["alternates"][ch]["extra_m"]<=0:
                raise ValueError("Check the paired crossing alternatives")
        lag[name]=max(r["open"]["crossings"][0][2] for r in legs)+6
    if any(c[3]+max(lag.values())/1.25+30>600 for c in worlds):
        raise ValueError("Insufficient clearance between demand and reopening")
    return routes,lag


def orders(routes, action):
    return {} if action in ("east40","west40") else guidance(routes, action)
