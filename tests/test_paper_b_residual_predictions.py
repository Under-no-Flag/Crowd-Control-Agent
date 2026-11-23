import json
import sys
from pathlib import Path
from types import SimpleNamespace

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))

from audit_paper_b_residual_predictions import (
    allocation_counts, audit, disjoint_orders, equal_budget_blackbox, paired_truth, score_predictions, zero_trend_on_same_cells,
)
from paper_b_residual_search import run_search


def test_refuses_to_open_bank_without_seal(tmp_path):
    config = tmp_path / "config.json"
    config.write_text(json.dumps({"output": str(tmp_path), "bank": str(tmp_path / "absent")}))
    with pytest.raises(ValueError, match="Freeze decisions"):
        audit(config)
    with pytest.raises(ValueError, match="overlap"):
        disjoint_orders([41, 42, 43], [43, 44, 45])


def test_paired_truth_and_threshold_metrics():
    def query(w, a, seed):
        baseline = [100, 40, 300][seed]
        diff = [0, 6, 9][seed] if a == "alt" else 0
        return dict(g=[seed-1, 0], J=baseline+diff)
    truth = paired_truth(SimpleNamespace(query=query, seeds=[0, 1, 2]), ["w"], ["base", "alt"])
    assert truth["w", "alt"] == {"dJ": 5, "g": [0, 0]}
    forecast = dict(truth)
    forecast["w", "alt"] = {"dJ": 4, "g": [1, -1]}
    scores = score_predictions(truth, forecast, {("w", "base")}, "base", 180, 4.75)
    assert scores["measured"]["dJ"]["all"]["mae"] is None
    assert scores["unmeasured"]["dJ"]["all"]["mae"] == 1
    assert scores["all"]["dJ"]["near_threshold"]["predicted_within_actual_above"] == 1
    assert scores["all"]["g_A"]["all"]["predicted_above_actual_within"] == 1
    assert scores["all"]["g_B"]["all"]["mae"] == 0.5


def test_matched_blackbox_reproduces_signed_zero_prior():
    world = {"u": {"rates": [2, 3], "dwell_s": 0}, "v": {"rates": [1, 1], "dwell_s": 5}}
    features = {w: [*c["rates"], c["dwell_s"]] for w, c in world.items()}
    actions = ["base", "alt"]
    def query(w, a, s):
        return {"g": [s-1, -4], "J": 100 + 4*s + 14*(a=="alt")}
    search = run_search(features, {}, actions, [0, 1, 2], 9, query, initial_worlds=["u"], method="blackbox")
    pred = zero_trend_on_same_cells(list(world), actions, world, search)
    for (w, a), v in pred.items():
        assert v["g"] == pytest.approx(search["posterior"][w][a]["g"])
        assert v["dJ"] == pytest.approx(search["posterior"][w][a]["dJ"])
    counts = allocation_counts(search)
    assert counts["native_calls"] == 9 and counts["sampled_cells"] == 3
    assert counts["acquisition_targets"] == {"initial": 2, "new": 1, "repeat": 0}
    limited = equal_budget_blackbox(list(world), actions, world, search, [0, 1, 2], 6)
    assert limited["used"] == 6 and not limited["cells"]["v"]
    search["trace"][-1]["seed"] = search["trace"][-2]["seed"]
    with pytest.raises(ValueError, match="Invalid search purchase"):
        allocation_counts(search)
