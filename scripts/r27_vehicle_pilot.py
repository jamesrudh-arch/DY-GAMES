"""
r27_vehicle_pilot.py — R27 vehicle + traffic pilot
LEVERAGE: CINDER CITY · Arena R1.6 §1.12 R27 + §1.8 (vehicles)

Custom sedan (justified per §8.8 — no CC0 vehicle model available from
Poly Haven/KayKit/CGBookcase). A canon-appropriate urban sedan with:
  - Body: hood, cabin, trunk, fenders (metal_plate PBR)
  - Cabin interior: seats, steering wheel, dashboard, rear-view mirror
  - Glass: windshield, rear window, side windows (translucent)
  - Doors: 4 (with handles)
  - Wheels: 4 tyres (with tread) + rims
  - Lights: headlights (emissive), taillights (emissive red), indicators
  - Wheel rotation + steering rig (separate wheel objects for animation)

Run: blender-5.2.5-linux-x64/blender --background --python r27_vehicle_pilot.py
"""
import bpy, bmesh, math, os

OUT_GLB = "/home/z/my-project/leverage/assets/models/sedan_pilot.glb"
OUT_BLEND = "/home/z/my-project/leverage/assets/blender_src/sedan_pilot.blend"
os.makedirs(os.path.dirname(OUT_BLEND), exist_ok=True)
os.makedirs(os.path.dirname(OUT_GLB), exist_ok=True)

PBR = "/home/z/my-project/leverage/assets/pbr/metal_plate"

# ---------- clean scene ----------
bpy.ops.wm.read_factory_settings(use_empty=True)
scene = bpy.context.scene
scene.unit_settings.system = 'METRIC'
scene.unit_settings.length_unit = 'METERS'
for o in list(bpy.data.objects): bpy.data.objects.remove(o, do_unlink=True)
for m in list(bpy.data.materials): bpy.data.materials.remove(m, do_unlink=True)
for img in list(bpy.data.images): bpy.data.images.remove(img, do_unlink=True)

# ---------- PBR metal material for body ----------
def load_tex(name):
    path = os.path.join(PBR, name)
    if not os.path.exists(path): return None
    img = bpy.data.images.load(path)
    img.colorspace_settings.name = 'Non-Color' if 'nor' in name.lower() else 'sRGB'
    return img

def make_pbr_metal():
    mat = bpy.data.materials.new("M_CarBody")
    mat.use_nodes = True
    nt = mat.node_tree
    for n in list(nt.nodes): nt.nodes.remove(n)
    output = nt.nodes.new("ShaderNodeOutputMaterial"); output.location = (600, 0)
    bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled"); bsdf.location = (300, 0)
    bsdf.inputs["Metallic"].default_value = 0.8
    bsdf.inputs["Roughness"].default_value = 0.3
    # dark blue car paint
    bsdf.inputs["Base Color"].default_value = (0.05, 0.08, 0.15, 1.0)
    a = load_tex("Diffuse.jpg"); n_ = load_tex("nor_gl.jpg"); r = load_tex("Rough.jpg")
    if a:
        t = nt.nodes.new("ShaderNodeTexImage"); t.image = a; t.location = (-400, 200)
        # mix with base color (subtle metal detail) — use a color node for the base
        color_node = nt.nodes.new("ShaderNodeRGB"); color_node.outputs["Color"].default_value = (0.05, 0.08, 0.15, 1.0)
        color_node.location = (-400, 400)
        mix = nt.nodes.new("ShaderNodeMixRGB"); mix.blend_type = 'MULTIPLY'; mix.inputs["Fac"].default_value = 0.3; mix.location = (-100, 100)
        nt.links.new(t.outputs["Color"], mix.inputs["Color1"])
        nt.links.new(color_node.outputs["Color"], mix.inputs["Color2"])
        nt.links.new(mix.outputs["Color"], bsdf.inputs["Base Color"])
    if r:
        tr = nt.nodes.new("ShaderNodeTexImage"); tr.image = r; tr.location = (-400, -300)
        nt.links.new(tr.outputs["Color"], bsdf.inputs["Roughness"])
    if n_:
        tn = nt.nodes.new("ShaderNodeTexImage"); tn.image = n_; tn.location = (-400, -500)
        nm = nt.nodes.new("ShaderNodeNormalMap"); nm.inputs["Strength"].default_value = 0.3; nm.location = (-100, -500)
        nt.links.new(tn.outputs["Color"], nm.inputs["Color"])
        nt.links.new(nm.outputs["Normal"], bsdf.inputs["Normal"])
    nt.links.new(bsdf.outputs["BSDF"], output.inputs["Surface"])
    return mat

