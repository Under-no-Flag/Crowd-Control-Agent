"""Pre-screen OD legs on a visibility graph, with independent native route evidence."""
from collections import defaultdict
from heapq import heappop, heappush
from itertools import combinations
from math import dist, inf

import numpy as np
from scipy.sparse.csgraph import dijkstra
from scipy.sparse import csr_matrix
import shapely as s

from .demand import CHANNEL
from .geometry import WEST
from .rules import ACTIONS, admission


def floor_graph(poly, stops, street):
    # The western street is cropped to the study approach plus the Beijing alternative.
    if street:
        corridor = s.LineString([(-534,144),(-192,20),(-82,0),(-11,5),(-9,-59)])
        poly = poly.intersection(corridor.buffer(42))
    part = max(s.get_parts(poly), key=lambda t: t.area)
    walk = part.simplify(.22, preserve_topology=True)
    if not all(walk.buffer(.24).covers(s.Point(pt)) for pt in stops.values()):
        raise ValueError(f"Disconnected approach on {list(stops)}")
    nodes = np.vstack([list(stops.values()), s.get_coordinates(walk)])
    a, b = np.triu_indices(len(nodes), 1)
    lengths = np.linalg.norm(nodes[a]-nodes[b], axis=1)
    inside = walk.buffer(.245)
    s.prepare(inside)
    ii = np.where((lengths < 90) | (a < len(stops)))[0]
    ok = s.covers(inside, s.linestrings(np.stack([nodes[a[ii]],nodes[b[ii]]],axis=1)))
    ix = ii[ok]
    graph = csr_matrix((lengths[ix], (a[ix],b[ix])), shape=(len(nodes),len(nodes)))
    ds = dijkstra(graph, directed=False, indices=list(range(len(stops))))[:, :len(stops)]
    for i,j in combinations(range(len(stops)),2):
        if not np.isfinite(ds[i,j]):
            raise ValueError(f"Unreachable {list(stops)[i]} to {list(stops)[j]}")
        yield list(stops)[i], list(stops)[j], round(float(ds[i,j]),3)


def graph_for(net, polys, targets, rows):
    flat = defaultdict(dict)
    for key, r in list(targets.items())+[(r["group"], r) for r in rows]:
        # The group centroid is a screen; all native births use the individual XYZ.
        if key in flat[r["floor"]]:
            continue
        x, _, z = r["xyz"]
        if key not in targets:
            pts = [q["xyz"] for q in rows if q["group"] == key]
            centroid = np.mean(pts,axis=0)
            x, _, z = min(pts,key=lambda p:dist(p,centroid))
        flat[r["floor"]][key] = [x,z]
    graph = defaultdict(dict)
    chains = defaultdict(list)
    for name, edge in net["edges"].items():
        if name.startswith("Stair34"):
            continue
        chains[CHANNEL.get(name,name)].append(edge)
    for ch, edges in chains.items():
        ends = [edges[0]["ends"][0],edges[-1]["ends"][1]]
        length = sum(dist(*e["centers"]) for e in edges)
        length += sum(dist(x["centers"][1],y["centers"][0]) for x,y in zip(edges,edges[1:]))
        for d in (0,1):
            node = ch+str(d)
            x,_,z = edges[-1 if d else 0]["centers"][d]
            flat[ends[d]][node] = [x,z]
            graph[node][ch+str(1-d)] = (round(length,3), ch,d)
    for f, stops in flat.items():
        for a,b,w in floor_graph(polys[f], stops, f == WEST):
            graph[a][b] = graph[b][a] = (w,None,None)
    return graph


def shortest(graph, origin, goal, action, phase=None, deny=None):
    todo = [(0,origin,())]
    seen = set()
    while todo:
        total, key, path = heappop(todo)
        if key == goal:
            return dict(m=round(total,2), crossings=path)
        if key in seen:
            continue
        seen.add(key)
        for nbr,(w,ch,d) in graph[key].items():
            if nbr in seen:
                continue
            updated = path
            if ch:
                if ch == deny or not any(admission(action,ch,d,t) for t in (
                        (0,30,60) if phase is None else (phase,))):
                    continue
                updated += ((ch,d,round(total,2)),)
            heappush(todo,(total+w,nbr,updated))
    return None


def prescreen(net, polys, targets, rows):
    graph = graph_for(net, polys, targets, rows)
    result = {}
    for row in rows:
        keys = [row["group"],*row["via"],row["goal"]]
        for a,b in zip(keys,keys[1:]):
            key = a+">"+b
            if key in result:
                continue
            base = shortest(graph,a,b,"u0")
            if not base:
                raise ValueError(key)
            item = {"open":base, "alternates":{}, "actions":{}}
            for ch,d,approach in base["crossings"]:
                alt = shortest(graph,a,b,"u0",deny=ch)
                item["alternates"][ch] = None if not alt else dict(**alt, extra_m=round(alt["m"]-base["m"],2))
            for act in ACTIONS:
                route = shortest(graph,a,b,act)
                if not route:
                    raise ValueError("No valid alternative "+key+" "+act)
                item["actions"][act] = dict(wait_permitted=route,
                    phases=[shortest(graph,a,b,act,t) for t in (0,30,60,600)])
            result[key] = item
    return result


def orders(routes, action):
    # Timed gates allow queuing. Give advance turning orders only on a leg
    # affected by a persistent prohibition, never assign gates in free flow.
    by_leg = {}
    for key, item in routes.items():
        planned = item["actions"][action]["wait_permitted"]["crossings"]
        if action == "u0":
            continue
        guide = []
        for ch,d,_ in planned:
            if ch not in ("4","5","6","7","8","9","10","2","3","N","S"):
                continue
            if ch in ("N","S"):
                if action not in ("u3a","u3b","u4"):
                    continue
            elif ch in ("2","3","10") and (ch,d) in [(c,b) for c,b,_ in item["open"]["crossings"]]:
                continue
            elif ch == "9" and d == 0 and action != "u4":
                # Leave the 7/9 choice free until 7 closes. A static route
                # estimate alone cannot determine the simulated choice.
                continue
            guide.extend(["WT_"+side+ch for side in ("ba" if d else "ab")])
        by_leg[key] = [p for p in guide if p not in key.split(">")]
    return by_leg
