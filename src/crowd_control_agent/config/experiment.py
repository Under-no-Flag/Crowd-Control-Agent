"""Resolve framework defaults, preset, user settings and CLI under a fixed protocol."""
from dataclasses import asdict, dataclass
from pathlib import Path
import re

from crowd_control_agent.config.registry import SceneAdapter
from crowd_control_agent.contracts import SceneSpec, TaskSpec
from crowd_control_agent.orchestration.native_capacity import MAX_WORKERS
from crowd_control_agent.provenance import read


DEFAULTS = {"workers": MAX_WORKERS, "modules": {"initializer": "visible_counts", "policy": "fixed_panel",
                                     "assessment": "paired_all_worlds"}}


def identifier(value):
    if not isinstance(value, str) or not re.fullmatch("[a-zA-Z0-9][a-zA-Z0-9_-]*", value):
        raise ValueError(f"Invalid identifier {value!r}")
    return value


def positive(value, name):
    if type(value) is not int or value < 1:
        raise ValueError(f"{name} must be a positive integer")
    return value


def names(values, allowed, name):
    if (not isinstance(values, list) or not values or any(v not in allowed for v in values)
            or len(values) != len(set(values))):
        raise ValueError(f"Invalid or duplicate {name}")
    return tuple(values)


def seeds(values):
    if not isinstance(values, list) or not values:
        raise ValueError("Expected a nonempty seed list")
    result = tuple(positive(v, "seed") for v in values)
    if len(set(result)) != len(result) or max(result) > 2**31 - 1:
        raise ValueError("Invalid or duplicate native seeds")
    return result


def overlay(defaults, change):
    if not isinstance(change, dict) or change.keys() - defaults.keys():
        raise ValueError(f"Unknown or protected configuration field in {change!r}")
    result = dict(defaults)
    for key, value in change.items():
        if isinstance(defaults[key], dict):
            result[key] = overlay(defaults[key], value)
        elif type(value) is not type(defaults[key]):
            raise ValueError(f"Invalid type for {key}")
        else:
            result[key] = value
    return result


@dataclass
class Experiment:
    workspace: Path
    task: TaskSpec
    protocol: dict
    scene: SceneSpec
    adapter: SceneAdapter
    native_config: dict
    modules: dict
    workers: int

    def scientific_config(self):
        return {"task": asdict(self.task), "protocol": self.protocol, "scene": asdict(self.scene),
                "adapter": {"name": self.adapter.name, "version": self.adapter.version}, "native": self.native_config,
                "modules": {role: m.identity() for role, m in self.modules.items()}}

    @property
    def input_directory(self):
        return self.workspace / "config/experiments"


def resolve(workspace, preset, registry, user=None, cli=None):
    workspace = Path(workspace).resolve()
    base = workspace / "config/experiments"
    definition = read(base / "presets" / (identifier(preset) + ".json"))
    if set(definition) != {"protocol", "settings"}:
        raise ValueError("Invalid experiment preset")
    settings = overlay(DEFAULTS, definition["settings"])
    for layer in (user, cli):
        if layer is not None:
            settings = overlay(settings, layer)
    workers = positive(settings["workers"], "workers")
    if workers > MAX_WORKERS:
        raise ValueError(f"At most {MAX_WORKERS} local MassMotion workers may be selected")
    protocol = read(base / "protocols" / (identifier(definition["protocol"]) + ".json"))
    fields = ("experiment_id task_id scene cutoff_s issue_s visible scenarios controls baseline design_seeds "
              "design_budget reference_budget sustained_s min_exit_gain_people scene_options counts_input "
              "reference_digest exit_check_s service_reference_people_per_m2")
    if set(protocol) != set(fields.split()):
        raise ValueError("Unknown or missing protocol field")
    scene = identifier(protocol["scene"])
    design = seeds(protocol["design_seeds"])
    adapter = registry.scene(scene)
    spec, native = adapter.load(workspace, scene, protocol["scene_options"], design)
    controls = names(protocol["controls"], [c.name for c in spec.controls], "control")
    worlds = names(protocol["scenarios"], spec.scenarios, "scenario")
    cutoff = positive(protocol["cutoff_s"], "cutoff_s")
    issue = positive(protocol["issue_s"], "issue_s")
    if any(protocol[k] != getattr(spec, k) or type(protocol[k]) is not type(getattr(spec, k))
           for k in ("sustained_s", "exit_check_s", "service_reference_people_per_m2")):
        raise ValueError("Protocol units, service line or observation horizon differ from the scene")
    if (not cutoff <= issue == spec.opening_s < spec.exit_check_s
            or len(controls) < 2 or protocol["baseline"] != spec.baseline or spec.baseline not in controls):
        raise ValueError("Invalid issue clocks or missing matched usual-operation control")
    budget = positive(protocol["design_budget"], "design_budget")
    if len(controls) * len(worlds) * len(design) > budget:
        raise ValueError("Design exceeds its native simulation budget")
    if (type(protocol["min_exit_gain_people"]) is not int or protocol["min_exit_gain_people"] < 0
            or not re.fullmatch("[0-9a-f]{64}", protocol["reference_digest"])):
        raise ValueError("Invalid service margin or held-out commitment")
    identifier(protocol["counts_input"])
    task = TaskSpec(identifier(protocol["experiment_id"]), identifier(protocol["task_id"]), scene,
                    cutoff, issue, spec.areas, names(protocol["visible"], spec.areas, "visible sensor"), worlds,
                    controls, protocol["baseline"], design, budget, positive(protocol["reference_budget"], "reference_budget"),
                    protocol["sustained_s"], protocol["min_exit_gain_people"])
    modules = {role: registry.resolve(role, name, scene) for role, name in settings["modules"].items()}
    return Experiment(workspace, task, protocol, spec, adapter, native, modules, workers)
