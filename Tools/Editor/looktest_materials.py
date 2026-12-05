"""Varrum look test, step 2: master materials and instances.
  /Game/Varrum/Materials/Master/M_Varrum_PBR      layered PBR master (BaseColor/Normal/ARM/Opacity maps, tint,
                                                   desaturation, world-aligned switch, grime, wetness, emissive)
  /Game/Varrum/Materials/Master/M_Varrum_Backdrop unlit HDRI sky/backdrop sphere
  /Game/Varrum/Materials/PostProcess/M_PP_VarrumOutline  subtle depth/normal edge (post-process)
  /Game/Varrum/LookTest/Materials/MI_*            one instance per surface / prop
Idempotent: rebuilds masters and instances each run.
"""
import json
import unreal

eal = unreal.EditorAssetLibrary
mel = unreal.MaterialEditingLibrary
tools = unreal.AssetToolsHelpers.get_asset_tools()
LT = "/Game/Varrum/LookTest"
MASTER = "/Game/Varrum/Materials/Master"
PP = "/Game/Varrum/Materials/PostProcess"
MIDIR = LT + "/Materials"
LOG = r"C:/Users/alext/IronSaint/Saved/Logs/looktest_materials.json"
report = {"errors": [], "instances": []}


def fresh_material(path):
    if eal.does_asset_exist(path):
        m = unreal.load_asset(path)
        mel.delete_all_material_expressions(m)
        return m
    d, n = path.rsplit("/", 1)
    return tools.create_asset(n, d, unreal.Material, unreal.MaterialFactoryNew())


def E(m, cls, x, y, **props):
    e = mel.create_material_expression(m, cls, x, y)
    for k, v in props.items():
        e.set_editor_property(k, v)
    return e


def C(a, ao, b, bi):
    if not mel.connect_material_expressions(a, ao, b, bi):
        report["errors"].append(f"connect {a.get_name()}.{ao} -> {b.get_name()}.{bi}")


def P(e, ao, prop):
    if not mel.connect_material_property(e, ao, prop):
        report["errors"].append(f"prop {e.get_name()}.{ao} -> {prop}")


def scalar(m, name, val, x, y, group="Varrum"):
    return E(m, unreal.MaterialExpressionScalarParameter, x, y, parameter_name=name, default_value=val, group=group)


def vector(m, name, val, x, y, group="Varrum"):
    return E(m, unreal.MaterialExpressionVectorParameter, x, y, parameter_name=name,
             default_value=unreal.LinearColor(*val), group=group)


def custom(m, x, y, code, inputs, out):
    e = E(m, unreal.MaterialExpressionCustom, x, y, code=code, output_type=out)
    ins = []
    for n in inputs:
        ci = unreal.CustomInput()
        ci.set_editor_property("input_name", n)
        ins.append(ci)
    e.set_editor_property("inputs", ins)
    return e


F1 = unreal.CustomMaterialOutputType.CMOT_FLOAT1
F2 = unreal.CustomMaterialOutputType.CMOT_FLOAT2
F3 = unreal.CustomMaterialOutputType.CMOT_FLOAT3
MP = unreal.MaterialProperty

WORLD_UV = """
float3 n = abs(N);
float2 uv;
if (n.z >= n.x && n.z >= n.y) uv = P.xy;
else if (n.x >= n.y) uv = float2(P.y, -P.z);
else uv = float2(P.x, -P.z);
return uv / max(S, 1.0);
"""

FBM = """
float3 p = P * S;
float a = 0.5, v = 0.0;
for (int o = 0; o < 4; o++) {
  float3 i = floor(p); float3 f = frac(p); f = f * f * (3.0 - 2.0 * f);
  float n000 = frac(sin(dot(i + float3(0,0,0), float3(127.1,311.7,74.7))) * 43758.5453);
  float n100 = frac(sin(dot(i + float3(1,0,0), float3(127.1,311.7,74.7))) * 43758.5453);
  float n010 = frac(sin(dot(i + float3(0,1,0), float3(127.1,311.7,74.7))) * 43758.5453);
  float n110 = frac(sin(dot(i + float3(1,1,0), float3(127.1,311.7,74.7))) * 43758.5453);
  float n001 = frac(sin(dot(i + float3(0,0,1), float3(127.1,311.7,74.7))) * 43758.5453);
  float n101 = frac(sin(dot(i + float3(1,0,1), float3(127.1,311.7,74.7))) * 43758.5453);
  float n011 = frac(sin(dot(i + float3(0,1,1), float3(127.1,311.7,74.7))) * 43758.5453);
  float n111 = frac(sin(dot(i + float3(1,1,1), float3(127.1,311.7,74.7))) * 43758.5453);
  float nx00 = lerp(n000, n100, f.x), nx10 = lerp(n010, n110, f.x);
  float nx01 = lerp(n001, n101, f.x), nx11 = lerp(n011, n111, f.x);
  v += a * lerp(lerp(nx00, nx10, f.y), lerp(nx01, nx11, f.y), f.z);
  p *= 2.03; a *= 0.5;
}
return v / 0.9375;
"""


