"""Built-in Paper B v2 scene adapters."""

from ..contracts import SceneAdapterRegistry
from .itaewon import V21, ItaewonSceneAdapter, load_itaewon_task_from_bank


def builtin_registry(workspace=None) -> SceneAdapterRegistry:
    """Create an independent, extensible registry using frozen scene inputs."""
    original = ItaewonSceneAdapter(workspace)
    adapters = [original]
    if (original.workspace / "config/experiments/scenes/itaewon_mode_b_v2_1.json").is_file():
        adapters.append(ItaewonSceneAdapter(workspace, scene_id=V21))
    return SceneAdapterRegistry(adapters)


__all__ = ["ItaewonSceneAdapter", "builtin_registry", "load_itaewon_task_from_bank"]
