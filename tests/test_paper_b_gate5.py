"""Small synthetic holdout checks. No real evaluation data is opened."""

import json
from pathlib import Path

import pytest

from crowd_control_agent.evaluation import paper_b_gate5 as gate
from crowd_control_agent.evaluation.open_scene_metrics_v3 import Rule
from crowd_control_agent.experiments.stage25_selection import CONDITIONAL, DIRECT
from crowd_control_agent.provenance import read, sha

ROOT = Path(__file__).resolve().parents[1]


def test_registered_scoring_labels():
    cfg = gate._preset(ROOT, "paper_b_gate5")
    doc = gate.blind._freeze(ROOT, cfg)
    c = gate.report.load_contract(ROOT)
    for scene, path in cfg["scenes"].items():
        assert len(read(ROOT / path)["seals_summary"]["v4_seals_sha256"]) == 56
        extra = list(gate._supplement(ROOT, cfg, scene))
        assert len(extra) == (32 if scene == "lkf" else 0)
        labels = set(doc["methods"]["legacy_v1_frozen_references"])
        labels.update(m["label"] for m in doc["methods"]["incremental_suite"])
        labels.update(m["label"] for _, _, m, _ in extra)
        assert len(
            {gate.report.method_display_name(k, lang="en", contract=c) for k in labels}
        ) == len(labels)


def test_closed_boundary_conditional_and_existing_violation():
    cfg = gate._preset(ROOT, "paper_b_gate5")
    doc = read(ROOT / cfg["freeze_config"])
    spec = doc["scenes"]["bund"]
    rule = Rule(**doc["evaluation_system"]["modes"]["M-Mitig"])
    event = ["40/spillback_people", 5, 4, False, 10, 10]
    acts = {k: [100, True, [], []] for k in spec["actions"]}
    acts["u0"] = [100, False, [event], []]
    panel = gate._panel(
        [dict(seed=i, actions=acts) for i in range(5)], spec, "Tax-S", rule
    )
    d = dict(
        action="u0", conditional_thresholds=dict(action="u1", thresholds={"x": [2, 3]})
    )
    row = dict(queries_used=4, decision=d)
    _, direct = gate._score("h", row, {"x": 2}, DIRECT, panel)
    assert direct.hard_violated and not direct.degraded_vs_baseline and not direct.acted
    _, active = gate._score("h", row, {"x": 2}, CONDITIONAL, panel)
    assert (
        active.conditional_triggered and active.grade == "C1" and active.has_opportunity
    )
    _, inactive = gate._score("h", row, {"x": 1.99}, CONDITIONAL, panel)
    assert inactive == direct


def test_changed_windows_request_rejected(tmp_path):
    folder = tmp_path / "inputs"
    folder.mkdir()
    req = [{"command": "audit"}, {"command": "update", "epochs": 12}]
    path = folder / "bund.jsonl"
    path.write_text("\n".join(map(json.dumps, req)))
    gate.freeze(tmp_path / "bund_inputs.json", {path.name: sha(path)})
    runtime = {"interpreter": gate.core.deep_ens.DEFAULT_ALPHAPOSE, "members": 5}
    (tmp_path / "bund.replies").write_text(json.dumps({"ok": runtime}) + '\n{"ok": {}}')
    worker = gate.OfflineReplies(
        tmp_path, "bund", {"requests": gate.digest(req), "checkpoint": "x"}
    )
    with pytest.raises(ValueError, match="Changed proxy request"):
        worker.request("update", epochs=13)
