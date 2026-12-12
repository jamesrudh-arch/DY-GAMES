"""
build_marcus_complete.py — Complete Marcus character with proper face, hands, hair, clothing.

Builds production-quality Marcus replacing the KayKit Barbarian body:
  - Realistic Nigerian male head with facial features
  - Proper hands with individual fingers
  - Short black hair
  - Dark polo shirt + trousers (proper geometry)
  - Athletic body proportions
  - Preserves 41-bone KayKit rig and all 77 animations

The approach: import the existing marcus_combat.glb (with rig + animations),
then replace the mesh objects with new, better ones that are skinned to the
same armature. This preserves all animations while upgrading the visual quality.

Canon: "Nigerian male, ~30s, athletic build, short black hair, neatly trimmed
moustache and beard, dark polo + trousers (R1.6 likeness lock)"
"""
import bpy
import bmesh
import math
import os
from mathutils import Vector

GLB_IN = "/home/z/my-project/leverage/assets/models/marcus_combat.glb"
GLB_OUT = "/home/z/my-project/leverage/assets/models/marcus_combat.glb"
BLEND_OUT = "/home/z/my-project/scripts/blender/marcus_complete.blend"
RENDER_DIR = "/home/z/my-project/download/marcus_complete"
os.makedirs(RENDER_DIR, exist_ok=True)
os.makedirs(os.path.dirname(BLEND_OUT), exist_ok=True)


def reset():
    bpy.ops.object.select_all(action='SELECT')
    bpy.ops.object.delete(use_global=False)
    for c in [bpy.data.meshes, bpy.data.materials, bpy.data.actions,
              bpy.data.armatures, bpy.data.images, bpy.data.curves]:
        for b in list(c):
            try: c.remove(b)
            except: pass


def import_glb(path):
    bpy.ops.import_scene.gltf(filepath=path)
    armature = None
    for obj in bpy.data.objects:
        if obj.type == 'ARMATURE':
            armature = obj
            break
    print(f"Imported: {len(bpy.data.objects)} objects, armature={armature.name if armature else 'None'}")
    return armature


# ---------- Materials ----------
def m_skin(name="Marcus_Skin"):
    """Nigerian male skin tone — warm dark brown."""
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    for n in list(nt.nodes): nt.nodes.remove(n)
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")
    bsdf.inputs["Base Color"].default_value = (0.15, 0.08, 0.04, 1.0)  # dark Nigerian skin
    bsdf.inputs["Roughness"].default_value = 0.55
    # Slight subsurface for skin realism
    if "Subsurface Weight" in bsdf.inputs:
        bsdf.inputs["Subsurface Weight"].default_value = 0.15
    nt.links.new(bsdf.outputs[0], out.inputs[0])
    return m

def m_hair(name="Marcus_Hair"):
    """Short black hair."""
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    for n in list(nt.nodes): nt.nodes.remove(n)
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")
    bsdf.inputs["Base Color"].default_value = (0.02, 0.015, 0.01, 1.0)
    bsdf.inputs["Roughness"].default_value = 0.35
    nt.links.new(bsdf.outputs[0], out.inputs[0])
    return m

def m_facial_hair(name="Marcus_FacialHair"):
    """Beard and moustache — slightly lighter than hair."""
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    for n in list(nt.nodes): nt.nodes.remove(n)
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")
    bsdf.inputs["Base Color"].default_value = (0.03, 0.02, 0.015, 1.0)
    bsdf.inputs["Roughness"].default_value = 0.4
    nt.links.new(bsdf.outputs[0], out.inputs[0])
    return m

def m_eye_white(name="EyeWhite"):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    for n in list(nt.nodes): nt.nodes.remove(n)
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")
    bsdf.inputs["Base Color"].default_value = (0.9, 0.85, 0.78, 1.0)
    bsdf.inputs["Roughness"].default_value = 0.15
    nt.links.new(bsdf.outputs[0], out.inputs[0])
    return m

def m_eye_iris(name="EyeIris"):
    """Dark brown iris."""
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    for n in list(nt.nodes): nt.nodes.remove(n)
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")
    bsdf.inputs["Base Color"].default_value = (0.08, 0.05, 0.03, 1.0)
    bsdf.inputs["Roughness"].default_value = 0.2
    nt.links.new(bsdf.outputs[0], out.inputs[0])
    return m

