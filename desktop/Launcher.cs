// SPDX-License-Identifier: MIT
// Native Windows Desktop Launcher v2.0.0 (autonomy-v2)
// "AI-Assisted Timing Closure & PPA Optimization Framework for VLSI Physical Design (SKY130)"
// Optional local companion — primary view is the web dashboard (GitHub Pages / browser).

using System;
using System.Collections.Generic;
using System.Diagnostics;
using System.Drawing;
using System.IO;
using System.Net;
using System.Net.Sockets;
using System.Text;
using System.Reflection;
using System.Threading;
using System.Windows.Forms;

[assembly: AssemblyTitle("VLSI Timing Closure & PPA Framework Launcher")]
[assembly: AssemblyDescription("Optional local desktop companion for pd-project (autonomy-v3). Not code-signed.")]
[assembly: AssemblyProduct("VLSI Timing Closure & PPA Framework (SKY130)")]
[assembly: AssemblyVersion("3.0.0.0")]
[assembly: AssemblyFileVersion("3.0.0.0")]
[assembly: AssemblyInformationalVersion("3.0.0-autonomy-v3")]

namespace VlsiTimingClosureApp
{
    internal sealed class LocalStaticServer : IDisposable
    {
        private readonly string _rootDir;
        private readonly string _dashboardDir;
        private readonly TcpListener _listener;
        private volatile bool _running;
        private Thread _acceptThread;

        private static readonly Dictionary<string, string> MimeTypes =
            new Dictionary<string, string>(StringComparer.OrdinalIgnoreCase)
            {
                { ".html", "text/html; charset=utf-8" },
                { ".htm",  "text/html; charset=utf-8" },
                { ".css",  "text/css; charset=utf-8" },
                { ".js",   "application/javascript; charset=utf-8" },
                { ".json", "application/json; charset=utf-8" },
                { ".yaml", "text/plain; charset=utf-8" },
                { ".yml",  "text/plain; charset=utf-8" },
                { ".png",  "image/png" },
                { ".jpg",  "image/jpeg" },
                { ".jpeg", "image/jpeg" },
                { ".svg",  "image/svg+xml" },
                { ".ico",  "image/x-icon" },
                { ".md",   "text/plain; charset=utf-8" },
                { ".rpt",  "text/plain; charset=utf-8" },
                { ".log",  "text/plain; charset=utf-8" },
                { ".v",    "text/plain; charset=utf-8" },
                { ".sv",   "text/plain; charset=utf-8" },
                { ".sdc",  "text/plain; charset=utf-8" },
                { ".gds",  "application/octet-stream" },
                { ".zip",  "application/zip" }
            };

        public int Port { get; private set; }
        public string BaseUrl { get { return "http://127.0.0.1:" + Port + "/"; } }

        public LocalStaticServer(string rootDir)
        {
            _rootDir = Path.GetFullPath(rootDir);
            _dashboardDir = Path.Combine(_rootDir, "dashboard");
            _listener = new TcpListener(IPAddress.Loopback, 0);
        }

        public void Start()
        {
            _listener.Start();
            Port = ((IPEndPoint)_listener.LocalEndpoint).Port;
            _running = true;
            _acceptThread = new Thread(AcceptLoop) { IsBackground = true };
            _acceptThread.Start();
        }

        private void AcceptLoop()
        {
            while (_running)
            {
                try
                {
                    TcpClient client = _listener.AcceptTcpClient();
                    ThreadPool.QueueUserWorkItem(HandleClient, client);
                }
                catch
                {
                    if (!_running) break;
                }
            }
        }

