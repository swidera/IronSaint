"""Kest forge scene: kit textures -> Texture2D, MI_KF_* material instances of M_Varrum_PBR, then the custom pieces
(Art/Env/KestForge/*.glb from Tools/Blender/kf_build.py) as static meshes with our materials assigned by slot name.
Lightmaps use the meshes' own UV1 (no generated lightmap UVs). Idempotent. Log: Saved/Logs/kf_import_pieces.txt"""
import glob
import os
import traceback
import unreal

ROOT = "C:/Users/alext/IronSaint"
LOG = ROOT + "/Saved/Logs/kf_import_pieces.txt"
open(LOG, "w").close()


def log(m):
    with open(LOG, "a") as f:
        f.write(str(m) + "\n")


KF = "/Game/Varrum/Env/KestForge"
TEX = KF + "/Textures"
MIDIR = KF + "/Materials"
MESH = KF + "/Meshes"
MASTER = "/Game/Varrum/Materials/Master/M_Varrum_PBR"
VT = ROOT + "/ThirdParty/Quaternius_MedievalVillageMegaKit/Medieval Village MegaKit[Standard]/glTF/"
NT = ROOT + "/ThirdParty/Quaternius_StylizedNatureMegaKit/Textures/"
eal = unreal.EditorAssetLibrary
at = unreal.AssetToolsHelpers.get_asset_tools()
mel = unreal.MaterialEditingLibrary
TC = unreal.TextureCompressionSettings

# file, kind: c = colour, n = OpenGL normal (flip green), m = linear mask
TEXTURES = {
    "T_UnevenBrick_BaseColor": (VT, "c"), "T_UnevenBrick_Normal": (VT, "n"), "T_UnevenBrick_Roughness": (VT, "m"),
    "T_WoodTrim_BaseColor": (VT, "c"), "T_WoodTrim_Normal": (VT, "n"), "T_WoodTrim_Roughness": (VT, "m"),
    "T_Plaster_BaseColor": (VT, "c"), "T_Plaster_Normal": (VT, "n"), "T_Plaster_ORM": (VT, "m"),
    "T_RoundTiles_BaseColor": (VT, "c"), "T_RoundTiles_Normal": (VT, "n"), "T_RoundTiles_Roughness": (VT, "m"),
    "T_RockTrim_BaseColor": (VT, "c"), "T_RockTrim_Normal": (VT, "n"), "T_RockTrim_ORM": (VT, "m"),
    "T_Brick_BaseColor": (VT, "c"), "T_Brick_Normal": (VT, "n"),
    "T_MetalOrnaments_BaseColor": (VT, "c"), "T_MetalOrnaments_Roughness": (VT, "m"),
    "Rocks_Diffuse": (NT, "c"), "PathRocks_Diffuse": (NT, "c"),
}


def import_tex(name, folder, kind):
    path = f"{TEX}/{name}"
    if eal.does_asset_exist(path):
        return unreal.load_asset(path)
    t = unreal.AssetImportTask()
    t.filename = folder + name + ".png"
    t.destination_path = TEX
    t.destination_name = name
    t.automated = True
    t.replace_existing = True
    t.save = False
    at.import_asset_tasks([t])
    tex = unreal.load_asset(path)
    if not tex:
        log(f"TEX FAILED {name}"); return None
    if kind == "n":
        tex.set_editor_property("flip_green_channel", True)
        tex.set_editor_property("compression_settings", TC.TC_NORMALMAP)
        tex.set_editor_property("srgb", False)
    elif kind == "m":
        tex.set_editor_property("compression_settings", TC.TC_MASKS)
        tex.set_editor_property("srgb", False)
    tex.set_editor_property("max_texture_size", 2048)
    eal.save_loaded_asset(tex)
    return tex


def mi(name, params, masked=False):
    path = f"{MIDIR}/{name}"
    inst = unreal.load_asset(path) if eal.does_asset_exist(path) else \
        at.create_asset(name, MIDIR, unreal.MaterialInstanceConstant, unreal.MaterialInstanceConstantFactoryNew())
    inst.set_editor_property("parent", unreal.load_asset(MASTER))
    mel.clear_all_material_instance_parameters(inst)
    for k, v in params.items():
        if isinstance(v, bool):
            mel.set_material_instance_static_switch_parameter_value(inst, k, v)
        elif isinstance(v, (int, float)):
            mel.set_material_instance_scalar_parameter_value(inst, k, float(v))
        elif isinstance(v, tuple):
            mel.set_material_instance_vector_parameter_value(inst, k, unreal.LinearColor(*v))
        elif isinstance(v, str):
            t = unreal.load_asset(f"{TEX}/{v}")
            if t is None:
                log(f"{name}: missing texture {v}")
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
    return inst


