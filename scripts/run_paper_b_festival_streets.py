"""Compatibility CLI for the original festival street panel."""
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

from crowd_control_agent.experiments.street_panel import (
    CONSOLE, MODELS, PRESET, ROOT, SCRIPTS, SOURCES, WORKER, capture_panel, cells, exclusive, folder,
    main, native, panel_cells, prepare, read, sha, validate, write,
)

if __name__ == "__main__":
    main()
