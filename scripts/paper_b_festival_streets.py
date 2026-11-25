"""Compatibility imports for historical scripts and the embedded MassMotion interpreter."""
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

from crowd_control_agent.simulation.festival_streets import (
    CONTROLS, Cell, Visitor, cells, quay_doors, sensors, validate, visitors, waypoints,
)
