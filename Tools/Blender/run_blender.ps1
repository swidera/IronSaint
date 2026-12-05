# Runs one headless Blender job under the shared Blender lock (Design\AgentRules.md rule 8)
# and the free-memory check (rule 4).
# Usage: powershell -File run_blender.ps1 <script.py> [args passed after --]
param([Parameter(Mandatory = $true)][string]$Script, [string[]]$ScriptArgs = @())
$lock = "C:\Users\alext\IronSaint\Saved\Locks\blender.lock"
$exe = "C:\Program Files\Blender Foundation\Blender 5.3\blender.exe"
New-Item -ItemType Directory -Force (Split-Path $lock) | Out-Null
while ($true) {
    try {
        New-Item -ItemType File -Path $lock -ErrorAction Stop | Out-Null
        Set-Content -Path $lock -Value "W7 art lead $(Get-Date -Format o) $Script"
        break
    } catch {
        $item = Get-Item $lock -ErrorAction SilentlyContinue
        if ($item -and ((Get-Date) - $item.LastWriteTime).TotalMinutes -gt 45 -and -not (Get-Process blender -ErrorAction SilentlyContinue)) {
            Remove-Item $lock -Force -ErrorAction SilentlyContinue
            continue
        }
        Write-Output "waiting for blender.lock"
        Start-Sleep -Seconds 30
    }
}
try {
    while (((Get-CimInstance Win32_OperatingSystem).FreePhysicalMemory / 1MB) -lt 3) {
        Write-Output "waiting for 3 GB free RAM"
        Start-Sleep -Seconds 30
    }
    $a = @('-b', '--factory-startup', '--python', $Script)
    if ($ScriptArgs.Count -gt 0) { $a += '--'; $a += $ScriptArgs }
    & $exe @a 2>&1 | ForEach-Object { "$_" }
} finally {
    Remove-Item $lock -Force -ErrorAction SilentlyContinue
}
