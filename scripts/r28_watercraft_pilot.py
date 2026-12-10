"""
r28_watercraft_pilot.py — R28 Harbor Row watercraft pilot
LEVERAGE: CINDER CITY · Arena R1.6 §1.12 R28 + §1.8 (water/boats)

Custom service boat (justified per §8.8 — no CC0 boat model available):
  - Hull: proper boat proportions (pointed bow, flat stern, V-hull)
  - Deck + interior: seats, engine housing, steering console
  - Outboard motor (with propeller)
  - Mooring cleats + rope
  - Waterline mark

Water surface is NOT a static texture — it uses a Godot shader (procedural
waves + reflection + foam) authored in the scene, not the GLB. This is the
correct approach for animated water per §1.8.

Run: blender-5.2.5-linux-x64/blender --background --python r28_watercraft_pilot.py
"""
import bpy, bmesh, math, os

OUT_GLB = "/home/z/my-project/leverage/assets/models/service_boat_pilot.glb"
OUT_BLEND = "/home/z/my-project/scripts/blender/service_boat_pilot.blend"

PBR = "/home/z/my-project/leverage/assets/pbr/metal_plate"

# ---------- clean scene ----------
bpy.ops.wm.read_factory_settings(use_empty=True)
scene = bpy.context.scene
scene.unit_settings.system = 'METRIC'
scene.unit_settings.length_unit = 'METERS'
for o in list(bpy.data.objects): bpy.data.objects.remove(o, do_unlink=True)
for m in list(bpy.data.materials): bpy.data.materials.remove(m, do_unlink=True)
for img in list(bpy.data.images): bpy.data.images.remove(img, do_unlink=True)

# ---------- PBR metal for hull ----------
def load_tex(name):
    path = os.path.join(PBR, name)
    if not os.path.exists(path): return None
    img = bpy.data.images.load(path)
    img.colorspace_settings.name = 'Non-Color' if 'nor' in name.lower() else 'sRGB'
    return img

def make_pbr_metal(name, base_color, rough=0.4, metal=0.7, normal_str=0.3):
    mat = bpy.data.materials.new(name)
    mat.use_nodes = True
    nt = mat.node_tree
    for n in list(nt.nodes): nt.nodes.remove(n)
    output = nt.nodes.new("ShaderNodeOutputMaterial"); output.location = (600, 0)
    bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled"); bsdf.location = (300, 0)
    bsdf.inputs["Metallic"].default_value = metal
    bsdf.inputs["Roughness"].default_value = rough
    color_node = nt.nodes.new("ShaderNodeRGB"); color_node.outputs["Color"].default_value = (*base_color, 1.0)
    color_node.location = (-400, 400)
    a = load_tex("Diffuse.jpg"); n_ = load_tex("nor_gl.jpg"); r = load_tex("Rough.jpg")
    if a:
        t = nt.nodes.new("ShaderNodeTexImage"); t.image = a; t.location = (-400, 200)
        mix = nt.nodes.new("ShaderNodeMixRGB"); mix.blend_type = 'MULTIPLY'; mix.inputs["Fac"].default_value = 0.3; mix.location = (-100, 100)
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
        nm = nt.nodes.new("ShaderNodeNormalMap"); nm.inputs["Strength"].default_value = normal_str; nm.location = (-100, -500)
        nt.links.new(tn.outputs["Color"], nm.inputs["Color"])
        nt.links.new(nm.outputs["Normal"], bsdf.inputs["Normal"])
    nt.links.new(bsdf.outputs["BSDF"], output.inputs["Surface"])
    return mat

MAT_HULL = make_pbr_metal("M_BoatHull", (0.35, 0.40, 0.45), 0.5, 0.6, 0.4)
MAT_DECK = make_pbr_metal("M_BoatDeck", (0.25, 0.22, 0.18), 0.7, 0.1, 0.5)

def plain(name, color, rough=0.7, metal=0.0, emit=None, emit_str=2.0):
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

MAT_ENGINE = plain("M_Engine", (0.15, 0.15, 0.17), 0.4, 0.8)
MAT_CHROME = plain("M_Chrome", (0.85, 0.85, 0.88), 0.1, 1.0)
MAT_SEAT = plain("M_Seat", (0.12, 0.15, 0.18), 0.8)
MAT_ROPE = plain("M_Rope", (0.6, 0.55, 0.4), 0.95)
MAT_NAV_LIGHT = plain("M_NavLight", (1.0, 0.3, 0.1), 0.2, 0.0, emit=(1.0, 0.3, 0.1), emit_str=5.0)

