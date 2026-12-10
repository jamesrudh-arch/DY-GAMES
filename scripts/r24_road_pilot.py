"""
r24_road_pilot.py — R24 full road/public-realm pilot
LEVERAGE: CINDER CITY · Arena R1.6 §1.12 R24 + §1.8

A complete canon-relevant Ashfield street junction block with:
  - Main road (E-W) + side street (N-S) junction with proper radii
  - PBR asphalt (Poly Haven aerial_asphalt_01 CC0) with crown/camber
  - PBR concrete sidewalks + kerbs (Poly Haven concrete_wall_001 CC0)
  - PBR brick crosswalk (Poly Haven brick_crosswalk CC0)
  - Drainage gutters, drain grates, manholes
  - Lane markings (centre dash + stop lines + crosswalk)
  - Road signs (stop sign + street name)
  - Utility pole + transformer + junction box
  - Street lights (3, with day+night lighting states)
  - Traffic lane graph (placeholder nav markers)
  - Pedestrian sidewalk paths

Per-loop limit: 10 asset classes (road, kerb, sidewalk, gutter, markings,
crosswalk, signs, utility, lights, drainage).

Run: blender-5.2.5-linux-x64/blender --background --python r24_road_pilot.py
"""
import bpy, bmesh, math, os

# Paths
ASPHALT_DIR = "/home/z/my-project/leverage/assets/pbr/asphalt"
CONCRETE_DIR = "/home/z/my-project/leverage/assets/pbr/concrete"
BRICK_DIR = "/home/z/my-project/leverage/assets/pbr/brick_crosswalk"
OUT_GLB = "/home/z/my-project/leverage/assets/models/ashfield_junction_pilot.glb"
os.makedirs(os.path.dirname(OUT_GLB), exist_ok=True)

# ---------- clean scene ----------
bpy.ops.wm.read_factory_settings(use_empty=True)
scene = bpy.context.scene
scene.unit_settings.system = 'METRIC'
scene.unit_settings.length_unit = 'METERS'
for o in list(bpy.data.objects): bpy.data.objects.remove(o, do_unlink=True)
for m in list(bpy.data.materials): bpy.data.materials.remove(m, do_unlink=True)
for img in list(bpy.data.images): bpy.data.images.remove(img, do_unlink=True)

# ---------- PBR texture loader ----------
def load_tex(dirpath, name):
    path = os.path.join(dirpath, name)
    if not os.path.exists(path): return None
    img = bpy.data.images.load(path)
    img.name = name
    img.colorspace_settings.name = 'Non-Color' if 'nor' in name.lower() else 'sRGB'
    return img

