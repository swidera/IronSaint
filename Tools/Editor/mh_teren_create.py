"""Varrum: create/update the MetaHuman Creator asset MHC_Teren (idempotent). Run with run_editor_script.ps1.
Sets body (lean athletic, ~178 cm), olive skin, brown/hazel eyes, and logs what the local install can and cannot do
(Core Data, rig state, high-res textures). It never calls the cloud services (auto-rig, Download Texture Sources)."""
import unreal

FOLDER = "/Game/Varrum/Characters/Teren/MetaHuman"
NAME = "MHC_Teren"
PATH = f"{FOLDER}/{NAME}"
LOG = "C:/Users/alext/IronSaint/Saved/Logs/mh_teren_create.txt"
out = []
open(LOG, "w").close()


def log(msg):
    out.append(str(msg))
    with open(LOG, "a") as f:
        f.write(str(msg) + "\n")
    unreal.log(f"MH_TEREN {msg}")


sub = unreal.get_editor_subsystem(unreal.MetaHumanCharacterEditorSubsystem)
log(f"subsystem={sub is not None}")
CORE = False
try:
    CORE = bool(unreal.MetaHumanGeneratorSubsystemWrapper.is_optional_content_installed())
except Exception as ex:
    log(f"optional_content_installed=? ({ex})")
log(f"optional_content_installed={CORE}")

eal = unreal.EditorAssetLibrary
if eal.does_asset_exist(PATH):
    char = eal.load_asset(PATH)
    log("loaded existing asset")
else:
    eal.make_directory(FOLDER)
    char = unreal.AssetToolsHelpers.get_asset_tools().create_asset(
        NAME, FOLDER, unreal.MetaHumanCharacter, unreal.new_object(unreal.MetaHumanCharacterFactoryNew))
    log(f"created asset: {char}")

ok = sub.try_add_object_to_edit(character=char)
log(f"edit_mode={ok}")
try:
    # Body: lean athletic young man, 178 cm (ranges read from the constraints).
    cons = sub.get_body_constraints(character=char, scale_measurement_ranges_with_height=False)
    log("body constraints: " + ", ".join(f"{c.name}[{c.min_measurement:.1f}..{c.max_measurement:.1f}]={c.target_measurement:.1f}" for c in cons[:12]))
    want = {"Masculine/Feminine": 0.12, "Fat": 0.22, "Muscularity": 0.68}
    for c in cons:
        n = str(c.name)
        if n in want:
            c.is_active = True
            c.target_measurement = c.min_measurement + (c.max_measurement - c.min_measurement) * want[n]
        elif n == "Height":
            c.is_active = True
            c.target_measurement = max(c.min_measurement, min(c.max_measurement, 178.0))
    sub.set_body_constraints(character=char, body_constraints=cons)
    sub.commit_body_state(character=char)
    try:
        unreal.MetaHumanGeneratorSubsystemWrapper.reset_neck_to_body(char)
    except Exception as ex:
        log(f"reset_neck_to_body failed: {ex}")
    log("body set")

    # Skin: warm olive (u = lightness 0 light..1 dark, v = redness 0 cool..1 red).
    # Without Core Data, committing skin asserts in MetaHumanCharacterBodyTextureUtils (BodyTexture missing).
    if CORE:
        skin = char.skin_settings
        skin.skin.u = 0.47
        skin.skin.v = 0.42
        sub.commit_skin_settings(character=char, skin_settings=skin)
        log("skin set")
    else:
        log("skin SKIPPED: needs MetaHuman Creator Core Data (commit crashes without it)")
    eal.save_loaded_asset(char, only_if_is_dirty=False)

    # Eyes: warm medium brown / hazel, never red.
    eyes = char.eyes_settings
    for e in (eyes.eye_left, eyes.eye_right):
        e.iris.primary_color_u, e.iris.primary_color_v = 0.85, 0.30
        e.iris.secondary_color_u, e.iris.secondary_color_v = 0.70, 0.45
    sub.commit_eyes_settings(character=char, eyes_settings=eyes)
    log("eyes set")

    for fn in ("get_rigging_state", "has_high_resolution_textures"):
        try:
            v = getattr(sub, fn)(char) if fn == "get_rigging_state" else char.has_high_resolution_textures()
            log(f"{fn}={v}")
        except Exception as ex:
            log(f"{fn}=? ({ex})")
    try:
        log(f"can_build_metahuman={sub.can_build_meta_human(char, True)}")
    except Exception as ex:
        log(f"can_build=? ({ex})")
    try:
        coeffs = sub.get_face_model_coefficients(char)
        log(f"face_model_coefficients={len(coeffs)}")
    except Exception as ex:
        log(f"face coeffs=? ({ex})")
finally:
    eal.save_loaded_asset(char, only_if_is_dirty=False)
    sub.remove_object_to_edit(char)
    log("saved")