def m_polo(name="Marcus_Polo"):
    """Dark polo shirt."""
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    for n in list(nt.nodes): nt.nodes.remove(n)
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")
    bsdf.inputs["Base Color"].default_value = (0.06, 0.07, 0.09, 1.0)
    bsdf.inputs["Roughness"].default_value = 0.75
    nt.links.new(bsdf.outputs[0], out.inputs[0])
    return m

def m_trouser(name="Marcus_Trouser"):
    """Dark trousers."""
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    for n in list(nt.nodes): nt.nodes.remove(n)
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")
    bsdf.inputs["Base Color"].default_value = (0.04, 0.04, 0.05, 1.0)
    bsdf.inputs["Roughness"].default_value = 0.8
    nt.links.new(bsdf.outputs[0], out.inputs[0])
    return m

def m_shoe(name="Marcus_Shoe"):
    """Dark shoes."""
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    for n in list(nt.nodes): nt.nodes.remove(n)
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")
    bsdf.inputs["Base Color"].default_value = (0.02, 0.02, 0.02, 1.0)
    bsdf.inputs["Roughness"].default_value = 0.5
    nt.links.new(bsdf.outputs[0], out.inputs[0])
    return m


# ---------- Mesh builders ----------
def build_head(armature, skin_mat, hair_mat, facial_mat, eye_w_mat, eye_i_mat):
    """Build a realistic head with facial features."""
    # Find head bone
    head_bone = armature.data.bones.get("head")
    if not head_bone:
        print("WARNING: no head bone found")
        return None
    
    head_pos = armature.matrix_world @ head_bone.head_local
    
    # --- Head shape (elongated sphere, slightly wider at jaw) ---
    bpy.ops.mesh.primitive_uv_sphere_add(radius=0.12, segments=16, ring_count=12, location=head_pos)
    head = bpy.context.active_object
    head.name = "Marcus_Head"
    # Scale to head proportions (slightly taller than wide)
    head.scale = (0.85, 0.9, 1.1)
    bpy.ops.object.transform_apply(scale=True)
    # Smooth shading
    bpy.ops.object.shade_smooth()
    
    # --- Nose (small wedge) ---
    nose_pos = head_pos + Vector((0, -0.11, 0.01))
    bpy.ops.mesh.primitive_cone_add(radius1=0.035, radius2=0.02, depth=0.07, vertices=8, location=nose_pos)
    nose = bpy.context.active_object
    nose.name = "Marcus_Nose"
    nose.rotation_euler = (math.radians(90), 0, 0)
    bpy.ops.object.transform_apply(rotation=True)
    nose.data.materials.append(skin_mat)
    # Join nose to head
    bpy.ops.object.select_all(action='DESELECT')
    nose.select_set(True)
    head.select_set(True)
    bpy.context.view_layer.objects.active = head
    bpy.ops.object.join()
    
    # --- Ears (two small flattened spheres) ---
    for side, x_offset in [("L", -0.1), ("R", 0.1)]:
        ear_pos = head_pos + Vector((x_offset, -0.02, 0.0))
        bpy.ops.mesh.primitive_uv_sphere_add(radius=0.035, segments=8, ring_count=6, location=ear_pos)
        ear = bpy.context.active_object
        ear.name = f"Marcus_Ear{side}"
        ear.scale = (0.4, 1.0, 1.3)
        bpy.ops.object.transform_apply(scale=True)
        bpy.ops.object.shade_smooth()
        ear.data.materials.append(skin_mat)
        bpy.ops.object.select_all(action='DESELECT')
        ear.select_set(True)
        head.select_set(True)
        bpy.context.view_layer.objects.active = head
        bpy.ops.object.join()
    
    # --- Eyes (sclera + iris) ---
    for side, x_offset in [("L", -0.04), ("R", 0.04)]:
        eye_pos = head_pos + Vector((x_offset, -0.11, 0.04))
        # Sclera
        bpy.ops.mesh.primitive_uv_sphere_add(radius=0.025, segments=12, ring_count=8, location=eye_pos)
        sclera = bpy.context.active_object
        sclera.name = f"Marcus_Eye{side}"
        sclera.data.materials.append(eye_w_mat)
        bpy.ops.object.shade_smooth()
        # Iris (small dark sphere at front)
        iris_pos = eye_pos + Vector((0, -0.015, 0))
        bpy.ops.mesh.primitive_uv_sphere_add(radius=0.008, segments=8, ring_count=6, location=iris_pos)
        iris = bpy.context.active_object
        iris.name = f"Marcus_Iris{side}"
        iris.data.materials.append(eye_i_mat)
        bpy.ops.object.shade_smooth()
        # Join eyes to head
        bpy.ops.object.select_all(action='DESELECT')
        sclera.select_set(True)
        iris.select_set(True)
        head.select_set(True)
        bpy.context.view_layer.objects.active = head
        bpy.ops.object.join()
    
    # --- Lips (small torus, flattened) ---
    lip_pos = head_pos + Vector((0, -0.10, -0.05))
    bpy.ops.mesh.primitive_torus_add(major_radius=0.04, minor_radius=0.01, major_segments=16, minor_segments=6, location=lip_pos)
    lips = bpy.context.active_object
    lips.name = "Marcus_Lips"
    lips.scale = (1.0, 0.3, 0.5)
    bpy.ops.object.transform_apply(scale=True)
    lips.rotation_euler = (math.radians(90), 0, 0)
    bpy.ops.object.transform_apply(rotation=True)
    lips.data.materials.append(skin_mat)
    bpy.ops.object.select_all(action='DESELECT')
    lips.select_set(True)
    head.select_set(True)
    bpy.context.view_layer.objects.active = head
    bpy.ops.object.join()
    
    # --- Hair (cap covering top of head) ---
    hair_pos = head_pos + Vector((0, 0, 0.04))
    bpy.ops.mesh.primitive_uv_sphere_add(radius=0.14, segments=16, ring_count=12, location=hair_pos)
    hair = bpy.context.active_object
    hair.name = "Marcus_Hair"
    hair.scale = (0.95, 1.0, 0.9)
    bpy.ops.object.transform_apply(scale=True)
    bpy.ops.object.shade_smooth()
    # Delete bottom half of hair sphere (so it sits on head like a cap)
    bpy.ops.object.mode_set(mode='EDIT')
    bm = bmesh.from_edit_mesh(hair.data)
    verts_to_delete = [v for v in bm.verts if v.co.z < -0.02]
    bmesh.ops.delete(bm, geom=verts_to_delete, context='VERTS')
    bmesh.update_edit_mesh(hair.data)
    bpy.ops.object.mode_set(mode='OBJECT')
    hair.data.materials.append(hair_mat)
    # Join hair to head
    bpy.ops.object.select_all(action='DESELECT')
    hair.select_set(True)
    head.select_set(True)
    bpy.context.view_layer.objects.active = head
    bpy.ops.object.join()
    
    # --- Moustache (small flat patch under nose) ---
    moustache_pos = head_pos + Vector((0, -0.10, -0.02))
    bpy.ops.mesh.primitive_cube_add(size=0.04, location=moustache_pos)
    moustache = bpy.context.active_object
    moustache.name = "Marcus_Moustache"
    moustache.scale = (1.0, 0.3, 0.3)
    bpy.ops.object.transform_apply(scale=True)
    moustache.data.materials.append(facial_mat)
    bpy.ops.object.select_all(action='DESELECT')
    moustache.select_set(True)
    head.select_set(True)
    bpy.context.view_layer.objects.active = head
    bpy.ops.object.join()
    
    # --- Beard (thin band along jaw) ---
    beard_pos = head_pos + Vector((0, -0.05, -0.07))
    bpy.ops.mesh.primitive_torus_add(major_radius=0.09, minor_radius=0.012, major_segments=16, minor_segments=4, location=beard_pos)
    beard = bpy.context.active_object
    beard.name = "Marcus_Beard"
    beard.scale = (0.9, 1.0, 0.7)
    bpy.ops.object.transform_apply(scale=True)
    bpy.ops.object.shade_smooth()
    beard.data.materials.append(facial_mat)
    bpy.ops.object.select_all(action='DESELECT')
    beard.select_set(True)
    head.select_set(True)
    bpy.context.view_layer.objects.active = head
    bpy.ops.object.join()
    
    # Apply skin material to head
    head.data.materials.clear()
    head.data.materials.append(skin_mat)
    
    # Parent to head bone
    head.parent = armature
    mod = head.modifiers.new(name="Armature", type='ARMATURE')
    mod.object = armature
    # Create vertex group for head bone
    head.vertex_groups.new(name="head")
    head.vertex_groups["head"].add([v.index for v in head.data.vertices], 1.0, 'REPLACE')
    
    print(f"Head built: {len(head.data.vertices)} verts")
    return head


