using System;
using System.Collections.Generic;
using System.Diagnostics;
using System.IO;
using System.Reflection;
using System.Runtime.ExceptionServices;
using System.Text;
using System.Text.RegularExpressions;
using System.Threading;
using System.Threading.Tasks;
using TaleWorlds.Core;
using TaleWorlds.MountAndBlade;
using TaleWorlds.ModuleManager;

namespace YunyuDiag
{
    public static class RuntimeLog
    {
        private static readonly object Sync = new object();
        private static StreamWriter _writer;
        private static string _logPath;
        private static string _logDir;
        private static string _gameRoot;
        private static bool _initialized;
        private static int _pid;
        private static DateTime _startLocal;
        private static readonly Stopwatch Uptime = new Stopwatch();
        private static long _tickCount;
        private static double _lastTickMs = -1.0;
        private static DateTime _lastHeartbeat = DateTime.MinValue;
        private static string _lastState = "(none)";
        private static bool _monitorStarted;
        private static readonly Dictionary<string, int> FirstChanceSeen = new Dictionary<string, int>();
        private static long _firstChanceTotal;
        private static long _logLines;
        private static readonly Regex ModulesRegex = new Regex("_MODULES_\\*?(.*?)\\*?_MODULES_", RegexOptions.Singleline);

        [ThreadStatic]
        private static bool _inLog;

        public static string LogPath { get { return _logPath; } }
        public static string LogDir { get { return _logDir; } }

        private static string Fmt(DateTime t)
        {
            return t.ToString("yyyy-MM-dd HH:mm:ss.fff");
        }

        public static void Write(string tag, string message)
        {
            if (!_initialized && tag != "LOGGER_INIT") return;
            if (_inLog) return;
            _inLog = true;
            try
            {
                lock (Sync)
                {
                    if (_writer == null) return;
                    string line = "[" + Fmt(DateTime.Now) + "] [" + tag + "] " + message;
                    _writer.WriteLine(line);
                    _logLines++;
                }
            }
            catch
            {
            }
            finally
            {
                _inLog = false;
            }
        }

        private static void SafeWrite(string tag, string message)
        {
            try { Write(tag, message); } catch { }
        }

        public static void Init(string trigger)
        {
            if (_initialized)
            {
                SafeWrite("LOGGER_REINIT", "trigger=" + trigger + " existing=" + _logPath);
                StartCrashMonitor();
                return;
            }
            _initialized = true;
            _startLocal = DateTime.Now;
            _pid = Process.GetCurrentProcess().Id;
            Uptime.Start();

            try
            {
                string baseDir = AppDomain.CurrentDomain.BaseDirectory;
                DirectoryInfo di = new DirectoryInfo(baseDir.TrimEnd('\\', '/'));
                // baseDir = <game>\bin\Win64_Shipping_Client
                if (di.Parent != null && di.Parent.Parent != null)
                    _gameRoot = di.Parent.Parent.FullName;
                else
                    _gameRoot = baseDir;

                _logDir = Path.Combine(_gameRoot, "Modules", "zCENaoxiaoqi-crypt");
                Directory.CreateDirectory(_logDir);

                string ts = _startLocal.ToString("yyyy-MM-dd_HH-mm-ss-fff");
                _logPath = Path.Combine(_logDir, "launch_" + ts + ".log");
                int suffix = 1;
                while (File.Exists(_logPath))
                {
                    _logPath = Path.Combine(_logDir, "launch_" + ts + "_" + suffix + ".log");
                    suffix++;
                }

                FileStream fs = new FileStream(_logPath, FileMode.CreateNew, FileAccess.Write, FileShare.ReadWrite);
                _writer = new StreamWriter(fs, new UTF8Encoding(true));
                _writer.AutoFlush = true;

                try
                {
                    File.WriteAllText(Path.Combine(_logDir, "latest.txt"),
                        "file=" + Path.GetFileName(_logPath) + "\r\nstart=" + Fmt(_startLocal) + "\r\npid=" + _pid + "\r\n",
                        new UTF8Encoding(false));
                }
                catch { }

                Assembly self = typeof(RuntimeLog).Assembly;
                Write("LOGGER_INIT",
                    "module=zCENaoxiaoqi logger=" + self.GetName().Name + " version=" + self.GetName().Version +
                    " trigger=" + trigger + " log=" + _logPath);

                Write("HEADER", "=== 云雨殇歌 (Cloud-RainRequiem) 运行时启动日志 ===");
                Write("STARTUP",
                    "local_time=" + Fmt(_startLocal) + " utc_time=" + _startLocal.ToUniversalTime().ToString("yyyy-MM-dd HH:mm:ss.fff") +
                    " tz=" + TimeZoneInfo.Local.DisplayName + " pid=" + _pid);

                Write("ENV",
                    "machine=" + Environment.MachineName + " user=" + Environment.UserName +
                    " os=" + Environment.OSVersion.VersionString + " 64bit=" + Environment.Is64BitProcess +
                    " clr=" + Environment.Version + " cwd=" + Environment.CurrentDirectory);

                string exePath = "";
                try { exePath = Process.GetCurrentProcess().MainModule.FileName; } catch { }
                Write("ENV", "game_root=" + _gameRoot + " exe=" + exePath);
                Write("COMMAND_LINE", Environment.CommandLine);
                Write("THREADS", "processor_count=" + Environment.ProcessorCount);
                Write("MEMORY_INIT", DescribeMemory());

                WriteEnabledModules();
                Write("HOOKS", "registering AppDomain.UnhandledException / FirstChanceException / TaskScheduler.UnobservedTaskException");
                AppDomain.CurrentDomain.UnhandledException += OnUnhandledException;
                AppDomain.CurrentDomain.FirstChanceException += OnFirstChanceException;
                AppDomain.CurrentDomain.ProcessExit += OnProcessExit;
                TaskScheduler.UnobservedTaskException += OnUnobservedTaskException;

                StartCrashMonitor();
                Write("INIT_DONE", "elapsed_ms=" + Uptime.ElapsedMilliseconds);
            }
            catch (Exception ex)
            {
                SafeWrite("LOGGER_ERROR", "Init failed: " + ex);
            }
        }

