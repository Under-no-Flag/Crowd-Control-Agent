import sys
from pathlib import Path

sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"scripts"))
from decide_paper_b_screen_region_factorial import arms,permissions,region_reader
from run_paper_b_l3_dwell_action_cross import choice
from score_paper_b_l3_dwell_action_cross import category


def test_second_region_changes_permission_and_empty_is_unknown():
    def read(world,action):
        return dict(J=7,g=[-2,3 if action=="u" else -1],elapsed=1)
    assert permissions(["w"],[1],["u","v"],region_reader(read,[0]))=={"u":"permit","v":"permit"}
    assert permissions(["w"],[1],["u","v"],region_reader(read,[0,1]))=={"u":"reject","v":"permit"}
    assert permissions([],[],["u"],None)=={"u":"unknown"}


def test_matched_count_enumerates_each_possible_subset_once():
    options=arms(["c","a","b"],["c","b"],["b"])
    assert [s for label,s in options if label.startswith("size_")]==[["c","a"],["c","b"],["a","b"]]
    assert arms(["a"],[],[])[-1][1]==[]


def test_dwell_service_recommendation_reports_permission_and_material_band():
    actions=["u0","u1","u2"]
    data={"a":dict(u0=0,u1=-2100,u2=2010),"b":dict(u0=0,u1=-2000,u2=0)}
    assert choice(["a"],data,actions,2000)==dict(action="u1",allowed=["u0","u1"])
    assert choice(["a","b"],data,actions,2000)==dict(action="u0",allowed=["u0","u1"])
    assert choice([],data,actions,2000)==dict(action=None,allowed=None)
    assert [category(x,2000) for x in (-2001,-2000,0,2000,2001)]==[-1,0,0,0,1]
