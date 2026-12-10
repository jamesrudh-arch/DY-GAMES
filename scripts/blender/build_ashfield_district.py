"""
build_ashfield_district.py — R16: real Ashfield district environment
LEVERAGE: CINDER CITY · V10.4 R16 · Ashfield (M01-M08)

Replaces the single test cell with a full district: a connected street
network linking the 6 mission locations + filler buildings for visual
cohesion. Each location is a real building with facade + interior props
matching its mission's objectives.

Locations (coordinates in metres, Ashfield is ~120x120):
  - Warehouse home (M01/M03):        (-30, -30)  searchable room, boiler
  - Back alley + depot (M02):         (-15, -10)  alley, depot with window
  - Mags's workshop (M02/M04):        (  5, -25)  workshop, alarm
  - Ashfield diner (M05):             ( 25, -10)  diner + booth 4
  - Old tannery (M06/M07/M08):        ( 35,  30)  tannery + basement + arena
  - Filler buildings + street lights: around the network

Exports: leverage/assets/glb/ashfield_district.glb (new, larger)
Run: blender-5.2.0-linux-x64/blender --background --python build_ashfield_district.py
"""
import bpy, bmesh, math, os

OUT = "/home/z/my-project/leverage/assets/glb/ashfield_district.glb"

# ---------- clean scene ----------
bpy.ops.wm.read_factory_settings(use_empty=True)
scene = bpy.context.scene
scene.unit_settings.system = 'METRIC'
scene.unit_settings.length_unit = 'METERS'
for o in list(bpy.data.objects): bpy.data.objects.remove(o, do_unlink=True)

# ---------- materials ----------
def make_mat(name, base, rough=0.7, metal=0.0, emit=None, emit_str=2.0):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    bsdf = m.node_tree.nodes["Principled BSDF"]
    bsdf.inputs["Base Color"].default_value = (*base, 1.0)
    bsdf.inputs["Roughness"].default_value = rough
    bsdf.inputs["Metallic"].default_value = metal
    if emit is not None:
        bsdf.inputs["Emission Color"].default_value = (*emit, 1.0)
        bsdf.inputs["Emission Strength"].default_value = emit_str
    return m

MAT_GROUND    = make_mat("w_ground",    (0.10, 0.10, 0.12), 0.95)
MAT_STREET    = make_mat("w_street",    (0.05, 0.05, 0.06), 0.98)
MAT_PAVEMENT  = make_mat("w_pavement",  (0.28, 0.28, 0.30), 0.9)
MAT_WALL      = make_mat("w_wall_concrete", (0.55, 0.52, 0.48), 0.85)
MAT_BRICK     = make_mat("w_wall_brick",    (0.42, 0.20, 0.15), 0.88)
MAT_WOOD      = make_mat("w_wall_wood",     (0.32, 0.20, 0.12), 0.8)
MAT_ROOF      = make_mat("w_roof",      (0.15, 0.13, 0.11), 0.92)
MAT_WINDOW    = make_mat("w_window",    (0.04, 0.07, 0.11), 0.15, 0.0, emit=(0.45,0.6,0.75), emit_str=1.5)
MAT_WINDOW_WARM = make_mat("w_window_warm", (0.06, 0.05, 0.03), 0.15, 0.0, emit=(1.0,0.75,0.4), emit_str=2.0)
MAT_METAL     = make_mat("p_metal",     (0.40, 0.40, 0.42), 0.35, 0.85)
MAT_WOOD_DARK = make_mat("i_wood_dark", (0.20, 0.12, 0.07), 0.7)
MAT_FABRIC    = make_mat("i_fabric",    (0.18, 0.16, 0.20), 0.95)
MAT_LAMP      = make_mat("p_lamp",      (1.0, 0.85, 0.55), 0.2, 0.0, emit=(1.0,0.85,0.55), emit_str=6.0)
MAT_SIGN_NEON = make_mat("p_sign_neon", (0.9, 0.2, 0.3), 0.2, 0.0, emit=(1.0,0.25,0.35), emit_str=8.0)
MAT_GRASS     = make_mat("w_grass",     (0.16, 0.24, 0.14), 0.95)
MAT_DOOR      = make_mat("p_door",      (0.22, 0.14, 0.08), 0.7)

# ---------- helpers ----------
def add_box(name, loc, size, mat=None, parent=None, rot=None):
    bpy.ops.mesh.primitive_cube_add(size=1, location=loc)
    o = bpy.context.object
    o.name = name
    o.scale = size
    if rot: o.rotation_euler = rot
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    if mat: o.data.materials.append(mat)
    if parent: o.parent = parent
    return o

def add_empty(name, loc, parent=None):
    bpy.ops.object.empty_add(type='PLAIN_AXES', location=loc)
    o = bpy.context.object; o.name = name
    if parent: o.parent = parent
    return o

