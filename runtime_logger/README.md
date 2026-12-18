# 云雨殇歌 运行时日志组件（YunyuDiag / YunyuCrashMonitor / PopupGuard）

每次游戏启动都会自动在游戏目录 `Modules\zCENaoxiaoqi-crypt\` 下新建一个毫秒级时间戳日志：
`launch_YYYY-MM-DD_HH-mm-ss-fff.log`（并更新 `latest.txt`），用于定位 MOD/其他 MOD 导致的卡死、报错与崩溃。

## 组成

- `RuntimeLogger.cs` → 编译为 `YunyuDiag.dll`，通过 `Modules\zCENaoxiaoqi\SubModule.xml` 的 `<SubModules>` 自动加载（`YunyuDiag.RuntimeLoggerSubModule`）。
- `PopupGuard.cs` → 同一 `YunyuDiag.dll` 内的 `YunyuDiag.PopupGuardSubModule`，注册在 `Modules\HFor1.2\SubModule.xml` 的 `<SubModules>` 最前面（早于 Hom.dll 加载）。它用 Harmony 把 `System.Windows.Forms.MessageBox.Show` 的所有重载前缀替换为直接返回 `DialogResult.OK`，从而屏蔽原 HFor1.2 模块启动时弹出的反倒卖弹窗（标题「Q群690071589(不用管我，我自己会关闭)」，内容「抵制倒卖，从我做起！倒卖狗必断子绝孙」）。命中时日志写入 `[POPUP_BLOCKED]`。
- `YunyuCrashMonitor.cs` → 编译为 `YunyuCrashMonitor.exe`，由日志模块在游戏启动时自动拉起，作为外部看门狗：
  - 实时跟踪 `rgl_log_<pid>.txt`、`rgl_log_errors_<pid>.txt`、`watchdog_log_<pid>.txt` 中的错误/警告；
  - 游戏退出/崩溃时记录退出码（含 0xC0000005 等崩溃码说明）与本次启动耗时；
  - 把 RGL 原始日志归档到 `Modules\zCENaoxiaoqi-crypt\rgl\`；
  - 扫描 `C:\ProgramData\Mount and Blade II Bannerlord\crashes` 中本次启动后新增的转储文件。
- 日志文件直接写入 `Modules\zCENaoxiaoqi-crypt\`（即使原加密模块目录不在也会自动创建）。

## 日志内容

- 启动时间（本地/UTC，精确到毫秒）、PID、机器名、用户、系统/CLR 版本、游戏目录与命令行；
- 从命令行 `_MODULES_*...*_MODULES_` 解析出的全部已启用 MOD 及加载顺序；
- `ModuleHelper.GetModules()` 扫描到的全部模块（ID/名称/版本/目录/是否选中）与 Native 游戏版本；
- 子模块加载、主菜单加载界面、新战役/读档/游戏结束、任务与场景开始、游戏状态切换；
- 每 10 秒心跳（运行时长、tick 数、当前 GameState、内存、线程数）与帧间隔 >2 秒卡顿记录；
- `AppDomain.UnhandledException`（未处理异常）、`FirstChanceException`（按异常签名去重限流）、`TaskScheduler.UnobservedTaskException`；
- 外部看门狗写入的 `[RGL]`/`[RGL-ERR]`/`[WATCHDOG]` 关键行、`[PROCESS_EXIT]` 退出码、`[CRASH_DUMP_FOUND]` 转储位置。

## 编译与安装

1. `build.ps1`：用 `C:\Windows\Microsoft.NET\Framework64\v4.0.30319\csc.exe` 引用游戏 `bin\Win64_Shipping_Client` 下的
   `TaleWorlds.MountAndBlade.dll / TaleWorlds.Core.dll / TaleWorlds.Library.dll / TaleWorlds.ModuleManager.dll / TaleWorlds.DotNet.dll / TaleWorlds.ObjectSystem.dll`
   与 `netstandard.dll` facade 编译出 `YunyuDiag.dll`、`YunyuCrashMonitor.exe`。
2. `install_logger.py`：复制到 `Modules\zCENaoxiaoqi\bin\Win64_Shipping_Client\`，并在 `zCENaoxiaoqi\SubModule.xml` 中加入 SubModule 项（幂等）。
3. 启动游戏即生效，无需额外勾选或脚本。
