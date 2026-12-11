# Kest forge: CPU Lightmass bake of L_KestForge (resavepackages -buildlighting) under the unreal lock, on Varrum_NoCode.uproject.
# Usage: powershell -File Tools\Editor\kf_bake.ps1 [-Quality Production|High|Medium|Preview]
param([string]$Quality = "Production", [string]$Role = "kest-forge-scene")
$ErrorActionPreference = "Stop"
$Root = "C:\Users\alext\IronSaint"
$Lock = "$Root\Saved\Locks\unreal.lock"
$Cmd = "C:\Program Files\Epic Games\UE_5.8\Engine\Binaries\Win64\UnrealEditor-Cmd.exe"
New-Item -ItemType Directory -Force (Split-Path $Lock) | Out-Null
while ($true) {
    try { New-Item -ItemType File -Path $Lock -ErrorAction Stop | Out-Null; Set-Content $Lock "$Role $(Get-Date -Format o)"; break }
    catch { Write-Host "Lock held by: $(Get-Content $Lock). Waiting 60 s..."; Start-Sleep 60 }
}
$t = Get-Date
try {
    & $Cmd "$Root\Varrum_NoCode.uproject" -run=resavepackages -buildlighting "-quality=$Quality" -allowcommandletrendering "-map=L_KestForge" -unattended -nop4 -nosplash "-abslog=$Root\Saved\Logs\kf_bake.log" | Out-Null
    Write-Host "Lighting build exit code: $LASTEXITCODE after $([int]((Get-Date) - $t).TotalMinutes) min"
} finally { Remove-Item $Lock -Force -ErrorAction SilentlyContinue }
Select-String -Path "$Root\Saved\Logs\kf_bake.log" -Pattern "Lighting|lightmass|Error" | Select-Object -Last 15 | ForEach-Object { $_.Line }
