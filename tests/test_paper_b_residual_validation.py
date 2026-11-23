import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]/"scripts"))
from score_paper_b_residual_validation import aggregate, method_metrics, score_event, verify_files
from paper_b_pilot import sha


def decision(event, action, status="direct", menu=(), conditions=()):
    return dict(panel="prospective",event=event,method="residual",budget_name="main",
                decision=dict(status=status,action=action,menu=list(menu),conditions=list(conditions)),
                cost=dict(search=3,confirmation=4,total=7))


def truth():
    def cell(loss,pending,peak):
        return dict(J=loss,pending_at_end=pending,peaks=[peak,0],minimum_population=5500)
    return {"low":{"baseline":cell(400,2,180),"a":cell(200,3,181),"b":cell(200,4,180)},
            "high":{"baseline":cell(300,10,190),"a":cell(250,10,150),"b":cell(500,4,170)}}


def test_conditional_cannot_use_private_world_and_b29_counts_new_only():
    conditional=decision("F01",None,"conditional",conditions=[{"action":"a","worlds":["high"]}])
    hold=decision("F02","baseline","hold",menu=["baseline"])
    new=decision("F03","a",menu=["a"])
    rows=[score_event(r,truth(),180,100,10) for r in (conditional,hold,new)]
    assert all(v["executed"]=="baseline" for v in rows[0]["outcomes"].values())
    assert rows[0]["outcomes"]["high"]["harmful"] and rows[0]["condition_verified"] is None
    # "a" improves service with the same latent futures; one side overloads.
    assert rows[-1]["outcomes"]["low"]["delta_J"] == -190
    assert rows[-1]["outcomes"]["low"]["service_regret"] is None
    assert rows[-1]["outcomes"]["high"]["service_regret"] == 0
    assert rows[-1]["menu_false_accept"]==["a"]
    s=aggregate(rows)
    assert s["events"]==3 and s["reference_futures"]==6
    assert s["new_coverage"]==1/3 and s["explicit_coverage"]==2/3
    assert s["direct_new"]["harm_rate"]==0.5
    assert s["defaults"]["violations"]==1 and s["all_executed"]["violations"]==3
    assert s["mean_delta_J"] == (-190-50)/6
    assert s["condition_satisfaction_rate"] is None
    assert s["cost_totals"]==dict(search=9,confirmation=12,total=21)


def test_terminal_weight_and_avoidable_violation_and_zero_issued():
    decision_row=decision("E01","b",menu=["b"])
    cell=score_event(decision_row,truth(),180,140,10)
    assert cell["outcomes"]["high"]["delta_J"]==140
    assert not cell["outcomes"]["high"]["service_harm"]  # equality meets the loss gate
    assert cell["outcomes"]["high"]["service_regret"]==190
    assert cell["reference_common"]==["b"]
    assert cell["outcomes"]["low"]["peak_excess"]==0  # peak==limit is allowed
    hold=score_event(decision("E02",None,"empty"),truth(),180,140,10)
    assert hold["outcomes"]["high"]["avoidable_violation"]
    stats=method_metrics([hold])["main"]["residual"]
    assert stats["direct_new"]["harm_rate"] is None and stats["defaults"]["futures"]==2
    assert stats["common_option_histories"]==1
    assert stats["reference_common_pairs_left_out"]==1


def test_magnitude_missing_at_long_horizon_kept_missing():
    src=truth()
    for future in src.values():
        for c in future.values():
            c["violation"]=max(c.pop("peaks"))>180
    result=aggregate([score_event(decision("E01",None,"no_common"),src,180,100,10)])
    assert result["max_peak_excess"] is None and result["mean_peak_excess"] is None
    assert result["all_executed"]["violations"]==1


def test_reject_incomplete_futures_unknown_action_or_tampered_input(tmp_path):
    r=decision("F01","b")
    with pytest.raises(ValueError,match="two equiprobable"):
        score_event(r,{"low":truth()["low"]},180,100,10)
    with pytest.raises(ValueError,match="Unknown issued"):
        score_event(decision("F01","missing"),truth(),180,100,10)
    p=tmp_path/"public.json"
    p.write_text("original")
    fingerprint=sha(p)
    verify_files(tmp_path,{"public.json":fingerprint})
    p.write_text("edited")
    with pytest.raises(ValueError,match="Fingerprint"):
        verify_files(tmp_path,{"public.json":fingerprint})
