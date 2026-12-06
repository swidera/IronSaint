"""Varrum: author MetaHuman Character assets from a JSON recipe (idempotent; headless via run_editor_script.ps1 -Render).
Recipe file: env MH_RECIPE (default Tools/Editor/mh_teren_recipe.json) = {"variants": [ {...}, ... ]}. Each variant:
  asset        target asset path (created by duplicating "base" if missing; "base" defaults to a new character)
  face         {"PresetName": weight, ...}  face model coefficients blended from MetaHuman Creator presets
  landmarks    optional [[landmark_index, dx, dy, dz], ...] sculpt deltas (cm) applied after the blend
  body         {"masc": 0..1, "fat": 0..1, "muscle": 0..1, "height": cm}
  skin         {"u": lightness 0 light..1 dark, "v": redness, "roughness": float, "face_tex": int, "body_tex": int}
  eyes         {"u": warmth, "v": brightness, "u2": .., "v2": ..}
  grooms       {"Hair": "WI_Hair_S_Messy", "Eyebrows": "...", "Eyelashes": "...", "Peachfuzz": "...", "Beard": "..."}
  melanin      hair melanin 0..1 (dark = 1), "redness" 0..1
Never calls the cloud services: that is mh_teren_cloud.py. Changing the face/skin of a rigged character drops its rig/textures.
Log: Saved/Logs/mh_teren_setup.txt"""
import json, os
import unreal

RECIPE = os.environ.get("MH_RECIPE", "C:/Users/alext/IronSaint/Tools/Editor/mh_teren_recipe.json")
LOG = "C:/Users/alext/IronSaint/Saved/Logs/mh_teren_setup.txt"
open(LOG, "w").close()
PRESETS = "/MetaHumanCharacter/Optional/Presets"
BIND = "/MetaHumanCharacter/Optional/Grooms/Bindings"
GROOM_DIR = {"Hair": "Hair", "Eyebrows": "Eyebrows", "Eyelashes": "Eyelashes", "Peachfuzz": "Peachfuzz", "Beard": "Beards", "Mustache": "Mustaches"}


def log(m):
    with open(LOG, "a") as f:
        f.write(str(m) + "\n")
    unreal.log(f"MH_SETUP {m}")


sub = unreal.get_editor_subsystem(unreal.MetaHumanCharacterEditorSubsystem)
eal = unreal.EditorAssetLibrary
_coeff_cache = {}


def preset_coeffs(name):
    if name not in _coeff_cache:
        p = unreal.load_asset(f"{PRESETS}/{name}")
        sub.try_add_object_to_edit(p)
        try:
            _coeff_cache[name] = list(sub.get_face_model_coefficients(p))
        finally:
            sub.remove_object_to_edit(p)
    return _coeff_cache[name]


def get_char(v):
    path = v["asset"]
    if eal.does_asset_exist(path):
        return eal.load_asset(path)
    folder, name = path.rsplit("/", 1)
    eal.make_directory(folder)
    if v.get("base"):
        return eal.duplicate_asset(v["base"], path)
    return unreal.AssetToolsHelpers.get_asset_tools().create_asset(
        name, folder, unreal.MetaHumanCharacter, unreal.new_object(unreal.MetaHumanCharacterFactoryNew))


# Landmark groups (indices of the 79 MetaHuman Creator face landmarks, read from Saved/MH/landmarks.png).
# x = character's left (+) / right (-), y = forward, z = up.
EYE_R = [51, 44, 52, 53, 33, 22]      # character's right eye: upper lid x3, lower lid, inner, outer corner
EYE_L = [35, 20, 36, 37, 19, 18]
JAW = [1, 28, 2, 29]                  # jaw angles and lower jaw
CHIN = [15, 62, 63, 30, 3, 43]
NOSE_WINGS = [(67, -1), (45, 1)]
MOUTH_CORNERS = [(48, -1), (32, 1)]


