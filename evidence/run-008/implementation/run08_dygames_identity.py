"""
run08_dygames_identity.py — Run 08: D'YOUNGS GAMES identity
LEVERAGE: CINDER CITY · 66-Run Roadmap Run 08

Simplified: use mesh primitives to build the D'YOUNGS GAMES emblem.
"""
import bpy, bmesh, math, os, struct, wave, sys, json

OUT_BLEND = "/home/z/my-project/scripts/blender/dygames_identity.blend"
OUT_GLB = "/home/z/my-project/leverage/assets/models/dygames_emblem.glb"
OUT_STING = "/home/z/my-project/leverage/assets/audio/dygames_sting.wav"
os.makedirs(os.path.dirname(OUT_BLEND), exist_ok=True)
os.makedirs(os.path.dirname(OUT_GLB), exist_ok=True)
os.makedirs(os.path.dirname(OUT_STING), exist_ok=True)

def log(msg):
    print(f"[R08] {msg}")

log("Resetting scene...")
bpy.ops.wm.read_factory_settings(use_empty=True)
scene = bpy.context.scene
scene.unit_settings.system = 'METRIC'

# ---------- Build 'D' emblem from mesh primitives ----------
log("Building D emblem from primitives...")

# D shape: vertical bar + half-cylinder
# Vertical bar (left side of D)
bpy.ops.mesh.primitive_cube_add(size=1, location=(-0.6, 0, 0))
d_vert = bpy.context.object
d_vert.name = "D_Vertical"
d_vert.scale = (0.3, 1.4, 0.2)

# Half-cylinder (curved part of D)
bpy.ops.mesh.primitive_cylinder_add(vertices=24, radius=0.7, depth=0.2, location=(0.1, 0, 0))
d_curve = bpy.context.object
d_curve.name = "D_Curve"
d_curve.rotation_euler = (0, math.radians(90), 0)
# Bisect to keep only right half
bpy.context.view_layer.objects.active = d_curve
bpy.ops.object.mode_set(mode='EDIT')
bpy.ops.mesh.select_all(action='SELECT')
bpy.ops.mesh.bisect(plane_co=(0.1, 0, 0), plane_no=(-1, 0, 0), use_fill=True, clear_inner=True)
bpy.ops.object.mode_set(mode='OBJECT')

# Join the D parts
bpy.ops.object.select_all(action='DESELECT')
d_vert.select_set(True)
d_curve.select_set(True)
bpy.context.view_layer.objects.active = d_vert
bpy.ops.object.join()
emblem_d = bpy.context.object
emblem_d.name = "D_Emblem"

# Apostrophe (small sphere)
bpy.ops.mesh.primitive_uv_sphere_add(radius=0.1, location=(-1.1, 1.5, 0))
apostrophe = bpy.context.object
apostrophe.name = "Apostrophe"

# YOUNGS text
bpy.ops.object.text_add(location=(0.6, 0, 0))
text_obj = bpy.context.object
text_obj.name = "YOUNGS_Text"
text_obj.data.body = "YOUNGS"
text_obj.data.size = 0.5
text_obj.data.align_x = 'LEFT'
text_obj.data.extrude = 0.08
text_obj.data.bevel_depth = 0.015
bpy.ops.object.convert(target='MESH')
text_mesh = bpy.context.object
text_mesh.name = "YOUNGS_Text"

# GAMES text below
bpy.ops.object.text_add(location=(0, -1.6, 0))
games_text = bpy.context.object
games_text.name = "GAMES_Text"
games_text.data.body = "GAMES"
games_text.data.size = 0.4
games_text.data.align_x = 'CENTER'
games_text.data.extrude = 0.06
games_text.data.bevel_depth = 0.01
bpy.ops.object.convert(target='MESH')
games_mesh = bpy.context.object
games_mesh.name = "GAMES_Text"

# ---------- Materials ----------
log("Applying materials...")

gold_mat = bpy.data.materials.new(name="DY_Gold")
gold_mat.use_nodes = True
bsdf = gold_mat.node_tree.nodes.get("Principled BSDF")
if bsdf:
    bsdf.inputs["Base Color"].default_value = (0.83, 0.66, 0.27, 1.0)  # gold
    bsdf.inputs["Metallic"].default_value = 1.0
    bsdf.inputs["Roughness"].default_value = 0.25

dark_mat = bpy.data.materials.new(name="DY_Dark")
dark_mat.use_nodes = True
bsdf2 = dark_mat.node_tree.nodes.get("Principled BSDF")
if bsdf2:
    bsdf2.inputs["Base Color"].default_value = (0.06, 0.08, 0.12, 1.0)
    bsdf2.inputs["Metallic"].default_value = 0.3
    bsdf2.inputs["Roughness"].default_value = 0.4

for obj in [emblem_d, apostrophe]:
    obj.data.materials.clear()
    obj.data.materials.append(gold_mat)

for obj in [text_mesh, games_mesh]:
    obj.data.materials.clear()
    obj.data.materials.append(dark_mat)

# Parent to empty
bpy.ops.object.empty_add(type='PLAIN_AXES', location=(0, 0, 0))
root_empty = bpy.context.object
root_empty.name = "DY_GAMES_Root"

for obj in [emblem_d, apostrophe, text_mesh, games_mesh]:
    obj.parent = root_empty

# ---------- Lighting (3-point) ----------
log("Setting up 3-point lighting...")
bpy.ops.object.light_add(type='AREA', location=(3, 3, 4))
key_light = bpy.context.object
key_light.name = "Key_Light"
key_light.data.energy = 800
key_light.data.size = 3
key_light.rotation_euler = (math.radians(45), math.radians(30), math.radians(45))

