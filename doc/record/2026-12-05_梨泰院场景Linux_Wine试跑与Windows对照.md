# 梨泰院场景 Linux Wine 试跑与 Windows 对照

日期：2026-12-05。用途：实际项目场景的平台兼容性验证。原 Windows 档案只读，本次结果保存在独立目录，不并入论文独立真值库。

## 结果

腾讯云 Ubuntu 24.04.4 LTS 上，Wine 11.0 成功运行原版 MassMotion 11.0.12.0 的梨泰院原生 SDK 分支。1,568 人全部创建并完成行程，无错误退出、无初始未放置人数、无最终场外等待，5,400 行逐帧账本的守恒残差均为零。原生进程返回码为 0，SQLite 完整性检查为 `ok`。

全程墙钟耗时 **338.224 秒（约 5 分 38 秒）**，`/usr/bin/time -v` 记录峰值驻留内存 **323,032 KiB（约 315.5 MiB）**。服务器有 4 个逻辑 CPU，本次只运行一个仿真任务、配置 8 个仿真线程，以 `nice -n 10` 启动。结束后 MySQL、Redis 服务仍为 active。

运行兼容性通过；**逐帧结果不与原 Windows 档案完全一致**。这种单次、跨硬件和操作系统的比较，不能把差异单独归因于 Wine，也不能代替同平台重复性与跨平台误差范围验证。

## 输入与冻结依据

- 分支：`itaewon-v02 / 426220064 / u0`，`u0` 为常规双向通行。
- 原档案：`artifacts/itaewon_heldout_20261205/paper_b_itaewon_heldout_truth/native/itaewon-v02/426220064/u0`。
- 模型：原批次实际使用的 `controls.mm`，来自梨泰院 `walkable_v3` 路网的管控几何模型；不是使用空客流模型或缩小人数的示例。
- 模型 SHA-256：`b8089cfaa9ceb61ded6ca06c3932901d8d62f414ce158ba624b6f4834edd8f70`。
- 几何 SHA-256：`e12650633ff40fbd4deb6cc8a85a1571eeb0399b10e77f4044f36cf4526730e4`。
- 原名单共 1,568 人，SHA-256：`8a3c635d904433eff81b2ebc2373698a6d960c59a1e455939c8d894103b30936`。
- 随机种子 `426220064`，仿真线程数 `8`，帧率 `5 Hz`，观测截点 `180 s`，原评价记录窗口 `1,080 s`。
- SDK 工作代码及 3 个措施执行依赖从原批次 `operations/source_snapshot.zip` 提取，均与原任务登记的哈希一致，也与本次检查时本机对应文件一致。
- 原 Windows 结果的 6 项封存文件在打包前全部核验通过。

仅将任务中的 `model`、`geometry`、`source_dir`、`folder` 改为远端 Wine 可读路径。其余配置、名单、种子、物理参数、措施及 SDK 源码全部保留。完整生效配置与调用参数分别保存于远端结果目录的 `execution.json`、`job.json` 和 `invocation.json`。

## 输出核验

| 项目 | 原 Windows | Linux Wine |
| --- | ---: | ---: |
| 计划人数 | 1,568 | 1,568 |
| 实际创建人数 | 1,568 | 1,568 |
| 完成行程人数 | 1,568 | 1,568 |
| 错误移除人数 | 0 | 0 |
| 初始未放置人数 | 0 | 0 |
| 最终场外等待人数 | 0 | 0 |
| 最大守恒残差 | 0 | 0 |
| 场外等待峰值 | 4 | 3 |
| 场外等待总人秒 | 15.0 | 16.0 |
| 主坡巷对向共存帧数 | 763 | 816 |

Linux 结果数据库包含 5,405 帧、1,568 条 `AgentInfo` 和 1,568 条 `AgentEndpoints`。原 SDK 工作代码在 1,080 秒评价窗口后额外保留 1 秒原生记录，因此数据库为 1,081 秒，账本仍为原来的 5,400 行。未改动这项原批次设置。

