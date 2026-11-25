"""Observed slow people connected to an actual entrance, using the native route target."""
from collections import defaultdict, deque
import math


def line_distance(point, segment):
    (x, z), ((ax, az), (bx, bz)) = point, segment
    dx, dz = bx-ax, bz-az
    fraction = max(0, min(1, ((x-ax)*dx + (z-az)*dz) / (dx*dx + dz*dz)))
    return math.hypot(x-ax-fraction*dx, z-az-fraction*dz)


def entrance_queue(agents, line, cfg):
    """Grow from the goal line through slow or shuffling agents with the same target and floor."""
    gap = cfg["queue_gap_m"]
    positions, distances, buckets = {}, {}, defaultdict(list)
    frontier = deque()
    for aid, x, z, speed in agents:
        if speed <= cfg["shuffling_mps"]:
            positions[aid] = x, z, speed
            distances[aid] = line_distance((x,z),line)
            buckets[math.floor(x/gap), math.floor(z/gap)].append(aid)
            if distances[aid] <= cfg["queue_front_m"]:
                frontier.append(aid)
    connected = set(frontier)
    while frontier:
        x, z, _ = positions[frontier.popleft()]
        col, row = math.floor(x/gap), math.floor(z/gap)
        for i in range(col-1, col+2):
            for j in range(row-1, row+2):
                for other in buckets.get((i,j), ()):
                    xx, zz, _ = positions[other]
                    if other not in connected and (x-xx)**2 + (z-zz)**2 <= gap**2:
                        connected.add(other)
                        frontier.append(other)
    blocked = {aid for aid in connected if positions[aid][2] <= cfg["slow_approach_mps"]}
    return blocked, max((distances[aid] for aid in connected), default=0.0)
