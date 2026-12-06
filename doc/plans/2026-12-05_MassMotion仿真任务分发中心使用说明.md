# MassMotion 仿真任务分发中心

创建：2026-12-05；更新：2026-12-06（密码认证、Windows SSH 后台执行与四台服务器接入）。入口：`crowd-control dispatch`。开发前工作区快照：`d1d5ff4`。

## 用途与组成

中心保存待执行的原生仿真任务、输入快照及回传结果，通过本机子进程或 SSH 将任务交给节点。节点运行原版 `MassMotionConsole.exe`：Windows 直接执行，Linux 经 Wine 执行。每个节点同一时间接受一个中心任务；不同节点可以同时运行。适用于情节库生成、单情景复测以及题库中各个措施分支的原生仿真。

本机已包含在默认配置中。它使用现有统一编排器的 `native-console-*` 和 `console` 容量锁，中心任务计入全机最多两个 MassMotion 任务的限制，并要求每任务 8 线程。已有两个本机任务时，新任务保持排队。远端按一个任务运行，并检查同机已有的 MassMotion 进程。锁以运行账户及其临时目录为范围；同一台节点应使用一个专用账户、一份节点配置，避免不同账户独立调度。

代码位于 `src/crowd_control_agent/orchestration/dispatch/`，未新增独立实验脚本。已有 SDK worker 保持各自输入和输出契约。分发中心负责单次原生执行；题库的候选生成、观测筛选、评分和正式封存仍由对应的 `crowd-control` 实验流程负责。后续编排模块可以调用 `Center.submit()` 提交任务契约，随后用原有分析模块读取结果。

## 1. 配置节点

复制配置模板，之后编辑自己的文件：

```powershell
Copy-Item config/dispatch/center.example.json config/dispatch/center.local.json
```

`*.local.json` 已加入 Git 忽略。模板不包含实际密码或私钥内容；支持私钥路径，以及 `password_env`、`password_file` 或本地配置中的 `password`。密码只在中心用于认证，不进入命令参数、远端请求、任务归档和日志。默认本机节点开启，远端节点关闭；按模板增加节点，验收后设置 `enabled: true`。

| 配置 | 含义 |
| --- | --- |
| `center_id` / `state_dir` | 中心身份与队列、输入包、结果目录。保持稳定，重启沿用同一目录 |
| 中心 `min_free_disk_mb` | 回传与解压后需要保留的磁盘余量，默认 2048 MiB |
| `transport` | `local` 不需要 SSH；`ssh` 使用配置的服务器 |
| `platform` | `windows` 或 `linux_wine` |
| `host/user/port/identity_file` | SSH 地址、账户、端口、密钥文件；支持可选 `known_hosts_file` |
| `auth_method` | 可选 `key` 或 `password`。未指定时，有密码来源则使用密码，否则使用密钥；保留密码但改用密钥时显式填写 `key` |
| `password_env/password_file/password` | 三选一。分别引用中心进程环境变量、中心本地 UTF-8 文本文件、私有本地配置中的字符串。使用密码认证时不要求 `identity_file` |
| `python` | 节点上 Python 3.11 或更高版本的绝对路径，与 MassMotion 内嵌解释器分开 |
| `engine` | 原版 `MassMotionConsole.exe` 绝对路径 |
| `work_root` | 节点专用工作目录，首次必须为空或不存在；不可填写安装目录、用户主目录或已有实验目录 |
| `wine/wineprefix` | Linux 的 Wine 程序及运行环境绝对路径；使用该节点专用 prefix |
| `runtime_group` | 任务允许使用的运行环境分组，例如 `mm11012-windows-8t`、`mm11012-wine11-8t` |
| `min_free_memory_mb` | 节点保留给系统和其他应用的可用物理内存，不将交换空间算入可用内存 |
| `min_free_disk_mb` | 节点磁盘最低余量 |
| `max_cpu_busy_fraction` | 派发时 CPU 忙碌比例上限，0–1 |
| `max_threads_per_core` | 允许的仿真线程数与可用逻辑核数之比；4 核跑已登记的 8 线程需要设置为 2 |
| `cleanup.enabled` | 是否允许清理满足条件的已回传任务 |
| `cleanup.min_age_hours` | 已完成任务至少保留的小时数 |
| `cleanup.keep_last` | 保留最近多少个已确认收妥且尚未清理的任务 |
| `cleanup.max_workdir_mb` | 管理目录容量预算；不足时先尝试清理合格任务，仍不足则排队 |

