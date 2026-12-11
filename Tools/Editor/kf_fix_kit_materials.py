"""Kest forge scene: the Interchange glTF import left every kit material instance with no textures and a black base colour
(BaseColorMapWeight 0, BaseColor 0), so kit props rendered black. This re-points each kit MI at our master M_Varrum_PBR
and fills BaseColorMap / NormalMap / ARMMap from the source glTF's own material, using the textures Interchange imported
beside each mesh. Masked (alpha) materials such as leaves and grass become masked two-sided. Idempotent.
Run after kf_import_kits.py. Log: Saved/Logs/kf_fix_kit_materials.txt"""
import json
import os
import traceback
import unreal

ROOT = "C:/Users/alext/IronSaint"
LOG = ROOT + "/Saved/Logs/kf_fix_kit_materials.txt"
open(LOG, "w").close()


def log(m):
    with open(LOG, "a") as f:
        f.write(str(m) + "\n")


TP = ROOT + "/ThirdParty"
SRC = {
    "Props": TP + "/Quaternius_FantasyPropsMegaKit/Exports/glTF",
    "Village": TP + "/Quaternius_MedievalVillageMegaKit/Medieval Village MegaKit[Standard]/glTF",
    "Nature": TP + "/Quaternius_StylizedNatureMegaKit/glTF",
}
DST = "/Game/Varrum/Env/Kits"
MASTER = "/Game/Varrum/Materials/Master/M_Varrum_PBR"
R0 = 0.706  # the master's default ARM roughness, so RoughnessScale = wanted / R0
eal = unreal.EditorAssetLibrary
mel = unreal.MaterialEditingLibrary


def stem(uri):
    return os.path.splitext(os.path.basename(uri.replace("%20", " ")))[0]


def find_tex(kit, mesh, name):
    for p in (f"{DST}/{kit}/{mesh}/Textures/{name}", f"{DST}/{kit}/Textures/{name}"):
        if eal.does_asset_exist(p):
            return unreal.load_asset(p)
    for a in eal.list_assets(f"{DST}/{kit}", recursive=True, include_folder=False):
        if a.split(".")[-1] == name and str(eal.find_asset_data(a).asset_class_path.asset_name) == "Texture2D":
            return unreal.load_asset(a)
    return None


def gltf_materials(path):
    g = json.load(open(path, encoding="utf-8"))
    imgs = g.get("images", [])
    texs = g.get("textures", [])

    def img(ref):
        if not ref:
            return None
        s = texs[ref["index"]].get("source")
        return stem(imgs[s]["uri"]) if s is not None and "uri" in imgs[s] else None

    out = {}
    for m in g.get("materials", []):
        pbr = m.get("pbrMetallicRoughness", {})
        out[m.get("name", "")] = {
            "base": img(pbr.get("baseColorTexture")), "factor": pbr.get("baseColorFactor", [1, 1, 1, 1]),
            "mr": img(pbr.get("metallicRoughnessTexture")), "normal": img(m.get("normalTexture")),
            "metal": pbr.get("metallicFactor", 1.0), "rough": pbr.get("roughnessFactor", 1.0),
            "mask": m.get("alphaMode") in ("MASK", "BLEND"), "two": m.get("doubleSided", False),
        }
    return out


try:
    master = unreal.load_asset(MASTER)
    fixed = 0
    for kit, src in SRC.items():
        for a in eal.list_assets(f"{DST}/{kit}", recursive=True, include_folder=False):
            if str(eal.find_asset_data(a).asset_class_path.asset_name) != "MaterialInstanceConstant":
                continue
            parts = a.split(".")[0].split("/")  # /Game/Varrum/Env/Kits/<kit>/<mesh>/Materials/<mi>
            mesh, mi_name = parts[-3], parts[-1]
            gp = f"{src}/{mesh}.gltf"
            if not os.path.exists(gp):
                log(f"no glTF for {a}"); continue
            mats = gltf_materials(gp)
            key = mi_name if mi_name in mats else (mi_name[3:] if mi_name.startswith("MI_") and mi_name[3:] in mats else None)
            if key is None:
                cands = [k for k in mats if k.replace(" ", "_") in mi_name]
                key = cands[0] if cands else None
            if key is None:
                log(f"no glTF material for {a} (have {list(mats)})"); continue
            gm = mats[key]
            mi = unreal.load_asset(a)
            mi.set_editor_property("parent", master)
            mel.clear_all_material_instance_parameters(mi)
            f = gm["factor"]
            mel.set_material_instance_vector_parameter_value(mi, "Tint", unreal.LinearColor(f[0], f[1], f[2], 1))
            notes = []
            for param, tname in (("BaseColorMap", gm["base"]), ("NormalMap", gm["normal"]), ("ARMMap", gm["mr"])):
                if not tname:
                    continue
                t = find_tex(kit, mesh, tname)
                if t is None:
                    notes.append(f"missing {tname}"); continue
                if param == "NormalMap":
                    t.set_editor_property("flip_green_channel", True)  # glTF normals are OpenGL style
                    t.set_editor_property("compression_settings", unreal.TextureCompressionSettings.TC_NORMALMAP)
                    t.set_editor_property("srgb", False)
                    eal.save_loaded_asset(t)
                if param == "ARMMap":
                    t.set_editor_property("srgb", False)
                    eal.save_loaded_asset(t)
                mel.set_material_instance_texture_parameter_value(mi, param, t)
                notes.append(f"{param}={tname}")
            if gm["mask"] and gm["base"]:
                # the master reads opacity from a linear (masks) sampler, so the cut-out needs a non-sRGB copy of the colour map
                bt = find_tex(kit, mesh, gm["base"])
                if bt is not None:
                    bp = bt.get_path_name().split(".")[0]
                    mp = bp + "_Mask"
                    mt = unreal.load_asset(mp) if eal.does_asset_exist(mp) else eal.duplicate_asset(bp, mp)
                    if mt is not None:
                        mt.set_editor_property("srgb", False)
                        mt.set_editor_property("compression_settings", unreal.TextureCompressionSettings.TC_DEFAULT)
                        eal.save_loaded_asset(mt)
                        mel.set_material_instance_texture_parameter_value(mi, "OpacityMap", mt)
                        mel.set_material_instance_scalar_parameter_value(mi, "OpacityUseAlpha", 1.0)
                        notes.append("OpacityMap=alpha")
            if not gm["mr"]:
                # no metal/rough map: the master's default ARM is (1, R0, 0); scale to the glTF factors
                mel.set_material_instance_scalar_parameter_value(mi, "RoughnessScale", min(gm["rough"], 1.0) / R0)
                mel.set_material_instance_scalar_parameter_value(mi, "MetallicScale", 0.0 if gm["metal"] >= 1.0 else gm["metal"])
            ov = mi.get_editor_property("base_property_overrides")
            ov.set_editor_property("override_blend_mode", True)
            ov.set_editor_property("blend_mode", unreal.BlendMode.BLEND_MASKED if gm["mask"] else unreal.BlendMode.BLEND_OPAQUE)
            ov.set_editor_property("override_two_sided", True)
            ov.set_editor_property("two_sided", bool(gm["mask"] or gm["two"]))
            mi.set_editor_property("base_property_overrides", ov)
            mel.update_material_instance(mi)
            eal.save_loaded_asset(mi)
            fixed += 1
            log(f"{a}: {key} {' '.join(notes)} mask={gm['mask']}")
    log(f"fixed {fixed}")
    log("DONE")
except Exception:
    log("FAILED " + traceback.format_exc())
