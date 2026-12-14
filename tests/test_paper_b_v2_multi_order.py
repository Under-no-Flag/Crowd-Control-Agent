"""Synthetic multi-order (M >= 3) bank replay tests; never touch live archives."""

import json
from pathlib import Path

import pytest

from crowd_control_agent.analysis.paper_b_v2_diagnostic import QUALITY
from crowd_control_agent.analysis.paper_b_v2_multi_order import (
    MultiOrderReplay, load_multi_order_bank, render_multi_order, run_multi_order,
)
from crowd_control_agent.evaluation.urban_oracle_v2 import classify_history_v2
from crowd_control_agent.methods.assessment.paper_b_v2.contracts import (
    BenchmarkTask, BranchOutcome, ObservationPacket, WorldState,
)
from crowd_control_agent.methods.assessment.paper_b_v2.decision import decision
from crowd_control_agent.methods.assessment.paper_b_v2.registry import (
    MethodRegistry, builtin_method_registry,
)
from crowd_control_agent.provenance import digest, read, sha, write


ACTIONS = ("u0", "u1a", "u2")
HURDLES = {"u0": 0.0, "u1a": 5.0, "u2": 5.0}
DURATIONS = {"spillback_people": 5.0}
FEATURE_NAMES = ("queue", "inflow")
FEATURE_BOUNDS = {"queue": (0.0, 100.0), "inflow": (0.0, 100.0)}


class _SyntheticMultiAdapter:
    scene_id = "synthetic_multi_v1"
    actions = ACTIONS
    hurdles = HURDLES
    feature_names = FEATURE_NAMES
    feature_bounds = FEATURE_BOUNDS
    duration_thresholds = DURATIONS

    def extract_feedback_signals(self, task):
        return {
            name: row[name]
            for row in task.observation.readings
            for name in ("occ", "flow") if row.get(name) is not None
        }

    def predict_macro(self, task, world, action):
        q = world.features["queue"]
        if action == "u0":
            return BranchOutcome(margin=(q - 45.0) / 50.0, J=100.0 + q, effective=False)
        if action == "u1a":
            return BranchOutcome(margin=(q - 75.0) / 50.0, J=110.0 + 0.8 * q, effective=True)
        return BranchOutcome(margin=(q - 65.0) / 50.0, J=115.0 + 0.9 * q, effective=True)

    def build_verification_rule(self, task, action, eligible_world_ids):
        return {
            "action": action,
            "covered_world_ids": tuple(eligible_world_ids),
            "requires_fresh_field_verification": True,
        }


def _facility_rec(margin_sign_unsafe, severity=1.0):
    val = 3.0 * (1.0 + severity) if margin_sign_unsafe else 1.5
    return {
        "facility": "gate",
        "metric": "spillback_people",
        "value": val,
        "threshold": 3.0,
        "exceedance": bool(margin_sign_unsafe),
        "first_exceed_s": 10.0 if margin_sign_unsafe else None,
        "max_continuous_s": 5.0 if margin_sign_unsafe else 0.0,
        "cumulative_s": 5.0 if margin_sign_unsafe else 0.0,
        "phase": "during_control" if margin_sign_unsafe else "none",
        "grid_complete": True,
    }


