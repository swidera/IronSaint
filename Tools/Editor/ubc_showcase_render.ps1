# Full (rendering) editor run of ubc_showcase_render.py under the unreal lock, then joins the frames into an MP4 with Blender.
# Opens Varrum_NoCode.uproject: the C++ game module DLL is blocked by Windows Smart App Control on this PC (error 4551).
param([string]$Role = "ubc-teren", [int]$TimeoutMin = 40)
$ErrorActionPreference = "Stop"
$Root = "C:\Users\alext\IronSaint"
$Lock = "$Root\Saved\Locks\unreal.lock"
$Editor = "C:\Program Files\Epic Games\UE_5.8\Engine\Binaries\Win64\UnrealEditor.exe"
$Project = "$Root\Varrum_NoCode.uproject"
while ($true) {
    try { New-Item -ItemType File -Path $Lock -ErrorAction Stop | Out-Null; Set-Content $Lock "$Role $(Get-Date -Format o)"; break }
    catch { Write-Host "Lock held by: $(Get-Content $Lock). Waiting 60 s..."; Start-Sleep 60 }
}
try {
    $p = Start-Process $Editor -ArgumentList @($Project, "-ExecCmds=`"py $($Root.Replace('\','/'))/Tools/Editor/ubc_showcase_render.py`"", "-nosplash", "-nop4", "-windowed", "-ResX=1280", "-ResY=720", "-ini:EditorPerProjectUserSettings:[/Script/UnrealEd.EditorPerformanceSettings]:bThrottleCPUWhenNotForeground=False") -PassThru
    $deadline = (Get-Date).AddMinutes($TimeoutMin)
    while (-not $p.HasExited) {
        Start-Sleep 5
        if ((Get-Date) -gt $deadline) { $p.Kill(); Write-Host "Editor timed out and was killed"; break }
    }
} finally { Remove-Item $Lock -Force -ErrorAction SilentlyContinue }
Get-Content "$Root\Saved\Logs\ubc_showcase_render.txt"
$n = (Get-ChildItem "$Root\Saved\MovieRenders\Teren_UBC_Showcase\*.jpeg", "$Root\Saved\MovieRenders\Teren_UBC_Showcase\*.jpg" -ErrorAction SilentlyContinue).Count
Write-Host "frames: $n"
