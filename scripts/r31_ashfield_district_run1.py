"""
r31_ashfield_district_run1.py — Ashfield district run 1: street block + building exteriors
LEVERAGE: CINDER CITY · §9.1 district production (7-run discipline, run 1/7)

Ashfield backstreets connecting mission locations:
  - Street block (asphalt PBR, kerbs, sidewalks, lane markings)
  - Warehouse home (exists: warehouse_playable.glb — placed here)
  - Calloway's depot exterior (brick PBR)
  - Mags's workshop exterior (concrete PBR + metal door)
  - Ashfield diner exterior (brick + neon sign)
  - Old tannery exterior (brick, large doors)
  - Back alley (asphalt, narrow)
  - Streetlights + utility poles

Uses 5 CC0 PBR sets (asphalt, concrete, brick, wood, metal) from Poly Haven.
Run 1 of 7: street + building exteriors. Later runs add interiors, NPCs, traffic.

Run: blender --background --python r31_ashfield_district_run1.py
"""
import bpy, bmesh, math, os

PBR = "/home/z/my-project/leverage/assets/pbr"
OUT_GLB = "/home/z/my-project/leverage/assets/models/ashfield_district_run1.glb"

# clean
bpy.ops.wm.read_factory_settings(use_empty=True)
scene = bpy.context.scene
scene.unit_settings.system = 'METRIC'
scene.unit_settings.length_unit = 'METERS'
for o in list(bpy.data.objects): bpy.data.objects.remove(o, do_unlink=True)
for m in list(bpy.data.materials): bpy.data.materials.remove(m, do_unlink=True)
for img in list(bpy.data.images): bpy.data.images.remove(img, do_unlink=True)

def load_tex(dirpath, name):
    path = os.path.join(dirpath, name)
    if not os.path.exists(path): return None
    img = bpy.data.images.load(path)
    img.colorspace_settings.name = 'Non-Color' if 'nor' in name.lower() else 'sRGB'
    return img

def make_pbr(name, base_dir, albedo="Diffuse.jpg", normal="nor_gl.jpg", rough="Rough.jpg", ao="AO.jpg", normal_strength=0.6, rough_scale=1.0, base_color=None):
    mat = bpy.data.materials.new(name)
    mat.use_nodes = True
    nt = mat.node_tree
    for n in list(nt.nodes): nt.nodes.remove(n)
    output = nt.nodes.new("ShaderNodeOutputMaterial"); output.location = (600, 0)
    bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled"); bsdf.location = (300, 0)
    bsdf.inputs["Roughness"].default_value = 0.85
    a = load_tex(base_dir, albedo); n_ = load_tex(base_dir, normal); r = load_tex(base_dir, rough); ao_ = load_tex(base_dir, ao)
    color_node = nt.nodes.new("ShaderNodeRGB")
    color_node.outputs["Color"].default_value = (*base_color, 1.0) if base_color else (1,1,1,1)
    color_node.location = (-400, 400)
    if a:
        t = nt.nodes.new("ShaderNodeTexImage"); t.image = a; t.location = (-400, 200)
        mix = nt.nodes.new("ShaderNodeMixRGB"); mix.blend_type = 'MULTIPLY'; mix.inputs["Fac"].default_value = 0.3 if base_color else 0.0; mix.location = (-100, 100)
        nt.links.new(t.outputs["Color"], mix.inputs["Color1"])
        nt.links.new(color_node.outputs["Color"], mix.inputs["Color2"])
        nt.links.new(mix.outputs["Color"], bsdf.inputs["Base Color"])
    else:
        nt.links.new(color_node.outputs["Color"], bsdf.inputs["Base Color"])
    if r:
        tr = nt.nodes.new("ShaderNodeTexImage"); tr.image = r; tr.location = (-400, -300)
        nt.links.new(tr.outputs["Color"], bsdf.inputs["Roughness"])
    if n_:
        tn = nt.nodes.new("ShaderNodeTexImage"); tn.image = n_; tn.location = (-400, -500)
        nm = nt.nodes.new("ShaderNodeNormalMap"); nm.inputs["Strength"].default_value = normal_strength; nm.location = (-100, -500)
        nt.links.new(tn.outputs["Color"], nm.inputs["Color"])
        nt.links.new(nm.outputs["Normal"], bsdf.inputs["Normal"])
    nt.links.new(bsdf.outputs["BSDF"], output.inputs["Surface"])
    return mat

