"""Receive blinded score panels and apply the prespecified one-then-five-order rule."""

from pathlib import Path

from ..config.experiment import identifier
from ..evaluation import blind_order_review as scoring
from ..evaluation import urban_oracle
from ..evaluation.single_scene_bank import fields, require
from ..provenance import digest, exclusive, freeze, read, sha, write


def load_snapshot(out, path, cohort):
    saved = read(path)
    require(path.resolve() == (out/"snapshots"/(digest(saved) + ".json")).resolve()
            and saved["cohort"] == cohort, "Wrong cohort or changed review snapshot")
    return saved


def command(args, preset):
    stage = args.stage
    require(stage in ("plan", "register", "bank", "score", "evaluate", "report", "verify")
            and args.workers is None and all(getattr(args, k) is None for k in
                ("config", "bank_dir", "initializer", "policy", "assessment")), "Invalid blinded scoring command")
    root = args.workspace.resolve()
    archive = (root/preset["intake_dir"]).resolve()
    out = (args.out or root/"artifacts/unified").resolve()/identifier(preset["id"])
    require(not out.is_relative_to(archive), "Keep score reports outside the frozen intake")
    menu = root/preset["policy_menu"]
    require(sha(archive/"release.json") == preset["registration_sha256"] and sha(archive/"intake.json") == preset["intake_sha256"]
            and sha(menu) == preset["policy_menu_sha256"], "Changed source population, pool or policy menu")
    cases = scoring.make_cohort(read(archive/"release.json"), read(archive/"intake.json"), preset["registration_sha256"])
    hurdles = sorted(a["activation_hurdle"] for a in read(menu)["actions"])
    contract = {"scope": "blinded_postdecision_score_review", "cases": cases, "hurdles_unordered": hurdles,
                "source_intake": preset["intake_sha256"], "source_release": preset["registration_sha256"],
                "first_order": "first_enrolled_certification_order",
                "followup": "after_complete_cohort_screen_with_all_five_regimes",
                "code": [sha(Path(p)) for p in (__file__, scoring.__file__, urban_oracle.__file__)],
                "preset_digest": digest(preset), "formal_benchmark_allowed": False}
    cohort_ref = digest(contract)
    if stage == "plan":
        return {"cohort": cohort_ref, "candidates": len(cases), "first_order_cells": len(cases) * scoring.CELLS,
                "followup": contract["followup"]}

    with exclusive(out):
        registration = out/"review_registration.json"
        if stage == "register":
            freeze(registration, contract)
        require(registration.is_file() and read(registration) == contract, "Register this version of the blinded cohort first")
        pointer = out/"current_status.json"
        previous = {}
        if stage == "verify":
            require(args.reference.resolve().parent == (out/"snapshots").resolve(), "Use a sealed review snapshot")
            previous = load_snapshot(out, args.reference, cohort_ref)
        elif pointer.exists():
            current = read(pointer)
            relative = "snapshots/" + digest(current["status"]) + ".json"
            require(current["snapshot"] == relative, "Changed current snapshot pointer")
            previous = load_snapshot(out, out/relative, cohort_ref)
            require(previous == current["status"], "Changed current review status")
        design_file = out/"blind_design.json"
        design = None
        if previous.get("design_sha256") is not None:
            design = read(design_file)
            require(digest(design) == previous["design_sha256"], "Changed predeclared blinded design")
        if stage == "bank":
            data = read(args.reference)
            fields(data, ("cohort", "design"), "Invalid blinded design envelope")
            require(data["cohort"] == cohort_ref, "Blinded design belongs to a different cohort")
            scoring.check_design(data["design"], cases, hurdles)
            freeze(design_file, data["design"])
            design = data["design"]
        if design is not None:
            scoring.check_design(design, cases, hurdles)
        refs = dict(previous.get("panel_digests", {}))
        ledger = {}
        for order, checksum in refs.items():
            require(scoring.checksum(checksum), "Invalid score evidence digest")
            row = read(out/"panels"/(checksum + ".json"))
            require(digest(row) == checksum and row["order"] == order, "Changed blinded score evidence")
            ledger[order] = row
        result = scoring.review(cases, design, list(ledger.values()))
        if stage in ("score", "evaluate"):
            require(design is not None, "Register an independent blinded design before receiving scores")
            if stage == "evaluate":
                require(result["followup_allowed"], "Complete the cohort first-order screen and cover all five regimes first")
            batch = read(args.reference)
            fields(batch, ("cohort", "design_sha256", "panel_digests"), "Invalid blinded score envelope")
            require(batch["cohort"] == cohort_ref and batch["design_sha256"] == digest(design),
                    "Blinded scores do not match the registered design")
            packets = batch["panel_digests"]
            require(isinstance(packets, list) and packets and all(scoring.checksum(k) for k in packets),
                    "Missing or invalid score panel commitments")
            submitted = set()
            for checksum in packets:
                row = read(args.reference.parent/(checksum + ".json"))
                require(digest(row) == checksum, "Changed blinded score panel")
                require(isinstance(row, dict) and scoring.checksum(row.get("case")) and row["case"] in cases
                        and scoring.checksum(row.get("order")), "Score table lacks an enrolled case/order")
                order = row["order"]
                allowed = cases[row["case"]]["orders"]
                require(order in (allowed[:1] if stage == "score" else allowed[1:]), "Wrong certification order for stage")
                require(order not in submitted and (order not in refs or refs[order] == digest(row)),
                        "Duplicate submitted order or changed prior evidence")
                submitted.add(order)
                ledger[order] = row
            result = scoring.review(cases, design, list(ledger.values()))
            for order in submitted:
                refs[order] = digest(ledger[order])
                freeze(out/"panels"/(refs[order] + ".json"), ledger[order])

        status = {**result, "cohort": cohort_ref, "design_sha256": digest(design) if design is not None else None,
                  "panel_digests": refs, "native_branches_launched": 0}
        snapshot = out/"snapshots"/(digest(status) + ".json")
        if stage == "verify":
            require(args.reference.resolve() == snapshot.resolve() and snapshot.is_file() and read(snapshot) == status,
                    "Blinded review evidence differs from the specified snapshot")
        else:
            freeze(snapshot, status)
            write(pointer, {"snapshot": snapshot.relative_to(out).as_posix(), "status": status})
    return {**result, "cohort": cohort_ref, "design_sha256": status["design_sha256"],
            "native_branches_launched": 0, "snapshot": str(snapshot), "verified": stage == "verify"}
