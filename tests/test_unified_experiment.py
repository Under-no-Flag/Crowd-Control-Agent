from dataclasses import asdict, replace
from pathlib import Path

import pytest

from crowd_control_agent.config.experiment import resolve
from crowd_control_agent.config.registry import ModuleSpec, builtins
from crowd_control_agent.contracts import AreaCountRange, Branch, BranchResult, Count, paired_branches
from crowd_control_agent.evaluation.heldout import evaluate
from crowd_control_agent.methods.initialization import VisibleCounts
from crowd_control_agent.observations.gateway import publish
from crowd_control_agent.orchestration.experiment import Workflow
from crowd_control_agent.orchestration.panel import LaunchBudget, validate_plan
from crowd_control_agent.provenance import digest, exclusive, read, write
from crowd_control_agent.simulation.runner import verify_history


WORKSPACE = Path(__file__).resolve().parents[1]
REFERENCE = WORKSPACE / "config/experiments/heldout/quays_service.json"


def experiment(registry=None, **settings):
    return resolve(WORKSPACE, "paper_b_quays", registry or builtins(), settings)


class MeasuredFixture:
    """In-process adapter for lifecycle tests. Production uses the native simulator."""
    def identity(self):
        return {"engine": "test"}

    def run(self, branch, initial, directory, charge):
        file = directory / "measurement.json"
        if not file.is_file():
            charge()
            exits = {"usual": 100, "parallel": 103, "stagger": 109}
            if branch.scenario == "grouped":
                exits["stagger"] = 99
            result = BranchResult(branch, exits[branch.control], 1, 0, 2, str((branch.scenario, branch.seed)),
                                  digest(asdict(initial.observation_history)), "fixture")
            write(file, asdict(result))
        return self.verify(branch, initial, directory)

    def verify(self, branch, initial, directory):
        values = read(directory / "measurement.json")
        measured = Branch(**values.pop("branch"))
        assert measured == branch
        return BranchResult(branch, **values)


def test_four_layer_config_and_protected_protocol():
    exp = resolve(WORKSPACE, "paper_b_quays", builtins(),
                  {"workers": 2, "modules": {"assessment": "first_world"}},
                  {"workers": 1, "modules": {"assessment": "paired_all_worlds"}})
    assert exp.workers == 1 and exp.modules["assessment"].name == "paired_all_worlds"
    assert exp.task.design_budget == 6 and exp.task.reference_budget == 12
    assert experiment().workers == 2
    for change in ({"min_exit_gain_people": -1}, {"workers": True}, {"workers": 0}, {"workers": 3},
                   {"modules": {"policy": "absent"}}, {"modules": {"reference": "truth"}}):
        with pytest.raises(ValueError):
            experiment(**change)


def test_observations_respect_both_clocks_and_masks():
    task = replace(experiment().task, cutoff_s=20, issue_s=23)
    counts = [Count(20, 22, "join", 0), Count(21, 21, "join", 8),
              Count(19, 24, "join", 9), Count(18, 18, "arcade1", 17)]
    bundle = publish(counts, task)
    state = VisibleCounts().initialize(task, bundle)
    assert bundle.samples == (counts[0],)
    assert state.latest[0].people == 0 and "arcade1" in state.unknown_areas and "join" not in state.unknown_areas
    with pytest.raises(ValueError, match="Conflicting"):
        publish([counts[0], replace(counts[0], people=4)], task)


