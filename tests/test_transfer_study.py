"""Checks for the offline kernel contrast and the clean action holdout."""

import numpy as np
from crowd_control_agent.experiments.transfer_study import MODELS, association
from test_paper_b_v22 import task
from test_v4_replay import row, SOFT


def test_only_off_action_blocks_change():
    t = task(n=6)
    macro = {
        w.world_id: {a: row(0.15 - 0.12 * i) for i, a in enumerate(t.actions)}
        for w in t.pool
    }
    models = {k: cls(t, macro, soft=SOFT) for k, cls in MODELS.items()}
    original = models["signed"]
    same = np.equal.outer(original.arms, original.arms)
    for m in models.values():
        for g, K in m.kernels.items():
            assert np.linalg.eigvalsh(K).min() > -1e-10
            np.testing.assert_array_equal(K[same], original.kernels[g][same])
            if g in ("J", "delta"):
                np.testing.assert_array_equal(K, original.kernels[g])
        updated = m.hypothetical_update({(0, "a", 11): row(-0.10)})
        val = updated.safety_model("S", "b")[0].mean[updated.index[0, "b"]]
        if m is models["independent"]:
            assert val == 0
        else:
            assert val < 0
    assert models["constant"].kernels["S"][1, 2] == 0.2
    assert models["signed"].kernels["S"][1, 2] > 0.2


def test_zero_variance_is_unidentified():
    cells = [
        dict(arm=str(i), w=w, p1=i / 5, p2=0, p3=0, raw=w * (i - 2), H=1, S=w * (i - 2))
        for i in range(5)
        for w in range(32)
    ]
    pairs, stats = association(dict(cells=cells))
    assert len(pairs) == 30
    assert {s["channel"] for s in stats} == {"raw", "S"}
    assert all(s["n"] == 6 for s in stats)
    assert all(
        r["corr"] is None
        for r in pairs
        if r["channel"] == "H" or "2" in (r["a"], r["b"])
    )