bpy.ops.object.light_add(type='AREA', location=(-3, 2, 3))
fill_light = bpy.context.object
fill_light.name = "Fill_Light"
fill_light.data.energy = 300
fill_light.data.size = 4
fill_light.rotation_euler = (math.radians(50), math.radians(-30), math.radians(-45))

bpy.ops.object.light_add(type='AREA', location=(0, -3, 4))
rim_light = bpy.context.object
rim_light.name = "Rim_Light"
rim_light.data.energy = 500
rim_light.data.size = 2
rim_light.rotation_euler = (math.radians(-30), 0, math.radians(180))

# Camera
bpy.ops.object.camera_add(location=(0, -3, 5))
cam = bpy.context.object
cam.name = "Studio_Camera"
cam.rotation_euler = (math.radians(70), 0, 0)
scene.camera = cam

# ---------- Animation ----------
log("Creating animation...")
scene.frame_start = 1
scene.frame_end = 90

# Emblem rotate-in (frames 1-30)
emblem_d.rotation_euler = (0, math.radians(-90), 0)
emblem_d.keyframe_insert(data_path="rotation_euler", frame=1)
emblem_d.rotation_euler = (0, 0, 0)
emblem_d.keyframe_insert(data_path="rotation_euler", frame=30)

# Apostrophe scale-in (frames 20-40)
apostrophe.scale = (0.01, 0.01, 0.01)
apostrophe.keyframe_insert(data_path="scale", frame=20)
apostrophe.scale = (1, 1, 1)
apostrophe.keyframe_insert(data_path="scale", frame=40)

# YOUNGS text scale-in (frames 30-50)
text_mesh.scale = (0.8, 0.8, 0.8)
text_mesh.keyframe_insert(data_path="scale", frame=30)
text_mesh.scale = (1, 1, 1)
text_mesh.keyframe_insert(data_path="scale", frame=50)

# GAMES text scale-in (frames 40-60)
games_mesh.scale = (0.8, 0.8, 0.8)
games_mesh.keyframe_insert(data_path="scale", frame=40)
games_mesh.scale = (1, 1, 1)
games_mesh.keyframe_insert(data_path="scale", frame=60)

# ---------- Save .blend ----------
log(f"Saving blend: {OUT_BLEND}")
bpy.ops.wm.save_as_mainfile(filepath=OUT_BLEND)

# ---------- Export GLB (emblem only, no lights/camera) ----------
log(f"Exporting GLB: {OUT_GLB}")
bpy.ops.object.select_all(action='DESELECT')
root_empty.select_set(True)
for child in [emblem_d, apostrophe, text_mesh, games_mesh]:
    child.select_set(True)
bpy.context.view_layer.objects.active = root_empty

bpy.ops.export_scene.gltf(
    filepath=OUT_GLB,
    export_format='GLB',
    use_selection=True,
    export_apply=False,
    export_animations=True,
    export_animation_mode='ACTIONS',
    export_skins=False,
    export_morph=False,
    export_cameras=False,
    export_lights=False,
)

# ---------- Synthesize sound sting ----------
log("Synthesizing sound sting...")
sample_rate = 44100
duration_s = 1.5
num_samples = int(sample_rate * duration_s)

samples = []
for i in range(num_samples):
    t = i / sample_rate
    if t < 0.1:
        env = t / 0.1
    elif t > duration_s - 0.3:
        env = max(0, (duration_s - t) / 0.3)
    else:
        env = 1.0
    note_c4 = math.sin(2 * math.pi * 261.63 * t) * (1.0 if t > 0.0 else 0)
    note_e4 = math.sin(2 * math.pi * 329.63 * t) * (1.0 if t > 0.3 else 0)
    note_g4 = math.sin(2 * math.pi * 392.00 * t) * (1.0 if t > 0.6 else 0)
    note_c5 = math.sin(2 * math.pi * 523.25 * t) * (1.0 if t > 0.9 else 0)
    value = (note_c4 + note_e4 + note_g4 + note_c5) * env * 0.15
    if value > 0.9: value = 0.9
    if value < -0.9: value = -0.9
    samples.append(int(value * 32767))

with wave.open(OUT_STING, 'w') as w:
    w.setnchannels(1)
    w.setsampwidth(2)
    w.setframerate(sample_rate)
    w.writeframes(struct.pack(f'<{len(samples)}h', *samples))

log(f"Sting written: {OUT_STING} ({os.path.getsize(OUT_STING)} bytes)")

# Verify GLB
if os.path.exists(OUT_GLB):
    sz = os.path.getsize(OUT_GLB)
    log(f"GLB exported: {sz} bytes ({sz/1024:.1f} KB)")
    with open(OUT_GLB, 'rb') as f:
        f.read(12)
        cl = struct.unpack('<I', f.read(4))[0]
        f.read(4)
        j = json.loads(f.read(cl).decode())
    n_meshes = len(j.get('meshes', []))
    n_anims = len(j.get('animations', []))
    n_materials = len(j.get('materials', []))
    n_nodes = len(j.get('nodes', []))
    log(f"GLB structure: {n_nodes} nodes, {n_meshes} meshes, {n_materials} materials, {n_anims} animations")
else:
    log("ERROR: GLB export failed")
    sys.exit(1)

log("=== RUN 08 D'YOUNGS GAMES IDENTITY COMPLETE ===")
