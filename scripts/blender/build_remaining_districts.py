"""
build_remaining_districts.py — R20: author Harbor Row, Neon Mile, Hollows,
Foundry, Crown Square district GLBs.
LEVERAGE: CINDER CITY · V10.4 R20

Each district gets its own GLB with a distinct visual identity:
  HARBOR_ROW  — docks, containers, piers, warehouse, admin building, ship
  NEON_MILE   — clubs, neon signs, side-street loan office, back alleys
  HOLLOWS     — mission church, tenement block, shelter-prison, drainage
  FOUNDRY     — main gate, union hall, canteen, catwalk, basement, arena
  CROWN_SQUARE— fundraiser estate, municipal building, plaza, penthouse, metro

Run: blender-5.2.0-linux-x64/blender --background --python build_remaining_districts.py
"""
import bpy, math, os

OUT_DIR = "/home/z/my-project/leverage/assets/glb"

bpy.ops.wm.read_factory_settings(use_empty=True)
scene = bpy.context.scene
scene.unit_settings.system = 'METRIC'
scene.unit_settings.length_unit = 'METERS'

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

# Shared materials
MAT_GROUND    = make_mat("w_ground",    (0.10, 0.10, 0.12), 0.95)
MAT_STREET    = make_mat("w_street",    (0.05, 0.05, 0.06), 0.98)
MAT_PAVEMENT  = make_mat("w_pavement",  (0.28, 0.28, 0.30), 0.9)
MAT_WALL      = make_mat("w_wall_concrete", (0.55, 0.52, 0.48), 0.85)
MAT_BRICK     = make_mat("w_wall_brick",    (0.42, 0.20, 0.15), 0.88)
MAT_WOOD      = make_mat("w_wall_wood",     (0.32, 0.20, 0.12), 0.8)
MAT_ROOF      = make_mat("w_roof",      (0.15, 0.13, 0.11), 0.92)
MAT_METAL     = make_mat("p_metal",     (0.40, 0.40, 0.42), 0.35, 0.85)
MAT_WOOD_DARK = make_mat("i_wood_dark", (0.20, 0.12, 0.07), 0.7)
MAT_WINDOW    = make_mat("w_window",    (0.04, 0.07, 0.11), 0.15, 0.0, emit=(0.45,0.6,0.75), emit_str=1.5)
MAT_WINDOW_WARM = make_mat("w_window_warm", (0.06, 0.05, 0.03), 0.15, 0.0, emit=(1.0,0.75,0.4), emit_str=2.0)
MAT_LAMP      = make_mat("p_lamp",      (1.0, 0.85, 0.55), 0.2, 0.0, emit=(1.0,0.85,0.55), emit_str=6.0)
MAT_GRASS     = make_mat("w_grass",     (0.16, 0.24, 0.14), 0.95)
MAT_DOOR      = make_mat("p_door",      (0.22, 0.14, 0.08), 0.7)
# District-specific
MAT_CONTAINER = make_mat("p_container", (0.20, 0.35, 0.55), 0.6, 0.3)
MAT_CONTAINER_R = make_mat("p_container_r", (0.55, 0.25, 0.20), 0.6, 0.3)
MAT_NEON_PINK = make_mat("p_neon_pink", (1.0, 0.2, 0.5), 0.2, 0.0, emit=(1.0,0.2,0.5), emit_str=10.0)
MAT_NEON_CYAN = make_mat("p_neon_cyan", (0.2, 0.9, 1.0), 0.2, 0.0, emit=(0.2,0.9,1.0), emit_str=10.0)
MAT_NEON_GOLD = make_mat("p_neon_gold", (1.0, 0.85, 0.2), 0.2, 0.0, emit=(1.0,0.85,0.2), emit_str=10.0)
MAT_STONE     = make_mat("w_stone",     (0.45, 0.43, 0.40), 0.9)
MAT_MARBLE    = make_mat("w_marble",    (0.85, 0.83, 0.80), 0.3)
MAT_RUST      = make_mat("p_rust",      (0.35, 0.18, 0.10), 0.8)
MAT_WATER     = make_mat("w_water",     (0.05, 0.12, 0.18), 0.1, 0.0, emit=(0.1,0.2,0.3), emit_str=0.5)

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