R0 = 0.706        # roughness in the master's default ARM texture: RoughnessScale = wanted / R0


def rough(r):
    return r / R0


def build_materials():
    for n, (folder, kind) in TEXTURES.items():
        import_tex(n, folder, kind)
    W = {"WorldAligned": True}
    out = {
        # our pieces (world-aligned where the mesh UVs are only for lightmaps)
        "KF_Stone": mi("MI_KF_Stone", dict(W, WorldTileSize=220, BaseColorMap="T_UnevenBrick_BaseColor", NormalMap="T_UnevenBrick_Normal",
                                            Tint=(0.95, 0.93, 0.9, 1), RoughnessScale=rough(0.85), GrimeAmount=0.45, GrimeHeight=70, GrimeScale=0.012)),
        "KF_Wood": mi("MI_KF_Wood", dict(BaseColorMap="T_WoodTrim_BaseColor", NormalMap="T_WoodTrim_Normal", Tint=(0.92, 0.86, 0.8, 1),
                                         RoughnessScale=rough(0.75), GrimeAmount=0.25, GrimeHeight=60)),
        "KF_LogEnd": mi("MI_KF_LogEnd", dict(BaseColorMap="T_WoodTrim_BaseColor", NormalMap="T_WoodTrim_Normal", RoughnessScale=rough(0.8))),
        "KF_Sod": mi("MI_KF_Sod", dict(W, WorldTileSize=180, BaseColorMap="T_Plaster_BaseColor", NormalMap="T_Plaster_Normal",
                                       Tint=(0.36, 0.5, 0.17, 1), RoughnessScale=rough(0.95), NormalStrength=0.6, GrimeAmount=0.3, GrimeHeight=0,
                                       GrimeColor=(0.55, 0.42, 0.25, 1))),
        "KF_SodEdge": mi("MI_KF_SodEdge", dict(W, WorldTileSize=120, BaseColorMap="T_Plaster_BaseColor", Tint=(0.33, 0.24, 0.16, 1), RoughnessScale=rough(1.0))),
        "KF_Leather": mi("MI_KF_Leather", dict(W, WorldTileSize=60, BaseColorMap="T_Plaster_BaseColor", NormalMap="T_Plaster_Normal",
                                               Tint=(0.36, 0.2, 0.11, 1), RoughnessScale=rough(0.55))),
        "KF_Iron": mi("MI_KF_Iron", dict(W, WorldTileSize=80, BaseColorMap="T_Plaster_BaseColor", Tint=(0.13, 0.13, 0.14, 1),
                                         RoughnessScale=rough(0.45), Specular=0.8)),
        "KF_Water": mi("MI_KF_Water", dict(Tint=(0.015, 0.02, 0.025, 1), RoughnessScale=rough(0.04), Specular=0.6)),
        "KF_Coals": mi("MI_KF_Coals", {"Tint": (0.04, 0.03, 0.03, 1), "RoughnessScale": rough(0.95), "EmissiveColor": (1.0, 0.3, 0.05, 1),
                                       "EmissiveStrength": 10.0, "EmissiveNoise": 1.0, "EmissiveNoiseScale": 0.09}),
        "KF_HotIron": mi("MI_KF_HotIron", {"Tint": (0.2, 0.06, 0.02, 1), "RoughnessScale": rough(0.5), "EmissiveColor": (1.0, 0.42, 0.1, 1),
                                           "EmissiveStrength": 45.0}),
        "KF_RockStone": mi("MI_KF_RockStone", dict(W, WorldTileSize=130, BaseColorMap="Rocks_Diffuse", Tint=(0.9, 0.92, 0.9, 1),
                                                   RoughnessScale=rough(0.8), GrimeAmount=0.5, GrimeHeight=50, GrimeColor=(0.25, 0.3, 0.15, 1))),
        "KF_Limestone": mi("MI_KF_Limestone", dict(W, WorldTileSize=150, BaseColorMap="T_Plaster_BaseColor", NormalMap="T_Plaster_Normal",
                                                   Tint=(1.0, 0.97, 0.9, 1), RoughnessScale=rough(0.8), GrimeAmount=0.5, GrimeHeight=60)),
        "KF_Groove": mi("MI_KF_Groove", dict(Tint=(0.07, 0.065, 0.06, 1), RoughnessScale=rough(1.0))),
        "KF_Yard": mi("MI_KF_Yard", dict(W, WorldTileSize=320, BaseColorMap="PathRocks_Diffuse", Tint=(0.62, 0.52, 0.42, 1), Desaturation=0.2,
                                         RoughnessScale=rough(0.85), GrimeAmount=0.5, GrimeHeight=0, GrimeScale=0.004, GrimeColor=(0.35, 0.28, 0.2, 1),
                                         Wetness=0.35)),
        "KF_Grass": mi("MI_KF_Grass", dict(W, WorldTileSize=450, BaseColorMap="T_Plaster_BaseColor", NormalMap="T_Plaster_Normal",
                                           Tint=(0.33, 0.46, 0.17, 1), NormalStrength=0.4, RoughnessScale=rough(0.95), GrimeAmount=0.35, GrimeHeight=0,
                                           GrimeScale=0.003, GrimeColor=(0.6, 0.55, 0.3, 1))),
        "KF_Hill": mi("MI_KF_Hill", dict(W, WorldTileSize=6000, BaseColorMap="T_Plaster_BaseColor", Tint=(0.3, 0.42, 0.2, 1), NormalStrength=0.0,
                                         RoughnessScale=rough(1.0), GrimeAmount=0.4, GrimeHeight=0, GrimeScale=0.0006, GrimeColor=(0.55, 0.5, 0.35, 1))),
        # the kit's own materials on the house (mesh UVs)
        "MI_UnevenBrick": mi("MI_KF_K_UnevenBrick", dict(BaseColorMap="T_UnevenBrick_BaseColor", NormalMap="T_UnevenBrick_Normal",
                                                         RoughnessScale=rough(0.85), GrimeAmount=0.45, GrimeHeight=90)),
        "MI_WoodTrim": mi("MI_KF_K_WoodTrim", dict(BaseColorMap="T_WoodTrim_BaseColor", NormalMap="T_WoodTrim_Normal", RoughnessScale=rough(0.75))),
        "MI_WoodTrim_Wear": mi("MI_KF_K_WoodTrimWear", dict(BaseColorMap="T_WoodTrim_BaseColor", NormalMap="T_WoodTrim_Normal",
                                                            Tint=(0.85, 0.82, 0.78, 1), RoughnessScale=rough(0.8))),
        "MI_Plaster": mi("MI_KF_K_Plaster", dict(BaseColorMap="T_Plaster_BaseColor", NormalMap="T_Plaster_Normal", ARMMap="T_Plaster_ORM",
                                                 MetallicScale=0.0, GrimeAmount=0.35, GrimeHeight=200)),
        "MI_RoundTiles": mi("MI_KF_K_RoundTiles", dict(BaseColorMap="T_RoundTiles_BaseColor", NormalMap="T_RoundTiles_Normal",
                                                       Tint=(0.92, 0.85, 0.8, 1), Desaturation=0.12, RoughnessScale=rough(0.7))),
        "MI_RockTrim": mi("MI_KF_K_RockTrim", dict(BaseColorMap="T_RockTrim_BaseColor", NormalMap="T_RockTrim_Normal", ARMMap="T_RockTrim_ORM",
                                                   MetallicScale=0.0)),
        "MI_Brick": mi("MI_KF_K_Brick", dict(BaseColorMap="T_Brick_BaseColor", NormalMap="T_Brick_Normal", RoughnessScale=rough(0.85))),
        "MI_MetalOrnaments": mi("MI_KF_K_MetalOrnaments", dict(BaseColorMap="T_MetalOrnaments_BaseColor", RoughnessScale=rough(0.45), Specular=0.7)),
        "MI_WindowGlass": mi("MI_KF_K_WindowGlass", dict(Tint=(0.06, 0.07, 0.08, 1), RoughnessScale=rough(0.08), Specular=0.7,
                                                         EmissiveColor=(1.0, 0.55, 0.2, 1), EmissiveStrength=0.25)),
    }
    return out