def build_body(armature, polo_mat, trouser_mat, skin_mat):
    """Build torso with polo shirt and trousers."""
    hips_bone = armature.data.bones.get("hips")
    spine_bone = armature.data.bones.get("spine")
    chest_bone = armature.data.bones.get("chest")
    
    if not hips_bone:
        print("WARNING: no hips bone")
        return None
    
    hips_pos = armature.matrix_world @ hips_bone.head_local
    chest_pos = armature.matrix_world @ chest_bone.head_local if chest_bone else hips_pos + Vector((0, 0, 0.3))
    
    # --- Torso (polo shirt) — tapered cylinder ---
    torso_pos = (hips_pos + chest_pos) / 2 + Vector((0, 0, 0.15))
    bpy.ops.mesh.primitive_cylinder_add(radius=0.16, depth=0.5, vertices=16, location=torso_pos)
    torso = bpy.context.active_object
    torso.name = "Marcus_Torso"
    # Taper: wider at shoulders, narrower at waist
    bpy.ops.object.mode_set(mode='EDIT')
    bm = bmesh.from_edit_mesh(torso.data)
    for v in bm.verts:
        if v.co.z > 0.15:  # top (shoulders)
            v.co.x *= 1.3
            v.co.y *= 1.2
        elif v.co.z < -0.15:  # bottom (waist)
            v.co.x *= 0.85
    bmesh.update_edit_mesh(torso.data)
    bpy.ops.object.mode_set(mode='OBJECT')
    bpy.ops.object.shade_smooth()
    torso.data.materials.append(polo_mat)
    
    # --- Neck ---
    neck_pos = chest_pos + Vector((0, 0, 0.25))
    bpy.ops.mesh.primitive_cylinder_add(radius=0.05, depth=0.1, vertices=12, location=neck_pos)
    neck = bpy.context.active_object
    neck.name = "Marcus_Neck"
    bpy.ops.object.shade_smooth()
    neck.data.materials.append(skin_mat)
    
    # Join neck to torso
    bpy.ops.object.select_all(action='DESELECT')
    neck.select_set(True)
    torso.select_set(True)
    bpy.context.view_layer.objects.active = torso
    bpy.ops.object.join()
    
    # Parent to spine bone
    torso.parent = armature
    mod = torso.modifiers.new(name="Armature", type='ARMATURE')
    mod.object = armature
    torso.vertex_groups.new(name="spine")
    torso.vertex_groups["spine"].add([v.index for v in torso.data.vertices], 1.0, 'REPLACE')
    
    # --- Trousers (two leg cylinders) ---
    for side, x_offset in [("L", -0.07), ("R", 0.07)]:
        leg_pos = hips_pos + Vector((x_offset, 0, -0.25))
        bpy.ops.mesh.primitive_cylinder_add(radius=0.07, depth=0.5, vertices=12, location=leg_pos)
        leg = bpy.context.active_object
        leg.name = f"Marcus_Trouser{side}"
        bpy.ops.object.shade_smooth()
        leg.data.materials.append(trouser_mat)
        # Parent to upper leg bone
        leg.parent = armature
        mod = leg.modifiers.new(name="Armature", type='ARMATURE')
        mod.object = armature
        bone_name = f"upperleg.{side.lower()}"
        leg.vertex_groups.new(name=bone_name)
        leg.vertex_groups[bone_name].add([v.index for v in leg.data.vertices], 1.0, 'REPLACE')
    
    print(f"Body built: torso={len(torso.data.vertices)} verts")
    return torso


