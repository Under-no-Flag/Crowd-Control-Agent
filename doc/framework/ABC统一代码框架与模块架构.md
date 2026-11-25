# A/B/C 统一代码框架与客流推演模块架构

首次创建 2026-11-12 ｜ 更新 2026-11-25 ｜ 版本 1.4

本文依据[两篇论文划分与独立验证方案](../plans/2026-11-11_两篇论文划分与独立验证方案.md)、[论文A数学方案](论文A初始化与聚合预测数学方案.md)、[论文B数学方案](论文B核心问题与数学方案.md)、[仿真域与业务区域定义](../specs/2026-11-12_仿真域与业务区域定义.md)及[候选C专家判断与主动诊断研究点](论文C专家判断与主动诊断Agent框架方案.md)，定义共用代码底座的职责划分、模块替换接口、数据契约与信息隔离边界。论文 A/B 分工已确认，论文 C 为共用底座上的任务导向建模与主动诊断框架候选；本文表示统一架构设计规范，未完成验证的模块不得直接标为已实现（高清矢量架构图见[ABC统一代码框架与模块架构图](../assets/2026-11-16_ABC统一代码框架与模块架构图.png)）。

---

统一包已接通论文 B 的锦渡会馆与外滩滨水游客实验。两个预设共用观测截点、配对的 MassMotion 原生分支、决策封存与留出评分。外滩适配器从原生回放区分自愿观景、实际到队和穿过通道。论文 A 可替换状态初始化，论文 C 可根据已完成的设计分支决定下一轮查询或停止。下文架构图覆盖三篇论文的目标范围，当前可运行范围见第 5 节。[统一包](../../src/crowd_control_agent/) · [会馆预设](../../config/experiments/presets/paper_b_quays.json) · [外滩预设](../../config/experiments/presets/paper_b_bund_visits.json)

## 1. 总体架构：共享客流仿真内核、三处方法替换点与隔离真值评价

系统采用**一套共享客流仿真执行内核、三处可配置替换的方法接口（A 初始化、B 措施判别、C 任务编排与主动诊断）、一条严格单向隔离的参考真值评价通道**。三项研究复用同一套外滩三维可行走全域（`bund_full_walkable`）、`A—Q` 17 个业务统计分区、多相机观测网关与 MassMotion 运行调度器，既避免重复维护多套流程，又不构成“必须先完成前一篇算法才能运行后一篇实验”的串行依赖。

![A/B/C统一代码框架与模块架构图](../assets/2026-11-16_ABC统一代码框架与模块架构图.png)