第一次分配任务后，节点 ID 与地址、工作目录、解释器及运行环境绑定。要迁往另一台机器或更换环境，请使用新节点 ID；原节点信息保留到结果回收完成。资源阈值、密钥路径和启用状态可以调整。`probe` 在没有已分配任务时不会固定一个尚未配好的连接地址。

节点前提：Windows 已安装可运行的 MassMotion 与 Python；远端 Windows 配好 OpenSSH/SFTP。Linux 已准备可工作的 MassMotion 文件、Wine、`xvfb-run` 和 `xauth`。本中心不自动安装引擎或变更许可证。当前 Linux 实机验证使用 Wine 11，原版 11.0.12.0；环境准备见[兼容性记录](../record/2026-12-05_MassMotion原版EXE与SDK在Linux_Wine下的兼容性验证.md)。SSH 使用 `StrictHostKeyChecking=yes`，首次应先通过日常 SSH 流程核对并记录服务器指纹。

密码节点需要在中心解释器安装可选依赖 `python -m pip install -e ".[dispatch]"`，远端不需要 Paramiko。密码连接使用 Paramiko 的加密 SSH/SFTP，仍严格校验已有 `known_hosts`，不自动接受未知或变化的主机密钥。若节点同时填了密码和密钥，应明确 `auth_method`。支持将 `host` 写为 `地址:端口`，配置解析时拆开；若与显式非默认端口冲突则报错。

Windows SSH 节点通过同一账户的 S4U 计划任务运行 supervisor，账户必须有创建相应计划任务的权限。计划任务不保存账户密码、不需要保持远程桌面登录。任务名为 `CCDispatch-<身份摘要>`，没有周期触发器；只在派发时启动。任务目录达到清理条件时，一并删除相应已停止的计划任务定义。本机 `transport=local` 继续使用本机进程与既有容量锁。

## 2. 检查配置与资源

已安装命令入口时：

```powershell
crowd-control dispatch --config config/dispatch/center.local.json validate
crowd-control dispatch --config config/dispatch/center.local.json probe
```

直接从当前源码运行也可以：

```powershell
$env:PYTHONPATH = 'src'
C:/Python312/python.exe -m crowd_control_agent dispatch --config config/dispatch/center.local.json probe
```

`probe` 显示可用逻辑核、物理内存、CPU 忙碌比例、磁盘余量、已有 MassMotion 数量和节点任务记录，并初始化节点的专用目录与版本化 agent。Linux 对常见 cgroup v2 的 CPU 配额和内存限制也做约束。采样只用于当次准入，执行前会再检查一次。

## 3. 准备单任务

提供两个模板：

- `config/dispatch/tasks/runtime-probe.example.json`：自带官方 Journey_Simple 模型的安装路径，100 人；默认分到本机 Windows。
- `config/dispatch/tasks/itaewon-replay.example.json`：复用本机已经封存的梨泰院输入包，1,568 人；默认分到 Wine 运行组。该模板要求 `artifacts/massmotion-wine/2026-12-05/itaewon/input/` 已存在，缺失时应准备原始输入，不会自动用其他场景替代。

任务契约中的路径相对于任务 JSON 所在目录解析，支持绝对本地路径。中心将输入文件复制进带摘要的 ZIP；节点只接收任务需要的输入与 worker，原始模型不被覆盖。