        private static void WriteEnabledModules()
        {
            try
            {
                string cmd = Environment.CommandLine;
                Match m = ModulesRegex.Match(cmd);
                if (m.Success)
                {
                    string inner = m.Groups[1].Value;
                    string[] parts = inner.Split(new char[] { '*' }, StringSplitOptions.RemoveEmptyEntries);
                    Write("ENABLED_MODULES", "source=command_line count=" + parts.Length + " order=" + string.Join(" -> ", parts));
                    for (int i = 0; i < parts.Length; i++)
                        Write("ENABLED_MODULE", "#" + i + " id=" + parts[i]);
                }
                else
                {
                    Write("ENABLED_MODULES", "source=command_line _MODULES_ list not found in command line");
                }
            }
            catch (Exception ex)
            {
                Write("LOGGER_ERROR", "WriteEnabledModules cmdline: " + ex.Message);
            }

            try
            {
                int total = 0;
                int selected = 0;
                foreach (ModuleInfo mi in ModuleHelper.GetActiveModules())
                {
                    total++;
                    if (mi.IsSelected) selected++;
                    Write("MODULE_INFO",
                        "id=" + mi.Id + " name=" + mi.Name + " version=" + mi.Version +
                        " selected=" + mi.IsSelected + " official=" + mi.IsOfficial +
                        " folder=" + mi.FolderPath);
                }
                Write("MODULES_FOUND", "total=" + total + " selected=" + selected);

                ModuleInfo native = ModuleHelper.GetModuleInfo("Native");
                if (native != null)
                    Write("GAME_VERSION", "Native=" + native.Version);
            }
            catch (Exception ex)
            {
                Write("LOGGER_ERROR", "WriteEnabledModules ModuleHelper: " + ex);
            }
        }

        private static void StartCrashMonitor()
        {
            if (_monitorStarted) return;
            try
            {
                string dllDir = "";
                try { dllDir = Path.GetDirectoryName(typeof(RuntimeLog).Assembly.Location); } catch { }
                string monitorExe = string.IsNullOrEmpty(dllDir) ? "" : Path.Combine(dllDir, "YunyuCrashMonitor.exe");
                if (string.IsNullOrEmpty(monitorExe) || !File.Exists(monitorExe))
                {
                    string binDirFallback = Path.Combine(_gameRoot, "bin", "Win64_Shipping_Client");
                    monitorExe = Path.Combine(binDirFallback, "YunyuCrashMonitor.exe");
                }
                if (!File.Exists(monitorExe))
                {
                    Write("MONITOR_MISSING", monitorExe);
                    return;
                }
                ProcessStartInfo psi = new ProcessStartInfo();
                psi.FileName = monitorExe;
                psi.Arguments = "\"" + _pid + "\" \"" + _logPath + "\" \"" + _gameRoot + "\" \"" + Fmt(_startLocal) + "\"";
                psi.WorkingDirectory = Path.GetDirectoryName(monitorExe);
                psi.UseShellExecute = false;
                psi.CreateNoWindow = true;
                psi.WindowStyle = ProcessWindowStyle.Hidden;
                Process.Start(psi);
                _monitorStarted = true;
                Write("MONITOR_STARTED", "exe=" + monitorExe + " pid=" + _pid);
            }
            catch (Exception ex)
            {
                Write("MONITOR_ERROR", ex.ToString());
            }
        }

