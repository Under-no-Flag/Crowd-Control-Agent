# 论文 B　Stage 3 评价体系与 `Ours-v4-hier` 协议冻结记录（`freeze_v2`）

2026-12-20　|　Stage 3 协议封存　|　前瞻留出盲态有效（兰桂坊与外滩均未解封、未查看任何验证或隐真值评分）

- 冻结协议文件：[paper_b_v4_evaluation_and_method_freeze.json](../../config/experiments/protocols/paper_b_v4_evaluation_and_method_freeze.json)
- 冻结协议 SHA-256：`64dc1b83e1170de45d5268127c75ce1ddb11ffb70edda71a0dfe0e6a5ae8c981`（`.gitattributes` 已注册 `eol=lf`，确保 Windows 与 Linux 逐字节一致）
- 原 `freeze_v1` 保持只读不变：[paper_b_primary_method_freeze.json](../../config/experiments/protocols/paper_b_primary_method_freeze.json)（SHA-256 `21bb7728e2b52ed0a44e2e5d9e376a2a3247dae15aa9739a7b38a4e3a9d9d1a4`）
- 关联依据：[Stage 2.5 双场景选型记录](2026-12-19_Stage25_双场景主预算补洞与Ours-v4选型记录.md)　·　[分层评价与研究计划](../plans/2026-12-18_论文B分层评价体系与Ours-v4-hier研究实验计划.md)　·　[兰桂坊补仿真交接](../plans/2026-12-19_论文B兰桂坊Stage2.5后补仿真交接.md)

## 一、Stage 2.5 开发集选型收口与主方法裁定

基于夫子庙（24 段）与梨泰院（22 段）共 46 段回顾开发历史、主预算 \(B=32\)、两条噪声轨（`n15`、`n00`）与五次序隐真值闭环结果（工作包 1 实际新增 `144 / 4,500` 支，占配额 `3.2%`），作出以下冻结裁定：

1. **主方法冻结为 `A5o`（`Ours-v4-hier`）**：采用场景标定集留一经验半径（仅用各场景 10 段 `cal` 历史的 \(Q_{0.90}\)）、原聚焦时机（`focus_after=[6,3]`、`focus_share=[0.5,1/3]`，`early=False`）、完整 SOCP 求解器与带符号低秩核，保留 v4.1 三项最小修正及 `low_speed_m_s` 默认下限方向一致性修正。
   - 在 `n15` 主轨（`Tax-S`、`M-Mitig`、含即时条件触发）达到 \(\mathrm{EIR}=6/46\)（`13.0%`，4 直接 + 2 条件）、\(\mathrm{HAIR}=0/46\)（单侧 95% 上界 `6.30%`）；在 `n00` 轨达到 \(\mathrm{EIR}=5/46\)（领先 `A4a` 固定半径 `4/46` 1 段）、\(\mathrm{HAIR}=0/46\)；在 `Tax-H`（夫子庙三桥占用升硬）下保持 \(\mathrm{HAIR}=0/46\)（同期 `B4-Mitig` 升至 `3/46`、`B3-Mitig` 升至 `7/46`）。
2. **保留 `A4a` 作为无标定固定半径消融对照**：当前中文稿第 5 章以固定半径 \(r=2.0\)（即 `A4a`）叙述主方法。为确保与中文草稿口径完全衔接且可直接对比场景标定半径增益，将 `A4a` 登记在增量对照套件中，与 `A5o`、同目标基准 `B3-Mitig` 及 `B4-Mitig` 同步运行。
3. **否决线性简化与去低秩简化（保留完整 SOCP + 带符号低秩核）**：单线程零 GIL 干扰复测（`OPENBLAS_NUM_THREADS=1`，\(N=46\)）下，`A4a-lin`（`1.09×`）、`A4a-noLR`（`1.05×`）与 `A5o-lin`（`1.03×`）均远低于计划 §4.2 的 `3.0×` 加速门槛，Tango 非劣效综合判定全部不通过。
4. **`low_speed_m_s` 方向一致性修正核验**：核对 `rkhs_socp_v4.py::outcome` 发现此前未对缺省 `"below"` 键的 `low_speed_m_s` 默认按下降型指标处理；修正后与 `open_scene_metrics.py`、`track_a_projection.py` 完全一致，并在梨泰院 Stage 2.5 既有缓存上复算确认决策与查询键零差异。

