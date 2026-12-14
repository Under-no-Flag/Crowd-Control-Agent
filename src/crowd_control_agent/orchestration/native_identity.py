"""Identify the native engine and physical inputs for multi-site simulations."""
from crowd_control_agent.provenance import sha
from crowd_control_agent.simulation.massmotion import CONSOLE
from .native_source_profile import source_digests


def native_identity(workspace,spec):
    package=workspace/"src/crowd_control_agent"
    # Physical adapters used by the native protocols. Independent lane construction
    # and post-hoc ramp analysis have their own registrations.
    modules = {
        "simulation": ("__init__", "bund", "bund_native", "bund_visits", "comparison",
                       "festival_streets", "massmotion", "paired_history", "playback", "runner", "streets"),
        "analysis": ("__init__", "bund_legacy", "bund_queue", "bund_replay", "series", "streets"),
        "provenance": ("__init__",), "contracts": ("__init__",),
    }
    files = {package/group/(name+".py") for group, names in modules.items() for name in names}
    files.update(workspace/c["model"] for c in spec["tasks"])
    files.update(workspace/p for p in ["config/geometry/bund_behavior_layout.json","artifacts/bund_behavior/bund_behavior.mm"])
    files.update((workspace/"models").rglob("*.mm"))
    for name in ["paper_b_station_native_sdk","paper_b_station_policy","run_paper_b_station_receivers",
                 "build_paper_b_station_sdk","paper_b_scenic_gorge_native_sdk","paper_b_scenic_gorge",
                 "build_paper_b_scenic_gorge_sdk","run_paper_b_scenic_gorge","score_paper_b_scenic_gorge",
                 "audit_paper_b_gorge_return","paper_b_festival_streets_native_sdk","paper_b_festival_streets",
                 "build_paper_b_festival_streets_sdk","reference_camera_sdk","reference_network_sdk"]:
        files.add(workspace/"scripts"/(name+".py"))
    return {"protocol":spec,"engine":sha(CONSOLE),"inputs":source_digests(workspace,files)}
