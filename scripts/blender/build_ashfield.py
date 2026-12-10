"""
build_ashfield.py — Blender authoring for Ashfield district cell
LEVERAGE: CINDER CITY · D'YOUNGS GAMES · V10 §1 (world model), §2 (Blender pipeline),
§13.1 (every district is a serviceable place), §21 (environment art systems).

Authors the M01 "Empty Room" warehouse + Ashfield backstreet cell with real
production layers per §1.3:
  - ground/streets (collision + nav)
  - building shells (façade with window cutouts, not a flat box)
  - warehouse interior (searchable room: drawers, charger, window latch)
  - yard (exterior footprints region)
  - props (M01 interaction anchors)
Exports GLB to leverage/assets/glb/ashfield_cell.glb with the §2.2 naming contract
(prefixes w_, i_, p_, col_ for world/interior/prop/collision).

Run headless:
  blender-4.2.10-linux-x64/blender --background --python build_ashfield.py
"""
import bpy, bmesh, math, os, sys

OUT = "/home/z/my-project/leverage/assets/glb/ashfield_cell.glb"

# ---------- clean scene ----------
bpy.ops.wm.read_factory_settings(use_empty=True)
scene = bpy.context.scene
scene.unit_settings.system = 'METRIC'
scene.unit_settings.length_unit = 'METERS'

# remove any default
for o in list(bpy.data.objects): bpy.data.objects.remove(o, do_unlink=True)

# ---------- materials ----------
def make_mat(name, base, rough=0.7, metal=0.0, emit=None):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    bsdf = m.node_tree.nodes["Principled BSDF"]
    bsdf.inputs["Base Color"].default_value = (*base, 1.0)
    bsdf.inputs["Roughness"].default_value = rough
    bsdf.inputs["Metallic"].default_value = metal
    if emit is not None:
        bsdf.inputs["Emission Color"].default_value = (*emit, 1.0)
        bsdf.inputs["Emission Strength"].default_value = 2.0
    return m

MAT_GROUND = make_mat("w_ground", (0.12, 0.12, 0.14), 0.9)
MAT_STREET = make_mat("w_street", (0.07, 0.07, 0.08), 0.95)
MAT_WALL   = make_mat("w_wall_concrete", (0.62, 0.58, 0.52), 0.8)
MAT_BRICK  = make_mat("w_wall_brick", (0.45, 0.22, 0.16), 0.85)
MAT_ROOF   = make_mat("w_roof", (0.18, 0.16, 0.14), 0.9)
MAT_WINDOW = make_mat("w_window", (0.05, 0.08, 0.12), 0.2, 0.0, emit=(0.4,0.55,0.7))
MAT_WOOD   = make_mat("i_wood", (0.30, 0.18, 0.10), 0.7)
MAT_METAL  = make_mat("p_metal", (0.35, 0.35, 0.38), 0.4, 0.8)
MAT_FABRIC = make_mat("i_fabric", (0.20, 0.18, 0.22), 0.95)
MAT_GRASS  = make_mat("w_grass", (0.18, 0.26, 0.16), 0.95)

# ---------- helpers ----------
def add_box(name, loc, size, mat=None, parent=None, collision=False):
    bpy.ops.mesh.primitive_cube_add(size=1, location=loc)
    o = bpy.context.object
    o.name = ("col_" if collision else "") + name
    o.scale = (size[0]/2, size[1]/2, size[2]/2)
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    if mat: o.data.materials.append(mat)
    if parent: o.parent = parent
    return o

def add_plane(name, loc, size, mat=None):
    bpy.ops.mesh.primitive_plane_add(size=1, location=loc)
    o = bpy.context.object; o.name = name
    o.scale = (size[0], size[1], 1)
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    if mat: o.data.materials.append(mat)
    return o

# ---------- world ground + streets ----------
ground = add_plane("w_ground", (0,0,0), (60,60), MAT_GROUND)
ground.location.z = 0.0
street = add_plane("w_street_main", (0,0,0.02), (8, 60), MAT_STREET)
lane   = add_plane("w_street_lane", (16,0,0.02), (4, 60), MAT_STREET)

