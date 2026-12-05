import sys
from types import SimpleNamespace

import pytest

from crowd_control_agent.evaluation import frozen_native_scores as scoring
from crowd_control_agent.experiments import frozen_native_panel
from crowd_control_agent.orchestration import native_score_logs
from crowd_control_agent.provenance import read, write


OPTIONS = [f"a{n}" for n in range(6)]
HURDLES = {a: int(a != "a0") for a in OPTIONS}


def admitted():
    return {"quality": {"accounting_valid": True},
            "scores": {a: {"margin": 0, "J": 10, "effective": a != "a0"} for a in OPTIONS}}


def test_full_candidate_needed_for_label_and_rejection_stays_in_denominator():
    designs = [{"centre": 0, "verification": {}}] * 2
    rows = {(0, 0, i): admitted() for i in range(95)}
    partial = scoring.summary(rows, designs, 96, OPTIONS, HURDLES)
    assert partial["first_order_branches_scored"] == 570
    assert partial["first_order_candidates_complete"] == sum(partial["provisional_by_regime"].values()) == 0
    rows[0, 0, 95] = admitted()
    rows.update({(1, 0, i): admitted() for i in range(96)})
    rows[1, 0, 10] = {"scores": None, "quality": {"initialization_complete": False}}
    done = scoring.summary(rows, designs, 96, OPTIONS, HURDLES)
    assert done["first_order_candidates_complete"] == 2
    assert done["provisional_by_regime"]["0"] == done["first_order_candidates_quality_rejected"] == 1
    assert done["paired_groups_scored"] == done["paired_groups_quality_passed"] + 1 == 192
    assert not done["followup_allowed"] and done["pooled_mean_cost_person_s"] == 10
    rows[0, 1, 0] = admitted()
    with pytest.raises(ValueError, match="preceded five-class"):
        scoring.summary(rows, designs, 96, OPTIONS, HURDLES)


@pytest.mark.skipif(sys.platform != "win32", reason="Native Windows receipt store")
def test_resume_and_verify_sealed_first_native_pair(tmp_path, monkeypatch):
    pytest.importorskip("win32crypt")
    case = SimpleNamespace(commitment="fixture", centre=0, verification={})
    study = SimpleNamespace(scene={"actions": [{"id": a, "activation_hurdle": HURDLES[a]} for a in OPTIONS]},
                            cases=[case], contract={"pool_size": 96, "native_threads": 8})
    write(tmp_path/"release.json", study.contract)
    calls = []

    def collect(*args):
        calls.append(args)

    def evaluate(folder, data, case, member, order, registration):
        process = {"threads": 8, "exit_code": 0, "other_console_pids_at_start": []}
        return {**admitted(), "case": case.commitment, "registration": registration, "member": member, "order": order,
                "audited_receipts": [{"process": process} for _ in range(6)]}

    monkeypatch.setattr(frozen_native_panel, "collect_group", collect)
    monkeypatch.setattr(scoring, "score_group", evaluate)
    scoring.run(tmp_path, tmp_path, study, 2, first_group_only=True)
    status = scoring.report(tmp_path)
    assert status["paired_groups_scored"] == 1 and status["first_order_candidates_complete"] == 0
    assert scoring.report(tmp_path, tmp_path/status["last_snapshot"])["verified"]
    scoring.run(tmp_path, tmp_path, study, 2, first_group_only=True)
    assert len(calls) == 1
    stored = next((tmp_path/"scores").rglob("w*.json"))
    box = read(stored)
    write(stored, {**box, "content_sha256": "0"*64})
    with pytest.raises(ValueError, match="Changed compact"):
        scoring.report(tmp_path, tmp_path/status["last_snapshot"])


def test_native_text_logs_are_lossless_and_missing_logs_are_counted(tmp_path, monkeypatch):
    from hashlib import sha256

    branch = tmp_path/"temporary_native"/"example"
    branch.mkdir(parents=True)
    refs = {}
    for name in native_score_logs.LOGS:
        content = ("engine launch\n" + name).encode()
        (branch/name).write_bytes(content)
        refs[name] = sha256(content).hexdigest()
    write(branch/"gate1_launch.json", refs)
    score = tmp_path/"scores"/"c000"/"o0"/"w000.json"
    row = {"scores": None, "audited_receipts": [{"launch": refs}]}
    write(score, row)
    monkeypatch.setattr(scoring, "committed", read)
    native_score_logs.capture(tmp_path, set())
    assert native_score_logs.verify(tmp_path)["engine_log_pairs_verified"] == 1
    archive_file = tmp_path/"launch_logs"/(refs["gate1.log"] + ".zlib")
    archive_file.unlink()
    result = native_score_logs.verify(tmp_path)
    assert not result["all_engine_logs_available"] and result["engine_log_pairs_missing"] == 1
    assert result["admissible_branch_log_pairs_missing"] == 0
