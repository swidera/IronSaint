"""Varrum look test, step 3: build /Game/Varrum/Maps/LookTest/L_LookTest_Brannoc (about 34 x 20 m provincial street + forge yard).
Rebuilds the level from scratch each run (idempotent). Lighting is built afterwards by looktest_build_lighting (CPU Lightmass).
Street runs along +X. Left houses at y < 0, right houses (tavern, forge, smithy) at y > 0. Sun low from +X+Y (HDRI sun).
Variant: env LOOKTEST_VARIANT=jrpg builds L_LookTest_Brannoc_JRPG instead: dusk HDRI and sun low ahead of the street view,
stylised Teren materials with a character-only rim light, warmer lanterns and windows, JRPG-style grade (gold highlights,
violet shadows, softer bloom, no outline/grain).
"""
import math, os, random
import unreal

random.seed(7)
VARIANT = os.environ.get("LOOKTEST_VARIANT", "real").lower()
J = VARIANT == "jrpg"
MAP = "/Game/Varrum/Maps/LookTest/L_LookTest_Brannoc" + ("_JRPG" if J else "")
V = {
    # sun yaw/pitch (light direction), temperature, intensity; sky cubemap + backdrop MI + cubemap angle; skylight intensity
    "sun": (195.0, -15.0, 3300.0, 7.0) if J else (30.0, -32.0, 4300.0, 7.0),
    "hdri": "HDR_belfast_sunset_puresky" if J else "HDR_hilly_terrain_01",
    "backdrop": "MI_LT_BackdropDusk" if J else "MI_LT_Backdrop",
    "sky_angle": -22.6 if J else 174.0,
    "sky_int": 1.6 if J else 1.0,
    "teren_mi": "J" if J else "",
    "window": "MI_LT_WindowWarmDusk" if J else "MI_LT_WindowWarm",
}
LT = "/Game/Varrum/LookTest"
eal = unreal.EditorAssetLibrary
les = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)

CUBE = unreal.load_asset("/Engine/BasicShapes/Cube")
PLANE = unreal.load_asset("/Engine/BasicShapes/Plane")
CYL = unreal.load_asset("/Engine/BasicShapes/Cylinder")
SPHERE = unreal.load_asset("/Engine/BasicShapes/Sphere")
_mi = {}


def MI(name):
    if name not in _mi:
        _mi[name] = unreal.load_asset(f"{LT}/Materials/{name}")
        if _mi[name] is None:
            unreal.log_warning(f"missing MI {name}")
    return _mi[name]


def SM(aid):
    return unreal.load_asset(f"{LT}/Meshes/{aid}/SM_{aid}")


def rot(roll=0.0, pitch=0.0, yaw=0.0):
    return unreal.Rotator(roll=roll, pitch=pitch, yaw=yaw)


def place(mesh, loc, r=None, scale=(1, 1, 1), mats=None, lm=None, folder="Props", label=None, mobility=None, shadow=True, volumetric=False):
    a = eas.spawn_actor_from_class(unreal.StaticMeshActor, unreal.Vector(*loc), r or rot())
    c = a.static_mesh_component
    c.set_static_mesh(mesh)
    a.set_actor_scale3d(unreal.Vector(*scale))
    if mats:
        if isinstance(mats, str):
            c.set_material(0, MI(mats))
        else:
            for i, m in enumerate(mats):
                c.set_material(i, MI(m))
    if lm:
        c.set_editor_property("override_light_map_res", True)
        c.set_editor_property("overridden_light_map_res", lm)
    if mobility:
        c.set_mobility(mobility)
    if not shadow:
        c.set_cast_shadow(False)
    if volumetric:
        try:
            c.set_editor_property("light_map_type", unreal.LightmapType.FORCE_VOLUMETRIC)
        except Exception:
            pass
    a.set_folder_path(folder)
    if label:
        a.set_actor_label(label)
    return a


def box(center, size, mat, r=None, lm=64, folder="Architecture", label=None):
    return place(CUBE, center, r, (size[0] / 100, size[1] / 100, size[2] / 100), mat, lm, folder, label)


def prop(aid, loc, yaw=0.0, s=1.0, extra_rot=None, folder="Props", volumetric=False):
    mesh = SM(aid)
    if mesh is None:
        unreal.log_warning(f"missing mesh {aid}")
        return None
    slots = [str(m.material_slot_name) for m in mesh.get_editor_property("static_materials")]
    mats = []
    for sl in slots:
        setname = sl[len(aid):].strip("_")
        mats.append("MI_" + aid + ("_" + setname if setname else ""))
    r = extra_rot or rot(yaw=yaw)
    return place(mesh, loc, r, (s, s, s), mats, None, folder, volumetric=volumetric)


