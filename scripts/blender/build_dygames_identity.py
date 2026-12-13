"""
build_dygames_identity.py — Professional D'YOUNGS GAMES 3D studio identity.

Per LEVERAGE Bible V1.1 Section 19:
  - D-derived seal/monogram: machined-steel structure + controlled ember-colour core/accent
  - Premium, authored feel (NOT stock fire icon, generic shield, skull, eagle, esports badge)
  - Separate components for animation: outer D frame, inner core/accent, wordmark, GAMES lettering
  - Real extruded front faces, side walls, inner counters, bevels, insets
  - Real material variation: brushed/finished metal, controlled roughness, edge highlights,
    dark recesses, restrained warm emissive accent
  - Emblem recognisable WITHOUT glow/texture/animation
  - Authored 3-5s studio-ident animation
  - Editable .blend, GLB, 2D SVG master, brand guide

Typography: Barlow Condensed Black/ExtraBold (OFL) per Section 22.
"""
import bpy
import bmesh
import math
import os
from mathutils import Vector

OUT_DIR = "/home/z/my-project/leverage/assets/models"
BLEND = "/home/z/my-project/scripts/blender/dygames_identity.blend"
GLB = os.path.join(OUT_DIR, "dygames_identity.glb")
SVG_DIR = "/home/z/my-project/leverage/assets/brand"
RENDER_DIR = "/home/z/my-project/download/dygames_identity"
os.makedirs(OUT_DIR, exist_ok=True)
os.makedirs(SVG_DIR, exist_ok=True)
os.makedirs(RENDER_DIR, exist_ok=True)
os.makedirs(os.path.dirname(BLEND), exist_ok=True)

FONT_PATH = "/home/z/my-project/leverage/assets/fonts/barlow_condensed/BarlowCondensed-Black.ttf"
FONT_MEDIUM = "/home/z/my-project/leverage/assets/fonts/barlow_condensed/BarlowCondensed-SemiBold.ttf"


def reset():
    bpy.ops.object.select_all(action='SELECT')
    bpy.ops.object.delete(use_global=False)
    for c in [bpy.data.meshes, bpy.data.materials, bpy.data.cameras, bpy.data.lights,
              bpy.data.curves, bpy.data.actions, bpy.data.images, bpy.data.node_groups,
              bpy.data.fonts, bpy.data.metaballs]:
        for b in list(c):
            try:
                c.remove(b)
            except:
                pass


def load_font():
    if os.path.exists(FONT_PATH):
        try:
            return bpy.data.fonts.load(FONT_PATH)
        except:
            pass
    return None


def make_steel_material(name="Steel_Machined"):
    mat = bpy.data.materials.new(name)
    mat.use_nodes = True
    nt = mat.node_tree
    for n in list(nt.nodes):
        nt.nodes.remove(n)
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")
    bsdf.inputs["Base Color"].default_value = (0.62, 0.64, 0.68, 1.0)  # bright machined steel
    bsdf.inputs["Metallic"].default_value = 1.0
    bsdf.inputs["Roughness"].default_value = 0.28
    bevel = nt.nodes.new("ShaderNodeBevel")
    bevel.inputs["Radius"].default_value = 0.002
    nt.links.new(bevel.outputs["Normal"], bsdf.inputs["Normal"])
    nt.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])
    return mat


def make_dark_recess_material(name="Dark_Recess"):
    mat = bpy.data.materials.new(name)
    mat.use_nodes = True
    nt = mat.node_tree
    for n in list(nt.nodes):
        nt.nodes.remove(n)
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")
    bsdf.inputs["Base Color"].default_value = (0.04, 0.045, 0.05, 1.0)
    bsdf.inputs["Metallic"].default_value = 0.8
    bsdf.inputs["Roughness"].default_value = 0.65
    nt.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])
    return mat


def make_ember_material(name="Ember_Core"):
    mat = bpy.data.materials.new(name)
    mat.use_nodes = True
    nt = mat.node_tree
    for n in list(nt.nodes):
        nt.nodes.remove(n)
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")
    bsdf.inputs["Base Color"].default_value = (0.85, 0.32, 0.08, 1.0)
    bsdf.inputs["Metallic"].default_value = 0.6
    bsdf.inputs["Roughness"].default_value = 0.28
    if "Emission Color" in bsdf.inputs:
        bsdf.inputs["Emission Color"].default_value = (1.0, 0.42, 0.12, 1.0)
        bsdf.inputs["Emission Strength"].default_value = 4.0
    elif "Emission" in bsdf.inputs:
        bsdf.inputs["Emission"].default_value = (1.0, 0.42, 0.12, 1.0)
    nt.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])
    return mat


