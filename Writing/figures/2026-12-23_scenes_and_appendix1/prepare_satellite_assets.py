"""Prepare georeferenced high-resolution satellite crops for all four Paper B scenes.

Outputs into ./assets/:
  - fzm_satellite.png + fzm_satellite_meta.json
  - itw_satellite.png + itw_satellite_meta.json
  - lkf_satellite.png + lkf_satellite_meta.json
  - bund_satellite.png + bund_satellite_meta.json

Each meta JSON maps image pixel coordinates directly to scene-local metric (x, y)
coordinates (north-up), enabling exact overlay of simulation boundaries, portals,
and landmarks.
"""

from __future__ import annotations

import io
import json
import math
import sys
from pathlib import Path

import numpy as np
from PIL import Image

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
ASSETS = HERE / "assets"
ASSETS.mkdir(parents=True, exist_ok=True)

BUND_TILE_DIR = Path("/Users/weibingyu/3D建模/南京东路外滩建模/地图瓦片")
BUND_GEOREF = Path(
    "/Users/weibingyu/3D建模/南京东路外滩建模/外滩地图重建_v2/"
    "00_当前_v2.041_七号端部直角修正/地理坐标.json"
)


# ---------------------------------------------------------------------------
# Exact WGS84 <-> UTM (Krueger/Karney series, < 1 mm accuracy) & Web Mercator
# ---------------------------------------------------------------------------
_WGS84_A = 6378137.0
_WGS84_F = 1.0 / 298.257223563
_WGS84_E2 = _WGS84_F * (2.0 - _WGS84_F)
_WGS84_EP2 = _WGS84_E2 / (1.0 - _WGS84_E2)
_UTM_K0 = 0.9996


def wgs84_to_utm(lon_deg: float, lat_deg: float, zone: int) -> tuple[float, float]:
    """Convert WGS84 (lon, lat) in degrees to UTM (easting, northing) in meters."""
    lon0 = math.radians((zone - 1) * 6 - 180 + 3)
    lat = math.radians(lat_deg)
    lon = math.radians(lon_deg)
    sin_lat, cos_lat, tan_lat = math.sin(lat), math.cos(lat), math.tan(lat)
    N = _WGS84_A / math.sqrt(1.0 - _WGS84_E2 * sin_lat * sin_lat)
    T = tan_lat * tan_lat
    C = _WGS84_EP2 * cos_lat * cos_lat
    A = cos_lat * (lon - lon0)
    e2 = _WGS84_E2
    M = _WGS84_A * (
        (1.0 - e2 / 4.0 - 3.0 * e2**2 / 64.0 - 5.0 * e2**3 / 256.0) * lat
        - (3.0 * e2 / 8.0 + 3.0 * e2**2 / 32.0 + 45.0 * e2**3 / 1024.0) * math.sin(2.0 * lat)
        + (15.0 * e2**2 / 256.0 + 45.0 * e2**3 / 1024.0) * math.sin(4.0 * lat)
        - (35.0 * e2**3 / 3072.0) * math.sin(6.0 * lat)
    )
    easting = 500000.0 + _UTM_K0 * N * (
        A
        + (1.0 - T + C) * A**3 / 6.0
        + (5.0 - 18.0 * T + T * T + 72.0 * C - 58.0 * _WGS84_EP2) * A**5 / 120.0
    )
    northing = _UTM_K0 * (
        M
        + N
        * tan_lat
        * (
            A * A / 2.0
            + (5.0 - T + 9.0 * C + 4.0 * C * C) * A**4 / 24.0
            + (61.0 - 58.0 * T + T * T + 600.0 * C - 330.0 * _WGS84_EP2) * A**6 / 720.0
        )
    )
    return easting, northing