# ---------- ground + street network ----------
# Ashfield district: 120x120 ground plane
add_box("w_ground", (0, 0, -0.05), (120, 120, 0.1), MAT_GROUND)

# Main street (horizontal, east-west) — 8m wide
add_box("w_street_main", (0, 0, 0.01), (120, 8, 0.02), MAT_STREET)
# Lane (vertical, north-south) — 6m wide
add_box("w_street_lane", (0, 0, 0.01), (6, 120, 0.02), MAT_STREET)
# Secondary lane connecting tannery
add_box("w_street_lane2", (35, 15, 0.01), (6, 60, 0.02), MAT_STREET)

# Pavements along main street
add_box("w_pavement_n", (0,  5, 0.02), (120, 1.5, 0.04), MAT_PAVEMENT)
add_box("w_pavement_s", (0, -5, 0.02), (120, 1.5, 0.04), MAT_PAVEMENT)

# ---------- building factory: facade with window cutouts + door ----------
def make_building(name, loc, w, d, h, mat_wall, mat_roof=MAT_ROOF, windows=True, door=True, window_mat=MAT_WINDOW):
    """A building with a real facade: 4 walls (with window emissive panels), roof, optional door."""
    parent = add_empty(name, loc)
    # floor slab
    add_box(name + "_floor", (loc[0], loc[1], loc[2] + 0.05), (w, d, 0.1), MAT_GROUND, parent)
    # 4 walls (thin boxes) — leave gaps for windows/door by using multiple segments
    wall_t = 0.2
    # back wall
    add_box(name + "_wall_back", (loc[0], loc[1] - d/2, loc[2] + h/2), (w, wall_t, h), mat_wall, parent)
    # front wall: split into 3 segments to leave door gap
    if door:
        door_w = min(1.5, w * 0.25)
        seg_w = (w - door_w) / 2
        add_box(name + "_wall_front_l", (loc[0] - (door_w/2 + seg_w/2), loc[1] + d/2, loc[2] + h/2), (seg_w, wall_t, h), mat_wall, parent)
        add_box(name + "_wall_front_r", (loc[0] + (door_w/2 + seg_w/2), loc[1] + d/2, loc[2] + h/2), (seg_w, wall_t, h), mat_wall, parent)
        # lintel above door
        add_box(name + "_wall_front_lintel", (loc[0], loc[1] + d/2, loc[2] + h - 0.5), (door_w, wall_t, 1.0), mat_wall, parent)
        # door
        add_box(name + "_door", (loc[0], loc[1] + d/2, loc[2] + 1.1), (door_w - 0.05, 0.05, 2.2), MAT_DOOR, parent)
    else:
        add_box(name + "_wall_front", (loc[0], loc[1] + d/2, loc[2] + h/2), (w, wall_t, h), mat_wall, parent)
    # left + right walls
    add_box(name + "_wall_left",  (loc[0] - w/2, loc[1], loc[2] + h/2), (wall_t, d, h), mat_wall, parent)
    add_box(name + "_wall_right", (loc[0] + w/2, loc[1], loc[2] + h/2), (wall_t, d, h), mat_wall, parent)
    # roof
    add_box(name + "_roof", (loc[0], loc[1], loc[2] + h), (w + 0.3, d + 0.3, 0.2), mat_roof, parent)
    # windows (emissive panels set into the front wall, above door height)
    if windows:
        win_y = loc[1] + d/2 - 0.02
        win_h = min(1.2, h * 0.3)
        win_z = loc[2] + h - 1.5
        if w > 4:
            n_win = max(2, int(w / 2.5))
            for i in range(n_win):
                wx = loc[0] - w/2 + (i + 0.5) * (w / n_win)
                add_box(name + "_win_%d" % i, (wx, win_y, win_z), (0.9, 0.05, win_h), window_mat, parent)
    return parent

