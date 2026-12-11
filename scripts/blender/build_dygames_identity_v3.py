"""
build_dygames_identity_v3.py — Clean, legible D'YOUNGS GAMES 3D identity.

Design: minimal, readable, professional.
  - Top: a 3D hexagonal badge with a sculpted "D" monogram (gold on dark iron)
  - Bottom: large extruded "D'YOUNGS GAMES" wordmark in gold
  - Cyan accent line under the wordmark
  - Clean 3-point lighting, dark background
  - Reveal animation: badge scales in, wordmark slides up, camera holds
"""
import bpy
import math
import os

OUT_DIR = "/home/z/my-project/leverage/assets/models"
BLEND_PATH = "/home/z/my-project/scripts/blender/dygames_identity.blend"
GLB_PATH = os.path.join(OUT_DIR, "dygames_identity.glb")
RENDER_DIR = "/home/z/my-project/download/dygames_identity"
os.makedirs(OUT_DIR, exist_ok=True)
os.makedirs(RENDER_DIR, exist_ok=True)


def reset_scene():
    bpy.ops.object.select_all(action='SELECT')
    bpy.ops.object.delete(use_global=False)
    for c in [bpy.data.meshes, bpy.data.materials, bpy.data.cameras,
              bpy.data.lights, bpy.data.curves, bpy.data.actions,
              bpy.data.images, bpy.data.node_groups, bpy.data.fonts]:
        for b in list(c):
            try:
                c.remove(b)
            except Exception:
                pass


def make_gold(name="Gold"):
    mat = bpy.data.materials.new(name)
    mat.use_nodes = True
    nt = mat.node_tree
    for n in list(nt.nodes):
        nt.nodes.remove(n)
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")
    bsdf.inputs["Base Color"].default_value = (1.0, 0.76, 0.28, 1.0)
    bsdf.inputs["Metallic"].default_value = 1.0
    bsdf.inputs["Roughness"].default_value = 0.25
    nt.links.new(bsdf.outputs[0], out.inputs[0])
    return mat


def make_iron(name="DarkIron"):
    mat = bpy.data.materials.new(name)
    mat.use_nodes = True
    nt = mat.node_tree
    for n in list(nt.nodes):
        nt.nodes.remove(n)
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")
    bsdf.inputs["Base Color"].default_value = (0.06, 0.07, 0.09, 1.0)
    bsdf.inputs["Metallic"].default_value = 1.0
    bsdf.inputs["Roughness"].default_value = 0.4
    nt.links.new(bsdf.outputs[0], out.inputs[0])
    return mat


def make_accent(name="CyanAccent"):
    mat = bpy.data.materials.new(name)
    mat.use_nodes = True
    nt = mat.node_tree
    for n in list(nt.nodes):
        nt.nodes.remove(n)
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")
    bsdf.inputs["Base Color"].default_value = (0.1, 0.7, 0.85, 1.0)
    bsdf.inputs["Emission Color"].default_value = (0.1, 0.65, 0.8, 1.0)
    bsdf.inputs["Emission Strength"].default_value = 0.8
    bsdf.inputs["Roughness"].default_value = 0.3
    nt.links.new(bsdf.outputs[0], out.inputs[0])
    return mat


def load_font():
    for p in ["/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",
              "/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf"]:
        if os.path.exists(p):
            try:
                return bpy.data.fonts.load(p)
            except Exception:
                pass
    return None


def make_text(text, name, size=1.0, extrude=0.2, bevel=0.02, font=None):
    curve = bpy.data.curves.new(name + "_curve", type='FONT')
    curve.body = text
    curve.size = size
    curve.align_x = 'CENTER'
    curve.align_y = 'CENTER'
    curve.extrude = extrude
    curve.bevel_depth = bevel
    curve.bevel_resolution = 3
    obj = bpy.data.objects.new(name, curve)
    bpy.context.scene.collection.objects.link(obj)
    if font:
        curve.font = font
    return obj


