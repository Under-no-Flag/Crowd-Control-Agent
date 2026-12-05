# 论文 B 三个街区的 MassMotion 建模

## 公共开放地面的默认通行规则

三个场景中建筑外、同层、与街道连通的公共开放地面，默认设为可行走。确认开放的人行道、楼前公共铺地、街角和小广场与相邻街面连续建模，街坡边带沿用相邻街面的高程。能够实际通行的绕行路径进入基准模型，管控工况按实际可封控的断面设置。河道、建筑、封闭院落、挡墙或台阶分隔且缺少步行连接的地面，按各自物理边界处理；仍在通行的机动车道按工况开放。边界以影像和街景估绘，资料无法确认的地块在各场景说明中登记。

v3 将已判定的沿街开放边带作为对应通道的实际可走宽度，将平接的小广场和节点铺地作为 Floor 的一部分。图中绿色显示相对 v2 新增的可行走区域。[三场景对比图](../artifacts/paper_b_urban_walkable_v3/公共步行面_v2-v3对比.png)

| 场景 | v3 较 v2 净增面积 | 新版 MassMotion | 新版 Blender 与交换文件 | 依据与范围 |
|---|---:|---|---|---|
| 香港中环兰桂坊 | 584.11 m² | [原生工程](lkf/lan_kwai_fong_walkable_v3.mm) | [Blender](../artifacts/paper_b_urban_walkable_v3/lkf/lan_kwai_fong.blend) · [FBX](../artifacts/paper_b_urban_walkable_v3/lkf/lan_kwai_fong.fbx) · [OBJ](../artifacts/paper_b_urban_walkable_v3/lkf/lan_kwai_fong_walk_zup_m.obj) | [坡街侧边、公共休憩入口和楼梯顶平台](lkf/公共步行面核查_v3.md) |
| 梨泰院 2022 坡巷 | 167.38 m² | [原生工程](itaewon/itaewon_2022_walkable_v3.mm) | [Blender](../artifacts/paper_b_urban_walkable_v3/itaewon/itaewon_2022.blend) · [FBX](../artifacts/paper_b_urban_walkable_v3/itaewon/itaewon_2022.fbx) · [OBJ](../artifacts/paper_b_urban_walkable_v3/itaewon/itaewon_2022_walk_zup_m.obj) | [两条主街的沿街边带与节点铺地](itaewon/全域步行面依据.md) |
| 南京夫子庙—内秦淮河 | 2,361.28 m² | [原生工程](fuzimiao/fuzimiao_qinhuai_walkable_v3.mm) | [Blender](../artifacts/paper_b_urban_walkable_v3/fuzimiao/fuzimiao_qinhuai.blend) · [FBX](../artifacts/paper_b_urban_walkable_v3/fuzimiao/fuzimiao_qinhuai.fbx) · [OBJ](../artifacts/paper_b_urban_walkable_v3/fuzimiao/fuzimiao_qinhuai_walk_zup_m.obj) | [大石坝街临河侧、贡院街内陆侧及广场接近线修正](fuzimiao/街巷公共地面扩展依据.md) |

v3 在 MassMotion 11.0.12.0 复跑全部 11 项端到端路线测试，封闭通道使用次数为零。三个场景的 Blender、FBX 和步行面 OBJ 均已重新导入核对。面积与边界仍采用场景说明所列的影像估绘口径。[v3 验收记录](../artifacts/paper_b_urban_walkable_v3/验收记录.json)

复现 v3 时使用对应场景的 geometry_walkable_v3.json，将输出目录设为 artifacts/paper_b_urban_walkable_v3 下的场景目录。下文原生及 Blender 构建命令沿用。

梨泰院模式 B 的标定、验证和西巷封闭候选基于 v3 冻结工程登记。统一命令、配额与原生低载回执见[梨泰院情景库候选登记与准入核验](../doc/record/2026-12-04_梨泰院情景库候选登记与准入核验.md)。

## 公共步行面扩展版

扩展版将核对后与原街面同层相连的公共铺地纳入 MassMotion 步行面。面积取新旧可行走面叠加差值，定位详见[步行面扩展对比图](../artifacts/paper_b_urban_walkable_v2/步行面扩展对比.png)。

