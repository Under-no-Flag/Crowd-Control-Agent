# A/B/C 统一代码框架与多场景人群推演模块架构

首次创建：2026-11-12 ｜ 更新：2026-12-26 ｜ 版本：2.1

本文依据[论文 A 与论文 C 研究主题与实验设计方案](../plans/2026-12-25_论文A与论文C研究主题与实验设计方案.md)、[论文A数学方案](论文A人群隐状态推断与拥挤演化预测数学方案.md)、[论文B核心问题与数学方案](论文B核心问题与数学方案.md)、[论文C框架方案](论文C可信人群管控方案生成智能体框架方案.md)及[论文C动作空间规范](../specs/2026-12-26_论文C五类管控原语与四城开放动作空间规范.md)，定义 A/B/C（及储备方向 D）共用代码底座的职责边界、可替换接口、数据契约与工程实现状态。所有模块遵循“未完成验证的能力不标为已实现”原则，论文 B 已冻结执行层保持只读。

---

## 1. 总体架构与四城多场景共享底座

系统采用**一套多场景共享客流仿真与观测内核、三处解耦替换的研究接口（A 隐状态推断、B 固定菜单稳健判别、C 开放空间方案生成与风险有界决策）、一条严格单向隔离的参考真值评价通道**。主仿真底座覆盖四座真实三维城市 MassMotion 11.0 场景，并遵循统一角色隔离：

- **内部基准开发与验证场景**：南京夫子庙与内秦淮河（`fzm`）、首尔梨泰院坡巷（`itw`）；
- **跨场景外部验证（盲测）场景**：香港中环兰桂坊（`lkf`）、上海外滩滨水路网（`bund`）；
- **论文 A 外部实测扩展源**：公开长时实测物理轨迹集（Eindhoven `13784588`、ATC 大阪商业中心、MADRAS `13830435` 及可选 Grand Central 单场景视频接口测试）经统一空间盲区掩码适配器接入。

```mermaid
flowchart TB
    subgraph ENTRY["1. 实验协议与分层配置入口"]
        TASK["任务协议 TaskSpec（场景、截点、红线、预算、信息边界）"]
        CFG["分层配置解析 EffectiveConfig（默认 < 预设 < 文件 < 命令行 < 协议红线）"]
        REG["场景适配器与模块注册表 SceneSpec / ModuleSpec"]
    end

    subgraph DATA["2. 局部观测网关与真值单向隔离"]
        SRC["四城三维参考世界 / 公开实测轨迹集"]
        OBS["结构化局部观测网关 ObservationGateway（视锥与遮挡掩码、过线流量、匿名短轨迹、感知误差）"]
        TRUTH["隔离真值库 IsolatedTruth（盲区真值、未来真实到达、外部留出复验）"]
    end

    subgraph CORE["3. 共享客流推演内核与三处可替换位点"]
        INIT["论文 A 位点：methods/initialization/（S0 基线 / 人群隐状态推断与微观粒子集合实例化）"]
        BND["边界与动力学模块：methods/boundaries/（因果边界预测器 B0 与误差带）"]
        CTRL["管控原语与布局映射：methods/controls/（五类刚性原语、静态预案与开放管控布局）"]
        SIM["仿真调度内核：simulation/（同批客流平行对照、MassMotion SDK 调度与分发中心）"]
        ANA["公共物理账本：analysis/（人数守恒核查、面—线指标提取、守恒风险转移账本）"]
        ASSESS["论文 B 位点：methods/assessment/（PhysRes-Active 冻结实现与 B1—B7 统一基准）"]
        POL["论文 C 位点：methods/policies/ 与 orchestration/（预案调优、管控布局与无回流风险有界决策）"]
    end

    subgraph OUTEVAL["4. 标准化交付、单向评价与可追溯档案"]
        OUT["交付产物（A：面—线双终点拥挤区间；B：预案与核验条件；C：三态风险有界方案与转移账本）"]
        EVAL["独立离线评价器 evaluation/（B 经 paper_b_reporting.py 单源契约投影）"]
        PROV["运行档案 provenance/（完整生效配置、SHA-256 哈希、随机流与预算账本）"]
    end

    TASK --> POL
    CFG --> POL
    REG --> POL
    SRC -->|"仅发布因果局部观测"| OBS
    SRC -->|"单向隔离"| TRUTH
    OBS -->|"因果信息集 I0"| INIT
    OBS --> BND
    POL --> CTRL
    INIT --> SIM
    BND --> SIM
    CTRL --> SIM
    SIM --> ANA
    ANA -->|"固定 u0 预测结果"| OUT
    ANA -->|"固定菜单平行对照账目"| ASSESS
    ASSESS --> OUT
    ANA -.->|"仅内层探索/验证账目反馈（核定流严禁回流）"| POL
    POL -->|"单次终案核定与三态交付"| OUT
    OUT --> EVAL
    TRUTH --> EVAL
    SIM -.-> PROV
    OUT -.-> PROV
    EVAL -.-> PROV

    classDef resA fill:#E8F1F8,stroke:#1D5687,color:#162436;
    classDef resB fill:#E7F4EC,stroke:#286B45,color:#162436;
    classDef resC fill:#FAF2E1,stroke:#8A5A10,color:#162436;
    classDef kern fill:#E5F3F7,stroke:#126782,color:#162436;
    classDef eval fill:#ECEFF3,stroke:#3E4C59,color:#162436;
    class INIT resA;
    class ASSESS resB;
    class POL,CTRL resC;
    class BND,SIM,ANA,OBS kern;
    class TRUTH,EVAL,PROV eval;
```