def _build_synthetic_multi_order_bank(root: Path, *, certification_orders: int = 3):
    """Create a fully sealed synthetic M-order bank with real cross-order flips."""
    root.mkdir(parents=True, exist_ok=True)
    # 3 histories: h0 (Regime 0 with 1 flip), h1 (Regime I/II boundary with u1a flip), h2 (Regime IV-a)
    histories_spec = (
        ("syn-h0", (1001, 1002, 1003)[:certification_orders], 20.0),
        ("syn-h1", (2001, 2002, 2003)[:certification_orders], 55.0),
        ("syn-h2", (3001, 3002, 3003)[:certification_orders], 90.0),
    )
    worlds_data = [
        {"queue": 15.0, "inflow": 20.0},
        {"queue": 40.0, "inflow": 45.0},
        {"queue": 65.0, "inflow": 70.0},
        {"queue": 85.0, "inflow": 80.0},
    ]
    reg = {
        "schema": 2,
        "preset": {
            "certification_orders": certification_orders,
            "formal_benchmark_allowed": False,
        },
        "scene": {
            "id": _SyntheticMultiAdapter.scene_id,
            "actions": [{"id": a} for a in ACTIONS],
        },
        "track_a": [
            {
                "id": hid,
                "split": "calibration",
                "streams": {"label_certification": list(seeds)},
                "pool_spec": {"history_id": hid, "size": len(worlds_data)},
                "verification": {},
            }
            for hid, seeds, _ in histories_spec
        ],
    }
    reg_file = root / "registration.json"
    write(reg_file, reg)
    reg_digest = digest(reg)

    score_sha = {}
    records = []
    for hid, seeds, base_load in histories_spec:
        pool_payload = {
            "spec_sha256": digest({"history_id": hid, "size": len(worlds_data)}),
            "pool": {"worlds": worlds_data},
        }
        pool_path = root / "pools" / f"{hid}.json"
        write(pool_path, {"data": pool_payload, "sha256": digest(pool_payload)})
        score_sha[pool_path.relative_to(root).as_posix()] = sha(pool_path)
        world_digests = [digest(w) for w in worlds_data]

        multi_panel = {w: {a: {} for a in ACTIONS} for w in range(len(worlds_data))}
        for k, seed in enumerate(seeds):
            for w_idx, w_feat in enumerate(worlds_data):
                scores = {}
                summaries = {}
                for a in ACTIONS:
                    if hid == "syn-h0":
                        # Safe baseline everywhere, u2 has a single boundary flip on w=3 order 1
                        unsafe = (a == "u2" and w_idx == 3 and k == 1)
                        j = 100.0 + w_idx + (12.0 if a != "u0" else 0.0)
                    elif hid == "syn-h1":
                        # u0 unsafe everywhere; u1a safe on o0/o2 but flips unsafe on o1 for w=3;
                        # u2 safe everywhere (genuine rescue!)
                        if a == "u0":
                            unsafe = True
                            j = 180.0 + w_idx
                        elif a == "u1a":
                            unsafe = (w_idx == 3 and k == 1)
                            j = 140.0 + w_idx
                        else:
                            unsafe = False
                            j = 155.0 + w_idx
                    else:
                        # syn-h2: all actions unsafe everywhere (IV-a)
                        unsafe = True
                        j = 250.0 + w_idx + (10.0 if a != "u0" else 0.0)
                    rec = _facility_rec(unsafe, severity=0.5 + 0.1 * w_idx)
                    margin = 1.0 if unsafe else 0.0
                    eff = (a != "u0")
                    scores[a] = {"margin": margin, "J": j, "effective": eff}
                    summaries[a] = [rec]
                    multi_panel[w_idx][a][seed] = {"margin": margin, "J": j, "effective": eff}
                cell_body = {
                    "binding": {
                        "registration_sha256": reg_digest,
                        "history_id": hid,
                        "member": w_idx,
                        "order": k,
                        "seed": seed,
                        "world_sha256": world_digests[w_idx],
                    },
                    "quality": dict.fromkeys(QUALITY, True),
                    "scores": scores,
                    "facility_summaries": summaries,
                }
                cell_path = root / "scores" / hid / f"o{k}" / f"w{w_idx}.json"
                write(cell_path, cell_body | {"content_sha256": digest(cell_body)})
                score_sha[cell_path.relative_to(root).as_posix()] = sha(cell_path)

        cls = classify_history_v2(
            multi_panel, ACTIONS, HURDLES, 0, {}, seeds, 0.20,
            expected_worlds=len(worlds_data), expected_seeds=len(seeds),
        )
        records.append({
            "id": hid,
            "status": "certified",
            "regime": cls["regime"],
            "coverage_profile": cls["coverage_profile"],
            "map_trap": cls["map_trap"],
            "seed_agreement_rate": cls["seed_agreement_rate"],
        })

    eval_file = root / "bank_evaluation.json"
    write(eval_file, {
        "score_sha256": score_sha,
        "track_a": {
            "track": "natural_stratified_main",
            "final_evaluation_used": False,
            "quality_passed": len(records),
            "records": records,
        },
    })
    release_file = root / "release.json"
    write(release_file, {
        "registration_sha256": sha(reg_file),
        "evaluation_sha256": sha(eval_file),
        "score_sha256": score_sha,
        "formal_benchmark_allowed": False,
    })
    return histories_spec, worlds_data


