# 批次 B 与 A 的客流管控对照方法

[[V4/回放账本|回放账本]] · [[V4/选择性干预四项消融|既有四项消融]] · [[V4/回放全图.canvas|V4 全图]]

## 01　哪些信息可以用于选措施

[补充协议](../../../config/experiments/protocols/paper_b_v4_ablation_and_control_supplement.json)登记 15 个标签。B 在 \(B=32\) 比较七项内部变化。A1 在夫子庙和梨泰院按 \(32,24,48,16,64,12,96\) 比较 B3-Mitig、B4-Mitig、A5o 和 A4a。A2 加入兰桂坊，Fixed-pairs 走同一预算序列，其余两项用 32。两条观测轨道分别计费。A5o-unif0 是可选对照，使用局部随机种子 0。

[调度入口](../../../src/crowd_control_agent/experiments/track_a_v4_campaign.py)的 `_protocols`、`_validate`、`_methods` 和 `_replay` 依次核验冻结文件、筛选组合、构造方法、截取搜索次序。下表按一次历史的一条轨道列出接口。

|对象|来源、类型、形状和单位|去向|
|---|---|---|
|相容客流状态|公开池含 \(N\) 个状态，特征矩阵 \(X\in\mathbb R^{N\times d}\)，传感器和单位来自 feature_hints|生成候选核验区间，按状态编号查询|
|措施菜单|任务中 \(K\) 个字符串，首项为 \(u_0\)，每项一个成本门槛|与同一状态和次序的现状配对|
|宏观预测与付费响应|预测为 \(N\times K\) 个 BranchOutcome，账本每个键返回一个。硬、软余量为无量纲有符号数，正值越限。成本 \(J\) 在夫子庙为等效秒/人，梨泰院和兰桂坊为等效人秒|预测用于搜索，付费响应参与判级与复核|
|次序和预算|8 个搜索种子，预算 \(B\) 为整数分支数。B3/B4 获得全部，Fixed-pairs 只取首个，其余取前 \(1+c\) 个，\(c\) 为复核次序数|首个用于 V4 搜索，其后用于复核。认证与最终评审次序隔离|
|MethodDecision|单个决策，含实际付费键数、诊断和执行字段|I 直接给出措施，II 保持现状并给出条件措施、闭区间和覆盖状态，未通过则维持现状|

## 02　批次 B 改变哪一步

[physres_v4.py](../../../src/crowd_control_agent/methods/assessment/paper_b_v2/physres_v4.py) 中 PhysResActiveV4 先查询尾部状态，再循环执行 posterior、designs、next_query。设已用 \(q\) 笔，新增查询块价格为 \(p\)，复核预留为 \(r\)，仅在 \(q+p+r\le B\) 时购买。最后用 confirm_keys 合并复核键，confirmation 对两个边界状态逐一判级。C1 要求消除越限，C2 允许满足缓解规则的软指标残余越限。两类均需满足相应成本和物理生效条件。

|标签|变化及源码位置|
|---|---|
|A5o-noLR|关闭 signed low rank。[signed_kernel](../../../src/crowd_control_agent/methods/assessment/paper_b_v2/rkhs_socp.py) 在共享项中以 \(\mathbf1_{a_i=a_j}\Vert\phi_i\Vert\Vert\phi_j\Vert\) 替换归一化响应向量内积，保留对角方差。|
|A5o-direct|designs 仅保留覆盖全部 \(N\) 个状态的措施，next_query 同步使用 direct_only。|
|A5o-C1|调度器选择 M-Strict-Cap，关闭 C2，保留现状越限时 35% 的救援成本增幅上限。|
|A3a|关闭 posterior 的 retain 策略，半径固定为 2，预留 \(r=8\)。该对照同时改变多项设置。|
|A5o-c2|复核次序数 \(c=2\)，两个见证状态各查现状和措施，首候选需 \(2\times2\times2=8\) 笔。小写 c2 表示次序数。|
|A5o-noPrior|A5oNoPrior 用 _ZeroPriorAdapter 令 \(J=H=S=0\)，生效标志为真，无守恒下界。实际查询仍使用原账本。|
|A5o-flat|A5oFlat 通过 _run_v4_with_model 注入 FlatLayeredModel。联合安全球不可行时返回 no_candidate，保留已付款记录。|

[消融实现](../../../src/crowd_control_agent/methods/assessment/paper_b_v2/v4_ablations.py) 的平坦模型沿用 [LayeredModel](../../../src/crowd_control_agent/methods/assessment/paper_b_v2/rkhs_socp_v4.py) 的硬软分组。对每组最大余量 \(x\) 用 \(f(x)=\min(x,0)+0.15\log(1+\max(x,0)/0.15)\)。硬组先验取 \(\min(f(x),0.35)\)，软组默认取 \(f(x)\)，两组沿用 margin 核与噪声。对每个安全通道要求同一个残差函数在半径约束内同时满足已测区间，关闭按措施拆分及放大半径的回退。

## 03　批次 A2 固定哪一项措施

仅按校准集登记夫子庙 u1、梨泰院 u3、兰桂坊 u3。记该措施为 \(a_*\)。每个样本按同一状态、同一次序配对，由 compare 后的 classify 返回等级。

- Fixed-pairs 使用 FixedPairsThreshold，首个次序按最大最小距离拉丁超立方选 \(m=\min(N,\lfloor B/2\rfloor)\) 个状态，支出 \(2m\)，不另购复核。
- Fixed-reviewed 使用 [selective.py 的 FixedThreshold](../../../src/crowd_control_agent/methods/assessment/paper_b_v2/selective.py)，由 spread 在可核验特征上分散选点，拟合最多 \(\lfloor(B-4c)/2\rfloor\) 对。两端付费样本在独立次序上均通过才采用。
- A5o-FixedArm 使用 A5oFixedArm，把菜单与门槛限制到 \(\{u_0,a_*\}\)，保留主动选点、条件矩形和边界复核。

前两项共用 selective.threshold。候选单侧区间需覆盖至少 \(\lceil\tau_{\rm cond}N\rceil\) 个状态，含至少两个付费样本且其中全部为 C1 或 C2。相等读数同时纳入。按覆盖数、付费数依次最大化，全池通过给 I，局部通过给 II。

> [!example]- 合成手算与源码回归
> 设 32 个状态的排队人数为 0 至 31，覆盖门槛为 0.25。预算 96 下 Fixed-pairs 查全池 64 笔。若仅 0 至 15 人通过，区间为 \([0,15]\)，覆盖率 \(16/32=0.5\)。仅 0 至 7 人通过时恰好达到 8 个状态，若第 7 人对应状态也失败，剩下 7 个，维持现状。后两种为手算临界例。
>
> [合成测试](../../../tests/test_v4_campaign.py) 的 test_fixed_pairs 在预算 12、32、96 逐键对照 fit_threshold。test_fixed_arm 用 6 个状态验证全覆盖、局部覆盖和复核。test_flat_infeasible 用半径 0.001 验证退出。可运行 python -m pytest tests/test_v4_campaign.py tests/test_lkf_v4_blind.py 复算。

## 04　从缺格到封存

调度器的 _collect_scene 按历史排序。_replay 在梨泰院遇到措施缺格时同步检查同键现状。每场景跨方法和预算对缺格取并集。设三地缺格数为 \(F,I,L\)，_quota 对 WP1、WP2 兰桂坊、WP2 总量和全局计数分别增加 \(F+I,L,L,F+I+L\)。等于限额可继续，超限先写清单和汇总再报错。_seal 仅为完整组合保存决策并校验重复回放。collect.json 只含盲态元数据，缺格不能解释为维持现状。