def build_pbr():
    m = fresh_material(MASTER + "/M_Varrum_PBR")
    m.set_editor_property("two_sided", False)
    for flag in ("used_with_skeletal_mesh", "used_with_instanced_static_meshes", "used_with_static_lighting"):
        try:
            m.set_editor_property(flag, True)
        except Exception as ex:
            report["errors"].append(f"{flag}: {ex}")
    m.set_editor_property("opacity_mask_clip_value", 0.4)

    # UVs
    tc = E(m, unreal.MaterialExpressionTextureCoordinate, -2200, -200)
    uvs = scalar(m, "UVScale", 1.0, -2200, -120, "UV")
    mul_uv = E(m, unreal.MaterialExpressionMultiply, -2000, -200)
    C(tc, "", mul_uv, "A"); C(uvs, "", mul_uv, "B")
    wp = E(m, unreal.MaterialExpressionWorldPosition, -2400, 0)
    vn = E(m, unreal.MaterialExpressionVertexNormalWS, -2400, 100)
    wts = scalar(m, "WorldTileSize", 200.0, -2400, 200, "UV")
    wuv = custom(m, -2150, 50, WORLD_UV, ["P", "N", "S"], F2)
    C(wp, "", wuv, "P"); C(vn, "", wuv, "N"); C(wts, "", wuv, "S")
    sw = E(m, unreal.MaterialExpressionStaticSwitchParameter, -1850, -100, parameter_name="WorldAligned", default_value=False, group="UV")
    C(wuv, "", sw, "True"); C(mul_uv, "", sw, "False")

    def tex(name, default, sampler, y):
        t = E(m, unreal.MaterialExpressionTextureSampleParameter2D, -1550, y, parameter_name=name,
              texture=unreal.load_asset(default), sampler_type=sampler, group="Maps")
        C(sw, "", t, "UVs")
        return t
    ST = unreal.MaterialSamplerType
    t_bc = tex("BaseColorMap", LT + "/Textures/Default/T_Default_White", ST.SAMPLERTYPE_COLOR, -600)
    t_n = tex("NormalMap", "/Engine/EngineMaterials/DefaultNormal", ST.SAMPLERTYPE_NORMAL, -300)
    t_arm = tex("ARMMap", LT + "/Textures/Default/T_Default_ARM", ST.SAMPLERTYPE_MASKS, 0)
    t_op = tex("OpacityMap", LT + "/Textures/Default/T_Default_MaskWhite", ST.SAMPLERTYPE_MASKS, 300)

    # Base colour: tint, brightness, desaturation
    tint = vector(m, "Tint", (1, 1, 1, 1), -1300, -700)
    bright = scalar(m, "Brightness", 1.0, -1300, -620)
    m1 = E(m, unreal.MaterialExpressionMultiply, -1150, -650); C(t_bc, "RGB", m1, "A"); C(tint, "", m1, "B")
    m2 = E(m, unreal.MaterialExpressionMultiply, -1050, -650); C(m1, "", m2, "A"); C(bright, "", m2, "B")
    lumw = E(m, unreal.MaterialExpressionConstant3Vector, -1050, -550, constant=unreal.LinearColor(0.3, 0.59, 0.11, 1))
    dot = E(m, unreal.MaterialExpressionDotProduct, -950, -560); C(m2, "", dot, "A"); C(lumw, "", dot, "B")
    desat = scalar(m, "Desaturation", 0.0, -950, -480)
    l_ds = E(m, unreal.MaterialExpressionLinearInterpolate, -850, -650); C(m2, "", l_ds, "A"); C(dot, "", l_ds, "B"); C(desat, "", l_ds, "Alpha")

    # Grime: world fbm, stronger near the ground
    gs = scalar(m, "GrimeScale", 0.01, -1300, 500, "Grime")
    fbm = custom(m, -1100, 450, FBM, ["P", "S"], F1); C(wp, "", fbm, "P"); C(gs, "", fbm, "S")
    gh = scalar(m, "GrimeHeight", 120.0, -1300, 600, "Grime")
    wz = E(m, unreal.MaterialExpressionComponentMask, -1300, 700, r=False, g=False, b=True, a=False); C(wp, "", wz, "")
    zdiv = E(m, unreal.MaterialExpressionDivide, -1150, 650); C(wz, "", zdiv, "A"); C(gh, "", zdiv, "B")
    om = E(m, unreal.MaterialExpressionOneMinus, -1050, 650); C(zdiv, "", om, "")
    hsat = E(m, unreal.MaterialExpressionSaturate, -950, 650); C(om, "", hsat, "")
    hl = E(m, unreal.MaterialExpressionLinearInterpolate, -850, 650, const_a=0.35, const_b=1.0); C(hsat, "", hl, "Alpha")
    gmul = E(m, unreal.MaterialExpressionMultiply, -750, 500); C(fbm, "", gmul, "A"); C(hl, "", gmul, "B")
    ga = scalar(m, "GrimeAmount", 0.4, -750, 600, "Grime")
    gmul2 = E(m, unreal.MaterialExpressionMultiply, -650, 500); C(gmul, "", gmul2, "A"); C(ga, "", gmul2, "B")
    gsat = E(m, unreal.MaterialExpressionSaturate, -550, 500); C(gmul2, "", gsat, "")
    gcol = vector(m, "GrimeColor", (0.30, 0.27, 0.22, 1), -750, -400, "Grime")
    gmc = E(m, unreal.MaterialExpressionMultiply, -650, -450); C(l_ds, "", gmc, "A"); C(gcol, "", gmc, "B")
    l_g = E(m, unreal.MaterialExpressionLinearInterpolate, -500, -600); C(l_ds, "", l_g, "A"); C(gmc, "", l_g, "B"); C(gsat, "", l_g, "Alpha")

    # Wetness: darker base, glossier, on upward faces
    wet = scalar(m, "Wetness", 0.0, -750, 800, "Wetness")
    nz = E(m, unreal.MaterialExpressionComponentMask, -750, 900, r=False, g=False, b=True, a=False); C(vn, "", nz, "")
    nzs = E(m, unreal.MaterialExpressionSaturate, -650, 900); C(nz, "", nzs, "")
    wm = E(m, unreal.MaterialExpressionMultiply, -550, 820); C(wet, "", wm, "A"); C(nzs, "", wm, "B")
    wdark = E(m, unreal.MaterialExpressionLinearInterpolate, -400, -500, const_b=0.55, const_a=1.0); C(wm, "", wdark, "Alpha")
    bc_out = E(m, unreal.MaterialExpressionMultiply, -300, -600); C(l_g, "", bc_out, "A"); C(wdark, "", bc_out, "B")
    P(bc_out, "", MP.MP_BASE_COLOR)

    # Roughness / metallic / AO from ARM
    rmul = scalar(m, "RoughnessScale", 1.0, -1100, 100)
    r1 = E(m, unreal.MaterialExpressionMultiply, -950, 50); C(t_arm, "G", r1, "A"); C(rmul, "", r1, "B")
    gr = E(m, unreal.MaterialExpressionMultiply, -800, 150, const_b=0.15); C(gsat, "", gr, "A")
    r2 = E(m, unreal.MaterialExpressionAdd, -700, 50); C(r1, "", r2, "A"); C(gr, "", r2, "B")
    r3 = E(m, unreal.MaterialExpressionLinearInterpolate, -550, 50, const_b=0.12); C(r2, "", r3, "A"); C(wm, "", r3, "Alpha")
    r4 = E(m, unreal.MaterialExpressionSaturate, -400, 50); C(r3, "", r4, "")
    P(r4, "", MP.MP_ROUGHNESS)
    mm = scalar(m, "MetallicScale", 1.0, -1100, 200)
    me = E(m, unreal.MaterialExpressionMultiply, -950, 200); C(t_arm, "B", me, "A"); C(mm, "", me, "B")
    P(me, "", MP.MP_METALLIC)
    P(t_arm, "R", MP.MP_AMBIENT_OCCLUSION)
    spec = scalar(m, "Specular", 0.5, -950, 280)
    P(spec, "", MP.MP_SPECULAR)

    # Normal strength
    ns = scalar(m, "NormalStrength", 1.0, -1300, -250)
    nrg = E(m, unreal.MaterialExpressionComponentMask, -1300, -330, r=True, g=True, b=False, a=False); C(t_n, "RGB", nrg, "")
    nb = E(m, unreal.MaterialExpressionComponentMask, -1300, -180, r=False, g=False, b=True, a=False); C(t_n, "RGB", nb, "")
    nmul = E(m, unreal.MaterialExpressionMultiply, -1150, -330); C(nrg, "", nmul, "A"); C(ns, "", nmul, "B")
    nap = E(m, unreal.MaterialExpressionAppendVector, -1000, -300); C(nmul, "", nap, "A"); C(nb, "", nap, "B")
    P(nap, "", MP.MP_NORMAL)

    # Emissive: colour * strength * patchy fbm (embers, glow)
    ec = vector(m, "EmissiveColor", (1.0, 0.35, 0.06, 1), -750, 1000, "Emissive")
    es = scalar(m, "EmissiveStrength", 0.0, -750, 1100, "Emissive")
    ens = scalar(m, "EmissiveNoiseScale", 0.08, -1100, 1100, "Emissive")
    efbm = custom(m, -950, 1150, FBM, ["P", "S"], F1); C(wp, "", efbm, "P"); C(ens, "", efbm, "S")
    epow = E(m, unreal.MaterialExpressionPower, -800, 1200, const_exponent=3.0); C(efbm, "", epow, "Base")
    epm = E(m, unreal.MaterialExpressionMultiply, -700, 1200, const_b=4.0); C(epow, "", epm, "A")
    emix = scalar(m, "EmissiveNoise", 0.0, -700, 1300, "Emissive")
    el = E(m, unreal.MaterialExpressionLinearInterpolate, -550, 1200, const_a=1.0); C(epm, "", el, "B"); C(emix, "", el, "Alpha")
    e1 = E(m, unreal.MaterialExpressionMultiply, -550, 1050); C(ec, "", e1, "A"); C(es, "", e1, "B")
    e2 = E(m, unreal.MaterialExpressionMultiply, -400, 1100); C(e1, "", e2, "A"); C(el, "", e2, "B")
    # Stylised extras (default off): fresnel rim light and a self-lift of the base colour that softens shadow terms
    fr = E(m, unreal.MaterialExpressionFresnel, -550, 1400, exponent=4.0, base_reflect_fraction=0.0)
    rc = vector(m, "RimColor", (1.0, 0.55, 0.25, 1), -550, 1500, "Stylised")
    rs = scalar(m, "RimStrength", 0.0, -550, 1580, "Stylised")
    r_a = E(m, unreal.MaterialExpressionMultiply, -400, 1450); C(fr, "", r_a, "A"); C(rc, "", r_a, "B")
    r_b = E(m, unreal.MaterialExpressionMultiply, -300, 1450); C(r_a, "", r_b, "A"); C(rs, "", r_b, "B")
    sl = scalar(m, "SelfLift", 0.0, -400, 1650, "Stylised")
    s_a = E(m, unreal.MaterialExpressionMultiply, -300, 1600); C(bc_out, "", s_a, "A"); C(sl, "", s_a, "B")
    em1 = E(m, unreal.MaterialExpressionAdd, -200, 1200); C(e2, "", em1, "A"); C(r_b, "", em1, "B")
    em2 = E(m, unreal.MaterialExpressionAdd, -100, 1300); C(em1, "", em2, "A"); C(s_a, "", em2, "B")
    P(em2, "", MP.MP_EMISSIVE_COLOR)

    oua = scalar(m, "OpacityUseAlpha", 0.0, -1300, 380, "Maps")
    ol = E(m, unreal.MaterialExpressionLinearInterpolate, -1150, 330); C(t_op, "R", ol, "A"); C(t_op, "A", ol, "B"); C(oua, "", ol, "Alpha")
    P(ol, "", MP.MP_OPACITY_MASK)
    mel.layout_material_expressions(m)
    mel.recompile_material(m)
    eal.save_loaded_asset(m)
    return m


