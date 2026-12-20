// SPDX-License-Identifier: MIT
// Native Windows Desktop Launcher for:
// "AI-Assisted Timing Closure & PPA Optimization Framework for VLSI Physical Design"
// Embeds a zero-admin loopback HTTP server and launches the interactive dashboard
// in Chrome App Mode (or default browser fallback).

using System;
using System.Collections.Generic;
using System.Diagnostics;
using System.Drawing;
using System.IO;
using System.Net;
using System.Net.Sockets;
using System.Text;
using System.Threading;
using System.Windows.Forms;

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

                    // Drain remaining request headers
                    string line;
                    while (!string.IsNullOrEmpty(line = reader.ReadLine())) { }

                    string[] parts = requestLine.Split(' ');
                    if (parts.Length < 2) return;

                    string rawPath = parts[1].Split('?')[0];
                    string decoded = Uri.UnescapeDataString(rawPath).TrimStart('/');
                    if (string.IsNullOrEmpty(decoded)) decoded = "index.html";

                    // Serve dashboard/ first, then allow verified_outputs/, docs/, rtl/
                    string target = ResolveSafe(_dashboardDir, decoded);
                    if (target == null || !File.Exists(target))
                    {
                        target = ResolveSafe(_rootDir, decoded);
                    }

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
                catch
                {
                    // Ignore aborted browser connections
                }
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
        private readonly LocalStaticServer _server;
        private readonly string _appDir;

        public MainForm(LocalStaticServer server, string appDir)
        {
            _server = server;
            _appDir = appDir;

            Text = "VLSI AI Timing Closure & PPA Optimizer";
            Size = new Size(520, 355);
            StartPosition = FormStartPosition.CenterScreen;
            FormBorderStyle = FormBorderStyle.FixedDialog;
            MaximizeBox = false;
            BackColor = Color.FromArgb(13, 17, 23);
            ForeColor = Color.FromArgb(230, 237, 243);
            Font = new Font("Segoe UI", 9.5f);

            try { Icon = Icon.ExtractAssociatedIcon(Application.ExecutablePath); } catch { }

            var title = new Label
            {
                Text = "AI-Assisted Timing Closure & PPA Optimizer",
                Font = new Font("Segoe UI", 13f, FontStyle.Bold),
                ForeColor = Color.FromArgb(88, 166, 255),
                Location = new Point(22, 18),
                Size = new Size(465, 28)
            };
            var sub = new Label
            {
                Text = "Local server running at " + _server.BaseUrl + "index.html\r\n" +
                       "Cloud EDA Backend: GitHub Actions (OpenROAD / OpenSTA / Yosys / CUGR)",
                ForeColor = Color.FromArgb(139, 148, 158),
                Location = new Point(22, 48),
                Size = new Size(465, 38)
            };
            var status = new Label
            {
                Text = "● Verified Run #2 & sample_pipelined_fir4 ready  |  Zero local EDA install",
                ForeColor = Color.FromArgb(63, 185, 80),
                Font = new Font("Segoe UI", 9f, FontStyle.Bold),
                Location = new Point(22, 92),
                Size = new Size(465, 22)
            };

            var btnDash = MakeButton("Open Interactive Dashboard", 22, 128, 460, 42, Color.FromArgb(35, 134, 54));
            btnDash.Click += (s, e) => OpenDashboard();

            var btnGds = MakeButton("Open GDSII Layouts", 22, 182, 224, 38, Color.FromArgb(31, 111, 235));
            btnGds.Click += (s, e) => OpenGds();

            var btnDocs = MakeButton("Open Reports & Docs", 258, 182, 224, 38, Color.FromArgb(33, 38, 45));
            btnDocs.Click += (s, e) => OpenFolder(Path.Combine(_appDir, "docs"));

            var btnGh = MakeButton("GitHub Actions Cloud EDA", 22, 232, 224, 38, Color.FromArgb(33, 38, 45));
            btnGh.Click += (s, e) => OpenUrl("https://github.com/saicharan4227-sketch/pd-project/actions");

            var btnExit = MakeButton("Stop Server & Exit", 258, 232, 224, 38, Color.FromArgb(120, 38, 38));
            btnExit.Click += (s, e) => Close();

            var note = new Label
            {
                Text = "Note: Closing this window stops the local dashboard server.",
                ForeColor = Color.FromArgb(110, 118, 129),
                Font = new Font("Segoe UI", 8f),
                Location = new Point(22, 284),
                Size = new Size(465, 20)
            };

            Controls.AddRange(new Control[] { title, sub, status, btnDash, btnGds, btnDocs, btnGh, btnExit, note });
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
                Font = new Font("Segoe UI", 9.5f, FontStyle.Bold),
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

        private void OpenGds()
        {
            string bestGds = Path.Combine(_appDir, @"verified_outputs\stage2_simd_mac\best_6_final.gds");
            string[] klayoutPaths = {
                @"C:\Program Files\KLayout\klayout_app.exe",
                @"C:\Program Files (x86)\KLayout\klayout_app.exe",
                Path.Combine(Environment.GetFolderPath(Environment.SpecialFolder.ApplicationData), @"KLayout\klayout_app.exe"),
                Path.Combine(Environment.GetFolderPath(Environment.SpecialFolder.LocalApplicationData), @"Programs\KLayout\klayout_app.exe")
            };
            foreach (string kp in klayoutPaths)
            {
                if (File.Exists(kp) && File.Exists(bestGds))
                {
                    Process.Start(new ProcessStartInfo(kp, "\"" + bestGds + "\"") { UseShellExecute = false });
                    return;
                }
            }
            if (File.Exists(bestGds))
                Process.Start("explorer.exe", "/select,\"" + bestGds + "\"");
            else
                OpenFolder(Path.Combine(_appDir, "verified_outputs"));
        }

        private static void OpenFolder(string path)
        {
            if (Directory.Exists(path))
                Process.Start("explorer.exe", "\"" + path + "\"");
        }

        private static void OpenUrl(string url)
        {
            Process.Start(new ProcessStartInfo(url) { UseShellExecute = true });
        }
    }

    internal static class Program
    {
        [STAThread]
        private static void Main()
        {
            Application.EnableVisualStyles();
            Application.SetCompatibleTextRenderingDefault(false);
            string appDir = AppDomain.CurrentDomain.BaseDirectory;
            LocalStaticServer server = new LocalStaticServer(appDir);
            try
            {
                server.Start();
            }
            catch (Exception ex)
            {
                MessageBox.Show("Failed to start local server: " + ex.Message, "VLSI AI Timing Closure", MessageBoxButtons.OK, MessageBoxIcon.Error);
                return;
            }
            Application.Run(new MainForm(server, appDir));
        }
    }
}
