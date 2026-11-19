import sys
from pathlib import Path

sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"scripts"))
from score_paper_b_l3_shared_service import service_choice, feedback_gate
from calibrate_paper_b_l3_o3_support import residual
from study_paper_b_l3_feedback_error import observed


def test_model_budgets_and_action_requirements():
    values = {("a","original"):7,("a","early"):1,("b","original"):8,("b","early"):3}
    for method in ("standard","boundary"):
        for budget in (1,2,4):
            read = []
            def query(w,t):
                read.append((w,t))
                return values[w,t]
            result = service_choice(["a","b"],method,budget,query,4)
            assert read == [(w,t) for w,t,v in result["log"]]
            assert len(read) == budget and read[0] == ("a","original")
            assert result["action"] == ("early" if budget==4 else "original")
        values["b","early"] = 4
        assert service_choice(["a","b"],method,4,lambda w,t:values[w,t],4)["action"] == "original"
        values["b","early"] = 3
    assert service_choice([],"standard",4,None,4)["status"] == "empty"


def test_feedback_gate_preserves_mask_and_requires_observed_evidence():
    assert feedback_gate({}, {})[0] is False
    assert feedback_gate({"x":0}, {"y":0})[0] is False
    assert feedback_gate({"x":0}, {"x":1})[0] is True
    assert feedback_gate({"x":0}, {"x":2})[0] is False


def test_unobserved_history_cannot_acquire_a_finite_distance():
    base = dict(observed=3,mask_mismatch=0,largest_scaled_error=.5)
    assert residual(base) == .5
    assert residual(dict(base,mask_mismatch=1)) == float("inf")
    assert residual(dict(base,observed=0,largest_scaled_error=None)) == float("inf")


def test_feedback_errors_keep_original_support_and_are_shared_per_camera():
    a = observed({"a":4,"b":2},"e",60,5,42)
    b = observed({"a":4},"e",60,5,42)
    assert a["a"] == b["a"] and set(b) == {"a"}
    assert min(a.values()) >= 0
    assert observed({"a":0,"b":2},"e",0,0,42) == {"a":0,"b":2}
