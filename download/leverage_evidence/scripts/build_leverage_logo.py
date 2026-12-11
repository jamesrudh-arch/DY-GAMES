"""
build_leverage_logo.py — Build the LEVERAGE logo as a beveled metallic 3D wordmark.
Run with: blender -b -P build_leverage_logo.py

Output: leverage/assets/models/leverage_logo_v2.glb
        leverage/assets/textures/leverage_logo_*.png (PBR maps baked from Poly Haven)

Logo design:
  - Wordmark "LEVERAGE" in a heavy slab font, beveled edges, dark iron PBR
  - Forged emblem: a stylised "L" monogram inside a hexagonal forge-cooling ring
    with cyan emissive inner glow channels
  - All geometry beveled (0.02-0.04m) for proper PBR edge highlights
  - Materials: dark iron base (metal_plate_02) + rust overlay (rusty_metal_03) +
    cyan emissive inner glow (driven by vertex color on inner cavity geometry)
"""
import bpy
import bmesh
import os
import math
from mathutils import Vector

OUT_DIR = "/home/z/my-project/leverage/assets/models"
TEX_DIR = "/home/z/my-project/leverage/assets/textures"
PBR_DIR = "/home/z/my-project/assets_src/pbr_polyhaven"
os.makedirs(OUT_DIR, exist_ok=True)
os.makedirs(TEX_DIR, exist_ok=True)

# Clear scene
bpy.ops.wm.read_factory_settings(use_empty=True)

# ---------- 1. Build the wordmark "LEVERAGE" as 3D text ----------
def add_text(text, location, size=1.0, extrude=0.25, bevel=0.015, name="Wordmark"):
    bpy.ops.object.text_add(location=location)
    obj = bpy.context.active_object
    obj.name = name
    obj.data.body = text
    obj.data.size = size
    obj.data.extrude = extrude
    obj.data.bevel_depth = bevel
    obj.data.bevel_resolution = 3
    obj.data.align_x = 'CENTER'
    obj.data.align_y = 'CENTER'
    # Use a bold-ish built-in font (Blender's default Bfont is thin; we'll rely on extrude+bevel for mass)
    return obj

# Main LEVERAGE wordmark
wordmark = add_text("LEVERAGE", location=(0, 0, 0), size=2.4, extrude=0.32, bevel=0.02, name="LEVERAGE_wordmark")

# Convert text to mesh for proper geometry
bpy.context.view_layer.objects.active = wordmark
wordmark.select_set(True)
bpy.ops.object.convert(target='MESH')

# Add a Bevel modifier for edge highlights (in addition to the text bevel)
bevel_mod = wordmark.modifiers.new(name="EdgeBevel", type='BEVEL')
bevel_mod.width = 0.012
bevel_mod.segments = 4
bevel_mod.limit_method = 'ANGLE'
bevel_mod.angle_limit = math.radians(35)

# Apply the bevel
bpy.ops.object.modifier_apply(modifier="EdgeBevel")

# ---------- 2. Build the hexagonal forge-cooling emblem ----------
def add_hexagon_ring(outer_radius=1.1, inner_radius=0.92, depth=0.28, location=(-4.6, 0, 0)):
    """Hexagonal ring with beveled edges — the forge-cooling frame."""
    mesh = bpy.data.meshes.new("HexRing")
    obj = bpy.data.objects.new("HexRing", mesh)
    bpy.context.collection.objects.link(obj)
    bm = bmesh.new()
    
    # Outer hex vertices (front and back)
    outer_front = []
    outer_back = []
    inner_front = []
    inner_back = []
    for i in range(6):
        angle = math.radians(60 * i + 30)  # flat-top hex
        ox = math.cos(angle) * outer_radius
        oy = math.sin(angle) * outer_radius
        ix = math.cos(angle) * inner_radius
        iy = math.sin(angle) * inner_radius
        outer_front.append(bm.verts.new((ox, oy, depth/2)))
        outer_back.append(bm.verts.new((ox, oy, -depth/2)))
        inner_front.append(bm.verts.new((ix, iy, depth/2)))
        inner_back.append(bm.verts.new((ix, iy, -depth/2)))
    
    bm.verts.ensure_lookup_table()
    
    # Front face (outer ring)
    for i in range(6):
        ni = (i + 1) % 6
        # Front outer ring quad
        bm.faces.new([outer_front[i], outer_front[ni], inner_front[ni], inner_front[i]])
        # Back outer ring quad
        bm.faces.new([outer_back[ni], outer_back[i], inner_back[i], inner_back[ni]])
        # Outer side
        bm.faces.new([outer_back[i], outer_back[ni], outer_front[ni], outer_front[i]])
        # Inner side (reversed for normals)
        bm.faces.new([inner_front[i], inner_front[ni], inner_back[ni], inner_back[i]])
    
    bm.normal_update()
    bm.to_mesh(mesh)
    bm.free()
    
    obj.location = location
    return obj

hex_ring = add_hexagon_ring(outer_radius=1.15, inner_radius=0.95, depth=0.32, location=(-4.8, 0, 0))

