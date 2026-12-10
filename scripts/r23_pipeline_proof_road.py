"""
r23_pipeline_proof_road.py — R23 pipeline proof + R24 road pilot foundation
LEVERAGE: CINDER CITY · Arena R1.6 §8.6 + §1.12 R23/R24

Proves the full asset-first pipeline:
  1. Load real CC0 PBR asphalt texture (Poly Haven aerial_asphalt_01)
  2. Author a real road segment in Blender with proper geometry:
     - road surface with crown/camber (not flat)
     - kerbs
     - sidewalk
     - drainage gutter
     - lane markings
  3. Apply PBR material (albedo + normal + roughness + AO)
  4. Export GLB
  5. (External) validate with gltf-validator
  6. (External) import into Godot 4.7.2 + render

Run: blender-5.2.5-linux-x64/blender --background --python r23_pipeline_proof_road.py
"""
import bpy, bmesh, math, os, sys

# Paths
PBR_DIR = "/home/z/my-project/leverage/assets/pbr/asphalt"
OUT_GLB = "/home/z/my-project/leverage/assets/models/road_segment_pilot.glb"
os.makedirs(os.path.dirname(OUT_GLB), exist_ok=True)

# ---------- clean scene ----------
bpy.ops.wm.read_factory_settings(use_empty=True)
scene = bpy.context.scene
scene.unit_settings.system = 'METRIC'
scene.unit_settings.length_unit = 'METERS'
for o in list(bpy.data.objects): bpy.data.objects.remove(o, do_unlink=True)
for m in list(bpy.data.materials): bpy.data.materials.remove(m, do_unlink=True)
for img in list(bpy.data.images): bpy.data.images.remove(img, do_unlink=True)

# ---------- load PBR textures ----------
def load_tex(name):
    path = os.path.join(PBR_DIR, name)
    if not os.path.exists(path):
        print("WARNING: missing texture", path)
        return None
    img = bpy.data.images.load(path)
    img.name = name
    # image texture settings
    img.colorspace_settings.name = 'Non-Color' if 'normal' in name.lower() else 'sRGB'
    return img

albedo_img = load_tex("albedo.jpg")
normal_img = load_tex("normal_gl.jpg")
roughness_img = load_tex("roughness.jpg")
ao_img = load_tex("ao.jpg")
print("Loaded PBR:", albedo_img is not None, normal_img is not None, roughness_img is not None, ao_img is not None)

# ---------- PBR asphalt material ----------
def make_asphalt_material():
    mat = bpy.data.materials.new("M_Road_Asphalt")
    mat.use_nodes = True
    nt = mat.node_tree
    for n in list(nt.nodes): nt.nodes.remove(n)
    
    output = nt.nodes.new("ShaderNodeOutputMaterial")
    output.location = (600, 0)
    bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")
    bsdf.location = (300, 0)
    
    # albedo
    if albedo_img:
        tex_albedo = nt.nodes.new("ShaderNodeTexImage")
        tex_albedo.image = albedo_img
        tex_albedo.location = (-400, 200)
        nt.links.new(tex_albedo.outputs["Color"], bsdf.inputs["Base Color"])
        # AO multiply
        if ao_img:
            tex_ao = nt.nodes.new("ShaderNodeTexImage")
            tex_ao.image = ao_img
            tex_ao.location = (-400, -100)
            mix_ao = nt.nodes.new("ShaderNodeMixRGB")
            mix_ao.blend_type = 'MULTIPLY'
            mix_ao.inputs["Fac"].default_value = 0.5
            mix_ao.location = (-100, 100)
            nt.links.new(tex_albedo.outputs["Color"], mix_ao.inputs["Color1"])
            nt.links.new(tex_ao.outputs["Color"], mix_ao.inputs["Color2"])
            nt.links.new(mix_ao.outputs["Color"], bsdf.inputs["Base Color"])
    
    # roughness
    if roughness_img:
        tex_rough = nt.nodes.new("ShaderNodeTexImage")
        tex_rough.image = roughness_img
        tex_rough.location = (-400, -300)
        nt.links.new(tex_rough.outputs["Color"], bsdf.inputs["Roughness"])
    else:
        bsdf.inputs["Roughness"].default_value = 0.85
    
    # normal map
    if normal_img:
        tex_normal = nt.nodes.new("ShaderNodeTexImage")
        tex_normal.image = normal_img
        tex_normal.location = (-400, -500)
        normal_map = nt.nodes.new("ShaderNodeNormalMap")
        normal_map.inputs["Strength"].default_value = 0.8
        normal_map.location = (-100, -500)
        nt.links.new(tex_normal.outputs["Color"], normal_map.inputs["Color"])
        nt.links.new(normal_map.outputs["Normal"], bsdf.inputs["Normal"])
    
    nt.links.new(bsdf.outputs["BSDF"], output.inputs["Surface"])
    return mat

