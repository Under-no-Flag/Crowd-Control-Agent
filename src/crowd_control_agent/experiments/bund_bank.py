"""Publish a versioned, verified L3 inventory without exposing evaluator files to methods."""
import os
from pathlib import Path
from tempfile import NamedTemporaryFile

from crowd_control_agent.contracts import Branch
from crowd_control_agent.provenance import exclusive, freeze, read, sha, write


def _location(path, directory):
    try:
        return Path(os.path.relpath(path, directory)).as_posix()
    except ValueError:  # Local raw archives may reside on a separate Windows volume.
        return Path(path).resolve().as_posix()


def method_checks(task, rows, comparisons):
    design = [r for r in rows if r["role"] == "design"]
    usual = {(r["branch"]["scenario"],r["branch"]["seed"]):r for r in design
             if r["branch"]["control"] == task.baseline}
    accepted = {m:[] for m in ("single", "unpaired", "paired")}
    for action in task.controls:
        if action == task.baseline:
            continue
        candidates = [r for r in design if r["branch"]["control"] == action]
        def passes(r, baseline):
            return (r["completed_at_check"] >= baseline["completed_at_check"] + task.min_exit_gain_people
                    and r["blocked_person_s"] <= baseline["blocked_person_s"]
                    and max(r["longest_core_s"],r["longest_origin_s"],r["longest_receiving_s"]) < task.sustained_s)
        for method in accepted:
            selected = [r for r in candidates if method != "single" or r["branch"]["scenario"] == task.scenarios[0]]
            pairs = [(r,b) for r in selected for (world,seed),b in usual.items()
                     if seed == r["branch"]["seed"] and (method == "unpaired" or world == r["branch"]["scenario"])]
            if pairs and all(passes(r,b) for r,b in pairs):
                accepted[method].append(action)
    result = {}
    for method, actions in accepted.items():
        applied = [r for r in comparisons if r["control"] in actions]
        failed = sum(not r["passed"] for r in applied)
        result[method] = {"accepted":actions, "issued_pairs":len(applied), "failed_pairs":failed,
                          "conditional_failure_fraction":failed/len(applied) if applied else None,
                          "missed_common_actions":[c for c in task.controls if c != task.baseline and c not in actions
                            and all(r["passed"] for r in comparisons if r["control"] == c)]}
    return result


def publish(workflow, bank, reference):
    from crowd_control_agent.evaluation.heldout import evaluate
    exp = workflow.exp
    catalogue = read(exp.input_directory/"scene_bank.json")
    if catalogue["levels"]["L3"]["scene"] != exp.task.scene:
        raise ValueError("Select the registered waterfront preset to publish this bank")
    # Re-evaluate from sealed native receipts. A missing decision or score is not a bank.
    score_file = workflow.root/"evaluation/scores.json"
    if not score_file.is_file():
        raise ValueError("Evaluate the registered reference before publishing the bank")
    score = evaluate(workflow, reference)
    rows, histories = [], set()
    for role in ("design", "evaluation"):
        for metrics in sorted((workflow.root/role).glob("iteration-*/metrics.json")):
            for row in read(metrics):
                b = Branch(**row["branch"])
                directory = b.directory(metrics.parent)
                result = read(directory/"audit_receipt.json")
                histories.add(result["history_sha256"])
                rows.append(dict(role=role, **row, directory=_location(directory, bank),
                                 run_files_sha256=sha(directory/"run_files.json"),
                                 audit_files_sha256=sha(directory/"audit_files.json"), measurements=result))
    counts = {role:sum(r["role"] == role for r in rows) for role in ("design","evaluation")}
    if len(histories) != 1 or counts["evaluation"] != score["native_branches"]:
        raise ValueError("The registered worlds do not share their actual pre-issue history")
    public = exp.input_directory/"observations"/(exp.protocol["counts_input"]+".csv")
    bank = Path(bank)
    previous = exp.workspace/"artifacts/paper_b_scene_bank/v1"
    if bank.resolve().is_relative_to(previous.resolve()):
        raise ValueError("Choose a separate destination for the corrected bank")
    with exclusive(bank):
        observations = bank/"L3/public/counts.csv"
        observations.parent.mkdir(parents=True, exist_ok=True)
        if observations.exists() and sha(observations) != sha(public):
            raise ValueError("Changed public release")
        if not observations.exists():
            with NamedTemporaryFile(dir=observations.parent, delete=False) as stream:
                tmp = Path(stream.name)
                stream.write(public.read_bytes())
            tmp.replace(observations)
        inherited = {n:v["archive"] for n,v in catalogue["levels"].items() if n != "L3"}
        # The legacy index is public-only. Never include its mixed evaluator manifest here.
        with_paths = [p for p in read(previous/"public_index.json")["input_files_only"] if p.split("/")[0] in inherited]
        public_paths = []
        for relative in with_paths:
            path = (previous/relative).resolve()
            if not path.is_relative_to(previous.resolve()) or not path.is_file():
                raise ValueError("Missing inherited public input "+relative)
            public_paths.append(_location(path, bank))
        freeze(bank/"public_index.json", {"input_files_only": [*public_paths, "L3/public/counts.csv"]})
        manifest = {"version":2, "levels":catalogue["levels"], "legacy_bank":_location(previous, bank),
                    "legacy_manifest_sha256":sha(previous/"manifest.json"),
                    "public_index_sha256":sha(bank/"public_index.json"), "public_counts_sha256":sha(observations),
                    "history_sha256":histories.pop(), "native_counts":counts, "branches":rows,
                    "decision_sha256":sha(workflow.root/"decision.json"), "reference_scores_sha256":sha(score_file),
                    "reference_scores":score, "q1":method_checks(exp.task, rows, score["comparisons"])}
        if manifest["q1"]["paired"]["accepted"] != read(workflow.root/"decision.json")["recommendation"]["accepted"]:
            raise ValueError("Independent library comparison disagrees with the sealed decision")
        freeze(bank/"manifest.json", manifest)
        if bank.resolve() == (previous.parent/"v2").resolve():
            write(bank.parent/"current.json", {"version":2, "manifest":"v2/manifest.json",
                  "public_index":"v2/public_index.json", "manifest_sha256":sha(bank/"manifest.json")})
    return {"version":2, "directory":str(bank), "native_counts":counts, "manifest_sha256":sha(bank/"manifest.json")}
