from pathlib import Path
import sys

sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"scripts"))
from paper_b_baseline_decisions import decide


def test_right_to_abstain_and_budget_separation():
    actions=["base","switch"]
    def simulate(w):
        return {a:{"g":[1 if (a=="base")==bool(w) else -1],"J":0} for a in actions}
    for method in ("random","stratified","boundary"):
        partial=decide([0,1],actions,simulate,method,[0],1,"base")
        assert partial["state"]=="undecided" and partial["branch_queries"]==2
        complete=decide([0,1],actions,simulate,method,[0],2,"base")
        assert complete["state"]=="conditional" and complete["action"] is None


def test_regret_is_relative_to_each_world_feasible_best():
    def simulate(w):
        return {a:{"g":[-1],"J":j} for a,j in zip(["base","switch"],([100,101],[5,0])[w])}
    r=decide([0,1],["base","switch"],simulate,"stratified",[0],2,"base")
    assert r["action"]=="switch"