        private static string DescribeMemory()
        {
            try
            {
                Process p = Process.GetCurrentProcess();
                return "working_set_mb=" + (p.WorkingSet64 / 1048576.0).ToString("0.0") +
                       " private_mb=" + (p.PrivateMemorySize64 / 1048576.0).ToString("0.0") +
                       " gc_heap_mb=" + (GC.GetTotalMemory(false) / 1048576.0).ToString("0.0") +
                       " threads=" + p.Threads.Count;
            }
            catch (Exception ex)
            {
                return "mem_error=" + ex.Message;
            }
        }

        private static void OnUnhandledException(object sender, UnhandledExceptionEventArgs e)
        {
            try
            {
                Exception ex = e.ExceptionObject as Exception;
                Write("UNHANDLED_EXCEPTION",
                    "is_terminating=" + e.IsTerminating + " type=" + (ex != null ? ex.GetType().FullName : (e.ExceptionObject != null ? e.ExceptionObject.GetType().FullName : "null")) +
                    "\r\n" + (ex != null ? ex.ToString() : Convert.ToString(e.ExceptionObject)));
            }
            catch { }
        }

        private static void OnFirstChanceException(object sender, FirstChanceExceptionEventArgs e)
        {
            try
            {
                if (e == null || e.Exception == null) return;
                _firstChanceTotal++;
                Exception ex = e.Exception;
                string sig = ex.GetType().FullName + "|" + ex.Message + "|" + (ex.StackTrace ?? "").GetHashCode().ToString();
                int seen;
                lock (FirstChanceSeen)
                {
                    FirstChanceSeen.TryGetValue(sig, out seen);
                    seen++;
                    FirstChanceSeen[sig] = seen;
                }
                // 同一异常签名只记录前 5 次，之后每 200 次记录一次，避免刷屏
                if (seen <= 5 || (seen % 200 == 0))
                {
                    Write("FIRST_CHANCE",
                        "count_same=" + seen + " total=" + _firstChanceTotal + " type=" + ex.GetType().FullName +
                        " msg=" + ex.Message + "\r\n" + SafeStack(ex));
                }
            }
            catch { }
        }

        private static void OnUnobservedTaskException(object sender, UnobservedTaskExceptionEventArgs e)
        {
            try
            {
                Write("UNOBSERVED_TASK_EXCEPTION", e.Exception != null ? e.Exception.ToString() : "null");
            }
            catch { }
        }

        private static void OnProcessExit(object sender, EventArgs e)
        {
            try
            {
                Write("PROCESS_EXIT_EVENT", "managed ProcessExit fired uptime_ms=" + Uptime.ElapsedMilliseconds + " ticks=" + _tickCount + " memory=" + DescribeMemory());
            }
            catch { }
        }

        private static string SafeStack(Exception ex)
        {
            try
            {
                if (ex.StackTrace != null) return ex.StackTrace;
                return "(no stack)";
            }
            catch { return "(stack unavailable)"; }
        }

        public static void Event(string tag, string message)
        {
            SafeWrite(tag, message);
        }

        public static void Tick(float dt)
        {
            try
            {
                _tickCount++;
                double nowMs = Uptime.Elapsed.TotalMilliseconds;
                if (_lastTickMs >= 0.0)
                {
                    double gap = nowMs - _lastTickMs;
                    if (gap > 2000.0)
                    {
                        Write("FRAME_GAP", "wall_gap_ms=" + ((long)gap) + " dt=" + dt.ToString("0.0000") + " tick=" + _tickCount + " memory=" + DescribeMemory());
                    }
                }
                _lastTickMs = nowMs;

                if (_tickCount == 1)
                {
                    Write("FIRST_TICK", "uptime_ms=" + Uptime.ElapsedMilliseconds + " dt=" + dt.ToString("0.0000"));
                }

                if ((DateTime.Now - _lastHeartbeat).TotalSeconds >= 10.0)
                {
                    _lastHeartbeat = DateTime.Now;
                    string state = "(none)";
                    try
                    {
                        if (GameStateManager.Current != null && GameStateManager.Current.ActiveState != null)
                            state = GameStateManager.Current.ActiveState.GetType().FullName;
                    }
                    catch { }

                    if (state != _lastState)
                    {
                        Write("GAME_STATE_CHANGE", "old=" + _lastState + " new=" + state + " tick=" + _tickCount);
                        _lastState = state;
                    }

                    Write("HEARTBEAT",
                        "uptime_ms=" + Uptime.ElapsedMilliseconds + " ticks=" + _tickCount +
                        " state=" + state + " log_lines=" + _logLines + " " + DescribeMemory());
                }
            }
            catch (Exception ex)
            {
                SafeWrite("LOGGER_ERROR", "Tick: " + ex.Message);
            }
        }
    }