def test_cannot_open_holdout_without_valid_seal_and_caches_do_not_spend_budget(tmp_path):
    workflow = Workflow(experiment(), tmp_path, MeasuredFixture())
    with pytest.raises(ValueError, match="before evaluation"):
        evaluate(workflow, tmp_path / "missing-heldout.json")
    first = workflow.run()
    assert first["recommendation"]["accepted"] == ["parallel"]
    assert not (workflow.root / "evaluation").exists()
    assert first == workflow.run()
    assert len(read(workflow.root / "design/launches.json")) == 6
    wrong = tmp_path / "wrong.json"
    write(wrong, {"scene": "quays", "seeds": [1]})
    with pytest.raises(ValueError, match="commitment"):
        evaluate(workflow, wrong)
    assert not (workflow.root / "evaluation").exists()
    score = evaluate(workflow, REFERENCE)
    assert score["native_branches"] == 12 and score["recommended_world_action_pairs"] == 4
    assert score["conditional_failure_fraction"] == 0
    assert score == evaluate(workflow, REFERENCE)
    assert len(read(workflow.root / "evaluation/launches.json")) == 12
    seal = read(workflow.root / "decision.json")
    seal["recommendation"]["accepted"].append("stagger")
    write(workflow.root / "decision.json", seal)
    with pytest.raises(ValueError, match="seal"):
        evaluate(workflow, tmp_path / "missing-heldout.json")


def test_planner_cannot_drop_comparator_duplicate_a_query_or_exceed_budget(tmp_path):
    task = experiment().task
    all_queries = paired_branches(task, task.design_seeds)
    for invalid in (all_queries[1:], (*all_queries, all_queries[0]),
                    (replace(all_queries[0], seed=19), *all_queries[1:])):
        with pytest.raises(ValueError):
            validate_plan(task, invalid, task.design_seeds, 12)
    with pytest.raises(ValueError):
        validate_plan(task, all_queries, task.design_seeds, 5)
    ledger = LaunchBudget(tmp_path, 1)
    ledger.charge(all_queries[0])
    with pytest.raises(ValueError, match="exhausted"):
        LaunchBudget(tmp_path, 1).charge(all_queries[1])
    with exclusive(tmp_path):
        with pytest.raises(RuntimeError, match="lock"):
            with exclusive(tmp_path):
                pass


def test_replaceable_A_and_C_work_in_two_iterations(tmp_path):
    class CountBand(VisibleCounts):
        def initialize(self, task, observations):
            state = super().initialize(task, observations)
            return replace(state, cutoff_ranges=(AreaCountRange("join", 0, 2),))

    class OneScenarioAtATime:
        def plan(self, task, state, feedback):
            assert state.cutoff_ranges[0].maximum_people == 2
            assert all(not hasattr(r, "database_sha256") for r in feedback.completed)
            finished = {r.branch.scenario for r in feedback.completed}
            for world in task.scenarios:
                if world not in finished:
                    return tuple(b for b in paired_branches(task, task.design_seeds) if b.scenario == world)
            return ()

    registry = builtins()
    registry.register(ModuleSpec("initializer", "count_band", "test", CountBand))
    registry.register(ModuleSpec("policy", "per_scenario", "test", OneScenarioAtATime))
    exp = experiment(registry, modules={"initializer": "count_band", "policy": "per_scenario", "assessment": "first_world"})
    workflow = Workflow(exp, tmp_path, MeasuredFixture())
    first = workflow.run()
    assert len(first["rounds"]) == 2
    assert set(first["recommendation"]["accepted"]) == {"parallel", "stagger"}
    assert evaluate(workflow, REFERENCE)["failing_recommended_pairs"] == 2
    samples = replace(workflow.initial, observation_history=publish([Count(20, 22, "join", 0)], exp.task))
    archive = tmp_path / "stock.csv"
    archive.write_text("second,join\n20,0\n24,3\n", encoding="utf8")
    with pytest.raises(ValueError, match="initializer"):
        verify_history(archive, samples, 24)


def test_early_stop_keeps_conditional_failure_undefined(tmp_path):
    class Stop:
        def plan(self, task, state, feedback):
            return ()
    registry = builtins()
    registry.register(ModuleSpec("policy", "stop", "test", Stop))
    workflow = Workflow(experiment(registry, modules={"policy": "stop"}), tmp_path, MeasuredFixture())
    assert workflow.run()["status"] == "incomplete_design"
    score = evaluate(workflow, REFERENCE)
    assert not score["recommendation_issued"] and score["conditional_failure_fraction"] is None