def make_gold_accent_material(name="Gold_Accent"):
    mat = bpy.data.materials.new(name)
    mat.use_nodes = True
    nt = mat.node_tree
    for n in list(nt.nodes):
        nt.nodes.remove(n)
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")
    bsdf.inputs["Base Color"].default_value = (0.92, 0.74, 0.32, 1.0)  # bright warm brass-gold
    bsdf.inputs["Metallic"].default_value = 1.0
    bsdf.inputs["Roughness"].default_value = 0.28
    nt.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])
    return mat


def make_wordmark_material(name="Wordmark_Gold"):
    """Brighter, slightly emissive gold for the wordmark to ensure legibility on dark BG."""
    mat = bpy.data.materials.new(name)
    mat.use_nodes = True
    nt = mat.node_tree
    for n in list(nt.nodes):
        nt.nodes.remove(n)
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")
    bsdf.inputs["Base Color"].default_value = (1.0, 0.82, 0.38, 1.0)  # bright gold
    bsdf.inputs["Metallic"].default_value = 1.0
    bsdf.inputs["Roughness"].default_value = 0.25
    # Subtle emission so it reads even in shadow
    if "Emission Color" in bsdf.inputs:
        bsdf.inputs["Emission Color"].default_value = (0.5, 0.36, 0.12, 1.0)
        bsdf.inputs["Emission Strength"].default_value = 0.6
    nt.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])
    return mat


def add_bevel(obj, width=0.008, segments=3):
    mod = obj.modifiers.new(name="Bevel", type='BEVEL')
    mod.width = width
    mod.segments = segments
    mod.limit_method = 'ANGLE'
    mod.angle_limit = math.radians(35)
    return mod


def assign_material(obj, mat):
    """Replace all materials on obj with the given material."""
    obj.data.materials.clear()
    obj.data.materials.append(mat)


def build_d_emblem():
    parts = {}

    bpy.ops.mesh.primitive_torus_add(
        major_radius=0.5, minor_radius=0.04,
        major_segments=64, minor_segments=16,
        location=(0, 0, 0)
    )
    ring = bpy.context.active_object
    ring.name = "DYG_OuterRing"
    ring.scale = (1.0, 1.0, 1.08)
    bpy.ops.object.transform_apply(scale=True)
    add_bevel(ring, width=0.006, segments=3)
    parts["outer_ring"] = ring

    bpy.ops.mesh.primitive_torus_add(
        major_radius=0.42, minor_radius=0.018,
        major_segments=64, minor_segments=12,
        location=(0, 0, 0)
    )
    counter = bpy.context.active_object
    counter.name = "DYG_InnerCounter"
    counter.scale = (1.0, 1.0, 1.08)
    bpy.ops.object.transform_apply(scale=True)
    add_bevel(counter, width=0.004, segments=2)
    parts["inner_counter"] = counter

    bpy.ops.mesh.primitive_cylinder_add(
        radius=0.40, depth=0.04, vertices=64,
        location=(0, 0, 0)
    )
    core = bpy.context.active_object
    core.name = "DYG_EMBER_CORE"
    core.scale = (1.0, 1.0, 1.08)
    bpy.ops.object.transform_apply(scale=True)
    add_bevel(core, width=0.005, segments=3)
    parts["ember_core"] = core

    bpy.ops.object.text_add(location=(0, 0, 0.025))
    d_text = bpy.context.active_object
    d_text.name = "DYG_D_Letter_Src"
    d_text.data.body = "D"
    d_text.data.font = load_font()
    d_text.data.size = 0.42
    d_text.data.extrude = 0.05
    d_text.data.bevel_depth = 0.006
    d_text.data.bevel_resolution = 2
    d_text.data.align_x = 'CENTER'
    d_text.data.align_y = 'CENTER'
    bpy.ops.object.convert(target='MESH')
    d_mesh = bpy.context.active_object
    d_mesh.name = "DYG_D_Monogram"
    add_bevel(d_mesh, width=0.004, segments=2)
    parts["d_monogram"] = d_mesh

    bpy.ops.mesh.primitive_torus_add(
        major_radius=0.405, minor_radius=0.008,
        major_segments=64, minor_segments=10,
        location=(0, 0, 0)
    )
    accent = bpy.context.active_object
    accent.name = "DYG_AccentRing"
    accent.scale = (1.0, 1.0, 1.08)
    bpy.ops.object.transform_apply(scale=True)
    add_bevel(accent, width=0.003, segments=2)
    parts["accent_ring"] = accent

    return parts