## 二、冻结源码与标定半径指纹

### 2.1 冻结源码 SHA-256

| 文件路径 | 角色 | SHA-256 |
|---|---|---|
| `config/experiments/protocols/paper_b_primary_method_freeze.json` | v3 原冻结协议（只读） | `21bb7728e2b52ed0a44e2e5d9e376a2a3247dae15aa9739a7b38a4e3a9d9d1a4` |
| `src/crowd_control_agent/methods/assessment/paper_b_v2/rkhs_socp.py` | v3 核心模型（只读） | `fd50ba0021d3e7541debf00c27dba4f34a15a880c13b62ee5c3d29efb0c8e269` |
| `src/crowd_control_agent/methods/assessment/paper_b_v2/physres_v3.py` | v3 主方法（只读） | `eb69b391067883c49cc818917f998370926e002cc498580e4e0efa297a1707be` |
| `src/crowd_control_agent/evaluation/open_scene_metrics_v3.py` | 分层评价引擎 | `7ab40305a2993a0495f6b585bf6ff5c263a38b89954c0eea038e5201de0fda65` |
| `src/crowd_control_agent/methods/assessment/paper_b_v2/rkhs_socp_v4.py` | v4 分层代理模型 | `1592faae7eded8fb356398b2f6a481fb3569414dd03be4ac3ff102796fef324e` |
| `src/crowd_control_agent/methods/assessment/paper_b_v2/physres_v4.py` | v4 多预算主动决策 | `3537353731634c3015d289ca9d4383dc780b32393df06fd601a2d4614b1c23c1` |
| `src/crowd_control_agent/methods/assessment/paper_b_v2/comparisons.py` | `B3-Mitig` / `B4-Mitig` | `bcd8117a4d77a8afe81863941e4c2dffa171094dffccaa07c66c49759e90c924` |
| `src/crowd_control_agent/experiments/track_a_v4_blind.py` | 盲态多预算调度入口 | `69a8cd0c66951456306811bd8efc004a64eb313c2dfb922bf0bb073c55b2140d` |

### 2.2 四场景标定半径（仅用 `*_ta_cal` 10 段标定历史）

| 场景 | 场景标识 | 标定来源（10 段 `cal`） | 网格完整样本 | 留一覆盖率 | 冻结半径 \(r_{\mathrm{cal}}\) |
|---|---|---|---:|---:|---:|
| 南京夫子庙 | `fuzimiao_qinhuai_track_a_v1` | `fzm_ta_cal` | 1,920 | 89.2% | `0.15918287521997718` |
| 首尔梨泰院 | `itaewon_2022_v2_1` | `itw_ta_cal` | 1,920 | 89.4% | `1.2836139448628172` |
| 香港兰桂坊 | `lkf_mode_b_v3_track_a_v1` | `lkf_ta_cal` | 1,920（0 缺测） | 89.4%（1,716/1,920） | `0.5937941758227137` |
| 上海外滩 | `bund_v2041_r4_track_a_v1` | 待建 `bund_ta_cal` | — | — | `null`（解封前按 `bund_ta_cal` 补登） |

## 三、兰桂坊设施分级、门槛、单位与缺测规则

