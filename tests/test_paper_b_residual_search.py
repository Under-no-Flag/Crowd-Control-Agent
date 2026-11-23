import sys
from pathlib import Path

import numpy as np
import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
from paper_b_residual_search import run_search


def toy():
    features = {"calm": [0.0], "middle": [0.4], "busy": [1.0]}
    actions = ["keep", "share"]
    coarse = {w: {"keep": {"g": [-18., -10.], "J": 520.},
                  "share": {"g": [-3., -12.], "J": 500.}} for w in features}
    calls = []

    def query(w, a, seed):
        assert (w, a, seed) not in calls
        calls.append((w, a, seed))
        b = coarse[w][a]
        level = features[w][0]
        delta = (-4., 0., 4., -1., 2., 0.)[seed]
        # Seed-specific timing moves both action costs together. The true
        # paired difference retains only the additional share fluctuation.
        extra = delta if a == "share" else 0.
        return {"g": [b["g"][0]+level+delta, b["g"][1]-delta],
                "J": b["J"]+50.*delta+extra}

    return features, coarse, actions, list(range(6)), query, calls


def test_common_random_numbers_and_heteroscedastic_residual():
    features, coarse, actions, seeds, query, calls = toy()
    out = run_search(features, coarse, actions, seeds, 6, query, initial_worlds=["calm"])
    assert out["used"] == len(calls) == 6
    c = out["cells"]["calm"]["share"]
    assert c["n"] == 3 and c["dJ"] == -20
    assert c["dJ_se"] == pytest.approx(4/np.sqrt(3))
    assert c["g_se"] == pytest.approx([4/np.sqrt(3)]*2)
    assert c["residual_g"] == [0., 0.] and c["residual_dJ"] == 0.
    assert out["cells"]["calm"]["keep"]["dJ_se"] == 0.
    trace = next(r for r in out["trace"] if (r["action"], r["seed"]) == ("share", 0))
    assert trace["residual_dJ"] == -4 and trace["residual_g"] == [-4,4]
    sampled = out["posterior"]["calm"]["share"]
    distant = out["posterior"]["busy"]["share"]
    assert distant["g_spatial_se"][0] > sampled["g_spatial_se"][0]
    assert sampled["g_noise_se"][0] > 0
    for j in (0, 1):
        assert sampled["g_se"][j]**2 == pytest.approx(sampled["g_spatial_se"][j]**2 + sampled["g_noise_se"][j]**2)
        assert sampled["g_ucb"][j] == pytest.approx(sampled["g"][j]+2*sampled["g_se"][j])
    assert out["posterior"]["busy"]["keep"]["dJ_se"] == 0.


def test_physics_trend_and_blackbox_information_separation():
    features, coarse, actions, seeds, query, _ = toy()
    coarse["busy"]["share"]["g"] = [200., 251.]
    residual = run_search(features, coarse, actions, seeds, 6, query, initial_worlds=["calm"])
    assert residual["posterior"]["busy"]["share"]["g"] == pytest.approx([200,251])
    features, _, actions, seeds, query, _ = toy()
    raw = run_search(features, None, actions, seeds, 6, query, initial_worlds=["calm"], method="blackbox")
    assert "busy" in raw["posterior"] and raw["cells"]["busy"] == {}
    assert max(raw["posterior"]["busy"]["share"]["g"]) < 1
    assert all("coarse_J" not in r for r in raw["trace"])


@pytest.mark.parametrize("method", ["residual", "uniform", "blackbox", "ocba"])
def test_per_rep_budget_and_baseline_reuse(method):
    features, coarse, actions, seeds, query, calls = toy()
    out = run_search(features, coarse, actions, seeds, 19, query, initial_worlds=["calm"], method=method)
    assert out["used"] == len(calls) <= 19
    assert len(calls) == len(set(calls))
    assert all((w, actions[0], s) in calls for w, a, s in calls)
    assert all(c["n"] >= 3 for r in out["cells"].values() for c in r.values())
    reasons = {r["reason"] for r in out["allocations"]}
    if method == "residual":
        assert {"new_straddle", "repeat_ocba"} <= reasons
        new = next(r for r in out["allocations"] if r["reason"]=="new_straddle")
        assert len(new["forecast_before_purchase"]["g_ucb"])==2
    if method == "ocba":
        assert {w for w,a,s in calls} == {"calm"}
        assert reasons == {"initial", "repeat_ocba"}
        assert out["used"] == 12  # the initial pool exhausts all six allowed seeds
    if method in ("uniform", "blackbox"):
        assert reasons == {"initial", "uniform"}


def test_real_counterexample_stops_sampling_rejected_action():
    features, coarse, actions, seeds, _, _ = toy()
    def query(w, a, s):
        return {"g": [2 if a == "share" else -4, -7], "J": 10}
    active = run_search(features, coarse, actions, seeds, 21, query, initial_worlds=["middle"])
    assert active["rejected"]["share"] == dict(world="middle", region=0, lower=2., n=3)
    assert [r["reason"] for r in active["trace"] if r["action"] == "share"] == ["initial"]*3
    assert active["rejected"].keys() == {"share"}
    # Surrogate at an unobserved world can predict a violation. Only a
    # measured lower bound is allowed to appear as a rejection witness.
    assert "keep" not in active["rejected"]


def test_validation_enforces_common_design_and_seed_independence():
    features, coarse, actions, seeds, query, calls = toy()
    with pytest.raises(ValueError, match="common initial design"):
        run_search(features, coarse, actions, seeds, 5, query, initial_worlds=["calm"])
    with pytest.raises(ValueError, match="seeds"):
        run_search(features, coarse, actions, [0, 1, 1], 6, query, initial_worlds=["calm"])
    with pytest.raises(ValueError, match="initial world"):
        run_search(features, coarse, actions, seeds, 6, query, initial_worlds=["absent"])
    with pytest.raises(TypeError):
        run_search(features, coarse, actions, seeds, 6, query, initial_worlds=["calm"], settings={"z_": 5})
    assert not calls


def test_ucb_targets_largest_upper_bound_and_ocba_prioritizes_noisy_boundary():
    features, coarse, actions, seeds, query, _ = toy()
    # B20 maximizes a forecast; a high but unpurchased trend cannot eliminate the action.
    coarse["busy"]["share"]["g"][0] = 200.
    out = run_search(features, coarse, actions, seeds, 12, query, initial_worlds=["calm"],
                     settings={"acquisition":"ucb"})
    chosen = next(r for r in out["allocations"] if r["reason"]=="new_ucb")
    assert (chosen["world"],chosen["action"])==("busy","share")
    assert chosen["score"] == max(chosen["forecast_before_purchase"]["g_ucb"])
    # Both settings are sampled initially. The measured mean is close to the
    # limit only at 'middle'; a stable far-away point has lower B21 weight.
    def measurement(w, a, seed):
        noise=(-6.,0.,6.,-3.,3.,0.)[seed]
        measured=-40. if w=="calm" else (-1. if a=="share" else -8.)
        return dict(g=[measured+noise,-100.],J=100.)
    out=run_search(features,coarse,actions,seeds,14,measurement,initial_worlds=["calm","middle"],method="ocba")
    extra=next(r for r in out["allocations"] if r["reason"]=="repeat_ocba")
    assert (extra["world"],extra["action"])==("middle","share")