| 字段 | 约定 |
| --- | --- |
| `label` | 可读任务名称，也参与内容身份；明确复测时使用新名称保留旧结果 |
| `cohort` | 一组需要平行对照的任务。相同组固定节点、运行组、线程数和引擎 EXE 摘要 |
| `resources.threads` | 已登记的仿真线程数，必须与 job 中一致，调度器不会自动下调 |
| `resources.min_cpu_cores` | 最低可用逻辑核数 |
| `resources.memory_mb` | 预计任务内存，准入要求可用内存至少为该值加节点保留量 |
| `resources.disk_mb` | 任务工作数据预算。准入按两倍预算预留空间，以容纳结果压缩包 |
| `resources.timeout_s` | 最长执行时间 |
| `job_file` | 现有 SDK worker 的原生任务 JSON，包含随机种子、客流等原始配置 |
| `worker` / `files` | worker 与所需模型、几何和辅助代码；辅助代码目录可整体打包 |
| `input_paths` | 将 job 的 JSON Pointer 字段绑定到包内输入。例如 `"/model": "model/controls.mm"` |
| `output_paths` | 将 job 字段绑定到任务输出。例如 `"/folder": "."` 或 `"/database": "people.mmdb"` |
| `thread_pointer` | 原生 job 中线程数字段位置，例如 `/simulation_threads` |
| `environment_key` | worker 读取原生 job 路径的环境变量，例如 `CROWD_CONTROL_URBAN_GATE1` |
| `bootstrap_project` | Console 启动时打开的包内模型 |
| `engine_sha256` | 目标 EXE 的 SHA-256；不匹配时失败并回传原因 |
| `required_outputs` / `receipt` | 必需结果与原生成功回执的 JSON Pointer；退出码为 0 本身不算完成 |

`memory_mb` 是准入估计，不是操作系统级的单进程内存硬限额。运行中每约两秒检查系统可用内存、磁盘余量、任务文件总量和超时；越界时停止自己启动的进程树并保留失败证据。CPU 通过线程设置与准入检查管理，Linux 另使用较低的调度优先级，不设独占核或 CPU 时间配额。

每个需要比较措施的“情景 × 种子”可以用一个 `cohort`，其措施分支保持在同一节点；独立情景使用不同 `cohort`，才能分散到多台机器。Windows 与 Wine 默认使用不同 `runtime_group`，不可只为提高并发而把一组正式对照拆开。引擎摘要只约束 EXE；完整 DLL/许可证/Wine 环境仍需节点管理员保持稳定，并通过运行组和单节点验证管理。

## 4. 提交与执行

```powershell
crowd-control dispatch --config config/dispatch/center.local.json submit config/dispatch/tasks/runtime-probe.example.json
crowd-control dispatch --config config/dispatch/center.local.json run --once
crowd-control dispatch --config config/dispatch/center.local.json status
```

`submit` 也接受多个任务 JSON。重复提交完全相同的任务会返回原任务 ID，不重复运行。修改种子或输入产生新 ID；明确复测同一输入时修改 `label`，保留同一个 `cohort`。一个已失败的任务也不会因重复提交而悄悄重跑。

持续分发和回收使用：

```powershell
crowd-control dispatch --config config/dispatch/center.local.json run
```

`run --once` 只做一轮调度与回收，不等仿真结束。持续模式按 `poll_seconds` 轮询，慢速上传期间仍可提交新任务。中心可在专用终端、计划任务或系统服务中运行。终止中心不会终止已启动的节点 supervisor；重新使用原配置执行 `run` 会先查询旧任务，再继续回收。修改节点配置后重启中心 `run` 以加载新设置。当前交付不安装开机服务，也不遗留持续派发进程。

未派发的任务可取消：

```powershell
crowd-control dispatch --config config/dispatch/center.local.json cancel <task_id>
```

`cancel` 仅接受未分配的 `QUEUED` 任务，不杀在跑仿真。`enabled: false` 阻止新任务派发，已分配任务仍会查询和回收。

## 5. 状态、结果与恢复