原始结果库、事件、账本、轨迹和观测均已产出，并有原生完成回执及进程回执。`crowd-control inspect` 完整复核成功，复核没有重新启动仿真。

## 与 Windows 的差异

计划到达序列在所有账本帧一致；账本首次分布差异出现在第 276 帧（55.2 秒）。原实验账本的三个统计分区比较如下，均在完整 1,080 秒窗口上计算：

| 账本分区 | Windows 峰值人数 | Wine 峰值人数 | 逐帧平均绝对人数差 | 最大绝对人数差 |
| --- | ---: | ---: | ---: | ---: |
| A | 71 | 72 | 1.367 | 14 |
| B | 90 | 90 | 1.501 | 14 |
| C | 522 | 521 | 2.684 | 21 |

账本、事件、观测和解压后的轨迹内容均不完全一致；SDK 回执中的截点状态摘要、观测摘要、部分过线统计和等待统计也有变化。因而验证结果中 `success=true` 表示完整运行与守恒检查通过，`exact_comparison_passed=false` 表示原始结果未逐项复现。

没有预先登记跨平台容差，本次不把这些差异判为“可忽略”或“等价”。尚未检查局部密度越限、管控效果排序和其他措施分支。硬件、运行时及多线程调度同时改变，需增加同平台重复对照才能区分来源。

原 Windows 分支进程墙钟记录约 75.736 秒，且启动时还有另一个本机仿真进程。与本次不同硬件、负载和优先级，不能用两者比值估算 Wine 本身的开销。

## 统一入口与复现

新增通用 [原生档案重放模块](../../src/crowd_control_agent/experiments/native_archive_replay.py)，通过 [统一 CLI](../../src/crowd_control_agent/cli.py) 和 [itaewon_wine_replay 预设](../../config/experiments/presets/itaewon_wine_replay.json) 调用。启动前检查原任务、模型、几何、SDK、名单、引擎文件哈希；复跑拒绝覆盖已有尝试。已完成任务再次 `run` 或 `inspect` 时只复核。

远端工作区：

```text
/home/ubuntu/massmotion-wine-test-20261205/itaewon-replay-workspace
```

在该目录执行：

```bash
export PYTHONPATH=src
crowd_args=(--preset itaewon_wine_replay
  --config artifacts/massmotion-wine/2026-12-05/itaewon/runtime.json
  --out results --workers 1)
python3 -m crowd_control_agent plan "${crowd_args[@]}"
python3 -m crowd_control_agent run "${crowd_args[@]}"
python3 -m crowd_control_agent inspect "${crowd_args[@]}"
```

运行参数指向前次已验证的 Wine 11、`prefix11` 和原 MassMotion 安装目录，使用 Xvfb；单任务超时上限为 1,800 秒，实际未触发。路径通过 Wine 的 `Z:` 映射访问。需要新的重复运行时另选 `--out`，保留本次结果和回执。

## 证据

- [数值差异摘要](assets/2026-12-05_梨泰院Wine试跑数值对照.json)。
- 输入包、原 Windows 参考账本/事件/轨迹、原始任务和冻结 SDK：`artifacts/massmotion-wine/2026-12-05/itaewon/input/`。
- 完整本地结果：[itaewon-evidence.tar.gz](../../artifacts/massmotion-wine/2026-12-05/itaewon/itaewon-evidence.tar.gz)，包含 `.mmdb`、轨迹、账本、事件、观测、运行日志、资源记录、任务和复核结果。
- 结果包 SHA-256：`9fcde896c52e9197c51de69a2e66b29e01ec0865f01452dd1ced1dc330db914f`。
- 发送到服务器的代码与输入包 SHA-256：`26ddf5cb226ca452c2835e762ed201356ada625800e9eecc3974daeb584d442d`。
- 远端结果目录：`results/itaewon_wine_replay/`；`verification.json` 记录输出哈希及全部比较项，`comparison_summary.json` 记录上述聚合差异。
- 校验还覆盖冻结任务被修改时的启动前拒绝，以及报告链接、归档文件及数据库摘要的一致性。

本次只验证这一条常规分支，未启动完整 720 分支批次，也未覆盖本机实验结果。
