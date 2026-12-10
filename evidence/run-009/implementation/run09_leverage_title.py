"""
run09_leverage_title.py — Run 09: LEVERAGE title
LEVERAGE: CINDER CITY · 66-Run Roadmap Run 09

Creates bespoke title typography + 3D LEVERAGE/CINDER CITY lockup with:
  - Custom extruded text meshes (LEVERAGE on top, CINDER CITY below)
  - Gold + cyan accent materials (matching studio identity palette)
  - 3-point cinematic lighting
  - Camera animation (slow push-in)
  - Title reveal animation (text rises into frame)
  - Title sound (synthesized impact + sustain)

Outputs:
  scripts/blender/leverage_title.blend
  leverage/assets/models/leverage_title.glb
  leverage/assets/audio/leverage_title.wav
"""
import bpy, math, os, struct, wave, sys, json

OUT_BLEND = "/home/z/my-project/scripts/blender/leverage_title.blend"
OUT_GLB = "/home/z/my-project/leverage/assets/models/leverage_title.glb"
OUT_WAV = "/home/z/my-project/leverage/assets/audio/leverage_title.wav"
os.makedirs(os.path.dirname(OUT_BLEND), exist_ok=True)
os.makedirs(os.path.dirname(OUT_GLB), exist_ok=True)
os.makedirs(os.path.dirname(OUT_WAV), exist_ok=True)

def log(msg):
    print(f"[R09] {msg}")

log("Resetting scene...")
bpy.ops.wm.read_factory_settings(use_empty=True)
scene = bpy.context.scene
scene.unit_settings.system = 'METRIC'

# ---------- LEVERAGE text ----------
log("Building LEVERAGE title...")
bpy.ops.object.text_add(location=(0, 0.8, 0))
lev_text = bpy.context.object
lev_text.name = "LEVERAGE_Text"
lev_text.data.body = "LEVERAGE"
lev_text.data.size = 1.2
lev_text.data.align_x = 'CENTER'
lev_text.data.extrude = 0.15
lev_text.data.bevel_depth = 0.02
bpy.ops.object.convert(target='MESH')
lev_mesh = bpy.context.object
lev_mesh.name = "LEVERAGE_Text"

# ---------- CINDER CITY text ----------
bpy.ops.object.text_add(location=(0, -0.8, 0))
cc_text = bpy.context.object
cc_text.name = "CINDER_CITY_Text"
cc_text.data.body = "CINDER CITY"
cc_text.data.size = 0.6
cc_text.data.align_x = 'CENTER'
cc_text.data.extrude = 0.08
cc_text.data.bevel_depth = 0.012
bpy.ops.object.convert(target='MESH')
cc_mesh = bpy.context.object
cc_mesh.name = "CINDER_CITY_Text"

# ---------- Divider line ----------
bpy.ops.mesh.primitive_cube_add(size=1, location=(0, 0, 0))
divider = bpy.context.object
divider.name = "Divider"
divider.scale = (3.5, 0.03, 0.04)

# ---------- Materials ----------
log("Applying materials...")

# Gold for LEVERAGE (matches D'YOUNGS identity)
gold_mat = bpy.data.materials.new(name="Title_Gold")
gold_mat.use_nodes = True
bsdf = gold_mat.node_tree.nodes.get("Principled BSDF")
if bsdf:
    bsdf.inputs["Base Color"].default_value = (0.83, 0.66, 0.27, 1.0)
    bsdf.inputs["Metallic"].default_value = 1.0
    bsdf.inputs["Roughness"].default_value = 0.20

# Cyan accent for CINDER CITY (fire/ember theme)
cyan_mat = bpy.data.materials.new(name="Title_Cyan")
cyan_mat.use_nodes = True
bsdf2 = cyan_mat.node_tree.nodes.get("Principled BSDF")
if bsdf2:
    bsdf2.inputs["Base Color"].default_value = (0.44, 0.84, 0.91, 1.0)  # cyan
    bsdf2.inputs["Metallic"].default_value = 0.8
    bsdf2.inputs["Roughness"].default_value = 0.30
    # Emission for glow
    if "Emission" in bsdf2.inputs:
        bsdf2.inputs["Emission"].default_value = (0.3, 0.6, 0.7, 1.0)
    if "Emission Strength" in bsdf2.inputs:
        bsdf2.inputs["Emission Strength"].default_value = 0.5

# Divider: dark metallic
divider_mat = bpy.data.materials.new(name="Title_Divider")
divider_mat.use_nodes = True
bsdf3 = divider_mat.node_tree.nodes.get("Principled BSDF")
if bsdf3:
    bsdf3.inputs["Base Color"].default_value = (0.10, 0.10, 0.12, 1.0)
    bsdf3.inputs["Metallic"].default_value = 0.9
    bsdf3.inputs["Roughness"].default_value = 0.35

lev_mesh.data.materials.clear()
lev_mesh.data.materials.append(gold_mat)
cc_mesh.data.materials.clear()
cc_mesh.data.materials.append(cyan_mat)
divider.data.materials.clear()
divider.data.materials.append(divider_mat)

# Parent to empty
bpy.ops.object.empty_add(type='PLAIN_AXES', location=(0, 0, 0))
root_empty = bpy.context.object
root_empty.name = "Title_Root"
for obj in [lev_mesh, cc_mesh, divider]:
    obj.parent = root_empty

