# MassMotion 四台服务器环境配置与密码认证验收

日期：2026-12-06。基于[分发中心使用说明](../plans/2026-12-05_MassMotion仿真任务分发中心使用说明.md)。实际配置保存在忽略的 `config/dispatch/center.local.json`；公开证据为[节点验收摘要](assets/2026-12-06_massmotion_nodes_acceptance.json)，完整安装日志及结果位于 `artifacts/dispatch-onboarding-20261206/` 和 `artifacts/dispatch-center/`。

## 已配置节点

四台远端均已通过真实原生仿真和结果回传验证，并在本地配置中启用。本机节点继续保留原来的全机最多两个任务、每任务 8 线程限制。本轮没有启动常驻中心服务；后续使用原配置执行 `crowd-control dispatch --config config/dispatch/center.local.json run`。

| 节点 | 系统、逻辑核与物理内存 | 认证 | 环境处理 | 最终探测可用磁盘 |
| --- | --- | --- | --- | ---: |
| linux-01 | Ubuntu 24.04，4 核，3.6 GiB | 现有有效密钥 | 复用前次验证的 MassMotion 11.0.12、Wine 11 与 prefix | 6.30 GiB |
| linux-02 | Ubuntu 24.04，2 核，3.8 GiB | 密码 SSH/SFTP | 安装 27 个依赖包、解包原版引擎和 Wine 11，初始化独立 prefix | 44.44 GiB |
| linux-03 | Ubuntu 24.04，4 核，3.6 GiB | 用户补充的密钥 | 安装 11 个图形依赖包、原版引擎与 Wine 11；完成授权清理 | 6.46 GiB |
| windows-01 | Windows Server 2022，16 核，16 GiB | 用户补充的管理员密钥 | 复用已有 MassMotion 与归档目录内可用的 Python 3.12，配置 S4U 计划任务启动器 | 17.41 GiB |

安装依赖未升级既有软件包；linux-03 的 needrestart 提示保留为延期重启，本次未重启其业务服务。两台新增 Linux 的原始引擎 1,009 个文件逐一通过 SHA-256 校验，使用原版 EXE/DLL，未改许可证。两份 Wine 11 官方安装包经摘要核对后解包到节点专用 runtime 目录，没有替换系统默认 Wine。

MassMotionConsole 的共同 SHA-256 为 `50708cda0dd6266c9166e1f75a70ca7df94daf5f34f6a9d1f5d4acb329d5f6ef`。源安装压缩包 SHA-256 为 `c754bf00121cbb82369753bebebbba7c0f8bc456c2e2a271f26a63b35fab745c`。安装清单和实际目录见 `linux-02-installation.json`、`linux-03-installation.json`。

## 认证与后台执行适配

分发器新增 `password`、`password_env`、`password_file` 三种互斥密码来源；密码认证使用中心端可选依赖 Paramiko，文件传输使用 SFTP。保留 OpenSSH 密钥连接，新增 `auth_method` 显式选择。密码节点可以不填 `identity_file`。服务器地址中的端口自动规范为独立字段，冲突端口报错。

私钥内容与密码没有写入提交；密码未进入子进程命令行、远端请求或结果日志。实际检查了四台节点的每份 `request.json`，其中均没有 `password/password_env/password_file/identity_file/known_hosts_file` 字段。主机指纹登记在本机既有 `known_hosts` 中，后续连接继续严格校验。

Windows SSH 实测暴露了普通 detached 子进程在会话结束后不能持续执行的问题：原任务停留在 `STARTING`，没有 supervisor 或原生进程，日志为空。现改为同一账户的 S4U 计划任务，使用原有 Python，无需把账户密码交给计划任务。通过 `resume-start` 保留原任务身份修复了这个未执行的任务；再新提交一个任务，验证正常派发入口也能在 SSH 退出后独立完成。执行锁与 `STARTING` 状态检查阻止恢复已进入 `RUNNING` 的任务。

最后一份 Windows 结果曾在 SCP 新建连接时超时。中心再次查询原任务并下载成功，没有重跑仿真，最终五份结果均为 `SUCCEEDED` 且 `acknowledged=true`。

## 容量与清理策略

所有远端一次只执行一个中心任务。线程设置仍为已登记的 8 线程；2 核节点显式设置 `max_threads_per_core=4`，并把 CPU 忙碌准入上限设为 0.75，执行时使用较低调度优先级。两个示例任务的 `min_cpu_cores` 改为 2，线程数不变；有更高最低核数要求的任务仍不会被派给它。

| 节点 | 保留可用内存 | 保留磁盘 | 任务目录预算 | 已回收结果的远端保留数量 |
| --- | ---: | ---: | ---: | ---: |
| linux-01 | 512 MiB | 2048 MiB | 3072 MiB | 1 |
| linux-02 | 1024 MiB | 2048 MiB | 8192 MiB | 2 |
| linux-03 | 768 MiB | 1024 MiB | 1536 MiB | 0 |
| windows-01 | 2048 MiB | 4096 MiB | 10240 MiB | 2 |

远端保留时间下限设为 0：出现空间压力时，可立即清理满足数量条件、已完成并经中心校验收妥的旧任务目录。中心归档保留。Windows 相应的已停止计划任务定义随任务目录一并清理。未回收、运行中或身份不明的任务仍受保护。

linux-03 最初仅余约 2.5 GB。经用户明确授权，将旧 systemd 日志清理至约 220 MiB，并清理约 160 MiB 的 apt 缓存，操作后可用空间约 4.6 GiB。安装完成后另删除了本次上传且已校验的安装压缩包，保留安装清单和日志。本次没有清理其约 23 GB 的录像或业务数据，也没有修改系统日志的长期保留配置。最终磁盘快照与安装时快照不同，均保留于证据中；最终变化不全部归因于本次清理。

## 原生验收

各节点均使用官方 Journey_Simple 场景、随机种子 42、8 线程。每个任务完成 4,500 步，创建和离开行人数均为 100，SDK 全帧读取成功，`.mmdb` 通过 SQLite 检查；中心核对归档与逐文件摘要后才发送 ACK。

| 节点/用途 | 任务 ID 前缀 | SDK 仿真循环耗时 |
| --- | --- | ---: |
| linux-01 | `918a42a257af` | 5.00 秒 |
| linux-02，密码完整流程 | `e3694ba03aa7` | 4.23 秒 |
| linux-03 | `05740961f70c` | 4.32 秒 |
| windows-01，恢复未启动任务 | `76331a682ec2` | 2.53 秒 |
| windows-01，新计划任务正常派发 | `c76ed0f5ead1` | 2.38 秒 |

这里是小场景功能验收，耗时不含上传、启动、回传，不能用于推断复杂题库的吞吐或跨平台轨迹一致性。完整任务 ID、结果包摘要、运行 agent 摘要、资源快照与凭据字段检查均列在机器可读摘要中。最终四台远端均无在跑的 MassMotion 进程；本机既有研究批次仍按原调度运行。

代码回归：`C:/Python312/python.exe -m pytest tests/test_dispatch.py tests/test_budget_methods.py tests/test_paper_b_benchmark.py -q`，80 项通过，覆盖密码配置与脱敏、SFTP、显式密钥选择、Windows S4U 启动、未启动任务恢复、原有资源和防重约束。
