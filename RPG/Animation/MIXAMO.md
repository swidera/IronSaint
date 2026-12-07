# Mixamo animations for Teren

Mixamo needs your own free Adobe account, so you do the sign-in and the downloads. Everything else is ready.

## Upload
1. Go to https://www.mixamo.com and sign in with your Adobe account.
2. **Upload Character** and choose `RPG/Art/Characters/Teren/Export/Teren_Mixamo.fbx` (textures are embedded).
3. Teren already has a Mixamo-named skeleton (`mixamorig:Hips`, ...), so Mixamo should use it without asking for the
   auto-rigger markers. If it does show the marker screen, place the chin, wrists, elbows, knees and groin markers
   and keep "Skeleton LOD: Standard (65)".

## Clips (first set, from the Varrum plan)
| Clip in Godot | Search Mixamo for | Settings |
|---|---|---|
| idle | "Idle" (a calm, weight-shifting one, e.g. "Breathing Idle") | |
| walk | "Walking" | tick **In Place** |
| run | "Running" | tick **In Place** |
| jump | "Jump" | |
| turn_left / turn_right | "Left Turn 90" / "Right Turn 90" | |
| attack | "Punching" or "Sword And Shield Slash" (pick by weapon) | |
| hit | "Hit Reaction" | |
| death | "Dying" | |

## Download settings (every clip)
- Format **FBX Binary (.fbx)**, Skin **Without Skin**, Frames per second **30**, Keyframe Reduction **none**.
- Save the files into `RPG/Animation/Mixamo/` with the names from the first column (`idle.fbx`, `walk.fbx`, ...).

Then tell Claude: the clips get imported into the Godot project as an AnimationLibrary and retargeted
to Teren through Godot's humanoid profile (the same bone map as the character).
