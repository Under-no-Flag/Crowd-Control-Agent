"""Built-in Paper B v2 scene adapters."""

from ..contracts import SceneAdapterRegistry
from .bund import TRACK_A as BUND_TRACK_A, BundSceneAdapter, load_bund_task_from_order
from .fuzimiao import TRACK_A as FUZIMIAO_TRACK_A, FuzimiaoSceneAdapter, load_fuzimiao_task_from_bank
from .itaewon import V21, ItaewonSceneAdapter, load_itaewon_task_from_bank
from .lkf import LKFSceneAdapter, load_lkf_task_from_bank


def builtin_registry(workspace=None) -> SceneAdapterRegistry:
    """Create an independent, extensible registry using frozen scene inputs."""
    original = ItaewonSceneAdapter(workspace)
    adapters = [original]
    if (original.workspace / "config/experiments/scenes/itaewon_mode_b_v2_1.json").is_file():
        adapters.append(ItaewonSceneAdapter(workspace, scene_id=V21))
    if (original.workspace / "config/experiments/fuzimiao/scene_b3.json").is_file():
        adapters.append(FuzimiaoSceneAdapter(workspace))
    if (original.workspace / "config/experiments/fuzimiao/scene_track_a_v1.json").is_file():
        adapters.append(FuzimiaoSceneAdapter(workspace, scene_id=FUZIMIAO_TRACK_A))
    if (original.workspace / "config/experiments/waterfront/bund_v2041_r3b.json").is_file():
        adapters.append(BundSceneAdapter(workspace))
    if (original.workspace / "config/experiments/waterfront/protocol_track_a_v1.json").is_file():
        adapters.append(BundSceneAdapter(workspace, scene_id=BUND_TRACK_A))
    if (original.workspace / "config/experiments/scenes/lkf_mode_b_v3.json").is_file():
        adapters.append(LKFSceneAdapter(workspace))
        if (original.workspace / "config/experiments/lkf/protocol_track_a_v1.json").is_file():
            adapters.append(LKFSceneAdapter(workspace, scene_id="lkf_mode_b_v3_track_a_v1"))
    return SceneAdapterRegistry(adapters)


__all__ = ["BundSceneAdapter", "load_bund_task_from_order",
           "FuzimiaoSceneAdapter", "load_fuzimiao_task_from_bank",
           "ItaewonSceneAdapter", "LKFSceneAdapter", "load_lkf_task_from_bank",
           "builtin_registry", "load_itaewon_task_from_bank"]
