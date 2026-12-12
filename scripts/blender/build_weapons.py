"""
build_weapons.py — Create production weapon 3D assets for Run 16.

Weapons per V10 canon and roadmap:
  1. Fists (unarmed — already in Marcus rig)
  2. Baton (police baton — WEAPON discipline, 1H)
  3. Pipe (metal pipe — WEAPON discipline, 1H)
  4. Pistol (semi-auto pistol — WEAPON discipline, 1H ranged)
  5. Knife (combat knife — WEAPON discipline, 1H)

Each weapon:
  - Real 3D geometry in Blender
  - PBR materials (metal, plastic, rubber)
  - Correct scale (~human hand size)
  - Export as individual GLB for Godot
  - Attachment point at grip
"""
import bpy
import math
import os

OUT_DIR = "/home/z/my-project/leverage/assets/models/weapons"
os.makedirs(OUT_DIR, exist_ok=True)


def reset():
    bpy.ops.object.select_all(action='SELECT')
    bpy.ops.object.delete(use_global=False)
    for c in [bpy.data.meshes, bpy.data.materials, bpy.data.cameras,
              bpy.data.lights, bpy.data.curves, bpy.data.actions, bpy.data.images]:
        for b in list(c):
            try: c.remove(b)
            except: pass


def m_metal(name="WeaponMetal"):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    for n in list(nt.nodes): nt.nodes.remove(n)
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")
    bsdf.inputs["Base Color"].default_value = (0.4, 0.42, 0.45, 1.0)
    bsdf.inputs["Metallic"].default_value = 1.0
    bsdf.inputs["Roughness"].default_value = 0.3
    nt.links.new(bsdf.outputs[0], out.inputs[0])
    return m

def m_rubber(name="Rubber"):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    for n in list(nt.nodes): nt.nodes.remove(n)
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")
    bsdf.inputs["Base Color"].default_value = (0.05, 0.05, 0.06, 1.0)
    bsdf.inputs["Metallic"].default_value = 0.0
    bsdf.inputs["Roughness"].default_value = 0.8
    nt.links.new(bsdf.outputs[0], out.inputs[0])
    return m

def m_wood(name="Wood"):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    for n in list(nt.nodes): nt.nodes.remove(n)
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")
    bsdf.inputs["Base Color"].default_value = (0.3, 0.2, 0.1, 1.0)
    bsdf.inputs["Roughness"].default_value = 0.6
    nt.links.new(bsdf.outputs[0], out.inputs[0])
    return m

def m_dark_metal(name="DarkMetal"):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    for n in list(nt.nodes): nt.nodes.remove(n)
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")
    bsdf.inputs["Base Color"].default_value = (0.08, 0.08, 0.09, 1.0)
    bsdf.inputs["Metallic"].default_value = 1.0
    bsdf.inputs["Roughness"].default_value = 0.4
    nt.links.new(bsdf.outputs[0], out.inputs[0])
    return m


def build_baton():
    """Police baton: rubber grip + metal shaft."""
    # Grip (cylinder, rubber)
    bpy.ops.mesh.primitive_cylinder_add(radius=0.018, depth=0.12, vertices=16, location=(0, 0, 0.06))
    grip = bpy.context.active_object
    grip.name = "BatonGrip"

    # Shaft (cylinder, metal, longer)
    bpy.ops.mesh.primitive_cylinder_add(radius=0.015, depth=0.35, vertices=16, location=(0, 0, 0.295))
    shaft = bpy.context.active_object
    shaft.name = "BatonShaft"

    # Tip cap
    bpy.ops.mesh.primitive_uv_sphere_add(radius=0.016, location=(0, 0, 0.47))
    tip = bpy.context.active_object
    tip.name = "BatonTip"

    # Pommel
    bpy.ops.mesh.primitive_uv_sphere_add(radius=0.02, location=(0, 0, 0))
    pommel = bpy.context.active_object
    pommel.name = "BatonPommel"

    # Materials
    rubber = m_rubber()
    metal = m_metal()
    grip.data.materials.append(rubber)
    pommel.data.materials.append(metal)
    shaft.data.materials.append(metal)
    tip.data.materials.append(metal)

    # Parent to empty at grip point
    empty = bpy.data.objects.new("Baton", None)
    bpy.context.scene.collection.objects.link(empty)
    for o in [grip, shaft, tip, pommel]:
        o.parent = empty

    return empty


def build_pipe():
    """Metal pipe: cylindrical weapon."""
    # Main pipe
    bpy.ops.mesh.primitive_cylinder_add(radius=0.02, depth=0.5, vertices=16, location=(0, 0, 0.25))
    pipe = bpy.context.active_object
    pipe.name = "PipeBody"

    # End cap 1
    bpy.ops.mesh.primitive_cylinder_add(radius=0.025, depth=0.03, vertices=16, location=(0, 0, 0.015))
    cap1 = bpy.context.active_object
    cap1.name = "PipeCap1"

    # End cap 2
    bpy.ops.mesh.primitive_cylinder_add(radius=0.025, depth=0.03, vertices=16, location=(0, 0, 0.485))
    cap2 = bpy.context.active_object
    cap2.name = "PipeCap2"

    # Grip wrap (slightly larger cylinder at bottom)
    bpy.ops.mesh.primitive_cylinder_add(radius=0.023, depth=0.1, vertices=16, location=(0, 0, 0.07))
    wrap = bpy.context.active_object
    wrap.name = "PipeGrip"

    metal = m_metal()
    dark = m_dark_metal()
    pipe.data.materials.append(metal)
    cap1.data.materials.append(dark)
    cap2.data.materials.append(dark)
    wrap.data.materials.append(m_dark_metal("DarkMetal2"))

    empty = bpy.data.objects.new("Pipe", None)
    bpy.context.scene.collection.objects.link(empty)
    for o in [pipe, cap1, cap2, wrap]:
        o.parent = empty

    return empty


