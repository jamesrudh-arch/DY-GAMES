"""
build_dygames_identity.py — Professional D'YOUNGS GAMES 3D studio identity.
"""
import bpy, math, os

OUT_DIR = "/home/z/my-project/leverage/assets/models"
BLEND = "/home/z/my-project/scripts/blender/dygames_identity.blend"
GLB = os.path.join(OUT_DIR, "dygames_identity.glb")
RENDER = "/home/z/my-project/download/dygames_identity"
os.makedirs(OUT_DIR, exist_ok=True)
os.makedirs(RENDER, exist_ok=True)

def reset():
    bpy.ops.object.select_all(action='SELECT')
    bpy.ops.object.delete(use_global=False)
    for c in [bpy.data.meshes,bpy.data.materials,bpy.data.cameras,bpy.data.lights,bpy.data.curves,bpy.data.actions,bpy.data.images,bpy.data.node_groups,bpy.data.fonts]:
        for b in list(c):
            try: c.remove(b)
            except: pass

def load_font():
    for p in ["/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"]:
        if os.path.exists(p):
            try: return bpy.data.fonts.load(p)
            except: pass
    return None

def make_gold():
    m=bpy.data.materials.new("Gold"); m.use_nodes=True; nt=m.node_tree
    for n in list(nt.nodes): nt.nodes.remove(n)
    o=nt.nodes.new("ShaderNodeOutputMaterial"); b=nt.nodes.new("ShaderNodeBsdfPrincipled")
    b.inputs["Base Color"].default_value=(1.0,0.78,0.30,1.0); b.inputs["Metallic"].default_value=1.0; b.inputs["Roughness"].default_value=0.20
    nt.links.new(b.outputs[0],o.inputs[0]); return m

def make_iron():
    m=bpy.data.materials.new("Iron"); m.use_nodes=True; nt=m.node_tree
    for n in list(nt.nodes): nt.nodes.remove(n)
    o=nt.nodes.new("ShaderNodeOutputMaterial"); b=nt.nodes.new("ShaderNodeBsdfPrincipled")
    b.inputs["Base Color"].default_value=(0.05,0.06,0.08,1.0); b.inputs["Metallic"].default_value=1.0; b.inputs["Roughness"].default_value=0.4
    nt.links.new(b.outputs[0],o.inputs[0]); return m

def make_cyan():
    m=bpy.data.materials.new("Cyan"); m.use_nodes=True; nt=m.node_tree
    for n in list(nt.nodes): nt.nodes.remove(n)
    o=nt.nodes.new("ShaderNodeOutputMaterial"); b=nt.nodes.new("ShaderNodeBsdfPrincipled")
    b.inputs["Base Color"].default_value=(0.06,0.60,0.80,1.0); b.inputs["Emission Color"].default_value=(0.06,0.50,0.70,1.0); b.inputs["Emission Strength"].default_value=0.5; b.inputs["Roughness"].default_value=0.3
    nt.links.new(b.outputs[0],o.inputs[0]); return m

def make_text(body,name,size=1.0,extrude=0.15,bevel=0.02,font=None):
    c=bpy.data.curves.new(name+"_c",type='FONT'); c.body=body; c.size=size; c.align_x='CENTER'; c.align_y='CENTER'; c.extrude=extrude; c.bevel_depth=bevel; c.bevel_resolution=4
    o=bpy.data.objects.new(name,c); bpy.context.scene.collection.objects.link(o)
    if font: c.font=font
    return o

def convert_to_mesh(obj):
    bpy.context.view_layer.objects.active=obj; obj.select_set(True); bpy.ops.object.convert(target='MESH'); obj.select_set(False)

def build_emblem(font,gold,iron):
    bpy.ops.mesh.primitive_cylinder_add(radius=0.6,depth=0.1,vertices=6,location=(0,1.5,0))
    plate=bpy.context.active_object; plate.name="EmblemPlate"
    for p in plate.data.polygons: p.use_smooth=False
    plate.data.materials.append(iron)
    d=make_text("D","EmblemD",size=0.7,extrude=0.12,bevel=0.02,font=font)
    d.location=(0,1.5,0.07); d.data.materials.append(gold); convert_to_mesh(d)
    bpy.ops.mesh.primitive_torus_add(major_radius=0.5,minor_radius=0.02,major_segments=48,minor_segments=8,location=(0,1.5,0.05))
    ring=bpy.context.active_object; ring.name="EmblemRing"; ring.data.materials.append(gold)
    e=bpy.data.objects.new("D_Emblem",None); bpy.context.scene.collection.objects.link(e)
    for o in [plate,d,ring]: o.parent=e
    return e

