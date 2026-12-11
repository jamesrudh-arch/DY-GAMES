"""
build_leverage_title.py — LEVERAGE: CINDER CITY 3D title.

Text in XY plane, camera looks -Z (top-down) for readable text.
Gold "LEVERAGE" + cyan "CINDER CITY" + accent divider.
"""
import bpy, math, os

OUT = "/home/z/my-project/leverage/assets/models"
BLEND = "/home/z/my-project/scripts/blender/leverage_title.blend"
GLB = os.path.join(OUT, "leverage_title.glb")
RENDER = "/home/z/my-project/download/leverage_title"
os.makedirs(RENDER, exist_ok=True)

def reset():
    bpy.ops.object.select_all(action='SELECT')
    bpy.ops.object.delete(use_global=False)
    for c in [bpy.data.meshes,bpy.data.materials,bpy.data.cameras,bpy.data.lights,
              bpy.data.curves,bpy.data.actions,bpy.data.images,bpy.data.node_groups,bpy.data.fonts]:
        for b in list(c):
            try: c.remove(b)
            except: pass

def m_gold():
    m=bpy.data.materials.new("TitleGold"); m.use_nodes=True
    nt=m.node_tree
    for n in list(nt.nodes): nt.nodes.remove(n)
    o=nt.nodes.new("ShaderNodeOutputMaterial")
    b=nt.nodes.new("ShaderNodeBsdfPrincipled")
    b.inputs["Base Color"].default_value=(1.0,0.76,0.28,1.0)
    b.inputs["Metallic"].default_value=1.0
    b.inputs["Roughness"].default_value=0.18
    nt.links.new(b.outputs[0],o.inputs[0])
    return m

def m_cyan():
    m=bpy.data.materials.new("TitleCyan"); m.use_nodes=True
    nt=m.node_tree
    for n in list(nt.nodes): nt.nodes.remove(n)
    o=nt.nodes.new("ShaderNodeOutputMaterial")
    b=nt.nodes.new("ShaderNodeBsdfPrincipled")
    b.inputs["Base Color"].default_value=(0.08,0.62,0.82,1.0)
    b.inputs["Emission Color"].default_value=(0.08,0.52,0.72,1.0)
    b.inputs["Emission Strength"].default_value=0.6
    b.inputs["Roughness"].default_value=0.25
    nt.links.new(b.outputs[0],o.inputs[0])
    return m

def m_divider():
    m=bpy.data.materials.new("Divider"); m.use_nodes=True
    nt=m.node_tree
    for n in list(nt.nodes): nt.nodes.remove(n)
    o=nt.nodes.new("ShaderNodeOutputMaterial")
    b=nt.nodes.new("ShaderNodeBsdfPrincipled")
    b.inputs["Base Color"].default_value=(0.6,0.5,0.4,1.0)
    b.inputs["Metallic"].default_value=1.0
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
    c=bpy.data.curves.new(name+"_c",type='FONT')
    c.body=body; c.size=size
    c.align_x='CENTER'; c.align_y='CENTER'
    c.extrude=extrude; c.bevel_depth=bevel; c.bevel_resolution=3
    c.space_character=1.0
    o=bpy.data.objects.new(name,c)
    bpy.context.scene.collection.objects.link(o)
    if f: c.font=f
    return o

def lights():
    k=bpy.data.lights.new("Key",'AREA')
    k.energy=1500;k.size=5;k.color=(1.0,0.9,0.65)
    ko=bpy.data.objects.new("Key",k)
    ko.location=(4,3,6); ko.rotation_euler=(math.radians(-30),math.radians(25),0)
    bpy.context.scene.collection.objects.link(ko)

    f=bpy.data.lights.new("Fill",'AREA')
    f.energy=600;f.size=6;f.color=(0.55,0.68,1.0)
    fo=bpy.data.objects.new("Fill",f)
    fo.location=(-4,2,5); fo.rotation_euler=(math.radians(-35),math.radians(-20),0)
    bpy.context.scene.collection.objects.link(fo)

    r=bpy.data.lights.new("Rim",'AREA')
    r.energy=500;r.size=4;r.color=(1.0,0.78,0.4)
    ro=bpy.data.objects.new("Rim",r)
    ro.location=(0,-2,-3); ro.rotation_euler=(math.radians(150),0,0)
    bpy.context.scene.collection.objects.link(ro)