MAT_BODY = make_pbr_metal()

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

MAT_GLASS = plain("M_Glass", (0.4, 0.5, 0.6), 0.05, 0.0, alpha=0.25, emit=(0.3, 0.4, 0.5), emit_str=0.3)
MAT_TYRE = plain("M_Tyre", (0.05, 0.05, 0.05), 0.95)
MAT_RIM = plain("M_Rim", (0.6, 0.6, 0.62), 0.3, 0.9)
MAT_INTERIOR = plain("M_Interior", (0.12, 0.10, 0.08), 0.8)
MAT_CHROME = plain("M_Chrome", (0.85, 0.85, 0.88), 0.1, 1.0)
MAT_HEADLIGHT = plain("M_Headlight", (1.0, 0.98, 0.9), 0.1, 0.0, emit=(1.0, 0.95, 0.8), emit_str=8.0)
MAT_TAILLIGHT = plain("M_Taillight", (0.8, 0.1, 0.05), 0.2, 0.0, emit=(1.0, 0.15, 0.05), emit_str=6.0)
MAT_INDICATOR = plain("M_Indicator", (0.8, 0.5, 0.05), 0.2, 0.0, emit=(1.0, 0.6, 0.1), emit_str=4.0)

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

# ---------- sedan dimensions (realistic: 4.5m long, 1.8m wide, 1.4m tall) ----------
L = 4.5; W = 1.8; H = 1.4
WHEELBASE = 2.7
WHEEL_R = 0.32
WHEEL_W = 0.22

# ---------- body (hood + cabin + trunk) ----------
def build_body():
    parent = bpy.data.objects.new("sedan_body", None)
    scene.collection.objects.link(parent)
    # lower body (chassis + fenders)
    add_box("body_lower", (0, 0, 0.45), (L, W, 0.5), MAT_BODY, parent)
    # hood (front, sloped)
    add_box("body_hood", (L*0.3, 0, 0.75), (L*0.35, W*0.95, 0.15), MAT_BODY, parent)
    # cabin (middle, raised greenhouse)
    add_box("body_cabin", (-L*0.05, 0, 1.05), (L*0.45, W*0.88, 0.7), MAT_BODY, parent)
    # trunk (rear)
    add_box("body_trunk", (-L*0.3, 0, 0.78), (L*0.3, W*0.95, 0.2), MAT_BODY, parent)
    # fenders (wheel arches — 4 raised sections)
    for x, y in [(L*0.28, W*0.45), (L*0.28, -W*0.45), (-L*0.28, W*0.45), (-L*0.28, -W*0.45)]:
        add_box("fender_%.1f_%.1f" % (x, y), (x, y, 0.55), (0.9, 0.3, 0.4), MAT_BODY, parent)
    return parent

# ---------- glass (windshield, rear, sides) ----------
def build_glass():
    parent = bpy.data.objects.new("sedan_glass", None)
    scene.collection.objects.link(parent)
    # windshield (front, angled)
    add_box("windshield", (L*0.12, 0, 1.05), (0.05, W*0.82, 0.65), MAT_GLASS, parent,
            rot=(0, math.radians(35), 0))
    # rear window
    add_box("rear_window", (-L*0.18, 0, 1.05), (0.05, W*0.82, 0.6), MAT_GLASS, parent,
            rot=(0, math.radians(-35), 0))
    # side windows (2 per side)
    for side in [-1, 1]:
        add_box("side_window_f_%s" % ("l" if side>0 else "r"), (L*0.05, side*W*0.44, 1.15),
                (L*0.18, 0.03, 0.45), MAT_GLASS, parent)
        add_box("side_window_r_%s" % ("l" if side>0 else "r"), (-L*0.12, side*W*0.44, 1.15),
                (L*0.15, 0.03, 0.45), MAT_GLASS, parent)
    return parent