```mermaid
flowchart TB
    subgraph ENTRY["1. 任务协议与配置入口"]
        TASK["业务请求与实验协议 TaskSpec<br/>目标分区(A—Q)、预测时长、截点(t0, t_issue)、安全红线、仿真预算"]
        CFG["分层配置解析 EffectiveConfig<br/>默认 < 实验预设 < 配置文件 < 命令行开关"]
        LIB["场景目录与模块注册表 SceneSpec / ModuleSpec<br/>全域可行走面、2—10号通道、23台相机映射、模块适用条件"]
    end

    subgraph ORCH["2. 任务编排与配置门控层（论文 C 替换点）"]
        POLICY["可替换编排与诊断策略 Policy<br/>A/B预设：固定执行流程<br/>C对比：固定脚本 / 专家规则 / 数值选择器 / 任务导向Agent"]
        GATE["动作与配置硬校验器 GateValidator<br/>因果截点、模块兼容性、单位量纲、仿真预算与停止条件"]
    end

    subgraph DATA["3. 局部视频观测网关与参考真值硬隔离"]
        SOURCE["合成参考世界 / 现场多源监控"]
        OBS["因果观测网关 ObservationGateway<br/>可见区人数/密度/短轨迹/过线流量、视野盲区掩码、接收时延"]
        TRUTH["评价专用真值库 IsolatedTruth<br/>盲区真实人数、真实驻留/目标、未来真实来流、独立参考措施分支"]
    end

    subgraph CORE["4. 共享客流仿真与推演内核"]
        INIT["行人状态与行为初始化（论文 A 替换点）<br/>简单守恒S0 / 单帧密度布人 / 同化基线 / 论文A七元群体特征z0与五步微观生成"]
        ENV["上下游边界预测与误差带 Boundaries<br/>上游部分可观测/可预测来流 d、下游部分可观测/可预测通行能力 b、动力学参数 θ_dyn"]
        CTRL["现场刚性管控措施机制 Controls<br/>通道限流放行率 c、起止时长 T、通道开关与单向物理组织"]
        RUN["情景装配与同批客流平行对照调度 SimulationRunner<br/>多相机观测一致性筛选、固定随机源 ξ 对照 (u0, u)、MassMotion原生注入核验"]
        METRIC["业务指标提取与人数守恒核查 Metrics & Conservation<br/>A—Q逐区与合计人数、瓶颈密度、限流排队积压 Q 与分流人数 V 守恒"]
        EFFECT["管控效果评估与方案生成（论文 B 替换点）<br/>阈值规则 / 纯黑盒代理 / 均匀稳健 / 论文B守恒底数+在线残差引导算力分配与四档生成"]
    end

    FEEDBACK["策略可见诊断反馈 DiagnosticBundle<br/>多视角历史拟合残差、人数守恒核查、清空过快/回溢敏感性、预算余量"]
    OUT["面向现场指挥的交付产物 Output<br/>A：区域/瓶颈负荷包络、超限预警与有效提前量、驻留/回溢致险归因<br/>B/C：点位+限流强度—时长范围+排队余量+启用前现场核验阈值"]
    EVAL["独立离线评价器 OfflineEvaluator<br/>A：综合负荷误差、Cost–Loss预警价值、有效提前量命中率与致险归因率<br/>B/C：推荐覆盖率、有害建议率、净运行代价与假设判别率"]
    STORE["可追溯运行档案 ProvenanceStore<br/>生效配置哈希、模块版本、信息截点、随机种子、轮次轨迹、原生产物"]

    TASK --> POLICY
    TASK -->|不可覆盖的协议红线| GATE
    CFG --> GATE
    LIB -->|模块能力与空间映射| POLICY
    LIB --> GATE
    POLICY --> GATE
    GATE -->|合法历史查询| OBS
    GATE -->|核验通过的执行计划| RUN
    SOURCE -->|仅发布因果可见观测| OBS
    SOURCE -->|单向隔离| TRUTH
    OBS -->|因果信息集 I0| INIT
    OBS -->|历史通量与边界约束| ENV
    OBS --> FEEDBACK
    INIT -->|场内初态 X0 与门外排队 Q0| RUN
    ENV -->|上游来流 d 与疏散能力 b| RUN
    CTRL -->|现状 u0 与候选措施 u| RUN
    RUN --> METRIC
    METRIC -->|固定 u0 预测输出| OUT
    METRIC -->|平行对照轨迹与队列账目| EFFECT
    EFFECT --> OUT
    METRIC -.->|历史续跑残差与守恒诊断| FEEDBACK
    EFFECT -.->|措施结论分歧与临界情景| FEEDBACK
    GATE -.->|拒绝原因与剩余算力| FEEDBACK
    FEEDBACK -.->|C选择补查监控/追加试验/修订配置| POLICY
    OUT --> EVAL
    TRUTH --> EVAL
    GATE -.->|生效配置与动作日志| STORE
    RUN -.->|运行标识与引擎产物| STORE
    OUT --> STORE
    EVAL -->|留出评分| STORE

    classDef researchA fill:#E8F1F8,stroke:#1D5687,color:#162436;
    classDef researchB fill:#E7F4EC,stroke:#286B45,color:#162436;
    classDef researchC fill:#FAF2E1,stroke:#8A5A10,color:#162436;
    classDef kernel fill:#E5F3F7,stroke:#126782,color:#162436;
    classDef evaluation fill:#ECEFF3,stroke:#3E4C59,color:#162436;
    class INIT researchA;
    class EFFECT researchB;
    class POLICY,FEEDBACK researchC;
    class ENV,CTRL,RUN,METRIC kernel;
    class TRUTH,EVAL,STORE evaluation;
```

