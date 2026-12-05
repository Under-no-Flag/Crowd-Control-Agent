import json
from pathlib import Path

import pytest

from crowd_control_agent.cli import main
from crowd_control_agent.evaluation import blind_order_review as review
from crowd_control_agent.provenance import digest, read, sha, write


FIXTURES = Path(__file__).resolve().parents[1] / "config/experiments/heldout/paper_b_single_scene_bank_pilot_evidence.json"


def test_blind_two_stage_review(tmp_path, capsys):
    # Existing non-spatial software fixtures, including an unstable history and a quality rejection.
    examples = {r["id"]: r for r in read(FIXTURES)["rows"] if r["id"] in ("f03", "f04", "f05", "f06", "f07", "f08", "f10")}
    preset = "test_order_review"
    archive = tmp_path/"intake"
    registered, receipts = [], []
    for i, name in enumerate(examples):
        start = 100 * (i + 1)
        registered.append({"id": name, "split": "validation", "streams": {
            "search": [start], "certification": list(range(start+1, start+6)), "evaluation": [start+6]}})
        receipts.append({"id": name, "split": "validation", "members": 96, "reference_covered": True,
                         "ready_for_certification": True, "pool_members_sha256": digest(["fixture", name])})
    write(archive/"release.json", {"reference_histories": registered})
    registration_sha = sha(archive/"release.json")
    write(archive/"intake.json", {"release_sha256": registration_sha, "history_evidence": receipts})
    menu = tmp_path/"menu.json"
    write(menu, {"actions": [{"activation_hurdle": n} for n in (0, 1, 1, 1, 1, 1)]})
    write(tmp_path/f"config/experiments/presets/{preset}.json", {
        "id": preset, "benchmark": "single_scene_blind_order_review", "intake_dir": "intake",
        "registration_sha256": registration_sha, "intake_sha256": sha(archive/"intake.json"),
        "policy_menu": menu.name, "policy_menu_sha256": sha(menu)})
    output = tmp_path/"out"

    def run(stage, source=None):
        args = [stage, "--workspace", str(tmp_path), "--preset", preset, "--out", str(output)]
        if source is not None:
            args.extend(["--reference", str(source)])
        main(args)
        return json.loads(capsys.readouterr().out)

    started = run("register")
    assert started["first_order_pending_histories"] == len(examples)
    assert started["native_branches_launched"] == started["first_order_scored_cells"] == 0
    cohort = started["cohort"]
    cases = read(output/preset/"review_registration.json")["cases"]
    rules, groups = {}, {}
    for receipt in receipts:
        name = receipt["id"]
        case = digest([registration_sha, name, receipt["pool_members_sha256"]])
        source = examples[name]
        rules[case] = {"centre": source["centre"], "verification": source["verification"], "index_sha256": digest(["blind", case])}
        group = []
        for i, order in enumerate(cases[case]["orders"]):
            scores = [[v.copy() for v in b["scores"]] for b in source["blocks"] for _ in range(b["count"])]
            for change in source["order_changes"]:
                if change["order"] == i:
                    scores[change["world"]][review.ACTIONS.index(change["arm"])] = change["scores"].copy()
            quality = {**dict.fromkeys(review.ORDER_QUALITY, True), **source["quality"]}
            group.append({"case": case, "order": order, "index_sha256": rules[case]["index_sha256"],
                          "source_sha256": digest(["non_native_test_receipt", order]), "quality": quality,
                          "scores": scores if all(quality.values()) else None})
        groups[name] = group

    design = {"cases": rules, "hurdles": dict(zip(review.ACTIONS, (0, 1, 1, 1, 1, 1), strict=True))}
    binding = tmp_path/"design.json"
    write(binding, {"cohort": cohort, "design": design})
    run("bank", binding)

    def batch(rows):
        hashes = []
        for row in rows:
            key = digest(row)
            hashes.append(key)
            write(tmp_path/(key + ".json"), row)
        path = tmp_path/"submission.json"
        write(path, {"cohort": cohort, "design_sha256": digest(design), "panel_digests": hashes})
        return path

    first_five = [groups[name][0] for name in ("f03", "f04", "f05", "f06", "f07")]
    partial = run("score", batch(first_five))
    assert all(partial["provisional_by_regime"].values()) and not partial["followup_allowed"]
    assert partial["first_order_pending_histories"] == 2
    # The condition is checked before reading any follow-up outcomes.
    with pytest.raises(SystemExit):
        run("evaluate", tmp_path/"unopened.json")
    assert "cover all five regimes first" in capsys.readouterr().err
    bad = {**groups["f10"][0], "scores": groups["f10"][0]["scores"][:-1]}
    with pytest.raises(SystemExit):
        run("score", batch([groups["f08"][0], bad]))
    assert "96 blinded" in capsys.readouterr().err
    assert run("report")["snapshot"] == partial["snapshot"]
    with pytest.raises(SystemExit):
        run("score", batch([groups["f10"][1]]))
    assert "Wrong certification order" in capsys.readouterr().err
    with pytest.raises(SystemExit):
        run("score", batch([{**groups["f10"][0], "order": digest("final_evaluation")}]))
    assert "Wrong certification order" in capsys.readouterr().err

    screened = run("score", batch([g[0] for g in groups.values()]))
    assert screened["followup_allowed"] and screened["first_order_quality_rejections"] == 1
    assert screened["first_order_scored_cells"] == 6 * 96 * 6
    assert sum(screened["stable_after_five_orders"].values()) == 0
    assert run("score", batch(first_five))["snapshot"] == screened["snapshot"]
    with pytest.raises(SystemExit):
        run("evaluate", batch([{**groups["f03"][1], "source_sha256": groups["f03"][0]["source_sha256"]}]))
    assert "duplicate order/source" in capsys.readouterr().err
    final = run("evaluate", batch([row for group in groups.values() for row in group[1:]]))
    assert final["followup_orders_received"] == 4 * len(examples)
    assert list(final["stable_after_five_orders"].values()) == [1] * 5
    assert final["unstable_or_unclassified_after_five_orders"] == final["quality_rejected_after_five_orders"] == 1
    assert not final["formal_benchmark_allowed"]
    assert run("verify", final["snapshot"])["verified"]
    assert run("verify", partial["snapshot"])["verified"]
    first = first_five[0]
    write(output/preset/"panels"/(digest(first) + ".json"), {**first, "quality": {}})
    with pytest.raises(SystemExit):
        run("verify", final["snapshot"])
    assert "Changed blinded score evidence" in capsys.readouterr().err
