"""
build_dygames_v5.py — D'YOUNGS GAMES identity with correct orientation.

KEY INSIGHT: Blender text lies in the XY plane (Z=0).
Camera must look along -Z (from above) to see text face-on.
This produces readable text.

For Godot: the GLB will have text in XY plane. Godot camera at +Z looking -Z
will see the text face-on (Godot's default camera direction).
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
    b.inputs["Emission Strength"].default_value=0.5
    b.inputs["Roughness"].default_value=0.3
    nt.links.new(b.outputs[0],o.inputs[0])
    return m

def font():
    for p in ["/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"]:
        if os.path.exists(p):
            try: return bpy.data.fonts.load(p)
            except: pass
    return None

def text(body,name,size=1.0,extrude=0.08,bevel=0.01,f=None):
    """Text in XY plane, extruded along Z. Camera looks -Z to see face."""
    c=bpy.data.curves.new(name+"_c",type='FONT')
    c.body=body; c.size=size
    c.align_x='CENTER'; c.align_y='CENTER'
    c.extrude=extrude
    c.bevel_depth=bevel
    c.bevel_resolution=3
    c.space_character=1.0
    o=bpy.data.objects.new(name,c)
    bpy.context.scene.collection.objects.link(o)
    if f: c.font=f
    return o

def badge(f):
    """D monogram badge in XY plane, above the wordmark."""
    # Hex plate (cylinder along Z = visible from -Z)
    bpy.ops.mesh.primitive_cylinder_add(radius=0.35,depth=0.06,vertices=6,location=(0,0.85,0))
    plate=bpy.context.active_object
    plate.name="BadgePlate"
    for p in plate.data.polygons: p.use_smooth=False

    d=text("D","BadgeD",size=0.42,extrude=0.06,bevel=0.012,f=f)
    d.location=(0,0.85,0.04)

    bpy.ops.mesh.primitive_torus_add(major_radius=0.5,minor_radius=0.012,
        major_segments=48,minor_segments=6,location=(0,0.85,0.03))
    ring=bpy.context.active_object
    ring.name="BadgeRing"

    e=bpy.data.objects.new("D_Badge",None)
    bpy.context.scene.collection.objects.link(e)
    for o in [plate,d,ring]: o.parent=e
    return e,plate,d,ring

def lights():
    # Key (warm, from upper-right)
    k=bpy.data.lights.new("Key",'AREA')
    k.energy=1500;k.size=5;k.color=(1.0,0.9,0.65)
    ko=bpy.data.objects.new("Key",k)
    ko.location=(4,3,6)
    ko.rotation_euler=(math.radians(-30),math.radians(25),0)
    bpy.context.scene.collection.objects.link(ko)

    # Fill (cool, from upper-left)
    f=bpy.data.lights.new("Fill",'AREA')
    f.energy=600;f.size=6;f.color=(0.55,0.68,1.0)
    fo=bpy.data.objects.new("Fill",f)
    fo.location=(-4,2,5)
    fo.rotation_euler=(math.radians(-35),math.radians(-20),0)
    bpy.context.scene.collection.objects.link(fo)

    # Rim (from below, for edge glow)
    r=bpy.data.lights.new("Rim",'AREA')
    r.energy=400;r.size=4;r.color=(1.0,0.78,0.4)
    ro=bpy.data.objects.new("Rim",r)
    ro.location=(0,-2,-3)
    ro.rotation_euler=(math.radians(150),0,0)
    bpy.context.scene.collection.objects.link(ro)

def camera():
    cd=bpy.data.cameras.new("Cam")
    cd.lens=50
    c=bpy.data.objects.new("Cam",cd)
    # Camera at +Z looking -Z (top-down on XY text plane)
    c.location=(0,0,10)
    c.rotation_euler=(0,0,0)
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
    bg.inputs[1].default_value=0.2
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

def convert_text_to_mesh():
    for obj in list(bpy.data.objects):
        if obj.type == 'FONT':
            bpy.context.view_layer.objects.active = obj
            obj.select_set(True)
            bpy.ops.object.convert(target='MESH')
            obj.select_set(False)

def animate(badge,wm,sub,cam):
    s=bpy.context.scene
    s.frame_start=1; s.frame_end=120

    # Badge scale-in (1-22)
    badge.scale=(0.01,0.01,0.01)
    badge.keyframe_insert("scale",frame=1)
    badge.scale=(1,1,1)
    badge.keyframe_insert("scale",frame=22)

    # Wordmark: fade in via scale (28-52)
    wm.scale=(0.01,0.01,0.01)
    wm.keyframe_insert("scale",frame=1)
    wm.keyframe_insert("scale",frame=26)
    wm.scale=(1,1,1)
    wm.keyframe_insert("scale",frame=52)

    # Sub text (55-75)
    sub.scale=(0.5,0.5,0.5)
    sub.keyframe_insert("scale",frame=1)
    sub.keyframe_insert("scale",frame=52)
    sub.scale=(1,1,1)
    sub.keyframe_insert("scale",frame=72)

    # Camera subtle zoom
    cam.location=(0,0,11)
    cam.keyframe_insert("location",frame=1)
    cam.location=(0,0,10)
    cam.keyframe_insert("location",frame=120)

    for o in [badge,wm,sub,cam]: bezier(o)

def export_glb(path):
    bpy.ops.object.select_all(action='DESELECT')
    for o in bpy.data.objects:
        if o.type in ('MESH','EMPTY'): o.select_set(True)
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

    # Badge above wordmark (Y=0.85 = up in screen)
    b,plate,d,ring=badge(f)
    plate.data.materials.append(ir)
    d.data.materials.append(g)
    ring.data.materials.append(g)

    # MAIN WORDMARK — large, centered
    wm=text("D'YOUNGS GAMES","Wordmark",size=0.85,extrude=0.08,bevel=0.01,f=f)
    wm.location=(0,0,0)
    wm.data.materials.append(g)

    # STUDIOS below wordmark
    st=text("GAMES","SubText",size=0.28,extrude=0.06,bevel=0.008,f=f)
    st.location=(0,-0.55,0)
    st.data.materials.append(cy)

    world()
    lights()
    cam=camera()
    animate(b,wm,st,cam)

    bpy.ops.wm.save_as_mainfile(filepath=BLEND)
    convert_text_to_mesh()
    export_glb(GLB)

    s=bpy.context.scene
    s.frame_set(90)
    render(os.path.join(RENDER,"dygames_v5.png"),samples=64)

    print("=== D'YOUNGS V5 COMPLETE ===")

if __name__=="__main__":
    main()
