using System;
using System.Diagnostics;
using System.IO;
using System.Reflection;
using System.Windows.Forms;

[assembly: AssemblyTitle("AgiCode")]
[assembly: AssemblyDescription("AgiCode desktop launcher")]
[assembly: AssemblyCompany("AGICODE, INC.")]
[assembly: AssemblyProduct("AgiCode")]
[assembly: AssemblyFileVersion("1.0.0.0")]
[assembly: AssemblyVersion("1.0.0.0")]

namespace AgiCodeLauncher
{
    internal static class Program
    {
        [STAThread]
        private static int Main(string[] args)
        {
            string dir = Path.GetDirectoryName(Application.ExecutablePath);
            string runtime = Path.Combine(dir, "AgiCode-runtime.exe");
            string logPath = Path.Combine(dir, "AgiCode-launcher.log");
            Log(logPath, "launcher start; args=" + string.Join(" ", args));
            if (!File.Exists(runtime))
            {
                Log(logPath, "runtime missing: " + runtime);
                MessageBox.Show(
                    "AgiCode-runtime.exe was not found beside this launcher.\r\nExtract the complete AgiCode archive before running.",
                    "AgiCode",
                    MessageBoxButtons.OK,
                    MessageBoxIcon.Error);
                return 2;
            }

            // Stock Electron 45.4.1 exits before opening a window on elevated
            // Windows sessions unless Chromium's sandbox is disabled. Pass the
            // switch at process creation, which is earlier than app main JS.
            string commandLine = "--no-sandbox";
            bool hasUserDataDir = false;
            foreach (string arg in args)
            {
                commandLine += " " + QuoteArgument(arg);
                if (arg.StartsWith("--user-data-dir=", StringComparison.OrdinalIgnoreCase))
                {
                    hasUserDataDir = true;
                }
            }
            string profile = ChooseProfile(dir, logPath);
            if (!hasUserDataDir && profile != null)
            {
                // The Electron profile left by the original custom AgiCode runtime
                // can make stock Electron 45.4.1 abort during Crashpad startup
                // (exit -36861 / "crashpad_client_win.cc:887 not connected").
                // Give the rebuilt app its own clean profile directory.
                commandLine += " --user-data-dir=" + QuoteArgument(profile);
                Log(logPath, "using rebuilt profile: " + profile);
            }
            string dataHome = null;
            if (profile != null)
            {
                // The original ~/.agicode directory may be read-only or owned
                // by a different runtime token. Keep all rebuilt local state in
                // a fresh writable home and pass it to both Electron main and
                // its spawned local server child.
                string candidate = Path.Combine(Path.GetDirectoryName(profile), "agicodehome");
                try
                {
                    Directory.CreateDirectory(candidate);
                    string probe = Path.Combine(candidate, ".agicode-write-test-" + Guid.NewGuid().ToString("N"));
                    File.WriteAllText(probe, "ok");
                    File.Delete(probe);
                    dataHome = candidate;
                    Log(logPath, "using rebuilt data home: " + dataHome);
                }
                catch (Exception ex)
                {
                    Log(logPath, "data home unavailable: " + candidate + " (" + ex.GetType().Name + ")");
                }
            }

            try
            {
                ProcessStartInfo info = new ProcessStartInfo(runtime, commandLine);
                info.UseShellExecute = false;
                info.WorkingDirectory = dir;
                // A developer terminal (including the DSH harness shell) may
                // export ELECTRON_RUN_AS_NODE=1. Never let that leak into the
                // desktop GUI child, or Electron runs as plain Node and exits
                // before creating a window.
                bool removedRunAsNode = info.EnvironmentVariables.ContainsKey("ELECTRON_RUN_AS_NODE");
                info.EnvironmentVariables.Remove("ELECTRON_RUN_AS_NODE");
                info.EnvironmentVariables.Remove("NODE_OPTIONS");
                info.EnvironmentVariables["ELECTRON_DISABLE_SANDBOX"] = "1";
                if (dataHome != null)
                {
                    info.EnvironmentVariables["AGICODE_HOME"] = dataHome;
                }
                Log(logPath, "starting " + runtime + " " + commandLine + "; removed ELECTRON_RUN_AS_NODE=" + removedRunAsNode);
                Process child = Process.Start(info);
                Log(logPath, "runtime pid=" + (child == null ? "null" : child.Id.ToString()));
                if (child != null && child.WaitForExit(2500))
                {
                    int code = child.ExitCode;
                    Log(logPath, "runtime exited early code=" + code);
                    if (code != 0)
                    {
                        MessageBox.Show(
                            "AgiCode-runtime.exe exited early with code " + code + ".\r\nSee AgiCode-launcher.log beside AgiCode.exe.",
                            "AgiCode",
                            MessageBoxButtons.OK,
                            MessageBoxIcon.Error);
                        return code;
                    }
                }
                return 0;
            }
            catch (Exception ex)
            {
                Log(logPath, "launch exception: " + ex);
                MessageBox.Show(
                    "Could not start AgiCode-runtime.exe:\r\n" + ex.Message,
                    "AgiCode",
                    MessageBoxButtons.OK,
                    MessageBoxIcon.Error);
                return 1;
            }
        }

        private static void Log(string path, string message)
        {
            try
            {
                File.AppendAllText(path, DateTime.Now.ToString("yyyy-MM-dd HH:mm:ss.fff") + " " + message + "\r\n");
            }
            catch
            {
                // Logging must never prevent startup.
            }
        }

        private static string ChooseProfile(string dir, string logPath)
        {
            string local = Environment.GetFolderPath(Environment.SpecialFolder.LocalApplicationData);
            string roaming = Environment.GetFolderPath(Environment.SpecialFolder.ApplicationData);
            string[] candidates = new string[]
            {
                string.IsNullOrEmpty(local) ? null : Path.Combine(local, "AgiCodeRebuild", "desktop"),
                string.IsNullOrEmpty(roaming) ? null : Path.Combine(roaming, "AgiCodeRebuild", "desktop"),
                Path.Combine(Path.GetTempPath(), "AgiCodeRebuild", "desktop"),
                Path.Combine(dir, "userdata")
            };
            foreach (string candidate in candidates)
            {
                if (string.IsNullOrEmpty(candidate)) continue;
                try
                {
                    Directory.CreateDirectory(candidate);
                    string probe = Path.Combine(candidate, ".agicode-write-test-" + Guid.NewGuid().ToString("N"));
                    File.WriteAllText(probe, "ok");
                    File.Delete(probe);
                    return candidate;
                }
                catch (Exception ex)
                {
                    Log(logPath, "profile candidate unavailable: " + candidate + " (" + ex.GetType().Name + ")");
                }
            }
            return null;
        }

        private static string QuoteArgument(string arg)
        {
            if (arg.Length > 0 && arg.IndexOfAny(new char[] { ' ', '\t', '"' }) < 0)
            {
                return arg;
            }
            string result = "\"";
            int backslashes = 0;
            foreach (char c in arg)
            {
                if (c == '\\')
                {
                    backslashes++;
                }
                else if (c == '"')
                {
                    result += new string('\\', backslashes * 2 + 1) + "\"";
                    backslashes = 0;
                }
                else
                {
                    result += new string('\\', backslashes) + c;
                    backslashes = 0;
                }
            }
            result += new string('\\', backslashes * 2) + "\"";
            return result;
        }
    }
}