        private void HandleClient(object state)
        {
            using (TcpClient client = (TcpClient)state)
            {
                try
                {
                    client.ReceiveTimeout = 5000;
                    client.SendTimeout = 10000;
                    NetworkStream ns = client.GetStream();
                    StreamReader reader = new StreamReader(ns, Encoding.ASCII, false, 4096, true);
                    string requestLine = reader.ReadLine();
                    if (string.IsNullOrEmpty(requestLine)) return;

                    string line;
                    while (!string.IsNullOrEmpty(line = reader.ReadLine())) { }

                    string[] parts = requestLine.Split(' ');
                    if (parts.Length < 2) return;

                    string rawPath = parts[1].Split('?')[0];
                    string decoded = Uri.UnescapeDataString(rawPath).TrimStart('/');
                    if (string.IsNullOrEmpty(decoded)) decoded = "index.html";

                    string target = ResolveSafe(_dashboardDir, decoded);
                    if (target == null || !File.Exists(target))
                        target = ResolveSafe(_rootDir, decoded);

                    if (target == null || !File.Exists(target))
                    {
                        SendSimple(ns, "404 Not Found", "text/plain; charset=utf-8", Encoding.UTF8.GetBytes("Not found"));
                        return;
                    }

                    string ext = Path.GetExtension(target);
                    string mime;
                    if (!MimeTypes.TryGetValue(ext, out mime)) mime = "application/octet-stream";
                    byte[] payload = File.ReadAllBytes(target);
                    SendSimple(ns, "200 OK", mime, payload);
                }
                catch { }
            }
        }

        private static string ResolveSafe(string baseDir, string relPath)
        {
            string fullBase = Path.GetFullPath(baseDir);
            if (!fullBase.EndsWith(Path.DirectorySeparatorChar.ToString()))
                fullBase += Path.DirectorySeparatorChar;
            string combined = Path.GetFullPath(Path.Combine(fullBase, relPath.Replace('/', Path.DirectorySeparatorChar)));
            if (!combined.StartsWith(fullBase, StringComparison.OrdinalIgnoreCase)) return null;
            return combined;
        }

        private static void SendSimple(NetworkStream ns, string status, string contentType, byte[] body)
        {
            string header =
                "HTTP/1.1 " + status + "\r\n" +
                "Content-Type: " + contentType + "\r\n" +
                "Content-Length: " + body.Length + "\r\n" +
                "Cache-Control: no-cache\r\n" +
                "Connection: close\r\n\r\n";
            byte[] hb = Encoding.ASCII.GetBytes(header);
            ns.Write(hb, 0, hb.Length);
            ns.Write(body, 0, body.Length);
            ns.Flush();
        }

        public void Dispose()
        {
            _running = false;
            try { _listener.Stop(); } catch { }
        }
    }

    internal sealed class MainForm : Form
    {
        private const string AppVersion = "v3.0.0 (autonomy-v3)";
        private readonly LocalStaticServer _server;
        private readonly string _appDir;

        public MainForm(LocalStaticServer server, string appDir)
        {
            _server = server;
            _appDir = appDir;

            Text = "VLSI Timing Closure & PPA Framework — " + AppVersion;
            Size = new Size(560, 415);
            StartPosition = FormStartPosition.CenterScreen;
            FormBorderStyle = FormBorderStyle.FixedDialog;
            MaximizeBox = false;
            BackColor = Color.FromArgb(13, 17, 23);
            ForeColor = Color.FromArgb(230, 237, 243);
            Font = new Font("Segoe UI", 9.5f);

            try { Icon = Icon.ExtractAssociatedIcon(Application.ExecutablePath); } catch { }

            var title = new Label
            {
                Text = "Timing Closure & PPA Framework — " + AppVersion,
                Font = new Font("Segoe UI", 12.2f, FontStyle.Bold),
                ForeColor = Color.FromArgb(88, 166, 255),
                Location = new Point(22, 16),
                Size = new Size(505, 28)
            };
            var sub = new Label
            {
                Text = "Root: " + _appDir + "\r\n" +
                       "Local server: " + _server.BaseUrl + "index.html  |  Cloud EDA: GitHub Actions (SKY130)",
                ForeColor = Color.FromArgb(139, 148, 158),
                Location = new Point(22, 46),
                Size = new Size(505, 38)
            };
            var status = new Label
            {
                Text = "● Layers A/B/C + Schema Gates + ECO Rollback  |  Optional local companion",
                ForeColor = Color.FromArgb(63, 185, 80),
                Font = new Font("Segoe UI", 8.6f, FontStyle.Bold),
                Location = new Point(22, 89),
                Size = new Size(505, 22)
            };

            var btnDash = MakeButton("Open Interactive Dashboard (Browser)", 22, 124, 500, 42, Color.FromArgb(35, 134, 54));
            btnDash.Click += (s, e) => OpenDashboard();

            var btnGds = MakeButton("Open simd_mac_engine GDSII", 22, 178, 244, 38, Color.FromArgb(31, 111, 235));
            btnGds.Click += (s, e) => OpenGds();

            var btnTests = MakeButton("Run Unit Tests & Claim Gate", 278, 178, 244, 38, Color.FromArgb(110, 64, 201));
            btnTests.Click += (s, e) => RunTestsAndClaimGate();

            var btnDocs = MakeButton("Open docs/ (AUDIT, RESULTS)", 22, 228, 244, 38, Color.FromArgb(33, 38, 45));
            btnDocs.Click += (s, e) => OpenFolderChecked(Path.Combine(_appDir, "docs"), "docs/");

            var btnGh = MakeButton("GitHub autonomy-v2 / Actions", 278, 228, 244, 38, Color.FromArgb(33, 38, 45));
            btnGh.Click += (s, e) => OpenUrl("https://github.com/saicharan4227-sketch/pd-project/tree/autonomy-v2");

            var btnExit = MakeButton("Stop Server & Exit", 22, 280, 500, 36, Color.FromArgb(120, 38, 38));
            btnExit.Click += (s, e) => Close();

            var note = new Label
            {
                Text = "GDSII button targets verified_outputs\\stage2_simd_mac\\best_6_final.gds (12.86 MB).\r\n" +
                       "Closing this window stops the local dashboard server.",
                ForeColor = Color.FromArgb(110, 118, 129),
                Font = new Font("Segoe UI", 8f),
                Location = new Point(22, 326),
                Size = new Size(505, 34)
            };

            Controls.AddRange(new Control[] { title, sub, status, btnDash, btnGds, btnTests, btnDocs, btnGh, btnExit, note });
            Shown += (s, e) => OpenDashboard();
            FormClosing += (s, e) => _server.Dispose();
        }