# ---------- helpers ----------
def add_box(name, loc, size, mat=None, parent=None, rot=None):
    bpy.ops.mesh.primitive_cube_add(size=1, location=loc)
    o = bpy.context.object; o.name = name; o.scale = size
    if rot: o.rotation_euler = rot
    bpy.ops.object.transform_apply(scale=True)
    if mat: o.data.materials.append(mat)
    if parent: o.parent = parent
    return o

def add_cyl(name, loc, radius, depth, mat=None, parent=None, rot=None, verts=16):
    bpy.ops.mesh.primitive_cylinder_add(radius=radius, depth=depth, location=loc, vertices=verts)
    o = bpy.context.object; o.name = name
    if rot: o.rotation_euler = rot
    bpy.ops.object.transform_apply(rotation=True)
    if mat: o.data.materials.append(mat)
    if parent: o.parent = parent
    return o

# ---------- boat dimensions (service boat: 5m long, 2m wide) ----------
L = 5.0; W = 2.0; H = 0.9

# ---------- hull (boat-shaped using primitives) ----------
def build_hull():
    parent = bpy.data.objects.new("boat_hull", None)
    scene.collection.objects.link(parent)
    # hull bottom — a tapered box (wider at stern, pointed at bow)
    # Use a cube scaled and then edit-mode-shaped into a boat hull.
    bpy.ops.mesh.primitive_cube_add(size=1, location=(0, 0, 0))
    hull = bpy.context.object; hull.name = "hull_body"
    hull.scale = (L, W, 0.5)
    bpy.ops.object.transform_apply(scale=True)
    # edit mode: taper the bow (front +X) to a point
    bpy.context.view_layer.objects.active = hull
    bpy.ops.object.mode_set(mode='EDIT')
    bm = bmesh.from_edit_mesh(hull.data)
    for v in bm.verts:
        if v.co.x > 0.3:  # front quarter — taper to point
            taper = 1.0 - (v.co.x - 0.3) / (L/2 - 0.3)
            v.co.y *= max(0.1, taper)
            v.co.z *= max(0.3, taper)
        if v.co.x > 0.4:  # bow tip — raise slightly
            v.co.z += 0.1
        if v.co.z < 0:  # bottom — V-shape (lower centre deeper)
            v.co.z -= 0.1
    bmesh.update_edit_mesh(hull.data)
    bpy.ops.object.mode_set(mode='OBJECT')
    for p in hull.data.polygons: p.use_smooth = True
    hull.data.materials.append(MAT_HULL)
    hull.parent = parent
    # transom (rear flat plate)
    add_box("transom", (-L/2, 0, 0.1), (0.05, W*0.9, 0.4), MAT_HULL, parent)
    # waterline mark (a thin strip at z=0)
    add_box("waterline_mark", (0, 0, 0.01), (L*0.85, W*0.85, 0.02), plain("M_Waterline", (0.8, 0.8, 0.75), 0.5), parent)
    # gunwale (top rail)
    add_box("gunwale_port", (0, W/2, 0.25), (L*0.9, 0.06, 0.08), MAT_HULL, parent)
    add_box("gunwale_star", (0, -W/2, 0.25), (L*0.9, 0.06, 0.08), MAT_HULL, parent)
    return parent

# ---------- deck + interior ----------
def build_deck():
    parent = bpy.data.objects.new("boat_deck", None)
    scene.collection.objects.link(parent)
    # deck floor
    add_box("deck_floor", (0, 0, 0.2), (L*0.85, W*0.85, 0.05), MAT_DECK, parent)
    # console (steering)
    add_box("console", (-L*0.25, -W*0.2, 0.5), (0.5, 0.5, 0.6), MAT_DECK, parent)
    # steering wheel
    add_cyl("steering_wheel", (-L*0.25, -W*0.2, 0.7), 0.15, 0.04, MAT_CHROME, parent,
            rot=(math.radians(80), 0, 0), verts=20)
    # seats (2)
    add_box("seat_base_1", (0, -W*0.2, 0.3), (0.5, 0.5, 0.25), MAT_SEAT, parent)
    add_box("seat_back_1", (0.15, -W*0.2, 0.6), (0.1, 0.5, 0.4), MAT_SEAT, parent)
    add_box("seat_base_2", (L*0.2, W*0.2, 0.3), (0.5, 0.5, 0.25), MAT_SEAT, parent)
    add_box("seat_back_2", (L*0.3, W*0.2, 0.6), (0.1, 0.5, 0.4), MAT_SEAT, parent)
    # engine housing (rear)
    add_box("engine_housing", (-L*0.4, 0, 0.3), (0.4, 0.8, 0.4), MAT_ENGINE, parent)
    return parent

