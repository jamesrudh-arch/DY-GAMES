"""
build_dygames_identity.py — Authoritative D'YOUNGS GAMES 3D studio identity.

Produces:
  - Real 3D extruded + beveled typography: "D'YOUNGS" + "GAMES"
  - A 3D emblem: a sculpted "D" monogram inside a faceted ring (gold on dark iron)
  - PBR metallic materials (gold, dark iron, cyan accent)
  - 3-point cinematic lighting + rim light
  - A clean reveal animation: emblem scales in, text slides up, light sweep
  - Exports GLB with embedded animation
  - Saves .blend source
  - Renders a hero still + an animated sequence of frames

Run:
  blender --background --python build_dygames_identity.py
"""
import bpy
import bmesh
import math
import os
from mathutils import Vector, Euler

OUT_DIR = "/home/z/my-project/leverage/assets/models"
BLEND_PATH = "/home/z/my-project/scripts/blender/dygames_identity.blend"
GLB_PATH = os.path.join(OUT_DIR, "dygames_identity.glb")
RENDER_DIR = "/home/z/my-project/download/dygames_identity"
os.makedirs(OUT_DIR, exist_ok=True)
os.makedirs(RENDER_DIR, exist_ok=True)
os.makedirs(os.path.dirname(BLEND_PATH), exist_ok=True)


# ---------- scene reset ----------
def reset_scene():
    bpy.ops.object.select_all(action='SELECT')
    bpy.ops.object.delete(use_global=False)
    for c in [bpy.data.meshes, bpy.data.materials, bpy.data.cameras,
              bpy.data.lights, bpy.data.curves, bpy.data.actions,
              bpy.data.images, bpy.data.node_groups]:
        for b in list(c):
            c.remove(b)


# ---------- materials ----------
def make_pbr_gold(name="DY_Gold"):
    mat = bpy.data.materials.new(name)
    mat.use_nodes = True
    nt = mat.node_tree
    for n in list(nt.nodes):
        nt.nodes.remove(n)
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")
    bsdf.inputs["Base Color"].default_value = (1.0, 0.78, 0.32, 1.0)
    bsdf.inputs["Metallic"].default_value = 1.0
    bsdf.inputs["Roughness"].default_value = 0.22
    # Anisotropic for brushed metal feel
    if "Anisotropic" in bsdf.inputs:
        bsdf.inputs["Anisotropic"].default_value = 0.3
    nt.links.new(bsdf.outputs[0], out.inputs[0])
    return mat


def make_pbr_dark_iron(name="DY_DarkIron"):
    mat = bpy.data.materials.new(name)
    mat.use_nodes = True
    nt = mat.node_tree
    for n in list(nt.nodes):
        nt.nodes.remove(n)
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")
    bsdf.inputs["Base Color"].default_value = (0.05, 0.06, 0.08, 1.0)
    bsdf.inputs["Metallic"].default_value = 1.0
    bsdf.inputs["Roughness"].default_value = 0.35
    nt.links.new(bsdf.outputs[0], out.inputs[0])
    return mat


def make_emissive_cyan(name="DY_CyanGlow"):
    mat = bpy.data.materials.new(name)
    mat.use_nodes = True
    nt = mat.node_tree
    for n in list(nt.nodes):
        nt.nodes.remove(n)
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")
    bsdf.inputs["Base Color"].default_value = (0.15, 0.85, 0.95, 1.0)
    bsdf.inputs["Emission Color"].default_value = (0.15, 0.75, 0.9, 1.0)
    bsdf.inputs["Emission Strength"].default_value = 1.2
    bsdf.inputs["Metallic"].default_value = 0.0
    bsdf.inputs["Roughness"].default_value = 0.4
    nt.links.new(bsdf.outputs[0], out.inputs[0])
    return mat


# ---------- 3D text ----------
def make_3d_text(text, name, size=1.0, depth=0.25, bevel=0.025,
                 extrude=0.25, align='CENTER', font_obj=None):
    """Create real 3D extruded + beveled text."""
    curve = bpy.data.curves.new(name=name + "_curve", type='FONT')
    curve.body = text
    curve.size = size
    curve.align_x = align
    curve.align_y = 'CENTER'
    curve.extrude = extrude
    curve.bevel_depth = bevel
    curve.bevel_resolution = 3
    # Space between letters for readability
    curve.space_character = 1.0
    obj = bpy.data.objects.new(name, curve)
    bpy.context.scene.collection.objects.link(obj)
    if font_obj:
        curve.font = font_obj
    return obj