# ---------- LOCATION 1: Warehouse home (M01/M03) ----------
# Searchable room: drawers, clothing, phone charger, window latch, boiler
wh = make_building("loc_warehouse_home", (-30, -30, 0), 10, 8, 4.5, MAT_BRICK, windows=True, window_mat=MAT_WINDOW_WARM)
# interior: drawer unit
add_box("i_drawer_unit", (-31, -29, 0.6), (1.2, 0.5, 1.2), MAT_WOOD_DARK, wh)
add_box("i_drawer_open", (-31, -28.8, 0.6), (1.1, 0.4, 0.4), MAT_WOOD_DARK, wh)
# clothing pile
add_box("i_clothing_pile", (-29, -29, 0.15), (0.8, 0.8, 0.3), MAT_FABRIC, wh)
# phone charger (on a small table)
add_box("i_phone_table", (-30, -29.5, 0.5), (0.4, 0.4, 1.0), MAT_WOOD_DARK, wh)
add_box("i_phone_charger", (-30, -29.5, 1.05), (0.1, 0.15, 0.05), MAT_METAL, wh)
# window latch (on front wall)
add_box("i_window_latch", (-30, -25.8, 2.7), (0.3, 0.1, 0.1), MAT_METAL, wh)
# boiler (M03) — back room corner
add_box("i_boiler", (-33, -32, 1.2), (0.8, 0.8, 1.8), MAT_METAL, wh)
# room lamp (interior point light)
bpy.ops.object.light_add(type='POINT', location=(-30, -29, 2.5))
lamp = bpy.context.object; lamp.name = "i_room_lamp"
lamp.data.energy = 45; lamp.data.color = (1.0, 0.82, 0.55); lamp.data.shadow_soft_size = 0.4
lamp.parent = wh

# ---------- LOCATION 2: Back alley + Calloway's depot (M02) ----------
# Alley between warehouse and depot; depot has a window to observe through
depot = make_building("loc_calloway_depot", (-15, -10, 0), 8, 6, 3.5, MAT_WALL, windows=True)
# alley props: crates, dumpster
add_box("p_crate_a", (-22, -18, 0.6), (1.0, 1.0, 1.2), MAT_WOOD_DARK)
add_box("p_crate_b", (-20, -17, 0.5), (0.9, 0.9, 1.0), MAT_WOOD_DARK)
add_box("p_dumpster", (-18, -15, 1.0), (2.0, 1.2, 1.5), MAT_METAL)
# depot window (observation point — M02 obj_observe_collection)
add_box("i_depot_window", (-15, -7, 2.0), (1.5, 0.05, 1.2), MAT_WINDOW)

# ---------- LOCATION 3: Mags's workshop (M02/M04) ----------
# Workshop with front door + alarm (M04)
mags = make_building("loc_mags_workshop", (5, -25, 0), 8, 7, 3.8, MAT_WOOD, windows=True, window_mat=MAT_WINDOW_WARM)
# workshop props: workbench, tools
add_box("p_workbench", (6, -24, 0.5), (2.5, 0.8, 1.0), MAT_WOOD_DARK, mags)
add_box("p_toolbox", (5, -23, 0.5), (0.6, 0.4, 0.4), MAT_METAL, mags)
# alarm box (M04 — workshop alarm over Open Line)
add_box("i_alarm_box", (5, -21.5, 2.8), (0.3, 0.2, 0.4), MAT_METAL, mags)
# workshop light
bpy.ops.object.light_add(type='POINT', location=(5, -24, 3.2))
wl = bpy.context.object; wl.name = "i_workshop_lamp"
wl.data.energy = 30; wl.data.color = (1.0, 0.8, 0.5); wl.parent = mags

# ---------- LOCATION 4: Ashfield diner (M05) ----------
# Diner with neon sign + booth 4 inside
diner = make_building("loc_ashfield_diner", (25, -10, 0), 12, 8, 3.6, MAT_WALL, windows=True, window_mat=MAT_WINDOW_WARM)
# neon sign "DINER" on the front
add_box("p_diner_sign", (25, -5.9, 3.2), (3.0, 0.1, 0.5), MAT_SIGN_NEON, diner)
# diner light
bpy.ops.object.light_add(type='POINT', location=(25, -8, 3.0))
dl = bpy.context.object; dl.name = "i_diner_lamp"
dl.data.energy = 35; dl.data.color = (1.0, 0.85, 0.6); dl.parent = diner
# booth 4 marker (interior) — M05 obj_find_booth_4
add_box("i_booth4", (24, -11, 0.45), (2.0, 1.2, 0.1), MAT_WOOD_DARK, diner)
add_box("i_booth4_seat", (23, -11, 0.8), (0.4, 1.0, 0.8), MAT_FABRIC, diner)