def make_building(name, loc, w, d, h, mat_wall, mat_roof=MAT_ROOF, windows=True, door=True, window_mat=MAT_WINDOW):
    parent = add_empty(name, loc)
    add_box(name + "_floor", (loc[0], loc[1], loc[2] + 0.05), (w, d, 0.1), MAT_GROUND, parent)
    wall_t = 0.2
    add_box(name + "_wall_back", (loc[0], loc[1] - d/2, loc[2] + h/2), (w, wall_t, h), mat_wall, parent)
    if door:
        door_w = min(1.5, w * 0.25)
        seg_w = (w - door_w) / 2
        add_box(name + "_wall_front_l", (loc[0] - (door_w/2 + seg_w/2), loc[1] + d/2, loc[2] + h/2), (seg_w, wall_t, h), mat_wall, parent)
        add_box(name + "_wall_front_r", (loc[0] + (door_w/2 + seg_w/2), loc[1] + d/2, loc[2] + h/2), (seg_w, wall_t, h), mat_wall, parent)
        add_box(name + "_wall_front_lintel", (loc[0], loc[1] + d/2, loc[2] + h - 0.5), (door_w, wall_t, 1.0), mat_wall, parent)
        add_box(name + "_door", (loc[0], loc[1] + d/2, loc[2] + 1.1), (door_w - 0.05, 0.05, 2.2), MAT_DOOR, parent)
    else:
        add_box(name + "_wall_front", (loc[0], loc[1] + d/2, loc[2] + h/2), (w, wall_t, h), mat_wall, parent)
    add_box(name + "_wall_left",  (loc[0] - w/2, loc[1], loc[2] + h/2), (wall_t, d, h), mat_wall, parent)
    add_box(name + "_wall_right", (loc[0] + w/2, loc[1], loc[2] + h/2), (wall_t, d, h), mat_wall, parent)
    add_box(name + "_roof", (loc[0], loc[1], loc[2] + h), (w + 0.3, d + 0.3, 0.2), mat_roof, parent)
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

def add_street_light(name, loc, mat_lamp=MAT_LAMP, color=(1.0,0.8,0.5)):
    add_box(name + "_pole", (loc[0], loc[1], 2.5), (0.15, 0.15, 5.0), MAT_METAL)
    add_box(name + "_arm", (loc[0], loc[1] + 0.5, 4.8), (0.1, 1.0, 0.1), MAT_METAL)
    add_box(name + "_head", (loc[0], loc[1] + 1.0, 4.7), (0.4, 0.4, 0.2), mat_lamp)
    bpy.ops.object.light_add(type='POINT', location=(loc[0], loc[1] + 1.0, 4.5))
    sl = bpy.context.object; sl.name = name + "_light"
    sl.data.energy = 25; sl.data.color = color; sl.data.shadow_soft_size = 0.3

def add_world_lighting(sun_color, sun_energy=1.5, amb_energy=80, bg_color=(0.04,0.05,0.07), bg_str=0.7):
    bpy.ops.object.light_add(type='SUN', location=(20, -20, 30))
    sun = bpy.context.object; sun.name = "w_sun"
    sun.data.energy = sun_energy; sun.data.color = sun_color
    sun.rotation_euler = (math.radians(55), math.radians(10), math.radians(35))
    bpy.ops.object.light_add(type='AREA', location=(0, 0, 25))
    amb = bpy.context.object; amb.name = "w_ambient"
    amb.data.energy = amb_energy; amb.data.size = 50
    world = bpy.data.worlds.new("w_world")
    scene.world = world
    world.use_nodes = True
    bg = world.node_tree.nodes["Background"]
    bg.inputs["Color"].default_value = (*bg_color, 1.0)
    bg.inputs["Strength"].default_value = bg_str

def export_glb(name, out_path):
    bpy.ops.object.select_all(action='DESELECT')
    for o in scene.objects:
        if o.type in ('MESH', 'LIGHT'):
            o.select_set(True)
    bpy.ops.export_scene.gltf(filepath=out_path, export_format='GLB', use_selection=True,
                              export_apply=True, export_yup=True, export_lights=True)
    print("EXPORT_OK", out_path, "objects:", len(scene.objects))

