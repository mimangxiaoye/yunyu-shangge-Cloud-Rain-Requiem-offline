using System;
using System.Collections.Generic;
using System.Diagnostics;
using System.Globalization;
using System.IO;
using System.Text;
using System.Text.RegularExpressions;
using System.Threading;

namespace YunyuDiag
{
    internal static class Program
    {
        private static readonly object Sync = new object();
        private static StreamWriter _log;
        private static readonly Regex ErrorRegex = new Regex(
            "(error|exception|fatal|crash|assert|missing|failed|failure|cannot|could not|unable|invalid|null reference|not found|out of memory|access violation|warning)",
            RegexOptions.IgnoreCase | RegexOptions.Compiled);
        private static readonly Regex NoiseRegex = new Regex(
            "(Unable to find particle system|Unable to recover legacy particle system|Emitter hierarchy does not match|Unable to find item to add dependency|Waiting for an exception event|Debuggee message: #TW#crash_tags)",
            RegexOptions.IgnoreCase | RegexOptions.Compiled);

        private static string Fmt(DateTime t) { return t.ToString("yyyy-MM-dd HH:mm:ss.fff"); }

        private static void Write(string tag, string msg)
        {
            try
            {
                lock (Sync)
                {
                    if (_log == null) return;
                    _log.WriteLine("[" + Fmt(DateTime.Now) + "] [" + tag + "] " + msg);
                }
            }
            catch { }
        }

        private static int Main(string[] args)
        {
            if (args.Length < 3)
            {
                Console.Error.WriteLine("usage: YunyuCrashMonitor.exe <pid> <logPath> <gameRoot> [startLocal]");
                return 2;
            }
            int pid = int.Parse(args[0]);
            string logPath = args[1];
            string gameRoot = args[2];
            DateTime startLocal = args.Length > 3 ? DateTime.ParseExact(args[3], "yyyy-MM-dd HH:mm:ss.fff", CultureInfo.InvariantCulture) : DateTime.Now;

            try
            {
                string logDir = Path.GetDirectoryName(logPath);
                Directory.CreateDirectory(logDir);
                FileStream fs = new FileStream(logPath, FileMode.Append, FileAccess.Write, FileShare.ReadWrite);
                _log = new StreamWriter(fs, new UTF8Encoding(false));
                _log.AutoFlush = true;
            }
            catch
            {
                return 3;
            }

            Write("MONITOR", "external crash monitor started pid=" + pid + " game_root=" + gameRoot + " log=" + logPath + " start=" + Fmt(startLocal));

            string programData = Path.Combine(Environment.GetFolderPath(Environment.SpecialFolder.CommonApplicationData), "Mount and Blade II Bannerlord");
            string rglDir = Path.Combine(programData, "logs");
            string crashDir = Path.Combine(programData, "crashes");
            string rglLog = Path.Combine(rglDir, "rgl_log_" + pid + ".txt");
            string rglErr = Path.Combine(rglDir, "rgl_log_errors_" + pid + ".txt");
            string watchdog = Path.Combine(rglDir, "watchdog_log_" + pid + ".txt");

            long posRgl = 0, posErr = 0, posWatch = 0;
            Stopwatch uptime = Stopwatch.StartNew();
            DateTime launchWall = DateTime.Now;

            Process proc = null;
            bool exited = false;
            int exitCode = -999;
            try
            {
                proc = Process.GetProcessById(pid);
                proc.EnableRaisingEvents = true;
            }
            catch (Exception ex)
            {
                Write("MONITOR_WARN", "process not found at monitor start: " + ex.Message);
                exited = true;
            }

            while (!exited)
            {
                try
                {
                    if (proc == null || proc.HasExited)
                    {
                        exited = true;
                        if (proc != null) exitCode = proc.ExitCode;
                        break;
                    }
                }
                catch (Exception ex)
                {
                    Write("MONITOR_WARN", "process poll error: " + ex.Message);
                    exited = true;
                    break;
                }

                posRgl = TailFile(rglLog, posRgl, "RGL", true);
                posErr = TailFile(rglErr, posErr, "RGL-ERR", false);
                posWatch = TailFile(watchdog, posWatch, "WATCHDOG", true);

                Thread.Sleep(500);
            }

            // 进程已退出，读取剩余日志
            posRgl = TailFile(rglLog, posRgl, "RGL", true);
            posErr = TailFile(rglErr, posErr, "RGL-ERR", false);
            posWatch = TailFile(watchdog, posWatch, "WATCHDOG", true);

            uint ucode = unchecked((uint)exitCode);
            string codeDesc = DescribeExitCode(ucode);
            bool isCrash = exitCode != 0;
            Write("PROCESS_EXIT",
                "exit_code=" + exitCode + " hex=0x" + ucode.ToString("X8") + " (" + codeDesc + ") uptime_ms=" + uptime.ElapsedMilliseconds +
                (isCrash ? "  <== 检测到异常退出/崩溃" : "  (正常退出)"));

            // 归档 RGL 原始日志
            try
            {
                string archiveDir = Path.Combine(Path.GetDirectoryName(logPath), "rgl");
                Directory.CreateDirectory(archiveDir);
                string stamp = startLocal.ToString("yyyy-MM-dd_HH-mm-ss-fff");
                CopyIfExists(rglLog, Path.Combine(archiveDir, "rgl_log_" + stamp + "_pid" + pid + ".txt"));
                CopyIfExists(rglErr, Path.Combine(archiveDir, "rgl_log_errors_" + stamp + "_pid" + pid + ".txt"));
                CopyIfExists(watchdog, Path.Combine(archiveDir, "watchdog_log_" + stamp + "_pid" + pid + ".txt"));
            }
            catch (Exception ex)
            {
                Write("MONITOR_WARN", "archive rgl failed: " + ex.Message);
            }

            // 扫描 crashes 目录中本次启动后新增/修改的文件
            try
            {
                if (Directory.Exists(crashDir))
                {
                    string[] files = Directory.GetFiles(crashDir, "*", SearchOption.AllDirectories);
                    int found = 0;
                    foreach (string f in files)
                    {
                        DateTime lm = File.GetLastWriteTime(f);
                        if (lm >= launchWall.AddSeconds(-5))
                        {
                            found++;
                            Write("CRASH_DUMP_FOUND", f + " size=" + new FileInfo(f).Length + " modified=" + Fmt(lm));
                        }
                    }
                    Write("CRASH_DIR_SCAN", "dir=" + crashDir + " new_or_modified_files=" + found);
                }
                else
                {
                    Write("CRASH_DIR_SCAN", "dir not exists: " + crashDir);
                }
            }
            catch (Exception ex)
            {
                Write("MONITOR_WARN", "scan crashes failed: " + ex.Message);
            }

            Write("MONITOR", "external crash monitor exiting");
            try { _log.Flush(); _log.Dispose(); } catch { }
            return 0;
        }

