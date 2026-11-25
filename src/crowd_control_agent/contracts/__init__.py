"""Public, immutable inputs to experiment methods. Times are seconds, counts are people."""
from dataclasses import dataclass
from itertools import product


@dataclass(frozen=True)
class ControlSpec:
    name: str
    locations: tuple[str, ...]
    operation: str


@dataclass(frozen=True)
class SceneSpec:
    name: str
    areas: tuple[str, ...]
    scenarios: tuple[str, ...]
    controls: tuple[ControlSpec, ...]
    baseline: str
    opening_s: int
    exit_check_s: int
    sustained_s: int
    service_reference_people_per_m2: float


@dataclass(frozen=True)
class TaskSpec:
    experiment_id: str
    task_id: str
    scene: str
    cutoff_s: int
    issue_s: int
    areas: tuple[str, ...]
    visible: tuple[str, ...]
    scenarios: tuple[str, ...]
    controls: tuple[str, ...]
    baseline: str
    design_seeds: tuple[int, ...]
    design_budget: int
    reference_budget: int
    sustained_s: int
    min_exit_gain_people: int


@dataclass(frozen=True, order=True)
class Count:
    observed_at_s: int
    available_at_s: int
    sensor: str
    people: int


@dataclass(frozen=True)
class ObservationBundle:
    samples: tuple[Count, ...]


@dataclass(frozen=True)
class AreaCountRange:
    area: str
    minimum_people: int
    maximum_people: int


@dataclass(frozen=True)
class ExtendedInitialState:
    """Measured counts and their times. An unmeasured area has no Count."""
    latest: tuple[Count, ...]
    unknown_areas: tuple[str, ...]
    observation_history: ObservationBundle
    # An initializer may constrain simulated stocks at the cutoff using public evidence.
    cutoff_ranges: tuple[AreaCountRange, ...] = ()


@dataclass(frozen=True, order=True)
class Branch:
    scenario: str
    control: str
    seed: int

    def directory(self, iteration):
        return iteration / self.scenario / self.control / str(self.seed)


def paired_branches(task, seeds):
    return tuple(Branch(*v) for v in product(task.scenarios, task.controls, seeds))


@dataclass(frozen=True)
class BranchDiagnostic:
    branch: Branch
    completed_at_check: int
    longest_core_s: int
    longest_origin_s: int
    longest_receiving_s: int


@dataclass(frozen=True)
class DiagnosticBundle:
    remaining_runs: int
    visible_samples: int
    completed: tuple[BranchDiagnostic, ...] = ()


@dataclass(frozen=True)
class BranchResult(BranchDiagnostic):
    demand_sha256: str
    public_sha256: str
    database_sha256: str


@dataclass(frozen=True)
class ControlPlanResult:
    accepted: tuple[str, ...]
    fallback: str
    # Minima across assessed scenario-seed pairs. Nonnegative margins pass.
    min_exit_margin_people: dict[str, int]
    min_duration_margin_s: dict[str, int]
    pairs_per_candidate: int