def sculpt(ch, sc):
    lm = sub.get_face_landmarks(character=ch)
    d = {}

    def add(i, dx, dy, dz):
        o = d.get(i, (0.0, 0.0, 0.0))
        d[i] = (o[0] + dx, o[1] + dy, o[2] + dz)
    if "eye_scale" in sc:
        sx, sz = sc["eye_scale"]
        for grp in (EYE_R, EYE_L):
            cx = sum(lm[i].x for i in grp) / len(grp); cz = sum(lm[i].z for i in grp) / len(grp)
            for i in grp:
                add(i, (lm[i].x - cx) * (sx - 1), 0, (lm[i].z - cz) * (sz - 1))
    if "jaw_in" in sc:
        for i in JAW:
            add(i, -sc["jaw_in"] * (1 if lm[i].x > 0 else -1), 0, sc.get("jaw_up", 0.0))
    if "chin" in sc:
        dy, dz = sc["chin"]
        for i in CHIN:
            w = 1.0 if i in (15, 62) else 0.5
            add(i, 0, dy * w, dz * w)
    if "cheek_out" in sc:
        for i in (55, 21, 66, 23):
            add(i, sc["cheek_out"] * (1 if lm[i].x > 0 else -1), sc.get("cheek_fwd", 0.0), 0)
    if "nose_narrow" in sc:
        for i, s in NOSE_WINGS:
            add(i, -s * sc["nose_narrow"], 0, 0)
    if "mouth_narrow" in sc:
        for i, s in MOUTH_CORNERS:
            add(i, -s * sc["mouth_narrow"], 0, 0)
    if "brow" in sc:  # [dy back(-)/forward(+), dz inner brow, dz outer brow]: negative dy softens the brow ridge
        dy, dzi, dzo = sc["brow"]
        for i in (24, 77):
            add(i, 0, dy, dzi)
        for i in (10, 26):
            add(i, 0, dy, (dzi + dzo) / 2)
        for i in (78, 25, 71, 75):
            add(i, 0, dy * 0.5, dzo)
    if "almond" in sc:  # [outer corner up (cm), outer corner out (cm), inner corner down (cm)]
        up, out, dn = sc["almond"]
        for o, i in ((22, 33), (18, 19)):
            s = 1 if lm[o].x > 0 else -1
            add(o, s * out, 0, up)
            add(i, 0, 0, -dn)
    if "lids" in sc:  # [upper lid up, lower lid down] (cm): opens the eye without moving the corners
        uu, ld = sc["lids"]
        for i in (51, 44, 52, 35, 20, 36):
            add(i, 0, 0, uu)
        for i in (53, 37):
            add(i, 0, 0, -ld)
    if "cheekbone" in sc:  # [up, out, forward] (cm) on the zygomatic / upper cheek landmarks
        up, out, fw = sc["cheekbone"]
        for i in (55, 21):
            add(i, out * (1 if lm[i].x > 0 else -1), fw, up)
        for i in (66, 23):
            add(i, out * 0.5 * (1 if lm[i].x > 0 else -1), fw * 0.5, up * 0.7)
    if "nose" in sc:  # [bridge forward, tip up, bridge narrow] (cm): straighter, slimmer nose
        fw, tip_up, nar = sc["nose"]
        add(6, 0, fw, 0)
        add(59, 0, fw * 0.5, 0)
        add(64, 0, 0, tip_up)
        for i in (70, 74):
            add(i, -nar * (1 if lm[i].x > 0 else -1), 0, 0)
    if "lower_lip" in sc:  # [forward, down] (cm): fuller lower lip
        fw, dn = sc["lower_lip"]
        add(4, 0, fw, -dn)
        for i in (9, 16):
            add(i, 0, fw * 0.6, -dn * 0.6)
    if d:
        idx = sorted(d)
        sub.translate_face_landmarks(character=ch, landmark_indices=idx, deltas=[unreal.Vector(*d[i]) for i in idx])
        log(f"sculpt {sc} -> {len(idx)} landmarks")


