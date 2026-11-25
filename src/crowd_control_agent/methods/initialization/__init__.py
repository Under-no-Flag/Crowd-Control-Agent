"""Paper A extension point. Initialization sees only the published observations."""
from typing import Protocol

from crowd_control_agent.contracts import ExtendedInitialState, ObservationBundle, TaskSpec


class Initializer(Protocol):
    def initialize(self, task: TaskSpec, observations: ObservationBundle) -> ExtendedInitialState: ...


class VisibleCounts:
    def initialize(self, task, observations):
        latest = {v.sensor: v for v in observations.samples}
        return ExtendedInitialState(tuple(latest[k] for k in task.areas if k in latest),
                                    tuple(k for k in task.areas if k not in latest), observations)
