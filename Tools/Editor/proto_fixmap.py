"""Varrum prototype: turn off collision on L_PracticeYard's backdrop meshes (the sky dome is a 3 km sphere with collision,
so any character spawned inside it was pushed out to its edge). Log: Saved/Logs/proto_fixmap.txt"""
import unreal

LOG = "C:/Users/alext/IronSaint/Saved/Logs/proto_fixmap.txt"
MAP = "/Game/Varrum/Maps/PracticeYard/L_PracticeYard"
open(LOG, "w").close()


def log(m):
    with open(LOG, "a") as f:
        f.write(str(m) + "\n")


les = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
les.load_level(MAP)
for a in eas.get_all_level_actors():
    lbl = a.get_actor_label()
    if not isinstance(a, unreal.StaticMeshActor):
        continue
    origin, extent = a.get_actor_bounds(False)
    if lbl == "Ground_Far":  # flat floor plane: keep it walkable
        a.static_mesh_component.set_collision_profile_name("BlockAll")
        log(f"collision kept: {lbl}")
    elif lbl.startswith("Backdrop") or (max(extent.x, extent.y) > 20000 and extent.z > 100):
        c = a.static_mesh_component
        c.set_collision_profile_name("NoCollision")
        c.set_collision_enabled(unreal.CollisionEnabled.NO_COLLISION)
        log(f"no collision: {lbl} extent={extent}")
les.save_current_level()
log("DONE")

