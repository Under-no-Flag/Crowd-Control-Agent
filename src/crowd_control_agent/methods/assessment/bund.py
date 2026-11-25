"""Paired screening of blocked time, local trip completions and spatial exposure."""
from dataclasses import dataclass

from crowd_control_agent.contracts import ControlPlanResult
from . import paired_margins


@dataclass(frozen=True)
class BundDecision(ControlPlanResult):
    min_wait_margin_person_s: dict[str, int]


class BundAssessment:
    def comparison(self, task, result, baseline):
        gain, duration = paired_margins(task, result, baseline)
        wait = baseline.blocked_person_s - result.blocked_person_s
        return {"exit_margin_people": gain, "duration_margin_s": duration, "wait_margin_person_s": wait,
                "active_travel_delta_person_s": result.travel_person_s - baseline.travel_person_s,
                "passed": min(gain, duration, wait) >= 0}

    def assess(self, task, results):
        base = {(r.branch.scenario, r.branch.seed): r for r in results if r.branch.control == task.baseline}
        exits, durations, waits = {}, {}, {}
        for action in task.controls:
            if action == task.baseline:
                continue
            comparisons = [self.comparison(task, r, base[r.branch.scenario, r.branch.seed])
                           for r in results if r.branch.control == action]
            exits[action] = min(r["exit_margin_people"] for r in comparisons)
            durations[action] = min(r["duration_margin_s"] for r in comparisons)
            waits[action] = min(r["wait_margin_person_s"] for r in comparisons)
        accepted = tuple(c for c in exits if min(exits[c], durations[c], waits[c]) >= 0)
        return BundDecision(accepted, task.baseline, exits, durations, len(base), waits)
