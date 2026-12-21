// SPDX-License-Identifier: MIT
// Self-contained Windows Setup Wizard for SiliconClosure Studio v6.0 Engineering Edition
// Compiled with Windows built-in csc.exe (.NET Framework 4.x). Not code-signed.

using System;
using System.Diagnostics;
using System.Drawing;
using System.IO;
using System.IO.Compression;
using System.Reflection;
using System.Threading;
using System.Windows.Forms;

[assembly: AssemblyTitle("SiliconClosure Studio 6.0 Setup")]
[assembly: AssemblyDescription("Windows installer for SiliconClosure Studio v6.0 Engineering Edition. Preserves user projects on upgrade/uninstall. Not code-signed.")]
[assembly: AssemblyProduct("SiliconClosure Studio 6.0")]
[assembly: AssemblyVersion("6.0.0.0")]
[assembly: AssemblyFileVersion("6.0.0.0")]

namespace SiliconClosureSetup
{
    internal sealed class SetupForm : Form
    {
        private readonly TextBox _dirBox;
        private readonly CheckBox _desktopShortcut;
        private readonly CheckBox _startMenuShortcut;
        private readonly CheckBox _launchAfter;
        private readonly ProgressBar _progress;
        private readonly Label _status;
        private readonly Button _installBtn;
        private readonly Button _browseBtn;

        public SetupForm()
        {
            Text = "SiliconClosure Studio v6.0 Engineering Edition — Setup";
            Size = new Size(560, 390);
            StartPosition = FormStartPosition.CenterScreen;
            FormBorderStyle = FormBorderStyle.FixedDialog;
            MaximizeBox = false;
            BackColor = Color.FromArgb(14, 17, 22);
            ForeColor = Color.FromArgb(230, 237, 243);
            Font = new Font("Segoe UI", 9.5f);
            try { Icon = Icon.ExtractAssociatedIcon(Application.ExecutablePath); } catch { }

            var title = new Label
            {
                Text = "SiliconClosure Studio v6.0 Setup",
                Font = new Font("Segoe UI", 14f, FontStyle.Bold),
                ForeColor = Color.FromArgb(88, 166, 255),
                Location = new Point(24, 18),
                Size = new Size(500, 30)
            };
            var sub = new Label
            {
                Text = "AI-Assisted Physical Design and Timing Closure Workstation\r\nInstalls locally and preserves all projects in %USERPROFILE%\\SiliconClosureProjects.",
                ForeColor = Color.FromArgb(139, 148, 158),
                Location = new Point(24, 52),
                Size = new Size(500, 38)
            };

            string defaultDir = Path.Combine(
                Environment.GetFolderPath(Environment.SpecialFolder.LocalApplicationData),
                "Programs",
                "SiliconClosure Studio 6.0"
            );

            var dirLbl = new Label { Text = "Installation Folder:", Location = new Point(24, 102), Size = new Size(200, 20) };
            _dirBox = new TextBox
            {
                Text = defaultDir,
                Location = new Point(24, 124),
                Size = new Size(410, 26),
                BackColor = Color.FromArgb(13, 17, 23),
                ForeColor = Color.FromArgb(230, 237, 243),
                BorderStyle = BorderStyle.FixedSingle
            };
            _browseBtn = new Button
            {
                Text = "Browse...",
                Location = new Point(442, 122),
                Size = new Size(82, 28),
                BackColor = Color.FromArgb(33, 38, 45),
                ForeColor = Color.White,
                FlatStyle = FlatStyle.Flat
            };
            _browseBtn.Click += (s, e) =>
            {
                using (var dlg = new FolderBrowserDialog { SelectedPath = _dirBox.Text })
                {
                    if (dlg.ShowDialog() == DialogResult.OK) _dirBox.Text = dlg.SelectedPath;
                }
            };

            _desktopShortcut = new CheckBox { Text = "Create Desktop shortcut", Checked = true, Location = new Point(24, 162), Size = new Size(280, 22) };
            _startMenuShortcut = new CheckBox { Text = "Create Start Menu shortcut", Checked = true, Location = new Point(24, 188), Size = new Size(280, 22) };
            _launchAfter = new CheckBox { Text = "Launch SiliconClosure Studio after install", Checked = true, Location = new Point(24, 214), Size = new Size(320, 22) };

            _progress = new ProgressBar { Location = new Point(24, 250), Size = new Size(500, 22), Style = ProgressBarStyle.Continuous };
            _status = new Label
            {
                Text = "Ready to install. No admin rights required for per-user installation.",
                ForeColor = Color.FromArgb(139, 148, 158),
                Location = new Point(24, 278),
                Size = new Size(500, 22)
            };

            _installBtn = new Button
            {
                Text = "Install SiliconClosure Studio 6.0",
                Location = new Point(24, 306),
                Size = new Size(500, 38),
                BackColor = Color.FromArgb(35, 134, 54),
                ForeColor = Color.White,
                FlatStyle = FlatStyle.Flat,
                Font = new Font("Segoe UI", 10f, FontStyle.Bold),
                Cursor = Cursors.Hand
            };
            _installBtn.Click += StartInstall;

            Controls.AddRange(new Control[] {
                title, sub, dirLbl, _dirBox, _browseBtn,
                _desktopShortcut, _startMenuShortcut, _launchAfter,
                _progress, _status, _installBtn
            });
        }

