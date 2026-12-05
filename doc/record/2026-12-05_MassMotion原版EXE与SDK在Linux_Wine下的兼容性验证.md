# MassMotion 原版 EXE 与 SDK 在 Linux Wine 下的兼容性验证

日期：2026-12-05。性质：平台兼容性测试，不属于论文 A/B/C 的效果实验。

## 结论

在腾讯云 Ubuntu 24.04.4 LTS x86-64 服务器上，WineHQ Wine 11.0 成功运行从本机安装目录复制的 MassMotion 11.0.12.0：命令行仿真完成，嵌入式 Python SDK 能创建仿真、逐帧推进，并从结果库读取行人 ID 和三维坐标。未转换 EXE/DLL、未修改仿真引擎或许可证组件。原安装目录纳入清单的 1,009 个文件逐一通过 SHA-256 核验，无内容变化。

这是 Windows 程序在 Linux Wine 兼容环境中的运行验证，不是 Linux 原生 Python 直接加载 Windows SDK 的验证。

## 环境和产物

- 主机：`ubuntu@118.25.173.160:22`；实际有效密钥为本地 `~/.ssh/keys/dev.pem`。私钥未上传。
- 系统：Ubuntu 24.04.4 LTS、x86-64，4 个逻辑 CPU，约 3.6 GiB 内存。
- 远端工作目录：`/home/ubuntu/massmotion-wine-test-20261205`。
- 安装文件：工作目录下 `MassMotion/`，原始压缩包为 `massmotion.tar.gz`。
- 成功使用的 Wine：`winehq/opt/wine-stable/bin/wine`，版本 `wine-11.0`；官方 Noble 包版本 `11.0.0.0~noble-1`。两个 AMD64 包在工作目录解包使用，没有将其设为全局默认 Wine。
- Ubuntu 仓库 Wine 9.0、Xvfb、xauth、cabextract 及依赖通过 apt 安装；安装记录为 18 个新增包、0 个升级包。未执行系统升级、重启或重启既有业务服务。
- 独立 Wine 环境：成功环境为 `prefix11/`，失败的 Wine 9 环境保留在 `prefix/`。
- 原生 SDK 解释器：MassMotion 内嵌 Windows Python 3.7.1，AMD64。
- 每次只运行一个仿真，线程配置为 8；SDK 仿真使用共用框架 `orchestration.native_capacity.launch_console` 调度，并保存进程回执。

测试目录约占 3.0 GiB，结束时根分区约有 6.8 GiB 可用。没有安装 wine32；本次验证的 EXE 与原生 DLL 均为 x64。独立 SDK、需要 32 位组件的功能不在本次范围内。

## 尝试与结果

| 环境/操作 | 结果 | 证据 |
| --- | --- | --- |
| Ubuntu Wine 9.0：原版 EXE 帮助、命令行仿真 | 返回 222，无结果库 | `logs/console-help-debug.log`、`logs/console-simulation-debug.log` |
| Wine 9.0：微软原版 VC++ 14.44.35211 DLL 放置于独立程序副本旁 | 确认加载 native VC++ DLL，仍返回 222 | `logs/wine9-help-applocal-vc.log` |
| Wine 9.0：禁用 Mono/HTML 加载 | 仍返回 222 | `logs/wine9-help-no-mono.log` |
| Wine 11.0：首次环境初始化 | 等待 Wine Mono Installer 对话框，超时后结束该测试环境进程 | `logs/wine11-boot.log` |
| Wine 11.0：`WINEDLLOVERRIDES=mscoree,mshtml=` 初始化 | 返回 0 | `logs/wine11-boot-no-mono.log` |
| Wine 11.0：原版 EXE 帮助 | 返回 0，正常打印命令参数 | `logs/wine11-help-no-mono.log` |
| Wine 11.0：官方 Journey_Simple 示例，人数倍率 0.1 | 返回 0，10 人全部完成 | `logs/wine11-simulation.log` |
| Wine 11.0：嵌入式 SDK，官方示例原人数 | 返回 0，100 人全部完成，读取坐标成功 | `results/sdk-probe.json`、`results/sdk-process.json` |

Wine 9 日志中的单步异常位于 `Oasys.Oawsl.Wrapper.1.1.1.dll` 映像范围，随后出现 `NtRaiseHardError 50000018`。这只能定位失败阶段，不能据此断定具体授权失败原因。Wine 11 成功运行使用原始安装文件与 Wine 自带 C++ 运行库，不依赖另行提取的 VC++ DLL。

## 仿真与 SDK 核验