def load_font():
    """Try to load a bundled font; fall back to default."""
    candidates = [
        "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",
        "/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf",
        "/usr/share/fonts/truetype/freefont/FreeSansBold.ttf",
    ]
    for p in candidates:
        if os.path.exists(p):
            try:
                return bpy.data.fonts.load(p)
            except Exception:
                pass
    return None


# ---------- emblem geometry ----------
def build_emblem():
    """Build a 3D D-monogram emblem: faceted ring + sculpted D."""
    # --- Faceted ring (torus, low segment count for crystalline look) ---
    bpy.ops.mesh.primitive_torus_add(
        major_radius=1.1, minor_radius=0.09,
        major_segments=12, minor_segments=8,
        location=(0, 0, 0))
    ring = bpy.context.active_object
    ring.name = "EmblemRing"
    # Facet the ring by marking sharp + flat shading
    for poly in ring.data.polygons:
        poly.use_smooth = False

    # --- Hexagonal backplate behind the D ---
    bpy.ops.mesh.primitive_cylinder_add(
        radius=0.95, depth=0.12, vertices=6,
        location=(0, 0.06, 0))
    plate = bpy.context.active_object
    plate.name = "EmblemPlate"
    plate.rotation_euler = (math.radians(90), 0, 0)

    # --- The D monogram as 3D text ---
    d_text = make_3d_text("D", "EmblemD", size=1.4, extrude=0.35, bevel=0.04)
    d_text.location = (0, 0, 0)

    # Group under an empty for clean hierarchy + animation
    empty = bpy.data.objects.new("D_Emblem", None)
    bpy.context.scene.collection.objects.link(empty)
    for o in [ring, plate, d_text]:
        o.parent = empty

    return empty, ring, plate, d_text


# ---------- lighting ----------
def build_lighting():
    # Key light (warm gold)
    key = bpy.data.lights.new("Key", 'AREA')
    key.energy = 1200
    key.size = 4
    key.color = (1.0, 0.88, 0.62)
    key_obj = bpy.data.objects.new("Key", key)
    key_obj.location = (3.5, -4, 3)
    key_obj.rotation_euler = (math.radians(55), math.radians(20), math.radians(35))
    bpy.context.scene.collection.objects.link(key_obj)

    # Fill light (cool)
    fill = bpy.data.lights.new("Fill", 'AREA')
    fill.energy = 400
    fill.size = 5
    fill.color = (0.55, 0.68, 1.0)
    fill_obj = bpy.data.objects.new("Fill", fill)
    fill_obj.location = (-3.5, -3, 1.5)
    fill_obj.rotation_euler = (math.radians(70), math.radians(-15), math.radians(-40))
    bpy.context.scene.collection.objects.link(fill_obj)

    # Rim light (warm, behind)
    rim = bpy.data.lights.new("Rim", 'SPOT')
    rim.energy = 1500
    rim.spot_size = math.radians(60)
    rim.color = (1.0, 0.78, 0.4)
    rim_obj = bpy.data.objects.new("Rim", rim)
    rim_obj.location = (0, 5, 2.5)
    rim_obj.rotation_euler = (math.radians(120), 0, math.radians(180))
    bpy.context.scene.collection.objects.link(rim_obj)

    # Top kicker
    top = bpy.data.lights.new("Top", 'AREA')
    top.energy = 200
    top.size = 4
    top.color = (1.0, 1.0, 1.0)
    top_obj = bpy.data.objects.new("Top", top)
    top_obj.location = (0, 0, 5)
    top_obj.rotation_euler = (0, 0, 0)
    bpy.context.scene.collection.objects.link(top_obj)

    return key_obj, fill_obj, rim_obj, top_obj


def build_camera():
    cam_data = bpy.data.cameras.new("Camera")
    cam_data.lens = 55
    cam = bpy.data.objects.new("Camera", cam_data)
    cam.location = (0, -9.0, 0.8)
    cam.rotation_euler = (math.radians(84), 0, 0)
    bpy.context.scene.collection.objects.link(cam)
    bpy.context.scene.camera = cam
    return cam