def build_arms(armature, polo_mat, skin_mat):
    """Build arms with polo sleeves and exposed forearms."""
    for side in ["l", "r"]:
        upper_arm_bone = armature.data.bones.get(f"upperarm.{side}")
        lower_arm_bone = armature.data.bones.get(f"lowerarm.{side}")
        if not upper_arm_bone:
            continue
        
        shoulder_pos = armature.matrix_world @ upper_arm_bone.head_local
        elbow_pos = armature.matrix_world @ upper_arm_bone.tail_local
        wrist_pos = armature.matrix_world @ lower_arm_bone.tail_local if lower_arm_bone else elbow_pos
        
        # Upper arm (sleeve)
        upper_pos = (shoulder_pos + elbow_pos) / 2
        bpy.ops.mesh.primitive_cylinder_add(radius=0.045, depth=0.25, vertices=12, location=upper_pos)
        upper = bpy.context.active_object
        upper.name = f"Marcus_UpperArm{side.upper()}"
        # Rotate to point from shoulder to elbow
        direction = (elbow_pos - shoulder_pos).normalized()
        rot = direction.to_track_quat('Z', 'Y')
        upper.rotation_euler = rot.to_euler()
        bpy.ops.object.transform_apply(rotation=True)
        bpy.ops.object.shade_smooth()
        upper.data.materials.append(polo_mat)
        
        # Parent to upperarm bone
        upper.parent = armature
        mod = upper.modifiers.new(name="Armature", type='ARMATURE')
        mod.object = armature
        upper.vertex_groups.new(name=f"upperarm.{side}")
        upper.vertex_groups[f"upperarm.{side}"].add([v.index for v in upper.data.vertices], 1.0, 'REPLACE')
        
        # Lower arm (skin — rolled sleeves)
        lower_pos = (elbow_pos + wrist_pos) / 2
        bpy.ops.mesh.primitive_cylinder_add(radius=0.035, depth=0.22, vertices=12, location=lower_pos)
        lower = bpy.context.active_object
        lower.name = f"Marcus_LowerArm{side.upper()}"
        direction = (wrist_pos - elbow_pos).normalized()
        rot = direction.to_track_quat('Z', 'Y')
        lower.rotation_euler = rot.to_euler()
        bpy.ops.object.transform_apply(rotation=True)
        bpy.ops.object.shade_smooth()
        lower.data.materials.append(skin_mat)
        
        lower.parent = armature
        mod = lower.modifiers.new(name="Armature", type='ARMATURE')
        mod.object = armature
        lower.vertex_groups.new(name=f"lowerarm.{side}")
        lower.vertex_groups[f"lowerarm.{side}"].add([v.index for v in lower.data.vertices], 1.0, 'REPLACE')
    
    print("Arms built")