| 场景 | 新增公共步行面 | 新版 MassMotion | 新版 Blender 与交换文件 | 建模依据 |
|---|---:|---|---|---|
| 香港中环兰桂坊 | 166.23 m² | [原生工程](lkf/lan_kwai_fong_walkable_v2.mm) | [Blender](../artifacts/paper_b_urban_walkable_v2/lkf/lan_kwai_fong.blend) · [FBX](../artifacts/paper_b_urban_walkable_v2/lkf/lan_kwai_fong.fbx) · [OBJ](../artifacts/paper_b_urban_walkable_v2/lkf/lan_kwai_fong_walk_zup_m.obj) | [皇后大道中、士丹利街及威灵顿街](lkf/公共步行面依据.md) |
| 梨泰院 2022 坡巷 | 19.18 m² | [原生工程](itaewon/itaewon_2022_walkable_v2.mm) | [Blender](../artifacts/paper_b_urban_walkable_v2/itaewon/itaewon_2022.blend) · [FBX](../artifacts/paper_b_urban_walkable_v2/itaewon/itaewon_2022.fbx) · [OBJ](../artifacts/paper_b_urban_walkable_v2/itaewon/itaewon_2022_walk_zup_m.obj) | [地铁 1 号口酒店侧前场](itaewon/步行面扩展依据.md) |
| 南京夫子庙—内秦淮河 | 2,366.07 m² | [原生工程](fuzimiao/fuzimiao_qinhuai_walkable_v2.mm) | [Blender](../artifacts/paper_b_urban_walkable_v2/fuzimiao/fuzimiao_qinhuai.blend) · [FBX](../artifacts/paper_b_urban_walkable_v2/fuzimiao/fuzimiao_qinhuai.fbx) · [OBJ](../artifacts/paper_b_urban_walkable_v2/fuzimiao/fuzimiao_qinhuai_walk_zup_m.obj) | [大成殿前广场](fuzimiao/步行面扩展依据.md) |

荣华里两段目标线各增加 0.16 m，实体净宽仍为 3.20 m 和 3.00 m。梨泰院西绕行目标线由 3.08 m 调至 3.24 m，实体宽度仍为 3.70 m。南京将广场内五段同高、无需独立关控的连接并入连续 Floor，斜坡、桥面、桥头及可关闭连接按原接口接入。大成殿前广场原有接近段的建筑投影核对见场景依据。

扩展版在 MassMotion 11.0.12.0 中复跑全部 11 项端到端测试。各测试到达目的地并经过指定通道，封闭通道的进入次数为零。三场景的 Blender、FBX 和步行面 OBJ 已回读。验证覆盖几何与低载路线连通，高密排队容量仍需按论文 B 工况标定。[扩展版验收记录](../artifacts/paper_b_urban_walkable_v2/验收记录.json)

复现扩展版时，将下文命令中的输入改为对应场景的 geometry_walkable_v2.json，输出目录改为 artifacts/paper_b_urban_walkable_v2 下的场景目录。

## 原始街道模型

三个场景采用米制街区白模，保留通行断面、相对高程、绕行链路及街面门户。MassMotion 工程用于搭建研究客流。示例行程用于检查通行，正式实验的到达量、驻留时间、方向比例和控制时序由实验配置给定。

| 场景 | 建模输入与依据 | MassMotion 11 | Blender | FBX 与步行面 OBJ |
|---|---|---|---|---|
| 香港中环兰桂坊 | [几何](lkf/geometry.json) · [依据](lkf/依据.md) | [原生工程](lkf/lan_kwai_fong_geometry.mm) | [可编辑模型](../artifacts/paper_b_urban/lkf/lan_kwai_fong.blend) | [FBX](../artifacts/paper_b_urban/lkf/lan_kwai_fong.fbx) · [OBJ](../artifacts/paper_b_urban/lkf/lan_kwai_fong_walk_zup_m.obj) |
| 梨泰院 2022 坡巷 | [几何](itaewon/geometry.json) · [依据](itaewon/依据.md) | [原生工程](itaewon/itaewon_2022_geometry.mm) | [可编辑模型](../artifacts/paper_b_urban/itaewon/itaewon_2022.blend) | [FBX](../artifacts/paper_b_urban/itaewon/itaewon_2022.fbx) · [OBJ](../artifacts/paper_b_urban/itaewon/itaewon_2022_walk_zup_m.obj) |
| 南京夫子庙—内秦淮河 | [几何](fuzimiao/geometry.json) · [依据](fuzimiao/依据.md) | [原生工程](fuzimiao/fuzimiao_qinhuai_geometry.mm) | [可编辑模型](../artifacts/paper_b_urban/fuzimiao/fuzimiao_qinhuai.blend) | [FBX](../artifacts/paper_b_urban/fuzimiao/fuzimiao_qinhuai.fbx) · [OBJ](../artifacts/paper_b_urban/fuzimiao/fuzimiao_qinhuai_walk_zup_m.obj) |

