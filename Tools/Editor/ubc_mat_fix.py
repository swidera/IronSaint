"""Hook Teren_UBC's textures into the material instances the glTF import left empty. Log: Saved/Logs/ubc_mat_fix.txt"""
import traceback
import unreal

LOG = "C:/Users/alext/IronSaint/Saved/Logs/ubc_mat_fix.txt"
open(LOG, "w").close()


def log(m):
    with open(LOG, "a") as f:
        f.write(str(m) + "\n")


D = "/Game/Varrum/Characters/Teren_UBC/Teren_UBC/"
MEL = unreal.MaterialEditingLibrary
# material -> (base colour, normal, metallic-roughness, roughness, metallic, masked)
MATS = {
    "MI_Superhero_Male": ("T_Teren_Skin", "T_Superhero_Male_Normal", None, 0.55, 0.0, False),
    "MI_Eyes": ("T_Teren_Eye", "T_Eye_Normal", None, 0.35, 0.0, False),
    "MI_Teren_Hair": ("T_Teren_Hair", "T_Hair_1_Normal", None, 0.82, 0.0, False),
    "MI_Teren_Stubble": ("T_Teren_Stubble", None, None, 0.8, 0.0, True),
    "MI_Teren_Leather": ("T_Teren_Leather", None, None, 0.72, 0.0, False),
    "MI_Teren_LeatherDark": ("T_Teren_LeatherDark", None, None, 0.6, 0.0, False),
    "MI_Teren_Tunic": ("T_Teren_Tunic", None, None, 0.85, 0.0, False),
    "MI_Teren_Bronze": ("T_Teren_Bronze", None, None, 0.5, 1.0, False),
    "MI_Teren_Steel": ("T_Teren_Steel", None, None, 0.3, 1.0, False),
}
try:
    parent = unreal.load_asset("/InterchangeAssets/Materials/PBRSurfaceMaterial_MR")
    tn = [str(n) for n in MEL.get_texture_parameter_names(parent)]
    sn = [str(n) for n in MEL.get_scalar_parameter_names(parent)]
    vn = [str(n) for n in MEL.get_vector_parameter_names(parent)]
    sw = [str(n) for n in MEL.get_static_switch_parameter_names(parent)]
    log(f"tex params {tn}\nscalar {sn}\nvector {vn}\nswitch {sw}")

    def pick(names, *keys):
        for n in names:
            if all(k.lower() in n.lower() for k in keys):
                return n
        return None
    P_BASE = pick(tn, "base", "color") or pick(tn, "basecolor")
    P_NRM = pick(tn, "normal")
    P_MR = pick(tn, "metallic", "rough") or pick(tn, "rough")
    P_R = pick(sn, "roughness")
    P_M = pick(sn, "metallic")
    log(f"using base={P_BASE} normal={P_NRM} mr={P_MR} rough={P_R} metal={P_M}")
    for mname, (b, n, mr, r, m, masked) in MATS.items():
        mi = unreal.load_asset(D + "Materials/" + mname)
        if not mi:
            log(f"missing {mname}"); continue
        for pname, tex in ((P_BASE, b), (P_NRM, n), (P_MR, mr)):
            if pname and tex:
                t = unreal.load_asset(D + "Textures/" + tex)
                ok = MEL.set_material_instance_texture_parameter_value(mi, pname, t)
                if not ok:
                    vals = [v for v in mi.get_editor_property("texture_parameter_values") if str(v.parameter_info.name) != pname]
                    tp = unreal.TextureParameterValue()
                    pi = unreal.MaterialParameterInfo(); pi.set_editor_property("name", pname)
                    tp.set_editor_property("parameter_info", pi); tp.set_editor_property("parameter_value", t)
                    vals.append(tp)
                    mi.set_editor_property("texture_parameter_values", vals)
                    ok = "direct"
                log(f"{mname}.{pname} = {tex} ({ok})")
                wname = pname + "Weight"
                if wname in sn:
                    if not MEL.set_material_instance_scalar_parameter_value(mi, wname, 1.0):
                        sv = [v for v in mi.get_editor_property("scalar_parameter_values") if str(v.parameter_info.name) != wname]
                        sp = unreal.ScalarParameterValue()
                        pi = unreal.MaterialParameterInfo(); pi.set_editor_property("name", wname)
                        sp.set_editor_property("parameter_info", pi); sp.set_editor_property("parameter_value", 1.0)
                        sv.append(sp)
                        mi.set_editor_property("scalar_parameter_values", sv)
        for s in sw:
            low = s.lower()
            want = None
            if "base" in low and "color" in low:
                want = bool(b)
            elif "normal" in low:
                want = bool(n)
            elif "metal" in low or "rough" in low:
                want = bool(mr)
            if want is not None:
                MEL.set_material_instance_static_switch_parameter_value(mi, s, want)
                log(f"{mname} switch {s} = {want}")
        def setsc(name, val):
            if MEL.set_material_instance_scalar_parameter_value(mi, name, val):
                return
            sv = [v for v in mi.get_editor_property("scalar_parameter_values") if str(v.parameter_info.name) != name]
            sp = unreal.ScalarParameterValue()
            pi = unreal.MaterialParameterInfo(); pi.set_editor_property("name", name)
            sp.set_editor_property("parameter_info", pi); sp.set_editor_property("parameter_value", val)
            sv.append(sp)
            mi.set_editor_property("scalar_parameter_values", sv)
        if r is not None and P_R:
            setsc(P_R, r)
        if P_M:
            setsc(P_M, m)
        if b and "BaseColorMapWeight" in sn:
            setsc("BaseColorMapWeight", 1.0)
        for v in vn:
            if "base" in v.lower() and "color" in v.lower():
                MEL.set_material_instance_vector_parameter_value(mi, v, unreal.LinearColor(1, 1, 1, 1))
        if masked:
            ov = mi.get_editor_property("base_property_overrides")
            ov.set_editor_property("override_blend_mode", True)
            ov.set_editor_property("blend_mode", unreal.BlendMode.BLEND_MASKED)
            mi.set_editor_property("base_property_overrides", ov)
        log(f"{mname} tex={[(str(v.parameter_info.name), v.parameter_value.get_name() if v.parameter_value else None) for v in mi.get_editor_property('texture_parameter_values')]} sc={[(str(v.parameter_info.name), v.parameter_value) for v in mi.get_editor_property('scalar_parameter_values')]}")
        MEL.update_material_instance(mi)
        unreal.EditorAssetLibrary.save_loaded_asset(mi)
    log("DONE")
except Exception:
    log("FAILED " + traceback.format_exc())