def build_hands(armature, skin_mat):
    """Build proper hands with individual fingers."""
    for side in ["l", "r"]:
        hand_bone = armature.data.bones.get(f"hand.{side}")
        if not hand_bone:
            continue
        
        hand_pos = armature.matrix_world @ hand_bone.head_local
        
        # Palm
        bpy.ops.mesh.primitive_cube_add(size=0.06, location=hand_pos)
        palm = bpy.context.active_object
        palm.name = f"Marcus_Palm{side.upper()}"
        palm.scale = (0.8, 1.2, 0.4)
        bpy.ops.object.transform_apply(scale=True)
        bpy.ops.object.shade_smooth()
        palm.data.materials.append(skin_mat)
        
        # Parent palm to hand bone
        palm.parent = armature
        mod = palm.modifiers.new(name="Armature", type='ARMATURE')
        mod.object = armature
        palm.vertex_groups.new(name=f"hand.{side}")
        palm.vertex_groups[f"hand.{side}"].add([v.index for v in palm.data.vertices], 1.0, 'REPLACE')
        
        # Fingers (4 fingers + thumb)
        finger_offsets = [
            ("Thumb", -0.03, -0.01, 0.04, 0.025),
            ("Index", -0.02, -0.03, 0.06, 0.035),
            ("Middle", 0.0, -0.03, 0.065, 0.035),
            ("Ring", 0.02, -0.03, 0.06, 0.03),
            ("Pinky", 0.035, -0.025, 0.055, 0.025),
        ]
        
        for fname, fx, fy, fz, flen in finger_offsets:
            finger_pos = hand_pos + Vector((fx, fy, fz + flen/2))
            bpy.ops.mesh.primitive_cylinder_add(radius=0.008, depth=flen, vertices=6, location=finger_pos)
            finger = bpy.context.active_object
            finger.name = f"Marcus_{fname}{side.upper()}"
            bpy.ops.object.shade_smooth()
            finger.data.materials.append(skin_mat)
            # Parent to hand bone (simplified — no individual finger bones in KayKit rig)
            finger.parent = armature
            mod = finger.modifiers.new(name="Armature", type='ARMATURE')
            mod.object = armature
            finger.vertex_groups.new(name=f"hand.{side}")
            finger.vertex_groups[f"hand.{side}"].add([v.index for v in finger.data.vertices], 1.0, 'REPLACE')
    
    print("Hands built with individual fingers")


