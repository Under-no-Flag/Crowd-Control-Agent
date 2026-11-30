"""Fit two gated passages inside the original Stair06 mesh."""
from copy import deepcopy
import json
import math
import uuid
from xml.etree import ElementTree as ET


def points(node):
    values = json.loads(node.get("v"))
    return [values[i:i+3] for i in range(0, len(values), 3)]


def store_points(node, rows):
    node.set("v", json.dumps([round(x, 6) for row in rows for x in row]))


def split_mesh(stair, gap, down_fraction=.5):
    """Contract each transverse section towards its own outer edge."""
    if gap <= 0 or not 0 < down_fraction < 1:
        raise ValueError("Invalid divider or directional width fraction")
    mesh = stair.find("Body/Geometry/Geometry0/Vertices")
    vertices = points(mesh)
    indices = json.loads(stair.find("Body/Attributes/AttrCEActorGoalVertexIndices/Data").get("v"))
    a, b = (vertices[i] for i in indices[:2])
    width = math.dist(a, b)
    dx, dz = (b[0]-a[0])/width, (b[2]-a[2])/width
    sections = {}
    for i, (x, y, z) in enumerate(vertices):
        sections.setdefault((y, round((z-a[2])*dx-(x-a[0])*dz, 3)), []).append(i)
    lanes = [deepcopy(vertices), deepcopy(vertices)]
    for section in sections.values():
        across = {i: vertices[i][0]*dx+vertices[i][2]*dz for i in section}
        lo, hi = min(across.values()), max(across.values())
        if hi-lo <= gap:
            raise ValueError("Unresolved stair cross section")
        usable = (hi-lo-gap)/(hi-lo)
        for i, u in across.items():
            offsets = (lo+(u-lo)*usable*down_fraction-u, hi+(u-hi)*usable*(1-down_fraction)-u)
            for row, offset in zip(lanes, offsets):
                row[i][0] += offset*dx
                row[i][2] += offset*dz
    return lanes, indices


def install(source, target, layout, gap, down_fraction=.5):
    tree = ET.parse(source)
    objects = tree.find("Objects")
    first = objects.find("Stair06")
    second = deepcopy(first)
    uid = int(max(int(o.find("ID").get("v")) for o in objects if o.find("ID") is not None))

    def add(obj, name, index):
        obj.tag = name
        obj.find("ID").set("v", str(uid+index))
        obj.find("Name").set("v", name)
        obj.find("GlobalID").set("v", str(uuid.uuid5(uuid.NAMESPACE_URL, "bund-stair-lanes/"+name)))
        objects.append(obj)

    add(second, "Stair06UpLane", 1)
    halves, indices = split_mesh(first, gap, down_fraction)
    original = next(r for r in layout["network"]["connections"] if r["name"] == "Stair06")
    widths = []
    for obj, verts in zip((first, second), halves):
        store_points(obj.find("Body/Geometry/Geometry0/Vertices"), verts)
        goals = [[verts[i][0],verts[i][1]+.01,verts[i][2]] for i in indices]
        store_points(obj.find("Body/Attributes/AttrCEActorGoalPointPositions/Data"), goals)
        lines = [goals[:2],goals[2:]]
        widths.append([math.dist(*line) for line in lines])
        if obj is second:
            layout["network"]["channel_passages"]["6"]["connections"].append(obj.tag)
            layout["network"]["connections"].append(dict(name=obj.tag,explicit_goal_lines=lines))
        else:
            original["explicit_goal_lines"] = lines
    for i, name in enumerate(("SixRestrictUp","SixRestoreUp"), 2):
        event = deepcopy(objects.find(name))
        add(event, "UpLane"+name, i)
        attrs = event.find("Attributes")
        attrs.find("AttrGateEventGates/Data").set("v", "["+second.find("GlobalID").get("v")+"]")
        direction = attrs.find("AttrGateEventDirection/Data")
        direction.find("EnumString").set("v", "DirectionOmegaToAlpha")
        direction.find("EnumValue").set("v", "1")
    tree.write(target, encoding="utf-8", xml_declaration=True)
    return widths