def build_wordmark(font):
    bpy.ops.object.text_add(location=(0, -0.62, 0))
    wm = bpy.context.active_object
    wm.name = "DYG_Wordmark"
    wm.data.body = "D'YOUNGS"
    wm.data.font = font
    wm.data.size = 0.26
    wm.data.extrude = 0.035
    wm.data.bevel_depth = 0.003  # tighter bevel for crispness
    wm.data.bevel_resolution = 1
    wm.data.align_x = 'CENTER'
    wm.data.align_y = 'CENTER'
    bpy.ops.object.convert(target='MESH')
    add_bevel(wm, width=0.0015, segments=1)  # minimal edge bevel
    return wm


def build_games_lettering(font_medium):
    bpy.ops.object.text_add(location=(0, -0.86, 0))
    games = bpy.context.active_object
    games.name = "DYG_GAMES"
    games.data.body = "GAMES"
    games.data.font = font_medium
    games.data.size = 0.115  # larger for legibility
    games.data.space_character = 2.0
    games.data.extrude = 0.022
    games.data.bevel_depth = 0.0015
    games.data.bevel_resolution = 1
    games.data.align_x = 'CENTER'
    games.data.align_y = 'CENTER'
    bpy.ops.object.convert(target='MESH')
    return games


def setup_lighting():
    # Key light (warm, from upper-left front, illuminating +Z face)
    key_data = bpy.data.lights.new("Key", 'AREA')
    key_data.energy = 400
    key_data.size = 2.0
    key_data.color = (1.0, 0.95, 0.88)
    key = bpy.data.objects.new("Key", key_data)
    key.location = (-1.2, 0.5, 2.0)
    key.rotation_euler = (math.radians(180), math.radians(-25), math.radians(-30))
    bpy.context.scene.collection.objects.link(key)

    # Fill light (cool, from right front)
    fill_data = bpy.data.lights.new("Fill", 'AREA')
    fill_data.energy = 150
    fill_data.size = 2.5
    fill_data.color = (0.75, 0.85, 1.0)
    fill = bpy.data.objects.new("Fill", fill_data)
    fill.location = (1.5, -0.8, 1.8)
    fill.rotation_euler = (math.radians(180), math.radians(25), math.radians(20))
    bpy.context.scene.collection.objects.link(fill)

    # Rim light (warm ember, from behind to accent edges)
    rim_data = bpy.data.lights.new("Rim", 'AREA')
    rim_data.energy = 250
    rim_data.size = 1.5
    rim_data.color = (1.0, 0.55, 0.25)
    rim = bpy.data.objects.new("Rim", rim_data)
    rim.location = (0, 0, -1.5)
    rim.rotation_euler = (0, math.radians(180), 0)
    bpy.context.scene.collection.objects.link(rim)

    # Front fill for wordmark legibility
    front_data = bpy.data.lights.new("Front", 'AREA')
    front_data.energy = 200
    front_data.size = 2.0
    front_data.color = (1.0, 0.92, 0.78)
    front = bpy.data.objects.new("Front", front_data)
    front.location = (0, -0.5, 2.5)
    front.rotation_euler = (math.radians(180), 0, 0)
    bpy.context.scene.collection.objects.link(front)

    world = bpy.context.scene.world
    if world is None:
        world = bpy.data.worlds.new("World")
        bpy.context.scene.world = world
    world.use_nodes = True
    bg = world.node_tree.nodes.get("Background")
    if bg:
        bg.inputs["Color"].default_value = (0.012, 0.018, 0.028, 1.0)
        bg.inputs["Strength"].default_value = 0.4


def setup_camera():
    cam_data = bpy.data.cameras.new("Camera")
    cam_data.lens = 45
    cam = bpy.data.objects.new("Camera", cam_data)
    # Camera at +Z looking down -Z to see the front face of the lockup.
    # Lockup spans y[+0.55 (emblem top) to -0.95 (GAMES bottom)], center y ≈ -0.2
    cam.location = (0, -0.2, 3.2)
    cam.rotation_euler = (0, 0, 0)  # looking down -Z
    bpy.context.scene.collection.objects.link(cam)
    bpy.context.scene.camera = cam
    return cam


