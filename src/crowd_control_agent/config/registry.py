"""Select independent method implementations by role, name, version and scene."""
from dataclasses import dataclass
import inspect
from pathlib import Path
from typing import Callable

from crowd_control_agent.methods.assessment import PairedServiceScreen
from crowd_control_agent.methods.initialization import VisibleCounts
from crowd_control_agent.methods.policies import FixedPanel
from crowd_control_agent.provenance import sha


# Offline readers are intentionally outside the native runner registry.
STEP0_PRESETS = {
    "paper_b_step0_v4_audit": "v4_audit",
    "paper_b_step0_v5_sandbox": "v5_sandbox",
    "paper_b_step0_v5_gate": "v5_gate",
    "paper_b_v5_champion_eval": "v5_gate",
    "paper_b_v5_1_champion_eval": "v5_1_gate",
}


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


@dataclass(frozen=True)
class TrackAAssessment:
    """Load priced-ledger methods only when selected, keeping panel runners lightweight."""

    name: str
    version: str
    load: Callable[[], Callable]
    role = "assessment"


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
        if isinstance(spec, TrackAAssessment):
            # These native panel adapters call assess(task, results). Track A
            # has its own scene registry and supplies a priced query ledger.
            if scene in self.scenes:
                raise ValueError(f"Assessment '{name}' requires a Track A ledger")
            return ModuleSpec(role, name, spec.version, spec.load())
        if spec is None or (spec.scenes and scene not in spec.scenes):
            raise ValueError(f"Incompatible or unknown {role} '{name}' for {scene}")
        return spec


def _load_physres_v5():
    from crowd_control_agent.methods.assessment.paper_b_v2.physres_v5 import PhysResActiveV5
    return PhysResActiveV5


def _load_physres_v5_1():
    from crowd_control_agent.methods.assessment.paper_b_v2.physres_v5_1 import PhysResActiveV51
    return PhysResActiveV51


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
    registry.register(TrackAAssessment("ours_physres_active_v5", "5", _load_physres_v5))
    registry.register(TrackAAssessment("ours_physres_active_v5_1", "5.1", _load_physres_v5_1))
    registry.register_scene(SceneAdapter("bund_waterfront", "2", load_bund, BundRunner))
    registry.register(ModuleSpec("assessment", "bund_wait_and_service", "1", BundAssessment, ("bund_waterfront",)))
    return registry