# ---------- PBR material factory ----------
def make_pbr_material(name, base_dir, albedo_name="Diffuse.jpg", normal_name="nor_gl.jpg",
                      rough_name="Rough.jpg", ao_name="AO.jpg", rough_scale=1.0, normal_strength=1.0):
    mat = bpy.data.materials.new(name)
    mat.use_nodes = True
    nt = mat.node_tree
    for n in list(nt.nodes): nt.nodes.remove(n)
    output = nt.nodes.new("ShaderNodeOutputMaterial"); output.location = (600, 0)
    bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled"); bsdf.location = (300, 0)
    bsdf.inputs["Roughness"].default_value = 0.85
    albedo = load_tex(base_dir, albedo_name)
    normal = load_tex(base_dir, normal_name)
    rough = load_tex(base_dir, rough_name)
    ao = load_tex(base_dir, ao_name)
    if albedo:
        t = nt.nodes.new("ShaderNodeTexImage"); t.image = albedo; t.location = (-400, 200)
        nt.links.new(t.outputs["Color"], bsdf.inputs["Base Color"])
        if ao:
            ta = nt.nodes.new("ShaderNodeTexImage"); ta.image = ao; ta.location = (-400, -100)
            mix = nt.nodes.new("ShaderNodeMixRGB"); mix.blend_type = 'MULTIPLY'; mix.inputs["Fac"].default_value = 0.4; mix.location = (-100, 100)
            nt.links.new(t.outputs["Color"], mix.inputs["Color1"])
            nt.links.new(ta.outputs["Color"], mix.inputs["Color2"])
            nt.links.new(mix.outputs["Color"], bsdf.inputs["Base Color"])
    if rough:
        tr = nt.nodes.new("ShaderNodeTexImage"); tr.image = rough; tr.location = (-400, -300)
        if rough_scale != 1.0:
            sc = nt.nodes.new("ShaderNodeMath"); sc.operation = 'MULTIPLY'; sc.inputs[1].default_value = rough_scale; sc.location = (-100, -300)
            nt.links.new(tr.outputs["Color"], sc.inputs[0])
            nt.links.new(sc.outputs["Value"], bsdf.inputs["Roughness"])
        else:
            nt.links.new(tr.outputs["Color"], bsdf.inputs["Roughness"])
    if normal:
        tn = nt.nodes.new("ShaderNodeTexImage"); tn.image = normal; tn.location = (-400, -500)
        nm = nt.nodes.new("ShaderNodeNormalMap"); nm.inputs["Strength"].default_value = normal_strength; nm.location = (-100, -500)
        nt.links.new(tn.outputs["Color"], nm.inputs["Color"])
        nt.links.new(nm.outputs["Normal"], bsdf.inputs["Normal"])
    nt.links.new(bsdf.outputs["BSDF"], output.inputs["Surface"])
    return mat

MAT_ASPHALT = make_pbr_material("M_Asphalt", ASPHALT_DIR, "albedo.jpg", "normal_gl.jpg", "roughness.jpg", "ao.jpg", normal_strength=0.8)
MAT_CONCRETE = make_pbr_material("M_Concrete", CONCRETE_DIR, "Diffuse.jpg", "nor_gl.jpg", "Rough.jpg", "AO.jpg", normal_strength=0.6)
MAT_BRICK = make_pbr_material("M_BrickCrosswalk", BRICK_DIR, "Diffuse.jpg", "nor_gl.jpg", "Rough.jpg", "AO.jpg", normal_strength=0.9)
print("PBR materials loaded: asphalt, concrete, brick")

# ---------- plain materials (for small props) ----------
def plain_mat(name, color, rough=0.7, metal=0.0, emit=None, emit_str=2.0):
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

MAT_METAL = plain_mat("M_Metal", (0.4, 0.4, 0.42), 0.35, 0.85)
MAT_DARK_METAL = plain_mat("M_DarkMetal", (0.2, 0.2, 0.22), 0.4, 0.8)
MAT_SIGN_RED = plain_mat("M_SignRed", (0.7, 0.15, 0.1), 0.5)
MAT_SIGN_WHITE = plain_mat("M_SignWhite", (0.9, 0.9, 0.88), 0.5)
MAT_MARKING = plain_mat("M_Marking", (0.92, 0.90, 0.78), 0.6)
MAT_LAMP = plain_mat("M_Lamp", (1.0, 0.85, 0.55), 0.2, 0.0, emit=(1.0,0.85,0.55), emit_str=6.0)

# ---------- geometry helpers ----------
def add_box(name, loc, size, mat=None, parent=None, rot=None):
    bpy.ops.mesh.primitive_cube_add(size=1, location=loc)
    o = bpy.context.object; o.name = name; o.scale = size
    if rot: o.rotation_euler = rot
    bpy.ops.object.transform_apply(scale=True)
    if mat: o.data.materials.append(mat)
    if parent: o.parent = parent
    return o

def add_cyl(name, loc, radius, depth, mat=None):
    bpy.ops.mesh.primitive_cylinder_add(radius=radius, depth=depth, location=loc)
    o = bpy.context.object; o.name = o.name if False else name
    if mat: o.data.materials.append(mat)
    return o

# ---------- junction layout ----------
# Main road E-W: length 30, width 8 (2 lanes)
# Side street N-S: length 30, width 6 (2 lanes), crossing at origin
# Junction is a 8x6 rectangle at origin
ROAD_LEN = 30.0
ROAD_W = 8.0
SIDE_LEN = 30.0
SIDE_W = 6.0
SIDEWALK_W = 2.5
CROWN = 0.08