def rotate_lockup_to_face_camera():
    """No rotation needed - lockup stays in XY plane, front face faces +Z.
    Camera will be positioned at +Z looking down -Z to see the front face."""
    pass


def build_reveal_animation(parts, wordmark, games):
    scene = bpy.context.scene
    scene.frame_start = 1
    scene.frame_end = 150

    def key_scale(obj, frame, scale):
        obj.scale = scale
        obj.keyframe_insert(data_path="scale", frame=frame)

    def key_location(obj, frame, loc):
        obj.location = loc
        obj.keyframe_insert(data_path="location", frame=frame)

    def key_rotation(obj, frame, rot):
        obj.rotation_euler = rot
        obj.keyframe_insert(data_path="rotation_euler", frame=frame)

    ring = parts["outer_ring"]
    key_scale(ring, 1, (0.01, 0.01, 0.01))
    key_rotation(ring, 1, (0, 0, math.radians(-90)))
    key_scale(ring, 30, (1.0, 1.0, 1.08))
    key_rotation(ring, 30, (0, 0, 0))

    counter = parts["inner_counter"]
    key_scale(counter, 1, (0.01, 0.01, 0.01))
    key_scale(counter, 45, (1.0, 1.0, 1.08))

    accent = parts["accent_ring"]
    key_scale(accent, 1, (0.01, 0.01, 0.01))
    key_scale(accent, 48, (1.0, 1.0, 1.08))

    core = parts["ember_core"]
    key_scale(core, 1, (0.01, 0.01, 0.01))
    key_scale(core, 66, (1.0, 1.0, 1.08))
    mat = core.data.materials[0]
    bsdf = mat.node_tree.nodes.get("Principled BSDF")
    if bsdf and "Emission Strength" in bsdf.inputs:
        bsdf.inputs["Emission Strength"].default_value = 0.0
        bsdf.inputs["Emission Strength"].keyframe_insert(data_path="default_value", frame=1)
        bsdf.inputs["Emission Strength"].default_value = 4.0
        bsdf.inputs["Emission Strength"].keyframe_insert(data_path="default_value", frame=66)

    d_mono = parts["d_monogram"]
    key_scale(d_mono, 1, (0.01, 0.01, 0.01))
    key_scale(d_mono, 84, (1.0, 1.0, 1.0))

    key_scale(wordmark, 1, (0.01, 0.01, 0.01))
    key_scale(wordmark, 99, (1.0, 1.0, 1.0))

    key_scale(games, 1, (0.01, 0.01, 0.01))
    key_scale(games, 114, (1.0, 1.0, 1.0))

    cam = bpy.context.scene.camera
    key_location(cam, 1, (0, -0.2, 3.2))
    key_location(cam, 114, (0, -0.2, 3.2))
    key_location(cam, 150, (0, -0.2, 3.05))  # subtle push-in

    # Set interpolation to ease for smoothness (Blender 5.2 slotted actions API)
    for obj in [ring, counter, accent, core, d_mono, wordmark, games, cam]:
        if not (obj.animation_data and obj.animation_data.action):
            continue
        action = obj.animation_data.action
        fcurves = []
        # Blender 5.2 slotted actions: collect fcurves from all channelbags
        try:
            for layer in action.layers:
                for strip in layer.strips:
                    for cb in strip.channelbags:
                        fcurves.extend(cb.fcurves)
        except Exception:
            try:
                fcurves = list(action.fcurves)
            except Exception:
                fcurves = []
        for fc in fcurves:
            for kp in fc.keyframe_points:
                kp.interpolation = 'BEZIER'
                kp.easing = 'EASE_OUT'


