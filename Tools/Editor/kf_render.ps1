# Kest forge: full (rendering) editor run of kf_render.py under the unreal lock, on Varrum_NoCode.uproject
# (the C++ module DLL is blocked by Windows Smart App Control on this PC). Then picks the stills and joins the clip.
# Opens L_KestForge directly instead of the startup map (PracticeYard), whose C++-based prototype Blueprints cannot load
# without the code module and fill the Load Errors log.
# Usage: powershell -File Tools\Editor\kf_render.ps1 [-Seq "Stills,Clip"] [-TimeoutMin 60]
param([string]$Seq = "Stills,Clip", [int]$TimeoutMin = 60, [string]$Role = "kest-forge-scene")
$ErrorActionPreference = "Stop"
$Root = "C:\Users\alext\IronSaint"
$Lock = "$Root\Saved\Locks\unreal.lock"
$Editor = "C:\Program Files\Epic Games\UE_5.8\Engine\Binaries\Win64\UnrealEditor.exe"
$Project = "$Root\Varrum_NoCode.uproject"
New-Item -ItemType Directory -Force (Split-Path $Lock) | Out-Null
while ($true) {
    try { New-Item -ItemType File -Path $Lock -ErrorAction Stop | Out-Null; Set-Content $Lock "$Role $(Get-Date -Format o)"; break }
    catch { Write-Host "Lock held by: $(Get-Content $Lock). Waiting 60 s..."; Start-Sleep 60 }
}
try {
    $env:KF_SEQ = $Seq
    $p = Start-Process $Editor -ArgumentList @($Project, "/Game/Varrum/Maps/KestForge/L_KestForge", "-ExecCmds=`"py $($Root.Replace('\','/'))/Tools/Editor/kf_render.py`"", "-nosplash", "-nop4", "-windowed", "-ResX=1280", "-ResY=720", "-ini:EditorPerProjectUserSettings:[/Script/UnrealEd.EditorPerformanceSettings]:bThrottleCPUWhenNotForeground=False") -PassThru -WindowStyle Minimized
    $deadline = (Get-Date).AddMinutes($TimeoutMin)
    while (-not $p.HasExited) {
        Start-Sleep 5
        if ((Get-Date) -gt $deadline) { $p.Kill(); Write-Host "Editor timed out and was killed"; break }
    }
} finally { Remove-Item $Lock -Force -ErrorAction SilentlyContinue }
Get-Content "$Root\Saved\Logs\kf_render.txt"
foreach ($s in $Seq.Split(",")) {
    $n = (Get-ChildItem "$Root\Saved\MovieRenders\KestForge_$s" -File -ErrorAction SilentlyContinue).Count
    Write-Host "$s frames: $n"
}