def build_backdrop():
    m = fresh_material(MASTER + "/M_Varrum_Backdrop")
    m.set_editor_property("shading_model", unreal.MaterialShadingModel.MSM_UNLIT)
    m.set_editor_property("two_sided", True)
    cam = E(m, unreal.MaterialExpressionCameraVectorWS, -800, 0)
    neg0 = E(m, unreal.MaterialExpressionMultiply, -650, 0, const_b=-1.0); C(cam, "", neg0, "A")
    yaw = scalar(m, "SkyYaw", 0.0, -800, 150)
    neg = custom(m, -550, 0, "float a = radians(Y); float c = cos(a), s = sin(a); return float3(c * V.x + s * V.y, -s * V.x + c * V.y, V.z);", ["V", "Y"], F3)
    C(neg0, "", neg, "V"); C(yaw, "", neg, "Y")
    t = E(m, unreal.MaterialExpressionTextureSampleParameterCube, -450, 0, parameter_name="Sky",
          texture=unreal.load_asset(LT + "/Textures/HDRI/HDR_hilly_terrain_01"))
    C(neg, "", t, "UVs")
    tint = vector(m, "SkyTint", (1, 1, 1, 1), -450, 250)
    i = scalar(m, "SkyIntensity", 1.0, -450, 350)
    a = E(m, unreal.MaterialExpressionMultiply, -250, 0); C(t, "RGB", a, "A"); C(tint, "", a, "B")
    b = E(m, unreal.MaterialExpressionMultiply, -100, 0); C(a, "", b, "A"); C(i, "", b, "B")
    P(b, "", MP.MP_EMISSIVE_COLOR)
    mel.recompile_material(m)
    eal.save_loaded_asset(m)