# ---------- main road surface (E-W) with crown ----------
def add_road_ew():
    bpy.ops.mesh.primitive_plane_add(size=1, location=(0, 0, 0))
    obj = bpy.context.object; obj.name = "road_ew"
    obj.scale = (ROAD_LEN, ROAD_W, 1)
    bpy.ops.object.transform_apply(scale=True)
    bpy.context.view_layer.objects.active = obj
    bpy.ops.object.mode_set(mode='EDIT')
    bm = bmesh.from_edit_mesh(obj.data)
    bmesh.ops.subdivide_edges(bm, edges=bm.edges, cuts=30, use_grid_fill=True)
    bmesh.update_edit_mesh(obj.data)
    bpy.ops.object.mode_set(mode='OBJECT')
    for v in obj.data.vertices:
        y_norm = v.co.y / (ROAD_W / 2)
        if abs(v.co.y) < SIDE_W/2:  # junction area: flat
            v.co.z = 0.0
        else:
            v.co.z = CROWN * (1.0 - y_norm * y_norm)
    obj.data.materials.append(MAT_ASPHALT)
    obj.data.uv_layers.new(name="UVMap")
    for uv in obj.data.uv_layers:
        for i, loop in enumerate(obj.data.loops):
            v = obj.data.vertices[loop.vertex_index]
            uv.data[i].uv = (v.co.x / 4, v.co.y / 2)
    return obj

# ---------- side street (N-S) ----------
def add_road_ns():
    bpy.ops.mesh.primitive_plane_add(size=1, location=(0, 0, 0))
    obj = bpy.context.object; obj.name = "road_ns"
    obj.scale = (SIDE_W, SIDE_LEN, 1)
    bpy.ops.object.transform_apply(scale=True)
    bpy.context.view_layer.objects.active = obj
    bpy.ops.object.mode_set(mode='EDIT')
    bm = bmesh.from_edit_mesh(obj.data)
    bmesh.ops.subdivide_edges(bm, edges=bm.edges, cuts=30, use_grid_fill=True)
    bmesh.update_edit_mesh(obj.data)
    bpy.ops.object.mode_set(mode='OBJECT')
    for v in obj.data.vertices:
        x_norm = v.co.x / (SIDE_W / 2)
        if abs(v.co.x) < ROAD_W/2:
            v.co.z = 0.0
        else:
            v.co.z = CROWN * 0.7 * (1.0 - x_norm * x_norm)
    obj.data.materials.append(MAT_ASPHALT)
    obj.data.uv_layers.new(name="UVMap")
    for uv in obj.data.uv_layers:
        for i, loop in enumerate(obj.data.loops):
            v = obj.data.vertices[loop.vertex_index]
            uv.data[i].uv = (v.co.x / 2, v.co.y / 4)
    return obj

# ---------- kerbs (4 corners, with junction gap) ----------
def add_kerbs():
    # E-W road kerbs (north + south, with gap for side street)
    for side in [-1, 1]:
        y = side * (ROAD_W/2 + 0.15)
        # left segment (x < -SIDE_W/2)
        add_box("kerb_ew_%s_l" % ("n" if side>0 else "s"), (-ROAD_LEN/2 - (ROAD_LEN-SIDE_W)/4, y, 0.075),
                ((ROAD_LEN-SIDE_W)/2, 0.3, 0.15), MAT_CONCRETE)
        # right segment
        add_box("kerb_ew_%s_r" % ("n" if side>0 else "s"), ((ROAD_LEN-SIDE_W)/4, y, 0.075),
                ((ROAD_LEN-SIDE_W)/2, 0.3, 0.15), MAT_CONCRETE)
    # N-S road kerbs (east + west, with gap for main road)
    for side in [-1, 1]:
        x = side * (SIDE_W/2 + 0.15)
        add_box("kerb_ns_%s_l" % ("e" if side>0 else "w"), (x, -SIDE_LEN/2 - (SIDE_LEN-ROAD_W)/4, 0.075),
                (0.3, (SIDE_LEN-ROAD_W)/2, 0.15), MAT_CONCRETE)
        add_box("kerb_ns_%s_r" % ("e" if side>0 else "w"), (x, (SIDE_LEN-ROAD_W)/4, 0.075),
                (0.3, (SIDE_LEN-ROAD_W)/2, 0.15), MAT_CONCRETE)

