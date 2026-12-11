"""
inspect_marcus.py — Verify Marcus character asset independently.
Checks: skeleton, materials, mesh integrity, animation, deformation.
"""
import bpy
import sys

glb = "/home/z/my-project/leverage/assets/models/marcus_combat.glb"

# Clear scene
bpy.ops.object.select_all(action='SELECT')
bpy.ops.object.delete(use_global=False)
for c in [bpy.data.meshes, bpy.data.materials, bpy.data.actions, bpy.data.armatures, bpy.data.images]:
    for b in list(c):
        try: c.remove(b)
        except: pass

bpy.ops.import_scene.gltf(filepath=glb)

print("=== MARCUS ASSET INSPECTION ===\n")

# Objects
objs = list(bpy.data.objects)
print(f"Total objects: {len(objs)}")
for o in objs:
    print(f"  {o.name} (type={o.type})")

# Armatures (skeletons)
armatures = [o for o in objs if o.type == 'ARMATURE']
print(f"\nArmatures: {len(armatures)}")
for a in armatures:
    bones = a.data.bones
    print(f"  {a.name}: {len(bones)} bones")
    # Check for common rig defects
    bone_names = [b.name for b in bones]
    has_head = any('head' in b.lower() for b in bone_names)
    has_hips = any('hip' in b.lower() or 'pelvis' in b.lower() for b in bone_names)
    has_hands = any('hand' in b.lower() for b in bone_names)
    print(f"    has_head={has_head}, has_hips={has_hips}, has_hands={has_hands}")
    # List key bones
    key_bones = [b for b in bone_names if any(k in b.lower() for k in ['head','hip','hand','foot','spine','arm','leg'])]
    print(f"    key bones: {key_bones[:15]}")

# Meshes
meshes = [o for o in objs if o.type == 'MESH']
print(f"\nMeshes: {len(meshes)}")
total_verts = 0
total_tris = 0
for m in meshes:
    v = len(m.data.vertices)
    t = len(m.data.polygons)
    total_verts += v
    total_tris += t
    # Check for vertex groups (skin weights)
    vg = len(m.vertex_groups) if m.vertex_groups else 0
    # Check UV
    has_uv = len(m.data.uv_layers) > 0 if hasattr(m.data, 'uv_layers') else False
    print(f"  {m.name}: {v} verts, {t} tris, {vg} vgroups, uv={has_uv}")
    # Check for deformation issues
    if vg == 0:
        print(f"    WARNING: no vertex groups (not skinned)")

print(f"\nTotal: {total_verts} verts, {total_tris} tris")

# Materials
mats = list(bpy.data.materials)
print(f"\nMaterials: {len(mats)}")
for m in mats:
    print(f"  {m.name}")

# Animations (actions)
actions = list(bpy.data.actions)
print(f"\nAnimations: {len(actions)}")
for a in actions[:10]:
    print(f"  {a.name}")
if len(actions) > 10:
    print(f"  ... and {len(actions)-10} more")

# Check for T-pose / A-pose
if armatures:
    arm = armatures[0]
    # Check arm bones rotation
    for bone_name in ['arm_left', 'ArmLeft', 'LeftArm', 'left_arm', 'UpperArm_L']:
        if bone_name in [b.name for b in arm.data.bones]:
            bone = arm.data.bones[bone_name]
            print(f"\n  {bone_name} rotation: {bone.matrix_local.to_euler()}")
            break

print("\n=== INSPECTION COMPLETE ===")
