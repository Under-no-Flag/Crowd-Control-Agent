# 论文B：局部视频观测下的人群管控措施效果评估与方案生成数学方案

首次创建：2026-11-13 ｜ 更新：2026-12-06 ｜ 版本：2.2

本文定义论文 B 的核心研究问题、理论机制、决策判别模型、完备工况体系、多位点候选创新技术路线图（见[第 4.3 节](#43-总体技术路线图与多位点候选创新模块设计)）与实验验证设计。论文 B 聚焦**局部视频观测、行人内部状态（盲区存量、剩余驻留时长、目的地与流向意图、通道既有排队）不可唯一辨识且上下游边界（上游预测到达客流与下游预测疏散通行能力）存在预测误差带的条件下，对刚性人群管控措施的可靠评估与可执行方案生成**，目标是在有限的微观行人仿真预算内，区分在同情景对照中可抵消的无关背景状态与触发上下游容量红线反转的关键状态，在守住三类功能空间安全底线与抑制过度干预的同时提升安全有效干预率与通行改善收益。

本文与[两篇论文划分与独立验证方案](../plans/2026-11-11_两篇论文划分与独立验证方案.md)、[论文A数学方案](论文A人群隐状态推断与拥挤演化预测数学方案.md)、[ABC统一代码框架与模块架构](ABC统一代码框架与模块架构.md)、[论文B开放场景构建与实验准入验收规范](../specs/2026-12-04_论文B开放场景构建与实验准入验收规范.md)以及中文论文草稿（[第3章](../../Writing/PaperB/Chinese/04_问题定义与系统建模.md)、[第5章](../../Writing/PaperB/Chinese/06_实验设计与结果分析.md)、[附录1](../../Writing/PaperB/Chinese/附录1_实验场景说明.md)）配套：论文 B 主实验固定可独立运行的简单守恒初始化 `S0`，不以论文 A 的复杂初始化方法为前置依赖；两者共用底层仿真工程与观测接口，独立开展实验验证。

---

## 1. 研究问题、文献定位与核心思想

### 1.1 现实挑战：相同历史监控下的管控效果分歧与客流风险转移

在相机局部覆盖的开放高密公共步行空间（如陡坡商业窄巷、斜坡环状街区、跨河双古桥历史街区、多层滨水观景路网与窄桥环线景区）中，即便上下游区域设有监控相机、短期上游到达客流与下游疏散通行能力均部分可观测和可预测，评估与推荐刚性人群管控措施（入口波次或恒定限流、通道单向通行组织、支巷与通道关闭、多通道交替开关以及外围临时步行借道扩容）仍面临两重现实挑战：

1. **历史监控表现相近，不代表行人内部状态与管控后演化一致：** 摄像头存在视野盲区，且单靠局部视频无法唯一辨识行人的内部状态。不同的盲区滞留人数、游客剩余驻留时长、目的地与流向意图及通道既有排队状态，叠加短期上游到达客流与下游疏散通行能力的预测误差带，可能同样符合刚过去的监控画面，但在施加刚性管控后却产生截然不同的拥挤与排队结果。
2. **人群管控本质上是拥挤客流在空间与时间上的守恒转移：** 入口限流、单向通行组织或通道封闭并不会让行人凭空消失，而是将受阻客流守恒地留置于上游受控蓄客缓冲区，或促使其沿可达路网绕行至邻接通道。核心保护区密度下降往往伴随上游缓冲排队积压或邻接绕行通道次生负荷上升；措施能否安全执行，取决于 A 类高危核心保护区、B 类受控蓄客缓冲区与 C 类绕行接驳区三类功能空间容量、措施放行强度与持续时长以及真实隐藏内部状态之间的耦合平衡。

### 1.2 核心科学问题与三类判别层次

围绕上述挑战，论文 B 研究以下核心问题：

> **核心问题：** 在局部视频观测、行人内部状态（盲区存量、剩余驻留时长、目的地与流向意图、通道排队状态）不可唯一辨识且上下游边界存在预测误差带的条件下，如何区分可抵消的背景内部状态与触发上下游容量反转的关键状态，在有限微观行人仿真预算下对刚性管控措施作出可靠评估并生成满足空间安全约束的可执行方案？

这一总问题拆解为三个递进子问题：

1. **行人内部状态的抵消与容量反转规律：** 当多种盲区人数、剩余驻留时长、目的地流向意图与通道排队状态都能匹配历史监控时，哪些内部状态在“采取新措施 vs. 维持现状”的同批客流平行对照推演中相互抵消，使措施净效应保持稳定？哪些关键状态一旦使 A 类高危瓶颈或 B 类蓄客保护线触碰物理容量上限，就会导致措施从安全达标反转为越限违规，或使多项安全措施之间的综合代价排序发生对调？
2. **有限仿真预算下的高危边界反例搜索与算力分配：** 三维微观行人仿真单次运行耗时高，在固定总仿真次数预算 $B_{\rm sim}$ 内，如何结合仿真前人数守恒预筛、含时滞队列物理底数、在线小样本随机克里金残差学习、越限反例提前终止、未测高危空白主动补点、临界红线附近受约束 OCBA 重复分配及前排临界情景独立随机复核，高效检出使措施失效的高危反例并准确认证维持现状安全？
3. **可执行管控方案、安全余量与现场核验条件生成：** 当决策起点可用观测不足以唯一确定行人内部状态与全域最优措施时，如何结合三类功能空间持续性硬约束、物理生效性审计、安全救回豁免与动作专属启用门槛，按结论确定性分层输出具体可执行方案（管控点位、措施类型与通行方向、限流强度与持续时长范围、上下游最坏排队与密度安全余量、启用前现场核验物理阈值或超载告警及域外跨区截流提示）？

为此，本文严格区分三个递进的措施判别层次（数学定义见第 2.4 与 4.1 节）：

| 判别层级 | 物理与业务含义 | 决策角色 |
| --- | --- | --- |
| **空间安全性与物理生效性** | 在各监控相容客流情景下是否守住 A/B 类持续性物理红线，且措施在轨迹上真实物理生效 | 硬底线筛选（不可用平均等待减少抵消局部持续高密、低速锁死或保护线外排队回溢） |
| **安全救回与相对现状净收益** | 要么消除维持现状的硬空间越限（安全救回），要么在现状安全时净节省等效人秒超过动作专属启用门槛 $\delta_{\rm act}(u)$ | 干预有效性判别（兼顾救险合法绕行豁免与现状安全时抑制过度干预） |
| **候选方案稳健优选与分层输出** | 多项全域安全有效措施并存时按最坏后悔最小准则优选；无全域解时区分现状安全认证、条件核验预备推荐与超载告警 | 方案排序优选与现场可执行交付 |

### 1.3 相关文献脉络与增量定位

| 文献来源 | 核心发现与方法特征 | 本文的衔接与推进 |
| --- | --- | --- |
| [Yoo 等, 2022](https://doi.org/10.1080/15472450.2020.1853539)（[本地全文](../literature/markdown/2026-11-13_E15_afc-gate-metering-dwell-time.md)） | 闸机限流仿真表明严格限流改善核心区服务但加剧上游排队积压 | 推进到**行人内部状态不可辨识与上游预测误差带下，耦合上下游容量的限流放行强度—持续时长可行包络界定** |
| [Yang 等, 2025](https://doi.org/10.1016/j.physa.2025.130662)（[本地全文](../literature/markdown/2026-11-13_E16_adaptive-bidirectional-crowd-control.md)） | 结合 MassMotion、系统辨识与模型预测控制调节双向客流波动 | 区别于假定全场状态与流向已知的在线反馈控制，聚焦**多相机盲区、内部状态不可辨识条件下的刚性管控对照判别** |
| [Botelho 等, 2025](https://doi.org/10.1111/ele.70034)（[本地全文](../literature/markdown/2026-11-12_C11_ecosystem-intervention-ambiguity.md)）；[Alarid-Escudero 等, 2018](https://pmc.ncbi.nlm.nih.gov/articles/PMC6156799/)（[本地全文](../literature/markdown/2026-11-13_C15_calibration-nonidentifiability.md)） | 历史拟合程度相近的不同潜状态与参数在施加干预后可能给出分化结论 | 将等拟合多解引入三维微观人群仿真，区分**绝对人数预测不准**与**管控措施好坏能否可靠判别** |
| [Petrik 等, 2016](https://arxiv.org/abs/1607.03842)（[本地全文](../literature/markdown/2026-11-13_C16_robust-baseline-regret.md)）；[Sawarni 等, 2026](https://proceedings.mlr.press/v300/sawarni26a.html)（[本地全文](../literature/markdown/2026-11-13_C17_policy-learning-with-abstention.md)） | 研究不确定环境下相对基准的稳健策略改进及证据不足时的选择性弃权 | 结合同情景相对配对、维持现状安全主动认证与局部核验阈值 $\Omega_u$ 提取，构建适配高耗时微观仿真的分层交付体系 |
| [Gödel 等, 2022](https://doi.org/10.1016/j.ssci.2021.105586)（[本地全文](../literature/markdown/2026-11-10_A24_bayesian-crowd-calibration.md)）；[Peherstorfer 等, 2018](https://doi.org/10.1137/16M1082469) | 离线代理可替代慢速仿真扫描参数，多保真方法协同粗精模型推断 | 规避离线神经代理预采样昂贵、路网结构变更分布外失真及拐点无误差界的问题，以**人数守恒队列底数叠加在线小样本微观残差**引导选点 |
| [Klein 等, 2024](https://arxiv.org/abs/2409.02086)（[本地全文](../literature/markdown/2026-11-10_C08_common-random-numbers.md)）；[Ankenman 等, 2010](https://doi.org/10.1287/opre.1090.0754)；[Lee 等, 2012](https://doi.org/10.1109/TAC.2012.2195931) | 公共随机数削减配对噪声，随机克里金分离外推与单点方差，受约束 OCBA 向边界倾斜分配重复次数 | 融合三者构建**守恒预筛 + 反例提前终止 + 主动高危补点 + 红线边缘 OCBA + 前排临界独立微观复核**闭环 |

---

## 2. 系统建模：监控相容客流情景与措施对比动力学

### 2.1 符号与量纲约定

空间划分遵循三类互斥功能空间风险分区规范（具体边界见[开放场景构建与实验准入验收规范](../specs/2026-12-04_论文B开放场景构建与实验准入验收规范.md)与[外滩仿真域定义](../specs/2026-11-12_仿真域与业务区域定义.md)），物理量默认采用国际单位制（位置 $\text{m}$、时间 $\text{s}$、人数为人、密度 $\text{人/m}^2$、等待与拥挤暴露 $\text{人}\cdot\text{s}$；教学算例采用 $\text{min}$ 时速率同步换算）。核心符号如下：

| 类别 | 符号 | 物理含义 |
| --- | --- | --- |
| **空间分区与监控** | $\mathcal{R}=\mathcal{R}_A\cup\mathcal{R}_B\cup\mathcal{R}_C,\ \mathcal{E},\ t_0, t_{\rm issue}, \Delta t, \mathcal{I}_0$ | A/B/C 三类互斥功能空间分区与有向通道集合；决策起点 $t_0$ 与发布时刻 $t_{\rm issue}\ge t_0$（标准工况取 $t_{\rm issue}=t_0$）；步长 $\Delta t$；满足 $t^{\rm obs}\le t^{\rm avail}\le t_{\rm issue}$ 的非预见信息集 $\mathcal{I}_0$ |
| **客流情景与协方差** | $\widetilde{X}_{-L:0}, \widetilde{X}_0=(x_{{\rm vis},0}, z_{{\rm lat},0}), d, b, \theta_{\rm dyn}, \Sigma_{\rm tot}, \eta_{\rm sh}, \lambda^*, s$ | 历史状态序列与起点初态（拆分为可见锚定分量 $x_{{\rm vis},0}$ 与不可辨识潜变量 $z_{{\rm lat},0}$）；上游预测到达 $d$ 与下游疏散能力 $b$（含误差带）；动力学参数 $\theta_{\rm dyn}$；总误差协方差 $\Sigma_{\rm tot}$ 与保迹对角收缩系数 $\eta_{\rm sh}$；最小一致性松弛因子 $\lambda^*$；观测相容客流情景 $s=(\widetilde{X}_0,d,b,\theta_{\rm dyn})\in\mathcal{S}(\mathcal{I}_0)$ |
| **措施、编制与生效** | $u_0, u\in\mathcal{U}, u_k^{\rm act}, n_{\rm staff}(u), N_{\rm staff}^{\max}, e_{\rm eff}(u;s), \xi$ | 维持现状基准 $u_0$；候选刚性措施 $u$ 及其第 $k$ 步控制动作 $u_k^{\rm act}$；执勤岗位数 $n_{\rm staff}(u)$ 与总编制上限 $N_{\rm staff}^{\max}$；物理生效性指标 $e_{\rm eff}(u;s)\in\{0,1\}$；微观随机种子流 $\xi$ |
| **代价、门槛与安全** | $\widetilde{J}, J(u;s), \Delta J(u;s), \delta_{\rm act}(u), \varepsilon_{\rm loss}, v_j, g_j(u;s)$ | 单轨迹四项等效人秒总代价 $\widetilde{J}$ 与期望代价 $J(u;s)$；相对现状代价差 $\Delta J(u;s)$；随警力档位递增的动作专属最小启用门槛 $\delta_{\rm act}(u)$ 与非救回纯服务容忍裕度 $\varepsilon_{\rm loss}$；经持续时长/滑动窗过滤的有效安全超限量 $v_j$ 与多随机最坏风险约束 $g_j(u;s)\le 0$ |
| **可行集与工况决策** | $\mathcal{U}_{\rm feas}(s), \mathcal{U}_{\rm elig}(s), \mathcal{U}_{\rm univ}^{\rm int}, \Omega_u, \tau_{\rm cond}, z_{\rm alert}$ | 单情景安全可行集 $\mathcal{U}_{\rm feas}(s)$ 与有效可采用集 $\mathcal{U}_{\rm elig}(s)$；全域安全有效干预集 $\mathcal{U}_{\rm univ}^{\rm int}(\mathcal{I}_0)$；局部有效子集 $\Omega_u$ 与条件化最小覆盖门槛 $\tau_{\rm cond}$；超载告警标识 $z_{\rm alert}\in\{0,1\}$ |
| **算力分配与代理** | $B_{\rm sim}, \mathcal{S}_N, M_n, K_{\rm cert}, \psi(s), g_j^{\rm q}, \mu_{g_j}^{(N)}, \sigma_{g_j}^{(N)}$ | 在线仿真预算 $B_{\rm sim}$；已测情景集 $\mathcal{S}_N$ 与重复次数 $M_n$；前排高危独立复核情景数 $K_{\rm cert}$；连续潜特征向量 $\psi(s)$；人数守恒队列底数 $g_j^{\rm q}(u;s)$；随机克里金后验均值 $\mu_{g_j}^{(N)}$ 与总预测标准差 $\sigma_{g_j}^{(N)}$ |

### 2.2 多相机观测一致性筛选与连续相容状态池构造

设决策起点为 $t_0$，方案发布时刻为 $t_{\rm issue} \ge t_0$（同步即时发布工况取 $t_{\rm issue} = t_0$），历史窗口为 $[t_0 - L\Delta t, t_0]$。在非预见约束下，可用局部观测信息集定义为：

$$\mathcal{I}_0 = \big\{\omega : t^{\rm obs}(\omega) \le t^{\rm avail}(\omega) \le t_{\rm issue},\ t^{\rm obs}(\omega) \le t_0\big\} \cup \mathcal{P}_0 \cup \mathcal{K}_0,$$

其中 $t^{\rm obs}(\omega)$ 与 $t^{\rm avail}(\omega)$ 分别为单条多相机记录的发生时刻与送达可用时刻（含视觉处理与传输时延），迟报与缺测保持缺失而不予补零；$\mathcal{P}_0$ 为路网几何拓扑、A/B/C 三类功能空间边界与先验参数，$\mathcal{K}_0$ 为历史管控记录 $u_{-L:0}$ 与维持现状基准措施 $u_0$。记有效公开观测向量为 $y_{-L:0} \in \mathbb{R}^{m_{\rm obs}}$（$m_{\rm obs} \in \mathbb{Z}_{\ge 0}$ 为有效通道维数）。

结合仿真历史匹配中的未排除集合（NROY set）、控制论集员一致集（set-membership consistency set）与物理可行域约束，引入松弛参数 $\lambda \ge 1$，定义相容历史—参数集合：

$$
\mathcal{H}_\lambda(\mathcal{I}_0) = \Big\{ (\widetilde{X}_{-L:0}, \theta_{\rm dyn}) \in \mathcal{D}_{\rm phys} :\ \mathcal{L}_{\rm obs}\big(H(\widetilde{X}_{-L:0}; u_{-L:0}), y_{-L:0}\big) \le (\lambda \tau_\alpha)^2,\ C_{\rm hist}(\widetilde{X}_{-L:0}, \theta_{\rm dyn}; u_{-L:0}) \le 0 \Big\},
\tag{B1}
$$

其中 $\mathcal{D}_{\rm phys}$ 为满足物理先验范围、空间容量上限与跨步人数守恒的可行域；$H(\cdot; u_{-L:0})$ 为标定集上经标准化岭回归拟合得到的多变量仿射观测算子；$\tau_\alpha = \sqrt{\chi^2_{m_{\rm obs}, 1-\alpha}}$ 为自由度 $m_{\rm obs}$、置信水平 $1-\alpha$（基准 $95\%$）的名义马氏距离上限。联合观测不可信度 $\mathcal{L}_{\rm obs} = D^2$ 及最小一致性松弛因子 $\lambda^*(\mathcal{I}_0)$ 定义为：

$$
\mathcal{L}_{\rm obs}\big(H(\widetilde{X}_{-L:0}; u_{-L:0}), y_{-L:0}\big) = \big(H(\widetilde{X}_{-L:0}; u_{-L:0}) - y_{-L:0}\big)^\top \Sigma_{\rm tot}^{-1} \big(H(\widetilde{X}_{-L:0}; u_{-L:0}) - y_{-L:0}\big), \qquad
\Sigma_{\rm tot} = \Sigma_{\rm obs} + \Sigma_{\rm disc}^{\rm sh} + \Sigma_{\rm sim}, \qquad
\lambda^*(\mathcal{I}_0) = \max\!\left\{1,\ \frac{D_{\min}(\mathcal{I}_0)}{\tau_\alpha}\right\}.
\tag{B2}
$$

式 (B2) 中总误差协方差 $\Sigma_{\rm tot}$（按 $m_{\rm obs}$ 个有效观测通道提取对应子矩阵）由三部分构成：① 测量噪声协方差 $\Sigma_{\rm obs}$（含半计数分辨率正则项以保证正定）；② 经**保迹对角收缩**的模型结构偏差协方差 $\Sigma_{\rm disc}^{\rm sh} = (1 - \eta_{\rm sh})\Sigma_{\rm disc} + \eta_{\rm sh}\operatorname{diag}(\Sigma_{\rm disc})$（基准收缩系数 $\eta_{\rm sh} = 0.25$，在抑制有限标定样本下高维非对角估计病态的同时严格保持矩阵迹不变）；③ 微观仿真随机波动协方差 $\Sigma_{\rm sim}$。投入批量建池前，标定集上的观测算子须通过**可辨识性前置核验**（审计响应矩阵有效数值秩、零敏感潜变量维数、$\Sigma_{\rm disc}^{\rm sh}$ 占总协方差迹的比例以及留一法交叉检验覆盖率）。

由 $\lambda^*(\mathcal{I}_0)$ 形成三档相容接受判定（基准参数 $\lambda_{\max} = 1.5,\ \gamma = 1.1$）：当 $m_{\rm obs} \ge 1$ 且 $\lambda^* = 1$ 时取名义接受域 $\mathcal{H}_{\rm eff}(\mathcal{I}_0) = \mathcal{H}_1(\mathcal{I}_0)$（半径 $R = \tau_\alpha$）；当 $m_{\rm obs} \ge 1$ 且 $1 < \lambda^* \le \lambda_{\max}$ 时取适度放宽接受域 $\mathcal{H}_{\rm eff}(\mathcal{I}_0) = \mathcal{H}_{\gamma\lambda^*}(\mathcal{I}_0)$（半径 $R = \gamma\lambda^*\tau_\alpha$，同时严格保留全部物理边界）；当无有效观测通道（$m_{\rm obs} = 0$）或 $\lambda^* > \lambda_{\max}$ 时判定观测缺失或模型严重失配，令 $\mathcal{H}_{\rm eff}(\mathcal{I}_0) = \emptyset$（记为空池）并触发数据异常处理与人工核验（与超载告警 $z_{\rm alert}$ 严格区分）。

取 $\mathcal{H}_{\rm eff}(\mathcal{I}_0)$ 在 $t_0$ 时刻的末端初态 $\widetilde{X}_0$，并与决策时刻已发布短期客流预测区间同先验边界逐维取交集构成的有界误差带 $\mathcal{B}(\mathcal{I}_0, \widetilde{X}_{-L:0}, \theta_{\rm dyn})$ 联合（任一维交集退化为空集或单点即终止建池并计入审计记录），得到连续**观测相容客流情景集**（observation-consistent scenario set）：

$$
\mathcal{S}(\mathcal{I}_0) = \Big\{ s = (\widetilde{X}_0, d, b, \theta_{\rm dyn}) :\ (\widetilde{X}_{-L:0}, \theta_{\rm dyn}) \in \mathcal{H}_{\rm eff}(\mathcal{I}_0),\ (d, b) \in \mathcal{B}(\mathcal{I}_0, \widetilde{X}_{-L:0}, \theta_{\rm dyn}) \Big\}.
\tag{B3}
$$

**`S0` 连续相容状态池在线构造流程（对应 `urban_compatibility.py`）：**
1. 将标定仿射算子按当前历史的基准来流线性投影至潜特征坐标，在归一化 $[0, 1]$ 盒约束物理可行域内通过**信赖域反射线性最小二乘**求解最小马氏距离 $D_{\min}$ 及最小残差可行点 $x^*$，由式 (B2) 确定接受半径 $R$；
2. 先以**线性规划**分别求取各连续潜状态维度在物理可行域内的极小值与极大值，得到边界极值支撑候选点（如 5 维状态至多 10 点）；再以预登记随机种子开展**拉丁超立方采样（LHS）**（每批各维等分 $N_{\rm pool}$ 层随机配对，至多 4 批）；
3. 对两类候选点统一筛选：接受域内点（$D(x) \le R$）直接保留；接受域外点（$D(x) > R$）不直接丢弃，而是**从最小残差可行点 $x^*$ 沿线段凸收缩投影至接受域边界上的最远相容位置**；
4. 按潜状态坐标去重集满目标规模 $N_{\rm pool} = 96$ 即止（不足时如实记录实际规模与缺口），最后将每个连续相容状态转为严格满足全网人数守恒的个体到达名单。

### 2.3 三类功能空间分区、耦合对照演化与网络化排队分流守恒

依据人群拥挤风险机理，将步行网络全部可行走空间互斥划分为三类功能分区 $\mathcal{R} = \mathcal{R}_A \cup \mathcal{R}_B \cup \mathcal{R}_C$：
- **A 类高危核心保护区（$\mathcal{R}_A$）**：陡坡窄巷、桥梁本体、跨层梯坡与核心沿江观景带等高危区域，内部不设硬拦截，严控持续高密、低速锁死与极限断面流量；
- **B 类受控蓄客缓冲区（$\mathcal{R}_B$）**：平地广场、受控缓冲带与蛇形蓄客区，允许有序排队（全量计入等待人秒代价），仅在物理保护线外形成持续排队回溢或触及上游域外积压时触发硬安全越限；
- **C 类通行与绕行接驳区（$\mathcal{R}_C$）**：其余常规步行面、平行绕行辅巷、高位栈道与临时步行借道面（若含窄喉道则同步纳入 A 类安全核查）。

有限候选刚性管控措施集合 $\mathcal{U}$（含维持现状基线 $u_0 \in \mathcal{U}$）统一涵盖**入口波次或恒定限流、通道单向通行组织、支巷与通道关闭、多通道交替开关以及外围临时步行借道扩容面启闭**五类机制及其复合联动方案。每项措施 $u \in \mathcal{U}$ 预登记客观执勤岗位数 $n_{\rm staff}(u) \in \mathbb{Z}_{\ge 0}$（满足总编制硬约束 $n_{\rm staff}(u) \le N_{\rm staff}^{\max}$，$n_{\rm staff}(u_0) = 0$）。在物理建模边界上，全部通道按既有有效净宽运行，不额外扣减铁马占宽或引入部署清场时延微参数；单向通行仅约束启用后新进入禁行方向的行人，启用瞬间已在通道内者允许完成穿越。

在每个相容情景 $s \in \mathcal{S}(\mathcal{I}_0)$ 内，候选措施 $u$ 与基准措施 $u_0$ 在公共随机数（CRN）流 $\xi$ 下共享完全相同的初始状态 $\widetilde{X}_0$、个体到达名单与边界序列 $(d, b)$，并行推进同情景耦合对照轨迹：

$$
\widetilde{X}_{k+1}^{u,s,\xi} = F\big(\widetilde{X}_k^{u,s,\xi}, d_k, b_k, u_k^{\rm act}; \theta_{\rm dyn}, \xi_k\big), \qquad Y_k^{u,s,\xi} = G\big(\widetilde{X}_k^{u,s,\xi}\big), \qquad k = 0, \dots, K-1,
\tag{B4}
$$

其中 $u_k^{\rm act}$ 为措施 $u$ 在第 $k$ 步施加的控制动作。上游到达门户布设于 B 类蓄客缓冲区之外，并配置**显式域外等待账本**承接极端排队触及边界时的待入场人员，确保外生到达序列 $d_k$ 不受措施反顶截断且全网零删人。

将步行通道（含启用临时借道时激活的新增步行边）表示为有向边集合 $\mathcal{E}$，每条双向通道拆分为正反两条有向边 $e, \bar{e} \in \mathcal{E}$，控制序列对有向边 $e$ 在第 $k$ 步施加放行上限 $C_{e,k}^{\rm ctrl}(u) \ge 0$（未启用临时借道时对应边上限恒为零）。记起点门外排队人数为 $Q_{e,k}^u$、实际抵达队尾的新增人数为 $D_{e,k}^u$、转向邻接边 $e' \in \mathcal{N}(e)$ 的改道离开与抵达人数为 $V_{e\to e', k}^{{\rm leave},u}$ 与 $V_{e\to e', k}^{{\rm arr},u}$、绕行在途链路存量为 $M_{e\to e', k}^u$（按实时坐标计入所经 C 类分区不重复计人）。刚性管控下严禁人员删除或凭空消失，令 $V_{e,k}^{{\rm out},u} = \sum_{e'\in\mathcal{N}(e)} V_{e\to e', k}^{{\rm leave},u}$ 与 $V_{e,k}^{{\rm in},u} = \sum_{e'': e\in\mathcal{N}(e'')} V_{e''\to e, k}^{{\rm arr},u}$，则**网络化排队分流、绕行在途与全域互斥分区存量守恒**关系为：

$$
\begin{aligned}
M_{e \to e', k+1}^u &= M_{e \to e', k}^u + V_{e \to e', k}^{{\rm leave},u} - V_{e \to e', k}^{{\rm arr},u}, \qquad \forall e \in \mathcal{E},\ e' \in \mathcal{N}(e), \\
W_{e,k}^u &= Q_{e,k}^u + D_{e,k}^u + V_{e,k}^{{\rm in},u} - V_{e,k}^{{\rm out},u}, \\
A_{e,k}^u &= \min\big\{ W_{e,k}^u,\ C_{e,k}^{\rm ctrl}(u),\ C_{e,k}^{\rm recv}(u) \big\}, \\
Q_{e,k+1}^u &= W_{e,k}^u - A_{e,k}^u, \qquad \forall e \in \mathcal{E}, \\
N_{r,k+1}^u &= N_{r,k}^u + \sum_{r' \in \mathcal{R} \cup \{{\rm ext}\}} \Phi_{r' \to r, k}^u - \sum_{r'' \in \mathcal{R} \cup \{{\rm ext}\}} \Phi_{r \to r'', k}^u, \qquad \forall r \in \mathcal{R} = \mathcal{R}_A \cup \mathcal{R}_B \cup \mathcal{R}_C,
\end{aligned}
\tag{B5}
$$

其中 $C_{e,k}^{\rm recv}(u)$ 为前方剩余容量与下游疏散通行能力上限，$N_{r,k}^u$ 为互斥分区 $r$ 在场人数，$\Phi_{r'\to r,k}^u$ 为物理跨界流量（示意图见[网络化排队分流守恒示意图](../assets/2026-11-24_论文B网络化排队分流守恒示意图.png)）。

### 2.4 四项等效人秒主代价、持续性硬安全约束与物理生效审计

为保证合法绕行与受控蓄客的完整消散不被短统计窗口截断，主评价窗口总时长 $T_{\rm eval} = K\Delta t$ 须覆盖管控执行期、最长合法绕行行程时间与队列恢复消散期（并在延长清场窗核验全员离场闭合）。记单次轨迹的综合运行代价为 $\widetilde{J}(Y_{0:K}^{u,s,\xi}, u) \in \mathbb{R}_{\ge 0}$（单位为等效人秒），统一由四项物理可加量组成（自愿观景或消费驻留单独剥离计时；措施切换与警力组织成本不再混入 $\widetilde{J}$，而由第 4.1 节动作专属最小启用门槛 $\delta_{\rm act}(u)$ 约束）：

$$
\widetilde{J}(Y_{0:K}^{u,s,\xi}, u) = W_{\rm buf}^{u,s,\xi} + W_{\rm cong}^{u,s,\xi} + W_{\rm detour}^{u,s,\xi} + w_{\rm term} \cdot N_{\rm unserved}^{u,s,\xi}(K), \qquad
J(u; s) = \mathbb{E}_\xi\!\big[\widetilde{J}(Y_{0:K}^{u,s,\xi}, u)\big], \qquad
\Delta J(u; s) = J(u; s) - J(u_0; s),
\tag{B6}
$$

其中 $W_{\rm buf}$ 为 B 类缓冲区有序等候与域外等待账本累计等待人秒，$W_{\rm cong}$ 为 A/C 类拥挤减速与超阈拥挤暴露人秒，$W_{\rm detour}$ 为同人合法绕行附加三维步行/爬坡等效人秒，$N_{\rm unserved}(K)$ 为窗末未消散受阻与在途滞留人数（基准终端权重 $w_{\rm term} = 60\text{ s}$）。

依据三类功能空间，关键设施的物理底线单列为**经持续时长或完整滚动窗口过滤后的安全硬约束**（$j = 1, \dots, J_c$）：
1. **A 类细网格持续高密度**：同一细网格单元局部密度超阈（如平地/平台 $3.5\text{—}4.0\text{ 人/m}^2$，陡坡/窄桥折减至 $2.0\text{—}3.0\text{ 人/m}^2$）连续达到 $\tau_j^{\rm dur} = 10\text{ s}$；
2. **A 类陡坡/窄巷持续低速锁死**：局部至少两名步行者均速低于 $0.30\text{ m/s}$ 持续达到 $\tau_j^{\rm dur} = 15\text{ s}$；
3. **A 类坡段与跨层通道双向混合滚动流量上限**：在过去 $60\text{ s}$ 完整滑动窗口内统计两方向过线人次 $n_+, n_-$，定义双向混合度 $r = 2\min(n_+, n_-)/(n_+ + n_-)$，参照 TfL S1371 对净宽 $b$、坡度折减系数 $f$ 的断面约束流量不超过 $bf(50 - 10r)\text{ 人/min}$；
4. **B 类受控缓冲区物理保护线持续回溢与域外积压**：保护线内有序排队不触发硬越限；仅当物理保护线外形成连续不少于 $5.0\text{ s}$ 且越线人数不少于 $3$ 人的排队回溢事件，或站口上游出现域外积压时判越限。

记 $v_j(u; s, \xi) \in \mathbb{R}$ 为第 $j$ 项设施经对应持续时长或完整窗口过滤后的有效安全超限量（$v_j > 0$ 表示发生有效硬越限，$-v_j \ge 0$ 为最坏安全余量），则单情景安全风险约束指标及物理生效性指标定义为：

$$
g_j(u; s) = \mathcal{R}_\xi\big[v_j(u; s, \xi)\big] \le 0 \quad (\forall j = 1,\dots,J_c), \qquad e_{\rm eff}(u; s) \in \{0, 1\},
\tag{B7}
$$

其中多组独立认证随机次序上风险聚合 $\mathcal{R}_\xi[\cdot]$ 取**最坏值**（任一独立次序检出有效硬越限即判 $g_j(u; s) > 0$）；物理生效性 $e_{\rm eff}(u; s) = 1$ 要求全部独立次序通过逐帧轨迹审计（禁行方向管控窗内新进入严格为零、波次放行无违规过线、临时借道面实际利用且撤控后清空）。

---

## 3. 理论机制：内部状态抵消、容量反转与限流强度—时长可行范围

本节从数学上阐明两个核心物理规律：**为什么在不完整观测、行人内部状态不可辨识（仅用简单 `S0`）时，刚性措施对比结论仍可能稳定，而哪些关键内部状态会触发容量反转？**以及**上下游功能空间容量如何共同制约限流放行率与持续时长的可行范围？**

### 3.1 同情景对比下可抵消内部状态与触发容量反转的关键状态

考察候选措施在所有相容客流情景中的最坏表现，同情景配对作差与跨情景错位比较满足：

$$
\sup_{s \in \mathcal{S}} \big[ J(u; s) - J(u_0; s) \big] \le \sup_{s \in \mathcal{S}} J(u; s) - \inf_{s \in \mathcal{S}} J(u_0; s).
\tag{B8}
$$

若总代价可拆分为不受措施影响的背景客流项与受措施调控的变化项 $J(u; s) = J_{\rm shared}(s) + J_{\rm ctrl}(u; s)$，则在同一个客流情景内作差 $\Delta J(u; s) = J_{\rm ctrl}(u; s) - J_{\rm ctrl}(u_0; s)$ 时，背景项 $J_{\rm shared}(s)$ 精确抵消归零。上述可加拆分在中等负荷邻域内成立依赖三项物理条件：

1. **动力学解耦：** 推演窗口内，管控措施 $u$ 不改变背景人群（如远离受控通道的独立分区人群或出口畅通时的在场驻留游客）的离开节奏，且背景存量变化不反顶压缩受控入口前方剩余容量 $C_k^{\rm recv}(u)$；
2. **停留在同一流态区：** 不同相容背景情景均未触发从畅通态跨入 B 类保护线排队回溢、A 类低速锁死或高密对冲降速的非线性相变；
3. **代价函数局部线性可加：** 评价指标对背景客流与受控客流线性可加，或各相容情景均处于分段代价函数的同一线性段内，未跨越超限惩罚拐点。

**当上述任一条件被打破时，未知内部状态不再抵消，而是触发结论反转：** 当盲区存量、通道既有排队、在场人群目的地流向意图或脉冲来流偏差将 A 类核心保护区、B 类缓冲保护线或邻接绕行喉道推过物理容量红线时，背景客流与措施强烈耦合，引起措施从安全达标反转为越限违规（安全可行性失效），或使多项安全措施之间的综合代价高低排序发生交叉对调（多方案排序反转）。

### 3.2 上下游容量约束下的限流放行率与持续时长范围

考察“上游 B 类蓄客缓冲区—受控入口—下游 A 类保护目标区”链条。在连续时间简化模型下，设外部来流速率恒为 $\lambda$，管控期间入口持续排队、下游接收顺畅且无改道流失，入口实际放行速率恒为 $c\ (c \le \lambda)$，则管控开启后时刻 $t \in [0, T]$ 的上游排队人数为：

$$
Q(t) = Q_0 + (\lambda - c)t.
\tag{B9}
$$

若初始排队人数不超过上界 $\overline{Q}_0$（$\overline{Q}_0 \le Q_{\max}$，$Q_{\max}$ 对应 B 类保护线名义蓄客红线），要保证在管控持续时长 $T > 0$ 内队尾始终不越过保护线，入口放行速率 $c$ 必须满足下界：

$$
c \ge \lambda - \frac{Q_{\max} - \overline{Q}_0}{T}.
\tag{B10}
$$

同时，为防止下游 A 类保护区触发高密或流量越限，入口放行速率不能超过目标区承受上限 $c_{\max}^{\rm target}$。合并上下游双向约束，得到放行速率 $c$ 的安全可行窗口：

$$
\max\!\left\{ 0,\ \lambda - \frac{Q_{\max} - \overline{Q}_0}{T} \right\} \le c \le c_{\max}^{\rm target}.
\tag{B11}
$$

**数值推论（限流方案受持续时长严格制约）：** 设 $\lambda = 70\text{ 人/min}$，$\overline{Q}_0 = 40\text{ 人}$，$Q_{\max} = 100\text{ 人}$，$c_{\max}^{\rm target} = 55\text{ 人/min}$。当 $T = 3\text{ min}$ 时，式 (B11) 给出安全可行放行速率区间 $[50, 55]\text{ 人/min}$；若延长至 $T = 5\text{ min}$，防上游回溢所需最低放行率升至 $58\text{ 人/min} > 55\text{ 人/min}$，可行窗闭合为空集。

对于时变来流、含绕行分流与前方拥堵反顶的一般过程，推广为全时段累计排队与分流守恒及峰值不超限条件：

$$
Q(t) = Q_0 + D(0, t) - A(0, t) - V(0, t), \qquad \sup_{0 \le t \le T} Q(t) \le Q_{\max},
\tag{B12}
$$

其中 $D(0,t), A(0,t), V(0,t)$ 分别为 $[0,t]$ 内实际抵达队尾、获准放行与改道离开的人数。若任一时刻解析下界 $\underline{Q}_0+\underline{D}(t)-\overline{A}(t)-\overline{V}(t) > Q_{\max}$，队列必然触发回溢，可在调用微观仿真前直接预筛淘汰；尚在上游步行途中的人员应在抵达队尾时计入 $D$。

---

## 4. 有效判别、完备工况分层交付与有限预算算力分配方法

### 4.1 安全救回豁免、完备互斥工况与分层方案输出

对候选措施 $u \in \mathcal{U}$，统计其在全部相容客流情景 $\mathcal{S}(\mathcal{I}_0)$ 中的最好与最坏相对代价变化：

$$
\underline{\Delta J}(u) = \inf_{s \in \mathcal{S}(\mathcal{I}_0)} \Delta J(u; s), \qquad \overline{\Delta J}(u) = \sup_{s \in \mathcal{S}(\mathcal{I}_0)} \Delta J(u; s).
\tag{B13}
$$

记情景 $s$ 下的空间安全可行措施集为 $\mathcal{U}_{\rm feas}(s) = \{ v \in \mathcal{U} : g_j(v; s) \le 0,\ \forall j = 1,\dots,J_c \}$。为体现警勤组织投入并抑制现状安全时的微弱波动误触发，对每项措施预登记随执勤岗位数 $n_{\rm staff}(u)$ 单调递增的**动作专属最小启用效益门槛** $\delta_{\rm act}(u) \ge 0$（等效人秒，基准措施 $\delta_{\rm act}(u_0) = 0$）。非常规措施 $u \in \mathcal{U} \setminus \{u_0\}$ 在情景 $s$ 下判定为**有效可采用措施**（集合 $\mathcal{U}_{\rm elig}(s)$），当且仅当其空间安全、物理生效，且**要么消除维持现状 $u_0$ 的硬空间越限（安全救回豁免合法绕行与蓄客附加人秒），要么在现状安全时净节省代价严格超过 $\delta_{\rm act}(u)$**：

$$
\mathcal{U}_{\rm elig}(s) = \Big\{ u \in \mathcal{U} \setminus \{u_0\} :\ u \in \mathcal{U}_{\rm feas}(s),\ e_{\rm eff}(u; s) = 1,\ \big(u_0 \notin \mathcal{U}_{\rm feas}(s)\ \lor\ J(u_0; s) - J(u; s) > \delta_{\rm act}(u)\big) \Big\}, \qquad
\mathcal{U}_{\rm univ}^{\rm int}(\mathcal{I}_0) = \bigcap_{s \in \mathcal{S}(\mathcal{I}_0)} \mathcal{U}_{\rm elig}(s),
\tag{B14}
$$

其中 $\mathcal{U}_{\rm univ}^{\rm int}(\mathcal{I}_0)$ 为跨全相容池的**全域安全有效干预集**。当存在多项全域安全有效干预（$|\mathcal{U}_{\rm univ}^{\rm int}(\mathcal{I}_0)| \ge 2$）时，采用**最坏后悔最小（Minimax Regret）**准则选出稳健方案 $u^*$：

$$
u^* \in \arg\min_{u \in \mathcal{U}_{\rm univ}^{\rm int}(\mathcal{I}_0)} \sup_{s \in \mathcal{S}(\mathcal{I}_0)} \left[ J(u; s) - \min_{v \in \mathcal{U}_{\rm feas}(s)} J(v; s) \right].
\tag{B15}
$$

当 $\mathcal{U}_{\rm univ}^{\rm int}(\mathcal{I}_0) = \emptyset$ 时，提取各非常规措施的**局部有效情景子集**及对应全池覆盖占比：

$$
\Omega_u = \big\{ s \in \mathcal{S}(\mathcal{I}_0) :\ u \in \mathcal{U}_{\rm elig}(s) \big\}, \qquad \rho_{\max}^{\rm int} = \max_{u \in \mathcal{U} \setminus \{u_0\}} \frac{|\Omega_u|}{|\mathcal{S}(\mathcal{I}_0)|},
\tag{B16}
$$

并同步统计维持现状在池内的安全占比 $p_0^{\rm safe}$ 与全措施越限占比 $p_{\rm none}$，给定条件化最小覆盖门槛 $\tau_{\rm cond} = 0.20$。由此建立严格按优先级 **`III → I → 0 → II → IV-a → IV-b`** 判定的**完备互斥六类工况体系**（100% 唯一归类、零未归类，与 `urban_oracle_v2.py` 严格一致）及对应现场分层交付出口：

| 主工况（按优先级） | 聚合相容面板充要判据 | 信息一致决策出口与现场交付内容 |
| --- | --- | --- |
| **III　多方案排序反转** | $|\mathcal{U}_{\rm univ}^{\rm int}| \ge 2$ 且存在两项全域有效干预跨情景代价交叉反转 | **多方案稳健优选方案**：交付安全有效清单、式 (B15) 最坏后悔最小首选方案 $u^*$、强度—时长参数与上下游最坏安全余量 |
| **I　全域安全有效** | $|\mathcal{U}_{\rm univ}^{\rm int}| \ge 1$ 且全域有效干预间无跨情景排序反转 | **全域直接执行方案**：交付管控点位、措施类型与通行方向、可行强度—时长范围与上下游最坏排队/密度余量 |
| **0　维持现状全域安全** | $\mathcal{U}_{\rm univ}^{\rm int} = \emptyset$ 且 $p_0^{\rm safe} = 1$（细分纯现状 `0-pure` 与局部可优 `0-opt`） | **维持现状安全认证**：主动认证基准 $u_0$ 全池安全并交付安全余量，克制不干预、抑制过度干预率 $\mathrm{OIR}$ |
| **II　局部可行反转** | $\mathcal{U}_{\rm univ}^{\rm int} = \emptyset$、$p_0^{\rm safe} < 1$ 且 $\rho_{\max}^{\rm int} \ge \tau_{\rm cond}$ | **带现场核验阈值的条件预备方案**：交付预部署措施参数与由 $\Omega_u$ 反推的上游/盲区断面核验阈值，核实通过后激活 |
| **IV-a　全域必然超载** | $\mathcal{U}_{\rm univ}^{\rm int} = \emptyset$、$p_0^{\rm safe} < 1$、$\rho_{\max}^{\rm int} < \tau_{\rm cond}$ 且 $p_{\rm none} = 1$ | **必报超载告警（$z_{\rm alert} = 1$）**：域内保持现状，提示立即启动外围跨区截流、远端限流等上级联动处置 |
| **IV-b　不可排除超载风险** | $\mathcal{U}_{\rm univ}^{\rm int} = \emptyset$、$p_0^{\rm safe} < 1$、$\rho_{\max}^{\rm int} < \tau_{\rm cond}$ 且 $p_{\rm none} < 1$（含碎片覆盖标记） | **合理避险超载告警（$z_{\rm alert} = 1$）**：混合不可救相容池，发出告警计为合理避险而非误报，同步指出急需补盲位置 |

每道任务同时记录四类**正交诊断属性**（不作拒收门槛）：① 覆盖分布特征（`coverage_profile`）；② 中心态诱骗标记（`map_trap`，用于定量评估单点同化误推风险）；③ 五档反例稀缺度（无反例 $0\%$、极低 $<5\%$、高稀缺 $5\%\text{—}15\%$、中等 $15\%\text{—}35\%$、密集 $>35\%$）；④ 独立现场核验断面覆盖率/纯度及五次序一致率与随机边界敏感标记（`seed_boundary`）。

### 4.2 有限仿真预算下的高危情景搜索与算力分配方法

单次三维微观行人仿真耗时高且含随机波动，在线预算 $B_{\rm sim}$ 通常仅有几十次；同时路网结构临时变更易导致离线预训练黑盒神经代理分布外失真。本文构建**“守恒预筛 + 队列底数叠加在线 SK 残差引导 + 边界 OCBA 加密 + 前排临界情景独立微观复核”**求解机制：

**第一，同批客流平行对照推演与单点波动估计。** 对已测情景子集 $\mathcal{S}_N = \{s_1, \dots, s_N\} \subset \mathcal{S}(\mathcal{I}_0)$，第 $n$ 个情景分配重复次数 $M_n \ge M_{\min}$。措施 $u$ 与基准 $u_0$ 在对齐随机种子流 $\{\xi^{(m)}\}_{m=1}^{M_n}$ 上平行推演，配对计算样本均值与标准误：

$$
\widehat{\Delta J}(u; s_n) = \frac{1}{M_n} \sum_{m=1}^{M_n} \Delta \widetilde{J}_n^{(m)}(u), \qquad
\widehat{\sigma}_{\Delta J}^2(u; s_n) = \frac{1}{M_n(M_n - 1)} \sum_{m=1}^{M_n} \Big( \Delta \widetilde{J}_n^{(m)}(u) - \widehat{\Delta J}(u; s_n) \Big)^2,
\tag{B17}
$$

其中 $\Delta \widetilde{J}_n^{(m)}(u) = \widetilde{J}(Y_{0:K}^{u,s_n,\xi^{(m)}}, u) - \widetilde{J}(Y_{0:K}^{u_0,s_n,\xi^{(m)}}, u_0)$；各设施安全超限量样本统计 $\widehat{g}_j(u; s_n)$ 与 $\widehat{\sigma}_{g_j}^2(u; s_n)$ 同步计算。

**第二，人数守恒队列底数与在线随机克里金（Stochastic Kriging）残差建模。** 将相容状态主导负荷的未知量汇总为低维潜特征向量 $\psi(s)$，以式 (B5)、(B12) 毫秒级算得的解析队列底数 $g_j^{\rm q}(u; s)$ 作为零样本物理趋势，在线仅用少量微观仿真拟合连续空间对冲摩擦、瓶颈拱效应与细网格聚集引起的微观残差 $\delta_j(\psi)$：

$$
\widehat{g}_j(u; s_n) = g_j^{\rm q}(u; s_n) + \delta_j\big(\psi(s_n)\big) + \varepsilon_{j,n}, \qquad \delta_j(\psi) \sim \mathcal{GP}\big(0,\ k_j(\psi, \psi')\big), \quad \operatorname{Var}(\varepsilon_{j,n}) = \widehat{\sigma}_{g_j}^2(u; s_n).
\tag{B18}
$$

由此获得任意相容状态 $s \in \mathcal{S}(\mathcal{I}_0)$ 的后验均值 $\mu_{g_j}^{(N)}(u; s)$、总预测方差 $\sigma_{g_j}^{2,(N)}(u; s)$（自然耦合未测外推方差与已测单点随机方差）及上置信界：

$$
U_{g_j}^{(N)}(u; s) = \mu_{g_j}^{(N)}(u; s) + \beta_{\rm ucb}\,\sigma_{g_j}^{(N)}(u; s).
\tag{B19}
$$

**第三，越限反例提前终止、主动高危空白补点与红线边缘 OCBA 加密。** 一旦候选措施 $u$ 在任意已测情景 $s_n$ 上经真实微观仿真确认硬越限，即可立即终止其全域安全搜寻并释放剩余预算（可转入局部子集 $\Omega_u$ 提取）。对存留候选措施，算力交替投向两类高价值方向：

1. **未测高危空白与安全边界补点（Straddle / UCB 主动选点）：**

   $$
   s^{\rm new} \in \arg\max_{s \in \mathcal{S}(\mathcal{I}_0) \setminus \mathcal{S}_N} \max_{j} \Big( \beta_{\rm ucb}\,\sigma_{g_j}^{(N)}(u; s) - \big|\mu_{g_j}^{(N)}(u; s)\big| \Big) \quad \text{或} \quad \arg\max_{s \in \mathcal{S}(\mathcal{I}_0) \setminus \mathcal{S}_N} \max_{j} U_{g_j}^{(N)}(u; s).
   \tag{B20}
   $$

2. **已测临界情景追加重复次数（受约束 OCBA 边界信噪比分配）：** 针对贴近安全红线（$\widehat{g}_j \approx 0$）或启用/服务容忍边界（$-\widehat{\Delta J} \approx \delta_{\rm act}(u)$ 或 $\widehat{\Delta J} \approx \varepsilon_{\rm loss}$）且波动大的已测情景按权重倾斜追加重复：

   $$
   w_n(u) \propto \max\left\{ \max_{j} \frac{\widehat{\sigma}_{g_j}(u; s_n)}{\max\big(\big|\widehat{g}_j(u; s_n)\big|,\ \epsilon_0\big)},\ \frac{\widehat{\sigma}_{\Delta J}(u; s_n)}{\max\big(\min\{\big|\widehat{\Delta J}(u; s_n) + \delta_{\rm act}(u)\big|,\ \big|\widehat{\Delta J}(u; s_n) - \varepsilon_{\rm loss}\big|\},\ \epsilon_0\big)} \right\}.
   \tag{B21}
   $$

**六步闭环执行与前排临界定向独立复核（防低预算终审锁死）：**
1. **人数守恒快速预筛**：构造连续相容池 $\mathcal{S}(\mathcal{I}_0)$（$N_{\rm pool}=96$），由式 (B5)、(B12) 算得解析队列底数 $g_j^{\rm q}(u; s)$ 并提前淘汰解析必然越限方案；
2. **初始代表情景平行对照**：在少量代表情景运行初始平行对照推演（式 B17），确认越限反例即提前终止该措施；
3. **在线残差代理更新**：拟合守恒底数之上的随机克里金微观残差（式 B18—B19）；
4. **高危补点与边界 OCBA 交替搜索**：按式 (B20)—(B21) 交替执行未测空白补点与红线边缘加密，直至搜索阶段预算用毕；
5. **前排高危临界情景独立微观复核与现状安全认证**：保留约 $25\%$ 预算，采用**新随机次序**对存留候选措施的 $K_{\rm cert} = 2\text{—}3$ 个最不利高危临界情景执行定向独立微观复核（不作全池枚举终审，确保在 $B_{\rm sim}=32$ 紧凑预算内稳定签发推荐）；当全部非常规措施均被淘汰时，将剩余复核预算转向维持现状 $u_0$ 的前排高危边界情景，以明确区分**主动认证维持现状全域安全（工况 0）**、**条件核验预备推荐（工况 II）**与**超载告警（工况 IV-a / IV-b）**；
6. **三层隔离样本外独立评分**：方法仅依据 $\mathcal{I}_0$ 交付最终方案与超载告警标识，在未参与搜索与认证的独立隐藏真值及 5 组新随机次序上完成闭环评估。

### 4.3 总体技术路线图与多位点候选创新模块设计

结合近期标定诊断与留出评测暴露出的五类核心工程与算法瓶颈——① **观测算子低秩与高结构偏差占比**（早期秩 1 导致潜变量跨完整先验边界漂移，升级后结构偏差仍占总协方差迹 57.98%，见[梨泰院标定诊断](../record/2026-12-06_梨泰院标定历史设施级越限归因与相容池跨度诊断.md)）；② **现有物理底数 `flow_network.py` 过于粗糙**（仅 1 s 固定时滞点队列，缺少双向基本图与坡度折减、有限空间回溢传播、拥挤动态改道及持续超限时长统计）；③ **跨措施隔离的固定各向同性残差代理**（`paper_b_residual_search.py` 固定 $\rho=1$ 且 6 项措施彼此独立拟合 RBF 核，在 $B_{\rm sim}=32$ 预算下每措施仅 1–2 个实测情景、难以刻画相变拐点）；④ **低预算搜索未利用共享基线计费耦合**（12–24 次预算下反例检出数与均匀采样/OCBA 持平，且固定 `min_reps=2` 挤占探索额，见[八方法留出汇总](../record/2026-12-03_论文B八方法独立留出评分汇总.md)）；⑤ **小样本终审缺无分布覆盖校准与工况 II 延迟核验失效**（`targeted_confirmation.py` 仅用 2 种子样本界对 93 个未测状态缺有限样本覆盖保证，而单纯等待原下游断面 20 s 可解率仅 0/17，见[延迟核验失效诊断](../feasibility/2026-12-01_论文B反转题延迟核验失效原因与断面调整方案.md)）——本节将整条求解管线解耦为 **五个可插拔创新位点（位点 A 至位点 E）**。每个大框对应一个架构位点，框内每项小框代表一个可独立替换并开展受控消融的候选创新模块（深蓝框标示推荐默认方案），满足 *Transportation Research Part C*（TR-C）的领域物理深度与方法学创新要求，并与 `B1`—`B7` 七类基线保持清晰边界。

```mermaid
%%{init: {"flowchart": {"nodeSpacing": 18, "rankSpacing": 28, "padding": 10, "curve": "basis"}}}%%
flowchart TB
    IN1("输入 1：非预见局部观测信息集 I₀<br/>满足 tᵒᵇˢ ≤ tᵃᵛᵃⁱˡ ≤ t₀ 的多相机在场人数与双向过线人次<br/>+ 短期上游来流与去向预测区间")
    IN2("输入 2：三维开放空间静态先验与管控预案<br/>路网几何/坡度、A/B/C 三类风险分区保护线<br/>+ 候选刚性措施库 U（6 项）与执勤编制上限")

    IN1 -->|"有效观测通道 y 与预测区间"| SLOT_A
    IN2 -->|"物理先验边界与标定数据"| SLOT_A

    subgraph SLOT_A ["A · 观测相容状态池与可辨识性构造"]
        direction LR
        A1("A1（默认）仿射观测算子 + 保迹收缩协方差<br/>信赖域反射最小残差与三档松弛 λ*<br/>LP 极值支撑 + LHS 沿线段凸收缩投影")
        A2("A2 宏观正向算子非线性历史匹配<br/>以位点 B 物理模型替代线性回归算子<br/>两轮波次 NROY 收紧结构偏差 Σdisc")
        A3("A3 面向决策分歧的轮廓边界加密采样<br/>保持合法接受域 D(x) ≤ R 不变<br/>沿主导风险轴加密临界相界支撑点")
    end

    SLOT_A -->|"连续相容状态池 S(I₀)（96 状态）+ 最小残差中心 x* + 可辨识性审计"| SLOT_B
    IN2 -->|"三维路网拓扑、坡度、A/B/C 红线与控制时序 U"| SLOT_B

    subgraph SLOT_B ["B · 多保真行人网络物理底数建模"]
        direction LR
        B1("B1（默认）双向基本图与回溢行人元胞模型<br/>Bidirectional Ped-CTM + 坡度/双向混合折减 r<br/>有限空间发送—接收回溢波 + 持续时长底数")
        B2("B2 拥挤动态选路双向行人链路传输模型<br/>Bidirectional Ped-LTM 累计流波传播<br/>Logit 拥挤阻抗动态改道与次生喉道转移")
        B3("B3 有限容量排队网络与堵塞传播模型<br/>Finite-Capacity Queueing Network<br/>解析堵塞概率与上游排队上下界快速预筛")
    end

    PRE("仿真前人数守恒与容量下界预筛<br/>淘汰解析必然触发 A/B 类红线的候选措施<br/>输出逐设施连续物理底数向量 (gq, Jq, r, τq)")

    SLOT_B -->|"96 × 6 逐设施物理底数与解析队列下界"| PRE

    PRE -->|"保留措施物理底数特征矩阵"| SLOT_C
    SIM("MassMotion 11 三维微观平行对照仿真器<br/>同批客流 CRN 共享基线 u₀ 计费（在线总预算 Bsim）<br/>逐帧人数守恒与物理生效审计 + 设施级越限摘要")

    SIM -->|"已购原生微观安全裕度 g 与配对代价 ΔJ"| SLOT_C

    subgraph SLOT_C ["C · 跨措施/多设施物理引导在线残差代理"]
        direction LR
        C1("C1（默认）跨措施自回归协同随机克里金<br/>MT-AR-SK：自回归缩放 ρ·gq + 设施特征<br/>措施内禀协同核 ICM + ARD 异方差残差")
        C2("C2 物理特征空间翘曲非平稳残差代理<br/>将核输入翘曲至 [ψ, gq, r, ρbuf] 物理嵌入<br/>精准贴合非光滑回溢相变拐点与 OOD 迁移")
        C3("C3 逐设施结构化极值合成残差代理<br/>A/B/C 各设施独立平滑残差 GP 建模<br/>合成 P(max gj > 0) 并保留设施死因归因")
    end

    SLOT_C -->|"全池 96 × 6 逐设施安全与代价后验分布 (μ, σ) + 局部风险排序"| SLOT_D

    subgraph SLOT_D ["D · 共享基线耦合的有限预算主动搜索与算力分配"]
        direction LR
        D1("D1（默认）成本感知决策信息价值搜索<br/>Cost-Aware TruVaR-CRN：单位边际成本决策模糊度缩减<br/>显式利用复用 u₀ 半价结构统一补点与重复")
        D2("D2 稀缺反例证伪优先 + 最坏后悔双阶段采集<br/>阶段 1 最大化反例检出率/成本并早停剪枝<br/>阶段 2 切换至工况 III 最坏后悔上界削减")
        D3("D3 最坏次序感知自适应序贯 CRN 分配<br/>放松固定 2 次重复起步，按红线邻近度 1→2→3 扩展<br/>聚焦多随机边界跳变状态节约搜索预算")
    end

    SLOT_D -->|"最优下一查询 (s*, u*, ξ*)（预算未尽时循环）"| SIM
    SLOT_D -->|"搜索阶段后验全池表 + 已购原生样本与剪枝集合（预留约 25% 终审预算）"| SLOT_E
    SIM -.->|"独立新随机次序前排高危复核回执"| SLOT_E

    subgraph SLOT_E ["E · 有限样本统计终审与条件化现场核验交付"]
        direction LR
        E1("E1（默认）加权共形风险校准 + 前排临界定向复核<br/>标定集共形分位数校准未测态无分布安全上界<br/>独立次序复核 Top-K 高危态及 u₀ 现状认证")
        E2("E2 核验断面选点与等待时机联合优化<br/>工况 II 在补盲断面集 × 等待延迟 Δt 上最大化 VOI<br/>反推抗 ±15% 噪声的低维单调物理核验规则")
        E3("E3 选择性风险—覆盖校准与两级渐进告警<br/>低预算下连续调控保守度输出帕累托前沿<br/>严格解耦 IV-a 必报与 IV-b 合理避险告警")
    end

    OUT("最终输出：分层可执行现场管控方案<br/>① 全域直接/最坏后悔优选方案（点位、方向、强度—时长与最坏余量）<br/>② 维持现状全域安全认证（工况 0）｜ ③ 带断面与时机的核验预备方案（工况 II）<br/>④ 双口径超载告警 zalert = 1 及域外跨区截流提示（工况 IV-a / IV-b）")

    SLOT_E -->|"最终决策动作 a、安全余量、核验规则 Ωu 与告警标识 zalert"| OUT

    classDef io fill:#f4f7fa,stroke:#7c93a8,color:#1d3447,stroke-width:1.2px
    classDef defMod fill:#d9e8f6,stroke:#35699a,color:#122b44,stroke-width:1.8px
    classDef altMod fill:#ffffff,stroke:#93a7ba,color:#24384a,stroke-width:1.1px
    classDef simNode fill:#eaf3ee,stroke:#4e7c67,color:#1b382b,stroke-width:1.4px
    class IN1,IN2,PRE io
    class A1,B1,C1,D1,E1 defMod
    class A2,A3,B2,B3,C2,C3,D2,D3,E2,E3 altMod
    class SIM,OUT simNode
    style SLOT_A fill:#f8fafc,stroke:#4a6f92,stroke-width:1.4px,color:#1c354d
    style SLOT_B fill:#f8fafc,stroke:#4a6f92,stroke-width:1.4px,color:#1c354d
    style SLOT_C fill:#f8fafc,stroke:#4a6f92,stroke-width:1.4px,color:#1c354d
    style SLOT_D fill:#f8fafc,stroke:#4a6f92,stroke-width:1.4px,color:#1c354d
    style SLOT_E fill:#f8fafc,stroke:#4a6f92,stroke-width:1.4px,color:#1c354d
```

#### 五大位点候选创新模块与 TR-C 对标依据、基线差异及工程可行性对照

| 位点与针对痛点 | 候选模块 | 核心机制与拟解决的实测瓶颈 | 与七类基线（`B1`—`B7`）的本质区别 | 对标权威文献（TR-B/C、OR、顶会） | 实现可行性与算力开销（MassMotion 11，$B_{\rm sim}=32$） |
| --- | --- | --- | --- | --- | --- |
| **位点 A**<br>算子低秩、结构偏差大与宽池混合分裂 | **`A1`（默认）** 仿射算子 + 保迹收缩 + 极值/LHS 凸投影 | 标准化岭回归 + 保迹对角收缩（$\eta_{\rm sh}=0.25$）+ 三档 $\lambda^*$ + 射线收缩投影，防止空池并保证物理边界闭合 | 区别于 `B3 MAP-CRN` 单点估计与硬盒截断 | Vernon et al. (History Matching, C09)；Brynjarsdóttir & O’Hagan (2014, C02) | **已实现验收**（`urban_compatibility.py`，梨泰院秩 4、360 组 LOO 零异常） |
| | **`A2`** 宏观正向算子非线性历史匹配 | 用位点 B 升级的双向行人网络模型作非线性前向观测算子，两轮 NROY 波次收紧，降低脉冲排队段的非线性结构偏差 $\Sigma_{\rm disc}$ | 兼顾多解集合表达与非线性物理约束，不引入 `B5` 离线黑盒预训练 | Kennedy & O’Hagan (2001, C03)；Osorio et al. (2011, *TR-B*) | **高**：复用位点 B 毫秒级宏观模型，零微观仿真预算消耗 |
| | **`A3`** 轮廓边界加密采样 | 保持合法接受域 $D(x)\le R$ 不变，沿宏观风险梯度与轮廓似然主导轴在 96 池中加密临界相界样本 | 不改变物理接受域、不倒挑结果，提高 96 池对稀缺反例相界的分辨率 | Simpson & Maclaren (2023, *PLoS CB*, C07)；Kreutz et al. (2012, A17) | **极高**：纯数学采样器升级，零额外微观仿真开销 |
| **位点 B**<br>**物理底数过于粗糙**（原固定时滞点队列无基本图、无回溢、无动态选路） | **`B1`（默认）** 双向基本图与回溢行人元胞模型（Bidirectional Ped-CTM） | 嵌入双向行人基本图（混合度 $r$ 与坡度折减 $f$）、有限空间发送—接收回溢波及持续时长统计器（$10\text{ s}/15\text{ s}/5\text{ s}$），直接替代固定时滞点队列 | `B2 Macro-RMPC` 仅用静态粗模型直接决策且无三维微观修正；`B1` 既刻画物理回溢又输出逐设施连续底数特征供位点 C/D 残差学习与微观终审 | Flötteröd & Lämmel (2015, *TR-B*)；Moustaid & Flötteröd (2021, *TR-B*, B03)；Mai et al. (2026, PedNStream, B06) | **高**：五场景 14–44 节点规模下 NumPy 矢量化递推 96×6 组合耗时 $< 2\text{ s}$，可由现有 `geometry_walkable_v3.json` 自动构建 |
| | **`B2`** 拥挤动态选路双向行人链路传输模型（Bidirectional Ped-LTM + Logit） | 以链路累积流波刻画双向拥挤传播与回溢，耦合实时拥挤阻抗 Logit 动态改道，精准预测主巷受限后西/东辅巷与关 7 导 9 的次生负荷转移 | 解决原 `flow_network.py` 硬编码固定改道比例 `original_share` 的失真，对大范围多桥/多层路网（夫子庙、外滩）尤具优势 | Lilasathapornkit & Saberi (2022/2024, *TR-C*, B05)；Guo, Huang & Wong (2011, *TR-B*, B04) | **高**：链路级拓扑建模免细网格剖分，单次全池运行 $< 1\text{ s}$ |
| | **`B3`** 有限容量排队网络与堵塞传播模型 | 借鉴经典城市交通仿真优化解析排队网，显式刻画受控区与下游瓶颈间堵塞概率传播并导出预筛排队上下界 | 提供解析阻塞概率结构，便于与 `B1`/`B2` 在消融中构建“点队列 $\to$ 排队网 $\to$ Ped-LTM $\to$ Ped-CTM”物理保真度阶梯 | Osorio & Bierlaire (2009, *EJOR*；2013, *OR*)；Zhang, Osorio & Flötteröd (2017, *TR-B*) | **中高**：需对脉冲到达做时间分段适配，零微观预算开销 |
| **位点 C**<br>跨措施隔离、固定 $\rho=1$、各向同性核在 $B_{\rm sim}=32$ 下极小样本失效 | **`C1`（默认）** 跨措施自回归协同随机克里金（MT-AR-SK） | $g_j = \rho_j g_j^{\rm q} + \beta_j^\top\phi_{\rm phy} + \alpha_{j,u} + \delta_j(u,\psi)+\varepsilon$：自回归缩放对齐消除粗模型系统比例偏差，措施内禀协同核（ICM）跨 6 项措施共享非线性信息，ARD 自动识别主导潜维 | `B5` 依赖 1200 次离线预训练（OOD 失真）；`B6 Pure-cBO/SK` 无物理底数且逐措施孤立拟合；`C1` 在每措施仅 2–4 个实测点时仍能稳定泛化 | Kennedy & O’Hagan (2000, *Biometrika*)；Bonilla et al. (2007, *NeurIPS*)；Ankenman et al. (2010, *OR*) | **极高**：$N \le 32$ 时协方差矩阵极小，SciPy 毫秒级求解，直接替换 `paper_b_residual_search.py` 核与均值函数 |
| | **`C2`** 物理特征空间翘曲非平稳残差代理 | 将核输入空间由原始潜特征翘曲为 $[\psi, g^{\rm q}, r_{\rm mix}^{\rm q}, \rho_{\rm buf}^{\rm q}]$，自动拉伸回溢相变临界区并支持路网变更零样本迁移 | 克服平稳 RBF 核过度平滑非光滑红线拐点的固有缺陷，无需深度网络即可应对 OOD 路网拓扑变更 | Perdikaris et al. (2017, *Proc. R. Soc. A*)；Snoek et al. (2014, *ICML*) | **极高**：仅扩展核输入嵌入特征，与 `C1` 可无缝正交组合 |
| | **`C3`** 逐设施结构化极值合成残差代理 | 对 A/B/C 各设施连续超量分别建平滑残差 GP 再解析/采样合成 $\mathbb{P}(\max_j g_j > 0)$，消除 `max` 尖角并输出设施级越限归因 | 充分利用 v2 设施级连续越限摘要，解决二值 `0/1` margin 丢弃安全余量梯度的问题 | Astudillo & Frazier (2019, *ICML*)；Gardner et al. (2014, *ICML*) | **高**：设施数约 5–10 处，独立小矩阵并行求解耗时 $< 50\text{ ms}$ |
| **位点 D**<br>低预算搜索效率不足、未利用共享 $u_0$ 半价计费与多目标冲突 | **`D1`（默认）** 成本感知决策信息价值搜索（Cost-Aware TruVaR-CRN） | 将安全证伪、启用门槛/后悔排序与现状认证统一为“单位边际仿真成本的决策截断方差缩减”，显式优先复用已购 $u_0(s,\xi)$（1 次 vs 2 次仿真），统一新点探索与重复加密 | `B6` 无成本感知；`B7` 局限于固定初始池静态 OCBA；`D1` 显式利用共享 $u_0$ 计费结构，使同预算有效配对覆盖大幅提升 | Bogunovic et al. (2016, *NeurIPS*, TruVaR)；Gotovos et al. (2013, *IJCAI*)；Frazier et al. (2009, *INFORMS J. Comput.*) | **高**：96×6 离散池上单步前瞻闭式更新耗时 $< 20\text{ ms}$，直接接入现有计费器 |
| | **`D2`** 稀缺反例证伪优先 + 最坏后悔双阶段采集 | 阶段 1 最大化反例检出概率/边际成本并立即剪枝；阶段 2 在存留候选集切换为最坏后悔上界削减（服务工况 III） | 针对轨道 B 5%–15% 高稀缺反例显著压低 $\mathrm{QFC}$，同时明确区分证伪与排序两个决策阶段 | Gotovos et al. (2013, *IJCAI*)；Olea, Qiu & Stoye (2023, C10) | **极高**：采集函数透明简洁，易与 `D1` 做同预算头对头对照 |
| | **`D3`** 最坏次序感知自适应序贯 CRN 分配 | 放松固定 `min_reps=2` 起步，远离红线用 1 次序快速筛查/剪枝，仅对落入红线临界带（$|\hat{g}_j| < \tau_{\rm border}$）的状态按 1→2→3 次序追加检验最坏值跳变 | 严格对齐 v2“多随机次序最坏值”安全口径，在 $B_{\rm sim}=32$ 紧凑预算下释放 30–40% 探索名额 | Lee et al. (2012, *IEEE TAC*)；Binois et al. (2019, *Technometrics*) | **高**：仅调整 `paper_b_residual_search.py` 的起步重复策略与方差估计退化处理 |
| **位点 E**<br>2 种子终审缺未测态覆盖保障、工况 II 等下游 20 s 0/17 可解 | **`E1`（默认）** 加权共形风险校准 + 前排临界定向微观复核 | 利用各场景 10 段标定集计算标准化残差共形分位数 $\hat{q}_{1-\alpha}$，给出覆盖未测相容状态的无分布安全上界，再对 Top-$K_{\rm cert}$ 高危态及 $u_0$ 边界做独立新随机次序微观复核 | 解决传统 GP 置信界依赖高斯假设的失配风险，以及旧版 $4N$ 全池终审在低预算下 0 推荐锁死问题，全基线均未具备 | Angelopoulos et al. (2024, *ICLR*, Conformal Risk Control)；Stanton et al. (2023, *AISTATS*) | **极高**：直接复用模式 B 标定集评分计算共形分位数，零额外在线仿真开销，平滑升级 `targeted_confirmation.py` |
| | **`E2`** 核验断面选点与等待时机联合优化 | 面向工况 II，在预登记补盲断面集 $\mathcal{C}_{\rm aux} \times$ 等待延迟 $\Delta t_{\rm wait} \in \{0,10,20,40\}\text{ s}$ 上最大化含延迟代价的决策信息价值，自动反推抗 $\pm 15\%$ 噪声的 1–2 维单调物理核验规则 | 直击“等待原下游断面 20 s 可解率 0/17”的实测痛点，把抽象 $\Omega_u$ 升级为兼具空间选点与介入提前量的可执行核验指令 | Wu, Chen & Ghattas (2021, D03)；Zhong et al. (2026, *SIAM*, D02) | **高**：基于相容池回放轨迹离线/快速评估断面纯度与提前量权衡，直接支撑第 6.1 节工况 II 核验验证（对应中文论文[第 5 章](../../Writing/PaperB/Chinese/06_实验设计与结果分析.md)实验 4A） |
| | **`E3`** 选择性风险—覆盖校准与两级渐进告警 | 基于后验安全覆盖率 $\hat{p}_{\rm safe}(u)$ 与 $\hat{p}_0^{\rm safe}$ 提供连续可调的风险—覆盖工作点，并在超低预算（$B_{\rm sim}=12\text{—}16$）下严格解耦 `IV-a` 必报与 `IV-b` 合理避险告警 | 替代硬阈值脆性回退，直接支撑第 6.2 节（对应中文论文第 5 章）选择性风险—覆盖帕累托前沿曲线生成 | Sawarni et al. (2026, *AISTATS*, C17)；Geifman & El-Yaniv (2017, *NeurIPS*) | **极高**：后处理决策层升级，零额外微观仿真开销 |

**推荐分步验证与 TR-C 论文组合策略：** 优先落地 **`A1 + B1 + C1 + D1 + E1`** 作为论文 B 的核心完整方法（`PhysRes-Active v2`），在代码层形成四条极具 TR-C 学术说服力的受控消融轴线：① **物理底数保真度轴**（旧固定时滞点队列 vs. `B3` 有限容量排队网 vs. `B2` 双向 Ped-LTM vs. `B1` 双向回溢 Ped-CTM）；② **多保真残差共享轴**（`B6` 零底数独立 SK vs. 固定 $\rho=1$ 独立 SK vs. `C1` 跨措施自回归协同 MT-AR-SK vs. `C2`/`C3` 物理翘曲与设施合成）；③ **紧凑预算采集轴**（固定交替 Straddle/OCBA vs. `D1` 成本感知共享基线 TruVaR-CRN vs. `D2`/`D3`）；④ **安全终审与核验轴**（无校准 2 种子复核 vs. `E1` 共形风险校准定向复核，以及工况 II 上 `E2` 补盲断面—时机联合优化）。

#### 各候选创新模块的计算流程与数学细节

以下逐位点给出 15 项候选模块的输入输出契约、核心数学公式（公式独立编号为 `M1`–`M16`，不改变正文 `B1`–`B29` 编号）、标定与退化边界处理及当前实现状态（严格区分已验证实现与待接入设计规范）。

##### 4.3.1 位点 A：观测相容状态池与可辨识性构造

- **统一输入**：满足 $t^{\rm obs}(\omega) \le t^{\rm avail}(\omega) \le t_0$ 的公开观测向量 $y_m \in \mathbb{R}^{m}$、标定集历史观测与潜状态记录、预登记物理先验盒域 $[l_{\rm prior}, u_{\rm prior}] \subset \mathbb{R}^p$ 及决策时刻已发布短期客流预测区间。
- **统一输出**：连续观测相容状态池 $\mathcal{S}(\mathcal{I}_0)$（目标规模 $N_{\rm pool} = 96$）、最小残差可行点 $x^*$、最小一致性松弛因子 $\lambda^*$、生效接受半径 $R$ 及观测算子可辨识性审计报告。

1. **`A1`（默认，已实现验收：`urban_prefix_calibration.py` + `urban_compatibility.py`）多变量仿射观测算子 + 保迹收缩协方差 + 极值/LHS 凸收缩投影**
   - **步骤 1（物理坐标标准化岭回归）**：将标定集每条记录的 $p$ 维潜状态乘以该历史物理尺度向量 $s_h \in \mathbb{R}_{>0}^p$ 得物理回归矩阵 $X_{\rm phy} \in \mathbb{R}^{N_{\rm cal}\times p}$；仅对非常数维（$\operatorname{std}(X_{{\rm phy},:,j}) > 10^{-12}$）做零均值单位方差标准化构造设计矩阵 $Z = [\mathbf{1}, \tilde{X}_{\rm var}]$，以无截距惩罚岭回归（基准 $\mu_{\rm ridge} = 10^{-4}$）求解：
     $$
     \hat{\Theta} = \big(Z^\top Z + \operatorname{diag}(0, \mu_{\rm ridge}\mathbf{1})\big)^{-1} Z^\top Y_{\rm cal},
     \tag{M1}
     $$
     还原物理坐标响应矩阵 $H_{\rm phy} \in \mathbb{R}^{m_{\rm full}\times p}$ 与截距 $c_0 = \hat{\theta}_0 - H_{\rm phy}\bar{x}_{\rm phy}$。
   - **步骤 2（三项合成协方差与保迹对角收缩）**：由标定残差 $r_i = y_i - (c_0 + H_{\rm phy}x_{{\rm phy},i})$ 按历史均值估计结构偏差协方差 $\Sigma_{\rm disc}$，施加保迹对角收缩（基准 $\eta_{\rm sh} = 0.25$）：$\Sigma_{\rm disc}^{\rm sh} = (1-\eta_{\rm sh})\Sigma_{\rm disc} + \eta_{\rm sh}\operatorname{diag}(\Sigma_{\rm disc})$；按同 `(历史, 潜状态)` 重复组内残差除以自由度 $N_{\rm cal} - |G|$ 得微观波动协方差 $\Sigma_{\rm sim}$；由 $\pm 15\%$ 噪声观测创新协方差叠加半计数分辨率正则项 $0.5^2 I$ 得 $\Sigma_{\rm obs}$；总协方差 $\Sigma_{\rm tot} = \Sigma_{\rm obs} + \Sigma_{\rm disc}^{\rm sh} + \Sigma_{\rm sim}$ 对称化，并执行可辨识性门禁（有效数值秩、零敏感维数、$\operatorname{tr}(\Sigma_{\rm disc}^{\rm sh})/\operatorname{tr}(\Sigma_{\rm tot})$ 与留一法覆盖率）。
   - **步骤 3（逐历史可行盒域与白化最小残差求解）**：将先验边界与该段短期预测区间逐维取交集得 $[l_h, u_h]$（若任一维 $l_{h,j} \ge u_{h,j}$ 立即停池报错）；按该段历史基准流量尺度投影算子 $H_h = H_{\rm phy}\operatorname{diag}(s_h)$；按 $m$ 个已到报有效通道提取子阵 $\Sigma_m$ 并作 Cholesky 分解 $\Sigma_m = L_m L_m^\top$，白化为 $A = L_m^{-1}H_{h,m}$、$b = L_m^{-1}(y_m - c_{0,m})$。在归一化盒坐标 $z = (x - l_h)\oslash(u_h - l_h) \in [0, 1]^p$ 上，无额外线性约束时用信赖域反射线性最小二乘（`trf`，`tol=1e-13`），含线性约束 $Gx \le g_u$ 时用 SLSQP 并以 `trust-constr` 兜底及 Frank–Wolfe 线性规划对偶间隙校验（$\text{gap} \le 10^{-6}\max(1, \tfrac{1}{2}D_{\min}^2)$），求得最小残差可行点 $x^*$ 与 $D_{\min} = \|Ax^* - b\|_2$。
   - **步骤 4（三档松弛与射线凸收缩采样）**：令 $\tau_\alpha = \sqrt{\chi^2_{m,0.95}}$、$\lambda^* = \max(1, D_{\min}/\tau_\alpha)$；$\lambda^*=1$ 取 $R=\tau_\alpha$，$1 < \lambda^* \le 1.5$ 取 $R = 1.1\lambda^*\tau_\alpha$，$m=0$ 或 $\lambda^* > 1.5$ 记为空池。先以线性规划求 $2p$ 个极值支撑候选，随后按登记种子分批（每批 96 点、至多 4 批）拉丁超立方采样；对任一候选点 $x$，令方向 $v = x - x^*$、起点残差 $e_0 = Ax^* - b$、白化位移 $a = Av$，沿线段 $x(w) = x^* + w v$ 求最大相容步长：
     $$
     w^* = \min\!\left\{1,\ \frac{-e_0^\top a + \sqrt{(e_0^\top a)^2 + \|a\|_2^2 \max(0, R^2 - \|e_0\|_2^2)}}{\|a\|_2^2},\ \min_{i:\,(Gv)_i > 10^{-12}} \frac{\max(0, g_{u,i} - (Gx^*)_i)}{(Gv)_i}\right\},
     \tag{M2}
     $$
     保留收缩点 $x^* + w^* v$，按 $10^{-10}$ 坐标精度去重集满 96 点即止。

2. **`A2`（待接入实现）宏观正向算子驱动的两轮波次非线性历史匹配（Iterative Macro History Matching）**
   - **步骤 1（非线性前向观测算子与残差标定）**：调用位点 B 物理模型在前缀窗口 $[0, t_0]$ 上前向推演，输出预测观测向量 $\mathcal{M}_{\rm pre}(x) \in \mathbb{R}^{m_{\rm full}}$；在标定集上按非线性残差 $r_i^{\rm nl} = y_i - \mathcal{M}_{\rm pre}(x_i)$ 重新计算结构偏差协方差 $\Sigma_{\rm disc}^{\rm nl}$（施加 $\eta_{\rm sh} = 0.25$ 保迹对角收缩）与总协方差 $\Sigma_{\rm tot}^{\rm nl} = \Sigma_{\rm obs} + \Sigma_{\rm disc}^{\rm nl} + \Sigma_{\rm sim}$。
   - **步骤 2（波次 1 全局粗筛 $\text{NROY}_1$）**：在可行盒域 $[l_h, u_h]$ 内以 Sobol/LHS 生成 $M_1 = 512$ 个样本，批量计算非线性马氏不可信度：
     $$
     I_{\rm nl}(x) = \sqrt{\big(\mathcal{M}_{{\rm pre},m}(x) - y_m\big)^\top (\Sigma_{{\rm tot},m}^{\rm nl})^{-1} \big(\mathcal{M}_{{\rm pre},m}(x) - y_m\big)},
     \tag{M3}
     $$
     记最小值点为 $x^*$ 与 $D_{\min}^{\rm nl} = \min I_{\rm nl}(x)$，按与 `A1` 相同三档松弛定出接受半径 $R$（无有效观测或 $\lambda^* > 1.5$ 记为空池）；保留宽松波次集 $\mathcal{N}_1 = \{x : I_{\rm nl}(x) \le 1.25 R\}$，求其最小外接盒与主成分包络作为波次 2 加密域。
   - **步骤 3（波次 2 局部精筛 $\text{NROY}_2$ 与等距选点）**：在收缩包络内补采 $M_2 = 512$ 点，筛选满足 $I_{\rm nl}(x) \le R$ 的严格相容集 $\mathcal{N}_2$；强制保留 $\mathcal{N}_2$ 各维极值支撑点，其余名额通过归一化空间最大最小距离（Farthest-Point）贪心选满 96 点。若 $|\mathcal{N}_2| < 96$，以 `A1` 射线收缩在 $\mathcal{N}_1$ 内回退补齐并写入审计标记。全流程 1,024 次前缀推演耗时 $< 0.8\text{ s}$，零微观仿真预算。

3. **`A3`（待接入实现）面向决策分歧的轮廓边界加密采样（Profile-Wise Boundary Sampling）**
   - **步骤 1（合法接受域锁定）**：完全沿用 `A1`（或 `A2`）确定的合法接受域 $\mathcal{A} = \{x \in [l_h, u_h] : D(x) \le R\}$，绝不修改物理边界或观测容差。
   - **步骤 2（宏观决策敏感度与临界相界定位）**：在 $\mathcal{A}$ 内预生成 $M_0 = 256$ 个相容样本，批量运行位点 B 物理模型得到全措施最坏安全底数 $g_{\max}^{\rm q}(u; x)$ 与相对代价底数 $\Delta J^{\rm q}(u; x)$；提取落入宏观安全临界带（$\exists u,\ |g_{\max}^{\rm q}(u; x)| \le \Delta_{\rm crit}$）或两安全措施代价排序临界带（$|J^{\rm q}(u_a; x) - J^{\rm q}(u_b; x)| \le \Delta_J$）的候选子集 $\mathcal{C}_{\rm bnd} \subset \mathcal{A}$。
   - **步骤 3（三段配额合成 96 池）**：按固定配额组合最终 96 状态池——① $2p$ 个物理极值支撑点（经凸收缩）；② 从 $\mathcal{C}_{\rm bnd}$ 中按最大最小距离抽取至多 $N_{\rm bnd} = 24$ 个临界相界支撑点；③ 剩余 $96 - 2p - |\mathcal{C}_{\rm bnd}^{\rm sel}|$ 个池位用标准 LHS + 凸收缩均匀填充 $\mathcal{A}$，兼顾全局空间覆盖与高危反转相界分辨率。

---

##### 4.3.2 位点 B：多保真行人网络物理底数建模

- **统一输入**：相容状态 $s$（初始盲区存量、剩余驻留参数、到达脉冲与去向比例、横向倍率）、冻结三维路网几何 JSON（走廊净宽 $b_i$、长度 $L_i$、可行走面积 $A_i^{\rm cell}$、坡度折减系数 $f_i$、A/B/C 分区保护线）与措施控制时序 $u_{0:K-1}^{\rm act}$。
- **统一输出**：每组 $(s, u)$ 的逐设施连续物理安全底数向量 $g^{\rm q}(u; s) \in \mathbb{R}^{J_c}$、宏观四项等效人秒代价 $J^{\rm q}(u; s)$、设施诊断特征 $\phi_{\rm phy}(u; s)$ 及仿真前保守预筛标志。

1. **`B1`（默认，待接入实现）双向基本图与有限容量回溢行人元胞传输模型（Bidirectional Ped-CTM with Spillback）**
   - **步骤 1（几何自动元胞化）**：将每条通道按元胞长度 $\Delta L_i \in [4, 8]\text{ m}$ 离散为 $I_e$ 个一维元胞（离散步长 $\Delta t = 1\text{ s}$、自由流步速 $v_f = 1.35\text{ m/s}$，严格满足 CFL 条件 $v_f \Delta t \le \Delta L_i$）；活动停留区另设独立自愿驻留时钟池（出池时刻按剩余驻留分布提前登记，不计入拥挤或缓冲等待代价）。
   - **步骤 2（双向基本图与坡度混合折减）**：元胞 $i$ 第 $k$ 秒维护正、反向在场人数 $n_{i,k}^+, n_{i,k}^- \ge 0$，总密度 $\rho_{i,k} = (n_{i,k}^+ + n_{i,k}^-)/A_i^{\rm cell}$，双向混合度 $r_{i,k} = 2\min(n_{i,k}^+, n_{i,k}^-) / \max(n_{i,k}^+ + n_{i,k}^-, \epsilon)$。计算双向坡度折减步速与单步通行能力（$b_i$ 为元胞净宽、$f_i$ 为坡度折减系数，对齐第 2.4 节 TfL S1371 双向流上限）：
     $$
     v_{i,k} = f_i\,v_f\,(1 - \kappa_{\rm bi} r_{i,k})\left(1 - \exp\!\left[-\gamma_{\rm fd}\left(\frac{1}{\max(\rho_{i,k}, \rho_{\min})} - \frac{1}{\rho_{\rm jam}}\right)\right]\right)_+, \qquad
     q_{i,k}^{\max} = \frac{b_i f_i (50 - 10 r_{i,k})}{60}\,\Delta t,
     \tag{M4}
     $$
     其中 $\rho_{\rm jam} = 5.4\text{ 人/m}^2$，参数 $(\kappa_{\rm bi}, \gamma_{\rm fd})$ 在各场景 10 段标定集上以最小化宏观—微观队列误差标定冻结（初值 $\kappa_{\rm bi}=0.20, \gamma_{\rm fd}=1.913$）。
   - **步骤 3（有限空间发送—接收函数与回溢波传播）**：对方向 $d \in \{+, -\}$ 与有向元胞连边 $i \to j$，结合步骤 4 的分岔转向比例 $\pi_{i\to j,k}^d$（非分岔连边取 $1$），定义连边发送需求 $S_{i\to j,k}^d$、下游元胞总接收上限 $R_{j,k}^{\rm tot}$ 及双向合流按需分配的连边接收上限 $R_{i\to j,k}^d$：
     $$
     \begin{aligned}
     S_{i\to j,k}^d &= \pi_{i\to j,k}^d \min\!\left\{n_{i,k}^d \frac{v_{i,k}\Delta t}{\Delta L_i},\ q_{i,k}^{\max}\frac{n_{i,k}^d}{\max(n_{i,k}^+ + n_{i,k}^-, \epsilon)}\right\}, \\
     R_{j,k}^{\rm tot} &= \min\!\left\{\frac{w_{\rm bw}\Delta t}{\Delta L_j}\big(\rho_{\rm jam} A_j^{\rm cell} - n_{j,k}^+ - n_{j,k}^-\big)_+,\ q_{j,k}^{\max}\right\}, \qquad
     R_{i\to j,k}^d = R_{j,k}^{\rm tot}\cdot \frac{S_{i\to j,k}^d}{\max\!\big(\sum_{d'\in\{+,-\}}\sum_{i'\to j} S_{i'\to j,k}^{d'},\ \epsilon\big)},
     \end{aligned}
     \tag{M5}
     $$
     其中 $w_{\rm bw}\ (\text{m/s})$ 为反向拥挤波速（满足无量纲波速比 $\frac{w_{\rm bw}\Delta t}{\Delta L_j} \in (0, 1]$，初值 $w_{\rm bw} = 0.6\text{ m/s}$ 并在标定集校准）。耦合措施 $u$ 的受控断面放行上限 $C_{i\to j,k}^{\rm ctrl}(u)$（单向禁行置 0、波次按周期开闭切配额、借道启闭同步开关借道元胞边），实际转移流为 $y_{i\to j,k}^d = \min\{S_{i\to j,k}^d, R_{i\to j,k}^d, C_{i\to j,k}^{\rm ctrl}(u)\}$，按 $n_{i,k+1}^d = n_{i,k}^d + \sum_{h\to i} y_{h\to i,k}^d - \sum_{i\to j} y_{i\to j,k}^d$ 守恒推进（每步核验全网守恒残差 $< 10^{-7}$）。当下游瓶颈拥挤趋近 $\rho_{\rm jam}$ 时 $R_{j,k}^{\rm tot} \to 0$，队列波自然向后传递并冲出 B 类蓄客区保护线。
   - **步骤 4（拥挤感知动态分流）**：在各分岔节点 $v$ 对目的地组 $g$，按可达路径瞬时拥挤阻抗 $c_{p,k} = \sum_{i\in p} \Delta L_i / \max(v_{i,k}, 0.15)$ 计算 Logit 分流比例 $\pi_{p,k}^g = \exp(-\beta_{\rm route} c_{p,k}) / \sum_{p'} \exp(-\beta_{\rm route} c_{p',k})$（被禁行路径阻抗置 $+\infty$），再按目的地在场占比汇总为步骤 3 的元胞连边转向比例 $\pi_{i\to j,k}^d$，同时对到达门户外溢人群维护显式域外等待账本 $Q_{{\rm ext},k}$。
   - **步骤 5（持续时长底数与保守预筛）**：使用与 `facility_exceedance.py` 相同的连续滑窗统计器，直接提取 A 类 10 s 持续密度相对超量 $g_{{\rm dens},j}^{\rm q}$、A 类 15 s 低速锁死相对超量 $g_{{\rm spd},j}^{\rm q}$、A 类 60 s 双向滚动流量相对超量 $g_{{\rm flow},j}^{\rm q}$、B 类保护线外连续 5 s 越线回溢相对超量 $g_{{\rm spill},j}^{\rm q}$，以及四项宏观等效人秒代价 $J^{\rm q}(u;s)$ 与设施诊断特征向量 $\phi_{\rm phy}(u;s) = [\max r,\ \max \rho/\rho_{\max},\ \max Q_{\rm buf}/Q_{\rm nom},\ \text{改道增距比}]$。仅当在标定集上验证零误杀的保守预筛下界 $\max_j g_j^{\rm q}(u;s) > \tau_{\rm prune}$（由标定集最大负偏差加安全裕度标定）时，将措施 $u$ 提前预筛淘汰。全池 96×6 矢量化计算耗时 $< 2\text{ s}$。

2. **`B2`（待接入实现）拥挤动态选路双向行人链路传输模型（Bidirectional Ped-LTM + Logit Rerouting）**
   - **步骤 1（链路累计流曲线与双波边界）**：不剖分细元胞，直接对每条物理走廊 $e$（长 $L_e$、可行走面积 $A_e^{\rm cell}$）维护两端累计进出人数 $N_{e,{\rm in}}^d(t), N_{e,{\rm out}}^d(t)$ 及反方向在场存量 $N_e^{\bar{d}}(t) = N_{e,{\rm in}}^{\bar{d}}(t) - N_{e,{\rm out}}^{\bar{d}}(t)$。正向自由流传播时滞 $\tau_{e,f}^d = L_e / (f_e v_f(1 - \kappa_{\rm bi} r_e))$、反向拥挤波传播时滞 $\tau_{e,w} = L_e / w_{\rm bw}$，记 $q_e^{\max}(r_e) = b_e f_e(50 - 10 r_e)/60\ (\text{人/s})$，每步链路发送量与接收量由累计曲线差闭式给出：
     $$
     S_e^d(t) = \min\!\big\{\big(N_{e,{\rm in}}^d(t - \tau_{e,f}^d) - N_{e,{\rm out}}^d(t)\big)_+,\ q_e^{\max}(r_e)\Delta t\big\}, \qquad
     R_e^d(t) = \min\!\big\{\big(N_{e,{\rm out}}^d(t - \tau_{e,w}) + \rho_{\rm jam} A_e^{\rm cell} - N_{e,{\rm in}}^d(t) - N_e^{\bar{d}}(t)\big)_+,\ q_e^{\max}(r_e)\Delta t\big\}.
     \tag{M6}
     $$
   - **步骤 2（节点供给按需分配与动态 Logit 选路）**：节点按各来向需求比例公平分配下游接收上限并受控于 $C_{e_1\to e_2}^{\rm ctrl}(u)$；根据链路实时行程时间 $\hat{\tau}_e(t) = (N_{e,{\rm in}}(t) - N_{e,{\rm out}}(t)) / \max(\bar{q}_e(t), \epsilon)$ 动态更新多路径 Logit 改道分流比例，精准刻画夫子庙平江桥与上海外滩关 7 导 9 的长距动态转移。
   - **步骤 3（同构底数输出）**：由链路在场存量 $N_e(t)$ 与队列波尾长度换算平均密度、持续越限时长、B 类保护线越线量及宏观代价 $J^{\rm q}(u;s)$，输出与 `B1` 完全兼容的特征接口，全池 96×6 运行 $< 1\text{ s}$。

3. **`B3`（待接入实现）解析有限容量排队网络与堵塞传播模型（Finite-Capacity Queueing Network with Blocking）**
   - **步骤 1（分段时窗有限容量队列网）**：将推演窗口切分为等长分段（如每 $30\text{ s}$ 一段），各受控缓冲区与核心瓶颈抽象为有限容量 $K_i = \lfloor \rho_{\rm jam} A_i^{\rm cell} \rfloor$、名义服务率 $\mu_i(u) = C_i^{\rm ctrl}(u)/\Delta t$ 的单站队列，输入该段平均到达率 $\lambda_i^{(m)}$。
   - **步骤 2（堵塞后服务不动点迭代）**：通过节点转向矩阵 $p_{ij}$ 将下游满员堵塞概率 $P_j^{\rm block} = P(N_j = K_j)$ 反传至上游有效服务率 $\tilde{\mu}_i$（显式处理 $\varrho_i = 1$ 可去奇点）：
     $$
     \frac{1}{\tilde{\mu}_i} = \frac{1}{\mu_i} + \sum_j p_{ij} P_j^{\rm block} \frac{1}{\tilde{\mu}_j}, \qquad
     P_i^{\rm block} = \begin{cases} \dfrac{(1 - \varrho_i)\varrho_i^{K_i}}{1 - \varrho_i^{K_i + 1}}, & \varrho_i \neq 1, \\[6pt] \dfrac{1}{K_i + 1}, & \varrho_i = 1 \end{cases}
     \quad \big(\varrho_i = \lambda_i^{(m)} / \tilde{\mu}_i\big),
     \tag{M7}
     $$
     相邻分段以期末期望存量结转衔接，每段不动点迭代 5–10 步收敛至 $10^{-6}$。
   - **步骤 3（分位队尾与底数输出）**：由各节点稳态分布解析求得期望队长 $\mathbb{E}[N_i]$、$95\%$ 分位队列上界 $Q_i^{(0.95)}$ 与堵塞概率峰值，映射为连续物理安全底数 $g^{\rm q}(u;s)$ 与预筛上/下界，与 `B1`/`B2` 构成物理保真度阶梯对照。

---

##### 4.3.3 位点 C：跨措施/多设施物理引导在线残差代理

- **统一输入**：位点 B 全池物理底数 $(g^{\rm q}, J^{\rm q}, \phi_{\rm phy})$ 与已购原生微观对照样本 $\mathcal{D}_n = \{(s_i, u_i, \hat{g}_i, \hat{\sigma}_{g,i}^2, \widehat{\Delta J}_i, \hat{\sigma}_{\Delta J,i}^2)\}_{i=1}^n$。
- **统一输出**：全池 96×6 任意 $(u, s)$ 的后验均值 $\mu$、外推空间方差 $\sigma_{\rm sp}^2$ 与随机采样方差 $\sigma_{\rm ns}^2$（总预测方差 $\sigma^2 = \sigma_{\rm sp}^2 + \sigma_{\rm ns}^2$）。

1. **`C1`（默认，待接入实现）跨措施自回归协同随机克里金（Multi-Task Auto-Regressive Co-Kriging, MT-AR-SK）**
   - **步骤 1（自回归物理均值函数）**：代理层面向第 $j$ 项设施单次序有效超量均值 $\bar{v}_j(u; s) = \mathbb{E}_\xi[v_j(u; s, \xi)]$（相对代价 $\Delta J$ 同理；任意单次序实测 $v_j > 0$ 按式 B7 即刻确证最坏值越限 $g_j > 0$）构建带自回归缩放项 $\rho_j$ 与设施诊断特征项的物理趋势：
     $$
     v_j(u; s, \xi) = \underbrace{\rho_j\,g_j^{\rm q}(u; s) + \beta_j^\top \phi_{\rm phy}(u; s) + \alpha_{j,u}}_{\mathbf{h}_j(u, s)^\top \boldsymbol{\theta}_j} + \delta_j(u, \psi(s)) + \varepsilon_j(u, s, \xi),
     \tag{M8}
     $$
     对回归系数 $\boldsymbol{\theta}_j$ 施加物理中心先验 $\boldsymbol{\theta}_j \sim \mathcal{N}(\boldsymbol{\theta}_{j,0}, \Sigma_{\theta,j})$（其中 $\rho_{j,0} = 1, \beta_{j,0} = \mathbf{0}, \alpha_{j,0} = \mathbf{0}$），保证在线样本 $n < 4$ 时平稳锚定物理底数不发生过拟合。
   - **步骤 2（跨措施内禀协同核 ICM × ARD 状态核）**：定义联合先验协方差：
     $$
     k_j\big((u,\psi),(u',\psi')\big) = B_{u,u'}^{(j)}\cdot \sigma_{f,j}^2 \exp\!\left(-\frac{1}{2}\sum_{d=1}^p \frac{(\psi_d - \psi'_d)^2}{\ell_{j,d}^2}\right), \qquad
     B^{(j)} = (1 - \omega_{\rm icm}) I_{|\mathcal{U}|} + \omega_{\rm icm} S_{\rm mech},
     \tag{M9}
     $$
     其中 $S_{\rm mech} \succeq 0$ 为基于候选措施共享通道与机制编码（单向方向、波次断面、借道启闭）构造的正定相似度矩阵（并在标定集残差相关性上校验微调）；$\ell_{j,d}$ 与 $\sigma_{f,j}$ 在标定集由对数边缘似然预初始化，在线 $n \ge 8$ 后做有界 MAP 微调。
   - **步骤 3（异方差通用克里金闭式后验与噪声下界保护）**：记已测样本趋势矩阵为 $H_n$、联合核矩阵为 $K_n$、样本均值噪声对角阵为 $V_n = \operatorname{diag}(v_1, \dots, v_n) + 10^{-8} I$（对 $M_i \ge 2$ 重复点取经验贝叶斯下界保护 $v_i = \max(\widehat{\sigma}_i^2,\ \sigma_{{\rm seed},0}^2 / (4 M_i))$，防止两次序偶然同为零超限时方差塌缩；对 $M_i = 1$ 单次序点取标定集先验单次序方差 $v_i = \sigma_{{\rm seed},0}^2$）。令 $C_n = K_n + V_n$，结合贝叶斯先验 $\Sigma_{\theta}^{-1}$ 求系数后验估计 $\hat{\boldsymbol{\theta}} = (\Sigma_\theta^{-1} + H_n^\top C_n^{-1} H_n)^{-1}(\Sigma_\theta^{-1}\boldsymbol{\theta}_0 + H_n^\top C_n^{-1}\mathbf{y}_n)$，并计算任意预测点 $(u_*, s_*)$ 的后验均值与总方差：
     $$
     \mu_* = \mathbf{h}_*^\top \hat{\boldsymbol{\theta}} + k_*^\top C_n^{-1}(\mathbf{y}_n - H_n\hat{\boldsymbol{\theta}}), \qquad
     \sigma_*^2 = k_{**} - k_*^\top C_n^{-1} k_* + \mathbf{r}_*^\top (\Sigma_\theta^{-1} + H_n^\top C_n^{-1} H_n)^{-1} \mathbf{r}_*,
     \tag{M10}
     $$
     其中 $\mathbf{r}_* = \mathbf{h}_* - H_n^\top C_n^{-1} k_*$。在 $n \le 32$ 规模下单次 Cholesky 分解耗时 $< 0.5\text{ ms}$。

2. **`C2`（待接入实现）物理特征空间翘曲非平稳残差代理（Physics-Warped Non-Stationary SK）**
   - **步骤 1（相变临界带物理翘曲映射）**：将原潜特征 $\psi(s)$ 扩展并翘曲为物理状态嵌入向量：
     $$
     \tilde{\psi}(u, s) = \Big[\psi_{\rm norm}(s),\ \tanh\!\big(g^{\rm q}(u; s)/\kappa_g\big),\ r_{\rm mix}^{\rm q}(u; s),\ \min\!\big(1.5,\ Q_{\rm buf}^{\rm q}(u; s)/Q_{\rm nom}\big)\Big].
     \tag{M11}
     $$
     $\tanh(\cdot)$ 在容量红线 $g^{\rm q} \approx 0$ 附近梯度最大，自动拉伸临界带核距离、禁止跨拐点过度平滑，并在路网结构 OOD 变更时由新 $g^{\rm q}$ 实现零样本迁移。
   - **步骤 2（Matérn-3/2 复合核推理）**：在 $\tilde{\psi}$ 空间上用一阶不可微拐点友好的 Matérn-3/2 核替换 RBF 核，$k_{\rm warp} = B_{u,u'} \sigma_f^2(1 + \sqrt{3}\,d_{\rm M})\exp(-\sqrt{3}\,d_{\rm M})$（$d_{\rm M} = \|\Lambda^{-1}(\tilde{\psi} - \tilde{\psi}')\|_2$），后验更新完全复用式 (M10)。

3. **`C3`（待接入实现）逐设施结构化极值合成残差代理（Composite Facility-Level GP）**
   - **步骤 1（逐设施独立拟合）**：按设施越限摘要的 $J_c$ 个具名设施通道（如主坡密度、主坡低速、主坡/辅巷流量、各 B 类缓冲区回溢）分别独立运行 `C1`（或 `C2`），获得每处设施的平滑连续后验 $\mathcal{N}(\mu_j(u,s), \sigma_j^2(u,s))$。
   - **步骤 2（复合最坏裕度与设施死因归因合成）**：解析计算全设施联合安全概率与越限概率：
     $$
     P_{\rm safe}(u; s) = \prod_{j=1}^{J_c} \Phi\!\left(\frac{-\mu_j(u; s)}{\sigma_j(u; s)}\right), \qquad P_{\rm viol}(u; s) = 1 - P_{\rm safe}(u; s);
     \tag{M12}
     $$
     同步在每个 $(u, s)$ 上以 $M_{\rm mc} = 256$ 组 Sobol 准蒙特卡洛样本抽取 $(g_1^{(m)}, \dots, g_{J_c}^{(m)})$，求得 $g_{\max} = \max_j g_j$ 的复合均值、上分位数及各设施主导越限概率 $p_{{\rm cause},j}(u; s) = \frac{1}{M_{\rm mc}}\sum_m \mathbb{I}(j = \arg\max_{j'} g_{j'}^{(m)} \land g_j^{(m)} > 0)$，为位点 D 提供设施级定向探索信号。

---

##### 4.3.4 位点 D：共享基线耦合的有限预算主动搜索与算力分配

- **统一输入**：位点 C 全池后验分布、共享 $u_0$ 已购账本、当前剩余搜索预算 $B_{\rm search,rem}$（总预算 $B_{\rm sim}$ 扣去约 $25\%$ 终审预留额）与已淘汰措施集 $\mathcal{U}_{\rm rej}$。
- **统一输出**：下一最优查询元组 $q^* = (s^*, u^*, \xi^*)$，以及每步原生回执触发的提前剪枝与早停判定。

1. **`D1`（默认，待接入实现）成本感知统一决策信息价值搜索（Cost-Aware TruVaR-CRN）**
   - **步骤 1（共享基线边际成本计量）**：对任意候选查询 $q = (s, u, \xi)$，精确计入共享基线复用优惠：
     $$
     c_{\rm marg}(s, u, \xi) = \begin{cases} 1, & u = u_0 \text{ 或 } (s, u_0, \xi) \text{ 已购}, \\ 2, & u \neq u_0 \text{ 且 } (s, u_0, \xi) \text{ 未购}. \end{cases}
     \tag{M13}
     $$
   - **步骤 2（动态模糊对集合维护）**：维护两类尚未决断集合——安全模糊对 $\mathcal{M}_{\rm safe} = \{(u,s) : u \notin \mathcal{U}_{\rm rej},\ L_g(u,s) \le 0 < U_g(u,s)\}$（包含 $u_0$ 以服务工况 0 认证）与有效性/排序模糊对 $\mathcal{M}_{\rm eff} = \{(u,s) : u \notin \mathcal{U}_{\rm rej} \cup \{u_0\},\ U_g(u,s) \le 0,\ \text{启用门槛或前两名最坏后悔区间重叠}\}$。
   - **步骤 3（单步前瞻截断方差缩减闭式选点）**：将式 (M8) 中的贝叶斯趋势先验边缘化进增广先验核 $\tilde{k}((u,\psi),(u',\psi')) = k((u,\psi),(u',\psi')) + \mathbf{h}(u,s)^\top \Sigma_\theta \mathbf{h}(u',s')$，对应当前后验协方差为 $\operatorname{cov}_n(\cdot,\cdot)$。对每个可执行候选 $q$（满足 $c_{\rm marg}(q) \le B_{\rm search,rem}$，涵盖探索全新 $(s, u)$ 与向已测点追加第 $m+1$ 组独立随机次序 $\xi$ 两类动作），因样本均值是充分统计量，两类动作在单次独立观测噪声 $\tilde{v}_q = \hat{\sigma}_{\rm seed}^2(s, u)$ 下均精确服从同一秩-1 Sherman–Morrison 方差缩减公式 $\Delta\sigma^2(u', s' \mid q) = \operatorname{cov}_n^2\big((u',s'), q\big) / (\sigma_n^2(q) + \tilde{v}_q)$，选取单位边际成本信息价值最高者：
     $$
     q^* = \arg\max_{q:\, c_{\rm marg}(q) \le B_{\rm search,rem}} \frac{\sum_{(u',s')\in \mathcal{M}_{\rm safe}} w_{\rm s}\,\Delta\sigma_g^2(u',s' \mid q) + \sum_{(u',s')\in \mathcal{M}_{\rm eff}} w_{\rm e}\,\Delta\sigma_{\Delta J}^2(u',s' \mid q)}{c_{\rm marg}(q)},
     \tag{M14}
     $$
     基准权重 $w_{\rm s} : w_{\rm e} = 4 : 1$（安全证伪优先，安全清晰后自然转向代价排序区分）。
   - **步骤 4（反例早停与预算移交）**：购买 $q^*$ 后若任意非常规措施在真实微观仿真中检出有效硬越限（符合式 B7 持续判据），立即将其移入 $\mathcal{U}_{\rm rej}$ 停止后续全域投算；若 $\mathcal{M}_{\rm safe} \cup \mathcal{M}_{\rm eff} = \emptyset$ 或 $B_{\rm search,rem} = 0$，立即终止搜索并将剩余全部预算移交位点 E 终审。

2. **`D2`（待接入实现）稀缺反例证伪优先 + 最坏后悔双阶段采集（Risk-First Falsification + Minimax-Regret Two-Phase）**
   - **步骤 1（阶段 1：证伪优先剪枝）**：在搜索预算前 $70\%$（或直至所有未淘汰措施全池越限概率最大值 $< 0.05$），按单位成本越限检出概率最大化选点：$q^* = \arg\max_{s, u \notin \mathcal{U}_{\rm rej}} P_{\rm viol}(u; s) / c_{\rm marg}(s, u, \xi)$，检出越限即刻剪枝并释放后续算力，专为高稀缺反例（5%–15%）压低 $\mathrm{QFC}$。
   - **步骤 2（阶段 2：工况 III 最坏后悔排序区分）**：当存留安全措施 $|\mathcal{U}_{\rm surv}| \ge 2$ 时，计算各存留措施的最坏后悔上界 $\overline{R}(u) = \max_s [U_J(u,s) - \min_{v \in \mathcal{U}_{\rm feas}(s)} L_J(v,s)]$，锁定当前最坏后悔前两名措施 $u^{(1)}, u^{(2)}$，以 $s^* = \arg\max_s \sigma_{\Delta J}(u^{(1)} - u^{(2)}; s) / c_{\rm marg}$ 精准分配剩余搜索次数。

3. **`D3`（待接入实现）最坏次序感知自适应序贯 CRN 分配（Worst-Seed-Aware Sequential CRN）**
   - **步骤 1（单次序快速起步）**：首次访问新 $(s, u)$ 仅跑 $m = 1$ 组对齐随机次序 $\xi^{(0)}$。若单次序即检出有效硬越限（$g(u; s, \xi^{(0)}) > 0$），因多随机最坏值必 $> 0$，直接确证反例淘汰，节省 $50\%$ 证伪查询。
   - **步骤 2（红线临界带按需扩增 $m: 1 \to 2 \to 3$）**：设定边界带宽 $\tau_{\rm border} = 2.0\,\sigma_{\rm seed,0}$（由标定集同状态跨次序安全裕度标准差确定）。仅当某已测点单次序安全但落入临界带（$-\tau_{\rm border} < g \le 0$）时，将追加第 $m+1$ 组次序的动作纳入候选池，并按期望最坏值翻越红线概率 $\mathbb{P}(\max_{r \le m+1} g^{(r)} > 0) / c_{\rm marg}$ 与新点探索统一竞争；远离红线的深安全点保持 $m=1$。

---

##### 4.3.5 位点 E：有限样本统计终审与条件化现场核验交付

- **统一输入**：搜索结束后的全池后验分布与已购原生样本、预留独立终审预算（约 $25\%$）、标定集留出误差集合及预登记候选补盲断面库 $\mathcal{C}_{\rm aux}$。
- **统一输出**：最终执行动作 $a_\ell \in \mathcal{U}$、各设施最坏安全余量、条件化现场核验规则（断面 $c^*$、截止时刻 $t_0+\Delta t^*$、物理阈值 $\theta^*$）及双口径超载告警标识 $z_{\rm alert} \in \{0, 1\}$。

1. **`E1`（默认，定向复核骨架已实现：`targeted_confirmation.py`，共形风险校准层待接入）加权共形风险校准 + 前排临界定向微观复核**
   - **步骤 1（标定集加权共形风险分位数校准）**：在各场景 10 段标定集的独立原生留出样本上，计算搜索结束时代理预测对未测状态的标准化单侧非一致性分数 $e_i^{\rm safe} = (g_{\rm true,i} - \mu_{g,i}) / \max(\sigma_{g,i}, \epsilon_s)$ 与 $e_i^{\rm cost} = (\Delta J_{\rm true,i} - \mu_{\Delta J,i}) / \max(\sigma_{\Delta J,i}, \epsilon_c)$；赋予与当前测试工况相容特征距离相关的归一化密度比权重 $\tilde{w}_i = w_i / (\sum_{k=1}^{N_{\rm cal}} w_k + w_{\rm test})$（同分布场景内取均匀权重 $w_i \equiv 1$ 退化为标准有限样本 $\lceil (N_{\rm cal}+1)(1-\alpha_{\rm cal})\rceil / N_{\rm cal}$ 分位，分布外路网或高负荷漂移时按特征核相似度加权），通过共形风险控制（CRC）在标定集选定控制决策级未核验越限风险 $\le \alpha_{\rm risk}$ 的加权分位数 $\hat{q}_{\rm safe} = \inf\{q : \sum_{i=1}^{N_{\rm cal}} \tilde{w}_i \mathbb{I}(e_i^{\rm safe} \le q) \ge 1 - \alpha_{\rm cal}\}$（$\hat{q}_{\rm cost}, \hat{q}_{\rm low}$ 同理），生成无分布假设校准全池界：
     $$
     \hat{g}^{\rm conf}(u; s) = \mu_g(u; s) + \hat{q}_{\rm safe}\,\sigma_g(u; s), \qquad
     \hat{g}_{\rm low}^{\rm conf}(u; s) = \mu_g(u; s) - \hat{q}_{\rm low}\,\sigma_g(u; s), \qquad
     \widehat{\Delta J}^{\rm conf}(u; s) = \mu_{\Delta J}(u; s) + \hat{q}_{\rm cost}\,\sigma_{\Delta J}(u; s).
     \tag{M15}
     $$
   - **步骤 2（非常规措施前排临界定向独立微观复核）**：筛选全池共形安全且有效的候选措施集合 $\mathcal{U}_{\rm cand} = \{u \neq u_0 : \forall s,\ \hat{g}^{\rm conf}(u;s) \le 0 \land (\hat{g}_{\rm low}^{\rm conf}(u_0;s) > 0 \lor \widehat{\Delta J}^{\rm conf}(u;s) < -\delta_{\rm act}(u))\}$，按共形最坏后悔上界升序遍历；对候选 $u$ 选取按 $(\hat{g}^{\rm conf}(u;s), \widehat{\Delta J}^{\rm conf}(u;s))$ 降序排列的前 $K_{\rm cert} = 2\text{—}3$ 个最高危临界情景，用 **2 组未参与搜索的独立新随机次序**执行真实 MassMotion 平行对照复核，全部通过（2 次序均 $g \le 0$、物理生效且满足安全救回或净省超 $\delta_{\rm act}(u)$）即交付该方案与实测/共形最坏安全余量。
   - **步骤 3（维持现状安全主动认证与双口径超载告警闭环）**：若无非常规措施通过复核，按三分支收口——① 若全池 $\hat{g}^{\rm conf}(u_0; s) \le 0$，将剩余终审预算投向 $u_0$ 共形风险最高的前 $K_{\rm cert}$ 个情景执行独立微观复核，全通则交付**维持现状全域安全认证（工况 0）**；② 否则若共形局部有效覆盖率 $\hat{\rho}_{\max}^{\rm conf} \ge \tau_{\rm cond} = 0.20$，转入工况 II 输出带核验阈值预备方案（由 `E2` 给出具体断面与时机）；③ 否则若 $\hat{\rho}_{\max}^{\rm conf} < \tau_{\rm cond}$，对全池“最乐观”的前 $K_{\rm cert}$ 个 $(s, u)$ 单元（$\hat{g}_{\rm low}^{\rm conf}$ 最小者）执行独立反证复核，确认仍越限即签发超载告警 $z_{\rm alert} = 1$（覆盖工况 IV-a 必报与 IV-b 合理避险），域内保持 $u_0$ 并提示启动域外跨区截流。

2. **`E2`（待接入实现）核验断面选点与等待时机联合优化（VOI-Optimal Field Verification Rule Synthesis）**
   - **步骤 1（核验断面×等待时机联合回放表）**：针对工况 II 任务，遍历预登记补盲断面集 $\mathcal{C}_{\rm aux}$ 与等待延迟 $\Delta t_{\rm wait} \in \{0, 10, 20, 40\}\text{ s}$，从相容池 96 态常规回放提取截至 $t_0 + \Delta t_{\rm wait} - \tau_{\rm delay}$ 的短时序观测量 $z_c(s; \Delta t)$（如最近 5 帧人数均值与过线累计量），同时评估推迟至 $t_0 + \Delta t_{\rm wait}$ 部署措施 $u$ 后的有效情景集 $\Omega_u(\Delta t)$（显式扣除等待期延误与控流窗口缩短造成的失效损失）。
   - **步骤 2（抗 $\pm 15\%$ 噪声的低维单调核验规则反推）**：在特征轴上搜索 1–2 维单调物理阈值规则 $R_\theta(z_c) = \mathbb{I}(\varsigma_1 z_{c,1} \le \varsigma_1 \theta_1 \land \varsigma_2 z_{c,2} \le \varsigma_2 \theta_2)$（方向号 $\varsigma_k \in \{-1, +1\}$ 由特征与有效性的单调相关性定号），以最坏 $\pm 15\%$ 相对计数误差包络 $\tilde{z}_c \in [0.85 z_c, 1.15 z_c]$ 强制约束抗噪触发纯度 $\mathbb{P}(s \in \Omega_u(\Delta t) \mid \exists \tilde{z}_c,\ R_\theta(\tilde{z}_c) = 1) \ge 1 - \alpha_{\rm ver}$（默认 $\alpha_{\rm ver} = 0.05$）且触发覆盖率 $\ge \tau_{\rm cond}$，求解期望条件净价值最优组合：
     $$
     (c^*, \Delta t^*, u^*, \theta^*) = \arg\max_{c, \Delta t, u, \theta} \frac{1}{|\mathcal{S}|} \sum_{s \in \mathcal{S}} R_\theta\big(z_c(s; \Delta t)\big) \cdot \Big(J(u_0; s) - J(u_{\Delta t}; s) + w_{\rm res}\,\mathbb{I}_{\rm rescue}(u_{\Delta t}; s)\Big),
     \tag{M16}
     $$
     其中 $w_{\rm res} > 0$ 为安全救回优先加权系数；交付具备明确补盲点位 $c^*$、最晚核验时刻 $t_0 + \Delta t^*$、物理读数阈值 $\theta^*$ 与触发后措施 $u^*$ 的现场预备指令；若全部 $(c, \Delta t)$ 在抗噪纯度约束下均无解，则诚实回退至维持现状或合理避险告警。

3. **`E3`（待接入实现）选择性风险—覆盖校准与两级渐进告警（Hierarchical Safe-Abstention & Dual-Alert Decision Rule）**
   - **步骤 1（后验概率覆盖聚合）**：利用位点 C 校准后验计算全池后验可采用率 $\hat{p}_{\rm elig}(u) = \frac{1}{N_{\rm pool}}\sum_s \mathbb{P}(u \in \mathcal{U}_{\rm elig}(s))$、后验现状安全率 $\hat{p}_0^{\rm safe} = \frac{1}{N_{\rm pool}}\sum_s \mathbb{P}(u_0 \in \mathcal{U}_{\rm feas}(s))$ 与全措施越限后验率 $\hat{p}_{\rm none} = \frac{1}{N_{\rm pool}}\sum_s \mathbb{P}(\mathcal{U}_{\rm feas}(s) = \emptyset)$。
   - **步骤 2（连续保守工作点与两级渐进告警）**：以连续保守系数 $\kappa \in [0.5, 3.5]$ 映射容错门槛 $\epsilon(\kappa)$（连续扫描即得第 6.2 节与中文论文第 5 章选择性 Risk–Coverage 帕累托前沿）：当 $\max_u \hat{p}_{\rm elig}(u) \ge 1 - \epsilon(\kappa)$ 且通过前排独立复核时推荐最优措施；否则若 $\hat{p}_0^{\rm safe} \ge 1 - \epsilon_0(\kappa)$ 认证维持现状安全；否则若 $\max_u \hat{p}_{\rm elig}(u) < \tau_{\rm cond}$，按两级渐进告警输出——$\hat{p}_{\rm none} \ge 1 - \epsilon_{\rm hi}$ 输出**一级确定超载告警（对应工况 IV-a 必报）**，$\hat{p}_{\rm none} < 1 - \epsilon_{\rm hi}$ 输出**二级避险超载告警（对应工况 IV-b 合理避险）**，两者均置 $z_{\rm alert} = 1$ 并附置信分级供指挥端分级响应。

---

## 5. 机制推演简化算例：入口刚性限流与内部状态不确定性

本节采用一组单通道—双接收区简化教学算例（沿用早期 7 号通道概念记号，具体人数、容量与比例仅为阐释四类内部状态机理的解析设定，不代表第 6 节新版五开放场景实跑配置）直观呈现第 3—4 节的物理规律。设待保护平台段为 $R$、邻接可分流接收段为 $R'$、入口上游等待队列为 $Q$，推演时长 $T = 3\text{ min}$，全部相容情景均匹配决策前多相机监控（式 B2）。

### 5.1 算例一：游客剩余驻留时长未知，但限流少进人数完全一致

设平台段 $R$ 当前有 $100$ 人，两情景历史观测一致但场内游客剩余停留未知：情景甲未来 $3\text{ min}$ 仅走 $20$ 人，情景乙走 $50$ 人；无新管控时均新进 $60$ 人。按人数守恒：

$$
N_R(T) = N_R(0) + I_R(T) - O_R(T), \qquad T = 3\text{ min},
\tag{B22}
$$

评估“未来 $3\text{ min}$ 累计少放进 $30$ 人”的限流措施（不改变在场游客离开节奏）：

| $T=3\text{ min}$ 期末人数 | 情景甲（场内久留） | 情景乙（场内快走） |
| --- | --- | --- |
| **维持现状**（放进 60 人） | $100 + 60 - 20 = 140$ 人 | $100 + 60 - 50 = 110$ 人 |
| **执行入口限流**（放进 30 人） | $100 + 30 - 20 = 110$ 人 | $100 + 30 - 50 = 80$ 人 |
| **同情景对比人数变化** | **$-30$ 人** | **$-30$ 人** |

绝对人数预测跨度达 $[110, 140]$ 人，但未知驻留时长在同情景配对作差中精确抵消，净削减恒为 $30$ 人。

### 5.2 算例二：行人目的地/流向意图未知，触发轻度限流的安全达标反转

设未来 $3\text{ min}$ 将有 $60$ 人抵达分叉口并按未知目的地比例 $\alpha_R \in [0.4, 0.8]$ 进入 $R$（其余去往 $R'$）。不含这 $60$ 人时 $R$ 与 $R'$ 期末留存分别为 $105$ 人与 $70$ 人，安全上限为 $N_{R,\max} = 130$ 人与 $N_{R',\max} = 110$ 人。维持现状 $u_0$ 下：

$$
N_R^{u_0}(T) = 105 + 60\alpha_R \in [129, 153], \qquad N_{R'}^{u_0}(T) = 70 + 60(1 - \alpha_R) \in [82, 106].
\tag{B23}
$$

若实施轻度限流 $u_{\rm gate}$ 累计少放行 $15$ 人（放进 $45$ 人、暂留 $15$ 人）：

$$
N_R^{u_{\rm gate}}(T) = 105 + 45\alpha_R, \qquad N_{R'}^{u_{\rm gate}}(T) = 70 + 45(1 - \alpha_R).
\tag{B24}
$$

均衡流向（$\alpha_R = 0.5$）下 $N_R \approx 128 \le 130$ 达标，但集中去向 $R$（$\alpha_R = 0.8$）下 $N_R = 141 > 130$ 依然越限，故 $u_{\rm gate} \notin \mathcal{U}_{\rm univ}^{\rm int}$。

### 5.3 算例三：在未知目的地意图与上游容量双约束下求解安全可行限流区间

考察累计少放行 $n_{\rm hold} \in \{0, 1, \dots, 60\}$ 人的刚性限流族 $u_{n_{\rm hold}}$（设维持现状上游期末排 $30$ 人、保护线上限 $Q_{\max} = 65$ 人），三处期末总人数严格守恒（恒为 $265$ 人）：

$$
N_R^{u_{n_{\rm hold}}}(T) = 105 + (60 - n_{\rm hold})\alpha_R, \qquad
N_{R'}^{u_{n_{\rm hold}}}(T) = 70 + (60 - n_{\rm hold})(1 - \alpha_R), \qquad
Q^{u_{n_{\rm hold}}}(T) = 30 + n_{\rm hold}.
\tag{B25}
$$

按各区最不利目的地意图检查硬红线：

$$
\max_{\alpha_R} N_R = 153 - 0.8n_{\rm hold} \le 130 \implies n_{\rm hold} \ge 29, \qquad
\max_{\alpha_R} N_{R'} = 106 - 0.6n_{\rm hold} \le 110, \qquad
Q = 30 + n_{\rm hold} \le 65 \implies n_{\rm hold} \le 35.
\tag{B26}
$$

联立得到跨全相容目的地意图均安全达标的限流区间：

$$
n_{\rm hold} \in \{29, 30, \dots, 35\}.
\tag{B27}
$$

### 5.4 算例四：上游盲区排队上界未知时导出可现场核实的启用阈值

若维持现状上游期末排队基准存在不确定性，相容上界为 $\overline{Q}_{\rm base}$，则存在共同安全解的充要条件为：

$$
29 \le n_{\rm hold} \le \min\big\{ 60,\ 65 - \overline{Q}_{\rm base} \big\} \quad \Longleftrightarrow \quad \overline{Q}_{\rm base} \le 36.
\tag{B28}
$$

若监控确认 $\overline{Q}_{\rm base} \le 36$ 人，直接推荐区间 $[29, 65 - \overline{Q}_{\rm base}]$；若上游盲区可能使 $\overline{Q}_{\rm base}$ 逼近 $42$ 人，则输出带现场核验阈值的预备方案（确认排队趋势 $\le 36$ 人时启用）或触发超载告警联动远端截流。

---

## 6. 实验验证设计与评价体系

### 6.1 五类开放空间基准、双轨情景库与七类同预算对比基准

实验基于 Oasys MassMotion 11.0 统一构建**五类空间拓扑互补的城市开放空间与景区三维基准（模式 B）**，全部遵循自然选路、A/B/C 三类风险分区、全网严格守恒、统一 $|\mathcal{U}| = 6$ 项现实刚性措施（含 $u_0$）及 pre-crush 工程伦理边界（完整场景几何、措施参数与轨迹审计见[附录1](../../Writing/PaperB/Chinese/附录1_实验场景说明.md)与[开放场景准入规范](../specs/2026-12-04_论文B开放场景构建与实验准入验收规范.md)）：

1. **首尔梨泰院坡巷**：陡坡主巷双向对冲与西/东双辅巷绕行闭环（$t_0=180\text{ s}$，$T_{\rm ctrl}=360\text{ s}$，主评价窗 $[180, 1080]\text{ s}$，清场核验 $1260\text{ s}$）；
2. **香港中环兰桂坊**：斜坡环状开放街区（德己立街 $6.44^\circ$ 斜坡、L 形环路、支巷封堵与威灵顿街潮水放行及外围封路扩容）；
3. **南京夫子庙—内秦淮河**：跨河双古桥历史街区环网（文德桥、文源桥分向/全单向与外围平江桥长距闭合绕行及三牌坊蓄客）；
4. **上海外滩 4—9 号三维滨水路网**：多层平台（F—K 区 $5\text{ m}$ 细网格）与 4—9 号立体梯坡（含和平南楼波次、中山/南京路口南进北出与绿灯多放双侧反转、以及关 7 导 9 南北均衡与金牛广场 9 号蛇形蓄客，主评价窗 $600\text{ s}$）；
5. **青岚峡窄桥景区**：双路径户外环线景区（低位窄桥与常开高位返程栈道并存，单向环游叠加入口广场两档波次限流，主评价窗 $540\text{—}600\text{ s}$，清场核验 $900\text{ s}$）。

**双轨情景库与三层随机流隔离：** 单场景标定集与样本外验证集按历史族完全物理隔离，且两轨分母严格分离、互不混并：
- **轨道 A（自然负荷分层主基准库）**：仅按决策截点前可观测物理来流负荷分层无放回整段抽取，质检合格全量入库（零扔题、消除按结果筛选引入的选择偏差）；单场景规模为**标定 10 段 + 样本外验证 24 段**，五场景合计 **50 标定 + 120 验证**。每段验证历史在 1 个独立隐藏真值状态 × 6 项措施 × 5 组未参与搜索与认证的新随机次序上评价，合计 **600 个样本外评估实例与 3,600 个评价分支**。
- **轨道 B（宏观预筛机理压力子库）**：独立登记、独立计分，先由宏观守恒队列包络模型预筛稀缺机理区（5%–15% 高稀缺反例、工况 III 排序反转与最坏后悔分歧、工况 II 独立核验解耦、中心态诱骗反转与限流 $(c,T)$ 边界），再对命中候选投入微观认证并完整记录漏斗统计。
- **专项扩展试验**：两类开放空间路网结构变更分布外（OOD）测试库（首尔梨泰院西侧绕行巷临时封闭 12 段、上海外滩局部跨层通道结构变更 12 段）、双观测噪声条件（$0\%$ 与 $\pm 15\%$ 零均值相关高斯—泊松混合噪声，灵敏度扩展至 $10\%\text{—}25\%$ 与单机位离线）、以及 `A+B` 联合初态接口对照实验。

**七类同预算对比基准（`B1`—`B7`）与共享基线计费规则：** 所有参评方法输入相同的非预见信息集 $\mathcal{I}_0$、相同的 `S0` 相容池与候选措施库 $\mathcal{U}$，标准在线预算为 $B_{\rm sim} = 32$ 次（扫描 $\{12, 16, 24, 32, 48, 64, 96\}$），同任务内共享同一 $(s, \xi)$ 的 $u_0$ 基线仿真仅首次运行计 1 次费：
1. `B1 Smoothed-Feedback`：多断面指数平滑与迟滞反馈控制（在线仿真 $0$ 次，标定集寻优阈值）；
2. `B2 Macro-RMPC`：含时滞守恒网络宏观鲁棒预测控制（在线微观仿真 $0$ 次，遍历 96 × 6 宏观推演）；
3. `B3 MAP-CRN`：多相机同化最大后验单点配对优化（全预算用于中心态 $\hat{s}_{\rm MAP}$ 多重复降噪）；
4. `B4 CVaR-SAA`：空间填充拉丁超立方抽样配对与 $\mathrm{CVaR}_{0.85}$ 随机规划；
5. `B5 Pretrained-DeepEns`：标定集 $1,200$ 次离线仿真预训练的 5 成员深度集成 + 在线预算微调 UCB；
6. `B6 Pure-cBO/SK`：无守恒预筛与物理底数的纯黑盒随机克里金 + 主动选点 + 独立微观复核；
7. `B7 cOCBA-CRN`：固定初始抽样池上的受约束 OCBA 重复分配 + 独立微观复核；
8. `Ours (PhysRes-Active)`：本文守恒预筛 + 队列物理底数 + 在线 SK 残差 + 主动高危补点 + 边界 OCBA + 前排临界独立微观复核与 $u_0$ 认证，并与维持现状 $u_0$ 及事后全知上界 `Omniscient Oracle` 对照。

### 6.2 三维度六组闭环评价指标与双口径告警体系

在单场景 $N_{\rm task} = 24$（五场景合计 $120$ 题）独立样本外验证任务上，每题先在 $5$ 组新随机次序上逐次按持续性红线判设施安全（任一次有效越限即判越限并记录 $k/5$），再对 $5$ 组综合代价取均值得到 $J_\ell^{\rm ref}(v)$，统一计算以下三维度六组闭环指标（与 `urban_oracle_v2.py` 和正文表 5-3 完全一致）：

$$
\begin{aligned}
\mathrm{AIAR} &= \frac{1}{N_{\rm task}} \sum_{\ell=1}^{N_{\rm task}} \mathbb{I}(a_\ell \neq u_{0,\ell}) \cdot \mathbb{I}\!\Big(\text{空间越限} \lor \big(\Delta J_\ell^{\rm ref}(a_\ell) > \varepsilon_{\rm loss} \land \neg E_{\rm rescue}(\ell)\big)\Big), \\
\mathrm{SEAR} &= \frac{1}{|\mathcal{T}_{\rm feas}|} \sum_{\ell \in \mathcal{T}_{\rm feas}} \mathbb{I}_{\rm eff}(\ell) \cdot \mathbb{I}\!\Big(a_\ell \text{安全} \land \big(u_{0,\ell}\text{越限} \lor J_\ell^{\rm ref}(u_{0,\ell}) - J_\ell^{\rm ref}(a_\ell) > \delta_{\rm act}(a_\ell)\big)\Big), \\
\mathrm{RDR}_{\rm agg} &= \frac{\sum_{\ell=1}^{N_{\rm task}}\big(J_\ell^{\rm ref}(u_{0,\ell}) - J_\ell^{\rm ref}(a_\ell)\big)}{\sum_{\ell=1}^{N_{\rm task}} J_\ell^{\rm ref}(u_{0,\ell})}, \qquad
\mathrm{Regret}_\ell = J_\ell^{\rm ref}(a_\ell) - \min_{v \in \mathcal{U}_{\rm feas}(s_\ell^*)} J_\ell^{\rm ref}(v)\quad \big(a_\ell \in \mathcal{U}_{\rm feas}(s_\ell^*)\big).
\end{aligned}
\tag{B29}
$$

1. **主动干预不良率（$\mathrm{AIAR}$）与全局空间越限率（$\mathrm{SVR}$）**：全任务分母，明确**安全救回豁免**（当 $u_0$ 已发生硬空间越限而干预成功消除越限时，合法绕行与蓄客附加人秒不计为纯服务恶化不良），拆列空间越限与纯服务恶化分项并同步报指派率与物理生效率；
2. **超限严重度（$\mathrm{WES}, \mathrm{WES}_{95}$）**：严格对齐 A 类 $10\text{ s}/15\text{ s}/60\text{ s}$ 与 B 类连续 $\ge 5.0\text{ s}$ 且 $\ge 3$ 人持续回溢判据，无有效事件记 $0\%$，保存 10 字段逐设施结构化越限摘要；
3. **安全有效干预率（$\mathrm{SEAR}$）与双口径超载告警**：物理后果层主报机会子集（工况 I 与 III）命中率 $\mathrm{SEAR}$，辅报全任务命中率及工况 0 维持现状安全认证率与过度干预率 $\mathrm{OIR}$；信息一致决策层对照全池完备六类工况基于 $z_{\rm alert}(\ell)$ 分报 **IV-a 必报超载召回率 $\mathrm{Rec}_{\rm IVa}$**、**IV-b 合理避险告警率 $\mathrm{Alert}_{\rm IVb}$（不计为误报）** 与 **0/I/III 真实误报率 $\mathrm{FAR}_{0,\mathrm{I},\mathrm{III}}$**；
4. **净节省代价与总量削减率（$-\overline{\Delta J^{\rm ref}}, \mathrm{RDR}_{\rm agg}$）**：主报每题平均净节省等效人秒与总量削减率，避免轻负荷极小分母扭曲逐题百分比均值；
5. **可行选择最优后悔（$\mathrm{Regret}, \mathrm{NPR}$）**：仅在全知安全可行集非空且所选动作安全时计算，前置报安全失败数、空可行集数与可评分覆盖率，方法间比较同步报共同可评分集配对差；
6. **首次反例检出消耗与决策耗时（$\mathrm{QFC}, T_{\rm wall}$）**：按微观仿真调用顺序记录首次检出反例次数，预算耗尽未检出者作右删失处理并同步报检出比例，同时记录实耗总次数与墙钟耗时。

---

## 7. 预期贡献定位、业务部署与准入实施路线

### 7.1 预期贡献与适用边界

1. **行人内部状态抵消与容量反转判别机理：** 建立连接 A/B/C 三类功能空间、不可辨识内部状态、五类刚性管控措施与网络化人数守恒的同批客流平行对照模型（式 B4—B12），厘清背景状态抵消条件与触发上下游容量反转的临界机理，导出耦合上下游缓冲容量的限流强度—持续时长可行包络。
2. **有限仿真预算下的物理引导残差搜索与定向独立复核方法：** 提出融合守恒预筛、含时滞队列物理底数、在线小样本随机克里金微观残差学习、越限反例提前终止、主动高危补点、边界 OCBA 加密与前排临界独立随机复核（含 $u_0$ 安全认证分支）的求解算法（式 B17—B21），兼顾高稀缺反例检出效率与路网结构变更分布外泛化能力。
3. **完备工况分层交付体系与五开放空间双轨实证基准：** 确立含安全救回豁免与动作专属启用门槛的分层决策模型（式 B13—B16）及完备互斥六类工况与双轨情景库验证协议，交付具体可落地的现场指挥参数、安全余量、现场核验阈值或超载告警，并客观界定常规低负荷与高负荷临界区的方法适用边界。

### 7.2 三类现实业务部署形态

| 业务场景 | 输入内容 | 输出交付 | 使用方式 |
| --- | --- | --- | --- |
| **重大活动前预案压力审查** | 三维场地几何、A/B/C 风险分区红线、上游预测来流误差带、候选刚性预案库与警力编制 | 各预案安全可行的强度—时长包络、上下游回溢风险点、反例条件与次生转移评估 | 离线推演审查 |
| **现场人工指挥决策辅助** | 局部公开相机观测、标定仿射观测算子与 `S0` 相容池、现行措施与候选调整方案 | 管控点位、措施方向与参数、最坏安全余量、维持现状安全认证或现场核验物理阈值 | 在线辅助、人工拍板 |
| **上层优化器 / Agent 安全校核** | 规则库、优化算法或决策智能体提交的候选管控指令 | 拦截在盲区存量、不利流向意图或既有排队下触发硬越限的高危指令，或在不可救时触发超载告警 | 嵌入统一代码框架 |

### 7.3 标准数据留存与六道准入实施路线

全部实验通过 `crowd-control plan / register / run / evaluate / verify` 统一入口执行（详见[ABC统一代码框架与模块架构](ABC统一代码框架与模块架构.md)），单次运行完整落盘生效配置、代码与模型 SHA-256、三层独立随机种子流、观测算子可辨识性审计、逐设施结构化越限摘要、预算计费账本及双口径评分校验清单。每个开放空间场景在正式主实验前严格依次通过六道硬性准入闸门（详见[开放场景准入验收规范](../specs/2026-12-04_论文B开放场景构建与实验准入验收规范.md)）：
1. **Gate 0（几何冻结与拓扑连通）**：冻结三维步行面工程与几何 JSON 哈希，核验封闭通道穿越为零与绕行全线贯通；
2. **Gate 1（自然选路与全域守恒）**：验证无硬编码路径、常规双向对冲自然浮现、自愿驻留与受阻排队剥离、逐帧守恒残差为零；
3. **Gate 2（措施物理生效与可救治带宽）**：完成全部 6 项措施逐帧轨迹生效审计、无严格占优及双侧安全/排序反转预检、以及标定可救治带宽核验；
4. **Gate 3（三类风险分区与六组指标压测）**：冻结本场景 A/B/C 红线与完整消散评价窗，压测五次序统一聚合与安全救回豁免等指标防畸变口径；
5. **Gate 4（观测算子可辨识性与双轨情景库构建）**：通过观测响应矩阵有效秩与协方差校准门禁，分别构建独立隔离的轨道 A 自然分层主库与轨道 B 宏观预筛机理压力子库；
6. **Gate 5（防泄漏隔离、低预算终审预跑与算力合规）**：核验三层随机流隔离、低预算 $B_{\rm sim}=32$ 定向复核非全零推荐、同历史一致仿真线程数、OSM 署名与伦理口径同步。

---

## 8. 关键理论问答（QA）

### Q1：常规仿真同样可在单个估计情景 $\hat{s}$ 上作差 $J(u;\hat{s}) - J(u_0;\hat{s})$，第 3.1 节“同情景对比下可抵消内部状态”的理论优越性体现在哪里？

常规单点同化隐含假定全部未知内部状态均在作差中抵消，而跨情景非配对区间对比又把可抵消的背景不确定性混入判别。第 3.1 节（式 B8）将三类范式置于同一数学框架下：

| 做法 | 数学形式 | 对可抵消背景状态的处理 | 对触发容量反转关键状态的处理 | 导致的业务后果 |
| --- | --- | --- | --- | --- |
| **① 单点同化仿真**（仅选中心态 $\hat{s}_{\rm MAP}$） | $J(u;\hat{s}) - J(u_0;\hat{s})$ | 仅在 $\hat{s}$ 处抵消 | **完全盲视**（真实潜状态 $s^* \ne \hat{s}$ 推过容量红线时结论直接翻转） | **主动干预不良率（$\mathrm{AIAR}$）高**：在中心态诱骗工况下误推引发回溢或高密越限 |
| **② 跨情景非配对稳健**（式 B8 右端） | $\sup_s J(u;s) - \inf_s J(u_0;s)$ | **未能抵消**（背景未知量撑宽绝对区间造成严重重叠） | 能覆盖最坏情景 | **过度保守、$\mathrm{SEAR}$ 极低**：即便存在安全减负措施也因区间重叠频繁放弃 |
| **③ 论文 B：全相容集同情景配对**（式 B8 左端） | 逐情景检验式 (B14) 并跨全池求交集 $\mathcal{U}_{\rm univ}^{\rm int}$ | **在每个 $s$ 内部精确抵消**无关背景波动 | **跨全相容池搜寻**触发持续性硬约束越限与排序反转的高危边界 | **兼顾低 $\mathrm{AIAR}$、低 $\mathrm{OIR}$ 与高 $\mathrm{SEAR}$** |

### Q2：为何要在式 (B14) 与 $\mathrm{AIAR} / \mathrm{SEAR}$ 中引入“安全救回豁免”，并将工况 IV 拆分为 `IV-a` 与 `IV-b`？

1. **安全救回豁免的物理必要性：** 当维持现状 $u_0$ 在高负荷下已触发 A 类核心保护区持续高密或低速锁死时，非常规措施（如单向改道绕行或平地蓄客波次放行）通过合法绕行与有序等候成功消除了硬安全越限，此时绕行附加步行或等候人秒可能使 $J(u; s) > J(u_0; s)$。若不设安全救回豁免而机械要求 $\Delta J \le \varepsilon_{\rm loss}$，会错误否定唯一能消除踩踏前兆高密风险的有效救险方案。
2. **双口径超载告警的信息一致性：** 在局部观测下，当相容池内无法认证维持现状安全（$p_0^{\rm safe} < 1$）且不存在覆盖达标的局部候选措施（$\rho_{\max}^{\rm int} < \tau_{\rm cond}$）时，即便部分相容状态尚未全措施越限（$p_{\rm none} < 1$，即工况 IV-b），决策者在截点前已无可靠手段排除超载风险，此时发出超载告警属于合理避险。将工况 IV 拆分为全域必然超载（IV-a，考核必报召回率 $\mathrm{Rec}_{\rm IVa}$）与不可排除超载风险（IV-b，考核合理避险告警率 $\mathrm{Alert}_{\rm IVb}$，不计误报），并仅在存在确定安全解的工况 0、I、III 上统计真实误报率 $\mathrm{FAR}_{0,\mathrm{I},\mathrm{III}}$，能够严格保持评价指标与决策信息集的信息一致性。
