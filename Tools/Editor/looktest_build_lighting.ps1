# Varrum look test: CPU Lightmass build of L_LookTest_Brannoc (resavepackages -buildlighting) under the unreal lock.
param([string]$Quality = "Production", [string]$Map = "L_LookTest_Brannoc", [string]$Role = "lighting-env")
$ErrorActionPreference = "Stop"
$Lock = "C:\Users\alext\IronSaint\Saved\Locks\unreal.lock"
$Cmd = "C:\Program Files\Epic Games\UE_5.8\Engine\Binaries\Win64\UnrealEditor-Cmd.exe"
while ($true) {
    try { New-Item -ItemType File -Path $Lock -ErrorAction Stop | Out-Null; Set-Content $Lock "$Role $(Get-Date -Format o)"; break }
    catch { Write-Host "Lock held by: $(Get-Content $Lock). Waiting 60 s..."; Start-Sleep 60 }
}
try {
    & $Cmd "C:\Users\alext\IronSaint\Varrum.uproject" -run=resavepackages -buildlighting "-quality=$Quality" -allowcommandletrendering "-map=$Map" -unattended -nop4 -nosplash | Out-Null
    Write-Host "Lighting build exit code: $LASTEXITCODE"
} finally { Remove-Item $Lock -Force -ErrorAction SilentlyContinue }