---

## 2. A / B / C（及储备 D）解耦替换位点与实验预设矩阵

| 实验预设家族 | 编排/策略位点（C） | 初始状态位点（A） | 管控评估位点（B） | 固定条件与核心归因 |
| --- | --- | --- | --- | --- |
| `paper_a_*`（规划接入） | 固定单轮执行流程 | 切换：`S0` / 宏观加载 / 同化基线（EnKF、PF）/ **人群隐状态推断与微观粒子实例化** | 固定现行组织 \(u_0\)，不进行措施寻优 | 共享因果边界 \(\widehat{B}_0\) 与结构化局部观测 \(\mathcal{I}_0\)（或公开实测掩码），考核“面状局部高密 + 线性瓶颈排队”双终点 WIS、覆盖率与提前预警召回率 |
| `paper_b_*`（已实现冻结） | 固定评估协议流程 | 固定独立可运行的简单人数守恒初态 `S0` | 切换：`PhysRes-Active`（冻结主方法）与统一基准 `B1—B7`、维持现状 `u0`、事后全知参考 | 固定静态候选措施集 \(\mathcal{U}\) 与仿真预算，严格经 `paper_b_reporting.py` 单源报告契约投影输出标准化学术指标 |
| `paper_c_*`（规划接入） | 切换：固定流程 / 启发式组合搜索 / 适配 LLM Agent（PedAgent、TR-Agent、ChatSUMO）/ **渐进双层预案调优与管控布局智能体** | 固定与目标场景对齐的观测相容状态池输入 | 底层复用同批客流平行对照与守恒账本核算（开放空间 \(\mathcal{U}_{\rm open}\)） | 严格隔离内层探索/验证流与单次无回流终案核定流 \(\mathcal{S}_{\rm hold}\)，考核可信性四大指标与方案生成突破力 |
| `paper_d_*`（远期储备） | 预留多截点事件触发滚动重规划接口 | 预留在场隐状态与时变行为参数在线同化接口 | 预留分步平滑撤控防反弹评估接口 | 跨越 \(1.5\text{—}3\text{ h}\) 完整活动周期的连续闭环推演（当前仅作架构预留） |

预设配置覆盖优先级固定为：**框架默认值 < 实验预设 < 用户配置文件 < 命令行显式开关 < 协议不可覆盖红线**。禁止在算法源码中硬编码论文分支标识。

---

## 3. 核心数据契约与六条隔离守恒铁律

### 3.1 核心数据契约

| 数据契约 | 核心职责与物理约束 |
| --- | --- |
| `TaskSpec` / `SceneSpec` | 定义仿真域、关键步行空间（面状区域与线性瓶颈）、截点与发布双时钟、安全红线、现场岗位编制上限、总仿真预算及场景角色（`dev` / `external_validation`） |
| `ObservationBundle` | 仅承载满足 \(t^{\rm obs} \le t_0\) 且 \(t^{\rm avail} \le t_{\rm issue}\) 的结构化局部观测（断面过线流量、视锥人数/密度、单视锥匿名短轨迹）；盲区显式标记未知 |
| `LatentCrowdState` / `ParticleEnsemble` | 论文 A 的群体与分区级隐状态元组 \(z_0 = \{n_r, \alpha_r^{\rm beh}, \nu_r^{\rm rem}, \Pi_r^{\rm dep}, q_e\}\) 与经几何及队列守恒核验的多组微观粒子实现 \(\{\widetilde{X}_0^{(m)}\}\) |
| `ControlLayout` / `ControlParams` | 论文 C 的上层离散管控布局 \(\mathcal{G}\)（五类刚性措施类型、点位、方向、借道面启闭、联动关系）与下层预案调优参数 \(\theta\)（周期、时长、绿信比、配额） |
| `TransferLedger` | 同批客流平行对照下核算的 A/B/C 三类分区与连接面内部人数守恒风险转移账本，是论文 C 定向修改布局与生成忠实解释的唯一数值来源 |
| `ProvenanceRecord` | 每次运行落盘的完整合并配置、代码与模型 SHA-256、三层独立随机种子流、预算计费账本与双口径/单源报告映射回执 |

### 3.2 六条隔离与守恒工程铁律

