# 论文 B 主路线图

## 英文方法框架图 · 三维相容情景

[完整 PDF](scenarios-3d/roadmap.pdf) · [相容情景生成](scenarios-3d/panel.pdf) · [主动仿真选点](scenarios-3d/selection.pdf) · [物理引导代理模型](scenarios-3d/surrogate.pdf) · [主动查询得分](scenarios-3d/score.pdf) · [离线交互演示](scenarios-3d/demo.html) · [600 DPI PNG](scenarios-3d/roadmap-600dpi.png) · [TikZ 源码包](PaperB-roadmap-EN-3D.zip) · [编辑说明](scenarios-3d/README.md)

左上角采用[夫子庙卫星影像](scenarios-3d/assets/fuzimiao-satellite.jpg)，北向朝上，两桥标注可在 TikZ 中编辑。卫星影像 © Maxar © Mapbox © OpenStreetMap。

固定南向占比与次要来流倍率，用盲区人数、剩余驻留时间、桥梁来流量展示五维状态的三维切片。相容椭球和样点用于讲解。主图与局部图共用 `scenarios-3d/scenario-panel.tex`，下方矩阵的 24 列对应去重后的 24 个蓝点。

## 英文方法框架图

[论文用 PDF](physics-rkhs/roadmap.pdf) · [600 DPI PNG](english-600dpi/preview.png) · [TikZ 源码包](PaperB-roadmap-EN.zip) · [中英对照](physics-rkhs/comparison.png) · [编辑说明](physics-rkhs/README.md)

以[物理先验与分层松弛版原图](physics-rkhs/source.png)为依据。在 `physics-rkhs/` 中编译 `roadmap.tex`，编辑 `figure.tex` 与 `styles.tex`。若通过 image-to-tikz 重新构建，以 `scene.json` 为准。六个场景素材位于 `physics-rkhs/assets/`。底部三幅为重新取景的 Blender 静态示意，分别展示文德桥北口、文德桥桥面和文源桥北口。

## 南京夫子庙—内秦淮河

[附件原图](reference/roadmap.png) · [渲染选图](preview/overview.png) · [两桥定位检查](preview/anchor-check.png) · [可编辑 Blender 场景](source/fuzimiao.blend)

![文德桥在左下，文源桥在右上，两桥分别连接内秦淮河两岸。近景展示两处北桥头的双向示意人流。](preview/overview.png)

## TikZ 用图

六种候选措施可以复用同一张无人底图，方向、限流点和文字用 TikZ 叠加。观测示意可用两张带人的桥头近景。四个机位各有同构图的两版 PNG，均为 600 dpi，无标注。

| 机位 | 无人 | 示意人群 | 像素 |
| --- | --- | --- | --- |
| 双桥全景 | [twin-empty](assets/fuzimiao/twin-empty.png) | [twin](assets/fuzimiao/twin.png) | 2400 × 1800 |
| 横向宽景 | [panorama-empty](assets/fuzimiao/panorama-empty.png) | [panorama](assets/fuzimiao/panorama.png) | 3000 × 1200 |
| 文德桥北桥头 | [wende-empty](assets/fuzimiao/wende-empty.png) | [wende](assets/fuzimiao/wende.png) | 1440 × 1600 |
| 文源桥北桥头 | [wenyuan-empty](assets/fuzimiao/wenyuan-empty.png) | [wenyuan](assets/fuzimiao/wenyuan.png) | 1440 × 1600 |

[定位示例](tikz/anchor-check.tex) 按默认样式标出桥轴，未指定期刊。在本目录运行两次 `pdflatex tikz/anchor-check.tex`。可直接复用其中的 `\checkview` 结构。将图放在局部原点，以图宽、图高为坐标单位，左下角为 (0,0)，右上角为 (1,1)。全景用 `\input{tikz/twin.tex}`，宽景用 `\input{tikz/panorama.tex}`。同机位切换人群无需换坐标。裁切后需重新投影。

- `wendeN`、`wendeC`、`wendeS` 分别对应文德桥北桥台、桥心、南桥台。文源桥前缀为 `wenyuan`。
- 两桥向南均沿 N → C → S，向北反向。箭头按桥轴绘制，避免用画布竖直方向代替桥向。
- [机位参数](source/cameras.json) 记录正交相机及桥位归一化坐标。点位从 [v3 几何节点](../../../models/fuzimiao/geometry_walkable_v3.json) 投影。两座桥的相对位置和河岸轮廓沿用原模型。

## 来源与复用

底模为项目的 [walkable_v3](../../../models/fuzimiao/依据.md)，原路径为 `artifacts/paper_b_urban_walkable_v3/fuzimiao/fuzimiao_qinhuai.blend`。原件 SHA-256 为 `a5c844691b84d59f87fd98154ecc6958b5ccf25bbace02c12d4c35b5204a1d12`。论文图注请保留 **© OpenStreetMap contributors (ODbL)**，见 [地图数据署名](https://www.openstreetmap.org/copyright)。

渲染副本使用 Blender 5.2.2 LTS、Cycles、16 采样、降噪和 AgX。重渲染时选择同名相机，按表中尺寸设置输出，将采样设为 16。集合 10–14 为新增表现层，包含岸线衬景、栏杆、屋顶立面、树木和行人。关闭集合 14 的渲染可得到无人版。行人是静态示意布置，建筑细节和绿化为示意造型。引用为场景示意图，不作为视频观测帧或 MassMotion 仿真结果。

[几何检查明细](source/render-qa.json) 记录分组面数及提醒。可见场景共 213 个网格、2,047,210 个三角面，文件中有 39 种材质。双桥与岸线已核对重面和悬空。分件接缝保留重合顶点与内部接触面，桥基、岸墙和树根位于路面以下。屋顶、植被和人群超过单组 30 万面检查上限，对这三组以渲染图复核遮挡，部分屋顶与行人小构件有法线提示。上述取舍仅供固定机位出图。
