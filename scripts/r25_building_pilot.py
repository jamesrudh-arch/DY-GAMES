"""
r25_building_pilot.py — R25 building/interior pilot
LEVERAGE: CINDER CITY · Arena R1.6 §1.12 R25 + §1.8 (buildings/interiors)

Marcus's warehouse home from M01 "The Empty Room":
- Complete exterior: brick walls, roof, windows (frames+glass), front door
- Walkable furnished interior: wood floor, walls, ceiling, interior light
  drawers, clothing pile, phone charger (on table), window latch (forced entry)
- Functional yard: exterior with footprints region, ground texture

Uses 5 CC0 PBR texture sets (Poly Haven):
  asphalt (yard ground), concrete (exterior trim), brick (crosswalk->walls),
  wood_planks (interior floor + furniture), metal_plate (window latch + charger)

Run: blender-5.2.5-linux-x64/blender --background --python r25_building_pilot.py
"""
import bpy, bmesh, math, os

# Paths
PBR = "/home/z/my-project/leverage/assets/pbr"
OUT_GLB = "/home/z/my-project/leverage/assets/models/warehouse_home_m01.glb"
os.makedirs(os.path.dirname(OUT_GLB), exist_ok=True)

# ---------- clean scene ----------
bpy.ops.wm.read_factory_settings(use_empty=True)
scene = bpy.context.scene
scene.unit_settings.system = 'METRIC'
scene.unit_settings.length_unit = 'METERS'
for o in list(bpy.data.objects): bpy.data.objects.remove(o, do_unlink=True)
for m in list(bpy.data.materials): bpy.data.materials.remove(m, do_unlink=True)
for img in list(bpy.data.images): bpy.data.images.remove(img, do_unlink=True)

# ---------- PBR material factory (reused from R24) ----------
def load_tex(dirpath, name):
    path = os.path.join(dirpath, name)
    if not os.path.exists(path): return None
    img = bpy.data.images.load(path)
    img.name = name
    img.colorspace_settings.name = 'Non-Color' if 'nor' in name.lower() else 'sRGB'
    return img

def make_pbr(name, base_dir, albedo="Diffuse.jpg", normal="nor_gl.jpg", rough="Rough.jpg", ao="AO.jpg",
             rough_scale=1.0, normal_strength=1.0):
    mat = bpy.data.materials.new(name)
    mat.use_nodes = True
    nt = mat.node_tree
    for n in list(nt.nodes): nt.nodes.remove(n)
    output = nt.nodes.new("ShaderNodeOutputMaterial"); output.location = (600, 0)
    bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled"); bsdf.location = (300, 0)
    bsdf.inputs["Roughness"].default_value = 0.85
    a = load_tex(base_dir, albedo); n_ = load_tex(base_dir, normal); r = load_tex(base_dir, rough); ao_ = load_tex(base_dir, ao)
    if a:
        t = nt.nodes.new("ShaderNodeTexImage"); t.image = a; t.location = (-400, 200)
        nt.links.new(t.outputs["Color"], bsdf.inputs["Base Color"])
        if ao_:
            ta = nt.nodes.new("ShaderNodeTexImage"); ta.image = ao_; ta.location = (-400, -100)
            mix = nt.nodes.new("ShaderNodeMixRGB"); mix.blend_type = 'MULTIPLY'; mix.inputs["Fac"].default_value = 0.4; mix.location = (-100, 100)
            nt.links.new(t.outputs["Color"], mix.inputs["Color1"])
            nt.links.new(ta.outputs["Color"], mix.inputs["Color2"])
            nt.links.new(mix.outputs["Color"], bsdf.inputs["Base Color"])
    if r:
        tr = nt.nodes.new("ShaderNodeTexImage"); tr.image = r; tr.location = (-400, -300)
        if rough_scale != 1.0:
            sc = nt.nodes.new("ShaderNodeMath"); sc.operation = 'MULTIPLY'; sc.inputs[1].default_value = rough_scale; sc.location = (-100, -300)
            nt.links.new(tr.outputs["Color"], sc.inputs[0])
            nt.links.new(sc.outputs["Value"], bsdf.inputs["Roughness"])
        else:
            nt.links.new(tr.outputs["Color"], bsdf.inputs["Roughness"])
    if n_:
        tn = nt.nodes.new("ShaderNodeTexImage"); tn.image = n_; tn.location = (-400, -500)
        nm = nt.nodes.new("ShaderNodeNormalMap"); nm.inputs["Strength"].default_value = normal_strength; nm.location = (-100, -500)
        nt.links.new(tn.outputs["Color"], nm.inputs["Color"])
        nt.links.new(nm.outputs["Normal"], bsdf.inputs["Normal"])
    nt.links.new(bsdf.outputs["BSDF"], output.inputs["Surface"])
    return mat