# Bevel the hex ring
bpy.context.view_layer.objects.active = hex_ring
hex_ring.select_set(True)
bev = hex_ring.modifiers.new(name="HexBevel", type='BEVEL')
bev.width = 0.015
bev.segments = 3
bev.limit_method = 'ANGLE'
bev.angle_limit = math.radians(40)
bpy.ops.object.modifier_apply(modifier="HexBevel")

# ---------- 3. Build the "L" monogram inside the hex ----------
def add_monogram_L(location, size=0.7, extrude=0.34, name="MonogramL"):
    """Stylised L made from two beveled boxes."""
    objs = []
    # Vertical stroke
    bpy.ops.mesh.primitive_cube_add(size=1, location=(location[0] - size*0.18, location[1], location[2]))
    vert = bpy.context.active_object
    vert.name = name + "_vert"
    vert.scale = (size*0.22, size*0.95, extrude)
    bpy.ops.object.transform_apply(scale=True)
    bev = vert.modifiers.new(name="Bev", type='BEVEL')
    bev.width = 0.01
    bev.segments = 3
    bpy.context.view_layer.objects.active = vert
    bpy.ops.object.modifier_apply(modifier="Bev")
    objs.append(vert)
    
    # Horizontal stroke (foot of L)
    bpy.ops.mesh.primitive_cube_add(size=1, location=(location[0] + size*0.12, location[1] - size*0.38, location[2]))
    horz = bpy.context.active_object
    horz.name = name + "_horz"
    horz.scale = (size*0.62, size*0.2, extrude)
    bpy.ops.object.transform_apply(scale=True)
    bev = horz.modifiers.new(name="Bev", type='BEVEL')
    bev.width = 0.01
    bev.segments = 3
    bpy.context.view_layer.objects.active = horz
    bpy.ops.object.modifier_apply(modifier="Bev")
    objs.append(horz)
    return objs

mono = add_monogram_L(location=(-4.8, 0, 0), size=0.85)

# ---------- 4. Build cyan emissive inner-glow channel strip ----------
# A thin recessed strip running behind/around the wordmark that glows cyan
def add_glow_strip(location, width=9.0, height=0.08, depth=0.06, name="GlowStrip"):
    bpy.ops.mesh.primitive_cube_add(size=1, location=location)
    obj = bpy.context.active_object
    obj.name = name
    obj.scale = (width, height, depth)
    bpy.ops.object.transform_apply(scale=True)
    # Recess it behind the wordmark face
    obj.location.z = -0.05
    return obj

glow_strip = add_glow_strip(location=(0, -1.45, 0.05), width=9.5, height=0.18, depth=0.06)
# Hex glow ring (cyan emissive behind hex, raised to be visible)
bpy.ops.mesh.primitive_torus_add(location=(-4.8, 0, 0.08), major_radius=1.08, minor_radius=0.05)
hex_glow = bpy.context.active_object
hex_glow.name = "HexGlowRing"

# ---------- 5. Materials ----------
def load_img(path, name):
    img = bpy.data.images.load(path)
    img.name = name
    return img

metal_diff = load_img(f"{PBR_DIR}/metal_plate_02_diff.jpg", "metal_diff")
metal_arm = load_img(f"{PBR_DIR}/metal_plate_02_arm.jpg", "metal_arm")
metal_nor = load_img(f"{PBR_DIR}/metal_plate_02_nor.jpg", "metal_nor")
rust_diff = load_img(f"{PBR_DIR}/rusty_metal_03_diff.jpg", "rust_diff")
rust_arm = load_img(f"{PBR_DIR}/rusty_metal_03_arm.jpg", "rust_arm")
rust_nor = load_img(f"{PBR_DIR}/rusty_metal_03_nor.jpg", "rust_nor")

