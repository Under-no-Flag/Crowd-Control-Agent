import json
import sys
from pathlib import Path

import pytest

sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"scripts"))
from paper_b_blind_cohort_order import order_at_cutoff


class Visitor:
    def __init__(self, visitor_id, x):
        self.id=visitor_id
        self.x=x

    def get_position(self):
        return self

    def get_id(self):
        return self.id

    def get_x(self):
        return self.x

    def get_z(self):
        return 1


def test_same_bookings_and_same_blind_people_reach_opposite_receivers(tmp_path):
    spec=dict(booked=[1,1],hidden_rate=1,camera_half_width_m=20,destination={"left":0,"right":1})
    (tmp_path/"cohort.json").write_text(json.dumps(spec),encoding="utf8")
    cfg=dict(internal_request_window_s=3,cutoff_s=81,postcutoff_order_seed=43)
    visitors=[Visitor(100+i,0 if i<6 else 30) for i in range(16)]
    ledgers=[]
    ordinary=[]
    for w in ("left","right"):
        out=tmp_path/w/"baseline"
        out.mkdir(parents=True)
        perm=list(range(len(visitors)))
        order_at_cutoff(perm,visitors,cfg,w,out)
        assert sorted(perm)==list(range(len(visitors)))
        source=json.loads((out/"cohort_ids.json").read_text())
        hidden={a for a,_,_ in source["agents"]}
        assert len(hidden)==3 and all(abs(x)>20 for _,x,_ in source["agents"])
        available=[visitors[i].get_id() for i in perm[:9]]
        side=spec["destination"][w]
        for t in range(3):
            a,b=(available[3*t:3*t+2],available[3*t+2:3*t+3]) if side==0 else (available[3*t:3*t+1],available[3*t+1:3*t+3])
            assert len(hidden.intersection(a))==(side==0) and len(hidden.intersection(b))==(side==1)
        ledgers.append(source)
        ordinary.append([i for i in available if i not in hidden])
    assert ledgers[0]["agents"]==ledgers[1]["agents"]
    assert ledgers[0]["booked_source_sha256"]==ledgers[1]["booked_source_sha256"]
    assert ordinary[0]==ordinary[1]
    with pytest.raises(ValueError,match="Too few"):
        order_at_cutoff(list(range(6)),visitors,cfg,"left",tmp_path/"left"/"baseline")