    public class RuntimeLoggerSubModule : MBSubModuleBase
    {
        private bool _loaded;

        protected override void OnSubModuleLoad()
        {
            RuntimeLog.Init("OnSubModuleLoad");
            base.OnSubModuleLoad();
            RuntimeLog.Event("SUBMODULE_LOAD", "class=" + GetType().FullName);
            _loaded = true;
        }

        protected override void OnSubModuleUnloaded()
        {
            RuntimeLog.Event("SUBMODULE_UNLOAD", "class=" + GetType().FullName);
            base.OnSubModuleUnloaded();
        }

        protected override void OnBeforeInitialModuleScreenSetAsRoot()
        {
            RuntimeLog.Event("EVENT", "OnBeforeInitialModuleScreenSetAsRoot (启动加载界面出现)");
            base.OnBeforeInitialModuleScreenSetAsRoot();
        }

        protected override void OnGameStart(Game game, IGameStarter gameStarterObject)
        {
            RuntimeLog.Event("EVENT", "OnGameStart game=" + (game != null ? game.GetType().FullName : "null") +
                                      " game_type=" + (game != null && game.GameType != null ? game.GameType.GetType().FullName : "null") +
                                      " starter=" + (gameStarterObject != null ? gameStarterObject.GetType().FullName : "null"));
            base.OnGameStart(game, gameStarterObject);
        }

        public override void BeginGameStart(Game game)
        {
            RuntimeLog.Event("EVENT", "BeginGameStart game=" + (game != null ? game.GetType().FullName : "null"));
            base.BeginGameStart(game);
        }

        public override void OnCampaignStart(Game game, object starterObject)
        {
            RuntimeLog.Event("EVENT", "OnCampaignStart");
            base.OnCampaignStart(game, starterObject);
        }

        public override void OnGameInitializationFinished(Game game)
        {
            RuntimeLog.Event("EVENT", "OnGameInitializationFinished");
            base.OnGameInitializationFinished(game);
        }

        public override void OnAfterGameInitializationFinished(Game game, object starterObject)
        {
            RuntimeLog.Event("EVENT", "OnAfterGameInitializationFinished");
            base.OnAfterGameInitializationFinished(game, starterObject);
        }

        public override void OnNewGameCreated(Game game, object initializerObject)
        {
            RuntimeLog.Event("EVENT", "OnNewGameCreated (新战役创建完成)");
            base.OnNewGameCreated(game, initializerObject);
        }

        public override void OnGameLoaded(Game game, object initializerObject)
        {
            RuntimeLog.Event("EVENT", "OnGameLoaded (存档加载完成)");
            base.OnGameLoaded(game, initializerObject);
        }

        public override void OnGameEnd(Game game)
        {
            RuntimeLog.Event("EVENT", "OnGameEnd (退出到主菜单/结束游戏) uptime_ms=" + "see log");
            base.OnGameEnd(game);
        }

        public override void OnMultiplayerGameStart(Game game, object starterObject)
        {
            RuntimeLog.Event("EVENT", "OnMultiplayerGameStart");
            base.OnMultiplayerGameStart(game, starterObject);
        }

        public override void OnBeforeMissionBehaviorInitialize(Mission mission)
        {
            RuntimeLog.Event("EVENT", "OnBeforeMissionBehaviorInitialize mission=" + (mission != null ? mission.GetType().FullName : "null") +
                                      " scene=" + SafeScene(mission));
            base.OnBeforeMissionBehaviorInitialize(mission);
        }

        public override void OnMissionBehaviorInitialize(Mission mission)
        {
            RuntimeLog.Event("EVENT", "OnMissionBehaviorInitialize scene=" + SafeScene(mission) +
                                      " mode=" + SafeMode(mission));
            base.OnMissionBehaviorInitialize(mission);
        }

        private static string SafeScene(Mission mission)
        {
            try { return mission != null && mission.SceneName != null ? mission.SceneName : "(null)"; }
            catch { return "(err)"; }
        }

        private static string SafeMode(Mission mission)
        {
            try { return mission != null ? mission.Mode.ToString() : "(null)"; }
            catch { return "(err)"; }
        }

        protected override void OnApplicationTick(float dt)
        {
            RuntimeLog.Tick(dt);
            base.OnApplicationTick(dt);
        }
    }
}