1. **软硬指标分级（共 54 项监测）**：
   - **软指标（11 项，允许 `M-Mitig` 合规缓解）**：Zone A 11 条通道（`diag_s1..s5, lkf_low, lkf_up, wyndham_n2, wingwah_1, wingwah_2, woon`）的 60 秒滚动单位宽度流量 `rolling_flow_people_min_m`（双向 40 / 单向 50 × 坡度系数，人/(分·米)，上限型）。兰桂坊无桥面人数软项，故 `Tax-S` 与 `Tax-H` 分级一致。
   - **硬指标（43 项，零容忍）**：20 处 Zone A 设施（11 条通道 + 5 处坡道转角面 3.0 人/平方米、4 处平地汇流面 3.5 人/平方米，持续 10 秒）的 `density_people_m2`；同 20 处设施（低于 0.3 米/秒、至少 3 名行走者、持续 15 秒，下限型）的 `low_speed_m_s`；3 处 Zone B 排队区（`wellington_w, diag_n2, lkf_reserve`，至少 10 人、持续 30 秒，上限型）的 `spillback_people`。
2. **代价单位与启用门槛**：综合代价 \(J\) 按全网等效人秒计量，即 \((1/\mathrm{fps})\sum_{t>180}(N_{\mathrm{live},t}-N_{\mathrm{voluntary\_dwell},t}+N_{\mathrm{outside},t})+60N_{\mathrm{remaining}}\)；主动措施启用门槛依次为 `u1: 240, u2: 160, u3: 360, u4: 480, u5: 400`，\(\epsilon_{\mathrm{loss}}=0\)。兰桂坊既有搜索缓存未单列时间与暴露分项，严禁用总代价 \(J\) 替代暴露分项。
3. **评价锚点与缺测规则**：`M-Mitig` 锚点锁定为 \(\kappa_{\mathrm{rescue}}=0.35\)、\(\kappa_{\mathrm{mit}}=0.15\)、\(\eta_{\mathrm{mit}}=0.25\)、\(\bar e_{S,\max}=0.40\)、\(\bar d_{S,\max}=90\,\mathrm{s}\)；`M-Strict-Inf` 与 `M-Strict-Cap` 同步冻结。网格不全记录保留已知越限并标记其余通道为 `unknown`，严禁以缺测认定达标、无恶化或合格；配额中止或未闭合轨迹单列报告，严禁折算为维持现状计分。

## 四、多预算执行顺序、复核策略与配额熔断

- **预算执行顺序（先主预算、再按预登记顺序）**：`[32, 24, 48, 16, 64, 12, 96]`，覆盖 `n15` 与 `n00` 双噪声轨。
- **独立复核策略**：全部预算档位统一采用 `confirm_orders = 1`（`search_seeds[0]` 搜索、`search_seeds[1]` 独立复核，前瞻预留满足 \(B_{\mathrm{spent}}+c(q_{\mathrm{next}})+C_{\mathrm{req}}\le B\)，空候选默认预留 \(4\times\mathrm{confirm\_orders}\)），消除跨预算档位的参数跳变。认证流与五次序评审流严格隔离（`eval_order_leaks=0`、`cert_order_leaks=0`、`search_stream_only=True`）。
- **配额硬熔断**：
  - 工作包 2（兰桂坊 + 外滩新增 V4/Mitig 方法）总上限 **4,000 支**；其中兰桂坊设定分场景硬上限 **2,000 支**，为上海外滩明确保留不少于 **2,000 支**额度。
  - 全项目增量总上限（含 Stage 2.5 已耗 144 支）**12,000 支**。
  - 既有原基准 `lkf_ta_val_b5` 补齐单列核算，同时披露在总新增分支统计中。
- **盲态保管锚点**：封存时兰桂坊 `lkf_ta_val` 索引 SHA-256 为 `93f69ddd58dc075099addb1531564b6b4aa78db3eeb5d22d3b5c87365d0896da`、`lkf_ta_val_truth` 索引 SHA-256 为 `417581e43a67b89c24796be745e43f35e29da88bfe5d1084ea18fd9adb3c9cc2`，`lkf_ta_gate5` 未执行且保持封存。