MAT_ASPHALT = make_pbr("M_Asphalt", os.path.join(PBR,"asphalt"), "albedo.jpg","normal_gl.jpg","roughness.jpg","ao.jpg", 0.7)
MAT_BRICK = make_pbr("M_Brick", os.path.join(PBR,"brick_crosswalk"), normal_strength=0.5)
MAT_CONCRETE = make_pbr("M_Concrete", os.path.join(PBR,"concrete"), normal_strength=0.5)
MAT_WOOD = make_pbr("M_Wood", os.path.join(PBR,"wood_planks"), normal_strength=0.7)
MAT_METAL = make_pbr("M_Metal", os.path.join(PBR,"metal_plate"), rough_scale=0.6, normal_strength=0.4, base_color=(0.4,0.4,0.45))

def plain(name, color, rough=0.7, metal=0.0, emit=None, emit_str=3.0):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    bsdf = m.node_tree.nodes["Principled BSDF"]
    bsdf.inputs["Base Color"].default_value = (*color, 1.0)
    bsdf.inputs["Roughness"].default_value = rough
    bsdf.inputs["Metallic"].default_value = metal
    if emit:
        bsdf.inputs["Emission Color"].default_value = (*emit, 1.0)
        bsdf.inputs["Emission Strength"].default_value = emit_str
    return m

MAT_ROOF = plain("M_Roof", (0.15,0.13,0.11), 0.92)
MAT_GLASS = plain("M_Glass", (0.4,0.5,0.6), 0.1, 0.0, emit=(0.4,0.55,0.7), emit_str=0.5)
MAT_NEON = plain("M_Neon", (1.0,0.3,0.2), 0.2, 0.0, emit=(1.0,0.3,0.2), emit_str=8.0)
MAT_SIGN = plain("M_Sign", (0.9,0.85,0.7), 0.4)
MAT_DARK_METAL = plain("M_DarkMetal", (0.2,0.2,0.22), 0.4, 0.8)
MAT_LAMP = plain("M_Lamp", (1.0,0.85,0.55), 0.2, 0.0, emit=(1.0,0.85,0.55), emit_str=6.0)

def add_box(name, loc, size, mat=None, rot=None, uv_tile=(1,1)):
    bpy.ops.mesh.primitive_cube_add(size=1, location=loc)
    o = bpy.context.object; o.name = name; o.scale = size
    if rot: o.rotation_euler = rot
    bpy.ops.object.transform_apply(scale=True)
    if mat: o.data.materials.append(mat)
    if uv_tile != (1,1) and o.data.uv_layers:
        uv = o.data.uv_layers[0]
        for i in range(len(uv.data)):
            uv.data[i].uv = (uv.data[i].uv.x * uv_tile[0], uv.data[i].uv.y * uv_tile[1])
    return o

def add_cyl(name, loc, radius, depth, mat=None, rot=None, verts=16):
    bpy.ops.mesh.primitive_cylinder_add(radius=radius, depth=depth, location=loc, vertices=verts)
    o = bpy.context.object; o.name = name
    if rot: o.rotation_euler = rot
    if mat: o.data.materials.append(mat)
    return o

# ---------- ground base (entire district) ----------
add_box("ground_base", (0, 0, -0.02), (60, 60, 0.04), MAT_ASPHALT, uv_tile=(8,8))

# ---------- main street (E-W through district) ----------
STREET_W = 8.0
STREET_LEN = 40.0
add_box("street_main", (0, 0, 0.0), (STREET_LEN, STREET_W, 0.02), MAT_ASPHALT, uv_tile=(10, 2))
# lane markings
for x in range(-18, 19, 3):
    add_box("dash_%d" % x, (x, 0, 0.011), (1.5, 0.12, 0.01), plain("M_Mark", (0.92,0.90,0.78), 0.6))
# kerbs + sidewalks
for side in [-1, 1]:
    y = side * (STREET_W/2 + 0.15)
    add_box("kerb_%s" % ("n" if side>0 else "s"), (0, y, 0.075), (STREET_LEN, 0.3, 0.15), MAT_CONCRETE)
    add_box("sidewalk_%s" % ("n" if side>0 else "s"), (0, side*(STREET_W/2+0.3+1.5), 0.075), (STREET_LEN, 3.0, 0.15), MAT_CONCRETE, uv_tile=(8,1))

# ---------- back alley (N-S, connecting to warehouse) ----------
ALLEY_W = 4.0
add_box("alley_road", (-STREET_LEN/2 + 2, 0, 0.0), (ALLEY_W, 20, 0.02), MAT_ASPHALT, uv_tile=(2,5))