def slope_roll(side_sign, angle):
    """Return roll so that a slab on the side_sign (+1 = +Y) side descends outward."""
    for rl in (angle, -angle):
        if (rot(roll=rl).get_right_vector().z < 0) == (side_sign > 0):
            return rl
    return angle


# ---------------------------------------------------------------- level
if eal.does_asset_exist(MAP):
    # Deleting a map that is referenced fails silently in a commandlet, so clear it in place instead.
    les.load_level(MAP)
    doomed = [a for a in eas.get_all_level_actors() if not isinstance(a, (unreal.WorldSettings, unreal.Brush))]
    eas.destroy_actors(doomed)
else:
    les.new_level(MAP)

# Ground: packed earth everywhere, cobbled street strip with curbs
place(PLANE, (1500, 0, 0), None, (90, 70, 1), "MI_LT_Earth", 1024, "Ground", "Ground_Earth")
place(PLANE, (1175, 0, 1.0), None, (42.5, 7.6, 1), "MI_LT_Cobble", 1024, "Ground", "Ground_Street")
# far ground to the horizon (movable: no lightmap, fades into fog)
place(PLANE, (1500, 0, -4), None, (2000, 2000, 1), "MI_LT_Earth", None, "Ground", "Ground_Far", unreal.ComponentMobility.MOVABLE, shadow=False)
for side in (-1, 1):
    x = -900
    while x < 3300:
        if side > 0 and 950 < x < 1500:  # forge yard opening: no curb
            x += 46
            continue
        w = random.uniform(38, 52)
        box((x + w / 2, side * 392, 5), (w - 2, 24, 14), "MI_LT_FieldstoneMossy",
            rot(yaw=random.uniform(-2, 2)), 16, "Ground/Curbs")
        x += w

# ---------------------------------------------------------------- houses
def house(name, x0, x1, side, depth, wall_h, roof_mi, doors=(), windows=(), chimney=None):
    f = "Architecture/" + name
    L = x1 - x0
    xc = (x0 + x1) / 2
    yf = side * 450
    yc = side * (450 + depth / 2)
    out = -side
    lm = 256 if L > 700 else 128
    box((xc, yc, 50), (L + 10, depth + 10, 100), "MI_LT_Fieldstone", None, lm, f, name + "_Plinth")
    box((xc, yc, (100 + wall_h) / 2), (L, depth, wall_h - 100), "MI_LT_Plaster", None, lm, f, name + "_Walls")
    # gables (45 deg diamonds) at both ends
    s = depth / math.sqrt(2)
    for gx in (x0 + 2, x1 - 2):
        box((gx, yc, wall_h), (16, s, s), "MI_LT_Plaster", rot(roll=45), 64, f)
        # gable end timber
        box((gx + (6 if gx > xc else -6), yc, wall_h - 5), (6, depth + 4, 14), "MI_LT_Timber", None, 32, f)
    # roof slabs
    o = 60
    t = 22
    half = depth / 2 + o
    Ls = half * math.sqrt(2)
    for ss in (-1, 1):
        y_mid = yc + ss * half / 2
        z_line = wall_h + depth / 2 - half / 2
        n = t / 2 / math.sqrt(2)
        box((xc, y_mid + ss * n, z_line + n), (L + 90, Ls, t), roof_mi, rot(roll=slope_roll(ss, 45)), 256, f, name + "_Roof")
    box((xc, yc, wall_h + depth / 2 + 6), (L + 92, 34, 34), roof_mi, rot(roll=45), 64, f, name + "_Ridge")
    # timber frame on the street facade: sill, top plate, posts, braces
    yt = yf + out * 5
    box((xc, yt, 104), (L, 14, 16), "MI_LT_Timber", None, 64, f)
    box((xc, yt, wall_h - 8), (L, 14, 16), "MI_LT_Timber", None, 64, f)
    if wall_h > 440:
        box((xc, yt, 300), (L, 12, 14), "MI_LT_Timber", None, 64, f)
    n_posts = max(2, int(L / 170) + 1)
    for i in range(n_posts):
        px = x0 + 8 + i * (L - 16) / (n_posts - 1)
        box((px, yt, (100 + wall_h) / 2), (16, 14, wall_h - 100), "MI_LT_Timber", None, 32, f)
    for bx, sgn in ((x0 + 70, 1), (x1 - 70, -1)):
        hgt = min(wall_h - 110, 190)
        box((bx, yt + out * 1, 110 + hgt / 2), (12, 12, math.hypot(110, hgt)), "MI_LT_Timber",
            rot(pitch=sgn * math.degrees(math.atan2(110, hgt))), 32, f)
    # doors
    for dx in doors:
        box((dx, yf + out * 3, 105), (112, 10, 210), "MI_LT_TimberMesh", None, 64, f, name + "_Door")
        box((dx, yf + out * 7, 216), (140, 16, 18), "MI_LT_Timber", None, 32, f)
        box((dx, yf + out * 14, 2), (150, 50, 8), "MI_LT_Fieldstone", None, 32, f)  # threshold stone
    # windows: dark recess, sill, lintel, open shutters
    for wx, wz, warm in windows:
        box((wx, yf + out * 1, wz), (70, 6, 64), V["window"] if warm else "MI_LT_WindowDark", None, 32, f)
        box((wx, yf + out * 6, wz - 38), (90, 14, 10), "MI_LT_Timber", None, 16, f)
        box((wx, yf + out * 6, wz + 38), (90, 14, 12), "MI_LT_Timber", None, 16, f)
        for sx in (-1, 1):
            box((wx + sx * 56, yf + out * 4, wz), (36, 4, 68), "MI_LT_TimberMesh", None, 16, f)
    if chimney:
        cx, cy = chimney
        top = wall_h + depth / 2 + 120
        box((cx, cy, top / 2), (80, 80, top), "MI_LT_Fieldstone", None, 128, f, name + "_Chimney")