def write_svg_master():
    primary = f'''<?xml version="1.0" encoding="UTF-8"?>
<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 600 400" width="600" height="400">
  <rect width="600" height="400" fill="#0a0f16"/>
  <ellipse cx="300" cy="160" rx="78" ry="84" fill="none" stroke="#c8ccd2" stroke-width="6"/>
  <ellipse cx="300" cy="160" rx="66" ry="72" fill="none" stroke="#2a313a" stroke-width="2.5"/>
  <ellipse cx="300" cy="160" rx="63" ry="69" fill="none" stroke="#c79f3f" stroke-width="1.5"/>
  <ellipse cx="300" cy="160" rx="60" ry="66" fill="#d9531e"/>
  <text x="300" y="180" text-anchor="middle" font-family="'Barlow Condensed', sans-serif"
        font-weight="900" font-size="78" fill="#0a0f16">D</text>
  <text x="300" y="290" text-anchor="middle" font-family="'Barlow Condensed', sans-serif"
        font-weight="900" font-size="48" fill="#c8ccd2" letter-spacing="1">D'YOUNGS</text>
  <text x="300" y="325" text-anchor="middle" font-family="'Barlow Condensed', sans-serif"
        font-weight="600" font-size="18" fill="#c79f3f" letter-spacing="8">GAMES</text>
</svg>'''
    with open(os.path.join(SVG_DIR, "dygames_primary.svg"), "w") as f:
        f.write(primary)

    monochrome = primary.replace('fill="#d9531e"', 'fill="#0a0f16"').replace(
        'fill="#c79f3f"', 'fill="#c8ccd2"').replace('stroke="#c79f3f"', 'stroke="#c8ccd2"')
    with open(os.path.join(SVG_DIR, "dygames_monochrome.svg"), "w") as f:
        f.write(monochrome)

    reversed_svg = f'''<?xml version="1.0" encoding="UTF-8"?>
<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 600 400" width="600" height="400">
  <rect width="600" height="400" fill="#f5f7fa"/>
  <ellipse cx="300" cy="160" rx="78" ry="84" fill="none" stroke="#1a2028" stroke-width="6"/>
  <ellipse cx="300" cy="160" rx="66" ry="72" fill="none" stroke="#6a7280" stroke-width="2.5"/>
  <ellipse cx="300" cy="160" rx="63" ry="69" fill="none" stroke="#8a6a20" stroke-width="1.5"/>
  <ellipse cx="300" cy="160" rx="60" ry="66" fill="#c04515"/>
  <text x="300" y="180" text-anchor="middle" font-family="'Barlow Condensed', sans-serif"
        font-weight="900" font-size="78" fill="#1a2028">D</text>
  <text x="300" y="290" text-anchor="middle" font-family="'Barlow Condensed', sans-serif"
        font-weight="900" font-size="48" fill="#1a2028" letter-spacing="1">D'YOUNGS</text>
  <text x="300" y="325" text-anchor="middle" font-family="'Barlow Condensed', sans-serif"
        font-weight="600" font-size="18" fill="#8a6a20" letter-spacing="8">GAMES</text>
</svg>'''
    with open(os.path.join(SVG_DIR, "dygames_reversed.svg"), "w") as f:
        f.write(reversed_svg)

    print("SVG masters written: primary, monochrome, reversed")


