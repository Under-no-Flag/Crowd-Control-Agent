"""Only the offline evaluator opens the committed holdout, after verifying the decision."""
from dataclasses import asdict

from crowd_control_agent.config.experiment import seeds
from crowd_control_agent.contracts import paired_branches
from crowd_control_agent.methods.assessment import paired_margins
from crowd_control_agent.orchestration.panel import execute_panel, validate_plan
from crowd_control_agent.provenance import digest, exclusive, freeze, read, sha


def evaluate(workflow, reference_file):
    task = workflow.task
    with exclusive(workflow.root):
        sealed = workflow.verify_decision()
        workflow.record_execution("evaluate")
        reference = read(reference_file)
        if (set(reference) != {"scene", "seeds"} or reference["scene"] != task.scene
                or digest(reference) != workflow.exp.protocol["reference_digest"]):
            raise ValueError("Held-out inputs differ from the registered commitment")
        reference_seeds = seeds(reference["seeds"])
        if set(reference_seeds).intersection(task.design_seeds):
            raise ValueError("Held-out and design random orders overlap")
        plan = paired_branches(task, reference_seeds)
        validate_plan(task, plan, reference_seeds, task.reference_budget)
        directory = workflow.root / "evaluation"
        decision_sha = sha(workflow.root / "decision.json")
        freeze(directory / "reference.json", {"decision_sha256": decision_sha, "reference": reference})
        results = execute_panel(directory / "iteration-000", task, plan, reference_seeds, task.reference_budget,
                                workflow.runner, workflow.initial, workflow.exp.workers)
        accepted = sealed["recommendation"]["accepted"]
        baseline = {(r.branch.scenario, r.branch.seed): r for r in results if r.branch.control == task.baseline}
        comparisons = []
        for r in results:
            if r.branch.control == task.baseline:
                continue
            matched = baseline[r.branch.scenario, r.branch.seed]
            if hasattr(workflow.assessment, "comparison"):
                margins = workflow.assessment.comparison(task, r, matched)
            else:
                gain, time = paired_margins(task, r, matched)
                margins = {"exit_margin_people": gain, "duration_margin_s": time, "passed": min(gain, time) >= 0}
            comparisons.append({**asdict(r.branch), "recommended": r.branch.control in accepted, **margins})
        issued = [c for c in comparisons if c["recommended"]]
        harmful = sum(not c["passed"] for c in issued)
        score = {"decision_sha256": decision_sha, "native_branches": len(results), "case_histories": 1,
                 "recommendation_issued": bool(accepted), "recommended_world_action_pairs": len(issued),
                 "failing_recommended_pairs": harmful, "conditional_failure_fraction": harmful / len(issued) if issued else None,
                 "comparisons": comparisons}
        freeze(directory / "scores.json", score)
        return score