OUTLINE = """
float2 UVb = GetDefaultSceneTextureUV(Parameters, 1);
float2 px = View.BufferSizeAndInvSize.zw * Width;
float dc = SceneTextureLookup(UVb, 1, false).r;
float3 nc = SceneTextureLookup(UVb, 8, false).rgb;
float ed = 0, en = 0;
float2 o[4] = { float2(px.x,0), float2(-px.x,0), float2(0,px.y), float2(0,-px.y) };
for (int k = 0; k < 4; k++) {
  float d = SceneTextureLookup(UVb + o[k], 1, false).r;
  float3 n = SceneTextureLookup(UVb + o[k], 8, false).rgb;
  ed += abs(d - dc) / max(dc, 1.0);
  en += 1.0 - saturate(dot(n * 2 - 1, nc * 2 - 1));
}
float fade = 1.0 - saturate((dc - FadeStart) / FadeLen);
float e = saturate(max(ed * DepthK, en * NormalK) - 0.15) * fade;
return lerp(Col, Col * InkColor, e * Weight);
"""


def build_outline():
    m = fresh_material(PP + "/M_PP_VarrumOutline")
    m.set_editor_property("material_domain", unreal.MaterialDomain.MD_POST_PROCESS)
    try:
        m.set_editor_property("blendable_location", unreal.BlendableLocation.BL_SCENE_COLOR_BEFORE_BLOOM)
    except Exception as ex:
        report["errors"].append(f"blendable_location: {ex}")
    uv = E(m, unreal.MaterialExpressionTextureCoordinate, -900, -100)
    st = E(m, unreal.MaterialExpressionSceneTexture, -900, 0, scene_texture_id=unreal.SceneTextureId.PPI_POST_PROCESS_INPUT0)
    sd = E(m, unreal.MaterialExpressionSceneTexture, -900, 150, scene_texture_id=unreal.SceneTextureId.PPI_SCENE_DEPTH)
    sn = E(m, unreal.MaterialExpressionSceneTexture, -900, 250, scene_texture_id=unreal.SceneTextureId.PPI_WORLD_NORMAL)
    cu = custom(m, -500, 0, OUTLINE, ["Col", "Width", "DepthK", "NormalK", "Weight", "InkColor", "FadeStart", "FadeLen", "D", "Nn"], F3)
    # ScreenPosition gives viewport UV that matches SceneTextureLookup
    C(st, "Color", cu, "Col")
    C(sd, "Color", cu, "D"); C(sn, "Color", cu, "Nn")
    for n, v, y in (("Width", 1.0, 350), ("DepthK", 8.0, 420), ("NormalK", 1.2, 490), ("Weight", 0.35, 560),
                    ("FadeStart", 1500.0, 630), ("FadeLen", 3000.0, 700)):
        C(scalar(m, "Outline" + n, v, -800, y), "", cu, n)
    C(vector(m, "OutlineInk", (0.16, 0.15, 0.14, 1), -800, 770), "", cu, "InkColor")
    P(cu, "", MP.MP_EMISSIVE_COLOR)
    mel.recompile_material(m)
    eal.save_loaded_asset(m)