MAT_BRICK_WALL = make_pbr("M_BrickWall", os.path.join(PBR, "brick_crosswalk"), normal_strength=0.5)
MAT_WOOD_FLOOR = make_pbr("M_WoodFloor", os.path.join(PBR, "wood_planks"), normal_strength=0.8)
MAT_METAL = make_pbr("M_Metal", os.path.join(PBR, "metal_plate"), rough_scale=0.6, normal_strength=0.4)
MAT_CONCRETE = make_pbr("M_Concrete", os.path.join(PBR, "concrete"), normal_strength=0.5)
MAT_ASPHALT = make_pbr("M_Asphalt", os.path.join(PBR, "asphalt"), albedo="albedo.jpg", normal="normal_gl.jpg", rough="roughness.jpg", normal_strength=0.7)
print("PBR materials: brick, wood, metal, concrete, asphalt")

def plain(name, color, rough=0.7, metal=0.0, emit=None, emit_str=2.0, alpha=1.0):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    bsdf = m.node_tree.nodes["Principled BSDF"]
    bsdf.inputs["Base Color"].default_value = (*color, alpha)
    bsdf.inputs["Roughness"].default_value = rough
    bsdf.inputs["Metallic"].default_value = metal
    if alpha < 1.0:
        m.blend_method = 'BLEND'
        bsdf.inputs["Alpha"].default_value = alpha
    if emit:
        bsdf.inputs["Emission Color"].default_value = (*emit, 1.0)
        bsdf.inputs["Emission Strength"].default_value = emit_str
    return m

MAT_GLASS = plain("M_Glass", (0.5, 0.6, 0.7), 0.1, 0.0, alpha=0.3, emit=(0.4, 0.55, 0.7), emit_str=0.5)
MAT_WINDOW_FRAME = plain("M_WindowFrame", (0.25, 0.18, 0.10), 0.7)
MAT_DOOR = plain("M_Door", (0.20, 0.13, 0.07), 0.7)
MAT_ROOF = plain("M_Roof", (0.15, 0.13, 0.11), 0.92)
MAT_FABRIC = plain("M_Fabric", (0.18, 0.16, 0.22), 0.95)
MAT_LAMP = plain("M_Lamp", (1.0, 0.82, 0.55), 0.2, 0.0, emit=(1.0, 0.82, 0.55), emit_str=8.0)
MAT_PHONE = plain("M_Phone", (0.05, 0.05, 0.06), 0.3, 0.7)
MAT_PAPER = plain("M_Paper", (0.85, 0.82, 0.75), 0.8)

# ---------- helpers ----------
def add_box(name, loc, size, mat=None, parent=None, rot=None, uv_tile=(1,1)):
    bpy.ops.mesh.primitive_cube_add(size=1, location=loc)
    o = bpy.context.object; o.name = name; o.scale = size
    if rot: o.rotation_euler = rot
    bpy.ops.object.transform_apply(scale=True)
    if mat: o.data.materials.append(mat)
    if parent: o.parent = parent
    if uv_tile != (1,1) and o.data.uv_layers:
        uv = o.data.uv_layers[0]
        for i in range(len(uv.data)):
            uv.data[i].uv = (uv.data[i].uv.x * uv_tile[0], uv.data[i].uv.y * uv_tile[1])
    return o

def add_cyl(name, loc, radius, depth, mat=None, rot=None):
    bpy.ops.mesh.primitive_cylinder_add(radius=radius, depth=depth, location=loc)
    o = bpy.context.object; o.name = name
    if rot: o.rotation_euler = rot
    if mat: o.data.materials.append(mat)
    return o

# ---------- warehouse dimensions ----------
# A warehouse home: 10m x 8m, 4m tall, single room + small back alcove
W = 10.0; D = 8.0; H = 4.0
WALL_T = 0.25

