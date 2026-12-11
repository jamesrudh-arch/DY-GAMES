"""
build_dygames_v4.py — D'YOUNGS GAMES identity, text-first design.

Key insight: the camera looks down -Z. All text and badge must face -Z
(lie in the XY plane, extruded along Z). No 90° rotations that show edges.
The text IS the logo — large, flat-facing, gold metallic, clearly readable.
A small D monogram badge sits above, also facing -Z.
"""
import bpy, math, os

OUT = "/home/z/my-project/leverage/assets/models"
BLEND = "/home/z/my-project/scripts/blender/dygames_identity.blend"
GLB = os.path.join(OUT, "dygames_identity.glb")
RENDER = "/home/z/my-project/download/dygames_identity"
os.makedirs(RENDER, exist_ok=True)

def reset():
    bpy.ops.object.select_all(action='SELECT')
    bpy.ops.object.delete(use_global=False)
    for c in [bpy.data.meshes,bpy.data.materials,bpy.data.cameras,bpy.data.lights,
              bpy.data.curves,bpy.data.actions,bpy.data.images,bpy.data.node_groups,bpy.data.fonts]:
        for b in list(c):
            try: c.remove(b)
            except: pass

def m_gold(name="Gold"):
    m=bpy.data.materials.new(name); m.use_nodes=True
    nt=m.node_tree
    for n in list(nt.nodes): nt.nodes.remove(n)
    o=nt.nodes.new("ShaderNodeOutputMaterial")
    b=nt.nodes.new("ShaderNodeBsdfPrincipled")
    b.inputs["Base Color"].default_value=(1.0,0.78,0.30,1.0)
    b.inputs["Metallic"].default_value=1.0
    b.inputs["Roughness"].default_value=0.20
    nt.links.new(b.outputs[0],o.inputs[0])
    return m

def m_iron(name="Iron"):
    m=bpy.data.materials.new(name); m.use_nodes=True
    nt=m.node_tree
    for n in list(nt.nodes): nt.nodes.remove(n)
    o=nt.nodes.new("ShaderNodeOutputMaterial")
    b=nt.nodes.new("ShaderNodeBsdfPrincipled")
    b.inputs["Base Color"].default_value=(0.05,0.06,0.08,1.0)
    b.inputs["Metallic"].default_value=1.0
    b.inputs["Roughness"].default_value=0.4
    nt.links.new(b.outputs[0],o.inputs[0])
    return m

def m_cyan(name="Cyan"):
    m=bpy.data.materials.new(name); m.use_nodes=True
    nt=m.node_tree
    for n in list(nt.nodes): nt.nodes.remove(n)
    o=nt.nodes.new("ShaderNodeOutputMaterial")
    b=nt.nodes.new("ShaderNodeBsdfPrincipled")
    b.inputs["Base Color"].default_value=(0.06,0.60,0.80,1.0)
    b.inputs["Emission Color"].default_value=(0.06,0.50,0.70,1.0)
    b.inputs["Emission Strength"].default_value=0.4
    b.inputs["Roughness"].default_value=0.3
    nt.links.new(b.outputs[0],o.inputs[0])
    return m

def font():
    for p in ["/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"]:
        if os.path.exists(p):
            try: return bpy.data.fonts.load(p)
            except: pass
    return None

def text(body,name,size=1.0,extrude=0.12,bevel=0.015,f=None):
    """Text lies in XY plane, extruded along Z (faces -Z camera)."""
    c=bpy.data.curves.new(name+"_c",type='FONT')
    c.body=body; c.size=size
    c.align_x='CENTER'; c.align_y='CENTER'
    c.extrude=extrude  # extrudes along Z (both +Z and -Z)
    c.bevel_depth=bevel
    c.bevel_resolution=3
    c.space_character=1.0
    o=bpy.data.objects.new(name,c)
    bpy.context.scene.collection.objects.link(o)
    if f: c.font=f
    return o

