# Rules for agents working on this PC

The PC has 16 GB RAM and several agents work at once. Follow these so you don't break each other.

1. **One Unreal process at a time.** Before starting `UnrealEditor.exe` or `UnrealEditor-Cmd.exe`, or running `Build.bat`, take the lock: create `C:\Users\alext\IronSaint\Saved\Locks\unreal.lock` containing your role name and the time, with an exclusive create (PowerShell: `New-Item -ItemType File -Path <lock> -ErrorAction Stop`). If it exists, wait (check every 60 s; a lock older than 45 minutes with no UnrealEditor/UnrealBuildTool process running is stale and may be deleted). Delete the lock when finished. Compiling while an editor process has the DLL loaded fails, which is why compile and editor share one lock.
2. **Build command:** `& "C:\Program Files\Epic Games\UE_5.8\Engine\Build\BatchFiles\Build.bat" VarrumEditor Win64 Development "-Project=C:\Users\alext\IronSaint\Varrum.uproject" -WaitMutex -NoHotReload`
3. **Headless editor scripting:** `& "C:\Program Files\Epic Games\UE_5.8\Engine\Binaries\Win64\UnrealEditor-Cmd.exe" "C:\Users\alext\IronSaint\Varrum.uproject" -run=pythonscript -script="<abs path to .py>" -unattended -nop4 -nosplash -NullRHI` (drop -NullRHI if a step needs rendering). Python Editor Script plugin is enabled. Keep scripts in `Tools\Editor\`, make them idempotent (safe to rerun), and save assets explicitly.
4. **Blender** runs in background mode only, one process at a time, and not while a non-headless editor is open. Check free memory first (`Get-CimInstance Win32_OperatingSystem` FreePhysicalMemory); if under 3 GB, wait.
5. **Folders you own** are given in your brief. Don't edit another role's files; if you need a change there, say so in your report.
6. **Never commit or push.** The lead does that.
7. **Data, not hard-coding**, naming and flags: `Design\Reference\AgentBuildGuide.md`. No timed parry anywhere. All player-facing text in string tables.

8. **Blender lock:** before running Blender take `C:\Users\alext\IronSaint\Saved\Locks\blender.lock` the same way as the unreal lock (exclusive create, delete when done, wait if present, stale after 45 minutes with no blender.exe running). Hold it per Blender run, not for your whole task, so others can interleave.