实线表示前向数据流与执行调用，虚线表示受控诊断反馈或运行档案登记。配色严格遵循项目学术图规范（无红紫配色）：**深海蓝**标识论文 A 的初始化替换点，**森林松绿**标识论文 B 的管控评估与方案生成替换点，**暖赭棕**标识论文 C 的任务配置选择与主动诊断闭环，**湖泊青**标识三者共用的客流仿真与守恒计算内核，**青石板灰**标识单向隔离的真值评价与可追溯存档。

---

## 2. 三篇研究在同一代码框架中的解耦分工与实验预设

| 实验预设 | 编排与诊断层（C位点） | 行人初始化层（A位点） | 管控评估与交付层（B位点） | 核心自变量与归因目标 |
| :--- | :--- | :--- | :--- | :--- |
| `paper_a` | 固定单轮执行流程 | 切换：随机布人 / 单帧密度布人 / 简单守恒 `S0` / 同化基线 / **论文 A 七元群体特征 $z_0$ 初始化** | 固定现行措施 $u_0$，输出 `A—Q` 负荷包络、超限风险概率、有效预警提前量（$\ge \tau_{\rm act}$）及驻留/回溢致险归因 | 相同监控信息 $\mathcal{I}_0$ 与预算 $B_A$ 下，盲区守恒与驻留/排队行为约束对连续负荷预测、Cost–Loss 预警决策价值及管控指向归因的净增益 |
| `paper_b` | 固定相容筛选与评估流程 | 固定可独立运行的简单人数守恒初态 `S0`（另设简单基线做稳健性核查） | 固定候选措施集 $\mathcal{U}$，切换：阈值规则 / 单一预测 / 纯黑盒代理 / 均匀算力 / 固定池 OCBA / **论文 B 守恒队列底数+在线残差引导算力分配与四档交付** | 相同输入 $(\mathcal{I}_0, \text{S0})$ 与仿真次数 $B_{\rm sim}$ 下，同批客流平行对照、残差引导选点与真实仿真终审对压低有害建议、保持推荐覆盖的贡献 |
| `paper_c` | 切换：固定配置 / 专家规则 / 数值目标导向查询 / 通用工具 Agent / **论文 C 任务导向配置与主动诊断 Agent** | 从向所有策略同等开放的模块库中选择（如按任务在 `S0` 与群体行为表示间切换） | 按任务目标调用预测或措施平行对照评估，并根据残差/分歧追加诊断试验 | 共享模块库、可用监控机会与总预算下，任务导向模型配置（C1）、主动补查监控/试验（C4）与失败诊断修订（C2/C5）的任务级收益 |
| `joint_ab` | 按交叉验证协议固定 | 对比 `S0` vs. 论文 A 群体行为初态 | 对比标准评估基线 vs. 论文 B 判别算法 | 检验更精细的初态集合进一步收窄措施分歧、提升推荐覆盖率的联合系统收益（结果独立于 A/B 主实验存储） |

预设仅指定默认模块组合，不在底层源码中书写 `if paper == "A"` 之类的硬编码分支。论文 C 的所有对照策略均享有完全相同版本的底层模块库、可查询相机目录与总计算预算，防止把底层算法升级或额外数据红利误归因于 Agent。

---

## 3. 核心数据契约与物理口径

