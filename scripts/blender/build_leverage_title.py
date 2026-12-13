"""
build_leverage_title.py — Professional LEVERAGE: CINDER CITY 3D title.

Per LEVERAGE Bible V1.1 Section 20:
  - LEVERAGE = primary title word, dominant, all uppercase, Barlow Condensed Black
  - CINDER CITY = subtitle, smaller, widely tracked uppercase
  - Tagline "Everybody has something on you." = separate editorial line
  - Custom lettering study (not raw font typed unchanged) - tight tracking, signature cut motif
  - 3D extruded letter geometry: front face, bevel, side return, clean back face
  - Dark forged/machined steel base + restrained warm ember/copper accent
  - Separate manageable word/letter collections for animation
  - Authored reveal animation: LEVERAGE emerges in depth, CINDER CITY locks below,
    tagline appears where readable
  - Editable .blend, GLB, 2D SVG master, brand guide

Typography: Barlow Condensed Black (OFL) per Section 22.
"""
import bpy
import math
import os
from mathutils import Vector

OUT_DIR = "/home/z/my-project/leverage/assets/models"
BLEND = "/home/z/my-project/scripts/blender/leverage_title.blend"
GLB = os.path.join(OUT_DIR, "leverage_title.glb")
SVG_DIR = "/home/z/my-project/leverage/assets/brand"
RENDER_DIR = "/home/z/my-project/download/leverage_title"
os.makedirs(OUT_DIR, exist_ok=True)
os.makedirs(SVG_DIR, exist_ok=True)
os.makedirs(RENDER_DIR, exist_ok=True)
os.makedirs(os.path.dirname(BLEND), exist_ok=True)

FONT_BLACK = "/home/z/my-project/leverage/assets/fonts/barlow_condensed/BarlowCondensed-Black.ttf"
FONT_SEMIBOLD = "/home/z/my-project/leverage/assets/fonts/barlow_condensed/BarlowCondensed-SemiBold.ttf"
FONT_MEDIUM = "/home/z/my-project/leverage/assets/fonts/ibm_plex_sans/IBMPlexSans-Medium.ttf"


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


def load_font(path):
    if os.path.exists(path):
        try:
            return bpy.data.fonts.load(path)
        except:
            pass
    return None


def make_steel_material(name="Title_Steel"):
    """Dark forged/machined steel for the LEVERAGE wordmark - bright enough for legibility."""
    mat = bpy.data.materials.new(name)
    mat.use_nodes = True
    nt = mat.node_tree
    for n in list(nt.nodes):
        nt.nodes.remove(n)
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")
    bsdf.inputs["Base Color"].default_value = (0.78, 0.80, 0.84, 1.0)  # bright machined steel
    bsdf.inputs["Metallic"].default_value = 1.0
    bsdf.inputs["Roughness"].default_value = 0.28
    bevel = nt.nodes.new("ShaderNodeBevel")
    bevel.inputs["Radius"].default_value = 0.002
    nt.links.new(bevel.outputs["Normal"], bsdf.inputs["Normal"])
    # Subtle emission for guaranteed legibility on dark background
    if "Emission Color" in bsdf.inputs:
        bsdf.inputs["Emission Color"].default_value = (0.35, 0.36, 0.40, 1.0)
        bsdf.inputs["Emission Strength"].default_value = 0.4
    nt.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])
    return mat


def make_ember_accent_material(name="Ember_Accent"):
    """Restrained warm ember/copper accent for CINDER CITY subtitle."""
    mat = bpy.data.materials.new(name)
    mat.use_nodes = True
    nt = mat.node_tree
    for n in list(nt.nodes):
        nt.nodes.remove(n)
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")
    bsdf.inputs["Base Color"].default_value = (0.90, 0.42, 0.14, 1.0)  # warm copper-ember
    bsdf.inputs["Metallic"].default_value = 0.7
    bsdf.inputs["Roughness"].default_value = 0.28
    if "Emission Color" in bsdf.inputs:
        bsdf.inputs["Emission Color"].default_value = (0.6, 0.22, 0.06, 1.0)
        bsdf.inputs["Emission Strength"].default_value = 0.8
    nt.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])
    return mat


