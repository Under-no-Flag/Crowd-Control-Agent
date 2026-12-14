"""Synthetic R3b archives only."""
import json
from pathlib import Path

import pytest

from crowd_control_agent.analysis import paper_b_v2_multi_order as multi
from crowd_control_agent.analysis.paper_b_v2_diagnostic import _resolve_bank_adapter
from crowd_control_agent.experiments.waterfront import crossing
from crowd_control_agent.methods.assessment.paper_b_v2.adapters import BundSceneAdapter, builtin_registry
from crowd_control_agent.methods.assessment.paper_b_v2.contracts import WorldState
from crowd_control_agent.provenance import digest, read, write

ROOT = Path(__file__).resolve().parents[1]
PRESETS = ROOT / "config/experiments/presets"


def test_bund_physics():
    adapter = BundSceneAdapter()
    assert isinstance(builtin_registry().get(adapter.scene_id), BundSceneAdapter)
    assert adapter.actions == ("u0", "east40", "west40", "u1", "u2", "u3b")
    assert list(adapter.hurdles.values()) == [0, 240, 240, 120, 240, 360]
    for i in range(1, 5):
        preset = read(PRESETS/f"wctp{i}.json")
        crossing.validate(preset, adapter.protocol)
        assert preset == dict(read(PRESETS/"wctp.json"), id=f"wctp{i}", seed=24121203+i)
    for point, preferred, other in [((850, 60, 240), "east40", "west40"), ((60, 850, 240), "west40", "east40")]:
        world = WorldState("w0", dict(zip(adapter.feature_names, point)), point, 0.)
        rows = {a: adapter.predict_macro(None, world, a) for a in adapter.actions}
        assert rows[preferred].J < rows[other].J
        assert rows["u0"].J < rows["u1"].J < rows["u2"].J
        assert rows["u3b"].margin > 0 and rows["u3b"].margin > rows["u0"].margin
        assert all(r.margin == max(r.facility_margins.values()) for r in rows.values())


def _bank(root):
    cfg = BundSceneAdapter().protocol
    for k in range(5):
        part = root / f"order{k}"
        preset = read(PRESETS/"wctp.json")
        preset.update(seed=preset["seed"]+k, worlds=preset["worlds"][:4], stage="corners", groups={"balance": list(range(4))})
        plan = dict(preset=preset, protocol=cfg, routes="same")
        write(part/"probe_plan.json", plan)
        branches = {}
        for i in range(4):
            for a in cfg["resource_units"]:
                flows = {n: dict(peak=30) for n in cfg["service_reference_60s"]}
                if a == "u0":
                    flows["N"]["peak"] = 350
                cost = (100 if i < 3 else 300) if a == "east40" else 160 if a == "west40" else 1000
                branches[f"w{i}/{a}"] = dict(
                    flows=flows, surface={n: dict(sustained=10 if a == "u1" else 0) for n in cfg["grid_surfaces"]},
                    queues={"Q": dict(spill_s=11 if a == "u2" else 0)}, J=cost, effective=True,
                    margin={"u0": 350/329-1, "u1": .05, "u2": .15}.get(a, 30/264-1),
                    visible=[dict(observed_at=t, available_at=t, visible_viewers=10+t/10, west_in=3)
                             for t in (-15, 0, 15)])
        write(part/"results.json", dict(plan_sha256=digest(plan), branches=branches,
              status=dict(count=24, clean=24, paired=True, common_history=True),
              groups={"balance": dict(diagnostic=dict(regime="III"))},
              formal_benchmark_allowed=False, included_in_main_denominator=False))


def test_bund_single_history(tmp_path):
    _bank(tmp_path)
    adapter, _ = _resolve_bank_adapter(tmp_path, ROOT)
    histories, manifest = multi.load_bund_multi_order_bank(tmp_path)
    h, = histories
    assert manifest["certification_orders"] == 5
    assert h.task.history_id == "bund-balance"
    assert h.outcomes[0]["w0"]["u2"].facility_margins["Q::queue_spill"] == .15
    assert 8.5 < adapter.extract_feedback_signals(h.task)["visible_viewers"] < 10
    assert adapter.build_verification_rule(h.task, "east40", ["w0", "w1"])["coverage"] == .5
    data = multi.run_multi_order(tmp_path, adapter, budgets=(12,), include_v22=True)
    assert data["protocol"] == "m5" and not data["cross_history_calibration_available"]
    desc, = data["histories"]
    assert desc["minimax_vs_mean_split"]
    assert (desc["minimax_regret_action"], desc["equal_weight_mean_action"]) == ("west40", "east40")
    assert "west40" in multi.render_multi_order(data)
    assert "depth_vs_breadth" in data["ablation_isolation"]
    methods = data["method_results"]
    assert "B1" not in methods and "B5@12" not in methods and "B2" in methods
    for method, mode in (("Ours-v2.2@12", "breadth"), ("Ours-v2.2-depth@12", "depth")):
        entry = methods[method]
        assert entry["conditional_policy"]["folds"] == entry["conditional_policy_pooled_regime"]["folds"] == 30
        for row in entry["decisions"]:
            diag = row["decision"]["diagnostics"]
            assert diag["settings"]["confirmation_mode"] == mode and len(diag["confirmation_seeds"]) == 2
            assert len(row["world_scores"]) == 8 and len(row["centre_scores"]) == 2
            assert row["audit"]["confirmation_independent"] and row["audit"]["charged_queries"] <= 12
            assert not row["audit"]["eval_order_leaks"]
    json.dumps(data, allow_nan=False)


def test_bund_rejects_tampering(tmp_path):
    _bank(tmp_path)
    write(tmp_path/"multi_order_parts.json", dict(adapter="bund_v2041", parts=[f"order{i}" for i in range(5)]))
    path = tmp_path/"order4/results.json"
    report = read(path)
    write(path, dict(report, plan_sha256="wrong"))
    with pytest.raises(ValueError, match="misbound"):
        multi.load_bund_multi_order_bank(tmp_path)
    report["branches"]["w0/u1"]["margin"] = 0.
    write(path, report)
    with pytest.raises(ValueError, match="margin"):
        multi.load_bund_multi_order_bank(tmp_path)
