# MassMotion现有分区与A至Q分区对比

日期：2026-11-12。性质：实际几何与现有统计配置的只读对照图，不是A—Q分区实现记录。

![MassMotion现有分区与用户A至Q分区对比](assets/2026-11-12_MassMotion现有分区与A至Q分区对比.png)

[SVG矢量版](assets/2026-11-12_MassMotion现有分区与A至Q分区对比.svg)。[业务区域定义](../framework/2026-11-12_仿真域与业务区域定义.md)。

## 数据与范围

- 源工程：`E:/MassMotion/Bund_v2038_20261109/bund_v2038.mm`；SHA-256：`4087f2865136d700ec0b05037398ba4836d6245c4e9143f9f06d1ef2500acf39`。已直接读取工程XML对象目录，共281个对象，并核对现有N/D/C配置所对应的FN/FD/FC原生对象名称存在。
- 几何：`E:/MassMotion/Bund_v2038_20261109/config/network_layout.json`，SHA-256：`d7c9ef1123900c810c43bdd87c15b4f5624e170f9287b264f0fe5c06b5ddf7b6`；当前配置含5个Floor、16个Stair、1个Ramp。
- 统计定义：`E:/MassMotion/Bund_v2038_20261109/config/sensors.json`，SHA-256：`8c926ab4a9e810b12193bca8de991d965d2785908ebdb818973d5dbbd5da040e`；共5个人数区、5个局部密度窗、12个断面。上图展示沿江N_REG04/05、全部5个D窗和C_UP04—08，南京东路N_REG01—03与其断面位于比较框外。
- 原图：用户提供的A—Q示意图，17区全部计入总人数并分别报告；下图完整嵌入原图。
- 绘图投影：横轴为MassMotion z，纵向为MassMotion x，保持世界几何等比例。源工程坐标说明中北向与z反向。为控制SVG体积，几何显示简化容差0.025米，保留孔洞；不用于导出新的业务边界。

## 对比结论与限制

当前N_REG05是平台和连接的大统计区，D_PLAT01—05是5个局部密度窗口，二者不能直接替代用户指定的A—Q业务分区。原生计数断面04—08可作后续配准的候选参照，仍须核对上下端和图示通道位置。图中未添加A—Q候选世界多边形，也未将既有D窗改名为业务区。

两个面板未进行像素与世界坐标配准，比例尺分别独立；图示边界的三维位置、计算面归属及其与模型几何的覆盖关系仍待核对。上图来自现有计算几何与统计定义重绘，不是一次新的MassMotion仿真输出。

复现：`python scripts/plot_business_region_comparison.py`。输出PNG尺寸2880×2520，并保留自包含SVG；源MassMotion工程在绘制前后哈希一致。
