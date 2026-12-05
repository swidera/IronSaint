# Varrum look test: -game run of L_LookTest_Brannoc at 1920x1080 (uncooked, editor binary) for performance.
# The default pawn spawns at the PlayerStart (the over-the-shoulder street view). No keyboard input is sent.
# Records: CSV profile (frame/game/render/GPU ms, loading frames dropped), working set samples and peak, and a window grab.
# Holds the blender + unreal locks (no Blender while a rendering Unreal process is open).
param([string]$Tag = "v1", [string]$Role = "lighting-env", [int]$Seconds = 70, [string]$Map = "L_LookTest_Brannoc")
$ErrorActionPreference = "Stop"
$Root = "C:\Users\alext\IronSaint"
$Locks = @("$Root\Saved\Locks\blender.lock", "$Root\Saved\Locks\unreal.lock")
$Editor = "C:\Program Files\Epic Games\UE_5.8\Engine\Binaries\Win64\UnrealEditor.exe"
$ShotDst = "$Root\Art\LookTest\Shots"
Add-Type -AssemblyName System.Drawing
Add-Type @"
using System; using System.Runtime.InteropServices;
public class W { [DllImport("user32.dll")] public static extern bool GetWindowRect(IntPtr h, out RECT r);
 public struct RECT { public int L, T, R, B; } }
"@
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
    $csvDir = "$Root\Saved\Profiling\CSV"
    $before = @(Get-ChildItem $csvDir -Filter *.csv -ErrorAction SilentlyContinue | ForEach-Object FullName)
    $p = Start-Process $Editor -ArgumentList @("$Root\Varrum.uproject", "/Game/Varrum/Maps/LookTest/$Map", "-game", "-windowed",
        "-ResX=1920", "-ResY=1080", "-nosplash", "-nop4", "-csvCaptureFrames=3000",
        "-ExecCmds=`"t.MaxFPS 0, r.VSync 0, stat unit, stat fps`"") -PassThru
    $samples = @()
    for ($i = 0; $i -lt $Seconds; $i += 5) { Start-Sleep 5; $p.Refresh(); if ($i -ge 30) { $samples += $p.WorkingSet64 } }
    $p.Refresh(); $h = $p.MainWindowHandle
    $r = New-Object W+RECT; [W]::GetWindowRect($h, [ref]$r) | Out-Null
    $bmp = New-Object System.Drawing.Bitmap(($r.R - $r.L), ($r.B - $r.T))
    $g = [System.Drawing.Graphics]::FromImage($bmp); $g.CopyFromScreen($r.L, $r.T, 0, 0, $bmp.Size)
    New-Item -ItemType Directory -Force $ShotDst | Out-Null
    $grab = "$ShotDst\$($Tag)_$($Map)_game.png"; $bmp.Save($grab); $g.Dispose(); $bmp.Dispose()
    $peak = [math]::Round($p.PeakWorkingSet64 / 1MB); $priv = [math]::Round($p.PrivateMemorySize64 / 1MB)
    Write-Host ("WorkingSetAvgMB={0} PeakWorkingSetMB={1} PrivateMB={2} Grab={3}" -f [math]::Round(($samples | Measure-Object -Average).Average / 1MB), $peak, $priv, $grab)
    $p.CloseMainWindow() | Out-Null
    if (-not $p.WaitForExit(30000)) { $p.Kill() }
    $csv = Get-ChildItem $csvDir -Filter *.csv -ErrorAction SilentlyContinue | Where-Object { $before -notcontains $_.FullName } | Sort-Object LastWriteTime | Select-Object -Last 1
    if ($csv) {
        $rows = @(Import-Csv $csv.FullName | Where-Object { $_.FrameTime -match '^[0-9.]+$' })
        $rows = $rows | Select-Object -Skip ([int]($rows.Count * 0.4))   # drop loading/warm-up frames
        foreach ($col in "FrameTime", "GameThreadTime", "RenderThreadTime", "GPUTime") {
            $v = @($rows | ForEach-Object { [double]$_.$col } | Sort-Object)
            if ($v.Count) { Write-Host ("{0}: median {1:N2} ms, p95 {2:N2} ms ({3} frames)" -f $col, $v[[int]($v.Count / 2)], $v[[int]($v.Count * 0.95)], $v.Count) }
        }
        Write-Host "CSV=$($csv.FullName)"
    } else { Write-Host "No CSV profile written" }
} finally { foreach ($l in $held) { Remove-Item $l -Force -ErrorAction SilentlyContinue } }