| 数据契约 | 承载的业务物理内容与硬约束边界 |
| :--- | :--- |
| `TaskSpec` / `ExperimentProtocol` | 仿真域（`bund_full_walkable`）、目标报告分区（外滩观景平台 `A—Q` 共 17 区合计与逐区）、初态截点 $t_0$、发布时刻 $t_{\rm issue}$、预测窗口 $K\Delta t$、局部排队/密度安全红线 $Q_{j,\max}$、总仿真预算（$B_A$ 或 $B_{\rm sim}$）及停止条件；编排策略无权篡改安全红线或评价损失权重 |
| `SceneSpec` | 全域可行走计算面（7 个 Floor、21 个 Stair、2 个 Ramp，含补齐双向通行的 2—10 号通道）、`A—Q` 红线多边形映射、23 台相机（9 台通道近景 + 14 台区域相机）视锥覆盖掩码；相机 ROI 与工程 Floor 不自动等同于业务分区 |
| `ObservationBundle` ($\mathcal{I}_0$) | 满足 $\text{observed\_at} \le t_0$ 且 $\text{available\_at} \le t_{\rm issue}$ 的可见区去重人数、投影密度、短轨迹速度及断面有向过线流量；视野盲区显式标记为未知，严禁静默填零 |
| `ModuleSpec` / `EffectiveConfig` | 模块唯一标识、代码版本、输入信息要求、输出状态粒度、物理单位与验证状态；保存四级合并后的完整生效配置快照及哈希值 |
| `ExtendedInitialState` ($\widetilde{X}_0, z_0$) | 场内个体行人状态 $X_0 = \{(p_i,\sigma_i,v_i,m_i,g_i,\tau_i,\beta_i)\}$ 与场外入口等待队列 $Q_0$，以及对应的七元群体状态摘要 $z_0 = \{n_r,\varphi_r,\pi_r^{\rm dir},\pi_r^{\rm goal},\alpha_r^{\rm dwell},\nu_r^{\rm rem},q_e\}$；保证场内外队列无重不漏 |
| `ScenarioSet` ($\mathcal{S}(\mathcal{I}_0)$) | 经**多相机观测一致性筛选**（同时匹配各有效相机的历史人数、行走流向与过线流量）得到的相容客流情景 $s = (\widetilde{X}_0, d, b, \theta_{\rm dyn})$，刻画不可唯一辨识的行人内部状态 $\widetilde{X}_0$（盲区存量、剩余驻留、目的地/流向意图、既有排队）与上下游监控部分可观测/可预测的边界误差带 $(d, b)$ |
| `ControlSpec` / `PairedRunPlan` | 现行基准措施 $u_0$ 与候选刚性措施 $u$ 的受控通道点位、物理放行率上限 $c$、持续时长 $T$ 及通道开闭/单向组织规则；显式绑定共同前态 $s$ 与对齐随机种子序列 $\xi^{(1:M)}$，执行**同批客流平行对照推演** |
| `DiagnosticBundle` / `ActionProposal` | 对编排策略公开的合法诊断信息：多相机历史续跑残差（如人数相符但清空过快）、场内外与分流人数守恒核查、措施结论跨零分歧及临界客流工况；结构化动作限于选配模块、查询允许的历史/相机窗口、追加对照仿真、回退修订配置与终止交付 |
| `ForecastResult` / `ControlPlanResult` | 论文 A 输出 `A—Q` 逐区及总人数包络、超限风险概率（或区间）、有效预警提前量（对比布岗响应时延 $\tau_{\rm act}$ 与驻留自然消散下界 $\tau_{\rm clear}$）及致险主导机理归因（驻留积压型 vs. 通道回溢型）；论文 B/C 明确交付**管控点位、措施类型、可行限流强度—持续时长范围、上下游最坏排队/密度余量及启用前现场核验阈值**（分直接执行、多方案优选、带核验阈值预备方案、跨区联动告警四档），禁止由语言模型口头编造数值 |
| `EvaluationResult` | 由隔离评价器读取留出参考真值后独立计算：A 侧核算归一化综合损失 $\mathcal{L}_A$、条件净增益 $\Delta\mathcal{R}$、Cost–Loss 相对预警价值 $V(\kappa_{\rm CL})$、有效提前量命中率与致险归因准确率；B/C 侧核算有效推荐覆盖率 $\text{Coverage}$、推荐中有害建议率 $\text{HarmRate}_{\rm rec}$、全域平均净代价变化 $\overline{\Delta J^{\rm ref}}_{\rm all}$ 及竞争机制判别准确率 |

---

## 4. 必须在工程实现中硬编码执行的六条隔离与守恒准则