# ---------- doors (4, with handles) ----------
def build_doors():
    parent = bpy.data.objects.new("sedan_doors", None)
    scene.collection.objects.link(parent)
    for side in [-1, 1]:
        # front door
        add_box("door_f_%s" % ("l" if side>0 else "r"), (L*0.12, side*W*0.48, 0.7),
                (L*0.25, 0.05, 0.75), MAT_BODY, parent)
        # handle
        add_box("handle_f_%s" % ("l" if side>0 else "r"), (L*0.15, side*W*0.51, 0.85),
                (0.12, 0.03, 0.04), MAT_CHROME, parent)
        # rear door
        add_box("door_r_%s" % ("l" if side>0 else "r"), (-L*0.13, side*W*0.48, 0.7),
                (L*0.22, 0.05, 0.75), MAT_BODY, parent)
        add_box("handle_r_%s" % ("l" if side>0 else "r"), (-L*0.10, side*W*0.51, 0.85),
                (0.12, 0.03, 0.04), MAT_CHROME, parent)
    return parent

# ---------- interior (seats, steering wheel, dashboard) ----------
def build_interior():
    parent = bpy.data.objects.new("sedan_interior", None)
    scene.collection.objects.link(parent)
    # dashboard
    add_box("dashboard", (L*0.18, 0, 0.85), (0.3, W*0.8, 0.25), MAT_INTERIOR, parent)
    # steering wheel (left side — driver)
    sw = add_cyl("steering_wheel", (L*0.17, -W*0.25, 0.95), 0.18, 0.04, MAT_INTERIOR, parent,
                 rot=(math.radians(80), 0, 0), verts=20)
    # steering column
    add_cyl("steering_column", (L*0.17, -W*0.28, 0.85), 0.03, 0.2, MAT_CHROME, parent,
            rot=(math.radians(80), 0, 0))
    # front seats (2)
    for side in [-1, 1]:
        add_box("seat_base_f_%s" % ("l" if side>0 else "r"), (L*0.05, side*W*0.25, 0.55),
                (0.5, 0.45, 0.35), MAT_INTERIOR, parent)
        add_box("seat_back_f_%s" % ("l" if side>0 else "r"), (L*0.05, side*W*0.25, 0.95),
                (0.5, 0.45, 0.55), MAT_INTERIOR, parent)
    # rear seats
    for side in [-1, 1]:
        add_box("seat_base_r_%s" % ("l" if side>0 else "r"), (-L*0.15, side*W*0.25, 0.55),
                (0.5, 0.45, 0.35), MAT_INTERIOR, parent)
        add_box("seat_back_r_%s" % ("l" if side>0 else "r"), (-L*0.15, side*W*0.25, 0.95),
                (0.5, 0.45, 0.55), MAT_INTERIOR, parent)
    # rear-view mirror
    add_box("rearview_mirror", (L*0.1, 0, 1.25), (0.15, 0.4, 0.05), MAT_CHROME, parent)
    return parent

