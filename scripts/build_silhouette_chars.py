"""
build_silhouette_chars.py — Convert Quaternius Animated Human to 3 posed GLB silhouettes.
Run with: blender -b -P build_silhouette_chars.py

Produces 3 character silhouettes for the LEVERAGE title cinematic:
  1. sil_fighter.glb — combat-ready stance (fists up, weight forward)
  2. sil_operative.glb — alert idle, hand near hip (hooded silhouette)
  3. sil_boss.glb — imposing wide stance, arms behind back

Each is exported as a single GLB with the character mesh + a dark material
(silhouette-friendly: unlit black with slight rim sheen).
"""
import bpy
import os
import math

SRC_FBX = "/home/z/my-project/assets_src/quaternius_chars/animated_human/Animated Human by @Quaternius/FBX/Animated Human.fbx"
OUT_DIR = "/home/z/my-project/leverage/assets/models"
os.makedirs(OUT_DIR, exist_ok=True)

def clear_scene():
    bpy.ops.wm.read_factory_settings(use_empty=True)

def load_character(name):
    """Load the FBX and return the armature + mesh."""
    bpy.ops.import_scene.fbx(filepath=SRC_FBX)
    armature = None
    mesh = None
    for obj in bpy.context.scene.objects:
        if obj.type == 'ARMATURE':
            armature = obj
            obj.name = name + "_armature"
        elif obj.type == 'MESH':
            mesh = obj
            obj.name = name + "_mesh"
    return armature, mesh

def make_silhouette_material(name):
    """Dark unlit material with slight rim — reads as pure silhouette."""
    mat = bpy.data.materials.new(name)
    mat.use_nodes = True
    nodes = mat.node_tree.nodes
    links = mat.node_tree.links
    nodes.clear()
    output = nodes.new("ShaderNodeOutputMaterial")
    output.location = (300, 0)
    # Use an Emission shader with very dark color for silhouette + slight rim
    # Actually use Principled with dark base + low roughness for rim catch
    bsdf = nodes.new("ShaderNodeBsdfPrincipled")
    bsdf.location = (0, 0)
    bsdf.inputs['Base Color'].default_value = (0.01, 0.01, 0.015, 1.0)  # near-black
    bsdf.inputs['Metallic'].default_value = 0.0
    bsdf.inputs['Roughness'].default_value = 0.35  # catches rim light
    links.new(bsdf.outputs['BSDF'], output.inputs['Surface'])
    return mat

def pose_fighter(armature):
    """Combat-ready stance: fists up, slight forward lean."""
    bpy.context.view_layer.objects.active = armature
    bpy.ops.object.mode_set(mode='POSE')
    # Get the pose bones — Quaternius rig has standard bone names
    pose = armature.pose
    # Spine: slight forward lean
    for bone_name in ['Spine', 'Spine1', 'Chest', 'UpperChest']:
        if bone_name in pose.bones:
            pose.bones[bone_name].rotation_euler = (math.radians(8), 0, 0)
    # Shoulders up slightly
    for bone_name in ['Shoulder.L', 'Shoulder.R']:
        if bone_name in pose.bones:
            pose.bones[bone_name].rotation_euler = (0, 0, math.radians(-5) if 'R' in bone_name else math.radians(5))
    # Arms: bent at elbow, fists up near face (guard position)
    for side in ['L', 'R']:
        upper = f'UpperArm.{side}'
        lower = f'ForeArm.{side}'
        hand = f'Hand.{side}'
        if upper in pose.bones:
            pose.bones[upper].rotation_euler = (math.radians(-30 if side == 'L' else -30), math.radians(40 if side == 'L' else -40), math.radians(60 if side == 'L' else -60))
        if lower in pose.bones:
            pose.bones[lower].rotation_euler = (math.radians(-90), 0, 0)
        if hand in pose.bones:
            pose.bones[hand].rotation_euler = (math.radians(-20), 0, 0)
    # Legs: slight wide stance
    for side in ['L', 'R']:
        upper = f'Thigh.{side}'
        lower = f'Shin.{side}'
        if upper in pose.bones:
            pose.bones[upper].rotation_euler = (0, 0, math.radians(8 if side == 'L' else -8))
        if lower in pose.bones:
            pose.bones[lower].rotation_euler = (math.radians(5), 0, 0)
    # Head: slight tilt down
    if 'Head' in pose.bones:
        pose.bones['Head'].rotation_euler = (math.radians(-5), 0, math.radians(3))
    bpy.ops.object.mode_set(mode='OBJECT')