def build_badge():
    """Hexagonal badge with D monogram — clean, no overlapping ring."""
    # Hex plate
    bpy.ops.mesh.primitive_cylinder_add(
        radius=0.8, depth=0.15, vertices=6,
        location=(0, 0, 0))
    plate = bpy.context.active_object
    plate.name = "BadgePlate"
    plate.rotation_euler = (math.radians(90), 0, 0)
    for p in plate.data.polygons:
        p.use_smooth = False

    # D monogram
    d = make_text("D", "BadgeD", size=0.95, extrude=0.25, bevel=0.035)
    d.location = (0, 0.08, 0)

    # Inner ring detail (thin, flush to plate, not overlapping text)
    bpy.ops.mesh.primitive_torus_add(
        major_radius=0.68, minor_radius=0.025,
        major_segments=48, minor_segments=8,
        location=(0, 0.02, 0))
    ring = bpy.context.active_object
    ring.name = "BadgeRing"
    ring.rotation_euler = (math.radians(90), 0, 0)

    empty = bpy.data.objects.new("D_Badge", None)
    bpy.context.scene.collection.objects.link(empty)
    for o in [plate, d, ring]:
        o.parent = empty
    return empty, plate, d, ring


def build_camera():
    cam_data = bpy.data.cameras.new("Camera")
    cam_data.lens = 50
    cam = bpy.data.objects.new("Camera", cam_data)
    cam.location = (0, -7.5, 0.2)
    cam.rotation_euler = (math.radians(90), 0, 0)
    bpy.context.scene.collection.objects.link(cam)
    bpy.context.scene.camera = cam
    return cam


def build_lighting():
    # Key (warm, front-right)
    key = bpy.data.lights.new("Key", 'AREA')
    key.energy = 900
    key.size = 3
    key.color = (1.0, 0.9, 0.7)
    ko = bpy.data.objects.new("Key", key)
    ko.location = (2.5, -3.5, 2.5)
    ko.rotation_euler = (math.radians(50), 0, math.radians(35))
    bpy.context.scene.collection.objects.link(ko)

    # Fill (cool, front-left)
    fill = bpy.data.lights.new("Fill", 'AREA')
    fill.energy = 350
    fill.size = 4
    fill.color = (0.6, 0.72, 1.0)
    fo = bpy.data.objects.new("Fill", fill)
    fo.location = (-2.5, -3, 1.5)
    fo.rotation_euler = (math.radians(60), 0, math.radians(-30))
    bpy.context.scene.collection.objects.link(fo)

    # Rim (warm, behind)
    rim = bpy.data.lights.new("Rim", 'AREA')
    rim.energy = 600
    rim.size = 2
    rim.color = (1.0, 0.8, 0.5)
    ro = bpy.data.objects.new("Rim", rim)
    ro.location = (0, 3, 2)
    ro.rotation_euler = (math.radians(135), 0, 0)
    bpy.context.scene.collection.objects.link(ro)


def build_world():
    world = bpy.data.worlds.new("World")
    bpy.context.scene.world = world
    world.use_nodes = True
    nt = world.node_tree
    for n in list(nt.nodes):
        nt.nodes.remove(n)
    bg = nt.nodes.new("ShaderNodeBackground")
    bg.inputs[0].default_value = (0.012, 0.016, 0.025, 1.0)
    bg.inputs[1].default_value = 0.4
    out = nt.nodes.new("ShaderNodeOutputWorld")
    nt.links.new(bg.outputs[0], out.inputs[0])


def set_bezier(obj):
    if not (obj.animation_data and obj.animation_data.action):
        return
    action = obj.animation_data.action
    fcurves = []
    try:
        for layer in action.layers:
            for strip in layer.strips:
                for cb in strip.channelbags:
                    fcurves.extend(cb.fcurves)
    except AttributeError:
        fcurves = list(getattr(action, "fcurves", []))
    for fc in fcurves:
        for kp in fc.keyframe_points:
            kp.interpolation = 'BEZIER'
            kp.easing = 'AUTO'