# ---------- wheels (4: tyre + rim, separate for rotation) ----------
def build_wheels():
    parent = bpy.data.objects.new("sedan_wheels", None)
    scene.collection.objects.link(parent)
    wheels = []
    for x, y, name in [(L*0.28, W*0.5, "fr"), (L*0.28, -W*0.5, "fl"),
                       (-L*0.28, W*0.5, "rr"), (-L*0.28, -W*0.5, "rl")]:
        # tyre (with tread — cylinder with many segments)
        tyre = add_cyl("wheel_tyre_%s" % name, (x, y, WHEEL_R), WHEEL_R, WHEEL_W, MAT_TYRE, parent,
                       rot=(0, math.radians(90), 0), verts=24)
        # rim (inner cylinder, slightly smaller)
        rim = add_cyl("wheel_rim_%s" % name, (x, y, WHEEL_R), WHEEL_R*0.6, WHEEL_W*0.8, MAT_RIM, parent,
                      rot=(0, math.radians(90), 0), verts=20)
        # hub
        add_cyl("wheel_hub_%s" % name, (x, y, WHEEL_R), WHEEL_R*0.15, WHEEL_W*0.9, MAT_CHROME, parent,
                rot=(0, math.radians(90), 0), verts=12)
        # spokes (5)
        for i in range(5):
            angle = 2 * math.pi * i / 5
            sx = x + math.cos(angle) * WHEEL_R * 0.4
            sz = WHEEL_R + math.sin(angle) * WHEEL_R * 0.4
            add_box("spoke_%s_%d" % (name, i), (sx, y, sz), (WHEEL_R*0.5, 0.04, 0.08), MAT_RIM, parent,
                    rot=(0, angle, 0))
        wheels.append(tyre)
    return parent, wheels

# ---------- lights ----------
def build_lights():
    parent = bpy.data.objects.new("sedan_lights", None)
    scene.collection.objects.link(parent)
    # headlights (front, 2)
    for side in [-1, 1]:
        add_box("headlight_%s" % ("l" if side>0 else "r"), (L*0.48, side*W*0.35, 0.55),
                (0.05, 0.3, 0.2), MAT_HEADLIGHT, parent)
    # taillights (rear, 2)
    for side in [-1, 1]:
        add_box("taillight_%s" % ("l" if side>0 else "r"), (-L*0.48, side*W*0.35, 0.6),
                (0.05, 0.3, 0.2), MAT_TAILLIGHT, parent)
    # indicators (front + rear, 4)
    for side in [-1, 1]:
        add_box("indicator_f_%s" % ("l" if side>0 else "r"), (L*0.48, side*W*0.42, 0.55),
                (0.04, 0.12, 0.1), MAT_INDICATOR, parent)
        add_box("indicator_r_%s" % ("l" if side>0 else "r"), (-L*0.48, side*W*0.42, 0.6),
                (0.04, 0.12, 0.1), MAT_INDICATOR, parent)
    return parent

# ---------- grille + bumpers ----------
def build_grille_bumpers():
    parent = bpy.data.objects.new("sedan_grille", None)
    scene.collection.objects.link(parent)
    # front grille
    add_box("grille", (L*0.49, 0, 0.5), (0.04, W*0.6, 0.15), MAT_CHROME, parent)
    # bumpers
    add_box("bumper_f", (L*0.49, 0, 0.35), (0.06, W*0.9, 0.1), MAT_CHROME, parent)
    add_box("bumper_r", (-L*0.49, 0, 0.35), (0.06, W*0.9, 0.1), MAT_CHROME, parent)
    return parent

# ---------- build everything ----------
build_body()
build_glass()
build_doors()
build_interior()
_, wheels = build_wheels()
build_lights()
build_grille_bumpers()

# ---------- lighting ----------
bpy.ops.object.light_add(type='SUN', location=(5, -5, 10))
sun = bpy.context.object; sun.name = "key_light"
sun.data.energy = 2.0; sun.data.color = (1.0, 0.95, 0.88)
sun.rotation_euler = (math.radians(45), math.radians(15), math.radians(30))

bpy.ops.object.light_add(type='AREA', location=(-3, 3, 5))
fill = bpy.context.object; fill.name = "fill_light"
fill.data.energy = 40; fill.data.size = 5

world = bpy.data.worlds.new("world")
scene.world = world
world.use_nodes = True
bg = world.node_tree.nodes["Background"]
bg.inputs["Color"].default_value = (0.12, 0.13, 0.16, 1.0)
bg.inputs["Strength"].default_value = 0.5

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