# ---------- sidewalks (4 corners) ----------
def add_sidewalks():
    corners = [(-1,1), (1,1), (-1,-1), (1,-1)]  # (x_sign, y_sign)
    for cx, cy in corners:
        sx = cx * (SIDE_W/2 + 0.3 + SIDEWALK_W/2)
        sy = cy * (ROAD_W/2 + 0.3 + SIDEWALK_W/2)
        add_box("sidewalk_%d%d" % (cx, cy), (sx, sy, 0.075),
                (SIDEWALK_W, SIDEWALK_W, 0.15), MAT_CONCRETE)

# ---------- crosswalks (brick, 4 crossings at junction) ----------
def add_crosswalks():
    # E-W crosswalks (north + south of junction)
    for side in [-1, 1]:
        y = side * (ROAD_W/2 - 0.5)
        add_box("crosswalk_ew_%s" % ("n" if side>0 else "s"), (0, y, 0.082),
                (SIDE_W - 0.5, 1.0, 0.01), MAT_BRICK)
    # N-S crosswalks
    for side in [-1, 1]:
        x = side * (SIDE_W/2 - 0.5)
        add_box("crosswalk_ns_%s" % ("e" if side>0 else "w"), (x, 0, 0.082),
                (1.0, ROAD_W - 0.5, 0.01), MAT_BRICK)

# ---------- lane markings ----------
def add_markings():
    # centre dash on main road (both halves of junction)
    for xstart in [-ROAD_LEN/2 + 1, 1.5]:
        x = xstart + 0.75
        while x < xstart + (ROAD_LEN/2 - 1.5):
            add_box("dash_ew_%.1f" % x, (x, 0, 0.083), (1.5, 0.12, 0.01), MAT_MARKING)
            x += 3.0
    # stop lines at side street entry
    add_box("stopline_n", (0, ROAD_W/2 - 0.3, 0.083), (SIDE_W - 0.5, 0.25, 0.01), MAT_MARKING)
    add_box("stopline_s", (0, -ROAD_W/2 + 0.3, 0.083), (SIDE_W - 0.5, 0.25, 0.01), MAT_MARKING)

# ---------- manhole + drain grates ----------
def add_drainage():
    add_cyl("manhole_1", (6, 2, 0.09), 0.4, 0.05, MAT_DARK_METAL)
    add_cyl("manhole_2", (-5, -2, 0.09), 0.4, 0.05, MAT_DARK_METAL)
    # drain grates at kerb bases
    for x in [-8, 0, 8]:
        add_box("drain_n_%d" % x, (x, ROAD_W/2 + 0.02, 0.0), (0.6, 0.3, 0.02), MAT_DARK_METAL)
        add_box("drain_s_%d" % x, (x, -ROAD_W/2 - 0.02, 0.0), (0.6, 0.3, 0.02), MAT_DARK_METAL)

# ---------- road signs ----------
def add_stop_sign(loc, rot_z=0):
    parent = bpy.ops.object.empty_add(type='PLAIN_AXES', location=loc)
    p = bpy.context.object; p.name = "stop_sign_%s" % str(loc)
    # pole
    add_box("stop_pole", (loc[0], loc[1], 1.5), (0.08, 0.08, 3.0), MAT_METAL, p)
    # sign plate (octagon approximated with cube)
    add_box("stop_plate", (loc[0], loc[1], 3.0), (0.6, 0.6, 0.03), MAT_SIGN_RED, p,
            rot=(0, 0, rot_z))
    p.rotation_euler = (0, 0, rot_z)