        private static string DescribeExitCode(uint code)
        {
            switch (code)
            {
                case 0: return "STATUS_OK / 正常退出";
                case 0xC0000005: return "STATUS_ACCESS_VIOLATION / 内存访问冲突(常见原生崩溃)";
                case 0xC0000409: return "STATUS_STACK_BUFFER_OVERRUN / 栈溢出或快速失败";
                case 0xC00000FD: return "STATUS_STACK_OVERFLOW / 栈溢出";
                case 0xC0000374: return "STATUS_HEAP_CORRUPTION / 堆损坏";
                case 0xC0000006: return "STATUS_IN_PAGE_ERROR / 分页读取错误";
                case 0xE0434352: return ".NET 未处理异常";
                case 0xE06D7363: return "C++ 未处理异常";
                default: return "非零退出码(可能崩溃或被外部终止)";
            }
        }

        private static void CopyIfExists(string src, string dst)
        {
            try
            {
                if (File.Exists(src))
                {
                    string dir = Path.GetDirectoryName(dst);
                    if (dir != null) Directory.CreateDirectory(dir);
                    File.Copy(src, dst, true);
                    Write("RGL_ARCHIVE", "copied " + src + " -> " + dst + " size=" + new FileInfo(dst).Length);
                }
            }
            catch (Exception ex)
            {
                Write("MONITOR_WARN", "copy failed: " + src + " : " + ex.Message);
            }
        }

        private static long TailFile(string path, long pos, string tag, bool filter)
        {
            try
            {
                if (!File.Exists(path)) return pos;
                FileStream fs = new FileStream(path, FileMode.Open, FileAccess.Read, FileShare.ReadWrite | FileShare.Delete);
                try
                {
                    if (pos > fs.Length) pos = 0; // 日志被轮转/重写
                    fs.Seek(pos, SeekOrigin.Begin);
                    StreamReader sr = new StreamReader(fs, Encoding.UTF8);
                    string line;
                    while ((line = sr.ReadLine()) != null)
                    {
                        if (line.Length == 0) continue;
                        if (!filter || (ErrorRegex.IsMatch(line) && !NoiseRegex.IsMatch(line)))
                            Write(tag, line);
                    }
                    pos = fs.Position;
                }
                finally
                {
                    fs.Dispose();
                }
            }
            catch (Exception ex)
            {
                Write("MONITOR_WARN", "tail " + tag + " error: " + ex.Message);
            }
            return pos;
        }
    }
}