def build_world():
    world = bpy.data.worlds.new("World") if not bpy.data.worlds else bpy.data.worlds[0]
    bpy.context.scene.world = world
    world.use_nodes = True
    nt = world.node_tree
    for n in list(nt.nodes):
        nt.nodes.remove(n)
    bg = nt.nodes.new("ShaderNodeBackground")
    bg.inputs[0].default_value = (0.015, 0.02, 0.035, 1.0)
    bg.inputs[1].default_value = 0.5
    out = nt.nodes.new("ShaderNodeOutputWorld")
    nt.links.new(bg.outputs[0], out.inputs[0])
    return world


# ---------- animation ----------
def animate_reveal(emblem_empty, wordmark, sub_text, ring, camera, line):
    """Create a clean reveal: emblem scales in, wordmark slides up, camera pushes in."""
    scene = bpy.context.scene
    scene.frame_start = 1
    scene.frame_end = 120  # 5 seconds @ 24fps

    # --- Emblem: scale from 0 to 1 with slight overshoot (frames 1-30) ---
    emblem_empty.scale = (0.01, 0.01, 0.01)
    emblem_empty.keyframe_insert("scale", frame=1)
    emblem_empty.scale = (1.0, 1.0, 1.0)
    emblem_empty.keyframe_insert("scale", frame=20)
    emblem_empty.scale = (0.92, 0.92, 0.92)
    emblem_empty.keyframe_insert("scale", frame=26)
    emblem_empty.scale = (1.0, 1.0, 1.0)
    emblem_empty.keyframe_insert("scale", frame=32)
    # Slow rotation drift for life
    emblem_empty.rotation_euler = (0, 0, 0)
    emblem_empty.keyframe_insert("rotation_euler", frame=32)
    emblem_empty.rotation_euler = (0, math.radians(8), 0)
    emblem_empty.keyframe_insert("rotation_euler", frame=120)

    # --- Ring: independent slow spin ---
    ring.rotation_euler = (math.radians(90), 0, 0)
    ring.keyframe_insert("rotation_euler", frame=1)
    ring.rotation_euler = (math.radians(90), 0, math.radians(360))
    ring.keyframe_insert("rotation_euler", frame=120)

    # --- Wordmark: slide up from below (frames 30-60) ---
    wordmark.location = (0, -3.5, -1.5)  # start hidden below + behind
    wordmark.keyframe_insert("location", frame=1)
    wordmark.keyframe_insert("location", frame=28)
    wordmark.location = (0, -2.2, 0)
    wordmark.keyframe_insert("location", frame=52)

    # --- Sub text: slide up slightly after (frames 55-75) ---
    sub_text.location = (0, -4.0, -1.0)
    sub_text.scale = (0.7, 0.7, 0.7)
    sub_text.keyframe_insert("location", frame=1)
    sub_text.keyframe_insert("scale", frame=1)
    sub_text.keyframe_insert("location", frame=50)
    sub_text.keyframe_insert("scale", frame=50)
    sub_text.location = (0, -3.0, 0)
    sub_text.scale = (1.0, 1.0, 1.0)
    sub_text.keyframe_insert("location", frame=72)
    sub_text.keyframe_insert("scale", frame=72)

    # --- Accent line: scale in with sub-text ---
    line.scale = (0.01, 0.012, 0.012)
    line.keyframe_insert("scale", frame=55)
    line.scale = (1.2, 0.012, 0.012)
    line.keyframe_insert("scale", frame=75)

    # --- Camera: slow push-in (frames 1-120) ---
    camera.location = (0, -10.5, 1.0)
    camera.keyframe_insert("location", frame=1)
    camera.location = (0, -9.0, 0.8)
    camera.keyframe_insert("location", frame=120)

    # Set interpolation to bezier for smooth motion (Blender 5.2 slotted API)
    for obj in [emblem_empty, ring, wordmark, sub_text, camera, line]:
        if obj.animation_data and obj.animation_data.action:
            action = obj.animation_data.action
            fcurves = []
            try:
                for layer in action.layers:
                    for strip in layer.strips:
                        for cb in strip.channelbags:
                            fcurves.extend(cb.fcurves)
            except AttributeError:
                fcurves = list(getattr(action, "fcurves", []))
            for fcurve in fcurves:
                for kp in fcurve.keyframe_points:
                    kp.interpolation = 'BEZIER'
                    kp.easing = 'AUTO'


