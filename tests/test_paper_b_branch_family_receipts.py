import sys
from pathlib import Path

import pytest

sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"scripts"))
from decide_paper_b_branch_families import receipts


class Sample:
    def query(self,world,action,seed):
        return {"J":100+seed,"g":[-30,-20]}


def test_confirmation_charged_separately_and_wrong_phase_fails():
    row={"world":"one","action":"baseline","J":100,"g":[-30,-20]}
    trace={"search":{"used":1,"trace":[dict(row,seed=0)]},
           "confirmation":{"used":1,"trace":[dict(row,replicate=0)]}}
    assert receipts(trace,Sample(),Sample(),{"search":1,"confirmation":1},False)["total"]==2
    with pytest.raises(ValueError,match="budget"):
        receipts(trace,Sample(),Sample(),{"search":1,"confirmation":1},True)


def test_recorded_cost_must_match_native_row():
    trace={"search":{"used":1,"trace":[dict(world="one",action="baseline",seed=0,J=99,g=[-30,-20])]},
           "confirmation":{"used":0,"trace":[]}}
    with pytest.raises(ValueError,match="native branch"):
        receipts(trace,Sample(),Sample(),{"search":1,"confirmation":0},True)