# ---------- building: Warehouse home (north side, west end) ----------
def build_warehouse():
    x, y = -12, 8
    # walls (brick)
    add_box("wh_wall_back", (x, y+4, 2), (10, 0.25, 4), MAT_BRICK, uv_tile=(4,2))
    add_box("wh_wall_left", (x-5, y, 2), (0.25, 8, 4), MAT_BRICK, uv_tile=(3,2))
    add_box("wh_wall_right", (x+5, y, 2), (0.25, 8, 4), MAT_BRICK, uv_tile=(3,2))
    # front wall with door gap
    add_box("wh_wall_front_l", (x-3, y-4, 2), (4, 0.25, 4), MAT_BRICK, uv_tile=(2,2))
    add_box("wh_wall_front_r", (x+3, y-4, 2), (4, 0.25, 4), MAT_BRICK, uv_tile=(2,2))
    add_box("wh_lintel", (x, y-4, 3.5), (2, 0.25, 1), MAT_BRICK)
    # roof
    add_box("wh_roof", (x, y, 4), (10.4, 8.4, 0.2), MAT_ROOF)
    # door (metal)
    add_box("wh_door", (x, y-4.05, 1.1), (1.5, 0.05, 2.2), MAT_DARK_METAL)
    # sign
    add_box("wh_sign", (x, y-4.1, 3.2), (3, 0.1, 0.6), MAT_SIGN)

# ---------- building: Calloway's depot (south side) ----------
def build_depot():
    x, y = 5, -8
    add_box("depot_wall_back", (x, y-4, 2.5), (12, 0.25, 5), MAT_BRICK, uv_tile=(5,2))
    add_box("depot_wall_left", (x-6, y, 2.5), (0.25, 8, 5), MAT_BRICK, uv_tile=(3,2))
    add_box("depot_wall_right", (x+6, y, 2.5), (0.25, 8, 5), MAT_BRICK, uv_tile=(3,2))
    add_box("depot_wall_front_l", (x-4, y+4, 2.5), (4, 0.25, 5), MAT_BRICK, uv_tile=(2,2))
    add_box("depot_wall_front_r", (x+4, y+4, 2.5), (4, 0.25, 5), MAT_BRICK, uv_tile=(2,2))
    add_box("depot_lintel", (x, y+4, 4.5), (4, 0.25, 1), MAT_BRICK)
    add_box("depot_roof", (x, y, 5), (12.4, 8.4, 0.2), MAT_ROOF)
    # big rolling door (metal)
    add_box("depot_door", (x, y+4.05, 2), (3.5, 0.05, 4), MAT_METAL)
    # sign
    add_box("depot_sign", (x, y+4.1, 4.5), (4, 0.1, 0.6), MAT_SIGN)

# ---------- building: Mags's workshop (north side, east) ----------
def build_workshop():
    x, y = 12, 8
    add_box("ws_wall_back", (x, y+3, 2), (8, 0.25, 4), MAT_CONCRETE, uv_tile=(4,2))
    add_box("ws_wall_left", (x-4, y, 2), (0.25, 6, 4), MAT_CONCRETE, uv_tile=(3,2))
    add_box("ws_wall_right", (x+4, y, 2), (0.25, 6, 4), MAT_CONCRETE, uv_tile=(3,2))
    add_box("ws_wall_front_l", (x-2, y-3, 2), (4, 0.25, 4), MAT_CONCRETE, uv_tile=(2,2))
    add_box("ws_wall_front_r", (x+2, y-3, 2), (4, 0.25, 4), MAT_CONCRETE, uv_tile=(2,2))
    add_box("ws_lintel", (x, y-3, 3.5), (1.2, 0.25, 1), MAT_CONCRETE)
    add_box("ws_roof", (x, y, 4), (8.4, 6.4, 0.2), MAT_ROOF)
    # metal door
    add_box("ws_door", (x, y-3.05, 1.1), (1.2, 0.05, 2.2), MAT_METAL)
    # window (glass)
    add_box("ws_window", (x+2, y-3.05, 2), (1.5, 0.05, 1.2), MAT_GLASS)