1. **观测与真值物理单向隔离**：任何参考世界数据进入算法前必须经过 `ObservationGateway` 施加视锥、遮挡、身份销毁与双时钟截断；盲区真值、未来真实来流与外部留出复验仅允许 `evaluation/` 读取。
2. **严禁改动论文 B SHA-256 冻结层**：[paper_b_v4_evaluation_and_method_freeze.json](../../config/experiments/protocols/paper_b_v4_evaluation_and_method_freeze.json) 登记的 8 个冻结源码与协议文件全程只读，确保香港兰桂坊与上海外滩前瞻盲测审计完整。
3. **单源报告契约投影**：所有论文 B 汇总、图表与章节写作统一读取 [paper_b_reporting_contract.json](../../config/experiments/protocols/paper_b_reporting_contract.json) 并调用 [paper_b_reporting.py](../../src/crowd_control_agent/evaluation/paper_b_reporting.py)，隔离 `fzm`/`itw`（内部基准验证）与 `lkf`/`bund`（跨场景外部验证）以及 `fzm_2d`（补充对照）。
4. **排队积压与分流人数严格守恒**：限流入口拦下的客流必须完整计入门外队列或合法改道分流路径，禁止静默删人或强行锁死不同措施下的进场人数；管控开关与方向规则须经原生轨迹回读核验物理生效。
5. **内层探索/验证流与终案核定流无回流隔离（论文 C）**：允许向生成器反馈的诊断仅来自内层探索与验证流；用于计算有限样本风险上界 \(\overline{R}_{1-\delta}(u^\dagger; \mathcal{S}_{\rm hold})\) 的独立终案核定流仅作单次评估，严禁回流修改方案。
6. **禁止新增散落扁平脚本**：所有新实验与方法扩展统一接入 `src/crowd_control_agent/` 并在模块注册表登记，经 `crowd-control plan / run / evaluate / verify`（及分布式任务 `dispatch`）执行。

---

## 4. 目录映射与诚实实现状态表

```text
src/crowd_control_agent/
  contracts/                 # TaskSpec、SceneSpec、ObservationBundle 等数据契约与校验
  config/                    # 分层配置合并与模块注册表
  observations/              # 结构化局部几何观测算子、遮挡掩码与公开实测集掩码适配器
  methods/
    initialization/          # 论文 A：S0 基线、人群隐状态推断与微观粒子集合实例化
    boundaries/              # 因果边界预测器 B0 与到达/通行能力误差带
    controls/                # 论文 C：五类刚性管控原语、管控布局与现场动态约束映射
    assessment/              # 论文 B：PhysRes-Active（冻结）与 B1—B7 统一基准
    policies/                # 论文 C：预案调优、管控布局生成与三态风险有界决策策略
  orchestration/             # 任务调度、预算计量、流隔离门控与智能体执行循环
  simulation/                # 四城 MassMotion 11.0 场景适配、SDK 注入与平行对照调度
  analysis/                  # 人数守恒核查、面—线指标提取与守恒风险转移账本
  evaluation/                # 隔离离线评价器与论文 B 单源报告契约投影
  provenance/                # 配置快照、哈希、种子流与可追溯回执
```

| 能力模块 | 当前真实实现状态 | 说明与后续接入位置 |
| --- | --- | --- |
| 统一 CLI 与配置注册表（[cli.py](../../src/crowd_control_agent/cli.py)、[registry.py](../../src/crowd_control_agent/config/registry.py)） | **已实现** | 支持 `plan / run / evaluate / verify / dispatch` 统一入口与多节点 MassMotion 分发 |
| 论文 B 四城评估、冻结主方法与单源报告契约（[paper_b_reporting.py](../../src/crowd_control_agent/evaluation/paper_b_reporting.py)） | **已实现并受 SHA-256 冻结保护** | 含 `fzm`/`itw`/`lkf`/`bund` 场景适配、`PhysRes-Active`、`B1—B7` 与单源契约投影测试 |
| 论文 A 早期单机局部初始化原型 | **早期原型（待按 v2.0 重构）** | 早期外滩单相机脚本仅作历史参考；不代表 v2.0 隐状态推断已实现 |
| 论文 A 新连续动态历史、结构化几何含噪观测算子、人群隐状态推断与公开实测集掩码适配器 | **规划待开发** | 待夫子庙先导门禁启动后在 `observations/`、`methods/initialization/`、`evaluation/` 实现；具体类签名留空待核定 |
| 论文 C 五类管控原语 DSL、预案调优、多点管控布局生成、转移账本归因与无回流终案核定流 | **规划待开发** | 待先导门禁启动后在 `methods/controls/`、`analysis/`、`methods/policies/` 与 `orchestration/` 实现；具体接口留空待核定 |
| 论文 D 多截点在线同化与滚动重规划接口 | **远期储备预留** | 待论文 A 与论文 C 主体完成后评估扩展 |
