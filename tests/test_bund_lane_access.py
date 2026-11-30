import json
import math
from xml.etree import ElementTree as ET

import pytest

from crowd_control_agent.simulation.bund_stair_lanes import split_mesh


def test_divider_preserves_outer_edges_and_taper_at_both_landings():
    stair = ET.fromstring("""<Stair><Body><Geometry><Geometry0><Vertices/></Geometry0></Geometry>
        <Attributes><AttrCEActorGoalVertexIndices><Data v="[0,1,2,3]"/></AttrCEActorGoalVertexIndices>
        </Attributes></Body></Stair>""")
    vertices = [[0,0,0],[7,0,0],[1,3,14],[7,3,14]]
    stair.find(".//Vertices").set("v",json.dumps(sum(vertices,[])))
    (west,east), _ = split_mesh(stair,.25)
    for left,right in ((0,1),(2,3)):
        assert west[left]==vertices[left] and east[right]==vertices[right]
        assert math.dist(west[right],east[left])==pytest.approx(.25)
        assert math.dist(west[left],west[right])==math.dist(east[left],east[right])
        assert math.dist(west[left],west[right])*2+.25==math.dist(vertices[left],vertices[right])
    (down,up), _ = split_mesh(stair,.25,2/3)
    for left,right in ((0,1),(2,3)):
        assert math.dist(down[left],down[right])==pytest.approx(2*math.dist(up[left],up[right]))
        assert math.dist(down[right],up[left])==pytest.approx(.25)
    with pytest.raises(ValueError):
        split_mesh(stair,6.5)
