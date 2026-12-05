from crowd_control_agent.analysis.revised_metrics import score, severity_stats


def task(action, cost, feasible=True, spatial_fail=False, activated=True, base=100):
    return dict(panel="publication",site="station",history="h01",world="1",delay="0",policy=action,
                action=action,assigned=action!="usual",activated=activated,feasible=feasible,
                spatial_fail=spatial_fail,base=base,observed_cost=cost,observed_floor=cost or 0)


def test_adverse_strict_tolerance_and_regret_require_feasibility():
    rows = [task("usual",100),task("site",15,False,True),task("west",60),task("east",120)]
    base,unsafe,safe,loss = score(rows,20,40,0)
    assert not base["aiar"] and unsafe["aiar"] and not unsafe["pure_loss"]
    assert unsafe["regret"] is None and safe["regret"] == 0
    assert not safe["hit"] and not safe["opportunity"]  # gain exactly delta
    assert not loss["aiar"] and loss["regret"] == 60  # loss exactly epsilon
    assert score(rows,19,39,0)[-1]["pure_loss"]


def test_zero_denominator_keeps_absolute_regret_and_missing_oracle_remains_unknown():
    rows = [task("usual",0,base=0),task("open",4,base=0)]
    assert score(rows,0,1,0)[1]["regret"] == 4
    assert score(rows,0,1,0)[1]["npr"] is None
    result = score([task("usual",100),task("open",None,feasible=None)],0,1,0)
    assert result[0]["regret"] is None and result[0]["opportunity"] is None


def test_unknown_replay_retains_lower_bound_and_upper_rank_is_censored():
    s = severity_stats([{"wes_low":0,"wes_high":0},{"wes_low":10,"wes_high":None}])
    assert s["mean"] == [5,None] and s["p95"] == [9.5,None]
