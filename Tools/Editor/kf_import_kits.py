"""Kest forge scene: import the picked free-kit meshes (Quaternius CC0 glTF) into /Game/Varrum/Env/Kits/<Kit>.
Static meshes only, no Nanite, lightmap UVs generated. Idempotent (skips meshes that already exist unless KF_REIMPORT=1).
Logs each mesh's bounds in Unreal units so the Blender layout can be mapped. Log: Saved/Logs/kf_import_kits.txt"""
import os
import json
import traceback
import unreal

ROOT = "C:/Users/alext/IronSaint"
LOG = ROOT + "/Saved/Logs/kf_import_kits.txt"
BOUNDS = ROOT + "/Saved/Logs/kf_kit_bounds.json"
open(LOG, "w").close()


def log(m):
    with open(LOG, "a") as f:
        f.write(str(m) + "\n")


TP = ROOT + "/ThirdParty"
KITS = {
    "Props": (TP + "/Quaternius_FantasyPropsMegaKit/Exports/glTF", [
        "Anvil", "Anvil_Log", "Workbench", "Barrel", "Barrel_Holder", "Bucket_Wooden_1", "Bucket_Metal", "WeaponStand",
        "Whetstone", "Dummy", "Chain_Coil", "Peg_Rack", "Shield_Wooden", "Crate_Wooden", "Lantern_Wall", "Torch_Metal",
        "Stool", "Bench", "Sword_Bronze", "Axe_Bronze", "Pickaxe_Bronze", "Rope_1", "Bag", "Pouch_Large", "FarmCrate_Empty",
        "FarmCrate_Apple", "Pot_1", "Mug"]),
    "Village": (TP + "/Quaternius_MedievalVillageMegaKit/Medieval Village MegaKit[Standard]/glTF", [
        "Prop_Wagon", "Prop_WoodenFence_Single", "Prop_WoodenFence_Extension1", "Prop_Crate", "Prop_Brick1", "Prop_Brick2",
        "Prop_Vine1", "Prop_Vine2", "Prop_Vine4"]),
    "Nature": (TP + "/Quaternius_StylizedNatureMegaKit/glTF", [
        "Pine_1", "Pine_2", "Pine_3", "Pine_4", "Pine_5", "CommonTree_1", "CommonTree_2", "CommonTree_3", "TwistedTree_1",
        "DeadTree_1", "Grass_Common_Short", "Grass_Common_Tall", "Grass_Wispy_Short", "Grass_Wispy_Tall", "Bush_Common",
        "Bush_Common_Flowers", "Fern_1", "Plant_1", "Plant_7", "Flower_3_Group", "Flower_4_Group", "Rock_Medium_1",
        "Rock_Medium_2", "Rock_Medium_3", "Pebble_Round_1", "Pebble_Round_2", "Pebble_Round_3", "Pebble_Square_1",
        "Pebble_Square_2", "Pebble_Square_3", "RockPath_Round_Wide", "RockPath_Round_Small_1", "RockPath_Round_Small_2",
        "RockPath_Round_Small_3", "Clover_1", "Mushroom_Common"]),
}
DST = "/Game/Varrum/Env/Kits"
eal = unreal.EditorAssetLibrary
at = unreal.AssetToolsHelpers.get_asset_tools()
REIMPORT = os.environ.get("KF_REIMPORT") == "1"


def make_pipeline():
    base = None
    for p in ("/Interchange/Pipelines/DefaultGLTFAssetsPipeline.DefaultGLTFAssetsPipeline",
              "/Interchange/Pipelines/DefaultAssetsPipeline.DefaultAssetsPipeline"):
        base = unreal.load_object(None, p)
        if base:
            break
    path = DST + "/_Pipeline/PL_KF_Static"
    if eal.does_asset_exist(path):
        eal.delete_asset(path)
    pl = at.duplicate_asset("PL_KF_Static", DST + "/_Pipeline", base)
    try:
        common = pl.get_editor_property("common_meshes_properties")
        for k, v in (("force_all_mesh_as_type", unreal.InterchangeForceMeshType.IFMT_STATIC_MESH),
                     ("bake_meshes", True), ("import_lods", False)):
            try:
                common.set_editor_property(k, v)
            except Exception as ex:
                log(f"common {k}: {ex}")
    except Exception as ex:
        log(f"common props: {ex}")
    try:
        sm = pl.get_editor_property("mesh_pipeline")
        for k, v in (("build_nanite", False), ("generate_lightmap_u_vs", True), ("combine_static_meshes", True),
                     ("collision", False), ("import_collision", False)):
            try:
                sm.set_editor_property(k, v)
            except Exception as ex:
                log(f"mesh {k}: {ex}")
    except Exception as ex:
        log(f"mesh_pipeline: {ex}")
    try:
        a = pl.get_editor_property("animation_pipeline")
        a.set_editor_property("import_animations", False)
    except Exception as ex:
        log(f"anim: {ex}")
    eal.save_loaded_asset(pl)
    return path + ".PL_KF_Static"


def find_mesh(folder, name):
    for a in eal.list_assets(folder, recursive=True, include_folder=False):
        p = a.split(".")[0]
        if p.split("/")[-1] in (name, "SM_" + name) and str(eal.find_asset_data(a).asset_class_path.asset_name) == "StaticMesh":
            return p
    return None


try:
    pl = make_pipeline()
    mgr = unreal.InterchangeManager.get_interchange_manager_scripted()
    bounds = {}
    for kit, (src, names) in KITS.items():
        folder = f"{DST}/{kit}"
        for n in names:
            have = find_mesh(folder, n)
            if have and not REIMPORT:
                log(f"skip {n} (have {have})")
            else:
                f = f"{src}/{n}.gltf"
                if not os.path.exists(f):
                    log(f"MISSING source {f}"); continue
                params = unreal.ImportAssetParameters()
                params.is_automated = True
                params.override_pipelines = [unreal.SoftObjectPath(pl)]
                ok = mgr.import_asset(folder, unreal.InterchangeManager.create_source_data(f), params)
                log(f"import {kit}/{n} -> {ok}")
            p = find_mesh(folder, n)
            if not p:
                log(f"NO MESH after import: {n}"); continue
            m = unreal.load_asset(p)
            try:
                m.set_editor_property("light_map_resolution", 64)
            except Exception:
                pass
            bb = m.get_bounding_box()
            bounds[n] = {"path": p, "min": [bb.min.x, bb.min.y, bb.min.z], "max": [bb.max.x, bb.max.y, bb.max.z]}
        eal.save_directory(folder, only_if_is_dirty=True, recursive=True)
    with open(BOUNDS, "w") as f:
        json.dump(bounds, f, indent=1)
    classes = {}
    for a in eal.list_assets(DST, recursive=True, include_folder=False):
        c = str(eal.find_asset_data(a).asset_class_path.asset_name)
        classes[c] = classes.get(c, 0) + 1
    log(f"asset classes: {classes}")
    log("DONE")
except Exception:
    log("FAILED " + traceback.format_exc())
