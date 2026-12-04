"""Shared visual constants for Matplotlib experiment figures; palettes stay local."""
from pathlib import Path
import matplotlib.pyplot as plt

STYLE_PATH = Path(__file__).with_name("experiment.mplstyle")
FONT = {"heading": 9, "panel": 7.5, "axis": 8, "body": 7.5, "tick": 7, "note": 7}
LINE = {"data": 1.0, "interval": 1.2, "cap": .8, "zero": .9, "axis": .7, "grid": .45}
MARKER = {"size": 2.6, "edge": .6}
INK = {"text": "#26333f", "muted": "#4d5862", "axis": "#7d8790",
       "zero": "#58636d", "grid": "#dfe4e8", "band": "#f0f3f5", "rule": "#cbd3da"}
WIDTH_MM = {"single": 90, "medium": 140, "full": 190}


def apply_style():
    """Apply the project style before constructing a figure."""
    plt.style.use(STYLE_PATH)


def figure_size(width="full", height_mm=130):
    """Physical dimensions, before any manuscript resizing."""
    return WIDTH_MM[width] / 25.4, height_mm / 25.4
