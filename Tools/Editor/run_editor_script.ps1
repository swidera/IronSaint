# Varrum: runs one editor Python script headless while holding the shared unreal lock (Design/AgentRules.md).
# Usage: powershell -File Tools\Editor\run_editor_script.ps1 -Script <abs .py> [-Role name] [-Render] [-WaitMinutes 30]
param(
    [Parameter(Mandatory = $true)][string]$Script,
    [string]$Role = "editor-integration",
    [switch]$Render,
    [int]$WaitMinutes = 30,
    [string]$ExtraArgs = ""
)
$ErrorActionPreference = "Stop"
$Project = "C:\Users\alext\IronSaint\Varrum.uproject"
if ($env:VARRUM_UPROJECT) { $Project = $env:VARRUM_UPROJECT }
$Lock = "C:\Users\alext\IronSaint\Saved\Locks\unreal.lock"
$Cmd = "C:\Program Files\Epic Games\UE_5.8\Engine\Binaries\Win64\UnrealEditor-Cmd.exe"
if (-not (Test-Path $Cmd)) { $Cmd = "C:\Users\alext\Epic Games\UE_5.8\Engine\Binaries\Win64\UnrealEditor-Cmd.exe" }

New-Item -ItemType Directory -Force (Split-Path $Lock) | Out-Null
$deadline = (Get-Date).AddMinutes($WaitMinutes)
while ($true) {
    try {
        New-Item -ItemType File -Path $Lock -ErrorAction Stop | Out-Null
        Set-Content -Path $Lock -Value "$Role $(Get-Date -Format o)"
        break
    } catch {
        $age = (Get-Date) - (Get-Item $Lock).LastWriteTime
        $busy = Get-Process | Where-Object { $_.Name -match '^(UnrealEditor|UnrealEditor-Cmd|UnrealBuildTool)$' }
        if ($age.TotalMinutes -gt 45 -and -not $busy) {
            Write-Host "Removing stale lock: $(Get-Content $Lock)"
            Remove-Item $Lock -Force
            continue
        }
        if ((Get-Date) -gt $deadline) { throw "Timed out waiting for the unreal lock (held by: $(Get-Content $Lock))" }
        Write-Host "Lock held by: $(Get-Content $Lock). Waiting 60 s..."
        Start-Sleep -Seconds 60
    }
}
try {
    $cmdArgs = @($Project, "-run=pythonscript", "-script=`"$Script`"", "-unattended", "-nop4", "-nosplash")
    if (-not $Render) { $cmdArgs += "-NullRHI" }
    if ($ExtraArgs) { $cmdArgs += $ExtraArgs.Split(" ") }
    & $Cmd @cmdArgs | Out-Null
    $code = $LASTEXITCODE
    Write-Host "Editor exit code: $code"
} finally {
    Remove-Item $Lock -Force -ErrorAction SilentlyContinue
}

