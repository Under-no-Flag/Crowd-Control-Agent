"""Paper C extension point. The gate checks every proposal before simulation."""
from typing import Protocol

from crowd_control_agent.contracts import Branch, DiagnosticBundle, ExtendedInitialState, TaskSpec, paired_branches


class Policy(Protocol):
    def plan(self, task: TaskSpec, initial: ExtendedInitialState,
             feedback: DiagnosticBundle) -> tuple[Branch, ...]: ...


class FixedPanel:
    def plan(self, task, initial, feedback):
        if feedback.completed:
            return ()
        return paired_branches(task, task.design_seeds)
