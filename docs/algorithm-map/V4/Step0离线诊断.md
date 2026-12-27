# Step 0 · 局部观测下的客流管控复核

[[README|算法目录]] · [[V4/Step0离线诊断.canvas|诊断流程]] · [[V4/06 复核最靠近边界的两点|冻结复核规则]] · [原始 V4 交互推导](../ours_v4_hier.html)

[[V4/Step0离线诊断#D6　V5 正式冻结与归档核验|V5 冻结归档]]覆盖夫子庙 24 段、梨泰院 22 段、兰桂坊 24 段，每条噪声轨道分别统计。前两处为内部验证，兰桂坊为外部验证。合并结果仅用于诊断。下文分别标明合成测试与手算。

## D0　如何复现

在数据机仓库根目录运行，输出目录须新建在两个输入目录之外。

```sh
crowd-control evaluate --preset paper_b_v5_champion_eval
crowd-control evaluate --preset paper_b_step0_v5_gate --out reports/step0-v5-gate
crowd-control evaluate --preset paper_b_step0_v4_audit --out reports/step0-audit
crowd-control evaluate --preset paper_b_step0_v5_sandbox --out reports/step0-sandbox
```

[审计与汇总](../../../src/crowd_control_agent/evaluation/paper_b_step0.py) 使用 [Gate 5](../../../src/crowd_control_agent/evaluation/paper_b_gate5.py) 的五次留出评分和 [报告契约](../../../config/experiments/protocols/paper_b_reporting_contract.json)。[沙盒](../../../src/crowd_control_agent/methods/assessment/paper_b_v2/step0_sandbox.py) 只接受搜索任务与缓存读取函数。可通过 `--config` 传入 JSON，覆盖 [预设](../../../config/experiments/presets/paper_b_step0_v5_sandbox.json) 的 bank_root、seal_root 或整个 variants 对象。命令行 --reference 优先于 seal_root。

## D6　V5 正式冻结与归档核验

2026-12-25 冻结的 [V5 协议](../../../config/experiments/protocols/paper_b_v5_freeze.json) 登记 4 个文件的 SHA-256，并引用 [V4 冻结协议](../../../config/experiments/protocols/paper_b_v4_evaluation_and_method_freeze.json) 的原始摘要。V4 的 8 个文件和主方法 `A5o` 保持独立。上海外滩 `bund_v2` 是待重建、未开启的前瞻盲测场景，未使用其标定、验证或真值数据。

|入口或符号|作用|
|---|---|
|[physres_v5.py](../../../src/crowd_control_agent/methods/assessment/paper_b_v2/physres_v5.py) · `METHOD_ID`、`ACTIVE`|以 `ours_physres_active_v5` 注册。默认 `V5`，消融 `V5a` 只关闭死臂降权。两者都在复核后进行保持可行性的闭环同化。|
|`PhysResActiveV5.__call__` → [v5_gate.decide](../../../src/crowd_control_agent/methods/assessment/paper_b_v2/v5_gate.py)|传入场景软约束指标、规则和标定半径。只向模型公开搜索流的前三个种子，三者互异且与标签认证种子分离。首个用于搜索，其余用于复核。返回 `MethodDecision`，逐次复核见 `diagnostics["attempts"]`。|
|[seal_v5_70h_archive](../../../src/crowd_control_agent/evaluation/paper_b_v5_freeze.py)|按场景和历史标识检查每个切片的完整性、查询计费和缺键记录，复制 6 个原始文件并写入只读清单。已有目录禁止覆盖。|
|[validate_v5_freeze_alignment](../../../src/crowd_control_agent/evaluation/paper_b_reporting.py)|依次核对 V4、V5、报告名称、归档清单及 6 个文件。仅有源码时，`sealed_archive_verified` 为 `False`。|

**70 段历史全部闭合（100%）**。[归档清单](../../../out/paper_b_v5_sealed_70h/manifest.json) 位于 `out/paper_b_v5_sealed_70h/manifest.json`，SHA-256 为 `000ae6878271f4e64d64bc1d20b9adc70eeef9b31a8cd859a8910219390db7b4`。两种变体在 n15、n00 两轨和 12、16、24、32、48、64、96 七档预算下共形成 \(70\times2\times2\times7=1\,960\) 次决策。每次决策复用于 Tax-S、Tax-H 和两种下发方式，得到 7,840 行逐历史记录、448 行汇总和 2,240 行配对检验。缓存未命中和缺失历史均为 0。原始 CSV 按 `variant` 区分 V5 和 V5a，`run.json` 保留扩展前的报告契约摘要。

在仓库根目录只读核验，无需加载仿真库。正式预设的 `plan` 和 `evaluate` 在加载场景数据前执行同一检查，运行记录中的 `verified` 对应 V4 的 8 个文件，`v5_sources_verified` 对应 V5 的 4 个文件。

```sh
crowd-control plan --preset paper_b_v5_champion_eval
PYTHONPATH=src .venv/bin/python -c 'from crowd_control_agent.evaluation.paper_b_reporting import validate_v5_freeze_alignment; print(validate_v5_freeze_alignment())'
```

[[V4/Step0离线诊断.canvas|返回诊断流程]]

## D5　动态搜索与复核

[入选配置与消融（V5a、V5）](../../../config/experiments/presets/paper_b_v5_champion_eval.json) · [原五变体预设（V5a–e）](../../../config/experiments/presets/paper_b_step0_v5_gate.json) · [v5_gate.py](../../../src/crowd_control_agent/methods/assessment/paper_b_v2/v5_gate.py) · [[V4/Step0离线诊断.canvas|返回流程图]]

**入选配置 V5** 沿用 V4 的最低支持数 \(m=7\)，在搜索中穿插复核检查点，将保持 RKHS 模型可行性的复核观测反馈给后续搜索。V5a 仅关闭下表中的查询降权。两者的评估结果默认写入 `artifacts/unified/paper_b_v5_champion_eval`，重跑时用 `--out` 指定新目录。

**合成实测**（[test_decide_parity](../../../tests/test_paper_b_v5_freeze.py)）。设 \(N\) 为相容状态数，条件覆盖率下限为 \(\tau_{\mathrm{cond}}=\min(1,7/N)\)。在 \(N=12\)、预算 32 的临界对照中，只将可行状态数从 6 改为 7，重新运行两个变体。支持 6 个状态时，搜索 24 次后维持现状。支持 7 个状态时，追加 4 次复核，输出覆盖 \(7/12\) 的条件规则，现场人数 \(x\) 须满足 \(0\le x\le 6\)。两种变体在两组输入下的查询次序和决策均与原门控函数逐项一致。

每段历史按 n15、n00 独立回放。搜索用首个种子，复核用第 2、3 个种子。每个新键按一次查询计费。预算 12、16、24 在剩 4 次时复核，32 在搜索满 24 次后有候选才提前复核。更高预算在累计搜索达到 24、36、48、60、76 次时检查，并保留末轮 4 次。每轮最多尝试两项。复核结果全部参与核验，失败见证永久排除。仅用优先级更高且通过复核的方案替换已确认方案，直接下发 C1 时停止。

|变体|相对规则|
|---|---|
|V5|在 V5a 上，若同一措施用首个搜索种子被拒绝至少 2 次且从未命中 C1 或 C2，查询增益乘 0.25。关闭额外安全复核与条件框 C1 锁定|
|V5a|条件框至少覆盖 7 个状态，单种子复核|
|V5b|最低支持数降至 5，覆盖 5 或 6 个状态时逐种子核验安全并合并判定|
|V5c|在 V5b 上，安全拒绝后重试同一措施也用双种子|
|V5d|在 V5b 上，两条件框覆盖数相差至少 8 时优先覆盖更多状态|
|V5e|在 V5b 上，搜索中至少两次拒绝且无可行命中的措施，查询增益乘 0.25|
|V5f|最低支持数 7，沿用 V5e 的降权。条件框 C1 通过后，仅复核优先级严格更高的直接下发方案|
|V5g|与 V5f 同样降权，任一 C1 通过即停止，C2 通过后继续寻找升级方案|
|V5h|与 V5f 同样锁定条件框，保留原始查询增益|

V5f–h 通过配置覆盖选择。每段历史从零开始累计含安全失败的复核次数 \(r\)，一次复核中多个见证失败只计一次，跨措施累计。对预算 \(B\)，当 \(r\ge 2\) 或 \(r\ge 1\) 且 \(B\ge 48\) 时，`orders` 返回 2，`verify` 合并判定并逐种子核验安全。否则使用一个种子。`decide` 按所需种子检查剩余预算，不足时跳过该候选。

合成回放（`test_guard_never_falls_back_to_one_seed`）中，预算 48，先搜索 24 次，前两次复核分别消耗 4 和 8 次查询，均因安全失败被拒绝。再搜索 8 次后仅余 4 次，第三组新见证需要 8 次，故停在 44 次。

D5 中，`assimilate` 先整批更新。若现状或措施原本可行的 H、S、J、delta 任一通道变为不可行，则先处理未观测单元，再处理已观测单元，组内按（情景、措施、种子）排序，逐条跳过破坏可行性的观测。`posterior` 将无效单元和失败见证标为拒绝，并移出候选。合成测试 `test_invalid_paid_cell_is_masked` 中，措施 a 的硬约束余量从种子 11 的 −0.4 变为种子 22 的 1.0，直接合并后该单元无效，筛选后无候选。

手算示例：预算 32，搜索 24 次未找到候选，可继续搜索至 28 次。若在 24 次时找到覆盖 6 个状态的 V5b 候选，两个见证各需现状与措施两项、两个种子，正好用完 8 次。覆盖增至 7 时只需 4 次。

Tax-S、Tax-H 和两种下发模式共用同一决定。各变体仅与相同闭合历史上的 V4 配对。首次缺键即停，missing_keys.json 按场景、轨道、历史、状态、措施、种子去重，分别列出预算 32 与全部预算的已知缺口。补齐后须再次回放检查后续缺键。

## D1　哪些措施值得查询

每段历史有 32 个可观测相容状态和含现状的 6 项措施。decide 用搜索种子首项查询，每个整数状态、措施、种子三元组计费一次，总预算 32。M4 的 dominated 逐状态比较宏观预测的硬、软最大相对超限量、代价、启用门槛与失效标志。若另一措施所有分量均不大且至少一项更小，移除被支配措施。门槛和代价使用对应场景代价单位。只有物理先验参与筛选，最终评分仍覆盖原菜单。search_by_action 记录按措施分组的搜索次数。

## D2　现场可核验范围有多大

M3 用支持数下限 \(m\in\{7,5,4,3\}\) 设置 \(\tau=m/32\)，由 V4 rectangle 提取可核验条件。默认 \(\lceil0.2\times32\rceil=7\)。少于 7 个状态的条件默认用两次独立复核，sparse_orders 可设为 1。两个见证各查现状和措施，一轮最多 4 次。M1、M2 或启用双轮稀疏复核的低下限变体预留 8 次，其他预留 4 次。比较时需考虑搜索预算也会改变。

## D3　复核失败在哪里

confirm 只用搜索流第 2、3 项。M1 将 failures 找到的失败状态和对应措施从 ranked 的标签与已通过记录中排除，保留原状态做矩形纯度检查。先重选本措施，再按 V4 优先级试其他措施。合成单测中见证 0 通过、1 失败，切换措施且复用两次现状查询，合计 6 次。剩余预算只有 5 次则停止干预。

M2 仅对无超限、无恶化且仅因收益门槛被拒的单轮结果追加复核。合成测试中现状代价为 10，门槛为 2，第一次代价 9，第二次 5。平均节省 \(10-(9+5)/2=3>2\)，通过。第二次出现新增超限则拒绝。恰好等于门槛也拒绝。

## D4　哪些历史进入比较

replay 遇到首个缺失单元立即结束，missing_keys 记录请求，cache_misses 是实际遇到的缺失次数。每段历史的决定复用于两种分类和两种下发方式，各切片不能重复累加。aggregate 只对同一场景、历史、轨道、预算、分类和下发方式下完成回放的配对计分。缺失历史保留在 histories.csv。参考列也限定于同一完成集合。

两侧各自独有的事件数记为 \(x,y\)，令 \(n=x+y\)。精确双侧 McNemar 检验取 \(p=\min(1,2^{1-n}\sum_{i=0}^{\min(x,y)}\binom ni)\)。六对单向差异得到 0.03125。召回率限有机会历史，误干预率限无机会历史，未知端点逐对排除。测试见 [合成用例](../../../tests/test_paper_b_step0.py)。