# ---------- exterior walls (brick PBR) ----------
def build_exterior():
    parent = bpy.data.objects.new("warehouse_exterior", None)
    scene.collection.objects.link(parent)
    # back wall
    add_box("wall_back", (0, -D/2, H/2), (W, WALL_T, H), MAT_BRICK_WALL, parent, uv_tile=(4, 2))
    # front wall (with door + window gaps — built as segments)
    door_w = 1.2
    seg_w = (W - door_w - 2.0) / 2  # leave 2m for window
    add_box("wall_front_l", (-(door_w/2 + seg_w/2 + 1.0), D/2, H/2), (seg_w, WALL_T, H), MAT_BRICK_WALL, parent, uv_tile=(2,2))
    add_box("wall_front_r", ((door_w/2 + seg_w/2 + 1.0), D/2, H/2), (seg_w, WALL_T, H), MAT_BRICK_WALL, parent, uv_tile=(2,2))
    # lintel above door
    add_box("wall_front_door_lintel", (0, D/2, H - 0.5), (door_w, WALL_T, 1.0), MAT_BRICK_WALL, parent)
    # window segment (between door and right wall)
    add_box("wall_front_window_seg", (1.6, D/2, H/2), (1.0, WALL_T, H), MAT_BRICK_WALL, parent, uv_tile=(1,2))
    # left + right walls
    add_box("wall_left", (-W/2, 0, H/2), (WALL_T, D, H), MAT_BRICK_WALL, parent, uv_tile=(3,2))
    add_box("wall_right", (W/2, 0, H/2), (WALL_T, D, H), MAT_BRICK_WALL, parent, uv_tile=(3,2))
    # roof
    add_box("roof", (0, 0, H), (W + 0.4, D + 0.4, 0.2), MAT_ROOF, parent)
    # floor slab (interior wood floor)
    add_box("interior_floor", (0, 0, 0.05), (W - 2*WALL_T, D - 2*WALL_T, 0.1), MAT_WOOD_FLOOR, parent, uv_tile=(3, 2))
    # ceiling
    add_box("ceiling", (0, 0, H - 0.1), (W - 2*WALL_T, D - 2*WALL_T, 0.1), MAT_CONCRETE, parent)
    return parent

# ---------- front door (functional, with frame + handle) ----------
def build_door():
    parent = bpy.data.objects.new("door_assembly", None)
    scene.collection.objects.link(parent)
    # door frame
    add_box("door_frame_l", (-0.7, D/2, 1.1), (0.1, 0.15, 2.2), MAT_WINDOW_FRAME, parent)
    add_box("door_frame_r", (0.7, D/2, 1.1), (0.1, 0.15, 2.2), MAT_WINDOW_FRAME, parent)
    add_box("door_frame_top", (0, D/2, 2.25), (1.5, 0.15, 0.1), MAT_WINDOW_FRAME, parent)
    # door (slightly ajar — functional)
    add_box("door_leaf", (0.35, D/2 - 0.05, 1.1), (0.05, 1.2, 2.2), MAT_DOOR, parent,
            rot=(0, 0, math.radians(15)))
    # handle
    add_cyl("door_handle", (0.7, D/2 - 0.1, 1.1), 0.04, 0.1, MAT_METAL, rot=(0, math.radians(90), 0))
    return parent

# ---------- window (frame + glass + forced-entry latch) ----------
def build_window():
    parent = bpy.data.objects.new("window_assembly", None)
    scene.collection.objects.link(parent)
    # window frame
    add_box("window_frame_l", (1.1, D/2, 2.0), (0.08, 0.15, 1.2), MAT_WINDOW_FRAME, parent)
    add_box("window_frame_r", (2.1, D/2, 2.0), (0.08, 0.15, 1.2), MAT_WINDOW_FRAME, parent)
    add_box("window_frame_t", (1.6, D/2, 2.65), (1.1, 0.15, 0.08), MAT_WINDOW_FRAME, parent)
    add_box("window_frame_b", (1.6, D/2, 1.35), (1.1, 0.15, 0.08), MAT_WINDOW_FRAME, parent)
    # glass
    add_box("window_glass", (1.6, D/2, 2.0), (0.95, 0.02, 1.2), MAT_GLASS, parent)
    # window latch (forced entry — pry marks visible)
    add_box("window_latch", (1.6, D/2 - 0.05, 2.6), (0.15, 0.08, 0.08), MAT_METAL, parent)
    return parent