# ---------- building: Ashfield diner (south side, east) ----------
def build_diner():
    x, y = 14, -8
    add_box("dn_wall_back", (x, y-4, 2), (8, 0.25, 4), MAT_BRICK, uv_tile=(4,2))
    add_box("dn_wall_left", (x-4, y, 2), (0.25, 8, 4), MAT_BRICK, uv_tile=(3,2))
    add_box("dn_wall_right", (x+4, y, 2), (0.25, 8, 4), MAT_BRICK, uv_tile=(3,2))
    # front with big windows
    add_box("dn_wall_front_l", (x-3, y+4, 2), (2, 0.25, 4), MAT_BRICK)
    add_box("dn_wall_front_r", (x+3, y+4, 2), (2, 0.25, 4), MAT_BRICK)
    add_box("dn_lintel", (x, y+4, 3.5), (8, 0.25, 1), MAT_BRICK)
    add_box("dn_roof", (x, y, 4), (8.4, 8.4, 0.2), MAT_ROOF)
    # big diner windows
    add_box("dn_window_l", (x-1.5, y+4.05, 1.8), (2.5, 0.05, 2), MAT_GLASS)
    add_box("dn_window_r", (x+1.5, y+4.05, 1.8), (2.5, 0.05, 2), MAT_GLASS)
    # neon sign "DINER"
    add_box("dn_neon_sign", (x, y+4.1, 3.5), (4, 0.1, 0.5), MAT_NEON)
    bpy.ops.object.light_add(type='POINT', location=(x, y+4.2, 3.5))
    nl = bpy.context.object; nl.name = "dn_neon_light"
    nl.data.energy = 15; nl.data.color = (1.0, 0.3, 0.2)

# ---------- building: Old tannery (far east) ----------
def build_tannery():
    x, y = 22, 0
    add_box("tn_wall_back", (x, y-6, 3.5), (14, 0.25, 7), MAT_BRICK, uv_tile=(6,3))
    add_box("tn_wall_left", (x-7, y, 3.5), (0.25, 12, 7), MAT_BRICK, uv_tile=(5,3))
    add_box("tn_wall_right", (x+7, y, 3.5), (0.25, 12, 7), MAT_BRICK, uv_tile=(5,3))
    add_box("tn_wall_front_l", (x-5, y+6, 3.5), (4, 0.25, 7), MAT_BRICK, uv_tile=(2,3))
    add_box("tn_wall_front_r", (x+5, y+6, 3.5), (4, 0.25, 7), MAT_BRICK, uv_tile=(2,3))
    add_box("tn_lintel", (x, y+6, 6.5), (6, 0.25, 1), MAT_BRICK)
    add_box("tn_roof", (x, y, 7), (14.4, 12.4, 0.3), MAT_ROOF)
    # big tannery doors
    add_box("tn_door_l", (x-1.5, y+6.05, 3), (3, 0.08, 6), MAT_DARK_METAL)
    add_box("tn_door_r", (x+1.5, y+6.05, 3), (3, 0.08, 6), MAT_DARK_METAL)

# ---------- street lights (4 along main street) ----------
def build_streetlights():
    for x in [-15, -5, 5, 15]:
        for side in [-1, 1]:
            y = side * (STREET_W/2 + 0.5)
            add_cyl("sl_pole_%d_%d" % (x, side), (x, y, 2.5), 0.08, 5.0, MAT_DARK_METAL)
            add_box("sl_head_%d_%d" % (x, side), (x, y - side*0.4, 4.9), (0.3, 0.6, 0.2), MAT_LAMP)

# ---------- utility poles ----------
def build_utility():
    for x in [-18, 0, 18]:
        add_cyl("util_pole_%d" % x, (x, -6, 3.5), 0.1, 7.0, MAT_DARK_METAL)
        add_box("util_bar_%d" % x, (x, -6, 6.5), (2, 0.08, 0.08), MAT_DARK_METAL)

# ---------- build everything ----------
build_warehouse()
build_depot()
build_workshop()
build_diner()
build_tannery()
build_streetlights()
build_utility()

# ---------- lighting (dusk) ----------
bpy.ops.object.light_add(type='SUN', location=(10, -10, 20))
sun = bpy.context.object; sun.name = "sun_dusk"
sun.data.energy = 1.0; sun.data.color = (0.85, 0.78, 0.70)
sun.rotation_euler = (math.radians(55), math.radians(10), math.radians(35))

world = bpy.data.worlds.new("world")
scene.world = world
world.use_nodes = True
bg = world.node_tree.nodes["Background"]
bg.inputs["Color"].default_value = (0.04, 0.05, 0.07, 1.0)
bg.inputs["Strength"].default_value = 0.6

# ---------- export (no lights — scene provides) ----------
bpy.ops.object.select_all(action='SELECT')
for o in list(bpy.context.scene.objects):
    if o.type == 'LIGHT':
        o.select_set(False)
bpy.ops.export_scene.gltf(filepath=OUT_GLB, export_format='GLB', use_selection=True,
                          export_apply=True, export_yup=True, export_lights=False,
                          export_materials='EXPORT')
print("EXPORT_OK", OUT_GLB)
print("Total objects:", len(scene.objects))
print("Materials:", len(bpy.data.materials))