        private static Button MakeButton(string text, int x, int y, int w, int h, Color bg)
        {
            return new Button
            {
                Text = text,
                Location = new Point(x, y),
                Size = new Size(w, h),
                BackColor = bg,
                ForeColor = Color.White,
                FlatStyle = FlatStyle.Flat,
                Font = new Font("Segoe UI", 9.3f, FontStyle.Bold),
                Cursor = Cursors.Hand
            };
        }

        private void OpenDashboard()
        {
            string url = _server.BaseUrl + "index.html";
            string[] chromePaths = {
                @"C:\Program Files\Google\Chrome\Application\chrome.exe",
                @"C:\Program Files (x86)\Google\Chrome\Application\chrome.exe",
                Path.Combine(Environment.GetFolderPath(Environment.SpecialFolder.LocalApplicationData), @"Google\Chrome\Application\chrome.exe")
            };
            foreach (string cp in chromePaths)
            {
                if (File.Exists(cp))
                {
                    try
                    {
                        Process.Start(new ProcessStartInfo(cp, "--app=" + url + " --window-size=1420,900") { UseShellExecute = false });
                        return;
                    }
                    catch { }
                }
            }
            OpenUrl(url);
        }

        private void RunTestsAndClaimGate()
        {
            string testsDir = Path.Combine(_appDir, "tests");
            string cmpScript = Path.Combine(_appDir, @"scripts\verify\compare_runs.py");
            if (!Directory.Exists(testsDir) || !File.Exists(cmpScript))
            {
                MessageBox.Show(
                    "Missing 'tests/' or 'scripts\\verify\\compare_runs.py' under:\r\n" + _appDir,
                    "Missing Verification Files",
                    MessageBoxButtons.OK,
                    MessageBoxIcon.Warning);
                return;
            }
            string cmd =
                "-NoExit -Command \"Set-Location '" + _appDir.Replace("'", "''") + "'; " +
                "Write-Host '=== Running Layer A/B/C Unit Tests ===' -ForegroundColor Cyan; " +
                "python -m unittest discover -s tests -v; " +
                "Write-Host '`n=== Running Claim Gate (simd_mac_engine) ===' -ForegroundColor Cyan; " +
                "python scripts/verify/compare_runs.py --baseline verified_outputs/stage2_simd_mac/baseline_metrics.json --candidate verified_outputs/stage2_simd_mac/best_metrics.json --strict\"";
            try
            {
                Process.Start(new ProcessStartInfo("powershell.exe", cmd) { UseShellExecute = true });
            }
            catch (Exception ex)
            {
                MessageBox.Show("Failed to launch verification terminal: " + ex.Message, "Error", MessageBoxButtons.OK, MessageBoxIcon.Error);
            }
        }