def mi(name, params, parent=MASTER + "/M_Varrum_PBR", masked=False):
    path = f"{MIDIR}/{name}"
    if eal.does_asset_exist(path):
        inst = unreal.load_asset(path)
    else:
        inst = tools.create_asset(name, MIDIR, unreal.MaterialInstanceConstant, unreal.MaterialInstanceConstantFactoryNew())
    inst.set_editor_property("parent", unreal.load_asset(parent))
    mel.clear_all_material_instance_parameters(inst)
    for k, v in params.items():
        if isinstance(v, bool):
            mel.set_material_instance_static_switch_parameter_value(inst, k, v)
        elif isinstance(v, (int, float)):
            mel.set_material_instance_scalar_parameter_value(inst, k, float(v))
        elif isinstance(v, tuple):
            mel.set_material_instance_vector_parameter_value(inst, k, unreal.LinearColor(*v))
        elif isinstance(v, str):
            t = unreal.load_asset(v)
            if t is None:
                report["errors"].append(f"{name}: missing texture {v}")
            else:
                mel.set_material_instance_texture_parameter_value(inst, k, t)
    if masked:
        ov = inst.get_editor_property("base_property_overrides")
        ov.set_editor_property("override_blend_mode", True)
        ov.set_editor_property("blend_mode", unreal.BlendMode.BLEND_MASKED)
        ov.set_editor_property("override_two_sided", True)
        ov.set_editor_property("two_sided", True)
        inst.set_editor_property("base_property_overrides", ov)
    mel.update_material_instance(inst)
    eal.save_loaded_asset(inst)
    report["instances"].append(path)
    return inst


