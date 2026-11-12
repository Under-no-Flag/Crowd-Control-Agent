"""Plot existing MassMotion sensor geometry against the user's A-Q reference.

Read-only inputs; does not create or change simulation or business-region objects.
"""
from __future__ import annotations

import hashlib
import json
from collections import Counter
from pathlib import Path
import xml.etree.ElementTree as ET

import matplotlib

matplotlib.use("Agg")
import matplotlib.image as mpimg
import matplotlib.pyplot as plt
from matplotlib.lines import Line2D
from matplotlib.patches import Patch, PathPatch
from matplotlib.path import Path as MplPath
from shapely.geometry import shape
from shapely.geometry.polygon import orient


ROOT = Path(__file__).resolve().parents[1]
SCENE = Path("E:/MassMotion/Bund_v2038_20261109")
DATE = "2026-11-12"
STEM = f"{DATE}_MassMotion现有分区与A至Q分区对比"
ASSETS = ROOT / "doc/record/assets"
SOURCE_IMAGE = ROOT / "doc/framework/assets/2026-11-12_外滩滨水区实景安保示意图.png"
PNG = ASSETS / f"{STEM}.png"
SVG = ASSETS / f"{STEM}.svg"
REPORT = ROOT / "doc/record" / f"{STEM}.md"


def read_json(path: Path):
    return json.loads(path.read_text(encoding="utf-8-sig"))


