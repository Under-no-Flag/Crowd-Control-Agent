import sys
from pathlib import Path

sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"scripts"))
from decide_paper_b_multi_history import choose,order_templates


def test_filter_on_actual_replay_and_preserve_all_close_histories():
    templates = {k: {"features": v} for k,v in (
        ("original",[100,0,0]), ("slow",[3,1,2]), ("fast",[3,1,3]))}
    obs = [3,1,2]
    assert order_templates(obs,templates,[1]*3,"single_strict")[1]==[]
    assert order_templates(obs,templates,[1]*3,"nearest_strict")[1]==["slow"]
    assert order_templates(obs,templates,[1]*3,"all_strict")[1]==["slow","fast"]
    assert len(order_templates(obs,templates,[1]*3,"all_coarse")[1])==3


def test_full_budget_accounts_for_every_history_with_one_violating_future():
    templates=["slow","fast","original"]
    actions=["baseline","a","b"]
    def read(world,action):
        h,s=world
        fail=action=="a" and h=="original" and s==8
        return {"J":{"baseline":8,"a":0,"b":5}[action],"g":[int(fail),-1],"elapsed":2}
    for method in ("stratified","live_first","boundary","random"):
        small=choose(method,templates,[8,9,10],actions,[8,2],7,read,3)
        assert small["action"] is None and len(small["queries"])==7
        full=choose(method,templates,[8,9,10],actions,[8,2],27,read,3)
        assert full["action"]=="b" and len(full["queries"])==27
        assert full["elapsed"]==54
