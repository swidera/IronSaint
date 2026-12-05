# Varrum look test: full (rendering) editor run of looktest_shots.py under the unreal AND blender locks
# (AgentRules: Blender must not run while a non-headless editor is open). Copies shots to Art\LookTest\Shots\<Tag>_*.png
param([string]$Tag = "v1", [string]$Role = "lighting-env", [int]$TimeoutMin = 25, [string]$Variant = "real")
$env:LOOKTEST_VARIANT = $Variant
$Suffix = if ($Variant -eq "jrpg") { "_jrpg" } else { "" }
$ErrorActionPreference = "Stop"
$Root = "C:\Users\alext\IronSaint"
$Locks = @("$Root\Saved\Locks\blender.lock", "$Root\Saved\Locks\unreal.lock")
$Editor = "C:\Program Files\Epic Games\UE_5.8\Engine\Binaries\Win64\UnrealEditor.exe"
$ShotDir = "$Root\Saved\Screenshots\WindowsEditor"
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
    if (Test-Path $ShotDir) { Get-ChildItem $ShotDir -Filter "Cam_*" | Remove-Item -Force }
    $p = Start-Process $Editor -ArgumentList @("$Root\Varrum.uproject", "-ExecCmds=`"py $($Root.Replace('\','/'))/Tools/Editor/looktest_shots.py`"", "-nosplash", "-nop4", "-windowed", "-ResX=1920", "-ResY=1080", "-ini:EditorPerProjectUserSettings:[/Script/UnrealEd.EditorPerformanceSettings]:bThrottleCPUWhenNotForeground=False") -PassThru
    if (-not $p.WaitForExit($TimeoutMin * 60 * 1000)) { $p.Kill(); Write-Host "Editor timed out and was killed" }
    New-Item -ItemType Directory -Force "$Root\Art\LookTest\Shots" | Out-Null
    Get-ChildItem $ShotDir -Filter "Cam_*.png" -ErrorAction SilentlyContinue | ForEach-Object {
        Copy-Item $_.FullName "$Root\Art\LookTest\Shots\$($Tag)_$($_.BaseName)$Suffix.png" -Force; Write-Host "Shot: $Root\Art\LookTest\Shots\$($Tag)_$($_.BaseName)$Suffix.png"
    }
} finally { foreach ($l in $held) { Remove-Item $l -Force -ErrorAction SilentlyContinue } }