# ---------- warehouse (M01 home) ----------
# Shell: façade with window + door cutouts (not a flat box — §1.3 production layers)
def build_warehouse(name, loc, dims):
    w, d, h = dims
    parent = bpy.data.objects.new(name, None)
    scene.collection.objects.link(parent)
    parent.location = loc
    # four walls as separate slabs so we can cut window openings
    wall_t = 0.3
    # back wall
    add_box(name+"_wall_back", (0, d/2, h/2), (w, wall_t, h), MAT_WALL, parent)
    # front wall with door + window cutout (use boolean)
    front = add_box(name+"_wall_front", (0, -d/2, h/2), (w, wall_t, h), MAT_WALL, parent)
    # door cutout
    bpy.ops.mesh.primitive_cube_add(size=1, location=(0, -d/2, 1.1))
    cutter = bpy.context.object; cutter.scale = (1.1, 1.0, 2.2)
    bpy.ops.object.transform_apply(scale=True)
    mod = front.modifiers.new("doorcut", 'BOOLEAN')
    mod.operation = 'DIFFERENCE'; mod.object = cutter
    bpy.context.view_layer.objects.active = front
    bpy.ops.object.modifier_apply(modifier="doorcut")
    bpy.data.objects.remove(cutter, do_unlink=True)
    # window cutout
    bpy.ops.mesh.primitive_cube_add(size=1, location=(w*0.3, -d/2, h*0.6))
    cutter = bpy.context.object; cutter.scale = (1.6, 1.0, 1.2)
    bpy.ops.object.transform_apply(scale=True)
    mod = front.modifiers.new("wincut", 'BOOLEAN')
    mod.operation = 'DIFFERENCE'; mod.object = cutter
    bpy.context.view_layer.objects.active = front
    bpy.ops.object.modifier_apply(modifier="wincut")
    bpy.data.objects.remove(cutter, do_unlink=True)
    # side walls
    add_box(name+"_wall_left", (-w/2, 0, h/2), (wall_t, d, h), MAT_BRICK, parent)
    add_box(name+"_wall_right", (w/2, 0, h/2), (wall_t, d, h), MAT_BRICK, parent)
    # roof
    add_box(name+"_roof", (0,0,h), (w, d, wall_t), MAT_ROOF, parent)
    # interior floor
    add_box(name+"_floor", (0,0,0.05), (w-0.4, d-0.4, 0.1), MAT_WOOD, parent)
    # window glass pane in the cutout
    win = add_box(name+"_window_glass", (w*0.3, -d/2, h*0.6), (1.6, 0.05, 1.2), MAT_WINDOW, parent)
    return parent, front

wh_parent, wh_front = build_warehouse("w_warehouse_m01", (-4, 4, 0), (10, 8, 4.5))

# ---------- collision proxies (§2.6 collision authoring) ----------
for col_name, col_loc, col_sz in [
    ("col_warehouse", (-4, 4, 2.25), (10, 8, 4.5)),
]:
    add_box(col_name, col_loc, col_sz, None, collision=False)

# ---------- neighboring buildings (district context, not same modular) ----------
ctx = bpy.data.objects.new("w_context_buildings", None); scene.collection.objects.link(ctx)
# varied heights, materials, set-back positions — avoid "same building different colour"
specs = [
    (( 10,  10, 0), (8, 7, 9),  MAT_BRICK,  "w_shop_brick"),
    (( 14, -8, 0), (6, 6, 6),   MAT_WALL,   "w_house_concrete"),
    ((-14,  10, 0), (7, 6, 5),  MAT_BRICK,  "w_house_brick2"),
    ((-14, -10, 0),(9, 8, 11),  MAT_WALL,   "w_block_tall"),
    (( 20,  6, 0), (5, 5, 4),   MAT_BRICK,  "w_shed"),
    ((  0, -16, 0),(12, 5, 7),  MAT_WALL,   "w_market_front"),
]
for loc, sz, mat, nm in specs:
    add_box(nm, loc, sz, mat, ctx)
    add_box("col_"+nm, loc, sz, None)

