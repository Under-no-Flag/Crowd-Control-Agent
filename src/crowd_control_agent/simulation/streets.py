"""Adapter for the editable street models and the embedded MassMotion 11 worker."""
from pathlib import Path

from . import festival_streets
from .massmotion import run_native_job


def native_sources(workspace):
    scripts = workspace / "scripts"
    files = [
        "paper_b_festival_streets_native_sdk.py", "build_paper_b_festival_streets_sdk.py",
        "build_paper_b_scenic_gorge_sdk.py", "build_paper_b_station_sdk.py",
        "reference_camera_sdk.py", "reference_network_sdk.py",
    ]
    sources = {name: scripts / name for name in files}
    # The v1 archive names the original bytes under their historical module name.
    sources["paper_b_festival_streets.py"] = Path(festival_streets.__file__)
    return sources


def run_stage(workspace, model, cfg, scene, mode, directory, *, before_launch=None, **branch):
    stem = cfg["scenes"][scene]["stem"]
    products = {
        "build": [stem + ".mm"],
        "run": [stem + ".mmdb", "playback.mm", "frames.csv", "visitors.csv", "population.csv"],
        "audit": ["archive_counts.csv", "shop_checks.csv"],
        "capture": ["overview.png", "detail.png"],
    }
    scripts = workspace / "scripts"
    job = dict(mode=mode, scene=scene, folder=str(directory), model=str(model),
               scripts=str(scripts), config=cfg, **branch)
    return run_native_job(directory, job, products[mode], scripts / "paper_b_festival_streets_native_sdk.py",
                          "FESTIVAL_STREET_JOB", before_launch)