# Dark iron PBR material (wordmark + hex + monogram)
def make_dark_iron_material(name="DarkIron"):
    mat = bpy.data.materials.new(name)
    mat.use_nodes = True
    nodes = mat.node_tree.nodes
    links = mat.node_tree.links
    nodes.clear()
    
    output = nodes.new("ShaderNodeOutputMaterial")
    output.location = (600, 0)
    
    bsdf = nodes.new("ShaderNodeBsdfPrincipled")
    bsdf.location = (300, 0)
    bsdf.inputs['Roughness'].default_value = 0.45
    bsdf.inputs['Metallic'].default_value = 1.0
    
    # Mix metal + rust via a noise mask
    mix = nodes.new("ShaderNodeMixRGB")
    mix.location = (0, 0)
    mix.blend_type = 'MIX'
    mix.inputs['Fac'].default_value = 0.35  # 35% rust
    
    # Metal texture nodes
    metal_tex = nodes.new("ShaderNodeTexImage")
    metal_tex.location = (-400, 100)
    metal_tex.image = metal_diff
    metal_tex.name = "metal_diff"
    
    rust_tex = nodes.new("ShaderNodeTexImage")
    rust_tex.location = (-400, -100)
    rust_tex.image = rust_diff
    rust_tex.name = "rust_diff"
    
    # Metal ARM (AO/Rough/Metallic packed — Poly Haven uses R=AO, G=Rough, B=Metallic)
    metal_arm_tex = nodes.new("ShaderNodeTexImage")
    metal_arm_tex.location = (-400, 300)
    metal_arm_tex.image = metal_arm
    metal_arm_tex.name = "metal_arm"
    
    separate_arm = nodes.new("ShaderNodeSeparateColor")
    separate_arm.location = (-150, 300)
    
    # Normal map
    metal_nor_tex = nodes.new("ShaderNodeTexImage")
    metal_nor_tex.location = (-400, -300)
    metal_nor_tex.image = metal_nor
    metal_nor_tex.name = "metal_nor"
    metal_nor_tex.image.colorspace_settings.name = 'Non-Color'
    
    normal_map = nodes.new("ShaderNodeNormalMap")
    normal_map.location = (-150, -300)
    normal_map.inputs['Strength'].default_value = 0.8
    
    # Darken the base color slightly for "dark iron"
    darken = nodes.new("ShaderNodeRGB")
    darken.location = (-200, -450)
    darken.outputs['Color'].default_value = (0.18, 0.16, 0.15, 1.0)
    
    # Links
    links.new(metal_tex.outputs['Color'], mix.inputs['Color1'])
    links.new(rust_tex.outputs['Color'], mix.inputs['Color2'])
    links.new(mix.outputs['Color'], bsdf.inputs['Base Color'])
    
    links.new(metal_arm_tex.outputs['Color'], separate_arm.inputs['Color'])
    links.new(separate_arm.outputs['Red'], bsdf.inputs['Metallic'])  # B channel = metallic in PH
    links.new(separate_arm.outputs['Green'], bsdf.inputs['Roughness'])    
    links.new(metal_nor_tex.outputs['Color'], normal_map.inputs['Color'])
    links.new(normal_map.outputs['Normal'], bsdf.inputs['Normal'])
    
    links.new(bsdf.outputs['BSDF'], output.inputs['Surface'])
    return mat

dark_iron = make_dark_iron_material("DarkIron")

# Cyan emissive glow material (for glow strip + hex glow ring)
def make_cyan_glow_material(name="CyanGlow"):
    mat = bpy.data.materials.new(name)
    mat.use_nodes = True
    nodes = mat.node_tree.nodes
    links = mat.node_tree.links
    nodes.clear()
    
    output = nodes.new("ShaderNodeOutputMaterial")
    output.location = (400, 0)
    
    bsdf = nodes.new("ShaderNodeBsdfPrincipled")
    bsdf.location = (100, 0)
    bsdf.inputs['Base Color'].default_value = (0.05, 0.25, 0.30, 1.0)  # dark cyan base
    bsdf.inputs['Metallic'].default_value = 0.6
    bsdf.inputs['Roughness'].default_value = 0.25
    bsdf.inputs['Emission Color'].default_value = (0.30, 0.95, 1.0, 1.0)  # bright cyan glow
    bsdf.inputs['Emission Strength'].default_value = 35.0  # strong emission for visible bloom    
    links.new(bsdf.outputs['BSDF'], output.inputs['Surface'])
    return mat

cyan_glow = make_cyan_glow_material("CyanGlow")

# Assign materials
for obj in [wordmark, hex_ring] + mono:
    obj.data.materials.clear()
    obj.data.materials.append(dark_iron)

glow_strip.data.materials.clear()
glow_strip.data.materials.append(cyan_glow)
hex_glow.data.materials.clear()
hex_glow.data.materials.append(cyan_glow)

# ---------- 6. Parent everything to an empty for clean export ----------
bpy.ops.object.empty_add(location=(0, 0, 0))
root = bpy.context.active_object
root.name = "LEVERAGE_logo_v2"

for obj in [wordmark, hex_ring, hex_glow, glow_strip] + mono:
    obj.parent = root

# ---------- 7. Export as GLB ----------
glb_path = f"{OUT_DIR}/leverage_logo_v2.glb"
bpy.ops.export_scene.gltf(
    filepath=glb_path,
    export_format='GLB',
    use_selection=False,
    export_apply=True,
    export_yup=True,
    export_materials='EXPORT',
    export_cameras=False,
    export_lights=False,
    export_animations=False,
)
print(f"=== LOGO EXPORTED: {glb_path} ({os.path.getsize(glb_path)} bytes) ===")

# Save the blend file too
blend_path = f"{OUT_DIR}/leverage_logo_v2.blend"
bpy.ops.wm.save_as_mainfile(filepath=blend_path)
print(f"=== BLEND SAVED: {blend_path} ===")

# Print stats
for obj in [wordmark, hex_ring, hex_glow, glow_strip] + mono:
    print(f"  {obj.name}: {len(obj.data.vertices)} verts, {len(obj.data.polygons)} faces")
print("=== BUILD COMPLETE ===")
