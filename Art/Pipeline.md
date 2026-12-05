# Varrum art pipeline (Blender 5.3 to UE 5.8)

All tools are Python run headless: `"C:\Program Files\Blender Foundation\Blender 5.3\blender.exe" -b --factory-startup --python Tools\Blender\<script>.py -- <args>`. The PC has 16 GB, so run one Blender at a time.

| Script | Output |
|---|---|
| `vr_common.py` | shared library: painted master material, outline, mesh builders, skeleton, skinning, IK rig, render helpers |
| `vr_props.py` | gladius, scutum, pilum builders |
| `build_characters.py -- teren\|legionary` | `Art/Characters/<Name>.blend` + style-sheet renders |
| `build_props.py -- house\|gladius` | `Art/Props/*.blend` + renders |
| `compose_stylesheet.py -- v1` | `Art/StyleSheet/StyleSheet_v1.png` |
| `anim_export.py` | `Art/Characters/SK_Varrum_Base.blend` (rig master with actions) + FBX files in `Art/Export/` + previews |

## Units and axes
- Scene unit scale **0.01**, length in centimetres: **1 Blender unit = 1 cm**. Model at real size (the base body is about 180 cm).
- Z up. Characters face **-Y** in Blender. Root bone head is at the origin.
- Never scale the armature object. Apply all object transforms before skinning.

## FBX export settings (`anim_export.py`, dict `FBX`)
`global_scale=1.0, apply_unit_scale=True, apply_scale_options='FBX_SCALE_NONE'`, which writes a cm FBX at 1:1 in UE. Also:
- `axis_forward='-Z', axis_up='Y'`
- `add_leaf_bones=False, use_armature_deform_only=True`
- `primary_bone_axis='Y', secondary_bone_axis='X', armature_nodetype='NULL'`
- `mesh_smooth_type='FACE', use_mesh_modifiers=True`

For animations, also set: `object_types={'ARMATURE'}`, `bake_anim=True`, active action only, no NLA, `bake_anim_step=1`, `simplify=0`, `force_startend_keying=True`.

The armature object is named `Armature`, so UE does not add an extra root bone. In UE, import animations onto the `SK_Varrum_Base` skeleton, with Import Uniform Scale 1.0 and Convert Scene off.

## v3 (current): realistic MPFB bodies on MPFB's game_engine rig
No animations existed yet, so v3 replaces the hand-built skeleton below. The new one is built by `Tools/Blender/vr_human.py` and `build_characters_v3.py`.
- **Body**: MPFB 2.0.18 (MakeHuman for Blender) base mesh with macro settings (gender/age/muscle/weight/height) and detail and expression targets. The shape keys are baked, the helper geometry is removed, and the result is converted to cm (1 BU = 1 cm, -Y forward, feet at Z=0). The base mesh, targets and weights are CC0 (see `Art/ThirdParty/MakeHuman/SOURCES.md`).
- **Rig**: MPFB built-in `game_engine` with MPFB's own CC0 skin weights. That gives 53 bones with UE mannequin names: `root` (MPFB's `Root` is renamed to `root`), `pelvis`, `spine_01..03`, `neck_01`, `head`, `clavicle/upperarm/lowerarm/hand_l|r`, all five fingers with three segments each (`thumb/index/middle/ring/pinky_01..03_l|r`), and `thigh/calf/foot/ball_l|r`.
- **Sockets**: three non-deform bones, exported as bones with no weights. Mirror them as UE skeleton sockets.
  - `weapon_r` (parent `hand_r`) and `weapon_l` (parent `hand_l`): placed at the palm centre, with the hand's roll.
  - `shield_l` (parent `lowerarm_l`): placed at 70% along the forearm.
- **Control rig**: the same `vr_common.build_control_rig` as before (IK hands/feet plus poles; rest deviation 0.0001 cm).
- **Gear**: armour and clothes are extracted from the body surface so they inherit MPFB weights and fit every body. Lorica hoops are lofted from body cross-sections. Rigid props are parented to the sockets.
- **Mesh budget**: the body is 13.4k quads, about 27k tris after subdivision 1 in UE (LOD0). A dressed character is about 60-80k tris including the outline hull, and LOD1 drops the hull.
- **Still to do**: re-export `SK_Varrum_Base.fbx` from a v3 character with the FBX settings above.
- **v4 (realism first)**:
  - `build_characters_v4.py` adds the CC0 pack assets (skin, eyes, brows, lashes, hair, `shoes03` boots) through `vr_human.make_human(assets=...)` before the shape-key bake.
  - It also uses PBR materials from `vr_pbr.py`.
  - `export_teren_v4.py` writes `Art/Export/Characters/Teren/SK_Teren_v4.fbx` plus 2K BC/N/ORM textures. That export uses the settings above, with sockets kept and the CTRL_ bones deleted. It is the first export on the v3+ skeleton. The v1 idle/walk FBX files are on the old skeleton and are superseded.

