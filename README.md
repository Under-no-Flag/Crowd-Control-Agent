# Crowd-Control-Agent

研究完成后的业务目标是：预测观景平台E区客流并建议管控措施，以及在摄像头不完整覆盖时推演指定措施下B—E区的客流变化。输出面向区域负荷、拥挤时段、排队回溢和措施效果，不要求逐人位置精确预测。用户已确认采用现有工程全部可行走范围作为仿真域，业务区按安保示意图划为A—Q，全部合计并逐区报告，三维几何映射待核对，见[仿真域与业务区域定义](doc/framework/2026-11-12_仿真域与业务区域定义.md)。参考世界2—10号通道相机已按用户GeoJSON设置，分区覆盖映射待核对；能力现状、未明确环节及研究顺序见[业务场景重定义与研究缺口](doc/framework/2026-11-11_业务场景重定义与研究缺口.md)。以下为已有原型能力，不代表完整业务闭环已实现。

当前原型使用MassMotion外滩v2.038场景建立合成参考世界，直接采集行人位置、速度与目的地真值。已接入百度头肩跟踪的实际响应，并实现高平台单相机的局部状态估计与MassMotion初始化链路。

文档按 [plans：实施计划](doc/plans/)、[record：实验与运行记录](doc/record/)、[framework：研究框架与评价规范](doc/framework/) 分类，文件名统一使用 `YYYY-MM-DD_标题` 前缀。文献资料位于 [framework/literature](doc/framework/literature/)，完整规则见 [AGENTS.md](AGENTS.md#文档组织与命名)。

[A/B/C统一代码框架与模块架构](doc/framework/2026-11-12_ABC统一代码框架与模块架构.md)给出共享执行内核、A/B方法接口、C策略反馈及独立评价隔离的Mermaid设计草案；尚未实施。

[论文A初始化与聚合预测数学方案](doc/framework/2026-11-13_论文A初始化与聚合预测数学方案.md)定义局部观测、守恒与行为约束、相容初态、微观实现和聚合预测，并给出状态非唯一时预测仍可能有效的条件推导。[论文B核心问题与数学方案](doc/framework/2026-11-13_论文B核心问题与数学方案.md)定义同情景措施比较、风险转移、可接受措施及强度—时长边界，包含应用场景、潜在风险和独立验证设计。两份均为研究方案；分工与独立实验约定见[两篇论文划分方案](doc/plans/2026-11-11_两篇论文划分与独立验证方案.md)。

[仿真域与业务区域定义](doc/framework/2026-11-12_仿真域与业务区域定义.md)用于逐轮记录用户的空间范围、业务划区及MassMotion对象映射，当前处于定义中。

[MassMotion现有分区与A—Q业务区对比图](doc/record/2026-11-12_MassMotion现有分区与A至Q分区对比.md)展示现有统计几何与用户分区图的区别，提供PNG与SVG；A—Q的世界边界仍待配准。

[参考世界2—10号通道相机与近景预览](doc/record/2026-11-12_参考世界2至10号通道相机设置与验证.md)记录九机坐标、视角和验证结果。4号保留原姿态，其余采用45°视场、平台面上方6米近景。打开`artifacts/bund_reference/bund_reference_replay.mm`，选择`RW_camera_channel_02`至`RW_camera_channel_10`书签；生成配置读取`config/reference_camera_setup.json`和归档GeoJSON。当前已保存工程并核对截图，九机完整视频尚未重录。

[2—10号通道双向通行实现与验证](doc/record/2026-11-12_参考世界2至10号通道双向通行实现与验证.md)：补齐2、3、9、10号原生连接，保留4—8号。48条旅程、1236人完成660秒原生仿真；9个通道各18人上行、18人下行，324次完整行程全部通过，独立轨迹检查一致。新工程与回放已安装，相机姿态保持原值；通行能力尚未标定。

[新增14个区域相机设置与验证](doc/record/2026-11-12_新增14个区域相机设置与验证.md)：按新GeoJSON的14个可见多边形，各新增一台相机，允许部分覆盖；按用户反馈，当前高于目标平台8米、垂直视场50°。按用户标注混合配置7台横向、7台斜向，均从内陆侧朝目标区域拍摄。书签为`RW_camera_region_01`至`RW_camera_region_14`；与原9台通道相机合计23台，已加入可运行工程和回放。记录含最新布局图及14张原生取景预览，现有仿真结果继续保留。

[场景建立与行人初始化任务定义](doc/framework/2026-11-11_仿真场景建立与行人初始化任务定义.md)区分出生portal、一次性/时间表出生机制、目的地portal，以及在场人群状态和[未来入流边界条件](doc/framework/2026-11-11_未来入流边界条件定义.md)。初始化同时定义在场位置/速度/目标和未来入口位置分布、到达速率、入场速度及目标分布；快照人口和未来需求分别记账。未来入流估计尚未接入当前高平台续跑。

初始化方案的合理性、客流风险预测和管控措施选择分别评价，见 [仿真初始化评价体系](doc/framework/2026-11-11_仿真初始化评价体系.md) 与 [评价协议模板](config/initialization_evaluation_protocol.json)。模板中的验收阈值尚未登记，现有30秒区域人数开发分数不能直接作为风险或管控能力合格结论。

已有轨迹已补算30秒全时段的风险代理指标，包括密度峰值、热点、双向诊断流量与阈值暴露曲线，见 [已有数据的客流风险代理评价](doc/record/2026-11-11_已有数据的客流风险代理评价.md)。复现运行 `python scripts/evaluate_existing_risk_diagnostics.py`，不新增模型推理或仿真。

高平台链路执行 `./scripts/run_platform_initializer.ps1`，复用现有百度响应缓存，不重复调用云API。当前在89.8秒初始化15名行人，完成20个SDK注入检查与30秒自由续跑。打开 `artifacts/platform_initializer/platform_initialized_replay.mm`，选择 `PlatformEstimated` 查看回放；完整流程、开发诊断和限制见 [高平台初始化实现与验证](doc/record/2026-11-11_高平台初始化实现与验证.md)。目的地仍是候选下一目标分布，最终目的地未知。

千人压力重试执行 `./scripts/run_platform_1000.ps1`，会生成独立参考世界、4K视频并重新请求100帧百度检测。本次参考人口1000人，百度每帧检出34—58人，最终初始化54人并完成30秒自由续跑；当前整帧检测不足以恢复完整千人状态。结果位于 `artifacts/platform_1000/`，见 [高平台千人场景重试](doc/record/2026-11-11_高平台千人场景重试.md)。仅复核已有结果使用 `-SkipReference -SkipRender -SkipDetection -SkipInitialize`，不再请求云API。

混合初始化现在默认用本机 **DM-Count区域人数＋区域内部密度权重**，继续复用百度动态跟踪。运行 `./scripts/run_platform_hybrid.ps1`；`-SkipSimulation` 只复核现有结果，`-RefreshCounts` 在 `alphapose` 环境重新推理3帧后重建。新结果独立存于 `artifacts/platform_dmcount_density/`，见 [密度布人与三层评价](doc/record/2026-11-11_DM-Count密度布人与三层评价.md)，分别评价原始图像质量、世界坐标初态和实际30秒自由续跑。密度提议包含显式5%合法面积正则项，以满足身体间距；不是精确个体恢复。

旧DM-Count区域内均匀布人作为配对对照保留在 `artifacts/platform_dmcount/`，复核用 `./scripts/run_platform_hybrid.ps1 -PositionSource uniform -SkipSimulation`，见 [最初计数替换实测](doc/record/2026-11-11_DM-Count本机混合初始化替换实测.md)。密度布人保持该对照的区域人数、观测个体、水平速度、目标和原生运行设置，仅改变匿名位置、计算面及相应切向垂直速度。模型参数见 `config/platform_dmcount.json`，布人协议见 `config/dmcount_density_placement.json`。本机计数仍有空背景误报，尚未校准。

旧百度ROI混合对照仍保留：14名观测个体＋547名匿名样本，共561人，另10人未定位；复核使用 `./scripts/run_platform_hybrid.ps1 -CountSource baidu-roi -SkipSimulation`，见 [百度混合初始化实测](doc/record/2026-11-11_百度单摄像头混合初始化实测.md)。几何后处理依赖见 `requirements-platform-hybrid.txt`，网络推理依赖已有 `D:/Anaconda/envs/Alphapose` 环境、模型权重、素材和动态观测缓存。

设计与数据边界见 [参考世界与仿真初始化](doc/framework/2026-11-10_参考世界与仿真初始化.md)。需求、端口和固定摄像机见 [场景配置](config/bund_reference.json)。

在PowerShell中执行：

```powershell
./scripts/bund_reference.ps1
```

输出目录为 `artifacts/bund_reference/`，大型文件不纳入Git：

- `bund_reference.mm`：含原场景、2—10号双向通道、48条旅程与23个摄像机书签的可运行工程。
- `bund_reference_replay.mm`、`reference.mmdb`：已运行的原生回放与结果数据库。
- `01_stairs04.mp4`、`02_platform34.mp4`、`03_stairs05_06.mp4`：此前三机布局的历史参考视频；重新运行完整流水线将按当前配置生成`channel_02.mp4`至`channel_10.mp4`。
- `trajectories.csv`：5Hz个体位置、速度、计算面和目的地真值。
- `initial_state.json`、`hidden_truth.json`：指定时刻的初始化状态与单独保存的隐藏目的地。
- `run_report.json`、`channel_connections_verification.json`：当前完成状态、逐方向通行证据、数据库与轨迹检查及文件哈希。
- `camera_project_verification.json`、`camera_checks/`：两个工程重新打开的检查与通道相机原生预览。此前三机媒体的`verification.json`已归档到`artifacts/channel_connections_02_10/before/`；完整流水线按当前23台相机重录后再生成新的媒体验证。
- `region_camera_install_verification.json`、`region_camera_checks/`：14台区域相机的安装检查与原生预览。完整流水线现按23台相机配置生成视频。

场景源文件 `E:/MassMotion/Bund_v2038_20261109/bund_v2038.mm` 保持原状。输出状态以实际报告为准，文件存在本身不代表验证通过。仿真需求为演示假设，尚未由现场客流标定。

已有Blender真实服装人物版对应此前三机布局，使用同一批原生轨迹与时间段，历史视频为`01_stairs04_blender.mp4`、`02_platform34_blender.mp4`、`03_stairs05_06_blender.mp4`。重新运行`./scripts/run_blender_reference.ps1`会读取当前相机配置及各机视场角，输出在`artifacts/bund_reference/blender/`；本次未重渲染九机服装人物视频。源流程参考`D:/PTProjects/yudao-ruoyi-opt/Massmotion-cli/scripts/`，人物素材为`E:/MassMotion/Bund_v2038_20261109/illustration/assets/people_ready.blend`。

素材是静态扫描网格，渲染驱动位置与朝向，没有骨骼步态。Eevee环境背景配合人物层深度测试进行合成，保留环境遮挡，省略人物投向环境的动态阴影。25fps画面来自5Hz轨迹插值，不能视为25Hz独立观测。原橙色人物视频保留用于比较。