def build_lighting():
    k=bpy.data.lights.new("Key",'AREA'); k.energy=800;k.size=4;k.color=(1.0,0.9,0.65)
    ko=bpy.data.objects.new("Key",k); ko.location=(3,-3,4); ko.rotation_euler=(math.radians(45),0,math.radians(30))
    bpy.context.scene.collection.objects.link(ko)
    f=bpy.data.lights.new("Fill",'AREA'); f.energy=400;f.size=5;f.color=(0.55,0.68,1.0)
    fo=bpy.data.objects.new("Fill",f); fo.location=(-3,-2,3); fo.rotation_euler=(math.radians(55),0,math.radians(-25))
    bpy.context.scene.collection.objects.link(fo)
    r=bpy.data.lights.new("Rim",'AREA'); r.energy=600;r.size=3;r.color=(1.0,0.78,0.4)
    ro=bpy.data.objects.new("Rim",r); ro.location=(0,4,2); ro.rotation_euler=(math.radians(135),0,0)
    bpy.context.scene.collection.objects.link(ro)

def build_camera():
    cd=bpy.data.cameras.new("Cam"); cd.lens=50
    cam=bpy.data.objects.new("Cam",cd); cam.location=(0,0,8); cam.rotation_euler=(0,0,0)
    bpy.context.scene.collection.objects.link(cam); bpy.context.scene.camera=cam; return cam

def build_world():
    w=bpy.data.worlds.new("W"); bpy.context.scene.world=w; w.use_nodes=True; nt=w.node_tree
    for n in list(nt.nodes): nt.nodes.remove(n)
    bg=nt.nodes.new("ShaderNodeBackground"); bg.inputs[0].default_value=(0.008,0.012,0.02,1.0); bg.inputs[1].default_value=0.2
    out=nt.nodes.new("ShaderNodeOutputWorld"); nt.links.new(bg.outputs[0],out.inputs[0])

def set_bezier(obj):
    if not(obj.animation_data and obj.animation_data.action): return
    a=obj.animation_data.action; fcs=[]
    try:
        for l in a.layers:
            for s in l.strips:
                for cb in s.channelbags: fcs.extend(cb.fcurves)
    except: fcs=list(getattr(a,"fcurves",[]))
    for fc in fcs:
        for kp in fc.keyframe_points: kp.interpolation='BEZIER'; kp.easing='AUTO'

def animate(badge,wm,st,cam):
    s=bpy.context.scene; s.frame_start=1; s.frame_end=120
    badge.scale=(0.01,0.01,0.01); badge.keyframe_insert("scale",frame=1); badge.scale=(1,1,1); badge.keyframe_insert("scale",frame=25)
    wm.scale=(0.01,0.01,0.01); wm.keyframe_insert("scale",frame=1); wm.keyframe_insert("scale",frame=20); wm.scale=(1,1,1); wm.keyframe_insert("scale",frame=50)
    st.scale=(0.5,0.5,0.5); st.keyframe_insert("scale",frame=1); st.keyframe_insert("scale",frame=45); st.scale=(1,1,1); st.keyframe_insert("scale",frame=70)
    cam.location=(0,0,9); cam.keyframe_insert("location",frame=1); cam.location=(0,0,8); cam.keyframe_insert("location",frame=120)
    for o in [badge,wm,st,cam]: set_bezier(o)

def export_glb(path):
    bpy.ops.object.select_all(action='DESELECT')
    for o in bpy.data.objects:
        if o.type in ('MESH','EMPTY'): o.select_set(True)
    bpy.ops.export_scene.gltf(filepath=path,use_selection=True,export_format='GLB',export_apply=True,export_animations=True,export_animation_mode='ACTIONS',export_yup=True,export_materials='EXPORT',export_texcoords=True,export_normals=True,export_tangents=False,export_cameras=False,export_lights=False)
    print(f"GLB: {path} ({os.path.getsize(path):,} bytes)")

def render(path,samples=48):
    s=bpy.context.scene; s.render.engine='CYCLES'; s.cycles.device='CPU'; s.cycles.samples=samples; s.cycles.use_denoising=True
    s.render.resolution_x=1920; s.render.resolution_y=1080; s.render.filepath=path; s.render.image_settings.file_format='PNG'
    bpy.ops.render.render(write_still=True); print(f"Rendered: {path}")

def main():
    reset(); font=load_font(); gold=make_gold(); iron=make_iron(); cyan=make_cyan()
    badge=build_emblem(font,gold,iron)
    wm=make_text("D'YOUNGS GAMES","Wordmark",size=1.2,extrude=0.15,bevel=0.02,font=font)
    wm.location=(0,0,0); wm.data.materials.append(gold); convert_to_mesh(wm)
    st=make_text("STUDIOS","SubText",size=0.4,extrude=0.08,bevel=0.01,font=font)
    st.location=(0,-1.0,0); st.data.materials.append(cyan); convert_to_mesh(st)
    build_world(); build_lighting(); cam=build_camera(); animate(badge,wm,st,cam)
    bpy.ops.wm.save_as_mainfile(filepath=BLEND); export_glb(GLB)
    s=bpy.context.scene; s.frame_set(90); render(os.path.join(RENDER,"dygames_hero.png"),samples=48)
    print("=== D'YOUNGS GAMES IDENTITY COMPLETE ===")

if __name__=="__main__": main()