[梨泰院原 H 形候选工程](itaewon/itaewon_2022.mm) 保持原文件。扩展后的三巷版本使用上表中的新原生工程。Blender 模型、交换网格和核验记录位于 artifacts。

[三场景预览总图](../artifacts/paper_b_urban/三场景总览.png)

## 使用与核对

- 在 MassMotion 11 中直接打开原生工程。用已命名的 Floor、Link、Ramp 与 Portal 配置 OD 行程，按用途选通通道和管控断面。建筑与水面在原生工程中用参考几何表示，行人沿显式通行面活动。
- 在 Blender 中查看街面、建筑、水面和门户参考集合。FBX 用于交换完整可见网格，OBJ 只包含三角化步行面。FBX、OBJ 和 Blender 使用局部米制 X 东、Y 北、Z 向上。MassMotion 原生工程使用 X 向东、Y 向上、Z 向北。
- 每个输出目录的 geometry_qa.json 载明坐标、净宽、坡度和路线检查。geometry_wgs84.geojson 提供 WGS 84 的道路、通行面和门户。blender_qa.json 汇总网格检查，export_readback.json 和 fbx_readback.json 分别记录 Blender／OBJ 与 FBX 的回读检查，massmotion_qa.json 记录原生项目对象和路线运行结果。原生连接的短接合面配有内收目标线，名义净宽见各路段几何参数。preview.png、plan.png 和 reverse.png 分别对应斜视、俯视与反向斜视。

## 验收结果

在 Windows MassMotion 11.0.12.0 原生重开工程并执行端到端低载测试，共 11 项全部通过。各项使用固定种子，检查到达目的地、必经通道、封闭通道和 SQLite 结果完整性。

| 场景 | 通过项 | 原生路线测试 |
|---|---:|---|
| 兰桂坊 | 3 / 3 | [L 形外环、外围分流和德己立街直行](../artifacts/paper_b_urban/lkf/massmotion_qa.json) |
| 梨泰院 | 4 / 4 | [主坡巷、东西绕行及反向离场](../artifacts/paper_b_urban/itaewon/massmotion_qa.json) |
| 夫子庙 | 4 / 4 | [文德桥、文源桥、双桥环线及平江桥绕行](../artifacts/paper_b_urban/fuzimiao/massmotion_qa.json) |

Blender、FBX 和步行面 OBJ 已回读。高程、净宽、路口过渡和上游缓冲面采用仿真估绘口径，见各场景的依据文档。正式论文实验仍需按协议设置到达曲线、驻留和管控时序。[验收记录与文件校验值](../artifacts/paper_b_urban/验收记录.json)

## 复现

在仓库根目录执行以下命令。例子使用梨泰院。改成 lkf 或 fuzimiao 可构建另两个场景。本地 Python 需要 Shapely 2.1 或以上和 pyproj。Blender 的第三个参数填写 blender-asset-qa 技能目录，该目录应包括 scripts/qa_check.py。

```sh
PYTHONPATH=src python -m crowd_control_agent.simulation.urban_geometry \
  models/itaewon/geometry.json artifacts/paper_b_urban/itaewon
/Applications/Blender.app/Contents/MacOS/Blender -b \
  --python src/crowd_control_agent/simulation/urban_blender.py -- \
  artifacts/paper_b_urban/itaewon/meshes.json artifacts/paper_b_urban/itaewon \
  "$HOME/.codex/skills/blender-asset-qa"
```

将生成的 meshes.json 放入 Windows 工作目录，从 Windows 仓库根目录运行 SDK 脚本。示例工程提供 MassMotionConsole 的启动环境，输出写入指定工作目录。

```powershell
$env:CROWD_CONTROL_URBAN_MODEL = 'C:\CCB\itaewon-geometry'
$env:CROWD_CONTROL_URBAN_SCRIPTS = (Resolve-Path scripts).Path
$massMotion = 'C:\Program Files\Oasys\MassMotion 11.0'
& "$massMotion\MassMotionConsole.exe" `
  --project "$massMotion\Examples\Journey_Simple.mm" `
  --scriptfile (Resolve-Path src/crowd_control_agent/simulation/urban_native_sdk.py).Path
```
