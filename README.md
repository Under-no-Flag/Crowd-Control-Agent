# Crowd-Control-Agent

MassMotion 单任务分发已接入 `crowd-control dispatch`，可使用本机、Windows Server 和 Linux/Wine 节点构建与复测情景库。节点按 CPU、内存和磁盘准入，结果回传校验后才允许远端清理。[配置模板](config/dispatch/center.example.json) · [使用说明](doc/plans/2026-12-05_MassMotion仿真任务分发中心使用说明.md)

研究完成后的业务目标是：预测观景平台E区客流并建议管控措施，以及在摄像头不完整覆盖时推演指定措施下B—E区的客流变化。输出面向区域负荷、拥挤时段、排队回溢和措施效果，不要求逐人位置精确预测。用户已确认采用现有工程全部可行走范围作为仿真域，业务区按安保示意图划为A—Q，全部合计并逐区报告，三维几何映射待核对，见[仿真域与业务区域定义](doc/specs/2026-11-12_仿真域与业务区域定义.md)。参考世界2—10号通道相机已按用户GeoJSON设置，分区覆盖映射待核对；能力现状、未明确环节及研究顺序见[业务场景重定义与研究缺口](doc/feasibility/2026-11-11_业务场景重定义与研究缺口.md)。以下为已有原型能力，不代表完整业务闭环已实现。

当前原型使用MassMotion外滩v2.038场景建立合成参考世界，直接采集行人位置、速度与目的地真值。已接入百度头肩跟踪的实际响应，并实现高平台单相机的局部状态估计与MassMotion初始化链路。