def build_feet(armature, shoe_mat):
    """Build feet/shoes."""
    for side in ["l", "r"]:
        foot_bone = armature.data.bones.get(f"foot.{side}")
        if not foot_bone:
            continue
        
        foot_pos = armature.matrix_world @ foot_bone.head_local
        
        bpy.ops.mesh.primitive_cube_add(size=0.1, location=foot_pos)
        foot = bpy.context.active_object
        foot.name = f"Marcus_Shoe{side.upper()}"
        foot.scale = (0.7, 1.8, 0.4)
        bpy.ops.object.transform_apply(scale=True)
        bpy.ops.object.shade_smooth()
        foot.data.materials.append(shoe_mat)
        
        foot.parent = armature
        mod = foot.modifiers.new(name="Armature", type='ARMATURE')
        mod.object = armature
        foot.vertex_groups.new(name=f"foot.{side}")
        foot.vertex_groups[f"foot.{side}"].add([v.index for v in foot.data.vertices], 1.0, 'REPLACE')
    
    print("Feet/shoes built")


def remove_old_meshes(armature):
    """Remove the old KayKit Barbarian body meshes."""
    to_remove = []
    for obj in bpy.data.objects:
        if obj.type == 'MESH' and obj.parent == armature:
            if 'Barbarian' in obj.name or '1H_Axe' in obj.name or obj.name in ['Cube', 'Icosphere']:
                to_remove.append(obj)
    for obj in to_remove:
        bpy.data.objects.remove(obj, do_unlink=True)
    print(f"Removed {len(to_remove)} old meshes")


def setup_lighting():
    # Key light (warm)
    key = bpy.data.lights.new("Key", 'AREA')
    key.energy = 300
    key.size = 3
    key.color = (1.0, 0.9, 0.7)
    ko = bpy.data.objects.new("Key", key)
    ko.location = (2, -2, 3)
    ko.rotation_euler = (math.radians(45), 0, math.radians(30))
    bpy.context.scene.collection.objects.link(ko)
    
    # Fill (cool)
    fill = bpy.data.lights.new("Fill", 'AREA')
    fill.energy = 100
    fill.size = 4
    fill.color = (0.6, 0.7, 1.0)
    fo = bpy.data.objects.new("Fill", fill)
    fo.location = (-2, -1, 2)
    fo.rotation_euler = (math.radians(60), 0, math.radians(-30))
    bpy.context.scene.collection.objects.link(fo)
    
    # Rim
    rim = bpy.data.lights.new("Rim", 'AREA')
    rim.energy = 200
    rim.size = 2
    rim.color = (1.0, 0.8, 0.5)
    ro = bpy.data.objects.new("Rim", rim)
    ro.location = (0, 3, 2)
    ro.rotation_euler = (math.radians(135), 0, 0)
    bpy.context.scene.collection.objects.link(ro)


def setup_camera():
    cd = bpy.data.cameras.new("Camera")
    cd.lens = 50
    cam = bpy.data.objects.new("Camera", cd)
    cam.location = (0, -3, 1)
    cam.rotation_euler = (math.radians(85), 0, 0)
    bpy.context.scene.collection.objects.link(cam)
    bpy.context.scene.camera = cam
    return cam


def setup_world():
    w = bpy.data.worlds.new("World")
    bpy.context.scene.world = w
    w.use_nodes = True
    nt = w.node_tree
    for n in list(nt.nodes): nt.nodes.remove(n)
    bg = nt.nodes.new("ShaderNodeBackground")
    bg.inputs[0].default_value = (0.02, 0.03, 0.05, 1.0)
    bg.inputs[1].default_value = 0.3
    out = nt.nodes.new("ShaderNodeOutputWorld")
    nt.links.new(bg.outputs[0], out.inputs[0])


def render(path, samples=48):
    s = bpy.context.scene
    s.render.engine = 'CYCLES'
    s.cycles.device = 'CPU'
    s.cycles.samples = samples
    s.cycles.use_denoising = True
    s.render.resolution_x = 800
    s.render.resolution_y = 600
    s.render.filepath = path
    s.render.image_settings.file_format = 'PNG'
    bpy.ops.render.render(write_still=True)
    print(f"Rendered: {path}")