def build_pistol():
    """Semi-auto pistol: slide, frame, grip, trigger."""
    # Slide (top part)
    bpy.ops.mesh.primitive_cube_add(size=1, location=(0, 0, 0.08))
    slide = bpy.context.active_object
    slide.name = "PistolSlide"
    slide.scale = (0.025, 0.12, 0.025)

    # Frame (lower)
    bpy.ops.mesh.primitive_cube_add(size=1, location=(0, 0, 0.045))
    frame = bpy.context.active_object
    frame.name = "PistolFrame"
    frame.scale = (0.022, 0.1, 0.02)

    # Grip
    bpy.ops.mesh.primitive_cube_add(size=1, location=(0, -0.03, -0.02))
    grip = bpy.context.active_object
    grip.name = "PistolGrip"
    grip.scale = (0.02, 0.04, 0.05)
    grip.rotation_euler = (math.radians(-15), 0, 0)

    # Trigger guard
    bpy.ops.mesh.primitive_torus_add(major_radius=0.018, minor_radius=0.003,
        major_segments=16, minor_segments=6, location=(0, 0.01, 0.02))
    guard = bpy.context.active_object
    guard.name = "PistolTriggerGuard"
    guard.rotation_euler = (math.radians(90), 0, 0)

    # Barrel tip
    bpy.ops.mesh.primitive_cylinder_add(radius=0.008, depth=0.02, vertices=12, location=(0, 0.07, 0.08))
    barrel = bpy.context.active_object
    barrel.name = "PistolBarrel"

    dark = m_dark_metal()
    metal = m_metal()
    slide.data.materials.append(dark)
    frame.data.materials.append(dark)
    grip.data.materials.append(m_dark_metal("GripPlastic"))
    guard.data.materials.append(dark)
    barrel.data.materials.append(metal)

    empty = bpy.data.objects.new("Pistol", None)
    bpy.context.scene.collection.objects.link(empty)
    for o in [slide, frame, grip, guard, barrel]:
        o.parent = empty

    return empty


def build_knife():
    """Combat knife: blade + handle."""
    # Blade
    bpy.ops.mesh.primitive_cube_add(size=1, location=(0, 0.03, 0))
    blade = bpy.context.active_object
    blade.name = "KnifeBlade"
    blade.scale = (0.003, 0.12, 0.02)

    # Handle
    bpy.ops.mesh.primitive_cube_add(size=1, location=(0, -0.04, 0))
    handle = bpy.context.active_object
    handle.name = "KnifeHandle"
    handle.scale = (0.012, 0.06, 0.015)

    # Guard
    bpy.ops.mesh.primitive_cube_add(size=1, location=(0, -0.01, 0))
    guard = bpy.context.active_object
    guard.name = "KnifeGuard"
    guard.scale = (0.018, 0.005, 0.018)

    metal = m_metal()
    dark = m_dark_metal()
    blade.data.materials.append(metal)
    handle.data.materials.append(dark)
    guard.data.materials.append(dark)

    empty = bpy.data.objects.new("Knife", None)
    bpy.context.scene.collection.objects.link(empty)
    for o in [blade, handle, guard]:
        o.parent = empty

    return empty


def export_glb(obj, path):
    bpy.ops.object.select_all(action='DESELECT')
    obj.select_set(True)
    for child in obj.children_recursive:
        child.select_set(True)
    bpy.ops.export_scene.gltf(
        filepath=path, use_selection=True, export_format='GLB',
        export_apply=True, export_animations=False,
        export_yup=True, export_materials='EXPORT',
        export_texcoords=True, export_normals=True,
        export_cameras=False, export_lights=False)
    print(f"Exported: {path} ({os.path.getsize(path):,} bytes)")


def main():
    # Baton
    reset()
    baton = build_baton()
    bpy.ops.wm.save_as_mainfile(filepath=os.path.join(OUT_DIR, "baton.blend"))
    export_glb(baton, os.path.join(OUT_DIR, "baton.glb"))

    # Pipe
    reset()
    pipe = build_pipe()
    bpy.ops.wm.save_as_mainfile(filepath=os.path.join(OUT_DIR, "pipe.blend"))
    export_glb(pipe, os.path.join(OUT_DIR, "pipe.glb"))

    # Pistol
    reset()
    pistol = build_pistol()
    bpy.ops.wm.save_as_mainfile(filepath=os.path.join(OUT_DIR, "pistol.blend"))
    export_glb(pistol, os.path.join(OUT_DIR, "pistol.glb"))

    # Knife
    reset()
    knife = build_knife()
    bpy.ops.wm.save_as_mainfile(filepath=os.path.join(OUT_DIR, "knife.blend"))
    export_glb(knife, os.path.join(OUT_DIR, "knife.glb"))

    print("=== ALL WEAPONS BUILT ===")


if __name__ == "__main__":
    main()