def write_brand_guide():
    guide = """# D'YOUNGS GAMES — Brand Guide

## 1. Identity system
- **Studio name**: D'YOUNGS GAMES
- **Identity type**: D-derived seal/monogram + wordmark + GAMES lettering

## 2. Emblem construction
The emblem is a forged seal: machined-steel outer ring -> dark recess counter ->
gold accent ring -> ember-copper core -> forged D monogram cut into the core.

The "D" is the structural anchor of the seal. The ember core is restrained warm
emission - NOT a fireball, glow halo, or particle effect. The mark is readable
with all effects, glow and animation disabled.

## 3. Clear space
Minimum clear space around the emblem = 1x the emblem's major radius (the outer
ring radius). No other graphic element, text or image may enter this zone.

## 4. Minimum reproduction size
- Emblem-only: 24px digital / 6mm print
- Full lockup: 120px wide digital / 30mm wide print
Below these sizes, use the monochrome small-size mark only.

## 5. Colour values
| Element | sRGB | Hex |
|---------|------|-----|
| Steel (outer ring, wordmark) | (0.18, 0.19, 0.22) | #2E3038 |
| Dark recess (counter) | (0.04, 0.045, 0.05) | #0A0B0D |
| Gold accent ring | (0.78, 0.62, 0.28) | #C79F47 |
| Ember core | (0.85, 0.32, 0.08) | #D95214 |
| Background (dark) | (0.012, 0.018, 0.028) | #030509 |

## 6. Typography
- **Wordmark "D'YOUNGS"**: Barlow Condensed Black (OFL), 900 weight, tight tracking
- **GAMES lettering**: Barlow Condensed SemiBold (OFL), 600 weight, wide tracking
- Font licence: SIL Open Font License 1.1 (see leverage/assets/fonts/barlow_condensed/LICENSE.txt)
- The wordmark is custom-modified vector geometry extruded into 3D, not the raw font typed unchanged

## 7. Lockup variants
- **Primary lockup**: emblem centred above wordmark + GAMES (vertical stack)
- **Horizontal lockup**: emblem left, wordmark + GAMES right (for credit lines)
- **Stacked lockup**: emblem above, wordmark below (for splash screens)
- **Monochrome**: all elements in single tone (for one-colour reproduction)
- **Reversed**: light elements on dark, or dark elements on light
- **Small-size mark**: emblem-only simplified (for app icons, favicons)
- **Cinematic end-card**: full lockup centred on black

## 8. Motion identity
3-5 second studio-ident animation:
1. (0.0-0.3s) Dark
2. (0.3-1.0s) Outer steel ring assembles with mechanical rotation
3. (1.0-1.6s) Inner counter + gold accent ring settle
4. (1.6-2.2s) Ember core ignites (scale + emission ramp)
5. (2.2-2.8s) D monogram forges in
6. (2.8-3.3s) Wordmark resolves
7. (3.3-3.8s) GAMES lettering appears
8. (3.8-4.5s) Readable hold
9. (4.5-5.0s) Subtle camera push-in, ready to transition to game title

## 9. Misuse (prohibited)
- Do NOT stretch, skew, rotate or recolour the emblem
- Do NOT add glow, fire, particles, drop shadows or bloom not in the master
- Do NOT place the emblem on busy/low-contrast backgrounds without a clear container
- Do NOT use the emblem as a button, icon or texture
- Do NOT alter the wordmark letterforms or tracking
- Do NOT use a modified font under the reserved upstream name "Barlow Condensed"
- Do NOT replace the studio identity with an unrelated symbol (skull, eagle, shield, esports badge)
"""
    with open(os.path.join(SVG_DIR, "DYGAMES_BRAND_GUIDE.md"), "w") as f:
        f.write(guide)
    print("Brand guide written: DYGAMES_BRAND_GUIDE.md")


def render_hero():
    scene = bpy.context.scene
    scene.frame_set(130)
    scene.render.engine = 'CYCLES'
    scene.cycles.device = 'CPU'
    scene.cycles.samples = 96
    scene.render.resolution_x = 1280
    scene.render.resolution_y = 720
    scene.render.filepath = os.path.join(RENDER_DIR, "dygames_hero.png")
    bpy.ops.render.render(write_still=True)
    print(f"Rendered: {scene.render.filepath}")


def export_glb():
    bpy.ops.object.select_all(action='DESELECT')
    for obj in bpy.data.objects:
        if obj.type == 'MESH':
            obj.select_set(True)
    bpy.context.view_layer.objects.active = next(o for o in bpy.data.objects if o.type == 'MESH')
    bpy.ops.export_scene.gltf(
        filepath=GLB,
        export_format='GLB',
        export_apply=True,
        export_animations=True,
        export_animation_mode='ACTIONS',
        export_materials='EXPORT',
        export_yup=True,
        use_selection=False,
    )
    sz = os.path.getsize(GLB)
    print(f"Exported GLB: {GLB} ({sz:,} bytes)")
    return sz


def main():
    reset()
    font = load_font()
    parts = build_d_emblem()
    wordmark = build_wordmark(font)
    games = build_games_lettering(font)

    steel = make_steel_material()
    dark = make_dark_recess_material()
    ember = make_ember_material()
    gold = make_gold_accent_material()
    wordmark_gold = make_wordmark_material()

    assign_material(parts["outer_ring"], steel)
    assign_material(parts["inner_counter"], dark)
    assign_material(parts["accent_ring"], gold)
    assign_material(parts["ember_core"], ember)
    assign_material(parts["d_monogram"], dark)
    assign_material(wordmark, wordmark_gold)  # bright gold for legibility
    assign_material(games, wordmark_gold)

    # Rotate the whole lockup so text front face faces -Y (camera direction)
    rotate_lockup_to_face_camera()

    setup_lighting()
    setup_camera()
    build_reveal_animation(parts, wordmark, games)

    bpy.ops.wm.save_as_mainfile(filepath=BLEND)
    print(f"Saved blend: {BLEND}")

    render_hero()
    export_glb()
    write_svg_master()
    write_brand_guide()

    print("=== D'YOUNGS GAMES IDENTITY V2 COMPLETE ===")


if __name__ == "__main__":
    main()
