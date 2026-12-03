"""Host wrapper that acquires single_console() lock before capturing MassMotion top-down basemaps."""

import json
import os
from pathlib import Path
import subprocess
import sys

THIS_DIR = Path(__file__).resolve().parent
ROOT_DIR = THIS_DIR.parent.parent.parent
sys.path.insert(0, str(ROOT_DIR / "src"))

from crowd_control_agent.orchestration.native_capacity import single_console

INSTALL = Path(
    os.environ.get("MASSMOTION_HOME", "C:/Program Files/Oasys/MassMotion 11.0")
)
CONSOLE = INSTALL / "MassMotionConsole.exe"


def main():
    job = {
        "out_dir": str(THIS_DIR),
        "scenes": {
            "station": {
                "model": str(ROOT_DIR / "models/anonymous_station/station.mm"),
                "target": [0.0, 2.5, 0.0],
                "distance_m": 800.0,
                "up": [0.0, 0.0, -1.0],
                "u_span": 148.0,
                "v_span": 49.6,
                "width_px": 2220,
                "height_px": 744,
            },
            "gorge": {
                "model": str(ROOT_DIR / "models/scenic_gorge/gorge.mm"),
                "target": [-7.5, 4.0, 8.75],
                "distance_m": 800.0,
                "up": [0.0, 0.0, 1.0],
                "u_span": 103.0,
                "v_span": 51.5,
                "width_px": 2200,
                "height_px": 1100,
            },
            "bund": {
                "model": str(ROOT_DIR / "artifacts/bund_behavior/bund_behavior.mm"),
                "target": [35.0, 1.5, 132.0],
                "distance_m": 900.0,
                "up": [1.0, 0.0, 0.0],
                "u_span": 308.0,
                "v_span": 154.0,
                "width_px": 2400,
                "height_px": 1200,
            },
        },
    }
    job_file = THIS_DIR / "capture_job.json"
    job_file.write_text(json.dumps(job, indent=2), encoding="utf8")
    worker = THIS_DIR / "capture_worker_sdk.py"
    args = [
        str(CONSOLE),
        "--project",
        str(INSTALL / "Examples/Journey_Simple.mm"),
        "--scriptfile",
        str(worker),
    ]
    print("Waiting politely for single_console() slot...")
    with single_console():
        res = subprocess.run(
            args,
            env={**os.environ, "TOPDOWN_CAPTURE_JOB": str(job_file)},
            capture_output=True,
            text=True,
        )
    print("Return code:", res.returncode)
    meta = json.loads((THIS_DIR / "basemaps_meta.json").read_text(encoding="utf8"))
    if not meta.get("success"):
        raise RuntimeError(meta.get("error", "Unknown capture error"))
    print("Captured all three MassMotion top-down basemaps successfully.")


def export_replays(job_path):
    """Export saved frames and figure-specific models in separate SDK hosts."""
    job_path = job_path.resolve()
    job = json.loads(job_path.read_text())
    for key in job["scenes"]:
        result = subprocess.run(
            [
                str(CONSOLE),
                "--project",
                str(INSTALL / "Examples/Journey_Simple.mm"),
                "--scriptfile",
                str(THIS_DIR / "capture_worker_sdk.py"),
            ],
            env={
                **os.environ,
                "TOPDOWN_CAPTURE_JOB": str(job_path),
                "FIGURE_SCENE": key,
            },
        )
        frame_path = Path(job["out_dir"]) / f"{key}_frame.json"
        if result.returncode or not frame_path.exists():
            raise RuntimeError(f"{key} replay capture failed ({result.returncode})")


if __name__ == "__main__":
    if len(sys.argv) == 3 and sys.argv[1] == "--export-replays":
        export_replays(Path(sys.argv[2]))
    else:
        main()