def clear_scene():
    for o in list(bpy.data.objects): bpy.data.objects.remove(o, do_unlink=True)
    # NOTE: do NOT remove materials — the module-level MAT_* references would
    # become stale. Objects are removed; materials persist (cheap, safe).

# Material registry — recreated if needed. The module-level MAT_* are created
# once at import; clear_scene() does not touch them, so they stay valid.
def ensure_materials():
    if "w_ground" not in bpy.data.materials:
        # re-run the module-level make_mat calls by reloading globals
        import importlib, types
        g = globals()
        g["MAT_GROUND"]    = make_mat("w_ground",    (0.10, 0.10, 0.12), 0.95)
        g["MAT_STREET"]    = make_mat("w_street",    (0.05, 0.05, 0.06), 0.98)
        # (other materials already created at module load; only recreate if cleared)


# ============================================================
# HARBOR ROW — docks, containers, piers, warehouse, admin, ship
# ============================================================
def build_harbor_row():
    clear_scene()
    add_box("w_ground", (0, 0, -0.05), (120, 120, 0.1), MAT_GROUND)
    # water on the east edge
    add_box("w_water", (55, 0, -0.1), (30, 120, 0.05), MAT_WATER)
    # main dock street
    add_box("w_street_main", (0, 0, 0.01), (120, 8, 0.02), MAT_STREET)
    add_box("w_pavement_n", (0,  5, 0.02), (120, 1.5, 0.04), MAT_PAVEMENT)
    add_box("w_pavement_s", (0, -5, 0.02), (120, 1.5, 0.04), MAT_PAVEMENT)
    # dock office (M09 meet Salim)
    make_building("loc_dock_office", (-20, -15, 0), 10, 8, 4.0, MAT_WALL, windows=True, window_mat=MAT_WINDOW_WARM)
    # container yard (M10, M15) — rows of containers
    for i in range(8):
        x = -10 + (i % 4) * 3
        y = -20 + (i // 4) * 3
        mat = MAT_CONTAINER if i % 2 == 0 else MAT_CONTAINER_R
        add_box("p_container_%d" % i, (x, y, 1.3), (2.4, 6.0, 2.5), mat)
    # pier 7 warehouse (M10)
    make_building("loc_pier7_warehouse", (10, -20, 0), 12, 10, 5.0, MAT_METAL, windows=False, door=True)
    # dockside bar (M11 Brandt's Tab)
    make_building("loc_brandts_bar", (25, -15, 0), 10, 8, 4.0, MAT_BRICK, windows=True, window_mat=MAT_WINDOW_WARM)
    add_box("p_bar_sign", (25, -10.9, 3.5), (3.0, 0.1, 0.5), MAT_NEON_GOLD)
    # pier 9 cold storage (M12)
    make_building("loc_pier9_coldstorage", (35, -20, 0), 12, 10, 5.5, MAT_METAL, windows=False, door=True)
    # switch's safehouse (M13)
    make_building("loc_switch_safehouse", (-35, 10, 0), 8, 7, 3.8, MAT_WOOD, windows=True)
    # admin building — Captain's office (M14, M16)
    make_building("loc_admin_building", (15, 15, 0), 14, 10, 6.0, MAT_STONE, windows=True)
    # Captain's ship at anchor (M16) — a hull shape on the water
    add_box("loc_captain_ship_hull", (55, 0, 0.5), (16, 5, 3.0), MAT_RUST)
    add_box("loc_captain_ship_deck", (55, 0, 2.2), (14, 4, 0.3), MAT_WOOD_DARK)
    add_box("loc_captain_ship_bridge", (58, 0, 4.0), (4, 4, 3.0), MAT_METAL)
    # street lights
    for loc in [(-30,0),(0,0),(30,0),(-20,-8),(25,-8),(15,8)]:
        add_street_light("sl_hr_%d" % int(loc[0]), loc)
    add_world_lighting((0.6, 0.7, 0.8), sun_energy=1.0, bg_color=(0.03,0.05,0.08))  # harbor = cold blue
    export_glb("harbor_row", f"{OUT_DIR}/harbor_row_district.glb")

# ============================================================
# NEON MILE — clubs, neon signs, loan office, back alleys
# ============================================================
def build_neon_mile():
    clear_scene()
    add_box("w_ground", (0, 0, -0.05), (120, 120, 0.1), MAT_GROUND)
    add_box("w_street_main", (0, 0, 0.01), (120, 10, 0.02), MAT_STREET)  # wider main strip
    add_box("w_pavement_n", (0,  6, 0.02), (120, 2.0, 0.04), MAT_PAVEMENT)
    add_box("w_pavement_s", (0, -6, 0.02), (120, 2.0, 0.04), MAT_PAVEMENT)
    # Club 88 (M17, M19, M21)
    club88 = make_building("loc_club88", (-20, -12, 0), 14, 12, 6.0, MAT_WALL, windows=True, window_mat=MAT_NEON_CYAN)
    add_box("p_club88_sign", (-20, -5.9, 5.0), (5.0, 0.1, 1.0), MAT_NEON_CYAN)
    # The Lana Star club (M18, M23)
    lana = make_building("loc_lana_star", (0, -12, 0), 16, 12, 7.0, MAT_WALL, windows=True, window_mat=MAT_NEON_PINK)
    add_box("p_lana_sign", (0, -5.9, 6.0), (6.0, 0.1, 1.2), MAT_NEON_PINK)
    # Club Euphoria (M22, M24)
    euphoria = make_building("loc_club_euphoria", (25, -12, 0), 14, 12, 6.5, MAT_WALL, windows=True, window_mat=MAT_NEON_GOLD)
    add_box("p_euphoria_sign", (25, -5.9, 5.5), (5.0, 0.1, 1.0), MAT_NEON_GOLD)
    # Mr Kim's loan office (M20) — side street
    make_building("loc_kim_loan_office", (-35, 12, 0), 8, 7, 3.8, MAT_BRICK, windows=True)
    # back alley props
    add_box("p_dumpster_nm", (-10, -6, 1.0), (2.0, 1.2, 1.5), MAT_METAL)
    add_box("p_crate_nm", (10, -6, 0.6), (1.0, 1.0, 1.2), MAT_WOOD_DARK)
    # filler shops
    for i in range(4):
        x = -40 + i * 22
        make_building("filler_shop_nm_%d" % i, (x, 15, 0), 10, 8, 4.0, MAT_WALL, windows=True, window_mat=MAT_NEON_PINK if i%2 else MAT_NEON_CYAN)
    # street lights (neon-tinted)
    for loc in [(-30,0),(-10,0),(10,0),(30,0)]:
        add_street_light("sl_nm_%d" % int(loc[0]+50), loc, mat_lamp=MAT_NEON_PINK, color=(1.0,0.3,0.6))
    add_world_lighting((0.5, 0.3, 0.6), sun_energy=0.8, bg_color=(0.05,0.03,0.06))  # neon = purple
    export_glb("neon_mile", f"{OUT_DIR}/neon_mile_district.glb")

# ============================================================
# HOLLOWS — mission church, tenement, shelter-prison, drainage
# ============================================================
def build_hollows():
    clear_scene()
    add_box("w_ground", (0, 0, -0.05), (120, 120, 0.1), MAT_GROUND)
    add_box("w_street_main", (0, 0, 0.01), (120, 7, 0.02), MAT_STREET)
    add_box("w_pavement_n", (0,  4.5, 0.02), (120, 1.5, 0.04), MAT_PAVEMENT)
    add_box("w_pavement_s", (0, -4.5, 0.02), (120, 1.5, 0.04), MAT_PAVEMENT)
    # mission church (M25, M29)
    church = make_building("loc_mission_church", (-25, -15, 0), 14, 10, 7.0, MAT_STONE, windows=True, window_mat=MAT_WINDOW_WARM)
    add_box("p_church_steeple", (-25, -15, 8.0), (2.0, 2.0, 4.0), MAT_STONE, church)
    # tenement block — Sook's apartment (M26, M31)
    make_building("loc_tenement_sook", (5, -18, 0), 16, 10, 8.0, MAT_BRICK, windows=True)
    # Hali's shelter-prison (M27, M32)
    make_building("loc_hali_shelter", (30, -15, 0), 14, 12, 6.0, MAT_WALL, windows=True, window_mat=MAT_WINDOW)
    # drainage channel (M28)
    add_box("w_drainage", (-10, 10, 0.0), (30, 4, 0.5), MAT_WATER)
    add_box("w_drainage_wall_l", (-10, 12, 1.0), (30, 0.3, 2.0), MAT_CONCRETE := MAT_WALL)
    add_box("w_drainage_wall_r", (-10, 8, 1.0), (30, 0.3, 2.0), MAT_CONCRETE)
    # Hollows Pit (M30) — underground fighting ring entrance
    make_building("loc_hollows_pit", (20, 15, 0), 12, 10, 4.5, MAT_BRICK, windows=False, door=True)
    add_box("p_pit_trapdoor", (20, 15, 0.15), (1.5, 1.5, 0.1), MAT_WOOD_DARK)
    # backstreet props
    add_box("p_pile_debris", (-15, 5, 0.5), (2.0, 2.0, 1.0), MAT_WOOD_DARK)
    add_box("p_barrel", (15, 5, 0.6), (0.6, 0.6, 1.2), MAT_METAL)
    # filler tenements
    for i in range(3):
        x = -35 + i * 18
        make_building("filler_tenement_%d" % i, (x, 18, 0), 12, 10, 7.0, MAT_BRICK, windows=True)
    # street lights (fewer, flickering feel)
    for loc in [(-20,0),(0,0),(20,0)]:
        add_street_light("sl_ho_%d" % int(loc[0]+50), loc, mat_lamp=MAT_WINDOW_WARM, color=(0.9,0.7,0.4))
    add_world_lighting((0.4, 0.4, 0.35), sun_energy=0.7, bg_color=(0.04,0.04,0.03))  # hollows = dim brown
    export_glb("hollows", f"{OUT_DIR}/hollows_district.glb")

# ============================================================
# FOUNDRY — main gate, union hall, canteen, catwalk, basement, arena
# ============================================================
def build_foundry():
    clear_scene()
    add_box("w_ground", (0, 0, -0.05), (120, 120, 0.1), MAT_GROUND)
    add_box("w_street_main", (0, 0, 0.01), (120, 8, 0.02), MAT_STREET)
    add_box("w_pavement_n", (0,  5, 0.02), (120, 1.5, 0.04), MAT_PAVEMENT)
    add_box("w_pavement_s", (0, -5, 0.02), (120, 1.5, 0.04), MAT_PAVEMENT)
    # main gate (M33)
    make_building("loc_foundry_gate", (-30, -15, 0), 10, 8, 5.0, MAT_METAL, windows=False, door=True)
    add_box("p_gate_barrier", (-30, -11, 1.5), (8, 0.3, 3.0), MAT_RUST)
    # union hall (M33, M36, M39)
    make_building("loc_union_hall", (-10, -18, 0), 14, 10, 5.5, MAT_BRICK, windows=True)
    # foundry main building (M34, M37, M38, M40)
    foundry = make_building("loc_foundry_main", (15, -18, 0), 20, 16, 9.0, MAT_METAL, windows=True, window_mat=MAT_WINDOW)
    # catwalk high above main floor (M38 — THE BETRAYAL)
    add_box("i_catwalk", (15, -18, 7.5), (12, 1.5, 0.2), MAT_METAL, foundry)
    add_box("i_catwalk_rail_l", (15, -18.8, 8.5), (12, 0.1, 1.0), MAT_METAL, foundry)
    add_box("i_catwalk_rail_r", (15, -17.2, 8.5), (12, 0.1, 1.0), MAT_METAL, foundry)
    # basement engineering lab (M34) + boss arena (M40)
    add_box("i_basement_stairs", (20, -22, 0.0), (2.0, 3.0, 0.2), MAT_METAL, foundry)
    # canteen (M35)
    make_building("loc_canteen", (-30, 12, 0), 10, 8, 4.0, MAT_WALL, windows=True, window_mat=MAT_WINDOW_WARM)
    # industrial props: pipes, furnace
    add_box("p_furnace", (20, -15, 2.0), (3.0, 3.0, 4.0), MAT_RUST, foundry)
    add_box("p_pipe_h", (10, -12, 5.0), (12, 0.4, 0.4), MAT_METAL)
    add_box("p_pipe_v", (10, -12, 3.0), (0.4, 0.4, 4.0), MAT_METAL)
    # street lights (industrial sodium)
    for loc in [(-20,0),(0,0),(20,0),(-10,-8),(15,-8)]:
        add_street_light("sl_fo_%d" % int(loc[0]+50), loc, mat_lamp=MAT_NEON_GOLD, color=(1.0,0.8,0.3))
    add_world_lighting((0.6, 0.5, 0.4), sun_energy=1.0, bg_color=(0.06,0.04,0.03))  # foundry = orange-brown
    export_glb("foundry", f"{OUT_DIR}/foundry_district.glb")

# ============================================================
# CROWN SQUARE — estate, municipal, plaza, penthouse, metro
# ============================================================
def build_crown_square():
    clear_scene()
    add_box("w_ground", (0, 0, -0.05), (120, 120, 0.1), MAT_GROUND)
    # main plaza (M43)
    add_box("w_plaza", (0, 0, 0.01), (40, 40, 0.02), MAT_MARBLE)
    add_box("w_street_main", (0, 30, 0.01), (120, 8, 0.02), MAT_STREET)
    add_box("w_street_cross", (30, 0, 0.01), (8, 120, 0.02), MAT_STREET)
    # Holloway estate / fundraiser venue (M41)
    make_building("loc_holloway_estate", (-30, -20, 0), 18, 14, 8.0, MAT_MARBLE, windows=True, window_mat=MAT_WINDOW_WARM)
    add_box("p_estate_columns_l", (-34, -13, 4.0), (1.0, 1.0, 8.0), MAT_MARBLE)
    add_box("p_estate_columns_r", (-26, -13, 4.0), (1.0, 1.0, 8.0), MAT_MARBLE)
    # municipal building — Rhee's office (M42)
    make_building("loc_municipal_building", (25, -20, 0), 16, 12, 9.0, MAT_STONE, windows=True)
    # Marcus's safehouse (M44, M47)
    make_building("loc_safehouse_crown", (-35, 15, 0), 8, 7, 4.0, MAT_BRICK, windows=True)
    # Vane's penthouse (M45, M48) — tall, on top of an old bank
    vane = make_building("loc_vane_penthouse", (30, 15, 0), 14, 12, 18.0, MAT_STONE, windows=True, window_mat=MAT_WINDOW_WARM)
    add_box("p_vane_sign", (30, 20.9, 16.0), (4.0, 0.1, 1.0), MAT_NEON_GOLD, vane)
    # Theo's apartment (M46)
    make_building("loc_theo_apartment", (-15, 20, 0), 10, 8, 6.0, MAT_BRICK, windows=True, window_mat=MAT_WINDOW_WARM)
    # metro entrance (M48 Theo finale)
    add_box("loc_metro_entrance", (0, -20, 0.0), (6, 4, 3.0), MAT_METAL)
    add_box("p_metro_stairs", (0, -22, 0.0), (4, 3, 0.2), MAT_METAL)
    add_box("p_metro_sign", (0, -17.9, 2.5), (4.0, 0.1, 0.8), MAT_NEON_CYAN)
    # plaza fountain
    add_box("p_fountain_base", (0, 0, 0.1), (4, 4, 0.6), MAT_MARBLE)
    add_box("p_fountain_water", (0, 0, 0.7), (3.5, 3.5, 0.1), MAT_WATER)
    # street lights (elegant warm)
    for loc in [(-20,10),(20,10),(-20,-10),(20,-10),(0,25),(0,-25)]:
        add_street_light("sl_cs_%d_%d" % (int(loc[0]),int(loc[1])), loc, mat_lamp=MAT_WINDOW_WARM, color=(1.0,0.85,0.6))
    add_world_lighting((0.7, 0.65, 0.55), sun_energy=1.3, bg_color=(0.05,0.05,0.06))  # crown = warm grey
    export_glb("crown_square", f"{OUT_DIR}/crown_square_district.glb")

# ---------- build all 5 ----------
build_harbor_row()
build_neon_mile()
build_hollows()
build_foundry()
build_crown_square()

print("ALL 5 DISTRICTS BUILT")
