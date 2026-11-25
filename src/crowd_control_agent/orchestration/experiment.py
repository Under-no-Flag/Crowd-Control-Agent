"""Coordinate the public task, bounded paired simulations and an immutable decision."""
from dataclasses import asdict
from datetime import datetime, timezone
import json
from pathlib import Path
import subprocess

from crowd_control_agent.contracts import Branch, BranchDiagnostic, ControlPlanResult, DiagnosticBundle, paired_branches
from crowd_control_agent.observations.gateway import read_public
from crowd_control_agent.provenance import digest, exclusive, freeze, read, sha, write
from .panel import execute_panel, validate_plan


class Workflow:
    def __init__(self, experiment, output, runner=None):
        self.exp = experiment
        self.task = experiment.task
        self.root = Path(output).resolve() / self.task.experiment_id / self.task.task_id
        self.runner = runner if runner is not None else experiment.adapter.runner(experiment)
        self.policy = experiment.modules["policy"].factory()
        self.assessment = experiment.modules["assessment"].factory()
        file = experiment.input_directory / "observations" / (experiment.protocol["counts_input"] + ".csv")
        public = read_public(file, self.task)
        self.initial = experiment.modules["initializer"].factory().initialize(self.task, public)
        latest = {v.sensor: v for v in public.samples}
        if (self.initial.observation_history != public
                or set(self.initial.latest) != set(latest.values())
                or set(self.initial.unknown_areas) != set(self.task.areas) - latest.keys()):
            raise ValueError("The initializer changed the released camera history")
        for band in self.initial.cutoff_ranges:
            if (band.area not in self.task.areas or type(band.minimum_people) is not int
                    or type(band.maximum_people) is not int or not 0 <= band.minimum_people <= band.maximum_people):
                raise ValueError("Invalid initial occupancy range")

    def proposal(self, completed):
        diagnostics = tuple(BranchDiagnostic(r.branch, r.completed_at_check, r.longest_core_s, r.longest_origin_s,
                                             r.longest_receiving_s) for r in completed)
        feedback = DiagnosticBundle(self.task.design_budget - len(completed),
                                    len(self.initial.observation_history.samples), diagnostics)
        return tuple(self.policy.plan(self.task, self.initial, feedback))

    def registration(self):
        package = Path(__file__).resolve().parents[1]
        return {"config": self.exp.scientific_config(), "initial": asdict(self.initial),
                "sources": {p.relative_to(package).as_posix(): sha(p) for p in sorted(package.rglob("*.py"))},
                "simulation": self.runner.identity()}

    def record_environment(self):
        path = self.root / "environment.json"
        if not path.exists():
            def git(*args):
                try:
                    return subprocess.check_output(["git", *args], cwd=self.exp.workspace,
                                                   stderr=subprocess.DEVNULL, text=True).strip()
                except (OSError, subprocess.CalledProcessError):
                    return None
            write(path, {"git_head": git("rev-parse", "HEAD"),
                         "git_status": git("status", "--porcelain"), "initial_workers": self.exp.workers})

    def record_execution(self, stage):
        # The worker count may change on resume without changing the scientific registration.
        with (self.root / "executions.jsonl").open("a", encoding="utf8") as stream:
            entry = {"stage": stage, "workers": self.exp.workers, "utc": datetime.now(timezone.utc).isoformat(),
                     "registration_sha256": sha(self.root / "registration.json")}
            stream.write(json.dumps(entry) + "\n")

    def decision(self, results, rounds):
        expected = set(paired_branches(self.task, self.task.design_seeds))
        complete = {r.branch for r in results} == expected
        result = (self.assessment.assess(self.task, tuple(results)) if complete else
                  ControlPlanResult((), self.task.baseline, {}, {}, 0))
        if (result.fallback != self.task.baseline or len(set(result.accepted)) != len(result.accepted)
                or any(c not in self.task.controls or c == self.task.baseline for c in result.accepted)):
            raise ValueError("Assessment returned an unregistered intervention")
        instructions = [asdict(c) for c in self.exp.scene.controls if c.name in result.accepted]
        return {"status": "assessed" if complete else "incomplete_design", "control_details": instructions,
                "registration_sha256": sha(self.root / "registration.json"), "rounds": rounds,
                "verified_design_branches": len(results), "recommendation": asdict(result)}

    def run(self):
        with exclusive(self.root):
            freeze(self.root / "registration.json", self.registration())
            self.record_environment()
            self.record_execution("run")
            if (self.root / "decision.json").is_file():
                return self.verify_decision()
            if (self.root / "evaluation").exists():
                raise ValueError("Held-out results exist without their sealed decision")
            results, rounds = [], []
            while True:
                plan = self.proposal(results)
                if not plan:
                    break
                if {b for b in plan} & {r.branch for r in results}:
                    raise ValueError("Policy requested a completed branch")
                validate_plan(self.task, plan, self.task.design_seeds, self.task.design_budget - len(results), partial=True)
                directory = self.root / "design" / f"iteration-{len(rounds):03}"
                batch = execute_panel(directory, self.task, plan, self.task.design_seeds, self.task.design_budget,
                                      self.runner, self.initial, self.exp.workers, partial=True)
                results.extend(batch)
                rounds.append({"plan": sha(directory / "plan.json"), "metrics": sha(directory / "metrics.json")})
            sealed = self.decision(results, rounds)
            freeze(self.root / "decision.json", sealed)
            return read(self.root / "decision.json")

    def verify_decision(self):
        decision_path = self.root / "decision.json"
        if not decision_path.is_file():
            raise ValueError("Seal the public design with the run command before evaluation")
        if digest(read(self.root / "registration.json")) != digest(self.registration()):
            raise ValueError("The current inputs, engine or modules differ from the sealed registration")
        sealed = read(decision_path)
        results, rounds = [], []
        for i, _ in enumerate(sealed["rounds"]):
            directory = self.root / "design" / f"iteration-{i:03}"
            plan = tuple(Branch(**r) for r in read(directory / "plan.json"))
            if self.proposal(results) != plan:
                raise ValueError("Stored design differs from the registered policy")
            validate_plan(self.task, plan, self.task.design_seeds, self.task.design_budget - len(results), partial=True)
            batch = [self.runner.verify(b, self.initial, b.directory(directory)) for b in plan]
            if digest([asdict(r) for r in batch]) != digest(read(directory / "metrics.json")):
                raise ValueError("Sealed metrics differ from the native design artifacts")
            results.extend(batch)
            rounds.append({"plan": sha(directory / "plan.json"), "metrics": sha(directory / "metrics.json")})
        if self.proposal(results) or digest(sealed) != digest(self.decision(results, rounds)):
            raise ValueError("Decision or supporting evidence differs from the seal")
        return sealed