## Skeleton SK_Varrum_Base v1 (superseded by v3 above)
```
root
  pelvis
    spine_01 > spine_02 > spine_03
      neck_01 > head
      clavicle_l/r > upperarm > lowerarm > hand
          index_01 > index_02 (one chain drives all four fingers; split later if needed)
          thumb_01 > thumb_02
          weapon_r (hand_r)  socket: head = fist centre, +Y = blade direction
          shield_l (hand_l)  socket: head = fist centre, +Y = shield face normal
    thigh_l/r > calf > foot > ball
```
- 33 exported bones. Names follow the UE mannequin, so the IK Retargeter maps with few overrides.
- `weapon_r`/`shield_l` are exported as bones with no weights. Add same-named sockets on the skeleton, or attach to the bones directly.
- Control rig (Blender only, never exported because it is non-deform):
  - `CTRL_foot_l/r` and `CTRL_hand_l/r` are 2-bone IK targets; the foot/hand copies their rotation.
  - `CTRL_knee_*` and `CTRL_elbow_*` are pole targets, all parented to `root`.
  - Pole angles are solved automatically so the rest pose is exact (deviation 0.0005 cm).
- Skinning uses distance-to-bone weights over a per-part candidate bone set (`vr_common.skin`, with an optional per-bone bias, e.g. skirts bias to pelvis). Rigid parts (helmet, eyes) are weighted 100% to one bone.

## Naming
- `SK_` skeletal mesh/skeleton, `SM_` static mesh, `A_` animation, `M_` Blender master material (becomes `MI_` instances in UE), `T_` textures.
- Animations: `A_<Skeleton>_<Action>[_<Dir>]_<Weapon>[_<Var>]`, e.g. `A_Varrum_Walk_Fwd_Sword`, `A_Varrum_LightAtk_01_Sword`.
- Character-only animations use the character name: `A_Saint_Scripted_P1_Swing`.

## Delivered test assets
| File | Content |
|---|---|
| `Art/Export/SK_Varrum_Base.fbx` | Teren skinned to the skeleton: about 27k verts, 54k tris after baking subdivision; 14 materials. In-game target is subdivision 0, about 14k tris. |
| `A_Varrum_Idle_Sword.fbx` | frames 0-75 @ 30 fps (2.5 s), loop (last frame = first), in place |
| `A_Varrum_Walk_Fwd_Sword.fbx` | frames 0-32 @ 30 fps (1.07 s), loop, in place, stride 88 cm per cycle, so **play at 82.5 cm/s** for zero foot slide. Measured planted-foot error is 0.002 cm/frame. |

Previews: `Art/Export/Preview/walk_side_*.png`, `idle_*.png`.

## Authoring rules for later animations
1. Author on the IK controls plus FK spine, pelvis and head, keyed every frame or on poses. The FBX exporter bakes the deform bones.
2. **Locomotion loops (idle/walk/run/strafe) are in place.** Write the treadmill speed (cm/s) in the anim doc. Loops repeat frame 0 as the last frame.
3. **Attacks, dodges, hit reactions with travel and deaths use root motion on `root`.**
   - Animate `root` translation (and yaw) for the travel, and keep the pelvis over it.
   - Enable Root Motion on the UE asset.
   - `root` must start and end at the origin's local rest for the next action, so measure displacement per clip.
4. **Hit windows:** every attack gets a line in `Art/AnimNotes.md`: `A_Varrum_LightAtk_01_Sword: windup 0-7, active 8-11, recovery 12-24, cancel from 18, root travel 35 cm`. The same frames become AnimNotify states (`ANS_HitWindow`) and the data table rows (W1/W2). Data must match the animation (W10 done-when).
5. Weapons are separate `SM_`, attached at `weapon_r`/`shield_l`. In Blender, parent them to the bone (`vr_common.attach_to_bone`) for previews only.
6. 30 fps, no scale keys, no IK bones exported. Check the planted feet with the slide check in `anim_export.py` before export.
7. Outline hulls (`Outline` modifier) are preview-only and are stripped on export. In UE the outline/painted light come from the shared master material and post process.