# lightmap resolution per piece (texels across UV1)
LM = {"SM_KF_Yard": 1024, "SM_KF_Terrain": 512, "SM_KF_Hills": 64, "SM_KF_House": 512, "SM_KF_Smithy": 256, "SM_KF_SodRoof": 256,
      "SM_KF_Hearth": 256, "SM_KF_DryWall_A": 128, "SM_KF_DryWall_B": 128, "SM_KF_Milestone": 128, "SM_KF_MemorialStone": 128}


def make_pipeline():
    base = unreal.load_object(None, "/Interchange/Pipelines/DefaultGLTFAssetsPipeline.DefaultGLTFAssetsPipeline") or \
        unreal.load_object(None, "/Interchange/Pipelines/DefaultAssetsPipeline.DefaultAssetsPipeline")
    path = KF + "/_Pipeline/PL_KF_Pieces"
    if eal.does_asset_exist(path):
        eal.delete_asset(path)
    pl = at.duplicate_asset("PL_KF_Pieces", KF + "/_Pipeline", base)
    try:
        common = pl.get_editor_property("common_meshes_properties")
        common.set_editor_property("force_all_mesh_as_type", unreal.InterchangeForceMeshType.IFMT_STATIC_MESH)
    except Exception as ex:
        log(f"common: {ex}")
    sm = pl.get_editor_property("mesh_pipeline")
    for k, v in (("build_nanite", False), ("generate_lightmap_u_vs", False), ("collision", False)):
        try:
            sm.set_editor_property(k, v)
        except Exception as ex:
            log(f"mesh {k}: {ex}")
    try:
        mp = pl.get_editor_property("material_pipeline")
        for k, v in (("material_import", unreal.MaterialImportOption.DO_NOT_IMPORT if hasattr(unreal, "MaterialImportOption") else None),
                     ("import_materials", False)):
            if v is None:
                continue
            try:
                mp.set_editor_property(k, v)
                log(f"material pipeline {k} set")
            except Exception as ex:
                log(f"material {k}: {ex}")
        tp = pl.get_editor_property("material_pipeline").get_editor_property("texture_pipeline")
        tp.set_editor_property("import_textures", False)
    except Exception as ex:
        log(f"material pipeline: {ex}")
    eal.save_loaded_asset(pl)
    return path + ".PL_KF_Pieces"