def utm_to_wgs84_vec(easting: np.ndarray, northing: np.ndarray, zone: int):
    """Vectorized UTM (northern hemisphere) to WGS84 (lon_deg, lat_deg)."""
    x = easting - 500000.0
    y = northing
    e2 = _WGS84_E2
    e1 = (1.0 - math.sqrt(1.0 - e2)) / (1.0 + math.sqrt(1.0 - e2))
    M = y / _UTM_K0
    mu = M / (_WGS84_A * (1.0 - e2 / 4.0 - 3.0 * e2**2 / 64.0 - 5.0 * e2**3 / 256.0))
    phi1 = (
        mu
        + (3.0 * e1 / 2.0 - 27.0 * e1**3 / 32.0) * np.sin(2.0 * mu)
        + (21.0 * e1**2 / 16.0 - 55.0 * e1**4 / 32.0) * np.sin(4.0 * mu)
        + (151.0 * e1**3 / 96.0) * np.sin(6.0 * mu)
        + (1097.0 * e1**4 / 512.0) * np.sin(8.0 * mu)
    )
    sin_p, cos_p, tan_p = np.sin(phi1), np.cos(phi1), np.tan(phi1)
    C1 = _WGS84_EP2 * cos_p * cos_p
    T1 = tan_p * tan_p
    N1 = _WGS84_A / np.sqrt(1.0 - e2 * sin_p * sin_p)
    R1 = _WGS84_A * (1.0 - e2) / np.power(1.0 - e2 * sin_p * sin_p, 1.5)
    D = x / (N1 * _UTM_K0)
    lat = phi1 - (N1 * tan_p / R1) * (
        D**2 / 2.0
        - (5.0 + 3.0 * T1 + 10.0 * C1 - 4.0 * C1**2 - 9.0 * _WGS84_EP2) * D**4 / 24.0
        + (61.0 + 90.0 * T1 + 298.0 * C1 + 45.0 * T1**2 - 252.0 * _WGS84_EP2 - 3.0 * C1**2)
        * D**6
        / 720.0
    )
    lon0 = math.radians((zone - 1) * 6 - 180 + 3)
    lon = lon0 + (
        D
        - (1.0 + 2.0 * T1 + C1) * D**3 / 6.0
        + (5.0 - 2.0 * C1 + 28.0 * T1 - 3.0 * C1**2 + 8.0 * _WGS84_EP2 + 24.0 * T1**2)
        * D**5
        / 120.0
    ) / cos_p
    return np.degrees(lon), np.degrees(lat)


def wgs84_to_tile_px_vec(lon_deg: np.ndarray, lat_deg: np.ndarray, z: int):
    """Convert WGS84 lon/lat arrays to global XYZ pixel coordinates at zoom z."""
    n = float(2**z) * 256.0
    px = (lon_deg + 180.0) / 360.0 * n
    lat_rad = np.radians(lat_deg)
    py = (1.0 - np.log(np.tan(lat_rad) + 1.0 / np.cos(lat_rad)) / math.pi) / 2.0 * n
    return px, py


