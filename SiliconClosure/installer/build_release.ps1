# Build SiliconClosure Studio v5.0 Portable App + Single-File Setup Installer EXE
$ErrorActionPreference = "Stop"
$ProgressPreference = "SilentlyContinue"

$repoRoot = (Resolve-Path (Join-Path $PSScriptRoot "..\..")).Path
$pyi = Join-Path $repoRoot ".venv\Scripts\pyinstaller.exe"
$csc = "C:\Windows\Microsoft.NET\Framework64\v4.0.30319\csc.exe"
$spec = Join-Path $PSScriptRoot "SiliconClosureStudio.spec"
$distApp = Join-Path $repoRoot "dist\SiliconClosure-Studio-5.0"
$outInstallerDir = Join-Path $repoRoot "02_Windows_Installer"
$outPortableDir = Join-Path $repoRoot "03_Portable_Application"

New-Item -ItemType Directory -Force -Path $outInstallerDir, $outPortableDir | Out-Null

Write-Host "[1/4] Building PySide6 desktop bundle with PyInstaller..." -ForegroundColor Cyan
& $pyi --noconfirm --clean --distpath (Join-Path $repoRoot "dist") --workpath (Join-Path $repoRoot "build") "$spec"
if ($LASTEXITCODE -ne 0) { throw "PyInstaller failed with code $LASTEXITCODE" }

Write-Host "[2/4] Copying portable application package..." -ForegroundColor Cyan
$payloadZip = Join-Path $repoRoot "build\payload.zip"
if (Test-Path $payloadZip) { Remove-Item $payloadZip -Force }
Compress-Archive -Path (Join-Path $distApp "*") -DestinationPath $payloadZip -CompressionLevel Optimal
Copy-Item $payloadZip (Join-Path $outPortableDir "SiliconClosure-Studio-5.0-Portable.zip") -Force

Write-Host "[3/4] Compiling self-contained Windows Setup EXE..." -ForegroundColor Cyan
$setupExe = Join-Path $outInstallerDir "SiliconClosure-Studio-5.0-Setup.exe"
$iconPath = Join-Path $repoRoot "desktop\app.ico"
$csPath = Join-Path $PSScriptRoot "SetupInstaller.cs"

& $csc /target:winexe /optimize+ /win32icon:"$iconPath" /out:"$setupExe" `
    /resource:"$payloadZip,payload.zip" `
    /r:System.dll /r:System.Drawing.dll /r:System.Windows.Forms.dll /r:System.IO.Compression.dll /r:System.IO.Compression.FileSystem.dll `
    "$csPath"
if ($LASTEXITCODE -ne 0) { throw "csc.exe installer build failed with code $LASTEXITCODE" }

Write-Host "[4/4] Generating SHA-256 checksums..." -ForegroundColor Cyan
$h1 = (Get-FileHash $setupExe -Algorithm SHA256).Hash
$h2 = (Get-FileHash (Join-Path $outPortableDir "SiliconClosure-Studio-5.0-Portable.zip") -Algorithm SHA256).Hash
$sums = @"
$h1  02_Windows_Installer/SiliconClosure-Studio-5.0-Setup.exe
$h2  03_Portable_Application/SiliconClosure-Studio-5.0-Portable.zip
"@
Set-Content -Path (Join-Path $outInstallerDir "SHA256SUMS.txt") -Value $sums -Encoding UTF8

Write-Host "DONE! Built: $setupExe" -ForegroundColor Green
Write-Host "SHA256: $h1"
