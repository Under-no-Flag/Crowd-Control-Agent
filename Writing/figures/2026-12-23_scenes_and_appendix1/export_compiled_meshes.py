"""Export compiled 3D walkable meshes and control layouts for FZM, ITW, LKF (zero pyproj needed)."""

from __future__ import annotations

import json
import sys
import types
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
ASSETS = HERE / "assets"
ASSETS.mkdir(parents=True, exist_ok=True)
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(ROOT / "src"))

from prepare_satellite_assets import utm_to_wgs84_vec, wgs84_to_utm


# Lightweight exact UTM pyproj shim for urban_geometry.compile_scene
class _Axis:
    unit_name = "metre"


class _AreaOfUse:
    def __init__(self, zone: int):
        lon0 = (zone - 1) * 6 - 180
        self.bounds = (lon0 - 1.0, 0.0, lon0 + 7.0, 84.0)


class _CRS:
    is_projected = True
    axis_info = (_Axis(), _Axis())

    def __init__(self, epsg: int):
        self.epsg = epsg
        self.zone = epsg - 32600
        self.area_of_use = _AreaOfUse(self.zone)

    @classmethod
    def from_epsg(cls, epsg: int):
        return cls(int(epsg))


class _Transformer:
    def __init__(self, src, dst):
        self.src = src
        self.dst = dst

    @classmethod
    def from_crs(cls, src, dst, always_xy=True):
        return cls(src, dst)

    def transform(self, x, y):
        if self.src == 4326 and isinstance(self.dst, _CRS):
            return wgs84_to_utm(float(x), float(y), self.dst.zone)
        if isinstance(self.src, _CRS) and self.dst == 4326:
            xa = np.asarray(x, dtype=float)
            ya = np.asarray(y, dtype=float)
            scalar = xa.ndim == 0
            lon, lat = utm_to_wgs84_vec(np.atleast_1d(xa), np.atleast_1d(ya), self.src.zone)
            if scalar:
                return float(lon[0]), float(lat[0])
            return lon, lat
        raise NotImplementedError


_fake = types.ModuleType("pyproj")
_fake.CRS = _CRS
_fake.Transformer = _Transformer
sys.modules["pyproj"] = _fake

from crowd_control_agent.simulation.urban_geometry import compile_scene
from crowd_control_agent.simulation.urban_control_geometry import compile_layout as compile_itw_layout
from crowd_control_agent.simulation.lkf_control_geometry import compile_layout as compile_lkf_layout


def main():
    for key, p in [
        ("fzm", ROOT / "models/fuzimiao/geometry_walkable_v3.json"),
        ("itw", ROOT / "models/itaewon/geometry_walkable_v3.json"),
        ("lkf", ROOT / "models/lkf/geometry_walkable_v3.json"),
    ]:
        geom = json.loads(p.read_text())
        compiled = compile_scene(geom)
        if isinstance(compiled, tuple):
            compiled = compiled[0]
        pieces = [
            {
                "id": part["id"],
                "role": part["role"],
                "zone": part.get("zone"),
                "vertices": part["geometry"]["vertices"],
                "faces": part["geometry"]["faces"],
            }
            for part in compiled["pieces"]
            if part.get("role") in ("floor", "route")
        ]
        out = ASSETS / f"{key}_compiled_mesh.json"
        out.write_text(json.dumps({"pieces": pieces}))
        print(f"[{key}] exported {len(pieces)} walkable 3D pieces -> {out.name}")

    # Also export Itaewon & LKF control layouts (queue pools, spillback lines, reserve/borrowed lanes)
    itw_geom = json.loads((ROOT / "models/itaewon/geometry_walkable_v3.json").read_text())
    itw_gate2 = json.loads((ROOT / "config/experiments/scenes/itaewon_gate2_layout.json").read_text())
    itw_lay = compile_itw_layout(itw_geom, itw_gate2)
    (ASSETS / "itw_control_layout.json").write_text(json.dumps(itw_lay))
    print("[itw] exported control layout")

    lkf_geom = json.loads((ROOT / "models/lkf/geometry_walkable_v3.json").read_text())
    lkf_gate2 = json.loads((ROOT / "config/experiments/scenes/lkf_gate2_layout_v3.json").read_text())
    lkf_lay = compile_lkf_layout(lkf_geom, lkf_gate2)
    (ASSETS / "lkf_control_layout.json").write_text(json.dumps(lkf_lay))
    print("[lkf] exported control layout")


if __name__ == "__main__":
    main()
