"""
build_dygames_final.py — Definitive D'YOUNGS GAMES 3D identity.

Design goals (learned from prior iterations):
  - Text MUST be large and clearly readable
  - Emblem must not overlap text
  - Professional 3-point lighting with warm key
  - Clean composition: emblem top-center, wordmark below, studios at bottom
  - PBR metallic gold + dark iron + subtle cyan
  - Smooth reveal animation
  - Cycles CPU render for quality preview
  - GLB export with embedded animation for Godot
"""
import bpy
import math
import os

OUT = "/home/z/my-project/leverage/assets/models"
BLEND = "/home/z/my-project/scripts/blender/dygames_identity.blend"
GLB = os.path.join(OUT, "dygames_identity.glb")
RENDER = "/home/z/my-project/download/dygames_identity"
os.makedirs(OUT, exist_ok=True)
os.makedirs(RENDER, exist_ok=True)


def reset():
    bpy.ops.object.select_all(action='SELECT')
    bpy.ops.object.delete(use_global=False)
    for c in [bpy.data.meshes, bpy.data.materials, bpy.data.cameras,
              bpy.data.lights, bpy.data.curves, bpy.data.actions,
              bpy.data.images, bpy.data.node_groups, bpy.data.fonts]:
        for b in list(c):
            try: c.remove(b)
            except: pass


def m_gold(name="Gold"):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    for n in list(nt.nodes): nt.nodes.remove(n)
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")
    bsdf.inputs["Base Color"].default_value = (1.0, 0.78, 0.30, 1.0)
    bsdf.inputs["Metallic"].default_value = 1.0
    bsdf.inputs["Roughness"].default_value = 0.22
    nt.links.new(bsdf.outputs[0], out.inputs[0])
    return m

def m_iron(name="Iron"):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    for n in list(nt.nodes): nt.nodes.remove(n)
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")
    bsdf.inputs["Base Color"].default_value = (0.05, 0.06, 0.08, 1.0)
    bsdf.inputs["Metallic"].default_value = 1.0
    bsdf.inputs["Roughness"].default_value = 0.4
    nt.links.new(bsdf.outputs[0], out.inputs[0])
    return m

def m_cyan(name="Cyan"):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    for n in list(nt.nodes): nt.nodes.remove(n)
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")
    bsdf.inputs["Base Color"].default_value = (0.08, 0.65, 0.82, 1.0)
    bsdf.inputs["Emission Color"].default_value = (0.08, 0.55, 0.72, 1.0)
    bsdf.inputs["Emission Strength"].default_value = 0.6
    bsdf.inputs["Roughness"].default_value = 0.3
    nt.links.new(bsdf.outputs[0], out.inputs[0])
    return m


def font():
    for p in ["/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",
              "/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf"]:
        if os.path.exists(p):
            try: return bpy.data.fonts.load(p)
            except: pass
    return None


def text(body, name, size=1.0, extrude=0.2, bevel=0.02, f=None):
    c = bpy.data.curves.new(name+"_c", type='FONT')
    c.body = body
    c.size = size
    c.align_x = 'CENTER'
    c.align_y = 'CENTER'
    c.extrude = extrude
    c.bevel_depth = bevel
    c.bevel_resolution = 3
    c.space_character = 1.0
    o = bpy.data.objects.new(name, c)
    bpy.context.scene.collection.objects.link(o)
    if f: c.font = f
    return o


