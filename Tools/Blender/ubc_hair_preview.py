# Renders the base male head with each pack hair piece, to pick a starting point for Teren's hair.
import bpy, sys, os, math
sys.path.insert(0, os.path.dirname(__file__))
import ubc_common as U

bpy.ops.wm.read_factory_settings(use_empty=True)
arm = U.import_male()
head_z = max((arm.matrix_world @ b.head_local).z for b in arm.data.bones if b.name == "Head")
pieces = {}
for nm in ("Hair_Buzzed", "Hair_SimpleParted", "Hair_Beard", "Hair_Long"):
    pieces[nm] = U.import_hair(nm, arm)
for nm, ms in pieces.items():
    for m in ms:
        print("PIECE", nm, m.name, len(m.data.vertices), [g.name for g in m.vertex_groups][:4], [x.name for x in m.data.materials])
U.studio(target=(0, 0, head_z + 0.08), dist=0.9, lens=60, res=(700, 800), az=math.radians(30))
for show in ("none", "Hair_Buzzed", "Hair_SimpleParted", "Hair_Beard"):
    for nm, ms in pieces.items():
        for m in ms:
            m.hide_render = (nm != show)
    U.render(os.path.join(U.OUT, "_preview", f"hair_{show}.png"))
print("HEADZ", head_z)
