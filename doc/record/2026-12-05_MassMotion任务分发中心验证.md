# MassMotion 任务分发中心验证

日期：2026-12-05。开发前工作区已提交为 `d1d5ff4`。功能说明与配置见[使用说明](../plans/2026-12-05_MassMotion仿真任务分发中心使用说明.md)，可检查的运行摘要见[验证数据](assets/2026-12-05_massmotion_dispatch_validation.json)。

## 实现与测试

通过 `crowd-control dispatch` 实现本机/SSH 节点、内容寻址输入包、持久队列、对照组固定节点、CPU/内存/磁盘准入、独立 supervisor、原生输出校验、校验后 ACK 和受限清理。模板包含已开启的本机节点与待填写的 Linux/Wine、Windows Server 节点。实际测试地址和密钥路径只保存在忽略的 `*.local.json` 文件。

执行下列测试，**73 项通过**：

```powershell
C:/Python312/python.exe -m pytest tests/test_dispatch.py tests/test_budget_methods.py tests/test_paper_b_benchmark.py -q
```

其中分发测试覆盖内容变化与防重、线程保护、CPU/内存/磁盘拒绝、引擎摘要不匹配、同组环境保护、节点地址固定、多个节点分发、网络传输期间提交新任务、启动响应丢失、心跳过期、损坏回传不 ACK、归档路径穿越、符号链接清理保护、未回传结果保留、本机现有容量锁及含中文路径的 Windows PowerShell 调用。

## 实机完整链路

本机 Windows 为 20 逻辑核、约 64 GiB 内存；初次探测时已有两个 8 线程 MassMotion 任务。新任务保持 `QUEUED`，日志记录 `Host MassMotion processes occupy capacity`。既有批次释放容量后，中心自动启动并完成官方 100 人场景，未停止原有任务。

Linux 节点为 Ubuntu 24.04、4 逻辑核、约 3.6 GiB 内存；初次探测可用内存约 2.0 GiB、磁盘可用约 6.5 GiB。使用原版 MassMotion 11.0.12.0 和 Wine 11，节点允许每核 2 个仿真线程，任务保留已登记的 8 线程。

| 测试 | 任务 ID 前缀 | 原生结果 | supervisor 执行与验证耗时 |
| --- | --- | --- | --- |
| Linux/Wine 初始流程 | `645d36330e68` | 100 人、4500 步，全部创建与离开 | 9.23 秒 |
| 本机自动等待与执行 | `8e8dcb2e19ac` | 100 人、4500 步，全部创建与离开 | 5.33 秒 |
| Linux/Wine 梨泰院 | `831d907b9214` | 1568 人、原种子与客流，全部离开 | 327.02 秒 |
| Linux/Wine 最终 agent | `47f6400de560` | 100 人、4500 步，记录实际 `wine-11.0` | 9.25 秒 |

表中耗时不含结果压缩与网络回传，不能直接当作同配置性能对照。所有任务最终均为 `SUCCEEDED`、`acknowledged=true`。每次启动使用 `run --once`，启动命令退出后节点仍执行，后续独立调用回收结果，验证了中心退出/重新连接的流程。

梨泰院任务复用此前封存的 `itaewon-v02 / 426220064 / u0` 输入；`seed=426220064`、`simulation_threads=8`，原生回执显示 `desired_arrivals=born=departed=1568`，`exit_errors=pending_outside=max_mass_residual=0`。中心校验所有输出文件摘要与 SQLite `quick_check`，并再次核对原生回执中的数据库 SHA-256。

输入包 SHA-256：`8c308a4ddc2e7c11b2e96453e1b19513955e9aa4c372864f796b4d4ae46a4d83`。

回传 ZIP：67,752,955 字节，SHA-256 为 `25c0095f73c8eb7d2f0c4e2a4b0cd5939b966874d620600b686283f573510115`。

中心完整证据位于 `artifacts/dispatch-verification-20261205/`。其中 `results/<完整任务ID>/collection.json` 给出原生输出目录。部署版本的 agent 在节点上按源文件摘要保存，各次运行的 `runtime.json` 记录实际 agent 与引擎摘要；早期流程验证与最终 agent 的摘要分别保留。

## 清理验证

仅在临时验证配置对象中将 Linux 的保留策略设为 `min_age_hours=0`、`keep_last=1`，先预览并断言候选恰好是旧的 100 人任务 `645d36330e68…`，再调用 `cleanup --apply` 对应实现。清理成功后再次查询，节点记录 `cleaned=true`，防重记录保留。梨泰院输出和引擎仍存在；最终资源探测未发现 Linux MassMotion 进程。中心旧任务归档未被删除。

真实节点策略文件及发布模板的保留时长未被改成 0。未收妥任务与链接越界保护另由回归测试覆盖。详见中心目录的 `cleanup-verification.json` 以及验证数据中的 `remote_cleanup`。

## 验证范围

本机 Windows 原生执行与 Linux SSH/Wine 完整执行均已实测。Windows Server 的编码 PowerShell 调用方式在本机真实 PowerShell 子进程中测试通过，但本轮未接入外部 Windows Server 的 SSH 服务；填写节点配置后仍需 `probe` 与小任务验证。此次验证证明分发、运行和回收可用，不证明跨平台轨迹逐位一致，也不替代情节库的观测筛选、措施生效核验及独立留出评分。

四个验证任务均已完成，没有遗留待派发任务或常驻分发进程；其他研究批次按原调度继续。