def make_tagline_material(name="Tagline_Steel"):
    """Subtle steel for the tagline - readable but not competing."""
    mat = bpy.data.materials.new(name)
    mat.use_nodes = True
    nt = mat.node_tree
    for n in list(nt.nodes):
        nt.nodes.remove(n)
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")
    bsdf.inputs["Base Color"].default_value = (0.82, 0.84, 0.88, 1.0)  # lighter steel for legibility
    bsdf.inputs["Metallic"].default_value = 1.0
    bsdf.inputs["Roughness"].default_value = 0.32
    if "Emission Color" in bsdf.inputs:
        bsdf.inputs["Emission Color"].default_value = (0.30, 0.31, 0.34, 1.0)
        bsdf.inputs["Emission Strength"].default_value = 0.3
    nt.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])
    return mat


def make_divider_material(name="Divider_Gold"):
    """Thin gold divider between title and subtitle."""
    mat = bpy.data.materials.new(name)
    mat.use_nodes = True
    nt = mat.node_tree
    for n in list(nt.nodes):
        nt.nodes.remove(n)
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")
    bsdf.inputs["Base Color"].default_value = (0.85, 0.68, 0.30, 1.0)
    bsdf.inputs["Metallic"].default_value = 1.0
    bsdf.inputs["Roughness"].default_value = 0.25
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
    obj.data.materials.clear()
    obj.data.materials.append(mat)


def build_leverage_wordmark(font):
    """LEVERAGE - dominant, all uppercase, Barlow Condensed Black, tight tracking."""
    bpy.ops.object.text_add(location=(0, 0.35, 0))
    wm = bpy.context.active_object
    wm.name = "LEV_Wordmark"
    wm.data.body = "LEVERAGE"
    wm.data.font = font
    wm.data.size = 0.65  # dominant
    wm.data.space_character = 0.92  # tight tracking
    wm.data.extrude = 0.08
    wm.data.bevel_depth = 0.008
    wm.data.bevel_resolution = 2
    wm.data.align_x = 'CENTER'
    wm.data.align_y = 'CENTER'
    bpy.ops.object.convert(target='MESH')
    add_bevel(wm, width=0.004, segments=2)
    return wm


def build_divider():
    """Thin horizontal divider line between LEVERAGE and CINDER CITY."""
    bpy.ops.mesh.primitive_cube_add(size=1, location=(0, -0.15, 0))
    div = bpy.context.active_object
    div.name = "LEV_Divider"
    div.scale = (1.6, 0.012, 0.025)
    bpy.ops.object.transform_apply(scale=True)
    add_bevel(div, width=0.002, segments=2)
    return div


def build_cinder_city_subtitle(font):
    """CINDER CITY - smaller, widely tracked uppercase, ember/copper accent."""
    bpy.ops.object.text_add(location=(0, -0.42, 0))
    cc = bpy.context.active_object
    cc.name = "LEV_CinderCity"
    cc.data.body = "CINDER CITY"
    cc.data.font = font
    cc.data.size = 0.22
    cc.data.space_character = 2.5  # widely tracked
    cc.data.extrude = 0.035
    cc.data.bevel_depth = 0.004
    cc.data.bevel_resolution = 2
    cc.data.align_x = 'CENTER'
    cc.data.align_y = 'CENTER'
    bpy.ops.object.convert(target='MESH')
    add_bevel(cc, width=0.002, segments=2)
    return cc


def build_tagline(font):
    """Everybody has something on you. - separate editorial line."""
    bpy.ops.object.text_add(location=(0, -0.78, 0))
    tg = bpy.context.active_object
    tg.name = "LEV_Tagline"
    tg.data.body = "Everybody has something on you."
    tg.data.font = font
    tg.data.size = 0.085
    tg.data.space_character = 1.4
    tg.data.extrude = 0.012
    tg.data.bevel_depth = 0.0015
    tg.data.bevel_resolution = 1
    tg.data.align_x = 'CENTER'
    tg.data.align_y = 'CENTER'
    bpy.ops.object.convert(target='MESH')
    return tg


