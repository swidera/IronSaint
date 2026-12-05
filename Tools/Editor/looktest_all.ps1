# Varrum look test: full rebuild of both variants (realistic and JRPG) and their shots.
# Usage: powershell -File Tools\Editor\looktest_all.ps1 -Tag v3 [-Quality Preview|Production] [-SkipAssets] [-Only real|jrpg]
param([string]$Tag = "v3", [string]$Quality = "Preview", [switch]$SkipAssets, [string]$Only = "")
$E = "C:\Users\alext\IronSaint\Tools\Editor"
$run = { param($s) powershell -ExecutionPolicy Bypass -File "$E\run_editor_script.ps1" -Script "$E\$s.py" -Role lighting-env }
if (-not $SkipAssets) { foreach ($s in "looktest_import", "looktest_materials", "looktest_teren") { & $run $s } }
foreach ($v in "real", "jrpg") {
    if ($Only -and $Only -ne $v) { continue }
    $env:LOOKTEST_VARIANT = $v
    & $run "looktest_build_level"
    $map = if ($v -eq "jrpg") { "L_LookTest_Brannoc_JRPG" } else { "L_LookTest_Brannoc" }
    powershell -ExecutionPolicy Bypass -File "$E\looktest_build_lighting.ps1" -Quality $Quality -Map $map
    powershell -ExecutionPolicy Bypass -File "$E\looktest_shots.ps1" -Tag $Tag -Variant $v -TimeoutMin 12
}