def badge(f=None):
    """D monogram in a hex ring, facing -Z (flat to camera)."""
    # Hex ring (flat, in XY plane)
    bpy.ops.mesh.primitive_cylinder_add(radius=0.35,depth=0.06,vertices=6,location=(0,0,0.75))
    plate=bpy.context.active_object
    plate.name="BadgePlate"
    # No rotation — cylinder is along Z, faces are visible from -Z
    for p in plate.data.polygons: p.use_smooth=False

    # D text on the plate
    d=text("D","BadgeD",size=0.42,extrude=0.07,bevel=0.015,f=f)
    d.location=(0,0,0.79)  # slightly in front of plate

    # Outer ring
    bpy.ops.mesh.primitive_torus_add(major_radius=0.5,minor_radius=0.015,
        major_segments=48,minor_segments=6,location=(0,0,0.78))
    ring=bpy.context.active_object
    ring.name="BadgeRing"
    # Torus default is in XY plane — perfect, faces -Z

    e=bpy.data.objects.new("D_Badge",None)
    bpy.context.scene.collection.objects.link(e)
    for o in [plate,d,ring]: o.parent=e
    return e,plate,d,ring

def lights():
    # Key (warm, front-right-above)
    k=bpy.data.lights.new("Key",'AREA')
    k.energy=1500;k.size=5;k.color=(1.0,0.9,0.65)
    ko=bpy.data.objects.new("Key",k)
    ko.location=(3,-2,4)
    ko.rotation_euler=(math.radians(35),math.radians(25),0)
    bpy.context.scene.collection.objects.link(ko)

    # Fill (cool, front-left)
    f=bpy.data.lights.new("Fill",'AREA')
    f.energy=600;f.size=6;f.color=(0.55,0.68,1.0)
    fo=bpy.data.objects.new("Fill",f)
    fo.location=(-3,-2,3)
    fo.rotation_euler=(math.radians(40),math.radians(-20),0)
    bpy.context.scene.collection.objects.link(fo)

    # Rim (behind, warm, for edge glow)
    r=bpy.data.lights.new("Rim",'AREA')
    r.energy=1000;r.size=4;r.color=(1.0,0.78,0.4)
    ro=bpy.data.objects.new("Rim",r)
    ro.location=(0,2,-3)
    ro.rotation_euler=(math.radians(160),0,0)
    bpy.context.scene.collection.objects.link(ro)

    # Top light for text face brightness
    t=bpy.data.lights.new("Top",'AREA')
    t.energy=400;t.size=6;t.color=(1,1,1)
    to=bpy.data.objects.new("Top",t)
    to.location=(0,-1,5)
    to.rotation_euler=(0,0,0)
    bpy.context.scene.collection.objects.link(to)

def camera():
    cd=bpy.data.cameras.new("Cam")
    cd.lens=55
    c=bpy.data.objects.new("Cam",cd)
    # Camera at -Z looking towards +Z... no, Godot camera looks -Z.
    # For Blender render: camera at (0,-6,0) looking +Y sees XY plane text.
    c.location=(0,-5.5,0)
    c.rotation_euler=(math.radians(90),0,0)
    bpy.context.scene.collection.objects.link(c)
    bpy.context.scene.camera=c
    return c

def world():
    w=bpy.data.worlds.new("W")
    bpy.context.scene.world=w
    w.use_nodes=True
    nt=w.node_tree
    for n in list(nt.nodes): nt.nodes.remove(n)
    bg=nt.nodes.new("ShaderNodeBackground")
    bg.inputs[0].default_value=(0.008,0.012,0.02,1.0)
    bg.inputs[1].default_value=0.25
    o=nt.nodes.new("ShaderNodeOutputWorld")
    nt.links.new(bg.outputs[0],o.inputs[0])

def bezier(obj):
    if not(obj.animation_data and obj.animation_data.action): return
    a=obj.animation_data.action
    fcs=[]
    try:
        for l in a.layers:
            for s in l.strips:
                for cb in s.channelbags: fcs.extend(cb.fcurves)
    except: fcs=list(getattr(a,"fcurves",[]))
    for fc in fcs:
        for kp in fc.keyframe_points:
            kp.interpolation='BEZIER'; kp.easing='AUTO'