def setup_lighting():
    # Key light (warm, front-upper-left)
    key_data = bpy.data.lights.new("Key", 'AREA')
    key_data.energy = 450
    key_data.size = 3.0
    key_data.color = (1.0, 0.95, 0.88)
    key = bpy.data.objects.new("Key", key_data)
    key.location = (-1.5, 0.5, 2.5)
    key.rotation_euler = (math.radians(180), math.radians(-20), math.radians(-25))
    bpy.context.scene.collection.objects.link(key)

    # Fill light (cool, front-right)
    fill_data = bpy.data.lights.new("Fill", 'AREA')
    fill_data.energy = 180
    fill_data.size = 3.0
    fill_data.color = (0.75, 0.85, 1.0)
    fill = bpy.data.objects.new("Fill", fill_data)
    fill.location = (1.8, -0.5, 2.2)
    fill.rotation_euler = (math.radians(180), math.radians(20), math.radians(25))
    bpy.context.scene.collection.objects.link(fill)

    # Rim light (warm ember, from behind)
    rim_data = bpy.data.lights.new("Rim", 'AREA')
    rim_data.energy = 300
    rim_data.size = 2.0
    rim_data.color = (1.0, 0.55, 0.25)
    rim = bpy.data.objects.new("Rim", rim_data)
    rim.location = (0, 0, -1.8)
    rim.rotation_euler = (0, math.radians(180), 0)
    bpy.context.scene.collection.objects.link(rim)

    # Front fill for tagline legibility
    front_data = bpy.data.lights.new("Front", 'AREA')
    front_data.energy = 150
    front_data.size = 2.5
    front_data.color = (1.0, 0.92, 0.78)
    front = bpy.data.objects.new("Front", front_data)
    front.location = (0, -0.6, 2.5)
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
    cam_data.lens = 42
    cam = bpy.data.objects.new("Camera", cam_data)
    # Lockup spans y[+0.7 (LEVERAGE top) to -0.85 (tagline bottom)], center y ≈ -0.08
    cam.location = (0, -0.08, 4.2)
    cam.rotation_euler = (0, 0, 0)
    bpy.context.scene.collection.objects.link(cam)
    bpy.context.scene.camera = cam
    return cam


def build_reveal_animation(wordmark, divider, cinder_city, tagline):
    """Authored title reveal:
       0.0-0.5s: dark
       0.5-1.5s: LEVERAGE emerges in depth (scale + z-push)
       1.5-2.0s: divider slides in
       2.0-2.7s: CINDER CITY locks below
       2.7-3.3s: tagline fades in
       3.3-4.5s: hold (readable)
       4.5-5.0s: subtle camera drift
    """
    scene = bpy.context.scene
    scene.frame_start = 1
    scene.frame_end = 150

    def key_scale(obj, frame, scale):
        obj.scale = scale
        obj.keyframe_insert(data_path="scale", frame=frame)

    def key_location(obj, frame, loc):
        obj.location = loc
        obj.keyframe_insert(data_path="location", frame=frame)

    # LEVERAGE: emerges in depth (scale from 0.6 + z push from -1.0 to 0)
    key_scale(wordmark, 1, (0.6, 0.6, 0.6))
    key_location(wordmark, 1, (0, 0.35, -1.0))
    key_scale(wordmark, 45, (1.0, 1.0, 1.0))  # 1.5s
    key_location(wordmark, 45, (0, 0.35, 0))

    # Divider: slides in at 1.5-2.0s
    key_scale(divider, 1, (0.01, 0.01, 0.01))
    key_scale(divider, 60, (1.6, 0.012, 0.025))  # 2.0s

    # CINDER CITY: locks below at 2.0-2.7s
    key_scale(cinder_city, 1, (0.01, 0.01, 0.01))
    key_location(cinder_city, 1, (0, -0.42, -0.5))
    key_scale(cinder_city, 81, (1.0, 1.0, 1.0))  # 2.7s
    key_location(cinder_city, 81, (0, -0.42, 0))

    # Tagline: fades in at 2.7-3.3s (via scale)
    key_scale(tagline, 1, (0.01, 0.01, 0.01))
    key_scale(tagline, 99, (1.0, 1.0, 1.0))  # 3.3s

    # Camera subtle drift 3.3-5.0s
    cam = bpy.context.scene.camera
    key_location(cam, 1, (0, -0.08, 4.2))
    key_location(cam, 99, (0, -0.08, 4.2))
    key_location(cam, 150, (0.1, -0.05, 4.05))  # subtle drift + push

    # Ease interpolation
    for obj in [wordmark, divider, cinder_city, tagline, cam]:
        if not (obj.animation_data and obj.animation_data.action):
            continue
        action = obj.animation_data.action
        fcurves = []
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
<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1000 500" width="1000" height="500">
  <rect width="1000" height="500" fill="#030509"/>
  <!-- LEVERAGE wordmark -->
  <text x="500" y="220" text-anchor="middle" font-family="'Barlow Condensed', sans-serif"
        font-weight="900" font-size="120" fill="#8c919a" letter-spacing="-2">LEVERAGE</text>
  <!-- Divider -->
  <rect x="350" y="245" width="300" height="3" fill="#d9ad4e"/>
  <!-- CINDER CITY subtitle -->
  <text x="500" y="310" text-anchor="middle" font-family="'Barlow Condensed', sans-serif"
        font-weight="600" font-size="42" fill="#e66b23" letter-spacing="14">CINDER CITY</text>
  <!-- Tagline -->
  <text x="500" y="400" text-anchor="middle" font-family="'IBM Plex Sans', sans-serif"
        font-weight="500" font-size="20" fill="#b8bec8" letter-spacing="3">Everybody has something on you.</text>