def set_face(ch, v):
    if "face" in v:
        tot = sum(v["face"].values())
        acc = None
        for name, w in v["face"].items():
            c = preset_coeffs(name)
            acc = [w / tot * x for x in c] if acc is None else [a + w / tot * x for a, x in zip(acc, c)]
        sub.set_face_model_coefficients(ch, acc)
        log(f"face blend {v['face']} ({len(acc)} coeffs)")
    if v.get("landmarks"):
        idx = [int(l[0]) for l in v["landmarks"]]
        d = [unreal.Vector(l[1], l[2], l[3]) for l in v["landmarks"]]
        sub.translate_face_landmarks(character=ch, landmark_indices=idx, deltas=d)
        log(f"landmarks moved: {len(idx)}")
    if v.get("sculpt"):
        sculpt(ch, v["sculpt"])
    if "face" in v or v.get("landmarks") or v.get("sculpt"):
        sub.commit_face_state(character=ch)


def set_body(ch, b):
    cons = list(sub.get_body_constraints(character=ch, scale_measurement_ranges_with_height=False))  # copies: modify then pass this list
    want = {"Masculine/Feminine": b.get("masc"), "Fat": b.get("fat"), "Muscularity": b.get("muscle")}
    for c in cons:
        n = str(c.name)
        if want.get(n) is not None:
            c.is_active = True
            c.target_measurement = c.min_measurement + (c.max_measurement - c.min_measurement) * want[n]
        elif n == "Height" and b.get("height"):
            c.is_active = True
            c.target_measurement = max(c.min_measurement, min(c.max_measurement, b["height"]))
        elif n in b.get("measure", {}):
            c.is_active = True
            c.target_measurement = max(c.min_measurement, min(c.max_measurement, b["measure"][n]))
    sub.set_body_constraints(character=ch, body_constraints=cons)
    sub.commit_body_state(character=ch)
    try:
        unreal.MetaHumanGeneratorSubsystemWrapper.reset_neck_to_body(ch)
    except Exception as ex:
        log(f"reset_neck_to_body: {ex}")
    log("body now: " + ", ".join(f"{c.name}={c.target_measurement:.1f}" for c in sub.get_body_constraints(character=ch, scale_measurement_ranges_with_height=False) if c.is_active))
    log(f"body {b}")


def set_skin(ch, s):
    ss = ch.skin_settings
    sk = ss.skin
    if s.get("from"):
        p = unreal.load_asset(f"{PRESETS}/{s['from']}")
        ps = p.skin_settings.skin
        sk.face_texture_index, sk.body_texture_index = ps.face_texture_index, ps.body_texture_index
        log(f"skin texture indices from {s['from']}: face {ps.face_texture_index} body {ps.body_texture_index} rough {ps.roughness}")
    log("skin attrs: " + " ".join(a for a in dir(ss) if not a.startswith("_") and not callable(getattr(ss, a, None))) + " | " + " ".join(a for a in dir(sk) if not a.startswith("_") and not callable(getattr(sk, a, None))))
    sk.u, sk.v = s.get("u", sk.u), s.get("v", sk.v)
    for k, attr in (("roughness", "roughness"), ("face_tex", "face_texture_index"), ("body_tex", "body_texture_index")):
        if k in s:
            setattr(sk, attr, s[k])
    sk.show_top_underwear = False
    ss.skin = sk
    for region in ("lips", "cheeks", "nose", "under_eye", "ears"):
        if region in s:
            acc = ss.accents
            r = getattr(acc, region)
            r.lightness, r.redness, r.saturation = s[region]
            setattr(acc, region, r)
            ss.accents = acc
    fr = ss.freckles
    fr.density = s.get("freckles", 0.0)
    ss.freckles = fr
    sub.commit_skin_settings(ch, ss)
    log(f"skin {s}")


def set_eyes(ch, e):
    es = ch.eyes_settings
    for eye in (es.eye_left, es.eye_right):
        eye.iris.primary_color_u, eye.iris.primary_color_v = e["u"], e["v"]
        eye.iris.secondary_color_u, eye.iris.secondary_color_v = e.get("u2", e["u"]), e.get("v2", e["v"])
    sub.commit_eyes_settings(character=ch, eyes_settings=es)
    log(f"eyes {e}")