def camera():
    cd=bpy.data.cameras.new("Cam"); cd.lens=50
    c=bpy.data.objects.new("Cam",cd)
    c.location=(0,0,10); c.rotation_euler=(0,0,0)
    bpy.context.scene.collection.objects.link(c)
    bpy.context.scene.camera=c
    return c

def world():
    w=bpy.data.worlds.new("W"); bpy.context.scene.world=w
    w.use_nodes=True; nt=w.node_tree
    for n in list(nt.nodes): nt.nodes.remove(n)
    bg=nt.nodes.new("ShaderNodeBackground")
    bg.inputs[0].default_value=(0.01,0.015,0.025,1.0); bg.inputs[1].default_value=0.2
    o=nt.nodes.new("ShaderNodeOutputWorld"); nt.links.new(bg.outputs[0],o.inputs[0])

def bezier(obj):
    if not(obj.animation_data and obj.animation_data.action): return
    a=obj.animation_data.action; fcs=[]
    try:
        for l in a.layers:
            for s in l.strips:
                for cb in s.channelbags: fcs.extend(cb.fcurves)
    except: fcs=list(getattr(a,"fcurves",[]))
    for fc in fcs:
        for kp in fc.keyframe_points: kp.interpolation='BEZIER'; kp.easing='AUTO'

def convert_text():
    for obj in list(bpy.data.objects):
        if obj.type == 'FONT':
            bpy.context.view_layer.objects.active = obj
            obj.select_set(True)
            bpy.ops.object.convert(target='MESH')
            obj.select_set(False)

def animate(lev,cc,div,cam):
    s=bpy.context.scene; s.frame_start=1; s.frame_end=120

    # LEVERAGE fades in (1-30)
    lev.scale=(0.01,0.01,0.01)
    lev.keyframe_insert("scale",frame=1)
    lev.scale=(1,1,1)
    lev.keyframe_insert("scale",frame=30)

    # Divider scales in (30-45)
    div.scale=(0.01,1,1)
    div.keyframe_insert("scale",frame=28)
    div.scale=(1,1,1)
    div.keyframe_insert("scale",frame=45)

    # CINDER CITY fades in (40-65)
    cc.scale=(0.01,0.01,0.01)
    cc.keyframe_insert("scale",frame=1)
    cc.keyframe_insert("scale",frame=38)
    cc.scale=(1,1,1)
    cc.keyframe_insert("scale",frame=65)

    # Camera subtle zoom
    cam.location=(0,0,11)
    cam.keyframe_insert("location",frame=1)
    cam.location=(0,0,10)
    cam.keyframe_insert("location",frame=120)

    for o in [lev,cc,div,cam]: bezier(o)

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
    s.render.engine='CYCLES'; s.cycles.device='CPU'
    s.cycles.samples=samples; s.cycles.use_denoising=True
    s.render.resolution_x=1920; s.render.resolution_y=1080
    s.render.filepath=path; s.render.image_settings.file_format='PNG'
    bpy.ops.render.render(write_still=True)
    print(f"Rendered: {path}")

def main():
    reset()
    f=font()
    g=m_gold(); cy=m_cyan(); dv=m_divider()

    # LEVERAGE (large, top)
    lev=text("LEVERAGE","Leverage",size=1.4,extrude=0.12,bevel=0.015,f=f)
    lev.location=(0,0.35,0)
    lev.data.materials.append(g)

    # Divider line
    bpy.ops.mesh.primitive_cube_add(size=1,location=(0,-0.35,0))
    div=bpy.context.active_object; div.name="Divider"
    div.scale=(3.5,0.015,0.015)
    div.data.materials.append(dv)

    # CINDER CITY (smaller, below)
    cc=text("CINDER CITY","CinderCity",size=0.6,extrude=0.08,bevel=0.01,f=f)
    cc.location=(0,-0.85,0)
    cc.data.materials.append(cy)

    world(); lights(); cam=camera()
    animate(lev,cc,div,cam)

    bpy.ops.wm.save_as_mainfile(filepath=BLEND)
    convert_text()
    export_glb(GLB)
    s=bpy.context.scene; s.frame_set(90)
    render(os.path.join(RENDER,"leverage_title.png"),samples=64)

    print("=== LEVERAGE TITLE COMPLETE ===")

if __name__=="__main__":
    main()
