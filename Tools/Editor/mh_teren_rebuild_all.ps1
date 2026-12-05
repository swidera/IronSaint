# Varrum: rebuild the MetaHuman Teren chain after MHC_Teren changes (run AFTER the character is re-rigged in MetaHuman Creator).
# assemble (Optimized, env MH_QUALITY default high) -> post (2K cap, groom cards, softer skin, body FBX, stand anim; run once per build)
# -> Blender clothes (mh_clothes.py)
# -> level swap in L_LookTest_Brannoc_JRPG -> mh_* shots (+ mh_Teren_face.png) -> -game perf. One process at a time (locks).
# Usage: powershell -File Tools\Editor\mh_teren_rebuild_all.ps1 [-SkipBuild] [-SkipGame]
param([switch]$SkipBuild, [switch]$SkipGame)
$ErrorActionPreference = "Stop"
$E = "C:\Users\alext\IronSaint\Tools\Editor"
$S = "C:\Users\alext\IronSaint\Art\LookTest\Shots"
if (-not $env:MH_QUALITY) { $env:MH_QUALITY = "high" }   # hero character: High (denser face LOD0, better hair cards)
if (-not $SkipBuild) {
    & "$E\run_editor_full.ps1" -Script "$E\mh_teren_build_full.py" -TimeoutMin 60
    Get-Content C:\Users\alext\IronSaint\Saved\Logs\mh_teren_build.txt -TotalCount 3
}
$env:RUNPY_SCRIPT = "C:/Users/alext/IronSaint/Tools/Editor/mh_teren_post.py"
& "$E\run_editor_full.ps1" -Script "$E\run_py_then_quit.py"
& C:\Users\alext\IronSaint\Tools\Blender\run_blender.ps1 C:\Users\alext\IronSaint\Tools\Blender\mh_clothes.py | Select-String "^CLO"
$env:RUNPY_SCRIPT = "C:/Users/alext/IronSaint/Tools/Editor/mh_teren_level.py"
& "$E\run_editor_full.ps1" -Script "$E\run_py_then_quit.py"
Get-Content C:\Users\alext\IronSaint\Saved\Logs\mh_teren_level.txt | Select-Object -Last 3
& "$E\looktest_shots.ps1" -Tag mh -Variant jrpg -Role character-art
Copy-Item "$S\mh_Cam_6_TerenFace_jrpg.png" "$S\mh_Teren_face.png" -Force
Copy-Item "$S\mh_Cam_7_TerenFull_jrpg.png" "$S\mh_Teren_full.png" -Force
Write-Host "Face: $S\mh_Teren_face.png  Full: $S\mh_Teren_full.png"
if (-not $SkipGame) {
    $base = [int](nvidia-smi --query-gpu=memory.used --format=csv,noheader,nounits)
    $job = Start-Job { $m = 0; for ($i = 0; $i -lt 22; $i++) { Start-Sleep 5; $v = [int](nvidia-smi --query-gpu=memory.used --format=csv,noheader,nounits); if ($v -gt $m) { $m = $v } }; $m }
    & "$E\looktest_game.ps1" -Tag mh -Map L_LookTest_Brannoc_JRPG -Role character-art
    $peak = Receive-Job $job -Wait
    Write-Host "VRAM (nvidia-smi, whole GPU): idle $base MB, peak during -game $peak MB, delta $($peak - $base) MB"
}