| 指标 | 命令行仿真 | SDK 仿真 |
| --- | ---: | ---: |
| 仿真时间 | 900 秒 | 900 秒 |
| 帧率 | 5 Hz | 5 Hz |
| 结果帧数 | 4,500 | 4,500 |
| 创建/完成行人数 | 10/10 | 100/100 |
| 错误移除人数 | 0 | 0 |
| SDK 逐帧读出的行人记录数 | 955 | 9,958 |
| SDK 读出的唯一行人 ID 数 | 10 | 100 |
| SDK 读取的峰值在场人数 | 7 | 63 |
| SQLite `integrity_check` | `ok` | `ok` |

SDK 调用链为 `import massmotion_11_0` → `Sdk.is_embedded()` → `Project.open()` → `SimulationOptions.set_thread_count(8)` / `set_random_seed(20261205)` → `Simulation.create()` → 4,500 次 `step()` → `Database.open()` → 全部帧的 `get_frame_data()` / `get_position()`。SDK 自报创建与删除计数均为 100，原生日志另行确认 100 人成功完成、0 人错误移除、0 人残留。

SDK 仿真循环实测约 5.073 秒；这是该服务器、该小模型和本次调用的耗时，未作 Windows 速度对照。SDK 第 21 帧读出行人 1001 的位置 `[0.4583006203174591, 0.0, 4.155647277832031]`。

命令行日志曾显示 `Total agent frames recorded to disk: 0`，但实际数据库有 4,500 帧，SDK 成功读取 955 条行人帧记录，因此该日志行不能作为轨迹为空的判据。命令行示例还提示原工程工作路径 `C:/TEMP` 不存在；SDK 探针显式设置输出工作目录后完成验证。

## 复现入口

探针实现保存在 [runtime_probe_sdk.py](../../src/crowd_control_agent/simulation/runtime_probe_sdk.py)。它使用 JSON 配置，拒绝覆盖已有结果库与回执；嵌入式环境由宿主管理 SDK 生命周期，独立环境显式初始化与释放。

完整 SDK 命令、环境变量和输入配置保存于远端 `logs/sdk-invocation.json`，进程回执保存在 `results/sdk-process.json`。重跑时使用新的数据库和回执路径，并通过共用调度器启动。

以下是在该服务器手工核验原始 EXE 的命令形态，输出名称每次应更换：

```bash
cd /home/ubuntu/massmotion-wine-test-20261205
export WINEPREFIX="$PWD/prefix11"
export WINEARCH=win64
export WINEDEBUG=-all
export WINEDLLOVERRIDES='mscoree,mshtml='

timeout -k 5s 120s nice -n 10 xvfb-run -a \
  "$PWD/winehq/opt/wine-stable/bin/wine" \
  "$PWD/MassMotion/MassMotionConsole.exe" \
  --project 'Z:\home\ubuntu\massmotion-wine-test-20261205\MassMotion\Examples\Journey_Simple.mm' \
  --simulation 'Z:\home\ubuntu\massmotion-wine-test-20261205\results\journey-new.mmdb' \
  --threads 8 --seed 20261205 --popscale 0.1
```

这里的 `mscoree,mshtml=` 用于避免首次环境配置等待 Mono/HTML 安装界面。本次原生仿真链路不需要它们；不能据此认定依赖 .NET 或 HTML 的其他功能可用。

## 证据和边界

- [机器可读验证摘要](assets/2026-12-05_MassMotion_Wine兼容性验证.json)。
- 本地完整日志、两份数据库、配置和原始文件清单：[evidence.tar.gz](../../artifacts/massmotion-wine/2026-12-05/evidence.tar.gz)。SHA-256：`40155ae88c7009555c2e2d1bd0c218a3c519ec9a828424c98133291f4dde8635`，与远端归档一致。
- 原安装包 SHA-256：`c754bf00121cbb82369753bebebbba7c0f8bc456c2e2a271f26a63b35fab745c`。
- SDK 结果库 SHA-256：`87012b95df1b4de9069e5bc8d6c727c60a34de5c3f3c335fc82568191eab6d76`。
- Wine 包直接取自 [WineHQ 官方 Noble 软件包仓库](https://dl.winehq.org/wine-builds/ubuntu/dists/noble/main/binary-amd64/Packages.gz)，下载文件逐一核对该仓库列出的 SHA-256。VC++ 对照使用微软官方重分发包，并在 Windows 本机确认 Microsoft Corporation 签名有效。

本次验证覆盖一个官方小模型。尚未验证本项目外滩等大型场景、长时间批次、Windows/Linux 数值一致性、视频导出与图形界面、独立安装版 SDK，以及 Linux 原生 Python 进程内直接加载。既有论文实验没有迁移或重跑。当前可采用的架构是 Linux Python 调度 Wine 子进程，由 MassMotionConsole 中的嵌入式 SDK 执行仿真并交换文件。