def _synthetic_task_loader(bank_root, history_id, *, adapter):
    pool_doc = read(Path(bank_root) / "pools" / f"{history_id}.json")["data"]["pool"]["worlds"]
    pool = tuple(
        WorldState(i, dict(w), tuple(w[k] for k in FEATURE_NAMES), float(i))
        for i, w in enumerate(pool_doc)
    )
    level = {"syn-h0": 20.0, "syn-h1": 55.0, "syn-h2": 90.0}[history_id]
    obs = ObservationPacket(
        180.0,
        ({"channel": "gate", "observed_at": 176.0, "available_at": 179.0, "occ": level, "flow": level / 10.0},),
        FEATURE_NAMES,
        FEATURE_BOUNDS,
    )
    return BenchmarkTask(
        adapter.scene_id, history_id, ACTIONS, HURDLES, 0.0, 0.20,
        obs, pool, (901, 902), (999,), 12,
        {"track": "A", "split": "calibration"},
    )


def _registry_with_stub_b5():
    base = builtin_method_registry()
    reg = MethodRegistry()
    for mid in base.method_ids:
        entry = base._entries[mid]
        if mid == "b5_pretrained_deep_ens":
            def _stub_factory(checkpoint=None, **_kwargs):
                def _stub_b5(task, adapter, ledger):
                    if ledger.remaining and task.search_seeds:
                        ledger.query(task.centre.world_id, "u0", task.search_seeds[0])
                    return decision("b5_pretrained_deep_ens", action="u0", ledger=ledger,
                                    diagnostics={"stub_checkpoint": str(checkpoint)})
                return _stub_b5
            reg.register(mid, _stub_factory, online=True)
        else:
            reg.register(mid, entry.factory, online=entry.online)
    return reg


def test_load_multi_order_bank_verifies_hashes_flips_and_fails_closed(tmp_path):
    bank = tmp_path / "bank3"
    _build_synthetic_multi_order_bank(bank, certification_orders=3)
    adapter = _SyntheticMultiAdapter()

    histories, manifest = load_multi_order_bank(bank, adapter, task_loader=_synthetic_task_loader)
    assert len(histories) == 3
    assert manifest["certification_orders"] == 3
    by_id = {h.task.history_id: h for h in histories}
    assert by_id["syn-h0"].classification["regime"] == "0"
    assert by_id["syn-h0"].stochasticity["boundary_flip_count"] == 1
    assert by_id["syn-h1"].classification["regime"] == "I"
    assert by_id["syn-h1"].stochasticity["boundary_flip_count"] == 1
    assert by_id["syn-h2"].classification["regime"] == "IV-a"
    assert by_id["syn-h2"].stochasticity["boundary_flip_count"] == 0

    # Fail closed if certification_orders < 3
    bank2 = tmp_path / "bank2"
    _build_synthetic_multi_order_bank(bank2, certification_orders=2)
    with pytest.raises(ValueError, match="M >= 3"):
        load_multi_order_bank(bank2, adapter, task_loader=_synthetic_task_loader)

    # Fail closed on tampered score file
    target = bank / "scores" / "syn-h1" / "o1" / "w3.json"
    tampered = read(target)
    tampered["scores"]["u1a"]["J"] = 9999.0
    write(target, tampered)
    with pytest.raises(ValueError, match="Changed or unlisted"):
        load_multi_order_bank(bank, adapter, task_loader=_synthetic_task_loader)