def sha(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def add_geometry(ax, geometry, *, gid, facecolor, edgecolor, alpha=1, lw=.55, zorder=1):
    """Preserve holes; plot MassMotion (x,z) as (horizontal z, vertical x)."""
    geometry = geometry.simplify(.025, preserve_topology=True)
    polygons = [geometry] if geometry.geom_type == "Polygon" else list(geometry.geoms)
    for index, polygon in enumerate(polygons):
        if polygon.geom_type != "Polygon" or polygon.is_empty:
            continue
        polygon = orient(polygon, sign=1)
        vertices, codes = [], []
        for ring in [polygon.exterior, *polygon.interiors]:
            points = list(ring.coords)
            vertices.extend([(z, x) for x, z in points])
            codes.extend([MplPath.MOVETO] + [MplPath.LINETO] * (len(points)-2) + [MplPath.CLOSEPOLY])
        patch = PathPatch(MplPath(vertices, codes), facecolor=facecolor,
                          edgecolor=edgecolor, linewidth=lw, alpha=alpha, zorder=zorder)
        patch.set_gid(f"{gid}-part-{index}")
        ax.add_patch(patch)


def main():
    ASSETS.mkdir(parents=True, exist_ok=True)
    net_path = SCENE / "config/network_layout.json"
    sensors_path = SCENE / "config/sensors.json"
    project_path = SCENE / "bund_v2038.mm"
    project_hash = sha(project_path)
    net = read_json(net_path)
    panel = read_json(sensors_path)
    sensors = panel["sensors"]
    counts = Counter(row["modality"] for row in sensors)
    assert counts == {"N": 5, "D": 5, "C": 12}, counts
    assert sha(SOURCE_IMAGE) == "49b0c2894e3ea5657cc434b100be33d40ca51f59c59e3f253c7cefffcaab84da"

    objects = ET.parse(project_path).getroot().find("Objects")
    names = {obj.find("Name").get("v") for obj in objects if obj.find("Name") is not None}
    native_counts = Counter(
        obj.find("ObjectType").get("v") for obj in objects if obj.find("ObjectType") is not None
    )
    for sensor in sensors:
        prefix = {"N": "FN_", "D": "FD_", "C": "FC_"}[sensor["modality"]] + sensor["sensor_id"]
        assert any(n == prefix or n.startswith(prefix + "_") for n in names), prefix
    assert not any(f"bund_{letter}" in names for letter in "ABCDEFGHIJKLMNOPQ")

    plt.rcParams.update({
        "font.family": "Microsoft YaHei", "font.size": 10,
        "axes.unicode_minus": False, "svg.fonttype": "none",
        "svg.image_inline": True, "savefig.facecolor": "white",
    })
    dark, muted = "#17334b", "#52677a"
    n04, n05, density, raised = "#e7eaf3", "#b7d9cf", "#f2b44d", "#bda9db"
    fig = plt.figure(figsize=(16, 14), facecolor="white")
    fig.text(.05, .965, "MassMotion现有分区与A—Q业务分区对照", fontsize=24,
             color=dark, weight="bold")
    fig.text(.05, .934, "现有统计配置与用户指定业务边界的比较  ·  2026-11-12", color=muted, fontsize=11)

    fig.text(.05, .891, "01  当前MassMotion：沿江计算面与已有统计区", fontsize=16,
             color=dark, weight="bold")
    fig.text(.95, .893, "现有：5个人数区 + 5个局部密度窗", fontsize=11,
             color="#357763", ha="right")

    ax = fig.add_axes([.055, .59, .89, .238])
    for row in net["floors"] + net["connections"]:
        if row["name"] == "NJ_Ground":
            continue
        add_geometry(ax, shape(row["polygon"]), gid=f"surface-{row['name']}",
                     facecolor="#f1f3f5", edgecolor="#c5cbd1", zorder=1)
    for sensor in sensors:
        if sensor["sensor_id"] not in {"N_REG04", "N_REG05"}:
            continue
        color = n04 if sensor["sensor_id"] == "N_REG04" else n05
        for part_index, part in enumerate(sensor["geometry"]["parts"]):
            add_geometry(ax, shape(part["polygon_xz"]),
                         gid=f"native-{sensor['sensor_id']}-{part_index}",
                         facecolor=color, edgecolor="#899d9b", zorder=2)
    raised_row = next(r for r in net["floors"] if r["name"] == "Platform34Raised")
    add_geometry(ax, shape(raised_row["polygon"]), gid="raised-platform",
                 facecolor=raised, edgecolor="#80639f", zorder=3)

    d_labels = [("D01", -40, 160), ("D02", 52, 220), ("D03", 145, 175),
                ("D04", 225, 235), ("D05", 310, 190)]
    for sensor, (label, tx, ty) in zip(
        [s for s in sensors if s["modality"] == "D"], d_labels, strict=True
    ):
        for part_index, part in enumerate(sensor["geometry"]["parts"]):
            geometry = shape(part["polygon_xz"])
            add_geometry(ax, geometry, gid=f"native-{sensor['sensor_id']}-{part_index}",
                         facecolor=density, edgecolor="#b87b1e", lw=.8, zorder=4)
        c = shape(sensor["geometry"]["parts"][0]["polygon_xz"]).representative_point()
        ax.annotate(label, (c.y, c.x), (tx, ty), color="#895611", fontsize=10,
                    ha="center", weight="bold", zorder=10,
                    bbox=dict(boxstyle="round,pad=.3", fc="#fff5e4", ec="#dfb76d", lw=.6),
                    arrowprops=dict(arrowstyle="-", color="#b3853a", lw=.8))

    c_labels = {"04": (-90, -7), "05": (15, -15), "06": (88, -15),
                "07": (175, 10), "08": (280, 25)}
    for sensor in sensors:
        if not sensor["sensor_id"].startswith("C_UP"):
            continue
        number = sensor["sensor_id"][-2:]
        points = sensor["geometry"]["endpoints_xz"]
        ax.plot([p[1] for p in points], [p[0] for p in points], color="#bf3c3c",
                lw=2.3, zorder=7, gid=f"native-{sensor['sensor_id']}")
        center = tuple(sum(p[k] for p in points)/len(points) for k in (1, 0))
        ax.annotate(number, center, c_labels[number], ha="center", va="center", fontsize=9,
                    color="white", weight="bold", zorder=11,
                    bbox=dict(boxstyle="circle,pad=.28", fc="#b84747", ec="white", lw=.8),
                    arrowprops=dict(arrowstyle="-", color="#b84747", lw=.8))

    c = shape(raised_row["polygon"]).representative_point()
    ax.annotate("3—4号间高平台", (c.y, c.x), (-220, 155), ha="center", fontsize=10,
                color="#674986", bbox=dict(boxstyle="round,pad=.3", fc="#f5effb", ec="#b49acb", lw=.6),
                arrowprops=dict(arrowstyle="-", color="#8e71aa", lw=.8), zorder=10)
    ax.text(-375, 105, "N_REG05\n平台及连接", fontsize=10, ha="center", color="#356458")
    ax.text(535, 106, "N_REG04\n道路与下层", fontsize=10, ha="center", color="#67718b")
    ax.set(xlim=(-485, 650), ylim=(-45, 285))
    ax.set_aspect("equal", adjustable="box")
    ax.set_xticks([-400, -200, 0, 200, 400, 600])
    ax.set_yticks([])
    ax.tick_params(axis="x", colors=muted, labelsize=9, length=3)
    ax.set_xlabel("北  ←  沿岸坐标 z（米）  →  南", fontsize=9, color=muted, labelpad=5)
    for spine in ["top", "left", "right"]:
        ax.spines[spine].set_visible(False)
    ax.spines["bottom"].set_color("#d2dce3")
    ax.plot([-450, -350], [-22, -22], color=dark, lw=2)
    ax.text(-400, -16, "100 m", ha="center", color=dark, fontsize=8)

    handles = [Patch(fc=n04, ec="#b3bacb", label="N_REG04：道路/下层"),
               Patch(fc=n05, ec="#8db7aa", label="N_REG05：平台/连接"),
               Patch(fc=density, ec="#b87b1e", label="D01—D05：局部密度窗"),
               Line2D([0], [0], color="#bf3c3c", lw=2, label="04—08：通道上端计数断面")]
    fig.legend(handles=handles, loc="upper left", bbox_to_anchor=(.045, .872),
               ncol=4, frameon=False, fontsize=9.5, handlelength=1.3, columnspacing=1.6)
    fig.text(.055, .558, "上图按现有世界坐标等比例绘制；仅截取沿江范围，南京东路N_REG01—03位于框外。",
             fontsize=9.5, color=muted)

    fig.text(.05, .519, "02  用户指定：安保示意图中的业务分区", fontsize=16,
             color=dark, weight="bold")
    fig.text(.95, .521, "A—Q共17区：全部合计，同时逐区报告", fontsize=11,
             color="#1e6399", ha="right")
    image = mpimg.imread(SOURCE_IMAGE)
    image_height = .9 * 16 * image.shape[0] / image.shape[1] / 14
    ax_image = fig.add_axes([.05, .49-image_height, .9, image_height])
    ax_image.imshow(image, interpolation="none")
    ax_image.set_axis_off()
    ax_image.set_gid("user-original-reference")

    fig.text(.05, .087, "关键差异：N_REG05是平台大区；D01—D05是5个局部统计窗；现有配置尚未形成A—Q世界边界。",
             fontsize=11, color=dark, weight="bold")
    fig.text(.05, .061, "两图比例尺独立，尚未做像素—世界坐标配准；图示4—8号通道与模型断面的对应仍需逐点核对。",
             fontsize=10, color=muted)
    fig.text(.05, .035, "来源：bund_v2038.mm对象目录、network_layout.json、sensors.json及用户原图。SVG中几何与文字可编辑。",
             fontsize=9, color=muted)
    fig.savefig(SVG, metadata={"Title": "MassMotion现有分区与A至Q业务分区对照"})
    fig.savefig(PNG, dpi=180)
    plt.close(fig)
    assert sha(project_path) == project_hash, "Source project changed while drawing"

    report = f"""# MassMotion现有分区与A至Q分区对比

日期：{DATE}。性质：实际几何与现有统计配置的只读对照图，不是A—Q分区实现记录。

![MassMotion现有分区与用户A至Q分区对比](assets/{STEM}.png)

[SVG矢量版](assets/{STEM}.svg)。[业务区域定义](../framework/2026-11-12_仿真域与业务区域定义.md)。

## 数据与范围

- 源工程：`{project_path.as_posix()}`；SHA-256：`{project_hash}`。已直接读取工程XML对象目录，共{len(objects)}个对象，并核对现有N/D/C配置所对应的FN/FD/FC原生对象名称存在。
- 几何：`{net_path.as_posix()}`，SHA-256：`{sha(net_path)}`；当前配置含5个Floor、16个Stair、1个Ramp。
- 统计定义：`{sensors_path.as_posix()}`，SHA-256：`{sha(sensors_path)}`；共5个人数区、5个局部密度窗、12个断面。上图展示沿江N_REG04/05、全部5个D窗和C_UP04—08，南京东路N_REG01—03与其断面位于比较框外。
- 原图：用户提供的A—Q示意图，17区全部计入总人数并分别报告；下图完整嵌入原图。
- 绘图投影：横轴为MassMotion z，纵向为MassMotion x，保持世界几何等比例。源工程坐标说明中北向与z反向。为控制SVG体积，几何显示简化容差0.025米，保留孔洞；不用于导出新的业务边界。

## 对比结论与限制

当前N_REG05是平台和连接的大统计区，D_PLAT01—05是5个局部密度窗口，二者不能直接替代用户指定的A—Q业务分区。原生计数断面04—08可作后续配准的候选参照，仍须核对上下端和图示通道位置。图中未添加A—Q候选世界多边形，也未将既有D窗改名为业务区。

两个面板未进行像素与世界坐标配准，比例尺分别独立；图示边界的三维位置、计算面归属及其与模型几何的覆盖关系仍待核对。上图来自现有计算几何与统计定义重绘，不是一次新的MassMotion仿真输出。

复现：`python scripts/plot_business_region_comparison.py`。输出PNG尺寸2880×2520，并保留自包含SVG；源MassMotion工程在绘制前后哈希一致。
"""
    REPORT.write_text(report, encoding="utf-8")
    print(json.dumps({"png": str(PNG), "svg": str(SVG), "report": str(REPORT),
                      "sensor_counts": counts, "native_object_types": native_counts}, ensure_ascii=False))


if __name__ == "__main__":
    main()
