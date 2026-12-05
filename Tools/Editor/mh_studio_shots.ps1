# Varrum: full (rendering) editor run of mh_studio_shots.py under the blender + unreal locks (AgentRules).
# Usage: powershell -File Tools\Editor\mh_studio_shots.ps1 -Job <abs json> [-TimeoutMin 40]
param([Parameter(Mandatory = $true)][string]$Job, [string]$Role = "character-art", [int]$TimeoutMin = 40)
$ErrorActionPreference = "Stop"
$Root = "C:\Users\alext\IronSaint"
$env:MH_STUDIO_JOB = $Job
$Locks = @("$Root\Saved\Locks\blender.lock", "$Root\Saved\Locks\unreal.lock")
$Editor = "C:\Program Files\Epic Games\UE_5.8\Engine\Binaries\Win64\UnrealEditor.exe"
$held = @()
try {
    foreach ($lock in $Locks) {
        while ($true) {
            try { New-Item -ItemType File -Path $lock -ErrorAction Stop | Out-Null; Set-Content $lock "$Role $(Get-Date -Format o)"; $held += $lock; break }
            catch {
                $age = (Get-Date) - (Get-Item $lock).LastWriteTime
                $busy = Get-Process | Where-Object { $_.Name -match '^(UnrealEditor|UnrealEditor-Cmd|UnrealBuildTool|blender)$' }
                if ($age.TotalMinutes -gt 45 -and -not $busy) { Remove-Item $lock -Force; continue }
                Write-Host "Lock $lock held by: $(Get-Content $lock). Waiting 60 s..."; Start-Sleep 60
            }
        }
    }
    $p = Start-Process $Editor -ArgumentList @("$Root\Varrum.uproject", "-ExecCmds=`"py $($Root.Replace('\','/'))/Tools/Editor/mh_studio_shots.py`"", "-nosplash", "-nop4", "-windowed", "-ResX=1600", "-ResY=900", "-ini:EditorPerProjectUserSettings:[/Script/UnrealEd.EditorPerformanceSettings]:bThrottleCPUWhenNotForeground=False") -PassThru
    $peak = 0
    $deadline = (Get-Date).AddMinutes($TimeoutMin)
    while (-not $p.HasExited) {
        Start-Sleep 5; try { $p.Refresh(); if ($p.PeakWorkingSet64 -gt $peak) { $peak = $p.PeakWorkingSet64 } } catch {}
        if ((Get-Date) -gt $deadline) { $p.Kill(); Write-Host "Editor timed out and was killed"; break }
    }
    Write-Host ("Editor peak working set: {0} MB" -f [math]::Round($peak / 1MB))
} finally { foreach ($l in $held) { Remove-Item $l -Force -ErrorAction SilentlyContinue } }