def test_multi_order_replay_enforces_strict_three_way_seed_isolation(tmp_path):
    bank = tmp_path / "bank3"
    _build_synthetic_multi_order_bank(bank, certification_orders=3)
    adapter = _SyntheticMultiAdapter()
    histories, _ = load_multi_order_bank(bank, adapter, task_loader=_synthetic_task_loader)
    h1 = next(h for h in histories if h.task.history_id == "syn-h1")

    backend = MultiOrderReplay(h1, search_order_idx=0, confirm_order_idx=1, eval_order_idx=2)
    task = backend.fold_task(budget=12)
    assert task.search_seeds == (2001, 2002)
    assert task.certification_seeds == (2003,)

    # Same (world=3, action=u1a) returns distinct native outcomes across o0 (safe) vs o1 (unsafe)!
    r_search = backend("syn-h1", 3, "u1a", 2001)
    r_confirm = backend("syn-h1", 3, "u1a", 2002)
    assert r_search.safe is True
    assert r_confirm.safe is False

    # Eval order seed (2003) is strictly blocked
    with pytest.raises(KeyError):
        backend("syn-h1", 3, "u1a", 2003)

    # Non-distinct indices rejected
    with pytest.raises(ValueError, match="pairwise distinct"):
        MultiOrderReplay(h1, 0, 0, 2)

    fake_decision = decision(
        "ours_physres_active", action="u2",
        diagnostics={"confirmation_seeds": (2002,), "search_queries": 1},
    )
    audit = backend.audit(fake_decision)
    assert audit["charged_queries"] == 2
    assert audit["search_order_queries"] == 1
    assert audit["confirm_order_queries"] == 1
    assert audit["unique_cells_queried"] == 1
    assert audit["replicated_cells"] == 1
    assert audit["confirmation_independent"] is True
    assert audit["eval_order_leaks"] == 0


def test_run_multi_order_end_to_end_leak_free_and_renders_report(tmp_path):
    bank = tmp_path / "bank3"
    _build_synthetic_multi_order_bank(bank, certification_orders=3)
    adapter = _SyntheticMultiAdapter()
    trainer_calls = []

    def fake_trainer(train_histories, online_indices, checkpoint, _adapter):
        trainer_calls.append(([h.task.history_id for h in train_histories], tuple(online_indices)))
        checkpoint.write_text("stub", encoding="utf-8")
        return {
            "calibration_histories": [h.task.history_id for h in train_histories],
            "online_orders": [f"o{i}" for i in online_indices],
            "training_runs": len(train_histories) * len(online_indices) * 12,
        }

    data = run_multi_order(
        bank, adapter, task_loader=_synthetic_task_loader,
        budgets=(12, 18), b5_workers=2, b5_trainer=fake_trainer,
        registry=_registry_with_stub_b5(), bank_label="syn-bank3",
    )

    assert data["native_simulations_launched"] == 0
    assert len(data["folds"]) == 6
    # 3 histories x 3 eval_orders = 9 unique (history, eval_order) leak-free calibrations
    assert len(trainer_calls) == 9
    for train_ids, online_idx in trainer_calls:
        assert len(train_ids) == 2
        assert len(online_idx) == 2

    # Check every method & ablation ran across all 3 histories x 6 folds = 18 task-folds
    for key in (
        "u0", "B1", "B2", "Oracle",
        "B3@12", "B4@12", "B5@12", "B6@12", "B7@12",
        "Ours@12", "Ours-noPhys@12", "Ours-noConfirm@12", "Ours-noConfirm-noOCBA@12",
        "Ours@18", "Ours-noConfirm@18",
    ):
        assert key in data["method_results"]
        assert len(data["method_results"][key]["decisions"]) == 18

    # Confirm zero eval-order leaks across all runs
    for key, entry in data["method_results"].items():
        if key == "Oracle":
            continue
        assert all(d["audit"]["eval_order_leaks"] == 0 for d in entry["decisions"])

    # Confirm independent confirmation runs actually flagged confirmation_independent=True
    assert data["confirmation_audit"]["Ours@18"]["independent_runs"] == 18
    assert set(data["ablation_isolation"]) == {"physics_base", "confirmation", "boundary_ocba_2order"}

    # Strict JSON (allow_nan=False) & Markdown rendering
    serialized = json.dumps(data, ensure_ascii=False, allow_nan=False)
    assert len(serialized) > 500
    md = render_multi_order(data)
    assert "## 1. 原生多次序库随机性与工况审计" in md
    assert "## 2. 严格三向种子隔离对照表" in md
    assert "## 3. 独立确认拦截审计与核心机制消融" in md
    assert "Ours-noConfirm-noOCBA" in md


def test_cli_multi_order_guards_mutually_exclusive_and_bank_write(tmp_path):
    from crowd_control_agent.analysis.paper_b_v2_diagnostic import main

    bank = tmp_path / "bank3"
    bank.mkdir()
    with pytest.raises(SystemExit) as exc1:
        main(["--litmus", "--multi-order"])
    assert exc1.value.code == 2

    with pytest.raises(SystemExit) as exc2:
        main(["--multi-order", "--bank", str(bank), "--report", str(bank / "out.md")])
    assert exc2.value.code == 2