MAT_ASPHALT = make_asphalt_material()

# concrete material (kerbs/sidewalk) — simple PBR without textures for now
def make_concrete_material(color=(0.55, 0.52, 0.48), rough=0.9):
    m = bpy.data.materials.new("M_Concrete")
    m.use_nodes = True
    bsdf = m.node_tree.nodes["Principled BSDF"]
    bsdf.inputs["Base Color"].default_value = (*color, 1.0)
    bsdf.inputs["Roughness"].default_value = rough
    return m

MAT_KERB = make_concrete_material((0.35, 0.35, 0.37), 0.85)
MAT_SIDEWALK = make_concrete_material((0.60, 0.58, 0.54), 0.95)
MAT_GUTTER = make_concrete_material((0.20, 0.20, 0.22), 0.9)
MAT_MARKING = make_concrete_material((0.90, 0.88, 0.75), 0.6)

# ---------- road geometry with crown/camber ----------
# A real road is not flat: it has a crown (slight upward curve in the centre
# for drainage) and camber (slope toward the kerbs). We build this as a
# subdivided plane with vertex Z displacement.

ROAD_LENGTH = 20.0   # metres
ROAD_WIDTH = 8.0     # metres (2 lanes)
SIDEWALK_WIDTH = 2.0
CROWN_HEIGHT = 0.08  # 8cm crown for drainage

def add_road_surface():
    """Road surface with crown/camber: subdivided plane, Z displaced to crown."""
    bpy.ops.mesh.primitive_plane_add(size=1, location=(0, 0, 0))
    obj = bpy.context.object
    obj.name = "road_surface"
    obj.scale = (ROAD_LENGTH, ROAD_WIDTH, 1)
    bpy.ops.object.transform_apply(scale=True)
    
    # subdivide for crown displacement
    bpy.context.view_layer.objects.active = obj
    bpy.ops.object.mode_set(mode='EDIT')
    bm = bmesh.from_edit_mesh(obj.data)
    # subdivide along X (length) and Y (width)
    bmesh.ops.subdivide_edges(bm, edges=bm.edges, cuts=20, use_grid_fill=True)
    bmesh.update_edit_mesh(obj.data)
    bpy.ops.object.mode_set(mode='OBJECT')
    
    # apply crown: Z = CROWN_HEIGHT * (1 - (2*y/WIDTH)^2)
    mesh = obj.data
    for v in mesh.vertices:
        # y in local coords (already applied scale, so y is in [-4, 4])
        y_norm = v.co.y / (ROAD_WIDTH / 2)
        v.co.z = CROWN_HEIGHT * (1.0 - y_norm * y_norm)
    
    obj.data.materials.append(MAT_ASPHALT)
    # set UVs to tile the texture (road is long, so tile along X)
    mesh.uv_layers.new(name="UVMap")
    for uv_layer in mesh.uv_layers:
        for i, loop in enumerate(mesh.loops):
            v = mesh.vertices[loop.vertex_index]
            # tile: 4 tiles along length, 1 across width
            uv_layer.data[i].uv = (v.co.x / (ROAD_LENGTH/4), v.co.y / (ROAD_WIDTH/2))
    return obj

def add_kerb(side=1):
    """Concrete kerb along one side of the road."""
    y = side * (ROAD_WIDTH/2 + 0.15)
    bpy.ops.mesh.primitive_cube_add(size=1, location=(0, y, 0.075))
    obj = bpy.context.object
    obj.name = "kerb_%s" % ("r" if side > 0 else "l")
    obj.scale = (ROAD_LENGTH, 0.3, 0.15)
    bpy.ops.object.transform_apply(scale=True)
    obj.data.materials.append(MAT_KERB)
    return obj

def add_sidewalk(side=1):
    """Raised sidewalk beside the kerb."""
    y = side * (ROAD_WIDTH/2 + 0.3 + SIDEWALK_WIDTH/2)
    bpy.ops.mesh.primitive_cube_add(size=1, location=(0, y, 0.075))
    obj = bpy.context.object
    obj.name = "sidewalk_%s" % ("r" if side > 0 else "l")
    obj.scale = (ROAD_LENGTH, SIDEWALK_WIDTH, 0.15)
    bpy.ops.object.transform_apply(scale=True)
    obj.data.materials.append(MAT_SIDEWALK)
    return obj