def maps(folder, base, alpha=None):
    d = {"BaseColorMap": f"{folder}/T_{base}_diff", "NormalMap": f"{folder}/T_{base}_nor_dx", "ARMMap": f"{folder}/T_{base}_arm"}
    if alpha:
        d["OpacityMap"] = f"{folder}/{alpha}"
    return d


def surface(aid, tile, **extra):
    p = maps(f"{LT}/Textures/{aid}", aid)
    p.update({"WorldAligned": True, "WorldTileSize": tile})
    p.update(extra)
    return p


build_pbr()
build_backdrop()
build_outline()

# Surfaces (world-aligned, tinted toward the v3 Brannoc palette)
mi("MI_LT_Cobble", surface("cobblestone_floor_04", 220, Tint=(0.92, 0.94, 0.9, 1), GrimeAmount=0.35, GrimeHeight=40, Wetness=0.0))
mi("MI_LT_Earth", surface("stony_dirt_path", 300, Tint=(0.95, 0.9, 0.82, 1), GrimeAmount=0.2))
mi("MI_LT_Fieldstone", surface("rustic_stone_wall_02", 260, Tint=(0.78, 0.84, 0.76, 1), Desaturation=0.35, GrimeAmount=0.55, GrimeHeight=90))
mi("MI_LT_FieldstoneMossy", surface("mossy_stone_wall", 220, Tint=(0.85, 0.9, 0.82, 1), Desaturation=0.2, GrimeAmount=0.45))
mi("MI_LT_Plaster", surface("worn_mossy_plasterwall", 300, Tint=(0.88, 0.85, 0.76, 1), GrimeAmount=0.5, GrimeHeight=160))
mi("MI_LT_Thatch", surface("thatch_roof_angled", 260, Tint=(0.95, 0.88, 0.7, 1), Brightness=1.15, GrimeAmount=0.25, GrimeHeight=0))
mi("MI_LT_RoofTile", surface("clay_roof_tiles_02", 200, Tint=(0.82, 0.72, 0.64, 1), Desaturation=0.35, GrimeAmount=0.4, GrimeHeight=0))
mi("MI_LT_Timber", surface("weathered_planks", 160, Tint=(0.62, 0.52, 0.42, 1), Desaturation=0.15, GrimeAmount=0.3))
mi("MI_LT_TimberMesh", dict(maps(f"{LT}/Textures/weathered_planks", "weathered_planks"), UVScale=1.0, Tint=(0.62, 0.52, 0.42, 1)))
mi("MI_LT_Hessian", dict(maps(f"{LT}/Textures/hessian_230", "hessian_230"), UVScale=3.0, Tint=(0.85, 0.75, 0.6, 1), GrimeAmount=0.3))
mi("MI_LT_Iron", dict(maps(f"{LT}/Textures/rusty_metal_02", "rusty_metal_02"), UVScale=1.5, Tint=(0.55, 0.55, 0.58, 1), Desaturation=0.6, MetallicScale=1.0, RoughnessScale=0.85))
mi("MI_LT_Embers", {"Tint": (0.05, 0.04, 0.035, 1), "RoughnessScale": 1.0, "MetallicScale": 0.0, "EmissiveColor": (1.0, 0.32, 0.05, 1),
                     "EmissiveStrength": 40.0, "EmissiveNoise": 1.0, "EmissiveNoiseScale": 0.12})