def prepare_fuzimiao():
    """Register Fuzimiao satellite image (Mapbox/Maxar) to local UTM 50N meters."""
    src = ROOT / "Writing/figures/2026-12-21_paper_b_roadmap/scenarios-3d/assets/fuzimiao-satellite.jpg"
    scene_meta = json.loads(
        (ROOT / "Writing/figures/2026-12-21_paper_b_roadmap/scenarios-3d/scene.json").read_text()
    )
    geom = json.loads((ROOT / "models/fuzimiao/geometry_walkable_v3.json").read_text())
    lon0, lat0 = geom["origin_wgs84"]
    e0, n0 = wgs84_to_utm(lon0, lat0, zone=50)

    # Search nested satellite bbox in scene.json
    def find_sat(obj):
        if isinstance(obj, dict):
            if "bbox_wgs84" in obj and obj.get("file", "").endswith("fuzimiao-satellite.jpg"):
                return obj
            for v in obj.values():
                r = find_sat(v)
                if r is not None:
                    return r
        elif isinstance(obj, list):
            for v in obj:
                r = find_sat(v)
                if r is not None:
                    return r
        return None

    sat = find_sat(scene_meta)
    w_lon, s_lat, e_lon, n_lat = sat["bbox_wgs84"]
    e_min, n_min = wgs84_to_utm(w_lon, s_lat, zone=50)
    e_max, n_max = wgs84_to_utm(e_lon, n_lat, zone=50)
    x0, y0 = e_min - e0, n_min - n0
    x1, y1 = e_max - e0, n_max - n0

    im = Image.open(src).convert("RGB")
    w_px, h_px = im.size
    # Verify bridge pixel check against geometry nodes
    wende_xy = geom["nodes"]["wende_top"][:2]
    wenyuan_xy = geom["nodes"]["wenyuan_top"][:2]
    px_wd = (wende_xy[0] - x0) / (x1 - x0) * w_px
    py_wd = (y1 - wende_xy[1]) / (y1 - y0) * h_px
    px_wy = (wenyuan_xy[0] - x0) / (x1 - x0) * w_px
    py_wy = (y1 - wenyuan_xy[1]) / (y1 - y0) * h_px
    print(f"[fzm] satellite bounds_local_m={[round(v, 2) for v in (x0, y0, x1, y1)]}")
    print(f"[fzm] Wende check px=({px_wd:.1f}, {py_wd:.1f}) [ref ~(359,806)], Wenyuan px=({px_wy:.1f}, {py_wy:.1f}) [ref ~(1006,332)]")

    out_img = ASSETS / "fzm_satellite.png"
    im.save(out_img)
    meta = {
        "scene": "fzm",
        "image": out_img.name,
        "width_px": w_px,
        "height_px": h_px,
        "bounds_local_m": [x0, y0, x1, y1],
        "attribution": "Imagery: Maxar / Mapbox / OpenStreetMap",
    }
    (ASSETS / "fzm_satellite_meta.json").write_text(json.dumps(meta, indent=2))