def pose_operative(armature):
    """Alert idle, one hand near hip, weight shifted."""
    bpy.context.view_layer.objects.active = armature
    bpy.ops.object.mode_set(mode='POSE')
    pose = armature.pose
    # Spine: upright but slightly twisted
    for bone_name in ['Spine', 'Spine1', 'Chest']:
        if bone_name in pose.bones:
            pose.bones[bone_name].rotation_euler = (math.radians(-2), 0, math.radians(4))
    # Right arm: down at side
    if 'UpperArm.R' in pose.bones:
        pose.bones['UpperArm.R'].rotation_euler = (0, 0, math.radians(-15))
    if 'ForeArm.R' in pose.bones:
        pose.bones['ForeArm.R'].rotation_euler = (math.radians(-30), 0, math.radians(-10))
    # Left arm: hand near hip (reaching for weapon)
    if 'UpperArm.L' in pose.bones:
        pose.bones['UpperArm.L'].rotation_euler = (math.radians(20), 0, math.radians(25))
    if 'ForeArm.L' in pose.bones:
        pose.bones['ForeArm.L'].rotation_euler = (math.radians(-70), 0, math.radians(15))
    # Legs: narrow stance, weight on right
    if 'Thigh.L' in pose.bones:
        pose.bones['Thigh.L'].rotation_euler = (0, 0, math.radians(3))
    if 'Thigh.R' in pose.bones:
        pose.bones['Thigh.R'].rotation_euler = (0, 0, math.radians(-2))
    # Head: looking forward, slight turn
    if 'Head' in pose.bones:
        pose.bones['Head'].rotation_euler = (0, math.radians(-8), 0)
    bpy.ops.object.mode_set(mode='OBJECT')

def pose_boss(armature):
    """Imposing wide stance, arms behind back."""
    bpy.context.view_layer.objects.active = armature
    bpy.ops.object.mode_set(mode='POSE')
    pose = armature.pose
    # Spine: tall, chest out
    for bone_name in ['Spine', 'Spine1', 'Chest', 'UpperChest']:
        if bone_name in pose.bones:
            pose.bones[bone_name].rotation_euler = (math.radians(-5), 0, 0)
    # Both arms behind back
    for side in ['L', 'R']:
        upper = f'UpperArm.{side}'
        lower = f'ForeArm.{side}'
        if upper in pose.bones:
            pose.bones[upper].rotation_euler = (math.radians(-40), 0, math.radians(30 if side == 'L' else -30))
        if lower in pose.bones:
            pose.bones[lower].rotation_euler = (math.radians(60), 0, math.radians(10 if side == 'L' else -10))
    # Wide leg stance
    for side in ['L', 'R']:
        upper = f'Thigh.{side}'
        if upper in pose.bones:
            pose.bones[upper].rotation_euler = (0, 0, math.radians(12 if side == 'L' else -12))
    # Head: level, looking down slightly at camera
    if 'Head' in pose.bones:
        pose.bones['Head'].rotation_euler = (math.radians(-8), 0, 0)
    bpy.ops.object.mode_set(mode='OBJECT')

def export_glb(name):
    glb_path = f"{OUT_DIR}/{name}.glb"
    bpy.ops.export_scene.gltf(
        filepath=glb_path,
        export_format='GLB',
        use_selection=False,
        export_apply=True,
        export_yup=True,
        export_materials='EXPORT',
        export_cameras=False,
        export_lights=False,
        export_animations=False,  # static pose only
    )
    print(f"  Exported {glb_path} ({os.path.getsize(glb_path)} bytes)")
    return glb_path

# Build 3 silhouettes
configs = [
    ("sil_fighter", pose_fighter),
    ("sil_operative", pose_operative),
    ("sil_boss", pose_boss),
]

for name, pose_fn in configs:
    print(f"=== Building {name} ===")
    clear_scene()
    armature, mesh = load_character(name)
    if armature is None:
        print(f"  ERROR: no armature found for {name}")
        continue
    # Apply silhouette material
    sil_mat = make_silhouette_material(f"{name}_mat")
    if mesh:
        mesh.data.materials.clear()
        mesh.data.materials.append(sil_mat)
    # Pose
    pose_fn(armature)
    # Apply pose as rest (so the export keeps the pose even without animation)
    bpy.context.view_layer.objects.active = armature
    bpy.ops.object.mode_set(mode='POSE')
    bpy.ops.pose.armature_apply(selected=False)
    bpy.ops.object.mode_set(mode='OBJECT')
    # Export
    export_glb(name)

print("=== ALL SILHOUETTES BUILT ===")