# ---------- export ----------
def export_glb(path):
    # Select all mesh/text/empty objects
    bpy.ops.object.select_all(action='DESELECT')
    for obj in bpy.data.objects:
        if obj.type in ('MESH', 'FONT', 'EMPTY'):
            obj.select_set(True)
    bpy.ops.export_scene.gltf(
        filepath=path,
        use_selection=True,
        export_format='GLB',
        export_apply=True,
        export_animations=True,
        export_animation_mode='ACTIONS',
        export_yup=True,
        export_materials='EXPORT',
        export_texcoords=True,
        export_normals=True,
        export_tangents=True,
        export_cameras=False,
        export_lights=False,
    )
    print(f"Exported GLB: {path} ({os.path.getsize(path):,} bytes)")


def render_still(path, samples=128):
    scene = bpy.context.scene
    scene.render.engine = 'CYCLES'
    scene.cycles.device = 'CPU'
    scene.cycles.samples = samples
    scene.cycles.use_denoising = True
    scene.render.resolution_x = 1920
    scene.render.resolution_y = 1080
    scene.render.resolution_percentage = 100
    scene.render.image_settings.file_format = 'PNG'
    scene.render.filepath = path
    bpy.ops.render.render(write_still=True)
    print(f"Rendered: {path}")


def render_sequence(folder, frame_start=1, frame_end=120, step=10):
    scene = bpy.context.scene
    scene.render.engine = 'CYCLES'
    scene.cycles.device = 'CPU'
    scene.cycles.samples = 64
    scene.cycles.use_denoising = True
    scene.render.resolution_x = 1280
    scene.render.resolution_y = 720
    scene.render.image_settings.file_format = 'PNG'
    for f in range(frame_start, frame_end + 1, step):
        scene.frame_set(f)
        scene.render.filepath = os.path.join(folder, f"dygames_{f:04d}.png")
        bpy.ops.render.render(write_still=True)
        print(f"  frame {f} -> {scene.render.filepath}")


# ---------- main ----------
def main():
    reset_scene()
    font = load_font()

    # Materials
    gold = make_pbr_gold()
    iron = make_pbr_dark_iron()
    cyan = make_emissive_cyan()

    # Emblem
    emblem_empty, ring, plate, d_text = build_emblem()
    ring.data.materials.append(gold)
    plate.data.materials.append(iron)
    d_text.data.materials.append(gold)

    # Wordmark: D'YOUNGS (placed below emblem, well-spaced)
    wordmark = make_3d_text("D'YOUNGS", "Wordmark", size=0.72,
                             extrude=0.18, bevel=0.02, font_obj=font)
    wordmark.location = (0, -2.2, 0)
    wordmark.data.materials.append(gold)

    # Sub-text: GAMES (below wordmark)
    sub_text = make_3d_text("GAMES", "SubText", size=0.36,
                             extrude=0.12, bevel=0.015, font_obj=font)
    sub_text.location = (0, -3.0, 0)
    sub_text.data.materials.append(cyan)

    # Accent line between wordmark and sub-text
    bpy.ops.mesh.primitive_cube_add(size=1, location=(0, -2.62, 0))
    line = bpy.context.active_object
    line.name = "AccentLine"
    line.scale = (1.2, 0.012, 0.012)
    line.data.materials.append(cyan)

    # World, lights, camera
    build_world()
    build_lighting()
    cam = build_camera()

    # Animate
    animate_reveal(emblem_empty, wordmark, sub_text, ring, cam, line)

    # Save blend
    bpy.ops.wm.save_as_mainfile(filepath=BLEND_PATH)
    print(f"Saved blend: {BLEND_PATH}")

    # Export GLB
    export_glb(GLB_PATH)

    # Render hero still (frame 80 — after reveal complete)
    scene = bpy.context.scene
    scene.frame_set(80)
    render_still(os.path.join(RENDER_DIR, "dygames_hero.png"), samples=48)

    # Render key sequence frames
    # render_sequence(os.path.join(RENDER_DIR, "sequence"),
#                     frame_start=1, frame_end=120, step=12)

    print("=== D'YOUNGS GAMES IDENTITY BUILD COMPLETE ===")


if __name__ == "__main__":
    main()