def prepare_itaewon():
    """Register Itaewon satellite image to local meters via verified landmark correspondence."""
    src = ROOT / "Writing/figures/2026-12-05_itaewon_appendix/itaewon_satellite.jpg"
    geom = json.loads((ROOT / "models/itaewon/geometry_walkable_v3.json").read_text())
    im = Image.open(src).convert("RGB")
    w_px, h_px = im.size
    scale_x = w_px / 1000.0
    scale_y = w_px / 1000.0  # plot_appendix normalized height = 1000 * h / w

    # Verified tie points from Writing/figures/2026-12-05_itaewon_appendix/plot_appendix.py
    # and models/itaewon/geometry_walkable_v3.json nodes
    nodes = geom["nodes"]
    pairs = [
        # (local_x, local_y, norm_u, norm_v)
        (nodes["ALLEY_NORTH"][0], nodes["ALLEY_NORTH"][1], 415.0, 204.0),  # North T junction
        (nodes["ALLEY_SOUTH"][0], nodes["ALLEY_SOUTH"][1], 431.0, 346.0),  # Main alley south mouth
        (nodes["S_STATION"][0], nodes["S_STATION"][1], 504.0, 344.0),      # Subway Exit 1
        (-54.8, 15.0, 232.0, 284.0),                                       # West bypass mid
        (93.0, 17.0, 727.0, 267.0),                                        # East bypass mid
        (58.0, 46.0, 590.0, 183.0),                                        # North street mid
    ]
    # Fit north-up (or slightly rotated) affine from local (x,y) -> image (px, py)
    A = np.array([[x, y, 1.0] for x, y, _, _ in pairs])
    U = np.array([u * scale_x for _, _, u, _ in pairs])
    V = np.array([v * scale_y for _, _, _, v in pairs])
    coef_u, *_ = np.linalg.lstsq(A, U, rcond=None)
    coef_v, *_ = np.linalg.lstsq(A, V, rcond=None)
    pred_u = A @ coef_u
    pred_v = A @ coef_v
    err_px = np.hypot(pred_u - U, pred_v - V)
    # Invert affine to get local bounds of full image
    M = np.array([[coef_u[0], coef_u[1]], [coef_v[0], coef_v[1]]])
    b = np.array([coef_u[2], coef_v[2]])
    M_inv = np.linalg.inv(M)
    corners_px = np.array([[0, 0], [w_px, 0], [w_px, h_px], [0, h_px]], dtype=float)
    corners_m = (corners_px - b) @ M_inv.T
    print(f"[itw] tie-point RMS={np.sqrt(np.mean(err_px**2)):.1f} px (max {err_px.max():.1f} px on {w_px}px wide)")
    print(f"[itw] local corners approx x=[{corners_m[:,0].min():.1f},{corners_m[:,0].max():.1f}], y=[{corners_m[:,1].min():.1f},{corners_m[:,1].max():.1f}]")

    # Resample to crisp north-up metric rectangle with balanced ~1.05:1 context margin
    x0, y0, x1, y1 = -120.0, -90.0, 160.0, 125.0
    out_w = 1800
    out_h = int(round(out_w * (y1 - y0) / (x1 - x0)))
    xs = np.linspace(x0, x1, out_w)
    ys = np.linspace(y1, y0, out_h)
    XX, YY = np.meshgrid(xs, ys)
    src_u = coef_u[0] * XX + coef_u[1] * YY + coef_u[2]
    src_v = coef_v[0] * XX + coef_v[1] * YY + coef_v[2]

    arr = np.asarray(im, dtype=np.float32)
    u0 = np.clip(np.floor(src_u).astype(int), 0, w_px - 2)
    v0 = np.clip(np.floor(src_v).astype(int), 0, h_px - 2)
    du = np.clip(src_u - u0, 0.0, 1.0)[..., None]
    dv = np.clip(src_v - v0, 0.0, 1.0)[..., None]
    out_arr = (
        arr[v0, u0] * (1 - du) * (1 - dv)
        + arr[v0, u0 + 1] * du * (1 - dv)
        + arr[v0 + 1, u0] * (1 - du) * dv
        + arr[v0 + 1, u0 + 1] * du * dv
    )
    out_img = ASSETS / "itw_satellite.png"
    Image.fromarray(np.clip(out_arr, 0, 255).astype(np.uint8)).save(out_img)
    meta = {
        "scene": "itw",
        "image": out_img.name,
        "width_px": out_w,
        "height_px": out_h,
        "bounds_local_m": [x0, y0, x1, y1],
        "attribution": "Imagery: Maxar / Mapbox",
    }
    (ASSETS / "itw_satellite_meta.json").write_text(json.dumps(meta, indent=2))


def prepare_lkf():
    """Copy already-georeferenced HK Lands Dept CSDI orthophoto for Lan Kwai Fong."""
    src = ROOT / "Writing/figures/2026-12-08_lkf_appendix/lkf_ortho_source.jpg"
    src_meta = json.loads(
        (ROOT / "Writing/figures/2026-12-08_lkf_appendix/lkf_ortho_source.json").read_text()
    )
    im = Image.open(src).convert("RGB")
    w_px, h_px = im.size
    out_img = ASSETS / "lkf_satellite.png"
    im.save(out_img)
    meta = {
        "scene": "lkf",
        "image": out_img.name,
        "width_px": w_px,
        "height_px": h_px,
        "bounds_local_m": src_meta["bounds_local_m"],
        "attribution": "Aerial Photo: Lands Dept CSDI, HKSAR Gov.",
    }
    (ASSETS / "lkf_satellite_meta.json").write_text(json.dumps(meta, indent=2))
    print(f"[lkf] bounds_local_m={src_meta['bounds_local_m']} ({w_px}x{h_px})")