def set_grooms(ch, grooms, melanin, redness, params=None):
    """grooms: {slot: WI name or "" to clear}. params: {slot: {param: value}} extra instance params (float/bool)."""
    coll = sub.get_preview_collection(ch) or ch.internal_collection
    inst = coll.default_instance
    keys_by_slot = {}
    for slot, wi_name in grooms.items():
        if not wi_name:
            try:
                inst.set_single_slot_selection(slot, unreal.MetaHumanPaletteItemKey())
                log(f"groom {slot} cleared")
            except Exception as ex:
                log(f"clear {slot}: {ex}")
            continue
        wi = unreal.load_asset(f"{BIND}/{GROOM_DIR[slot]}/{wi_name}")
        if not wi:
            log(f"missing groom {wi_name}"); continue
        keys = list(coll.get_item_keys_for_wardrobe_item(wi))
        key = keys[0] if keys else coll.try_add_item_from_wardrobe_item(slot, wi)
        try:
            inst.set_single_slot_selection(slot, key)
            ok = "single"
        except Exception as ex:
            log(f"set_single_slot_selection: {ex}")
            ok = inst.try_add_slot_selection(unreal.MetaHumanPipelineSlotSelection(slot_name=slot, selected_item=key))
        keys_by_slot[slot] = key
        log(f"groom {slot}={wi_name} selected={ok}")
    sub.on_edit_preview_collection(ch)
    sub.assemble_for_preview(character=ch)
    want = {s: dict((params or {}).get(s, {})) for s in ("Hair", "Eyebrows", "Beard", "Peachfuzz", "Eyelashes", "Mustache")}
    for s in ("Hair", "Eyebrows", "Beard", "Mustache"):
        if melanin is not None:
            want[s].setdefault("Melanin", melanin)
        if redness is not None:
            want[s].setdefault("Redness", redness)
    for slot, key in keys_by_slot.items():
        ps = inst.get_instance_parameters(item_path=unreal.MetaHumanPaletteItemPath(item_key=key))
        desc = []
        for p in ps:
            n = str(p.name)
            if n in want.get(slot, {}):
                v = want[slot][n]
                if p.type == unreal.MetaHumanCharacterInstanceParameterType.BOOL:
                    p.set_bool(value=bool(v))
                else:
                    p.set_float(value=float(v))
                desc.append(f"{n}:={v}")
            else:
                try:
                    desc.append(f"{n}={p.get_float():.2f}" if p.type == unreal.MetaHumanCharacterInstanceParameterType.FLOAT else n)
                except Exception:
                    desc.append(n)
        log(f"{slot} params: {desc}")
    sub.on_edit_preview_collection(ch)


recipe = json.load(open(RECIPE))
only = os.environ.get("MH_ONLY", "")
for v in recipe["variants"]:
    if only and only not in v["asset"]:
        continue
    ch = get_char(v)
    log(f"== {v['asset']}")
    if not sub.try_add_object_to_edit(character=ch):
        log("cannot edit"); continue
    try:
        log("inst attrs: " + " ".join(a for a in dir(ch.internal_collection.default_instance) if not a.startswith("_")))
        ch.preview_material_type = unreal.MetaHumanCharacterSkinPreviewMaterial.EDITABLE
        set_face(ch, v)
        if "body" in v:
            set_body(ch, v["body"])
        if "skin" in v:
            set_skin(ch, v["skin"])
        if "eyes" in v:
            set_eyes(ch, v["eyes"])
        if "grooms" in v:
            set_grooms(ch, v["grooms"], v.get("melanin"), v.get("redness"), v.get("groom_params"))
    except Exception as ex:
        log(f"ERROR {ex}")
    finally:
        eal.save_loaded_asset(ch, only_if_is_dirty=False)
        sub.remove_object_to_edit(ch)
        log("saved")
log("DONE")