        private void SetStatus(string text, int pct)
        {
            if (InvokeRequired) { BeginInvoke(new Action(() => SetStatus(text, pct))); return; }
            _status.Text = text;
            _progress.Value = Math.Max(0, Math.Min(100, pct));
        }

        private void StartInstall(object sender, EventArgs e)
        {
            string targetDir = _dirBox.Text.Trim();
            if (string.IsNullOrEmpty(targetDir))
            {
                MessageBox.Show("Select a valid installation folder.", "Setup", MessageBoxButtons.OK, MessageBoxIcon.Warning);
                return;
            }
            _installBtn.Enabled = false;
            _browseBtn.Enabled = false;
            _dirBox.Enabled = false;

            bool mkDesk = _desktopShortcut.Checked;
            bool mkStart = _startMenuShortcut.Checked;
            bool launch = _launchAfter.Checked;

            new Thread(() =>
            {
                try
                {
                    SetStatus("Checking disk space...", 5);
                    string root = Path.GetPathRoot(Path.GetFullPath(targetDir));
                    var drive = new DriveInfo(root);
                    if (drive.AvailableFreeSpace < 500L * 1024L * 1024L)
                        throw new InvalidOperationException("At least 500 MB free disk space is required.");

                    Directory.CreateDirectory(targetDir);
                    SetStatus("Extracting SiliconClosure Studio payload...", 15);

                    using (Stream res = Assembly.GetExecutingAssembly().GetManifestResourceStream("payload.zip"))
                    {
                        if (res == null)
                            throw new InvalidOperationException("Embedded payload.zip resource missing from Setup EXE.");
                        using (var archive = new ZipArchive(res, ZipArchiveMode.Read))
                        {
                            int total = archive.Entries.Count;
                            int done = 0;
                            foreach (var entry in archive.Entries)
                            {
                                string destPath = Path.GetFullPath(Path.Combine(targetDir, entry.FullName));
                                if (!destPath.StartsWith(Path.GetFullPath(targetDir), StringComparison.OrdinalIgnoreCase))
                                    continue;
                                if (string.IsNullOrEmpty(entry.Name))
                                {
                                    Directory.CreateDirectory(destPath);
                                }
                                else
                                {
                                    Directory.CreateDirectory(Path.GetDirectoryName(destPath));
                                    entry.ExtractToFile(destPath, true);
                                }
                                done++;
                                if (done % 25 == 0 || done == total)
                                    SetStatus("Extracting (" + done + "/" + total + ")...", 15 + (int)(70.0 * done / Math.Max(1, total)));
                            }
                        }
                    }

                    string exePath = Path.Combine(targetDir, "SiliconClosure-Studio-6.0.exe");
                    if (!File.Exists(exePath))
                        throw new InvalidOperationException("Main executable missing after extraction: " + exePath);

                    // Create safe uninstaller script that preserves user projects
                    string uninst = Path.Combine(targetDir, "Uninstall-SiliconClosure-6.0.bat");
                    File.WriteAllText(uninst,
                        "@echo off\r\n" +
                        "echo Uninstalling SiliconClosure Studio 6.0 (user projects are preserved)...\r\n" +
                        "del \"%USERPROFILE%\\Desktop\\SiliconClosure Studio 6.0.lnk\" 2>nul\r\n" +
                        "del \"%USERPROFILE%\\OneDrive\\Desktop\\SiliconClosure Studio 6.0.lnk\" 2>nul\r\n" +
                        "del \"%APPDATA%\\Microsoft\\Windows\\Start Menu\\Programs\\SiliconClosure Studio 6.0.lnk\" 2>nul\r\n" +
                        "echo Remove application folder manually after close if in use: \"" + targetDir + "\"\r\n" +
                        "pause\r\n");

                    SetStatus("Creating shortcuts...", 90);
                    if (mkDesk)
                        CreateShortcut(Path.Combine(Environment.GetFolderPath(Environment.SpecialFolder.DesktopDirectory), "SiliconClosure Studio 6.0.lnk"), exePath, targetDir);
                    if (mkStart)
                        CreateShortcut(Path.Combine(Environment.GetFolderPath(Environment.SpecialFolder.Programs), "SiliconClosure Studio 6.0.lnk"), exePath, targetDir);

                    SetStatus("Installation complete!", 100);
                    BeginInvoke(new Action(() =>
                    {
                        MessageBox.Show(
                            "SiliconClosure Studio v6.0 Engineering Edition installed successfully!\r\n\r\n" +
                            "Location: " + targetDir + "\r\n" +
                            "User projects are stored safely in %USERPROFILE%\\SiliconClosureProjects.",
                            "Setup Complete",
                            MessageBoxButtons.OK,
                            MessageBoxIcon.Information
                        );
                        if (launch)
                            Process.Start(new ProcessStartInfo(exePath) { WorkingDirectory = targetDir, UseShellExecute = true });
                        Close();
                    }));
                }
                catch (Exception ex)
                {
                    SetStatus("Installation failed: " + ex.Message, 0);
                    BeginInvoke(new Action(() =>
                    {
                        MessageBox.Show("Installation failed:\r\n" + ex.Message, "Setup Error", MessageBoxButtons.OK, MessageBoxIcon.Error);
                        _installBtn.Enabled = true;
                        _browseBtn.Enabled = true;
                        _dirBox.Enabled = true;
                    }));
                }
            }) { IsBackground = true }.Start();
        }

        private static void CreateShortcut(string lnkPath, string targetExe, string workDir)
        {
            Type shellType = Type.GetTypeFromProgID("WScript.Shell");
            if (shellType == null) return;
            object shell = Activator.CreateInstance(shellType);
            object shortcut = shellType.InvokeMember("CreateShortcut", BindingFlags.InvokeMethod, null, shell, new object[] { lnkPath });
            shortcut.GetType().InvokeMember("TargetPath", BindingFlags.SetProperty, null, shortcut, new object[] { targetExe });
            shortcut.GetType().InvokeMember("WorkingDirectory", BindingFlags.SetProperty, null, shortcut, new object[] { workDir });
            shortcut.GetType().InvokeMember("Description", BindingFlags.SetProperty, null, shortcut, new object[] { "SiliconClosure Studio v6.0 Engineering Edition" });
            shortcut.GetType().InvokeMember("Save", BindingFlags.InvokeMethod, null, shortcut, null);
        }

        [STAThread]
        private static void Main()
        {
            Application.EnableVisualStyles();
            Application.SetCompatibleTextRenderingDefault(false);
            Application.Run(new SetupForm());
        }
    }
}