主要状态为 `QUEUED → ASSIGNED → STARTING → RUNNING → SUCCEEDED/FAILED`。取消为 `CANCELLED`；心跳超过 180 秒未更新时，中心显示 `UNKNOWN` 并占住节点，避免启动重复仿真。

中心先保存分配，再上传和启动。SSH 丢失启动响应时只查询原节点的同一个任务 ID；节点若已有记录，`start` 直接返回记录。节点没有记录时，仅在同一个节点继续安装/启动；不会因为网络超时把任务交给另一台机器。中心与节点控制操作均有文件锁。

`UNKNOWN` 需要检查节点的进程、`records/<task_id>.json`、`jobs/<task_id>/supervisor.log` 和 `output/console.log`。节点恢复并继续写心跳时，中心自行恢复显示；如果 supervisor 已崩溃且无法恢复，先保留原始记录并人工确认遗留进程，当前版本不自动判定死亡或清除该阻塞记录。明确重试应建立新的任务身份和经过核实的运行节点，不能直接把状态改回 `QUEUED`。

若节点记录仍是 `STARTING`，即尚未进入原生执行，可使用 `crowd-control dispatch --config <配置> resume-start <task_id>` 修复启动器。它验证节点状态和执行锁，保留原任务 ID、输入及请求；不会恢复已经进入 `RUNNING` 的任务。Windows 首次接入时发现 SSH 会结束普通 detached 子进程，因此改用计划任务，并通过这一入口恢复了尚未执行的原任务。

中心目录布局：

```text
state_dir/
  center.json              中心身份
  tasks/<task_id>.json      队列和最终状态，含完整原生任务
  bundles/<task_id>.zip     输入快照
  nodes/                   已绑定节点身份
  cohorts/、affinity/       对照组约束与固定节点
  results/<task_id>/
    result.zip             原始回传包
    collection.json        收妥记录，给出实际 output 路径
    extract-*/output/      原生结果、console.log、effective-job.json、runtime.json
  last-tick.json            最近的排队/节点错误原因
```

原生必需文件存在、成功回执满足契约且 `.mmdb` 的 SQLite `quick_check` 通过，节点才报告成功。中心再校验压缩包和每个结果文件的 SHA-256；把 `collection.json` 持久化后，才发送确认收妥 ACK。传输中断和校验失败保留远端文件，下一轮重试回传。失败任务的日志与回执同样回传，状态仍为失败。

## 6. 磁盘清理

```powershell
crowd-control dispatch --config config/dispatch/center.local.json cleanup
crowd-control dispatch --config config/dispatch/center.local.json cleanup --apply
```

第一条预览，第二条执行配置允许的清理。只有**已完成、中心确认收妥、超过保留时间、位于最近保留数量之外**的任务目录才可清理。新任务因磁盘或管理目录预算不足时，中心也会尝试这一范围内的清理；条件不满足则保持排队。

清理会校验目录归属标记、任务 ID、绝对边界、每个子项的链接/重解析点。只删除 `work_root/jobs/<task_id>`，保留状态记录作为防重墓碑。安装目录、Wine prefix、原始实验、未回传输出、运行中任务及中心的永久归档不会自动删除。中心磁盘需要由研究档案管理流程另行归档；空间不足时停止回收确认，远端不会因此丢失结果。中断上传和未登记的残留目录也不会自动删除，应核对后单独处理。

## 验证入口

```powershell
C:/Python312/python.exe -m pytest tests/test_dispatch.py tests/test_budget_methods.py tests/test_paper_b_benchmark.py -q
```

涵盖资源准入、同机容量共享、未知配置拒绝、输入变化、任务防重、断线恢复、不同节点派发、Windows PowerShell 调用、损坏回传保护、引擎摘要不匹配与安全清理。实机结果见对应的[分发中心验证记录](../record/2026-12-05_MassMotion任务分发中心验证.md)。

密码认证和四台节点的实际配置、容量及验收见[2026-12-06 接入记录](../record/2026-12-06_MassMotion四台服务器环境配置与密码认证验收.md)。
