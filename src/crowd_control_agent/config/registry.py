"""Select independent method implementations by role, name, version and scene."""
from dataclasses import dataclass
import inspect
from pathlib import Path
from typing import Callable

from crowd_control_agent.methods.assessment import PairedServiceScreen
from crowd_control_agent.methods.initialization import VisibleCounts
from crowd_control_agent.methods.policies import FixedPanel
from crowd_control_agent.provenance import sha


@dataclass(frozen=True)
class ModuleSpec:
    role: str
    name: str
    version: str
    factory: Callable
    scenes: tuple[str, ...] = ()

    def identity(self):
        source = inspect.getsourcefile(self.factory)
        return {"name": self.name, "version": self.version,
                "implementation": self.factory.__module__ + "." + self.factory.__qualname__,
                "source_sha256": sha(Path(source)) if source and Path(source).is_file() else None}


@dataclass(frozen=True)
class SceneAdapter:
    name: str
    version: str
    load: Callable
    runner: Callable


class Registry:
    def __init__(self):
        self.modules = {}
        self.scenes = {}

    def register_scene(self, adapter):
        if adapter.name in self.scenes:
            raise ValueError(f"Duplicate scene adapter {adapter.name}")
        self.scenes[adapter.name] = adapter

    def scene(self, name):
        if name not in self.scenes:
            raise ValueError(f"No registered scene adapter for {name}")
        return self.scenes[name]

    def register(self, spec):
        key = (spec.role, spec.name)
        if spec.role not in ("initializer", "assessment", "policy") or key in self.modules:
            raise ValueError(f"Unknown role or duplicate module {key}")
        self.modules[key] = spec

    def resolve(self, role, name, scene):
        spec = self.modules.get((role, name))
        if spec is None or (spec.scenes and scene not in spec.scenes):
            raise ValueError(f"Incompatible or unknown {role} '{name}' for {scene}")
        return spec


def builtins():
    from crowd_control_agent.methods.assessment.bund import BundAssessment
    from crowd_control_agent.simulation.bund import BundRunner, load_bund
    from crowd_control_agent.simulation.runner import StreetRunner, load_street
    registry = Registry()
    registry.register(ModuleSpec("initializer", "visible_counts", "1", VisibleCounts))
    registry.register(ModuleSpec("policy", "fixed_panel", "1", FixedPanel))
    streets = ("quays", "terraces")
    for name in streets:
        registry.register_scene(SceneAdapter(name, "1", load_street, StreetRunner))
    registry.register(ModuleSpec("assessment", "paired_all_worlds", "1", PairedServiceScreen, streets))
    registry.register(ModuleSpec("assessment", "first_world", "1", lambda: PairedServiceScreen(True), streets))
    registry.register_scene(SceneAdapter("bund_waterfront", "2", load_bund, BundRunner))
    registry.register(ModuleSpec("assessment", "bund_wait_and_service", "1", BundAssessment, ("bund_waterfront",)))
    return registry