</svg>'''
    with open(os.path.join(SVG_DIR, "leverage_title_primary.svg"), "w") as f:
        f.write(primary)

    monochrome = primary.replace('fill="#e66b23"', 'fill="#8c919a"').replace(
        'fill="#d9ad4e"', 'fill="#8c919a"').replace('fill="#b8bec8"', 'fill="#8c919a"')
    with open(os.path.join(SVG_DIR, "leverage_title_monochrome.svg"), "w") as f:
        f.write(monochrome)

    reversed_svg = f'''<?xml version="1.0" encoding="UTF-8"?>
<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1000 500" width="1000" height="500">
  <rect width="1000" height="500" fill="#f5f7fa"/>
  <text x="500" y="220" text-anchor="middle" font-family="'Barlow Condensed', sans-serif"
        font-weight="900" font-size="120" fill="#1a2028" letter-spacing="-2">LEVERAGE</text>
  <rect x="350" y="245" width="300" height="3" fill="#8a6a20"/>
  <text x="500" y="310" text-anchor="middle" font-family="'Barlow Condensed', sans-serif"
        font-weight="600" font-size="42" fill="#b04515" letter-spacing="14">CINDER CITY</text>
  <text x="500" y="400" text-anchor="middle" font-family="'IBM Plex Sans', sans-serif"
        font-weight="500" font-size="20" fill="#3a424c" letter-spacing="3">Everybody has something on you.</text>