def animate(badge, wordmark, sub_text, line, camera):
    scene = bpy.context.scene
    scene.frame_start = 1
    scene.frame_end = 120

    # Badge: scale in (1-25)
    badge.scale = (0.01, 0.01, 0.01)
    badge.keyframe_insert("scale", frame=1)
    badge.scale = (1.0, 1.0, 1.0)
    badge.keyframe_insert("scale", frame=22)
    # gentle float
    badge.location = (0, 0.8, 0)
    badge.keyframe_insert("location", frame=22)
    badge.location = (0, 0.85, 0)
    badge.keyframe_insert("location", frame=80)
    badge.location = (0, 0.8, 0)
    badge.keyframe_insert("location", frame=120)

    # Wordmark: slide up (28-55)
    wordmark.location = (0, -1.8, -1.0)
    wordmark.keyframe_insert("location", frame=1)
    wordmark.keyframe_insert("location", frame=26)
    wordmark.location = (0, -0.6, 0)
    wordmark.keyframe_insert("location", frame=52)

    # Sub-text + line: fade/scale in (55-75)
    sub_text.scale = (0.6, 0.6, 0.6)
    sub_text.keyframe_insert("scale", frame=1)
    sub_text.keyframe_insert("scale", frame=52)
    sub_text.scale = (1.0, 1.0, 1.0)
    sub_text.keyframe_insert("scale", frame=72)

    line.scale = (0.01, 1, 1)
    line.keyframe_insert("scale", frame=55)
    line.scale = (1.0, 1, 1)
    line.keyframe_insert("scale", frame=75)

    # Camera: subtle push (1-120)
    camera.location = (0, -8.5, 0.3)
    camera.keyframe_insert("location", frame=1)
    camera.location = (0, -7.5, 0.2)
    camera.keyframe_insert("location", frame=120)

    for o in [badge, wordmark, sub_text, line, camera]:
        set_bezier(o)


def export_glb(path):
    bpy.ops.object.select_all(action='DESELECT')
    for obj in bpy.data.objects:
        if obj.type in ('MESH', 'FONT', 'EMPTY'):
            obj.select_set(True)
    bpy.ops.export_scene.gltf(
        filepath=path, use_selection=True, export_format='GLB',
        export_apply=True, export_animations=True,
        export_animation_mode='ACTIONS', export_yup=True,
        export_materials='EXPORT', export_texcoords=True,
        export_normals=True, export_tangents=False,
        export_cameras=False, export_lights=False)
    print(f"Exported: {path} ({os.path.getsize(path):,} bytes)")


def render(path, samples=48):
    scene = bpy.context.scene
    scene.render.engine = 'CYCLES'
    scene.cycles.device = 'CPU'
    scene.cycles.samples = samples
    scene.cycles.use_denoising = True
    scene.render.resolution_x = 1920
    scene.render.resolution_y = 1080
    scene.render.image_settings.file_format = 'PNG'
    scene.render.filepath = path
    bpy.ops.render.render(write_still=True)
    print(f"Rendered: {path}")


def main():
    reset_scene()
    font = load_font()
    gold = make_gold()
    iron = make_iron()
    accent = make_accent()

    # Badge (top)
    badge, plate, d_text, ring = build_badge()
    plate.data.materials.append(iron)
    d_text.data.materials.append(gold)
    ring.data.materials.append(gold)
    badge.location = (0, 0.8, 0)

    # Wordmark: D'YOUNGS GAMES (large, centered, below badge)
    wordmark = make_text("D'YOUNGS GAMES", "Wordmark", size=0.62,
                          extrude=0.16, bevel=0.018, font=font)
    wordmark.location = (0, -0.6, 0)
    wordmark.data.materials.append(gold)

    # Accent line under wordmark
    bpy.ops.mesh.primitive_cube_add(size=1, location=(0, -1.15, 0))
    line = bpy.context.active_object
    line.name = "AccentLine"
    line.scale = (2.2, 0.018, 0.018)
    line.data.materials.append(accent)

    # "STUDIOS" small text below line
    sub_text = make_text("STUDIOS", "SubText", size=0.22,
                          extrude=0.08, bevel=0.01, font=font)
    sub_text.location = (0, -1.5, 0)
    sub_text.data.materials.append(accent)

    build_world()
    build_lighting()
    cam = build_camera()

    animate(badge, wordmark, sub_text, line, cam)

    bpy.ops.wm.save_as_mainfile(filepath=BLEND_PATH)
    export_glb(GLB_PATH)

    scene = bpy.context.scene
    scene.frame_set(90)  # after reveal
    render(os.path.join(RENDER_DIR, "dygames_hero.png"), samples=48)

    print("=== D'YOUNGS GAMES IDENTITY v3 COMPLETE ===")


if __name__ == "__main__":
    main()