def animate(badge,wm,sub,line,cam):
    s=bpy.context.scene
    s.frame_start=1; s.frame_end=120

    # Badge scale-in
    badge.scale=(0.01,0.01,0.01)
    badge.keyframe_insert("scale",frame=1)
    badge.scale=(1,1,1)
    badge.keyframe_insert("scale",frame=22)
    badge.location=(0,0,0.75)
    badge.keyframe_insert("location",frame=22)
    badge.location=(0,0,0.80)
    badge.keyframe_insert("location",frame=80)
    badge.location=(0,0,0.75)
    badge.keyframe_insert("location",frame=120)

    # Wordmark slide up
    wm.location=(0,0,-1.2)
    wm.keyframe_insert("location",frame=1)
    wm.keyframe_insert("location",frame=26)
    wm.location=(0,0,0)
    wm.keyframe_insert("location",frame=52)

    # Sub + line
    sub.scale=(0.7,0.7,0.7)
    sub.keyframe_insert("scale",frame=1)
    sub.keyframe_insert("scale",frame=52)
    sub.scale=(1,1,1)
    sub.keyframe_insert("scale",frame=72)

    line.scale=(0.01,1,1)
    line.keyframe_insert("scale",frame=55)
    line.scale=(1,1,1)
    line.keyframe_insert("scale",frame=75)

    cam.location=(0,-6.0,0)
    cam.keyframe_insert("location",frame=1)
    cam.location=(0,-5.5,0)
    cam.keyframe_insert("location",frame=120)

    for o in [badge,wm,sub,line,cam]: bezier(o)

def convert_text_to_mesh():
    """Convert all FONT objects to MESH for reliable rendering."""
    for obj in list(bpy.data.objects):
        if obj.type == 'FONT':
            bpy.context.view_layer.objects.active = obj
            obj.select_set(True)
            bpy.ops.object.convert(target='MESH')
            obj.select_set(False)
    print("Converted all text to mesh")


def export_glb(path):
    bpy.ops.object.select_all(action='DESELECT')
    for o in bpy.data.objects:
        if o.type in ('MESH','FONT','EMPTY'): o.select_set(True)
    bpy.ops.export_scene.gltf(
        filepath=path,use_selection=True,export_format='GLB',
        export_apply=True,export_animations=True,
        export_animation_mode='ACTIONS',export_yup=True,
        export_materials='EXPORT',export_texcoords=True,
        export_normals=True,export_tangents=False,
        export_cameras=False,export_lights=False)
    print(f"GLB: {path} ({os.path.getsize(path):,} bytes)")

def render(path,samples=64):
    s=bpy.context.scene
    s.render.engine='CYCLES'
    s.cycles.device='CPU'
    s.cycles.samples=samples
    s.cycles.use_denoising=True
    s.render.resolution_x=1920
    s.render.resolution_y=1080
    s.render.filepath=path
    s.render.image_settings.file_format='PNG'
    bpy.ops.render.render(write_still=True)
    print(f"Rendered: {path}")

def main():
    reset()
    f=font()
    g=m_gold(); ir=m_iron(); cy=m_cyan()

    b,plate,d,ring=badge(f)
    plate.data.materials.append(ir)
    d.data.materials.append(g)
    ring.data.materials.append(g)

    # MAIN WORDMARK — large, the hero element
    wm=text("D'YOUNGS GAMES","Wordmark",size=1.0,extrude=0.10,bevel=0.012,f=f)
    wm.location=(0,0,0)
    wm.data.materials.append(g)

    # No accent line — text is the hero
    line = bpy.data.objects.new("Line", None)  # empty placeholder for animation
    bpy.context.scene.collection.objects.link(line)

    # STUDIOS
    st=text("STUDIOS","Sub",size=0.28,extrude=0.08,bevel=0.01,f=f)
    st.location=(0,0,-0.7)
    st.data.materials.append(cy)

    world()
    lights()
    cam=camera()
    animate(b,wm,st,line,cam)

    bpy.ops.wm.save_as_mainfile(filepath=BLEND)
    export_glb(GLB)

    s=bpy.context.scene
    convert_text_to_mesh()
    s = bpy.context.scene
    s.frame_set(90)
    render(os.path.join(RENDER,"dygames_v4.png"),samples=64)

    print("=== D'YOUNGS V4 COMPLETE ===")

if __name__=="__main__":
    main()