def add_gutter(side=1):
    """Drainage gutter channel at the kerb base."""
    y = side * (ROAD_WIDTH/2 + 0.02)
    bpy.ops.mesh.primitive_cube_add(size=1, location=(0, y, -0.03))
    obj = bpy.context.object
    obj.name = "gutter_%s" % ("r" if side > 0 else "l")
    obj.scale = (ROAD_LENGTH, 0.15, 0.06)
    bpy.ops.object.transform_apply(scale=True)
    obj.data.materials.append(MAT_GUTTER)
    return obj

def add_lane_marking():
    """Centre lane marking (dashed white line)."""
    # dashed: 5 segments with gaps
    dash_len = 1.5
    gap_len = 1.5
    x = -ROAD_LENGTH/2 + dash_len/2
    while x < ROAD_LENGTH/2:
        bpy.ops.mesh.primitive_cube_add(size=1, location=(x, 0, 0.082))
        obj = bpy.context.object
        obj.name = "marking_dash_%.1f" % x
        obj.scale = (dash_len, 0.12, 0.01)
        bpy.ops.object.transform_apply(scale=True)
        obj.data.materials.append(MAT_MARKING)
        x += dash_len + gap_len

def add_manhole():
    """Manhole cover in the road."""
    bpy.ops.mesh.primitive_cylinder_add(radius=0.4, depth=0.05, location=(5, 2, 0.09))
    obj = bpy.context.object
    obj.name = "manhole"
    obj.data.materials.append(MAT_GUTTER)

def add_drain_grate(side=1):
    """Drain grate in the gutter."""
    y = side * (ROAD_WIDTH/2 + 0.05)
    bpy.ops.mesh.primitive_cube_add(size=1, location=(8, y, 0.0))
    obj = bpy.context.object
    obj.name = "drain_grate_%s" % ("r" if side > 0 else "l")
    obj.scale = (0.6, 0.3, 0.02)
    bpy.ops.object.transform_apply(scale=True)
    obj.data.materials.append(MAT_GUTTER)

def add_street_light(side=1, x=0):
    """A street light pole."""
    y = side * (ROAD_WIDTH/2 + SIDEWALK_WIDTH + 0.3)
    bpy.ops.mesh.primitive_cylinder_add(radius=0.08, depth=5.0, location=(x, y, 2.5))
    pole = bpy.context.object
    pole.name = "streetlight_pole_%.0f_%s" % (x, "r" if side > 0 else "l")
    pole.data.materials.append(MAT_KERB)
    # lamp head
    bpy.ops.mesh.primitive_cube_add(size=1, location=(x, y - 0.3, 4.9))
    head = bpy.context.object
    head.name = "streetlight_head_%.0f_%s" % (x, "r" if side > 0 else "l")
    head.scale = (0.3, 0.6, 0.2)
    bpy.ops.object.transform_apply(scale=True)
    # emissive lamp material
    lamp_mat = bpy.data.materials.new("M_Lamp")
    lamp_mat.use_nodes = True
    bsdf = lamp_mat.node_tree.nodes["Principled BSDF"]
    bsdf.inputs["Base Color"].default_value = (1.0, 0.85, 0.55, 1.0)
    bsdf.inputs["Emission Color"].default_value = (1.0, 0.85, 0.55, 1.0)
    bsdf.inputs["Emission Strength"].default_value = 5.0
    head.data.materials.append(lamp_mat)
    # actual point light
    bpy.ops.object.light_add(type='POINT', location=(x, y - 0.3, 4.7))
    light = bpy.context.object
    light.name = "streetlight_light_%.0f_%s" % (x, "r" if side > 0 else "l")
    light.data.energy = 30
    light.data.color = (1.0, 0.8, 0.5)

# ---------- ground plane (dirt/grass beside sidewalk) ----------
bpy.ops.mesh.primitive_plane_add(size=1, location=(0, 0, -0.01))
ground = bpy.context.object
ground.name = "ground_base"
ground.scale = (ROAD_LENGTH + 20, ROAD_WIDTH + 2*SIDEWALK_WIDTH + 6, 1)
bpy.ops.object.transform_apply(scale=True)
ground_mat = make_concrete_material((0.18, 0.16, 0.14), 0.95)
ground.data.materials.append(ground_mat)

# ---------- build the road segment ----------
add_road_surface()
add_kerb(1); add_kerb(-1)
add_sidewalk(1); add_sidewalk(-1)
add_gutter(1); add_gutter(-1)
add_lane_marking()
add_manhole()
add_drain_grate(1)
add_street_light(1, -8)
add_street_light(-1, 8)
add_street_light(1, 8)

# ---------- world lighting (dusk) ----------
bpy.ops.object.light_add(type='SUN', location=(10, -10, 20))
sun = bpy.context.object; sun.name = "sun_dusk"
sun.data.energy = 1.5
sun.data.color = (0.85, 0.78, 0.70)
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