# ---------- yard (M01 exterior footprints region) ----------
yard = add_plane("w_yard", (-4, 11, 0.03), (8, 6), MAT_GRASS)
# footprints: subtle displaced verts to read as muddy tracks
bpy.context.view_layer.objects.active = yard
bpy.ops.object.mode_set(mode='EDIT')
bm = bmesh.from_edit_mesh(yard.data)
import random; random.seed(7)
for v in bm.verts:
    if abs(v.co.x) < 1.0:
        v.co.z += random.uniform(0.0, 0.06)
bmesh.update_edit_mesh(yard.data)
bpy.ops.object.mode_set(mode='OBJECT')

# ---------- interior props (M01 search targets) ----------
# Each prop is an interactable anchor; Godot adds InteractableProp nodes at these positions.
# We export the visual mesh here; the Godot scene places Area3D triggers on top.
def add_prop(name, loc, size, mat):
    o = add_box(name, loc, size, mat)
    return o

# drawer unit (searchable)
add_prop("i_drawer_unit", (-7, 6, 0.6), (1.6, 0.6, 1.2), MAT_WOOD)
add_prop("i_drawer_open", (-7, 6.3, 0.6), (1.4, 0.2, 0.3), MAT_WOOD)
# clothing pile
add_prop("i_clothing_pile", (-2, 7, 0.15), (1.0, 1.0, 0.3), MAT_FABRIC)
# phone charger (on a crate)
add_prop("i_crate", (0, 7.2, 0.4), (0.8, 0.8, 0.8), MAT_WOOD)
add_prop("i_phone_charger", (0, 7.2, 0.85), (0.12, 0.12, 0.3), MAT_METAL)
# window latch (on the front wall)
add_prop("i_window_latch", (-4 + 10*0.3, 4 - 8/2 + 0.2, 4.5*0.6), (0.4, 0.1, 0.1), MAT_METAL)
# delivery receipt (small paper)
add_prop("i_delivery_receipt", (-3, 5.5, 0.9), (0.3, 0.4, 0.01), MAT_WALL)

# ---------- lighting (§21.5 district lighting: Ashfield = overcast dusk) ----------
bpy.ops.object.light_add(type='SUN', location=(10, -10, 20))
sun = bpy.context.object; sun.name = "w_sun_dusk"
sun.data.energy = 1.2
sun.data.color = (0.85, 0.78, 0.70)
sun.rotation_euler = (math.radians(55), math.radians(10), math.radians(35))

# ambient hemisphere
bpy.ops.object.light_add(type='AREA', location=(0, 0, 15))
amb = bpy.context.object; amb.name = "w_ambient"
amb.data.energy = 60; amb.data.size = 30

# warm interior lamp (the still-charging phone's room light)
bpy.ops.object.light_add(type='POINT', location=(0, 6.5, 2.2))
lamp = bpy.context.object; lamp.name = "i_room_lamp"
lamp.data.energy = 40; lamp.data.color = (1.0, 0.82, 0.55)
lamp.data.shadow_soft_size = 0.4

# ---------- world environment ----------
world = bpy.data.worlds.new("w_world")
scene.world = world
world.use_nodes = True
bg = world.node_tree.nodes["Background"]
bg.inputs["Color"].default_value = (0.04, 0.05, 0.07, 1.0)
bg.inputs["Strength"].default_value = 0.6

# ---------- export GLB ----------
os.makedirs(os.path.dirname(OUT), exist_ok=True)
# select only mesh + light objects for export
bpy.ops.object.select_all(action='DESELECT')
for o in scene.objects:
    if o.type in ('MESH','LIGHT'):
        o.select_set(True)
bpy.ops.export_scene.gltf(filepath=OUT, export_format='GLB', use_selection=True,
                          export_apply=True, export_yup=True, export_lights=True)
print("EXPORT_OK", OUT)