# ---------- Cinematic lighting ----------
log("Setting up cinematic lighting...")
bpy.ops.object.light_add(type='AREA', location=(2, 2, 4))
key = bpy.context.object
key.name = "Key_Light"
key.data.energy = 1200
key.data.size = 4
key.rotation_euler = (math.radians(40), math.radians(20), math.radians(30))
key.data.color = (1.0, 0.92, 0.78)  # warm

bpy.ops.object.light_add(type='AREA', location=(-3, 1, 3))
fill = bpy.context.object
fill.name = "Fill_Light"
fill.data.energy = 400
fill.data.size = 5
fill.rotation_euler = (math.radians(45), math.radians(-25), math.radians(-30))
fill.data.color = (0.6, 0.75, 1.0)  # cool

bpy.ops.object.light_add(type='SPOT', location=(0, -4, 2))
rim = bpy.context.object
rim.name = "Rim_Spot"
rim.data.energy = 800
rim.data.spot_size = math.radians(60)
rim.rotation_euler = (math.radians(-50), 0, 0)
rim.data.color = (0.5, 0.85, 1.0)  # cyan rim

# Camera
bpy.ops.object.camera_add(location=(0, -5, 1.5))
cam = bpy.context.object
cam.name = "Title_Camera"
cam.rotation_euler = (math.radians(75), 0, 0)
cam.data.lens = 50
scene.camera = cam

# ---------- Animation ----------
log("Creating animation...")
scene.frame_start = 1
scene.frame_end = 120

# LEVERAGE rises from below (frames 1-30)
lev_mesh.location.y = -3.0
lev_mesh.keyframe_insert(data_path="location", frame=1)
lev_mesh.location.y = 0.8
lev_mesh.keyframe_insert(data_path="location", frame=30)

# CINDER CITY rises from below (frames 20-40)
cc_mesh.location.y = -3.0
cc_mesh.keyframe_insert(data_path="location", frame=20)
cc_mesh.location.y = -0.8
cc_mesh.keyframe_insert(data_path="location", frame=40)

# Divider scales in (frames 35-50)
divider.scale.x = 0.01
divider.keyframe_insert(data_path="scale", frame=35)
divider.scale.x = 3.5
divider.keyframe_insert(data_path="scale", frame=50)

# Camera slow push-in (frames 1-120)
cam.location.y = -7.0
cam.keyframe_insert(data_path="location", frame=1)
cam.location.y = -5.0
cam.keyframe_insert(data_path="location", frame=120)

# ---------- Save .blend ----------
log(f"Saving blend: {OUT_BLEND}")
bpy.ops.wm.save_as_mainfile(filepath=OUT_BLEND)

# ---------- Export GLB ----------
log(f"Exporting GLB: {OUT_GLB}")
bpy.ops.object.select_all(action='DESELECT')
root_empty.select_set(True)
for child in [lev_mesh, cc_mesh, divider]:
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

# ---------- Synthesize title sound ----------
log("Synthesizing title sound...")
sample_rate = 44100
duration_s = 2.5
num_samples = int(sample_rate * duration_s)

samples = []
for i in range(num_samples):
    t = i / sample_rate
    # Impact at t=0 (low thud)
    impact = math.sin(2 * math.pi * 60 * t) * math.exp(-t * 8) * 0.5
    # Sustained pad (low C + G)
    pad_c = math.sin(2 * math.pi * 130.81 * t) * 0.15
    pad_g = math.sin(2 * math.pi * 196.00 * t) * 0.12
    # Shimmer (high harmonic, fades in)
    shimmer = math.sin(2 * math.pi * 523.25 * t) * min(1.0, t / 0.5) * 0.08
    # Envelope
    if t < 0.05:
        env = t / 0.05
    elif t > duration_s - 0.5:
        env = max(0, (duration_s - t) / 0.5)
    else:
        env = 1.0
    value = (impact + pad_c + pad_g + shimmer) * env
    if value > 0.9: value = 0.9
    if value < -0.9: value = -0.9
    samples.append(int(value * 32767))

with wave.open(OUT_WAV, 'w') as w:
    w.setnchannels(1)
    w.setsampwidth(2)
    w.setframerate(sample_rate)
    w.writeframes(struct.pack(f'<{len(samples)}h', *samples))
log(f"Title sound: {OUT_WAV} ({os.path.getsize(OUT_WAV)} bytes)")

# Verify GLB
if os.path.exists(OUT_GLB):
    sz = os.path.getsize(OUT_GLB)
    log(f"GLB: {sz} bytes ({sz/1024:.1f} KB)")
    with open(OUT_GLB, 'rb') as f:
        f.read(12)
        cl = struct.unpack('<I', f.read(4))[0]
        f.read(4)
        j = json.loads(f.read(cl).decode())
    log(f"GLB: {len(j.get('nodes',[]))} nodes, {len(j.get('meshes',[]))} meshes, {len(j.get('materials',[]))} materials, {len(j.get('animations',[]))} animations")
else:
    log("ERROR: GLB export failed")
    sys.exit(1)

log("=== RUN 09 LEVERAGE TITLE COMPLETE ===")
