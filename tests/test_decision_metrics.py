from crowd_control_agent.analysis.decision_metrics import evaluate, feasible_rate


def row(policy, order, db, base, gated=0):
    return dict(panel="publication",site="station",history="h01",world="0",delay="0",order=order,
                policy=policy,action=policy,baseline="usual",is_draw="True",condition="2",group="test",
                physical_action=str(policy!="usual"),gated=gated,containing_peak=0,action_database=db,
                usual_database=base,alerted="False")


def cost(n):
    return dict(queue_s=n,excess_s=0,terminal=0,completed=100)


def test_cost_averaging_precedes_ratio_and_unsafe_action_can_beat_oracle():
    measures={"b0":cost(40),"b1":cost(160),"a0":cost(0),"a1":cost(80),"c0":cost(0),"c1":cost(0)}
    rows=[row(p,i,k+str(i),"b"+str(i),p=="unsafe") for p,k in (("usual","b"),("open","a"),("unsafe","c")) for i in (0,1)]
    res={x["policy"]:x for x in evaluate(rows,measures,60,60)}
    assert res["open"]["rdr"]==60 and res["open"]["hit"] is False
    assert res["open"]["npr"]==0 and res["unsafe"]["npr"]==-40
    assert res["unsafe"]["feasible"] is False and res["unsafe"]["hit"] is False
    assert res["usual"]["npr"]==60


def test_missing_candidate_cannot_be_assigned_an_exact_oracle_and_zero_is_undefined():
    rows=[row(p,i,"NA" if p=="open" else "base","base") for p in ("usual","open") for i in (0,1)]
    res={x["policy"]:x for x in evaluate(rows,{"base":cost(10)},60,0)}
    assert res["usual"]["oracle"]=="incomplete" and res["usual"]["npr"] is None
    only=[r for r in rows if r["policy"]=="usual"]
    case=evaluate(only,{"base":cost(0)},60,0)[0]
    assert case["rdr"] is None and case["npr"] is None and case["gain"]==0
    assert feasible_rate([case])==dict(low=None,high=None,may_be_empty=True)


def test_feasible_subset_respects_the_selected_action_as_the_only_possible_opportunity():
    out=feasible_rate([dict(hit=None,opportunity=None,other_opportunity=False)])
    assert out==dict(low=100,high=100,may_be_empty=True)
