# Build & Run VLSI-AI-Timing-Closure.exe on Windows (Zero Third-Party Dependencies)
# Uses Windows' built-in .NET Framework 4.x C# compiler (csc.exe).

$ErrorActionPreference = "Stop"
$csc = "C:\Windows\Microsoft.NET\Framework64\v4.0.30319\csc.exe"
if (-not (Test-Path $csc)) {
    throw "csc.exe not found at $csc"
}

$scriptDir = Split-Path -Parent $MyInvocation.MyCommand.Path
$repoRoot  = Split-Path -Parent $scriptDir
$outExe    = Join-Path $repoRoot "VLSI-AI-Timing-Closure.exe"
$iconPath  = Join-Path $scriptDir "app.ico"
$srcPath   = Join-Path $scriptDir "Launcher.cs"

& $csc /target:winexe /optimize+ /win32icon:"$iconPath" /out:"$outExe" `
    /r:System.dll /r:System.Drawing.dll /r:System.Windows.Forms.dll "$srcPath"

if ($LASTEXITCODE -ne 0) {
    throw "Compilation failed with exit code $LASTEXITCODE"
}

Write-Host "Built: $outExe"
Write-Host "Run it from the repository root so it serves dashboard/, verified_outputs/, and docs/."