# ---------- LOCATION 5: Old tannery (M06/M07/M08) ----------
# Large industrial building: main floor (arena), basement (M07), east edge of Ashfield
tannery = make_building("loc_old_tannery", (35, 30, 0), 16, 12, 6.0, MAT_BRICK, windows=True)
# tannery is taller — add a roof structure
add_box("p_tannery_roof_apt", (35, 30, 6.1), (16, 12, 1.0), MAT_ROOF, tannery)
# arena floor marker (M08 boss fight location)
add_box("i_arena_floor", (35, 30, 0.05), (10, 8, 0.02), MAT_WOOD_DARK, tannery)
# basement entrance (M07) — trapdoor
add_box("i_basement_trapdoor", (37, 28, 0.15), (1.5, 1.5, 0.1), MAT_WOOD_DARK, tannery)
# chair (M07 — Diego tied to a chair)
add_box("i_chair", (37, 27, 0.45), (0.6, 0.6, 0.9), MAT_WOOD_DARK, tannery)
# tannery lights (industrial, harsh)
bpy.ops.object.light_add(type='POINT', location=(35, 30, 5.5))
tl = bpy.context.object; tl.name = "i_tannery_lamp"
tl.data.energy = 60; tl.data.color = (0.9, 0.9, 0.85); tl.parent = tannery
bpy.ops.object.light_add(type='POINT', location=(35, 34, 5.5))
tl2 = bpy.context.object; tl2.name = "i_tannery_lamp2"
tl2.data.energy = 50; tl2.data.color = (0.85, 0.8, 0.75); tl2.parent = tannery

# ---------- FILLER BUILDINGS (visual cohesion, not mission-critical) ----------
# A row of terraced houses along the north pavement
for i in range(6):
    x = -40 + i * 14
    make_building("filler_house_%d" % i, (x, 20, 0), 8, 8, 4.0, MAT_BRICK if i % 2 == 0 else MAT_WALL, windows=True)
# Shops along the south side
for i in range(5):
    x = -20 + i * 16
    make_building("filler_shop_%d" % i, (x, -20, 0), 10, 6, 3.5, MAT_WALL, windows=True, window_mat=MAT_WINDOW_WARM)

# ---------- STREET LIGHTS ----------
def add_street_light(name, loc):
    # pole
    add_box(name + "_pole", (loc[0], loc[1], 2.5), (0.15, 0.15, 5.0), MAT_METAL)
    # arm
    add_box(name + "_arm", (loc[0], loc[1] + 0.5, 4.8), (0.1, 1.0, 0.1), MAT_METAL)
    # lamp head (emissive)
    add_box(name + "_head", (loc[0], loc[1] + 1.0, 4.7), (0.4, 0.4, 0.2), MAT_LAMP)
    # actual point light
    bpy.ops.object.light_add(type='POINT', location=(loc[0], loc[1] + 1.0, 4.5))
    sl = bpy.context.object; sl.name = name + "_light"
    sl.data.energy = 25; sl.data.color = (1.0, 0.8, 0.5); sl.data.shadow_soft_size = 0.3

add_street_light("sl_main_w", (-40, 0))
add_street_light("sl_main_e", (40, 0))
add_street_light("sl_main_mid", (0, 0))
add_street_light("sl_lane_n", (0, 40))
add_street_light("sl_lane_s", (0, -40))
add_street_light("sl_tannery", (35, 22))
add_street_light("sl_diner", (25, -3))
add_street_light("sl_workshop", (5, -18))
add_street_light("sl_depot", (-15, -3))

# ---------- VEGETATION (a few trees in yard areas) ----------
def add_tree(name, loc):
    add_box(name + "_trunk", (loc[0], loc[1], 1.0), (0.3, 0.3, 2.0), MAT_WOOD_DARK)
    add_box(name + "_canopy", (loc[0], loc[1], 2.8), (2.0, 2.0, 2.0), MAT_GRASS)

add_tree("tree_yard_1", (-40, -35))
add_tree("tree_yard_2", (-20, -38))
add_tree("tree_lane_n", (8, 35))
add_tree("tree_lane_s", (-12, -35))

# ---------- world lighting (overcast dusk — Ashfield's signature) ----------
bpy.ops.object.light_add(type='SUN', location=(20, -20, 30))
sun = bpy.context.object; sun.name = "w_sun_dusk"
sun.data.energy = 1.5
sun.data.color = (0.85, 0.78, 0.70)
sun.rotation_euler = (math.radians(55), math.radians(10), math.radians(35))

bpy.ops.object.light_add(type='AREA', location=(0, 0, 25))
amb = bpy.context.object; amb.name = "w_ambient"
amb.data.energy = 80; amb.data.size = 50

# ---------- world environment ----------
world = bpy.data.worlds.new("w_world")
scene.world = world
world.use_nodes = True
bg = world.node_tree.nodes["Background"]
bg.inputs["Color"].default_value = (0.04, 0.05, 0.07, 1.0)
bg.inputs["Strength"].default_value = 0.7

# ---------- export GLB ----------
os.makedirs(os.path.dirname(OUT), exist_ok=True)
bpy.ops.object.select_all(action='DESELECT')
for o in scene.objects:
    if o.type in ('MESH', 'LIGHT'):
        o.select_set(True)
bpy.ops.export_scene.gltf(filepath=OUT, export_format='GLB', use_selection=True,
                          export_apply=True, export_yup=True, export_lights=True)
print("EXPORT_OK", OUT)
print("Total objects:", len(scene.objects))
