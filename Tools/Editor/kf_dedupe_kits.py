"""Interchange imported each kit glTF with its own copy of the shared textures and materials
(/Game/Varrum/Env/Kits/<Kit>/<Mesh>/Textures|Materials/...). Keep one of each per kit in <Kit>/Textures and <Kit>/Materials,
point every mesh at it (consolidate) and delete the copies. Idempotent. Log: Saved/Logs/kf_dedupe_kits.txt"""
import traceback
import unreal

LOG = "C:/Users/alext/IronSaint/Saved/Logs/kf_dedupe_kits.txt"
open(LOG, "w").close()


def log(m):
    with open(LOG, "a") as f:
        f.write(str(m) + "\n")


eal = unreal.EditorAssetLibrary
ROOT = "/Game/Varrum/Env/Kits"
try:
    total = 0
    for kit in ("Props", "Village", "Nature"):
        base = f"{ROOT}/{kit}"
        groups = {}
        for a in eal.list_assets(base, recursive=True, include_folder=False):
            p = a.split(".")[0]
            cls = str(eal.find_asset_data(a).asset_class_path.asset_name)
            if cls not in ("Texture2D", "MaterialInstanceConstant"):
                continue
            kind = "Textures" if cls == "Texture2D" else "Materials"
            groups.setdefault((kind, p.split("/")[-1]), []).append(p)
        # textures first so the kept materials point at kept textures
        for (kind, name) in sorted(groups, key=lambda k: 0 if k[0] == "Textures" else 1):
            paths = sorted(groups[(kind, name)])
            keep = f"{base}/{kind}/{name}"
            if keep not in paths:
                if not eal.rename_asset(paths[0], keep):
                    log(f"rename failed {paths[0]} -> {keep}"); continue
                paths[0] = keep
            dups = [p for p in paths if p != keep]
            if dups:
                ok = eal.consolidate_assets(unreal.load_asset(keep), [unreal.load_asset(p) for p in dups])
                total += len(dups)
                if not ok:
                    log(f"consolidate failed for {keep}")
        eal.save_directory(base, only_if_is_dirty=True, recursive=True)
    # clean up redirectors and empty folders
    try:
        at = unreal.AssetToolsHelpers.get_asset_tools()
        reds = [unreal.load_asset(a.split(".")[0]) for a in eal.list_assets(ROOT, recursive=True, include_folder=False)
                if str(eal.find_asset_data(a).asset_class_path.asset_name) == "ObjectRedirector"]
        reds = [r for r in reds if r]
        if reds:
            at.fix_up_referencers(reds)
        log(f"redirectors fixed: {len(reds)}")
    except Exception as ex:
        log(f"redirectors: {ex}")
    for a in eal.list_assets(ROOT, recursive=True, include_folder=True):
        if a.endswith("/") and not eal.list_assets(a, recursive=True, include_folder=False):
            eal.delete_directory(a)
    classes = {}
    for a in eal.list_assets(ROOT, recursive=True, include_folder=False):
        c = str(eal.find_asset_data(a).asset_class_path.asset_name)
        classes[c] = classes.get(c, 0) + 1
    log(f"removed {total} duplicates; now {classes}")
    log("DONE")
except Exception:
    log("FAILED " + traceback.format_exc())