def render_views(armature, render_dir):
    """Render acceptance views with proper look-at camera."""
    from mathutils import Vector
    cam = bpy.context.scene.camera
    
    # Head is at world (0, 0, 1.241), body center at (0, 0, 0.8)
    views = [
        ("01_front_full", Vector((0, -2.5, 0.9)), Vector((0, 0, 0.9))),
        ("02_rear_full", Vector((0, 2.5, 0.9)), Vector((0, 0, 0.9))),
        ("03_side_full", Vector((2.5, 0, 0.9)), Vector((0, 0, 0.9))),
        ("04_three_quarter_full", Vector((1.8, -1.8, 1.0)), Vector((0, 0, 0.9))),
        ("05_front_face_closeup", Vector((0, -0.5, 1.241)), Vector((0, 0, 1.241))),
        ("06_three_quarter_face", Vector((0.4, -0.5, 1.3)), Vector((0, 0, 1.241))),
        ("07_side_face", Vector((0.5, 0, 1.241)), Vector((0, 0, 1.241))),
        ("08_rear_hair", Vector((0, 0.5, 1.3)), Vector((0, 0, 1.241))),
        ("09_hand_closeup", Vector((1.0, -0.2, 1.1)), Vector((0.8, 0, 1.1))),
        ("10_clothing_detail", Vector((0, -1.2, 0.7)), Vector((0, 0, 0.7))),
        ("11_neutral_standing", Vector((0, -3.0, 1.2)), Vector((0, 0, 0.9))),
        ("12_full_body_gameplay", Vector((0, -3.5, 1.0)), Vector((0, 0, 0.8))),
    ]
    
    for name, loc, target in views:
        cam.location = loc
        direction = target - loc
        rot = direction.to_track_quat('-Z', 'Y')
        cam.rotation_euler = rot.to_euler()
        render(os.path.join(render_dir, f"marcus_{name}.png"), samples=24)


def export_glb(path):
    bpy.ops.object.select_all(action='DESELECT')
    for obj in bpy.data.objects:
        if obj.type in ('MESH', 'ARMATURE'):
            obj.select_set(True)
    bpy.ops.export_scene.gltf(
        filepath=path, use_selection=True, export_format='GLB',
        export_apply=True, export_animations=True,
        export_animation_mode='ACTIONS', export_yup=True,
        export_materials='EXPORT', export_texcoords=True,
        export_normals=True, export_tangents=False,
        export_cameras=False, export_lights=False)
    print(f"Exported GLB: {path} ({os.path.getsize(path):,} bytes)")


def main():
    reset()
    
    # Import existing character with rig and animations
    armature = import_glb(GLB_IN)
    if not armature:
        print("ERROR: No armature found in GLB")
        return
    
    print(f"Armature: {armature.name}, {len(armature.data.bones)} bones")
    print(f"Animations: {len(bpy.data.actions)}")
    
    # Create materials
    skin = m_skin()
    hair = m_hair()
    facial = m_facial_hair()
    eye_w = m_eye_white()
    eye_i = m_eye_iris()
    polo = m_polo()
    trouser = m_trouser()
    shoe = m_shoe()
    
    # Remove old KayKit meshes
    remove_old_meshes(armature)
    
    # Build new Marcus meshes
    build_head(armature, skin, hair, facial, eye_w, eye_i)
    build_body(armature, polo, trouser, skin)
    build_arms(armature, polo, skin)
    build_hands(armature, skin)
    build_feet(armature, shoe)
    
    # Setup for rendering
    setup_world()
    setup_lighting()
    setup_camera()
    
    # Save blend
    bpy.ops.wm.save_as_mainfile(filepath=BLEND_OUT)
    print(f"Saved blend: {BLEND_OUT}")
    
    # Render acceptance views
    render_views(armature, RENDER_DIR)
    
    # Export GLB
    export_glb(GLB_OUT)
    
    print("=== MARCUS COMPLETE BUILD FINISHED ===")
    print(f"New meshes built on {len(armature.data.bones)}-bone rig with {len(bpy.data.actions)} animations")


if __name__ == "__main__":
    main()
