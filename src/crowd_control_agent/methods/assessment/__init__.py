"""Paper B methods consume paired simulation results, without access to held-out runs."""
from typing import Protocol

from crowd_control_agent.contracts import BranchResult, ControlPlanResult, TaskSpec


class Assessment(Protocol):
    def assess(self, task: TaskSpec, results: tuple[BranchResult, ...]) -> ControlPlanResult: ...


def paired_margins(task, result, baseline):
    if (result.branch.seed, result.branch.scenario, result.demand_sha256, result.public_sha256) != (
        baseline.branch.seed, baseline.branch.scenario, baseline.demand_sha256, baseline.public_sha256
    ):
        raise ValueError("Paired branches have different histories, visitors or random seeds")
    longest = max(result.longest_core_s, result.longest_origin_s, result.longest_receiving_s)
    # A duration equal to the sustained threshold already fails, on the one-second grid.
    return (result.completed_at_check - baseline.completed_at_check - task.min_exit_gain_people,
            task.sustained_s - 1 - longest)


class PairedServiceScreen:
    def __init__(self, first_scenario_only=False):
        self.first_scenario_only = first_scenario_only

    def assess(self, task, results):
        baselines = {(r.branch.scenario, r.branch.seed): r for r in results if r.branch.control == task.baseline}
        exit_margins, duration_margins = {}, {}
        for control in task.controls:
            if control == task.baseline:
                continue
            margins = [paired_margins(task, r, baselines[r.branch.scenario, r.branch.seed])
                       for r in results if r.branch.control == control
                       and (not self.first_scenario_only or r.branch.scenario == task.scenarios[0])]
            exit_margins[control] = min(x for x, _ in margins)
            duration_margins[control] = min(y for _, y in margins)
        accepted = tuple(c for c in exit_margins if min(exit_margins[c], duration_margins[c]) >= 0)
        pairs = len(task.design_seeds) * (1 if self.first_scenario_only else len(task.scenarios))
        return ControlPlanResult(accepted, task.baseline, exit_margins, duration_margins, pairs)