# ---------- interior furnishings (M01 mission props) ----------
def build_interior_props():
    parent = bpy.data.objects.new("interior_props", None)
    scene.collection.objects.link(parent)
    # drawer unit (searchable — obj_search_room)
    add_box("drawer_unit", (-3.5, -2.5, 0.6), (1.2, 0.5, 1.2), MAT_WOOD_FLOOR, parent, uv_tile=(1,1))
    add_box("drawer_open", (-3.5, -2.3, 0.6), (1.1, 0.4, 0.4), MAT_WOOD_FLOOR, parent)
    # clothing pile (searchable)
    add_box("clothing_pile", (-1.5, -2.8, 0.15), (0.8, 0.8, 0.3), MAT_FABRIC, parent)
    # phone table + charger (obj_phone_call)
    add_box("phone_table", (-0.5, -2.8, 0.5), (0.5, 0.4, 1.0), MAT_WOOD_FLOOR, parent)
    add_box("phone_charger", (-0.5, -2.8, 1.05), (0.08, 0.12, 0.04), MAT_PHONE, parent)
    # charger cable
    add_cyl("charger_cable", (-0.5, -2.8, 1.0), 0.01, 0.3, MAT_PHONE, rot=(0,0,0))
    # bed (simple — mattress on frame)
    add_box("bed_frame", (3.0, -2.5, 0.2), (2.0, 1.5, 0.3), MAT_WOOD_FLOOR, parent)
    add_box("bed_mattress", (3.0, -2.5, 0.5), (1.9, 1.4, 0.25), MAT_FABRIC, parent)
    # small table with lamp (interior light source)
    add_box("side_table", (3.5, 2.0, 0.4), (0.6, 0.6, 0.8), MAT_WOOD_FLOOR, parent)
    add_cyl("lamp_base", (3.5, 2.0, 0.85), 0.15, 0.1, MAT_METAL)
    add_cyl("lamp_shade", (3.5, 2.0, 1.1), 0.2, 0.3, MAT_LAMP)
    # delivery receipt (obj_question_calloway — on the floor near door)
    add_box("delivery_receipt", (0.5, 2.5, 0.11), (0.2, 0.3, 0.005), MAT_PAPER, parent)
    # interior lamp light (warm point light)
    bpy.ops.object.light_add(type='POINT', location=(3.5, 2.0, 1.3))
    lamp_light = bpy.context.object; lamp_light.name = "interior_lamp_light"
    lamp_light.data.energy = 40; lamp_light.data.color = (1.0, 0.82, 0.55); lamp_light.data.shadow_soft_size = 0.4
    return parent

# ---------- yard (exterior with footprints) ----------
def build_yard():
    parent = bpy.data.objects.new("yard", None)
    scene.collection.objects.link(parent)
    # yard ground (asphalt — backstreet)
    bpy.ops.mesh.primitive_plane_add(size=1, location=(0, D/2 + 4, 0))
    yard = bpy.context.object; yard.name = "yard_ground"
    yard.scale = (20, 12, 1)
    bpy.ops.object.transform_apply(scale=True)
    yard.data.materials.append(MAT_ASPHALT)
    yard.data.uv_layers.new(name="UVMap")
    for uv in yard.data.uv_layers:
        for i, loop in enumerate(yard.data.loops):
            v = yard.data.vertices[loop.vertex_index]
            uv.data[i].uv = (v.co.x / 3, v.co.y / 3)
    yard.parent = parent
    # footprints (two sets — pressed into yard, slightly darker)
    for i in range(4):
        add_box("footprint_l_%d" % i, (-0.5, D/2 + 2 + i*0.6, 0.02), (0.25, 0.4, 0.01),
                plain("M_Footprint", (0.05, 0.05, 0.06), 0.9), parent)
        add_box("footprint_r_%d" % i, (0.3, D/2 + 2.3 + i*0.6, 0.02), (0.25, 0.4, 0.01),
                plain("M_Footprint2", (0.05, 0.05, 0.06), 0.9), parent)
    return parent

# ---------- build everything ----------
ext = build_exterior()
build_door()
build_window()
build_interior_props()
build_yard()

# ---------- exterior lighting (dusk) ----------
bpy.ops.object.light_add(type='SUN', location=(10, -10, 20))
sun = bpy.context.object; sun.name = "sun_dusk"
sun.data.energy = 1.5; sun.data.color = (0.85, 0.78, 0.70)
sun.rotation_euler = (math.radians(55), math.radians(10), math.radians(35))

# fill light
bpy.ops.object.light_add(type='AREA', location=(0, 0, 15))
amb = bpy.context.object; amb.name = "ambient"
amb.data.energy = 60; amb.data.size = 30

world = bpy.data.worlds.new("world")
scene.world = world
world.use_nodes = True
bg = world.node_tree.nodes["Background"]
bg.inputs["Color"].default_value = (0.04, 0.05, 0.07, 1.0)
bg.inputs["Strength"].default_value = 0.7

# ---------- export ----------
bpy.ops.object.select_all(action='DESELECT')
for o in scene.objects:
    if o.type in ('MESH', 'LIGHT'):
        o.select_set(True)
bpy.ops.export_scene.gltf(filepath=OUT_GLB, export_format='GLB', use_selection=True,
                          export_apply=True, export_yup=True, export_lights=True,
                          export_materials='EXPORT')
print("EXPORT_OK", OUT_GLB)
print("Total objects:", len(scene.objects))
print("Materials:", len(bpy.data.materials))