1. **可见观测与参考真值物理隔离：** 即使在阶段 1 直接读取合成参考世界的行人三维坐标，数据也必须先经 `ObservationGateway` 施加相机视锥掩码、遮挡裁剪与时间截点过滤后才生成 $\mathcal{I}_0$。盲区真实滞留人数、游客真实剩余驻留时长、未来真实到达客流及参考世界下的措施真实演化轨迹仅允许 `OfflineEvaluator` 读取。
2. **双时钟因果门控：** 所有历史查询强制核验 `observed_at <= t_0` 且 `available_at <= t_issue`。若在线或滚动推演中获取了晚于原截点的新监控画面，系统必须新建带新 `task_id` 的滚动推演任务并记录任务演化链，严禁回填或篡改已发布截点的预测结果。
3. **限流排队积压与分流人数严格守恒：** 在 MassMotion 仿真装配与结果核查中，被入口限流拦下的上游到达游客必须完整计入门外等待队列 $Q_{k+1}^u$ 或邻接通道改道分流人数 $V_k^u$，并在运行总代价中计入推演期末未消散排队代价，严禁在限流入口静默删人，或把不同措施下的实际进场人数强行锁死为同一固定曲线。
4. **措施原生生效核验：** 写入工程配置或脚本返回码为 `0` 不代表管控措施已在三维路网中生效。运行调度器须核对受控连接（如 2—10 号上下平台通道）的实际开闭状态、放行率上限、初始人数及驻留计时是否与 `ControlSpec` 和 $\widetilde{X}_0$ 一致；未生效或出现几何冲突时显式报错并记入诊断反馈。
5. **诊断反馈与留出评分严格分离：** 在论文 C 的迭代闭环中，Agent 只能依据历史窗口拟合残差、人数守恒账目与仿真内部敏感性来调整模型配置或补查允许的历史监控；测试集未来误差与措施真实得失绝不回流至当前任务决策环。仅靠反复运行同一仿真器只能揭示敏感性，缺乏外部可区分监控证据时必须保留多解释分支。
6. **有限仿真次数下的诚实边界表达：** 在未建立经实测校准的概率先验时，相容初态与措施效果输出统一表述为“已探索相容情景范围、安全余量与启用核验条件”，不将采样情景占比包装为置信度，也不把有限预算内未搜到反例夸大为全状态空间绝对安全保证。

---

## 5. 代码目录结构与演进映射

| 接口或环节 | 本次可执行的内容 | 后续研究接入处 |
|---|---|---|
| 契约、配置与存档 | `TaskSpec` 和 `SceneSpec` 声明观测时钟、场景、管控点、来流和预算。注册表选择初始化、判别、编排和场景适配器。运行登记生效配置、源码及原生模型摘要、软件版本指纹、种子与实际启动次数 | 新场景实现 `SceneAdapter` 的描述与 `SimulationRunner` 的执行和复查 |
| A 初始化 | `Initializer.initialize(task, observations)` 接收过空间掩码与双时钟筛选的观测。基础实现保留最后可见计数及未知单元。替代方法返回的截点人数范围会在原生回放中核验 | 在 `methods/initialization` 注册初始化器。七元群体状态、逐人注入与 A 的预测评价仍待接入 |
| B 措施判别 | `Assessment.assess(task, results)` 接收配对设计结果。商街比较出口服务和积压。外滩逐项比较入口受阻人秒、访问完成人数和局部网格连续超线时间。评分器独立回读门状态和通道穿越。建议封存后开放留出评分 | 相容池搜索、微观残差预算分配等历史方法按各自协议逐项迁入 |
| C 编排 | `Policy.plan(task, initial, feedback)` 能分轮申请同一工况及种子的成组措施。反馈含设计阶段的通行、积压和剩余分支预算。可以提前停止，未完成设计时回退常规措施 | 在 `methods/policies` 注册策略。主动补查相机、滚动新任务及 C 的诊断效果评价仍待接入 |