# ---------- outboard motor (with propeller) ----------
def build_motor():
    parent = bpy.data.objects.new("boat_motor", None)
    scene.collection.objects.link(parent)
    # motor shaft (vertical)
    add_cyl("motor_shaft", (-L/2 - 0.1, 0, 0.1), 0.06, 0.8, MAT_ENGINE, parent)
    # motor head
    add_box("motor_head", (-L/2 - 0.1, 0, 0.55), (0.2, 0.3, 0.35), MAT_ENGINE, parent)
    # propeller (submerged)
    add_cyl("prop_hub", (-L/2 - 0.15, 0, -0.2), 0.04, 0.08, MAT_CHROME, parent,
            rot=(0, math.radians(90), 0), verts=12)
    for i in range(3):
        angle = 2 * math.pi * i / 3
        add_box("prop_blade_%d" % i, (-L/2 - 0.15, 0, -0.2), (0.18, 0.03, 0.06), MAT_CHROME, parent,
                rot=(0, angle, 0))
    return parent

# ---------- mooring cleats + rope ----------
def build_mooring():
    parent = bpy.data.objects.new("boat_mooring", None)
    scene.collection.objects.link(parent)
    # 2 cleats (bow + stern)
    for x, name in [(L*0.35, "bow"), (-L*0.35, "stern")]:
        add_cyl("cleat_%s" % name, (x, W*0.4, 0.3), 0.04, 0.25, MAT_CHROME, parent,
                rot=(0, 0, math.radians(90)), verts=8)
        add_cyl("cleat_%s_2" % name, (x, -W*0.4, 0.3), 0.04, 0.25, MAT_CHROME, parent,
                rot=(0, 0, math.radians(90)), verts=8)
    # rope (from bow cleat, trailing)
    add_cyl("mooring_rope", (L*0.35, 0, 0.2), 0.015, 2.0, MAT_ROPE, parent,
            rot=(math.radians(60), 0, 0), verts=8)
    return parent

# ---------- navigation light ----------
def build_nav_light():
    add_cyl("nav_light", (L/2 - 0.1, 0, 0.7), 0.05, 0.1, MAT_NAV_LIGHT, None)
    bpy.ops.object.light_add(type='POINT', location=(L/2 - 0.1, 0, 0.75))
    light = bpy.context.object; light.name = "nav_light_source"
    light.data.energy = 5; light.data.color = (1.0, 0.3, 0.1)

# ---------- build everything ----------
build_hull()
build_deck()
build_motor()
build_mooring()
build_nav_light()

# ---------- lighting (harbor dusk) ----------
bpy.ops.object.light_add(type='SUN', location=(8, -8, 15))
sun = bpy.context.object; sun.name = "sun"
sun.data.energy = 1.2; sun.data.color = (0.7, 0.75, 0.85)
sun.rotation_euler = (math.radians(50), math.radians(15), math.radians(35))

bpy.ops.object.light_add(type='AREA', location=(0, 5, 8))
fill = bpy.context.object; fill.name = "fill"
fill.data.energy = 30; fill.data.size = 8

world = bpy.data.worlds.new("world")
scene.world = world
world.use_nodes = True
bg = world.node_tree.nodes["Background"]
bg.inputs["Color"].default_value = (0.05, 0.08, 0.12, 1.0)
bg.inputs["Strength"].default_value = 0.6

# ---------- save .blend ----------
bpy.ops.wm.save_as_mainfile(filepath=OUT_BLEND)
print("Blend saved:", OUT_BLEND)

# ---------- export GLB ----------
bpy.ops.object.select_all(action='DESELECT')
for o in scene.objects:
    if o.type == 'MESH':
        o.select_set(True)
bpy.ops.export_scene.gltf(filepath=OUT_GLB, export_format='GLB', use_selection=True,
                          export_apply=True, export_yup=True, export_lights=False,
                          export_materials='EXPORT', export_animations=False)
print("EXPORT_OK", OUT_GLB)
print("Total mesh objects:", len([o for o in scene.objects if o.type == 'MESH']))
print("Materials:", len(bpy.data.materials))