mi("MI_LT_WindowDark", {"Tint": (0.02, 0.018, 0.016, 1), "MetallicScale": 0.0, "RoughnessScale": 0.6})
mi("MI_LT_WindowWarm", {"Tint": (0.03, 0.02, 0.01, 1), "MetallicScale": 0.0, "EmissiveColor": (1.0, 0.45, 0.12, 1), "EmissiveStrength": 0.12})

mi("MI_LT_Backdrop", {"SkyYaw": 174.0, "SkyIntensity": 1.0}, parent="/Game/Varrum/Materials/Master/M_Varrum_Backdrop")
mi("MI_LT_Hill", surface("stony_dirt_path", 4000, Tint=(0.42, 0.48, 0.30, 1), Desaturation=0.2, GrimeAmount=0.0, RoughnessScale=1.2))
mi("MI_LT_BackdropDusk", {"SkyYaw": -22.6, "SkyIntensity": 1.0, "Sky": f"{LT}/Textures/HDRI/HDR_belfast_sunset_puresky"}, parent="/Game/Varrum/Materials/Master/M_Varrum_Backdrop")
mi("MI_LT_WindowWarmDusk", {"Tint": (0.03, 0.02, 0.01, 1), "MetallicScale": 0.0, "EmissiveColor": (1.0, 0.5, 0.16, 1), "EmissiveStrength": 1.2})

# Props: one instance per Poly Haven texture set
FOLIAGE = {"fern_02", "grass_medium_01", "nettle_plant", "shrub_01", "shrub_02"}
for aid, sets in {
    "boulder_01": [""], "dead_tree_trunk": [""], "fern_02": [""], "grass_medium_01": [""], "island_tree_02": ["", "branches", "leaves"],
    "jug_01": [""], "mountainside": [""], "nettle_plant": [""], "rock_moss_set_01": [""], "shrub_01": [""], "shrub_02": [""],
    "spinning_wheel_01": [""], "stone_fire_pit": [""], "wicker_basket_01": [""], "wine_barrel_01": [""], "wooden_axe": [""],
    "wooden_barrels_01": ["barrel01", "barrel02", "pieces"], "wooden_bucket_01": [""], "wooden_crate_01": [""],
    "wooden_crate_02": [""], "wooden_lantern_01": ["", "glass"], "wooden_stool_01": [""],
}.items():
    for s in sets:
        base = aid + ("_" + s if s else "")
        folder = f"{LT}/Meshes/{aid}"
        alpha = None
        if aid in FOLIAGE:
            alpha = f"T_{aid}_alpha"
        if s == "leaves":
            alpha = f"T_{base}_alpha"
        extra = {"GrimeAmount": 0.15}
        if aid in FOLIAGE or s == "leaves":
            extra = {"GrimeAmount": 0.0, "Tint": (0.85, 0.9, 0.75, 1), "Desaturation": 0.15}
        if aid == "mountainside":
            extra = {"GrimeAmount": 0.0, "Tint": (0.8, 0.86, 0.78, 1), "Desaturation": 0.3}
        mi("MI_" + base, dict(maps(folder, base, alpha), **extra), masked=bool(alpha))

with open(LOG, "w") as fh:
    json.dump(report, fh, indent=1)
unreal.log("LOOKTEST_MATERIALS_DONE")