文档按 [framework：四份核心研究方案](doc/framework/)、[feasibility：可行性与可解性分析](doc/feasibility/)、[specs：场景与评价规范定义](doc/specs/)、[plans：实施计划](doc/plans/)、[record：实验与运行记录](doc/record/) 分类；其中 `doc/framework/` 下 4 份持续迭代的核心研究方案不带日期前缀，其余文档统一使用 `YYYY-MM-DD_标题` 前缀。公共框架图、文献资料与数学教材分别位于 [assets](doc/assets/)、[literature](doc/literature/) 与 [refs](doc/refs/)，完整规则见 [AGENTS.md](AGENTS.md#文档组织与命名)。

**论文 B 的商街和外滩滨水游客实验共用 A/B/C 统一框架。** 从仓库根目录使用 Python 3.11+ 安装一次，之后通过同一个入口检查预设、运行设计和独立评分。原生运行使用 MassMotion 11，`plan` 可在无仿真器的机器上检查配置。独立评分需要先有已封存的设计结果。[架构设计及已接入范围](doc/framework/ABC统一代码框架与模块架构.md) · [预设与协议](config/experiments/) · [核心代码](src/crowd_control_agent/)

```powershell
python -m pip install -e .
crowd-control plan --preset paper_b_quays
crowd-control run --preset paper_b_quays
crowd-control evaluate --preset paper_b_quays --reference config/experiments/heldout/quays_service.json
```

默认产物位于 `artifacts/unified/<experiment_id>/<task_id>/`。用 `--out` 指定数据盘，用 `--workspace` 指定包含配置与原生模型的仓库。模块选择和工作进程数的优先级由低到高是框架默认值、预设、`--config` JSON、命令行。预设引用的独立协议固定时钟、判据和预算。新增论文 B 实验沿用这个入口，论文 A 和 C 的替换位置分别是 `methods/initialization` 与 `methods/policies`。

首个统一预设在 6 个设计分支上封存沿河分流，12 个留出分支中该措施有 2/4 个同批对照达标。原有 45 个商街分支经迁移后的评分器逐字段复现。[统一入口的原生实验与兼容性记录](doc/record/2026-11-25_统一架构接入论文B商街实验与留出复验.md)

论文 B 当前的三场景基准入口为 `crowd-control plan --preset paper_b_trc`。参评方法读取当时可用的计数，自行提出客流假设，按格购买不同未来次序的仿真。开发分层、独立留出和延迟管控使用同一套原生模型。[接口、核验进度与复跑命令](doc/record/2026-11-26_TRC条件工况与随机查询基准修复.md)

双端车站、青岚峡景区和外滩的全景与关键通行位置见[MassMotion 三场景多视角截图](doc/record/2026-11-30_MassMotion三场景多视角截图.md)。

论文 B 的场景补充包括车站截点站台计数、景区提前触发入口限流，以及三场景 15 段中档开发历史的五档查询预算。原主库、两个新增专项和外滩检修复开分别评分。[场景设置、独立留出与运行命令](doc/record/2026-12-01_论文B车站盲区核验与景区限流补充实验.md)

原版留出分配可通过 `paper_b_trc_conditional_20261127` 及 `config/experiments/heldout/trc_test_confirmatory.json` 复现。修订的 `paper_b_trc_balanced` 保留其历史与未来次序，抬高外滩轻档停留上界，并将车站轻档按东西方向对半分配。主持端使用 `paper_b_trc_inspect20` 单独核对原反转题在等待 20 秒后的可解率。外滩检修专项沿用 `paper_b_bund_common` 的几何、措施与判据，四段留出历史的预设为 `paper_b_bund_common4`。[实验口径、截点支持及复跑命令](doc/record/2026-11-30_三场景留出库补充与延迟核验.md) · [三场景留出分层与核验回执](doc/record/assets/2026-11-30_三场景留出补充与后置核验数据.json)

外滩 6、7 号通道的延长分流实验使用 `paper_b_trc_bund_window`。原三场景留出集按 `paper_b_trc_holdout_disposition` 分别记录已分类历史与驻留支持冲突。[分流时长、独立留出与续跑命令](doc/record/2026-11-27_外滩分流时长配对实验.md)

原版 46 段开发历史的证据保留在原记录中。复现当时的代码与判据使用提交 `6175d4f`。车站闸前区及楼梯的规划参照继续沿用。[原版三场景开发记录](doc/record/2026-11-26_TRC三场景开发基准与外滩通道耦合核验.md) · [车站参照与逐题分层依据](doc/record/2026-11-26_TRC虚拟车站容量依据与开发工况分层.md)

论文 B 的**匿名双接收区现用双端车站模型**。旅客从两条站台经横通道和楼梯到东西站厅，从实际闸道出站。决策只接收两端闸前计数及其可用时间，客流生成器逐人抽取出口偏好。运行 `python scripts/run_paper_b_station_receivers.py all --out artifacts/station_base` 可复现实验。原矩形走廊和预约族保留为历史对照。[原生工程](models/anonymous_station/station.mm) · [场景截图、措施能力与无预约实验](doc/record/2026-11-25_匿名双接收区双端车站无预约管控实验.md)

论文 B 新增**青岚峡观瀑景区**。游客从入口广场过窄桥到平台拍照，可沿原桥或上层山道返回。48 个无预约原生分支比较双向、单向环游和入口暂缓放行，逐区检查桥面、入口和楼梯脚的负荷。[可编辑场景](models/scenic_gorge/gorge.mm) · [原生截图、逐分支结果与复跑](doc/record/2026-11-25_青岚峡观瀑景区客流管控原生实验.md)

论文 B 的两座**文旅商业街**采用独立的可编辑 MassMotion 工程。锦渡会馆商街比较两馆轮放与沿河分流，青禾里坡地夜市比较沿街取餐、内院取餐和坡道分向。45 个无预约分支同时核对主街、等候区、接收区负荷和游客行程。[锦渡会馆工程](models/festival_streets/quays.mm) · [青禾里夜市工程](models/festival_streets/terraces.mm) · [事件参考、场景截图及实验结果](doc/record/2026-11-25_米纳与梨泰院启发的两类文旅商街管控实验.md)

**当前外滩 L3** 使用 `crowd-control run --preset paper_b_bund_visits`。游客分时从边界入场，自愿观景后自行寻路，7 号坡道的两端由 MassMotion 原生门禁控制。评分分别统计观景、入口受阻、完成访问和局部高密度持续时长。公开输入为截点前两处局部计数。[当前情景库目录](config/experiments/scene_bank.json) · [数据、回放与复跑命令](doc/record/2026-11-25_外滩游客驻留原生排队与L3情景库修订.md)

旧版 L3 的固定起行次序、门额和空间阈值实验保留用于历史复现。旧版“未完成首程人秒”包括观景和行走，将其用作入口等待会高估等待代价。[历史阈值实验](doc/record/2026-11-24_外滩L3空间红线修订与论文B复测.md)

历史 T10 匿名双接收区按观测相容定义直接生成情景，再用原生回放检验。运行 `python scripts/run_paper_b_t10_observation_pool.py all` 可复现 36 题的固定模板对照、在线情景池和抽查结果。[实验配置](config/paper_b_t10_online_pool.json) · [空池、情景多样性与原生验证](doc/record/2026-11-24_论文B新观测相容定义的T10空池与情景多样性检验.md)

论文 B 的式（B5）复验在匿名双接收区和外滩多层三维工程中逐人核对到队与绕行，按有向通道核对放行，并从原生数据库重建逐秒分区人数。实验保留原自由步速底数和提前计入到达的对照。[实验预设](config/paper_b_b5_network.json) · [两组原生复验与结果](doc/record/2026-11-24_式B5匿名双区与外滩多层多通道原生复验.md)

修订式（B5）的新增实验追踪每条改道链路的离开、抵达和仍在途的人数，并按物理跨界更新各分区存量。外滩 7 号通道实施 45 秒管控，随后观察 155 秒恢复过程。[复测配置](config/paper_b_b5_conservation_retest.json) · [匿名双区与外滩的复测结果](doc/record/2026-11-25_修订式B5的绕行在途与物理跨界复验.md)

[论文B阶段1实验方案](doc/plans/2026-11-14_论文B阶段1观测相容情景与管控效果差异实验.md)：按2026-11-14手动调整的23台相机，由参考世界经可见性掩码生成局部观测，构造历史相容的驻留/盲区状态情景，配对比较7号通道暂停上行与不管控的效果；包含相容判据、独立验证与计算预算。驻留开发先导已运行，完整协议尚未完成。

[论文B四分支先导实施记录](doc/record/2026-11-14_论文B观测相容情景四分支先导实施与验证.md)：23机静态遮挡观测网关和原生四分支已完成，9652条历史观测逐项一致。短/长剩余驻留造成的主指标措施效果差异约0.054人，未达2人门槛；瞬时时序差异另列探索性诊断。尚未进行独立随机重复或盲区位置因素验证。

[论文B仅4—8号通道单向管控补充实验](doc/record/2026-11-14_论文B仅4至8号通道单向管控补充实验.md)：全部双向、7号只上、7号只下和4/5上行—6/7/8下行共8个短/长驻留分支已完成，8618条23机历史观测完全一致，实际方向与人口守恒核验通过。最大主指标效果差0.574人，未达2人门槛。使用新的4—8号游览路线及独立双向对照；仍为单种子开发结果。

[论文B千人配置探索计划](doc/plans/2026-11-15_论文B措施效果差异的机制诊断与千人配置探索.md)：从1128人负荷、80人停留差异、路线与管控时段重合、集中生成四级配置检验效果差异机制；保持23机、120秒公开历史和原生0.2秒步长，按预先登记的预算执行开发筛查与第二种子复核。

[论文B千人配置探索结果](doc/record/2026-11-15_论文B千人配置探索与措施效果差异诊断.md)：20次原生仿真及核验完成。仅增加人数的D为−0.416人；扩大停留差异群体后为5.133人；路线与限行时段对齐后为26.308人；集中生成后为30.936人，第二种子复核为36.669人。各组四分支23机历史完全一致。发现对向缓行及集中引导目标的潜在影响，结果限于开发机制证据，不代表现场容量校准、独立验证或措施推荐。

[5000人、1秒步长相容场景](doc/record/2026-11-15_5000人一秒步长观测相容场景.md)：两个剩余停留世界及各自基线/管控版本共4个原生分支完成，截点均实际在场5000人，23机9242条公开历史内容完全一致。实际差异群体42人、平台47人，其余主要积压在南京东路和过街区域；属于全域拥挤型，不代表平台高负荷。场景目录、配置及回放链接见记录；原生dt=1秒未经0.2秒等价验证。

[5000人盲区空间相容情景](doc/record/2026-11-15_5000人盲区空间相容情景.md)：每组固定4000人，仅改变1000人的北侧、南侧、两端分散盲区位置；dt=1秒，6个原生分支完成，23机553938条公开历史完全一致。7/8只上600秒的平均留存人数效果分别为269.026、110.704、204.822人，范围跨度158.322人。组内逐人停留与出口分配相同；开发构造验证，尚非现场或独立验证。回放无人时见[显示开关排查](doc/record/2026-11-15_回放行人不可见显示排查.md)。

[平台高负荷相容世界](doc/record/2026-11-15_平台高负荷观测相容世界.md)：新增平台已有5000名游客的初始占用场景，dt=1秒；300秒截点时四分支的平台和目标片段内均实际5000人。300人的剩余停留设为20/600秒，23机443707条公开历史完全一致。双向与7/8只上两工况的措施效果差D=109.821人。新组内部相容，不代表5000人自然抵达平台或与旧组共享观测；无未来外部入流，属于开发压力验证。配置、四个回放及分布曲线见记录。

[论文A初始化与聚合预测数学方案](doc/framework/论文A初始化与聚合预测数学方案.md)定义局部观测、守恒与行为约束、相容初态、微观实现和聚合预测，并给出状态非唯一时预测仍可能有效的条件推导。[论文B核心问题与数学方案](doc/framework/论文B核心问题与数学方案.md)定义同情景措施比较、风险转移、可接受措施及强度—时长边界，包含应用场景、潜在风险和独立验证设计。[论文C专家判断与主动诊断Agent框架方案](doc/framework/论文C专家判断与主动诊断Agent框架方案.md)定义面向客流预测与管控评估的任务导向仿真建模与主动诊断Agent研究框架。三份及统一代码框架均位于 `doc/framework/`；分工与独立实验约定见[两篇论文划分方案](doc/plans/2026-11-11_两篇论文划分与独立验证方案.md)。

[仿真域与业务区域定义](doc/specs/2026-11-12_仿真域与业务区域定义.md)用于逐轮记录用户的空间范围、业务划区及MassMotion对象映射，当前处于定义中。

[MassMotion现有分区与A—Q业务区对比图](doc/record/2026-11-12_MassMotion现有分区与A至Q分区对比.md)展示现有统计几何与用户分区图的区别，提供PNG与SVG；A—Q的世界边界仍待配准。

[参考世界2—10号通道相机与近景预览](doc/record/2026-11-12_参考世界2至10号通道相机设置与验证.md)记录九机坐标、视角和验证结果。4号保留原姿态，其余采用45°视场、平台面上方6米近景。打开`artifacts/bund_reference/bund_reference_replay.mm`，选择`RW_camera_channel_02`至`RW_camera_channel_10`书签；生成配置读取`config/reference_camera_setup.json`和归档GeoJSON。当前已保存工程并核对截图，九机完整视频尚未重录。

[2—10号通道双向通行实现与验证](doc/record/2026-11-12_参考世界2至10号通道双向通行实现与验证.md)：补齐2、3、9、10号原生连接，保留4—8号。48条旅程、1236人完成660秒原生仿真；9个通道各18人上行、18人下行，324次完整行程全部通过，独立轨迹检查一致。新工程与回放已安装，相机姿态保持原值；通行能力尚未标定。

[新增14个区域相机设置与验证](doc/record/2026-11-12_新增14个区域相机设置与验证.md)：按新GeoJSON的14个可见多边形，各新增一台相机，允许部分覆盖；按用户反馈，当前高于目标平台8米、垂直视场50°。按用户标注混合配置7台横向、7台斜向，均从内陆侧朝目标区域拍摄。书签为`RW_camera_region_01`至`RW_camera_region_14`；与原9台通道相机合计23台，已加入可运行工程和回放。记录含最新布局图及14张原生取景预览，现有仿真结果继续保留。

[2026-11-14用户手动相机导入](doc/record/2026-11-14_用户手动相机视点导入与验证.md)：9个新建`camera-channel-*`视点与14个修改后的区域视点已记录为最高优先级配置，并同步到主工程和回放。23台原生书签重新生成及重新打开检查通过。

新的[游览行为与定时管控参考世界](doc/record/2026-11-12_参考世界游览行为与定时管控实现与验证.md)位于 `artifacts/bund_behavior/bund_behavior.mm`，继承23个相机，配置南京东路两个入口、平台游览、10号下行和原路返回。运行 `./scripts/bund_behavior.ps1 -Preset normal`；混合管控使用 `-Preset mixed_controls -SkipBuild`，由SDK执行靠右行走、通道方向切换、两个路口三等待区放行及直行/北向分流交替批次。需求和时窗见 `config/bund_behavior.json`；各预设的完成状态以独立报告为准。下述 `bund_reference.ps1` 与1236人结果保留为此前的通道连通性实验。

[中间节点精简与内存对比](doc/record/2026-11-12_中间节点精简与MassMotion内存对比.md)：按用户要求，中间引导节点175→18，保留39个必要节点，总目标214→57。统一20厘米网格的原生初始化中，峰值工作集12.38→7.03GiB（降低43.2%），耗时202→96秒；不以空载初始化替代完整客流行为验证。

[场景建立与行人初始化任务定义](doc/specs/2026-11-11_仿真场景建立与行人初始化任务定义.md)区分出生portal、一次性/时间表出生机制、目的地portal，以及在场人群状态和[未来入流边界条件](doc/specs/2026-11-11_未来入流边界条件定义.md)。初始化同时定义在场位置/速度/目标和未来入口位置分布、到达速率、入场速度及目标分布；快照人口和未来需求分别记账。未来入流估计尚未接入当前高平台续跑。

初始化方案的合理性、客流风险预测和管控措施选择分别评价，见 [仿真初始化评价体系](doc/specs/2026-11-11_仿真初始化评价体系.md) 与 [评价协议模板](config/initialization_evaluation_protocol.json)。模板中的验收阈值尚未登记，现有30秒区域人数开发分数不能直接作为风险或管控能力合格结论。

已有轨迹已补算30秒全时段的风险代理指标，包括密度峰值、热点、双向诊断流量与阈值暴露曲线，见 [已有数据的客流风险代理评价](doc/record/2026-11-11_已有数据的客流风险代理评价.md)。复现运行 `python scripts/evaluate_existing_risk_diagnostics.py`，不新增模型推理或仿真。

高平台链路执行 `./scripts/run_platform_initializer.ps1`，复用现有百度响应缓存，不重复调用云API。当前在89.8秒初始化15名行人，完成20个SDK注入检查与30秒自由续跑。打开 `artifacts/platform_initializer/platform_initialized_replay.mm`，选择 `PlatformEstimated` 查看回放；完整流程、开发诊断和限制见 [高平台初始化实现与验证](doc/record/2026-11-11_高平台初始化实现与验证.md)。目的地仍是候选下一目标分布，最终目的地未知。

千人压力重试执行 `./scripts/run_platform_1000.ps1`，会生成独立参考世界、4K视频并重新请求100帧百度检测。本次参考人口1000人，百度每帧检出34—58人，最终初始化54人并完成30秒自由续跑；当前整帧检测不足以恢复完整千人状态。结果位于 `artifacts/platform_1000/`，见 [高平台千人场景重试](doc/record/2026-11-11_高平台千人场景重试.md)。仅复核已有结果使用 `-SkipReference -SkipRender -SkipDetection -SkipInitialize`，不再请求云API。

混合初始化现在默认用本机 **DM-Count区域人数＋区域内部密度权重**，继续复用百度动态跟踪。运行 `./scripts/run_platform_hybrid.ps1`；`-SkipSimulation` 只复核现有结果，`-RefreshCounts` 在 `alphapose` 环境重新推理3帧后重建。新结果独立存于 `artifacts/platform_dmcount_density/`，见 [密度布人与三层评价](doc/record/2026-11-11_DM-Count密度布人与三层评价.md)，分别评价原始图像质量、世界坐标初态和实际30秒自由续跑。密度提议包含显式5%合法面积正则项，以满足身体间距；不是精确个体恢复。

旧DM-Count区域内均匀布人作为配对对照保留在 `artifacts/platform_dmcount/`，复核用 `./scripts/run_platform_hybrid.ps1 -PositionSource uniform -SkipSimulation`，见 [最初计数替换实测](doc/record/2026-11-11_DM-Count本机混合初始化替换实测.md)。密度布人保持该对照的区域人数、观测个体、水平速度、目标和原生运行设置，仅改变匿名位置、计算面及相应切向垂直速度。模型参数见 `config/platform_dmcount.json`，布人协议见 `config/dmcount_density_placement.json`。本机计数仍有空背景误报，尚未校准。

旧百度ROI混合对照仍保留：14名观测个体＋547名匿名样本，共561人，另10人未定位；复核使用 `./scripts/run_platform_hybrid.ps1 -CountSource baidu-roi -SkipSimulation`，见 [百度混合初始化实测](doc/record/2026-11-11_百度单摄像头混合初始化实测.md)。几何后处理依赖见 `requirements-platform-hybrid.txt`，网络推理依赖已有 `D:/Anaconda/envs/Alphapose` 环境、模型权重、素材和动态观测缓存。

设计与数据边界见 [参考世界与仿真初始化](doc/specs/2026-11-10_参考世界与仿真初始化.md)。需求、端口和固定摄像机见 [场景配置](config/bund_reference.json)。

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