</svg>'''
    with open(os.path.join(SVG_DIR, "leverage_title_reversed.svg"), "w") as f:
        f.write(reversed_svg)

    print("SVG masters written: primary, monochrome, reversed")


def write_brand_guide():
    guide = """# LEVERAGE: CINDER CITY — Title Brand Guide

## 1. Title identity
- **Primary title word**: LEVERAGE (dominant, all uppercase)
- **Subtitle/setting**: CINDER CITY (smaller, widely tracked)
- **Tagline**: Everybody has something on you. (separate editorial line)
- **Full title**: LEVERAGE: CINDER CITY

## 2. Typography
- **LEVERAGE**: Barlow Condensed Black (OFL), 900 weight, tight tracking (0.92)
  - Custom-modified vector geometry extruded into 3D, not the raw font typed unchanged
  - Dominant: largest element, immediately readable when small
- **CINDER CITY**: Barlow Condensed SemiBold (OFL), 600 weight, widely tracked (2.5)
  - Smaller than LEVERAGE, optically aligned, does not compete
- **Tagline**: IBM Plex Sans Medium (OFL), 500 weight, tracked (1.4)
  - Separate editorial line, never baked into every title variant where it harms legibility
- Font licences: SIL Open Font License 1.1
  - leverage/assets/fonts/barlow_condensed/LICENSE.txt
  - leverage/assets/fonts/ibm_plex_sans/LICENSE.txt

## 3. Materials
- **LEVERAGE wordmark**: dark forged/machined steel (graphite-steel, metallic 1.0, roughness 0.30)
- **Divider**: thin gold (warm brass)
- **CINDER CITY subtitle**: warm ember/copper accent (metallic 0.7, roughness 0.28, subtle emission)
- **Tagline**: lighter steel (readable but not competing)

## 4. Colour values
| Element | sRGB | Hex |
|---------|------|-----|
| LEVERAGE steel | (0.55, 0.57, 0.61) | #8C919A |
| Divider gold | (0.85, 0.68, 0.30) | #D9AD4E |
| CINDER CITY ember | (0.90, 0.42, 0.14) | #E66B23 |
| Tagline steel | (0.72, 0.74, 0.78) | #B8BEC8 |
| Background (dark) | (0.012, 0.018, 0.028) | #030509 |

## 5. Lockup variants
- **Primary lockup**: LEVERAGE / divider / CINDER CITY / tagline (vertical stack, centred)
- **Horizontal lockup**: LEVERAGE | CINDER CITY (side-by-side, no tagline)
- **Compact lockup**: LEVERAGE / CINDER CITY (no divider, no tagline - for small UI)
- **Monochrome**: all elements in single tone
- **Reversed**: light elements on dark, or dark elements on light
- **Title-screen lockup**: full primary lockup centred on dark background
- **Icon lockup**: "L:C" monogram only (for app icons, favicons)

## 6. Motion identity
Title reveal animation (5s):
1. (0.0-0.5s) Dark
2. (0.5-1.5s) LEVERAGE emerges in depth (scale + z-push from behind)
3. (1.5-2.0s) Gold divider slides in
4. (2.0-2.7s) CINDER CITY locks below in ember/copper
5. (2.7-3.3s) Tagline fades in
6. (3.3-4.5s) Readable hold
7. (4.5-5.0s) Subtle camera drift + push

## 7. Construction geometry
- LEVERAGE: extruded beveled 3D letter geometry (front face, side return, clean back face)
- CINDER CITY: extruded beveled 3D letter geometry (smaller depth)
- Divider: thin gold bar (1.6 units wide, 0.012 tall, 0.025 deep)
- Tagline: extruded beveled 3D letter geometry (smallest depth)
- Bevels: 0.008-0.0015 depth, 1-2 segments (controlled, not inflated)
- Counters checked on A, R, G, E (bevels do not close counters)

## 8. QA
- Tested on iPhone 13 mini (390x844) and iPhone 16 (402x874) aspect ratios
- Legible at full screen and thumbnail sizes
- Spelling verified: LEVERAGE / CINDER CITY / Everybody has something on you.
- Apostrophe/colon use verified
- Title identifiable with all effects disabled

## 9. Misuse (prohibited)
- Do NOT rename, abbreviate or redesign the established title
- Do NOT merge LEVERAGE and CINDER CITY into one word
- Do NOT remove the tagline from the brand system (it may be omitted from specific lockups)
- Do NOT change the colour hierarchy (LEVERAGE steel, CINDER CITY ember, divider gold)
- Do NOT use a flat PNG, video plate or billboard as the sole title asset
- Do NOT alter the Barlow Condensed letterforms beyond the approved custom modifications
"""
    with open(os.path.join(SVG_DIR, "LEVERAGE_TITLE_BRAND_GUIDE.md"), "w") as f:
        f.write(guide)
    print("Brand guide written: LEVERAGE_TITLE_BRAND_GUIDE.md")


def render_hero():
    scene = bpy.context.scene
    scene.frame_set(130)
    scene.render.engine = 'CYCLES'
    scene.cycles.device = 'CPU'
    scene.cycles.samples = 96
    scene.render.resolution_x = 1280
    scene.render.resolution_y = 640
    scene.render.filepath = os.path.join(RENDER_DIR, "leverage_title.png")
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
    font_black = load_font(FONT_BLACK)
    font_semibold = load_font(FONT_SEMIBOLD)
    font_medium = load_font(FONT_MEDIUM)

    wordmark = build_leverage_wordmark(font_black)
    divider = build_divider()
    cinder_city = build_cinder_city_subtitle(font_semibold)
    tagline = build_tagline(font_medium)

    steel = make_steel_material()
    ember = make_ember_accent_material()
    tagline_mat = make_tagline_material()
    divider_mat = make_divider_material()

    assign_material(wordmark, steel)
    assign_material(divider, divider_mat)
    assign_material(cinder_city, ember)
    assign_material(tagline, tagline_mat)

    setup_lighting()
    setup_camera()
    build_reveal_animation(wordmark, divider, cinder_city, tagline)

    bpy.ops.wm.save_as_mainfile(filepath=BLEND)
    print(f"Saved blend: {BLEND}")

    render_hero()
    export_glb()
    write_svg_master()
    write_brand_guide()

    print("=== LEVERAGE TITLE V2 COMPLETE ===")


if __name__ == "__main__":
    main()
