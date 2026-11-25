"""Budget, pairing and branch identity checks apply equally to all methods."""
from concurrent.futures import ThreadPoolExecutor
from dataclasses import asdict
from threading import Lock

from crowd_control_agent.contracts import paired_branches
from crowd_control_agent.provenance import freeze, read, write


def validate_plan(task, plan, seeds, budget, *, partial=False):
    expected = set(paired_branches(task, seeds))
    if partial:
        groups = {(b.scenario, b.seed) for b in plan}
        expected = {b for b in expected if (b.scenario, b.seed) in groups}
    if not plan or len(plan) > budget or len(plan) != len(expected) or set(plan) != expected:
        raise ValueError("Plan must contain each registered world, seed and control exactly once within budget")


class LaunchBudget:
    def __init__(self, directory, limit):
        self.path = directory / "launches.json"
        self.limit = limit
        self.lock = Lock()

    def charge(self, branch):
        with self.lock:
            launches = read(self.path) if self.path.exists() else []
            if len(launches) >= self.limit:
                raise ValueError("Native launch budget exhausted, including interrupted attempts")
            write(self.path, [*launches, asdict(branch)])


def execute_panel(directory, task, plan, seeds, limit, runner, initial, workers, partial=False):
    validate_plan(task, plan, seeds, limit, partial=partial)
    freeze(directory / "plan.json", [asdict(b) for b in plan])
    budget = LaunchBudget(directory.parent, limit)

    def run(branch):
        outcome = runner.run(branch, initial, branch.directory(directory), lambda: budget.charge(branch))
        if outcome.branch != branch:
            raise ValueError("Adapter returned a measurement for a different branch")
        return outcome

    with ThreadPoolExecutor(max_workers=workers) as pool:
        results = tuple(pool.map(run, plan))
    for world, seed in {(b.scenario, b.seed) for b in plan}:
        inputs = {(r.demand_sha256, r.public_sha256) for r in results
                  if r.branch.scenario == world and r.branch.seed == seed}
        if len(inputs) != 1:
            raise ValueError(f"Unpaired visitor inputs or pre-opening histories for {world}/{seed}")
    freeze(directory / "metrics.json", [asdict(r) for r in results])
    return results