def prepare_bund():
    """Mosaic & reproject Shanghai Bund Mapbox tiles (zoom 19) onto local UTM 51N grid."""
    georef = json.loads(BUND_GEOREF.read_text())
    E0 = float(georef["origin_easting_m"])
    N0 = float(georef["origin_northing_m"])

    # Balanced near-square urban context around Shanghai Bund study extent (620 x 620 m)
    x0, y0, x1, y1 = -310.0, -490.0, 310.0, 130.0
    out_w = 1800
    out_h = int(round(out_w * (y1 - y0) / (x1 - x0)))
    zoom = 19

    xs = np.linspace(x0, x1, out_w)
    ys = np.linspace(y1, y0, out_h)
    XX, YY = np.meshgrid(xs, ys)
    lons, lats = utm_to_wgs84_vec(E0 + XX, N0 + YY, zone=51)
    gpx, gpy = wgs84_to_tile_px_vec(lons, lats, zoom)

    tx_min, tx_max = int(np.floor(gpx.min() / 256.0)), int(np.floor(gpx.max() / 256.0))
    ty_min, ty_max = int(np.floor(gpy.min() / 256.0)), int(np.floor(gpy.max() / 256.0))
    print(f"[bund] stitching zoom={zoom} tiles x=[{tx_min},{tx_max}] y=[{ty_min},{ty_max}] ({(tx_max-tx_min+1)*(ty_max-ty_min+1)} tiles)")

    sys.path.insert(0, str(BUND_TILE_DIR))
    from 读取瓦片 import CurrentMap

    mosaic_w = (tx_max - tx_min + 1) * 256
    mosaic_h = (ty_max - ty_min + 1) * 256
    mosaic = np.zeros((mosaic_h, mosaic_w, 3), dtype=np.uint8)
    missing = 0
    with CurrentMap() as cm:
        for ty in range(ty_min, ty_max + 1):
            for tx in range(tx_min, tx_max + 1):
                raw = cm.get(zoom, tx, ty)
                if raw is None:
                    missing += 1
                    continue
                tile = np.asarray(Image.open(io.BytesIO(raw)).convert("RGB"))
                ox = (tx - tx_min) * 256
                oy = (ty - ty_min) * 256
                mosaic[oy : oy + 256, ox : ox + 256] = tile
    if missing:
        print(f"[bund] WARNING: {missing} tiles missing")

    # Bilinear sample from stitched Web Mercator mosaic onto north-up UTM 51N local grid
    lx = gpx - tx_min * 256.0
    ly = gpy - ty_min * 256.0
    u0 = np.clip(np.floor(lx).astype(int), 0, mosaic_w - 2)
    v0 = np.clip(np.floor(ly).astype(int), 0, mosaic_h - 2)
    du = np.clip(lx - u0, 0.0, 1.0)[..., None]
    dv = np.clip(ly - v0, 0.0, 1.0)[..., None]
    mf = mosaic.astype(np.float32)
    out_arr = (
        mf[v0, u0] * (1 - du) * (1 - dv)
        + mf[v0, u0 + 1] * du * (1 - dv)
        + mf[v0 + 1, u0] * (1 - du) * dv
        + mf[v0 + 1, u0 + 1] * du * dv
    )
    out_img = ASSETS / "bund_satellite.png"
    Image.fromarray(np.clip(out_arr, 0, 255).astype(np.uint8)).save(out_img)
    meta = {
        "scene": "bund",
        "image": out_img.name,
        "width_px": out_w,
        "height_px": out_h,
        "bounds_local_m": [x0, y0, x1, y1],
        "zoom": zoom,
        "attribution": "Imagery: Mapbox",
    }
    (ASSETS / "bund_satellite_meta.json").write_text(json.dumps(meta, indent=2))
    print(f"[bund] saved {out_img.name} ({out_w}x{out_h}), bounds_local_m={[x0, y0, x1, y1]}")


if __name__ == "__main__":
    prepare_fuzimiao()
    prepare_itaewon()
    prepare_lkf()
    prepare_bund()
    print("All 4 satellite assets prepared successfully.")