def find_mesh(folder, name):
    for a in eal.list_assets(folder, recursive=True, include_folder=False):
        p = a.split(".")[0]
        if p.split("/")[-1] == name and str(eal.find_asset_data(a).asset_class_path.asset_name) == "StaticMesh":
            return p
    return None


try:
    mats = build_materials()
    log(f"materials: {len(mats)}")
    pl = make_pipeline()
    mgr = unreal.InterchangeManager.get_interchange_manager_scripted()
    sms = unreal.get_editor_subsystem(unreal.StaticMeshEditorSubsystem) or getattr(unreal, "EditorStaticMeshLibrary", None)
    log(f"static mesh lib: {sms}")
    only = os.environ.get("KF_ONLY", "")
    for f in sorted(glob.glob(ROOT + "/Art/Env/KestForge/*.glb")):
        name = os.path.splitext(os.path.basename(f))[0]
        if only and name not in only.split(","):
            continue
        folder = f"{MESH}/{name}"
        if eal.does_directory_exist(folder):
            eal.delete_directory(folder)
        params = unreal.ImportAssetParameters()
        params.is_automated = True
        params.override_pipelines = [unreal.SoftObjectPath(pl)]
        mgr.import_asset(folder, unreal.InterchangeManager.create_source_data(f), params)
        p = find_mesh(folder, name)
        if not p:
            log(f"NO MESH {name}: {eal.list_assets(folder, recursive=True)}"); continue
        m = unreal.load_asset(p)
        if sms:
            bs = sms.get_lod_build_settings(m, 0)
            bs.set_editor_property("generate_lightmap_u_vs", False)
            sms.set_lod_build_settings(m, 0, bs)
        m.set_editor_property("light_map_coordinate_index", 1)
        m.set_editor_property("light_map_resolution", LM.get(name, 64))
        slots = m.get_editor_property("static_materials")
        names = []
        for i, s in enumerate(slots):
            sn = str(s.get_editor_property("material_slot_name"))
            base = sn.split(".")[0]
            names.append(sn)
            mat_ = mats.get(base) or mats.get(base.rstrip("0123456789").rstrip("_"))
            if mat_:
                m.set_material(i, mat_)
            else:
                log(f"  {name}: no material for slot {sn}")
        # remove any material assets the importer made
        for a in eal.list_assets(folder, recursive=True, include_folder=False):
            c = str(eal.find_asset_data(a).asset_class_path.asset_name)
            if c in ("MaterialInstanceConstant", "Material", "Texture2D"):
                eal.delete_asset(a.split(".")[0])
        eal.save_loaded_asset(m)
        bb = m.get_bounding_box()
        log(f"{name}: {p} slots={names} bounds=({bb.min.x:.0f},{bb.min.y:.0f},{bb.min.z:.0f})-({bb.max.x:.0f},{bb.max.y:.0f},{bb.max.z:.0f}) "
            f"uv_channels={sms.get_num_uv_channels(m, 0) if sms else '?'}")
    eal.save_directory(KF, only_if_is_dirty=True, recursive=True)
    log("DONE")
except Exception:
    log("FAILED " + traceback.format_exc())
