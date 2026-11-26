"""MassMotion 11 console entry for models containing native gate events."""
import json
import os
from pathlib import Path
import runpy
import sys
from unittest.mock import patch

import massmotion_11_0 as mm


def movement_surfaces(project):
    return [*project.get_floors(), *project.get_stairs(), *project.get_ramps(), *project.get_links()]


def execute():
    job = json.loads(Path(os.environ["BUND_WATERFRONT_JOB"]).read_bytes())
    worker = Path(job["src"])/"crowd_control_agent/simulation/bund_native.py"
    # SDK 11.0.12 crashes while wrapping all objects in an EventGate project, including
    # the shipped PlatformCapacityManagement example. The reused worker needs only
    # the traversable surfaces' IDs and names. Scope the workaround to this process.
    with patch.object(mm.Project, "get_objects", movement_surfaces), patch.object(sys, "argv", [str(worker)]):
        runpy.run_path(str(worker), run_name="__main__")


execute()