house("L1_House", 150, 1050, -1, 620, 440, "MI_LT_Thatch", doors=(420,), windows=((700, 240, False), (900, 240, True), (250, 360, False), (700, 370, False)))
house("L2_House", 1130, 1830, -1, 560, 520, "MI_LT_RoofTile", doors=(1300,), windows=((1550, 230, False), (1700, 380, False), (1350, 390, False)))
house("L3_House", 1930, 2950, -1, 640, 430, "MI_LT_Thatch", doors=(2600,), windows=((2150, 240, True), (2350, 240, False), (2800, 340, False)))
house("R1_Tavern", 80, 900, 1, 600, 500, "MI_LT_Thatch", doors=(500,), windows=((250, 240, True), (750, 240, True), (300, 390, False), (650, 390, False)))
house("R2_Smithy", 1560, 2420, 1, 580, 460, "MI_LT_RoofTile", doors=(1900,), windows=((2200, 240, False), (1700, 360, False)), chimney=(1640, 1000))
house("R3_House", 2520, 3150, 1, 560, 420, "MI_LT_Thatch", doors=(2800,), windows=((2650, 240, False), (3000, 240, True)))
# street start: two more houses and a closing wall so reverse views have a backdrop
house("L0_House", -900, 80, -1, 600, 470, "MI_LT_RoofTile", doors=(-300,), windows=((-650, 240, True), (-100, 240, False), (-450, 370, False)))
house("R0_House", -900, 0, 1, 600, 430, "MI_LT_Thatch", doors=(-500,), windows=((-750, 240, False), (-250, 240, True)))
box((-950, 0, 90), (70, 900, 180), "MI_LT_Fieldstone", rot(yaw=-1.0), 128, "Architecture/StartWall")
box((-950, 0, 186), (80, 906, 14), "MI_LT_FieldstoneMossy", rot(yaw=-1.0), 64, "Architecture/StartWall")

# ---------------------------------------------------------------- forge (open shed in the yard between tavern and smithy)
F = "Forge"
for px, py in ((1000, 560), (1480, 560), (1000, 1040), (1480, 1040)):
    box((px, py, 160 if py < 800 else 190), (24, 24, 320 if py < 800 else 380), "MI_LT_Timber", None, 32, F)
