"""Varrum: read-only probe of MHC_Teren and the MetaHuman presets (no saves). Log: Saved/Logs/mh_probe.txt"""
import unreal

LOG = "C:/Users/alext/IronSaint/Saved/Logs/mh_probe.txt"
open(LOG, "w").close()


def log(m):
    with open(LOG, "a") as f:
        f.write(str(m) + "\n")


sub = unreal.get_editor_subsystem(unreal.MetaHumanCharacterEditorSubsystem)
t = unreal.load_asset("/Game/Varrum/Characters/Teren/MetaHuman/MHC_Teren")
log(f"core={unreal.MetaHumanGeneratorSubsystemWrapper.is_optional_content_installed()}")
log("char attrs: " + " ".join(a for a in dir(t) if not a.startswith("_")))
log("sub attrs: " + " ".join(a for a in dir(sub) if not a.startswith("_")))
sub.try_add_object_to_edit(t)
try:
    for a in ("has_high_resolution_textures", "has_face_dna", "has_body_dna", "is_rigged"):
        try:
            v = getattr(t, a)
            log(f"teren.{a} = {v() if callable(v) else v}")
        except Exception as ex:
            log(f"teren.{a} ? {ex}")
    log(f"teren can_build={sub.can_build_meta_human(t, True)}")
    s = t.skin_settings.skin
    log(f"teren skin u={s.u} v={s.v} face_tex={s.face_texture_index} body_tex={s.body_texture_index} rough={s.roughness}")
    coll = t.internal_collection
    log(f"collection: {coll}; attrs: {[a for a in dir(coll) if not a.startswith('_')]}")
    try:
        sels = coll.default_instance.get_editor_property('slot_selections')
        log(f"slot selections: {[(str(x.slot_name), str(x.selected_item)) for x in sels]}")
    except Exception as ex:
        log(f"slot sel ? {ex}")
finally:
    sub.remove_object_to_edit(t)

for n in ("Ada Aera Aoi Asha Bo Bruce Cameron Celeste Dominic Etta Grace Isaiah Jelena Jorge Kelvin Lani Lorenzo Mateo "
          "Mikel Omari Orlando Sook-ja Sunita Trey Tuya Victor Vivian Walter Zuri").split():
    p = unreal.load_asset(f"/MetaHumanCharacter/Optional/Presets/{n}")
    if not p:
        log(f"{n}: missing"); continue
    if not sub.try_add_object_to_edit(p):
        log(f"{n}: cannot edit"); continue
    try:
        c = {str(x.name): x.target_measurement for x in sub.get_body_constraints(character=p, scale_measurement_ranges_with_height=False)}
        rng = {str(x.name): (x.min_measurement, x.max_measurement) for x in sub.get_body_constraints(character=p, scale_measurement_ranges_with_height=False)}
        mf = c.get("Masculine/Feminine"); lo, hi = rng.get("Masculine/Feminine", (0, 1))
        s = p.skin_settings.skin
        try:
            sels = [str(x.selected_item) for x in p.internal_collection.default_instance.get_editor_property('slot_selections')]
        except Exception:
            sels = []
        log(f"{n}: mf={(mf - lo) / (hi - lo) if mf is not None else None:.2f} height={c.get('Height'):.0f} skin=({s.u:.2f},{s.v:.2f}) items={sels}")
    except Exception as ex:
        log(f"{n}: err {ex}")
    finally:
        sub.remove_object_to_edit(p)
log("done")