新实验从 `crowd-control plan` 检查预设，`run` 执行设计并封存建议，`evaluate` 单独读取已登记摘要的留出输入。研究者增加论文 B 实验时可复用已有场景和方法，只增加协议及预设。需要新机制时，在相应模块实现并注册。历史脚本的复跑路径继续保留。[包入口](../../src/crowd_control_agent/cli.py) · [模块注册表](../../src/crowd_control_agent/config/registry.py) · [跨 A/B/C 接口回归测试](../../tests/test_unified_experiment.py)

外滩预设还提供 `diagnose` 和 `bank`。前者核验延长观景对受阻计量的影响、入口开闭下的寻路差异与边界高来流。后者复核设计和留出分支的原生回执、共同历史与已封存建议，将局部公开计数和含未来结果的评分清单分别登记。[外滩实验记录](../record/2026-11-25_外滩游客驻留原生排队与L3情景库修订.md)

配置覆盖优先级固定为：**框架默认值 < 实验预设（`paper_a` / `paper_b` / `paper_c` / `joint_ab`） < 用户配置文件 < 命令行显式开关 < 协议不可覆盖红线（最高约束）**。每次运行自动生成层级标识 `experiment_id / task_id / iteration_id / scenario_id / control_id / replicate_id`，将合并后的完整生效配置、代码与模型版本、随机种子及原生产物写入独立目录：

```text
src/crowd_control_agent/
  contracts/                 # TaskSpec, SceneSpec, ObservationBundle, ExtendedInitialState, ControlSpec 等契约与量纲校验
  config/                    # 四级配置合并、模块注册表 ModuleSpec 与协议红线校验器 GateValidator
  orchestration/             # 编排循环、双时钟门控、仿真预算计数器与迭代轨迹记录（论文 C 框架底座）
  observations/              # 合成参考世界 / 视频感知入口、23台相机视锥掩码、去重与断面过线统计
  methods/
    initialization/          # 论文 A 替换点：随机布人、单帧密度布人、简单守恒 S0、同化基线、七元群体特征 z0 推断与五步微观提升
    boundaries/              # 因果边界预测器 B_hat_0、上游来流人数 d 与前方剩余容量/疏散通行能力 b 情景生成
    controls/                # 刚性通道门控限流、波次放行、通道开闭与单向物理组织机制映射
    assessment/              # 论文 B 替换点：守恒队列底数+随机克里金残差引导、OCBA临界红线投算、真实仿真终审与四档方案生成
    policies/                # 论文 C 替换点：固定流程、专家规则、数值目标导向查询、通用工具 Agent、任务导向配置与主动诊断 Agent
  simulation/                # 联合相容情景装配、同批客流平行对照调度（共享随机源 ξ）、MassMotion SDK 注入与生效核验
  analysis/                  # A—Q 17区逐区与合计统计、局部瓶颈密度、限流排队积压与分流人数守恒核查、历史残差诊断
  evaluation/                # 单向隔离的离线评价器（读取 IsolatedTruth 计算 A 预测误差分解与 B/C 决策覆盖/有害率）
  provenance/                # 运行配置快照、哈希、种子、算力消耗与报告数字—证据双向追溯索引
config/                      # 外滩全域与 A—Q 分区映射、相机目录、实验预设与独立冻结参数集
scripts/                     # 命令行薄入口与历史原型脚本兼容封装
artifacts/                   # 按 experiment_id / task_id / run_id 物理隔离保存仿真产物与评估报表
```

现有原型脚本与目标模块的演进对应关系：`scripts/estimate_platform_state.py`、`build_platform_hybrid_state.py` 与 `sample_platform_hybrid.py` 对应 `observations/` 与 `methods/initialization/` 的早期局部原型；`scripts/inject_platform_state_sdk.py` 对应 `simulation/` 中的 MassMotion SDK 注入适配器；现有评估脚本需按“是否读取隐藏真值”拆分为 `analysis/`（对策略公开的守恒与残差诊断）与 `evaluation/`（严格离线隔离评分）。上述映射用于指导渐进式重构，每接入一项预设或模块均须通过对应协议核验后方可标记为可用。