        private void OpenGds()
        {
            string outDir = Path.Combine(_appDir, "verified_outputs");
            if (!Directory.Exists(outDir))
            {
                MessageBox.Show(
                    "Directory 'verified_outputs' was not found under:\r\n" + _appDir +
                    "\r\n\r\nPlease run the launcher from the repository/app root.",
                    "Missing verified_outputs",
                    MessageBoxButtons.OK,
                    MessageBoxIcon.Warning);
                return;
            }
            string bestGds = Path.Combine(outDir, @"stage2_simd_mac\best_6_final.gds");
            if (!File.Exists(bestGds))
            {
                MessageBox.Show(
                    "GDSII file for simd_mac_engine was not found:\r\n" + bestGds,
                    "Missing simd_mac_engine GDSII",
                    MessageBoxButtons.OK,
                    MessageBoxIcon.Warning);
                OpenFolderChecked(outDir, "verified_outputs/");
                return;
            }
            string[] klayoutPaths = {
                @"C:\Program Files\KLayout\klayout_app.exe",
                @"C:\Program Files (x86)\KLayout\klayout_app.exe",
                Path.Combine(Environment.GetFolderPath(Environment.SpecialFolder.ApplicationData), @"KLayout\klayout_app.exe"),
                Path.Combine(Environment.GetFolderPath(Environment.SpecialFolder.LocalApplicationData), @"Programs\KLayout\klayout_app.exe")
            };
            foreach (string kp in klayoutPaths)
            {
                if (File.Exists(kp))
                {
                    Process.Start(new ProcessStartInfo(kp, "\"" + bestGds + "\"") { UseShellExecute = false });
                    return;
                }
            }
            Process.Start("explorer.exe", "/select,\"" + bestGds + "\"");
        }

        private void OpenFolderChecked(string path, string label)
        {
            if (Directory.Exists(path))
                Process.Start("explorer.exe", "\"" + path + "\"");
            else
                MessageBox.Show("Folder '" + label + "' was not found under:\r\n" + _appDir, "Missing Directory", MessageBoxButtons.OK, MessageBoxIcon.Warning);
        }

        private static void OpenUrl(string url)
        {
            Process.Start(new ProcessStartInfo(url) { UseShellExecute = true });
        }
    }

    internal static class Program
    {
        private static string FindRepoRoot()
        {
            string baseDir = AppDomain.CurrentDomain.BaseDirectory.TrimEnd(Path.DirectorySeparatorChar);
            string cwd = Environment.CurrentDirectory.TrimEnd(Path.DirectorySeparatorChar);
            string parent = Directory.GetParent(baseDir) != null ? Directory.GetParent(baseDir).FullName : baseDir;
            foreach (string c in new[] { baseDir, parent, cwd })
            {
                if (Directory.Exists(Path.Combine(c, "dashboard")))
                    return c;
            }
            return baseDir;
        }

        [STAThread]
        private static void Main()
        {
            Application.EnableVisualStyles();
            Application.SetCompatibleTextRenderingDefault(false);
            string appDir = FindRepoRoot();
            if (!Directory.Exists(Path.Combine(appDir, "dashboard")))
            {
                MessageBox.Show(
                    "Could not find 'dashboard/' relative to launcher or working directory.\r\nChecked: " +
                    AppDomain.CurrentDomain.BaseDirectory + "\r\nand: " + Environment.CurrentDirectory,
                    "VLSI Timing Closure & PPA Framework — Setup Error",
                    MessageBoxButtons.OK,
                    MessageBoxIcon.Error);
                return;
            }
            LocalStaticServer server = new LocalStaticServer(appDir);
            try { server.Start(); }
            catch (Exception ex)
            {
                MessageBox.Show("Failed to start local server: " + ex.Message, "VLSI Timing Closure & PPA Framework", MessageBoxButtons.OK, MessageBoxIcon.Error);
                return;
            }
            Application.Run(new MainForm(server, appDir));
        }
    }
}