box((1240, 560, 318), (520, 20, 20), "MI_LT_Timber", None, 32, F)
box((1240, 1040, 378), (520, 20, 20), "MI_LT_Timber", None, 32, F)
dy, dz = 560, 60
ang = math.degrees(math.atan2(dz, dy))
box((1240, 800, 360), (620, math.hypot(dy, dz) + 120, 18), "MI_LT_RoofTile", rot(roll=slope_roll(-1, ang)), 256, F, "Forge_Roof")
# hearth: stone block, fire pit, embers, hood, chimney
box((1240, 860, 45), (220, 150, 90), "MI_LT_Fieldstone", None, 128, F, "Forge_Hearth")
prop("stone_fire_pit", (1240, 860, 88), 0, 0.85, folder=F)
place(SPHERE, (1240, 860, 96), None, (0.95, 0.95, 0.10), "MI_LT_Embers", 32, F, "Forge_Embers")
box((1240, 900, 290), (240, 160, 120), "MI_LT_Fieldstone", None, 128, F, "Forge_Hood")
box((1240, 940, 470), (90, 90, 300), "MI_LT_Fieldstone", None, 64, F, "Forge_Chimney")
# anvil on a stump
place(CYL, (1150, 660, 35), None, (0.62, 0.62, 0.7), "MI_LT_TimberMesh", 64, F, "Anvil_Stump")
box((1150, 660, 80), (70, 26, 22), "MI_LT_Iron", None, 32, F, "Anvil_Body")
box((1150, 660, 98), (80, 30, 12), "MI_LT_Iron", None, 32, F)
box((1203, 660, 98), (30, 18, 10), "MI_LT_Iron", rot(pitch=-12), 16, F)
prop("wooden_bucket_01", (1340, 640, 0), 30, 1.1, folder=F)
prop("wine_barrel_01", (1420, 700, 0), 10, 0.95, folder=F)
prop("wooden_axe", (1460, 590, 30), 0, 1.2, rot(roll=12, yaw=80), folder=F)
for i in range(5):  # log pile behind the forge
    prop("dead_tree_trunk", (1050 + (i % 3) * 2, 1120 + (i % 3) * 30, 14 + (i // 3) * 26), 0, 0.75, rot(yaw=1 + i), folder=F)
prop("wooden_barrels_01", (2150, 1250, 0), 200, 0.8, folder=F)

# ---------------------------------------------------------------- cart with sacks (left side of the street)
C = "Cart"
cx, cy, cyaw = 880, -230, 7
def cart_part(dx, dy, dz, size, mat, r=None, mesh=CUBE):
    yr = math.radians(cyaw)
    wx = cx + dx * math.cos(yr) - dy * math.sin(yr)
    wy = cy + dx * math.sin(yr) + dy * math.cos(yr)
    rr = r or rot()
    rr = rot(roll=rr.roll, pitch=rr.pitch, yaw=rr.yaw + cyaw)
    return place(mesh, (wx, wy, dz), rr, (size[0] / 100, size[1] / 100, size[2] / 100), mat, 32, C)
cart_part(0, 0, 72, (230, 120, 10), "MI_LT_TimberMesh")
for sy in (-58, 58):
    cart_part(0, sy, 92, (230, 6, 36), "MI_LT_TimberMesh")
cart_part(-112, 0, 92, (6, 120, 36), "MI_LT_TimberMesh")
for sy in (-70, 70):
    cart_part(0, sy, 52, (114, 9, 114), "MI_LT_TimberMesh", rot(roll=90), CYL)
    cart_part(0, sy * 1.02, 52, (118, 5, 118), "MI_LT_Iron", rot(roll=90), CYL)
cart_part(0, 0, 52, (10, 150, 10), "MI_LT_Timber")
for sy in (-40, 40):
    cart_part(220, sy, 42, (240, 8, 8), "MI_LT_Timber", rot(pitch=-11))
for i, (sx, sy, sz, yy) in enumerate(((-60, -25, 105, 10), (-55, 30, 105, -20), (10, 0, 108, 70), (-20, 5, 135, 40))):
    cart_part(sx, sy, sz, (60, 46, 42), "MI_LT_Hessian", rot(yaw=yy, roll=random.uniform(-8, 8)), SPHERE)
prop("wooden_crate_01", (930, -215, 77), cyaw + 90, 1.0, folder=C)

# ---------------------------------------------------------------- props along the street
def sack(x, y, z=26, yaw=0.0, lean=0.0, s=1.0):
    place(SPHERE, (x, y, z * s), rot(yaw=yaw, roll=lean), (0.5 * s, 0.4 * s, 0.6 * s), "MI_LT_Hessian", 32, "Props/Sacks")
for x, y, yaw, lean in ((300, -415, 10, 5), (345, -420, -20, -8), (320, -380, 40, 12), (1460, 470, 0, 0), (1510, 480, 30, -6), (1485, 440, 80, 10)):
    sack(x, y, 26, yaw, lean)
sack(322, -400, 70, 0, 15, 0.9)
for x, y in ((230, 410), (310, 418), (270, 360)):
    prop("wine_barrel_01", (x, y, 0), random.uniform(0, 360), 1.0)
prop("wine_barrel_01", (270, 410, 87), 33, 1.0)
prop("wooden_crate_02", (700, 405, 0), 2, 1.0)
prop("wooden_crate_01", (705, 405, 46), 14, 1.0)
prop("jug_01", (690, 400, 81), 40, 1.3)
prop("wooden_stool_01", (600, 395, 0), 20, 1.0)
prop("wooden_lantern_01", (580, 450 - 20, 250), 0, 1.0)
prop("spinning_wheel_01", (1600, -400, 0), 100, 1.0)
prop("wicker_basket_01", (1480, -405, 0), 10, 1.4)
prop("wicker_basket_01", (1520, -395, 0), 50, 1.3)
prop("wooden_crate_02", (1980, -405, 0), 92, 1.0)
prop("wooden_crate_01", (2060, -400, 0), 85, 1.0)
prop("wooden_bucket_01", (2120, -420, 0), 0, 1.0)
prop("wine_barrel_01", (2700, 410, 0), 0, 1.0)
prop("wooden_crate_02", (2850, 400, 0), 0, 1.0)
prop("wicker_basket_01", (2860, 400, 46), 20, 1.2)

# ---------------------------------------------------------------- street end: low fieldstone wall, boulders, trees
for y0, y1 in ((-1300, -260), (260, 1300)):
    box((3330, (y0 + y1) / 2, 60), (70, y1 - y0, 120), "MI_LT_Fieldstone", rot(yaw=1.5), 128, "Architecture/EndWall")
    box((3330, (y0 + y1) / 2, 125), (80, y1 - y0 + 6, 14), "MI_LT_FieldstoneMossy", rot(yaw=1.5), 64, "Architecture/EndWall")
prop("boulder_01", (3500, 700, -20), 40, 0.9, folder="Nature")
prop("rock_moss_set_01", (4200, -900, -10), 0, 1.0, folder="Nature")
for x, y, s, yaw in ((1450, -1500, 2.4, 0), (2450, 1650, 2.7, 120), (3700, 350, 2.9, 200), (3650, -1100, 2.5, 60), (600, 1500, 2.6, 300), (-400, -1500, 2.3, 30)):
    prop("island_tree_02", (x, y, 0), yaw, s, folder="Nature", volumetric=True)

# ---------------------------------------------------------------- vegetation at wall bases and street edges
def veg(aid, x, y, s=1.0, yaw=None):
    prop(aid, (x, y, 0), random.uniform(0, 360) if yaw is None else yaw, s, folder="Nature/Foliage", volumetric=True)
for x in range(200, 3000, 260):
    if random.random() < 0.7:
        veg("nettle_plant", x + random.uniform(-60, 60), -448 + random.uniform(-15, 10), random.uniform(0.9, 1.4), random.uniform(-10, 10))
    if random.random() < 0.6 and not (950 < x < 1500):
        veg("nettle_plant", x + random.uniform(-60, 60), 448 + random.uniform(-10, 15), random.uniform(0.9, 1.4), random.uniform(170, 190))
for x, y, s in ((1100, -460, 0.5), (2950, -480, 0.55), (60, 470, 0.5), (2480, 470, 0.45), (3250, -700, 0.6), (3250, 800, 0.6)):
    veg("shrub_02", x, y, s)
for x, y in ((3200, -300), (3220, 320), (-300, 420), (-350, -420), (1000, 480), (1520, 520), (3400, 100), (3500, -200)):
    veg("grass_medium_01", x, y, random.uniform(0.8, 1.2))
for x, y in ((3260, -900), (3270, 1000), (2480, -470), (1080, 1180)):
    veg("fern_02", x, y, 0.8)
for x, y in ((-200, 500), (3300, 600), (3450, -600)):
    veg("shrub_01", x, y, 0.9)

# ---------------------------------------------------------------- backdrop: HDRI sphere + distant rock hills (movable, no lightmaps)
place(SPHERE, (1500, 0, 0), None, (3000, 3000, 3000), None, None, "Backdrop", "Backdrop_Sky",
      unreal.ComponentMobility.MOVABLE, shadow=False).static_mesh_component.set_material(0, MI(V["backdrop"]))
random.seed(11)
for i in range(12):  # cheap rolling hills: squashed spheres 250-550 m out, hazed by fog (movable, no shadows, no lightmaps)
    a = math.radians(i * 30 + random.uniform(-10, 10))
    r = random.uniform(55000, 90000)
    sx, sy, sz = random.uniform(250, 450), random.uniform(200, 350), random.uniform(35, 70)
    place(SPHERE, (1500 + r * math.cos(a), r * math.sin(a), -sz * 30), rot(yaw=random.uniform(0, 180)), (sx, sy, sz), "MI_LT_Hill", None,
          "Backdrop/Hills", mobility=unreal.ComponentMobility.MOVABLE, shadow=False)
for x, y, s, yaw in ():  # distant rock meshes read as floating spires; replaced by the hills above
    place(SM("mountainside"), (x, y, -1500), rot(yaw=yaw), (s, s, s * 0.8), "MI_mountainside", None, "Backdrop",
          mobility=unreal.ComponentMobility.MOVABLE, shadow=False)

# ---------------------------------------------------------------- stand-in human (engine tutorial mannequin, idle)
sk = eas.spawn_actor_from_class(unreal.SkeletalMeshActor, unreal.Vector(220, -20, 0), rot(yaw=-82))  # Teren mesh faces +Y; -82 faces down the street
skc = sk.skeletal_mesh_component
skm = unreal.load_asset("/Game/Varrum/LookTest/StandIn/Teren/SK_Teren_v4")
anim = unreal.load_asset("/Game/Varrum/LookTest/StandIn/Teren/A_LT_Teren_Stand")
if skm is None:  # fall back to the engine tutorial mannequin
    skm = unreal.load_asset("/Engine/Tutorial/SubEditors/TutorialAssets/Character/TutorialTPP")
    anim = unreal.load_asset("/Engine/Tutorial/SubEditors/TutorialAssets/Character/Tutorial_Idle")
try:
    skc.set_skeletal_mesh_asset(skm)
except Exception:
    skc.set_editor_property("skeletal_mesh", skm)
skc.set_animation_mode(unreal.AnimationMode.ANIMATION_SINGLE_NODE)
pd = unreal.SingleAnimationPlayData()
pd.set_editor_property("anim_to_play", anim)
pd.set_editor_property("saved_looping", True)
pd.set_editor_property("saved_playing", True)
skc.set_editor_property("animation_data", pd)
sk.set_actor_label("StandIn_Human")
sk.set_folder_path("Characters")
if skm and "Teren" in skm.get_name():
    # per-slot instances: realistic MI_LT_Teren_* or stylised MI_LT_TerenJ_* (the FBX slot materials carry no textures)
    for i, slot in enumerate(skm.get_editor_property("materials")):
        n = str(slot.get_editor_property("material_slot_name")).lower()
        key = "Hair" if ("hair" in n or "brow" in n or "lash" in n) else "Eye" if "eye" in n else "Skin" if ("skin" in n or "body" in n) else "Gear"
        m = unreal.load_asset(f"/Game/Varrum/LookTest/StandIn/Teren/MI_LT_Teren{'J' if J else ''}_{key}")
        if m:
            skc.set_material(i, m)
if J and skm and "Teren" in skm.get_name():
    # lighting channel 1 so only Teren receives the rim/fill lights
    lc = skc.get_editor_property("lighting_channels")
    lc.set_editor_property("channel0", True); lc.set_editor_property("channel1", True)
    skc.set_editor_property("lighting_channels", lc)
    for loc, r, inten, col, label in (((430, -140, 210), rot(pitch=-10, yaw=150), 5.0, (1.0, 0.70, 0.50, 1), "Teren_SoftKey"),
                                      ((60, 160, 200), rot(pitch=-8, yaw=-30), 3.0, (0.62, 0.66, 1.0, 1), "Teren_FillCool")):
        sp = eas.spawn_actor_from_class(unreal.SpotLight, unreal.Vector(*loc), r)
        spc = sp.spot_light_component
        spc.set_mobility(unreal.ComponentMobility.MOVABLE)
        spc.set_intensity(inten); spc.set_light_color(unreal.LinearColor(*col))
        spc.set_attenuation_radius(900.0); spc.set_cast_shadows(False)
        spc.set_editor_property("outer_cone_angle", 30.0)
        lc2 = spc.get_editor_property("lighting_channels")
        lc2.set_editor_property("channel0", False); lc2.set_editor_property("channel1", True)
        spc.set_editor_property("lighting_channels", lc2)
        sp.set_actor_label(label); sp.set_folder_path("Characters")

# ---------------------------------------------------------------- lights
SUN_YAW, SUN_PITCH, SUN_K, SUN_I = V["sun"]   # real: azimuth 210 behind-left, HDRI rotated 174; jrpg: dusk sun ahead-right as in the HDRI
sun = eas.spawn_actor_from_class(unreal.DirectionalLight, unreal.Vector(0, 0, 800), rot(pitch=SUN_PITCH, yaw=SUN_YAW))
sl = sun.light_component
sl.set_mobility(unreal.ComponentMobility.STATIONARY)
sl.set_intensity(SUN_I)
sl.set_editor_property("use_temperature", True)
sl.set_editor_property("temperature", SUN_K)
sl.set_editor_property("light_source_angle", 1.0)
for k, v in (("dynamic_shadow_distance_stationary_light", 3500.0), ("enable_light_shaft_bloom", True), ("enable_light_shaft_occlusion", True),
             ("bloom_scale", 0.15), ("bloom_threshold", 2.0), ("occlusion_mask_darkness", 0.35), ("dynamic_shadow_cascades", 2),
             ("cascade_distribution_exponent", 2.5)):
    try:
        sl.set_editor_property(k, v)
    except Exception as ex:
        unreal.log_warning(f"sun {k}: {ex}")
try:
    lmd = sl.get_editor_property("lightmass_settings")
    lmd.set_editor_property("light_source_angle", 1.2)
    sl.set_editor_property("lightmass_settings", lmd)
except Exception as ex:
    unreal.log_warning(f"sun lightmass: {ex}")
sun.set_actor_label("Sun"); sun.set_folder_path("Lighting")

sky = eas.spawn_actor_from_class(unreal.SkyLight, unreal.Vector(0, 0, 600))
skl = sky.light_component
skl.set_mobility(unreal.ComponentMobility.STATIONARY)
skl.set_editor_property("source_type", unreal.SkyLightSourceType.SLS_SPECIFIED_CUBEMAP)
skl.set_editor_property("cubemap", unreal.load_asset(f"{LT}/Textures/HDRI/{V['hdri']}"))
skl.set_intensity(V["sky_int"])
try:
    skl.set_editor_property("source_cubemap_angle", V["sky_angle"])
except Exception as ex:
    unreal.log_warning(f"sky angle: {ex}")
skl.set_editor_property("lower_hemisphere_is_black", False)
try:
    skl.set_editor_property("lower_hemisphere_color", unreal.LinearColor(0.10, 0.09, 0.07, 1))
except Exception:
    pass
sky.set_actor_label("SkyLight"); sky.set_folder_path("Lighting")

def point(loc, inten, color, radius, label, mob=unreal.ComponentMobility.STATIONARY, shadows=True):
    p = eas.spawn_actor_from_class(unreal.PointLight, unreal.Vector(*loc))
    c = p.point_light_component
    c.set_mobility(mob)
    c.set_intensity(inten)
    c.set_light_color(unreal.LinearColor(*color))
    c.set_attenuation_radius(radius)
    c.set_cast_shadows(shadows)
    try:
        c.set_editor_property("source_radius", 30.0)
    except Exception:
        pass
    p.set_actor_label(label); p.set_folder_path("Lighting")
    return p

point((1240, 840, 130), 60.0, (1.0, 0.42, 0.12, 1), 900, "Forge_EmberLight")
point((1240, 760, 105), 15.0, (1.0, 0.35, 0.08, 1), 350, "Forge_EmberFill", unreal.ComponentMobility.STATIC, False)
point((580, 400, 250), 12.0 if J else 4.0, (1.0, 0.6, 0.3, 1), 450, "Tavern_Lantern", unreal.ComponentMobility.STATIC, False)
if J:  # dusk practicals: warm window spill on the street
    for x, y in ((900, -380), (2150, -380), (250, 380), (750, 380), (3000, 380)):
        point((x, y, 220), 5.0, (1.0, 0.55, 0.25, 1), 380, "Window_Spill", unreal.ComponentMobility.STATIC, False)

fog = eas.spawn_actor_from_class(unreal.ExponentialHeightFog, unreal.Vector(0, 0, -100))
fc = fog.component
FOG_IN = (0.40, 0.30, 0.42, 1) if J else (0.42, 0.50, 0.58, 1)
FOG_DIR = (1.0, 0.50, 0.22, 1) if J else (1.0, 0.62, 0.32, 1)
for k, v in (("fog_density", 0.022 if J else 0.018), ("fog_height_falloff", 0.12), ("start_distance", 800.0),
             ("fog_inscattering_luminance", unreal.LinearColor(*FOG_IN)),
             ("directional_inscattering_luminance", unreal.LinearColor(*FOG_DIR)),
             ("directional_inscattering_exponent", 6.0), ("directional_inscattering_start_distance", 1500.0),
             ("fog_max_opacity", 0.7), ("fog_cutoff_distance", 100000.0)):
    try:
        fc.set_editor_property(k, v)
    except Exception as ex:
        unreal.log_warning(f"fog {k}: {ex}")
fog.set_actor_label("HeightFog"); fog.set_folder_path("Lighting")

for x, y in ((300, 0), (1250, 0), (2300, 0), (1240, 780)):
    rc = eas.spawn_actor_from_class(unreal.SphereReflectionCapture, unreal.Vector(x, y, 200))
    rc.capture_component.set_editor_property("influence_radius", 1400.0)
    rc.set_folder_path("Lighting")

# ---------------------------------------------------------------- post process (the flair)
ppv = eas.spawn_actor_from_class(unreal.PostProcessVolume, unreal.Vector(0, 0, 0))
ppv.set_editor_property("unbound", True)
ps = ppv.get_editor_property("settings")
def pp(name, val):
    try:
        ps.set_editor_property("override_" + name, True)
    except Exception:
        pass
    try:
        ps.set_editor_property(name, val)
    except Exception as ex:
        unreal.log_warning(f"pp {name}: {ex}")
V4 = lambda r, g, b, a=1.0: unreal.Vector4(r, g, b, a)
pp("auto_exposure_method", unreal.AutoExposureMethod.AEM_MANUAL)
pp("auto_exposure_apply_physical_camera_exposure", False)
pp("auto_exposure_bias", 0.3)
pp("bloom_intensity", 0.45)
pp("bloom_threshold", 1.5)
pp("ambient_occlusion_intensity", 0.65)
pp("ambient_occlusion_radius", 120.0)
pp("ambient_occlusion_static_fraction", 0.6)
pp("screen_space_reflection_intensity", 100.0)
pp("screen_space_reflection_quality", 70.0)
pp("screen_space_reflection_max_roughness", 0.6)
pp("white_temp", 6100.0)
pp("color_saturation", V4(0.9, 0.9, 0.9))
pp("color_contrast", V4(1.1, 1.1, 1.1))
pp("color_gain_highlights", V4(1.04, 1.0, 0.93))
pp("color_gain_shadows", V4(0.94, 1.0, 0.97))
pp("color_saturation_shadows", V4(0.85, 0.85, 0.85))
pp("color_offset_shadows", V4(0.0, 0.002, 0.001, 0.0))
pp("vignette_intensity", 0.35)
pp("film_grain_intensity", 0.12)
pp("scene_fringe_intensity", 0.15)
pp("indirect_lighting_intensity", 1.0)
outline = unreal.load_asset("/Game/Varrum/Materials/PostProcess/M_PP_VarrumOutline")
if J:  # JRPG grade: gold highlights, violet shadows, soft bloom, clean (no grain, no outline)
    pp("auto_exposure_bias", 0.0)
    pp("bloom_intensity", 0.9)
    pp("bloom_threshold", 0.9)
    pp("white_temp", 5600.0)
    pp("color_saturation", V4(1.12, 1.08, 1.04))
    pp("color_contrast", V4(1.14, 1.14, 1.14))
    pp("color_gain_highlights", V4(1.08, 1.0, 0.88))
    pp("color_gain_shadows", V4(0.96, 0.93, 1.08))
    pp("color_saturation_shadows", V4(1.0, 1.0, 1.0))
    pp("color_offset_shadows", V4(0.004, 0.0, 0.010, 0.0))
    pp("vignette_intensity", 0.4)
    pp("film_grain_intensity", 0.0)
    pp("scene_fringe_intensity", 0.0)
    outline = None
if outline:
    wb = unreal.WeightedBlendables()
    b = unreal.WeightedBlendable()
    b.set_editor_property("weight", 1.0)
    b.set_editor_property("object", outline)
    wb.set_editor_property("array", [b])
    ps.set_editor_property("weighted_blendables", wb)
ppv.set_editor_property("settings", ps)
ppv.set_actor_label("PP_VarrumLook"); ppv.set_folder_path("Lighting")

# ---------------------------------------------------------------- lightmass world settings
ws = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world().get_world_settings()
lms = ws.get_editor_property("lightmass_settings")
for k, v in (("num_indirect_lighting_bounces", 4), ("num_sky_lighting_bounces", 2), ("indirect_lighting_quality", 2.0),
             ("indirect_lighting_smoothness", 0.85), ("use_ambient_occlusion", True), ("direct_illumination_occlusion_fraction", 0.4),
             ("indirect_illumination_occlusion_fraction", 1.0), ("max_occlusion_distance", 120.0), ("static_lighting_level_scale", 1.0)):
    try:
        lms.set_editor_property(k, v)
    except Exception as ex:
        unreal.log_warning(f"lightmass {k}: {ex}")
ws.set_editor_property("lightmass_settings", lms)

# ---------------------------------------------------------------- player start + shot cameras
ps_a = eas.spawn_actor_from_class(unreal.PlayerStart, unreal.Vector(-60, 45, 100), rot(yaw=2))
CAMS = {
    "Cam_1_OverShoulder": ((-60, 45, 178), rot(pitch=-7, yaw=2), 70.0),
    "Cam_2_Forge": ((900, 150, 165), rot(pitch=-6, yaw=48), 65.0),
    "Cam_3_Reverse": ((2950, 120, 170), rot(pitch=-4, yaw=181), 70.0),
    "Cam_4_Cart": ((560, -60, 140), rot(pitch=-9, yaw=-35), 60.0),
    "Cam_5_Teren": ((440, -10, 158), rot(pitch=-2, yaw=182), 36.0),
}
for name, (loc, r, fov) in CAMS.items():
    c = eas.spawn_actor_from_class(unreal.CameraActor, unreal.Vector(*loc), r)
    c.camera_component.set_editor_property("field_of_view", fov)
    c.camera_component.set_editor_property("constrain_aspect_ratio", False)
    c.set_actor_label(name)
    c.set_folder_path("Cameras")

les.save_current_level()
unreal.log("LOOKTEST_LEVEL_DONE")