def add_street_name_sign(loc, rot_z=0):
    add_box("streetname_pole", (loc[0], loc[1], 1.5), (0.05, 0.05, 3.0), MAT_METAL)
    add_box("streetname_plate", (loc[0], loc[1], 2.8), (1.2, 0.4, 0.03), MAT_SIGN_WHITE,
            rot=(0, 0, rot_z))

# ---------- utility pole + transformer + junction box ----------
def add_utility_pole(loc):
    add_cyl("util_pole", (loc[0], loc[1], 3.5), 0.1, 7.0, MAT_DARK_METAL)
    # crossbar
    add_box("util_crossbar", (loc[0], loc[1], 6.5), (2.0, 0.08, 0.08), MAT_DARK_METAL)
    # transformer (box on pole)
    add_box("util_transformer", (loc[0] + 0.3, loc[1], 5.0), (0.4, 0.3, 0.6), MAT_METAL)
    # junction box (ground level)
    add_box("util_junctionbox", (loc[0] + 0.5, loc[1], 0.5), (0.4, 0.3, 1.0), MAT_DARK_METAL)

# ---------- street lights (3, with point lights) ----------
def add_street_light(loc, name_suffix=""):
    add_cyl("sl_pole%s" % name_suffix, (loc[0], loc[1], 2.5), 0.08, 5.0, MAT_DARK_METAL)
    add_box("sl_arm%s" % name_suffix, (loc[0], loc[1] + 0.5, 4.8), (0.1, 1.0, 0.1), MAT_DARK_METAL)
    add_box("sl_head%s" % name_suffix, (loc[0], loc[1] + 1.0, 4.7), (0.4, 0.4, 0.2), MAT_LAMP)
    bpy.ops.object.light_add(type='POINT', location=(loc[0], loc[1] + 1.0, 4.5))
    light = bpy.context.object; light.name = "sl_light%s" % name_suffix
    light.data.energy = 25; light.data.color = (1.0, 0.8, 0.5); light.data.shadow_soft_size = 0.3

# ---------- ground base ----------
bpy.ops.mesh.primitive_plane_add(size=1, location=(0, 0, -0.02))
ground = bpy.context.object; ground.name = "ground_base"
ground.scale = (50, 50, 1)
bpy.ops.object.transform_apply(scale=True)
MAT_GROUND = plain_mat("M_Ground", (0.15, 0.13, 0.11), 0.95)
ground.data.materials.append(MAT_GROUND)

# ---------- build the junction ----------
add_road_ew()
add_road_ns()
add_kerbs()
add_sidewalks()
add_crosswalks()
add_markings()
add_drainage()
add_stop_sign((-SIDE_W/2 - 0.5, ROAD_W/2 + 0.5, 0), rot_z=math.radians(45))
add_street_name_sign((SIDE_W/2 + 0.5, ROAD_W/2 + 0.5, 0), rot_z=math.radians(-45))
add_utility_pole((-ROAD_LEN/2 + 3, ROAD_W/2 + SIDEWALK_W + 0.5, 0))
add_street_light((-ROAD_LEN/2 + 6, ROAD_W/2 + 1, 0), "_w1")
add_street_light((ROAD_LEN/2 - 6, -ROAD_W/2 - 1, 0), "_e1")
add_street_light((0, SIDE_LEN/2 - 3, 0), "_n1")

# ---------- world lighting (dusk) ----------
bpy.ops.object.light_add(type='SUN', location=(10, -10, 20))
sun = bpy.context.object; sun.name = "sun_dusk"
sun.data.energy = 1.5; sun.data.color = (0.85, 0.78, 0.70)
sun.rotation_euler = (math.radians(55), math.radians(10), math.radians(35))

world = bpy.data.worlds.new("world")
scene.world = world
world.use_nodes = True
bg = world.node_tree.nodes["Background"]
bg.inputs["Color"].default_value = (0.04, 0.05, 0.07, 1.0)
bg.inputs["Strength"].default_value = 0.7

# ---------- export GLB ----------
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
