# Plays UAL2 clips (same skeleton as the base pack) on the built Teren and renders a short video,
# to check how the armour and face hold up in motion before Unreal.
# Usage: run_blender.ps1 ubc_teren_motion.py [-- still|video]
import bpy, sys, os, math
sys.path.insert(0, os.path.dirname(__file__))
import ubc_common as U
from mathutils import Vector

MODE = sys.argv[sys.argv.index("--") + 1] if "--" in sys.argv else "video"
bpy.ops.wm.open_mainfile(filepath=os.path.join(U.OUT, "Teren_UBC.blend"))
arm = bpy.data.objects["Armature"]
before = set(bpy.data.objects)
bpy.ops.import_scene.gltf(filepath=r"C:\Users\alext\IronSaint\Art\ThirdParty\Quaternius\UAL2_Standard\UAL2_Standard.glb")
for o in [o for o in bpy.data.objects if o not in before]:
    o.hide_render = True; o.hide_viewport = True
CLIPS = ["Idle_Shield_Loop", "Sword_Regular_Combo", "Sword_Heavy_Combo", "Sword_Dash", "Hit_Knockback"]
sc = bpy.context.scene
sc.render.fps = 30
ad = arm.animation_data or arm.animation_data_create()
# lay the clips end to end with NLA strips
track = ad.nla_tracks.new(); track.name = "Clips"
f = 1
marks = []
for nm in CLIPS:
    act = bpy.data.actions[nm]
    s = track.strips.new(nm, f, act)
    if hasattr(s, "action_slot") and act.slots:
        s.action_slot = act.slots[0]
    if nm.endswith("_Loop"):
        s.repeat = 2.0
    marks.append((nm, f, int(s.frame_end)))
    f = int(s.frame_end) + 6
sc.frame_start, sc.frame_end = 1, f
print("CLIPS", marks)
HC = arm.matrix_world @ arm.data.bones["Head"].head_local
U.studio(target=(0, 0, 1.0), dist=4.2, lens=45, res=(1280, 720), az=math.radians(30), el=math.radians(6))
sc.eevee.taa_render_samples = 16
if MODE == "still":
    for nm, a, b in marks:
        sc.frame_set((a + b) // 2)
        U.render(os.path.join(U.OUT, "_preview", f"pose_{nm}.png"))
else:
    sc.render.image_settings.media_type = "VIDEO"
    sc.render.image_settings.file_format = "FFMPEG"
    sc.render.ffmpeg.format = "MPEG4"; sc.render.ffmpeg.codec = "H264"
    sc.render.ffmpeg.constant_rate_factor = "HIGH"
    sc.render.filepath = os.path.join(U.OUT, "_preview", "Teren_UBC_motion_blender.mp4")
    bpy.ops.render.render(animation=True)