def badge():
    """Hex badge with D — clean, no overlap with text below."""
    bpy.ops.mesh.primitive_cylinder_add(radius=0.7, depth=0.12, vertices=6, location=(0,1.6,0))
    plate = bpy.context.active_object
    plate.name = "BadgePlate"
    plate.rotation_euler = (math.radians(90),0,0)
    for p in plate.data.polygons: p.use_smooth = False

    d = text("D", "BadgeD", size=0.85, extrude=0.2, bevel=0.03)
    d.location = (0, 1.68, 0)

    bpy.ops.mesh.primitive_torus_add(major_radius=0.6, minor_radius=0.02,
        major_segments=48, minor_segments=8, location=(0,1.62,0))
    ring = bpy.context.active_object
    ring.name = "BadgeRing"
    ring.rotation_euler = (math.radians(90),0,0)

    empty = bpy.data.objects.new("D_Badge", None)
    bpy.context.scene.collection.objects.link(empty)
    for o in [plate, d, ring]: o.parent = empty
    return empty, plate, d, ring


def lights():
    # Key (warm, front-right, strong)
    k = bpy.data.lights.new("Key",'AREA')
    k.energy = 1200; k.size = 4; k.color = (1.0,0.9,0.68)
    ko = bpy.data.objects.new("Key",k)
    ko.location = (3,-4,3)
    ko.rotation_euler = (math.radians(50),0,math.radians(35))
    bpy.context.scene.collection.objects.link(ko)

    # Fill (cool, front-left, softer)
    f = bpy.data.lights.new("Fill",'AREA')
    f.energy = 500; f.size = 5; f.color = (0.6,0.72,1.0)
    fo = bpy.data.objects.new("Fill",f)
    fo.location = (-3,-3,2)
    fo.rotation_euler = (math.radians(60),0,math.radians(-30))
    bpy.context.scene.collection.objects.link(fo)

    # Rim (warm, behind, for edge separation)
    r = bpy.data.lights.new("Rim",'AREA')
    r.energy = 800; r.size = 3; r.color = (1.0,0.82,0.5)
    ro = bpy.data.objects.new("Rim",r)
    ro.location = (0,4,2)
    ro.rotation_euler = (math.radians(135),0,0)
    bpy.context.scene.collection.objects.link(ro)

    # Top fill for text faces
    t = bpy.data.lights.new("Top",'AREA')
    t.energy = 300; t.size = 5; t.color = (1,1,1)
    to = bpy.data.objects.new("Top",t)
    to.location = (0,-1,5)
    to.rotation_euler = (0,0,0)
    bpy.context.scene.collection.objects.link(to)


def camera():
    cd = bpy.data.cameras.new("Cam")
    cd.lens = 50
    c = bpy.data.objects.new("Cam",cd)
    c.location = (0,-7,0.5)
    c.rotation_euler = (math.radians(88),0,0)
    bpy.context.scene.collection.objects.link(c)
    bpy.context.scene.camera = c
    return c


def world():
    w = bpy.data.worlds.new("W")
    bpy.context.scene.world = w
    w.use_nodes = True
    nt = w.node_tree
    for n in list(nt.nodes): nt.nodes.remove(n)
    bg = nt.nodes.new("ShaderNodeBackground")
    bg.inputs[0].default_value = (0.01,0.014,0.022,1.0)
    bg.inputs[1].default_value = 0.3
    out = nt.nodes.new("ShaderNodeOutputWorld")
    nt.links.new(bg.outputs[0],out.inputs[0])


def bezier(obj):
    if not (obj.animation_data and obj.animation_data.action): return
    a = obj.animation_data.action
    fcs = []
    try:
        for l in a.layers:
            for s in l.strips:
                for cb in s.channelbags: fcs.extend(cb.fcurves)
    except: fcs = list(getattr(a,"fcurves",[]))
    for fc in fcs:
        for kp in fc.keyframe_points:
            kp.interpolation = 'BEZIER'
            kp.easing = 'AUTO'


