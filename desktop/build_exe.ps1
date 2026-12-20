# Build & Run VLSI-Timing-Closure-v2.exe on Windows (Zero Third-Party Dependencies)
# Uses Windows' built-in .NET Framework 4.x C# compiler (csc.exe).

$ErrorActionPreference = "Stop"
$csc = "C:\Windows\Microsoft.NET\Framework64\v4.0.30319\csc.exe"
if (-not (Test-Path $csc)) {
    throw "csc.exe not found at $csc"
}

$scriptDir = Split-Path -Parent $MyInvocation.MyCommand.Path
$outExe    = Join-Path $scriptDir "VLSI-Timing-Closure-v2.exe"
$iconPath  = Join-Path $scriptDir "app.ico"
$srcPath   = Join-Path $scriptDir "Launcher.cs"

& $csc /target:winexe /optimize+ /win32icon:"$iconPath" /out:"$outExe" `
    /r:System.dll /r:System.Drawing.dll /r:System.Windows.Forms.dll "$srcPath"

if ($LASTEXITCODE -ne 0) {
    throw "Compilation failed with exit code $LASTEXITCODE"
}

Write-Host "Built: $outExe"
Write-Host "Launcher automatically resolves the repository root from any folder."