def animate(badge, wordmark, sub, line, cam):
    s = bpy.context.scene
    s.frame_start = 1; s.frame_end = 120

    # Badge scale-in (1-22)
    badge.scale = (0.01,0.01,0.01)
    badge.keyframe_insert("scale",frame=1)
    badge.scale = (1,1,1)
    badge.keyframe_insert("scale",frame=22)
    # gentle float
    badge.location = (0,1.6,0)
    badge.keyframe_insert("location",frame=22)
    badge.location = (0,1.65,0)
    badge.keyframe_insert("location",frame=80)
    badge.location = (0,1.6,0)
    badge.keyframe_insert("location",frame=120)

    # Wordmark slide up (28-52) — LARGE, centered
    wordmark.location = (0,-0.5,-1.0)
    wordmark.keyframe_insert("location",frame=1)
    wordmark.keyframe_insert("location",frame=26)
    wordmark.location = (0,0,0)
    wordmark.keyframe_insert("location",frame=52)

    # Sub text + line (55-75)
    sub.scale = (0.7,0.7,0.7)
    sub.keyframe_insert("scale",frame=1)
    sub.keyframe_insert("scale",frame=52)
    sub.scale = (1,1,1)
    sub.keyframe_insert("scale",frame=72)

    line.scale = (0.01,1,1)
    line.keyframe_insert("scale",frame=55)
    line.scale = (1,1,1)
    line.keyframe_insert("scale",frame=75)

    # Camera subtle push
    cam.location = (0,-7.5,0.6)
    cam.keyframe_insert("location",frame=1)
    cam.location = (0,-7,0.5)
    cam.keyframe_insert("location",frame=120)

    for o in [badge,wordmark,sub,line,cam]: bezier(o)


def export_glb(path):
    bpy.ops.object.select_all(action='DESELECT')
    for o in bpy.data.objects:
        if o.type in ('MESH','FONT','EMPTY'): o.select_set(True)
    bpy.ops.export_scene.gltf(
        filepath=path, use_selection=True, export_format='GLB',
        export_apply=True, export_animations=True,
        export_animation_mode='ACTIONS', export_yup=True,
        export_materials='EXPORT', export_texcoords=True,
        export_normals=True, export_tangents=False,
        export_cameras=False, export_lights=False)
    print(f"GLB: {path} ({os.path.getsize(path):,} bytes)")


def render(path, samples=64):
    s = bpy.context.scene
    s.render.engine = 'CYCLES'
    s.cycles.device = 'CPU'
    s.cycles.samples = samples
    s.cycles.use_denoising = True
    s.render.resolution_x = 1920
    s.render.resolution_y = 1080
    s.render.filepath = path
    s.render.image_settings.file_format = 'PNG'
    bpy.ops.render.render(write_still=True)
    print(f"Rendered: {path}")


def main():
    reset()
    f = font()
    g = m_gold(); ir = m_iron(); cy = m_cyan()

    # Badge (top)
    b, plate, d, ring = badge()
    plate.data.materials.append(ir)
    d.data.materials.append(g)
    ring.data.materials.append(g)

    # Wordmark: D'YOUNGS GAMES — LARGE, the main readable element
    wm = text("D'YOUNGS GAMES", "Wordmark", size=0.85, extrude=0.18, bevel=0.02, f=f)
    wm.location = (0, 0, 0)
    wm.data.materials.append(g)

    # Accent line
    bpy.ops.mesh.primitive_cube_add(size=1, location=(0,-0.7,0))
    line = bpy.context.active_object
    line.name = "Line"
    line.scale = (2.8, 0.015, 0.015)
    line.data.materials.append(cy)

    # STUDIOS subtext
    st = text("STUDIOS", "Sub", size=0.3, extrude=0.1, bevel=0.012, f=f)
    st.location = (0, -1.05, 0)
    st.data.materials.append(cy)

    world()
    lights()
    cam = camera()
    animate(b, wm, st, line, cam)

    bpy.ops.wm.save_as_mainfile(filepath=BLEND)
    export_glb(GLB)

    s = bpy.context.scene
    s.frame_set(90)
    render(os.path.join(RENDER, "dygames_final.png"), samples=64)

    print("=== D'YOUNGS IDENTITY FINAL COMPLETE ===")


if __name__ == "__main__":
    main()
