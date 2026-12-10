"""
r05_marcus_combat_anims.py — R05 / P05-M2 Combat Animation Set
LEVERAGE: CINDER CITY · §12 (Character & Animation Pipeline) + §7 (CState machine) + §17 (Combat)

Retargets KayKit CC0 animation library clips onto Marcus's Rigify skeleton,
then exports a single marcus.glb containing all combat + locomotion clips
as separate Action animations for Godot's AnimationPlayer.

Spec compliance:
  - §12: Quaternius Universal Animation Library provides CC0 anims; retarget via
    bone-name mapping in Blender, export single marcus.glb with all anims as Actions.
  - §17 Combat tuning: jab/straight/roundhouse/throw/drunk-swing/baton-strike +
    block + hitstun + dodge required.
  - §7 CState machine: clips must drive FREE→STARTUP→ACTIVE→RECOVERY transitions.

Output: leverage/assets/models/marcus_combat.glb
        leverage/assets/blender/marcus_combat.blend (source)
"""
import bpy, bmesh, math, os, sys, json
from mathutils import Vector, Matrix, Quaternion

# ---------- paths ----------
KAYKIT_GLB = "/home/z/my-project/assets_src/quaternius/KayKit-Character-Pack-Adventures-1.0-main/addons/kaykit_character_pack_adventures/Characters/gltf/Barbarian.glb"
MARCUS_BLEND_SRC = "/home/z/my-project/scripts/blender/marcus_hero_pilot.blend"
OUT_BLEND = "/home/z/my-project/scripts/blender/marcus_combat.blend"
OUT_GLB = "/home/z/my-project/leverage/assets/models/marcus_combat.glb"
os.makedirs(os.path.dirname(OUT_BLEND), exist_ok=True)
os.makedirs(os.path.dirname(OUT_GLB), exist_ok=True)

# ---------- KayKit → Marcus Rigify bone name mapping ----------
# Marcus Rigify: spine (pelvis root), spine.001-006 (spine chain up to head=face)
# KayKit: hips (pelvis), spine, chest, neck, head, shoulder.l/r, upperarm.l/r, etc.
BONE_MAP = {
    # pelvis/hips
    "hips":      "spine",
    # spine chain (KayKit has 1 spine bone + chest; Marcus has 6 spine bones)
    "spine":     "spine.002",   # mid-spine
    "chest":     "spine.004",   # upper chest
    "neck":      "spine.005",
    "head":      "face",        # Marcus 'face' is the head bone
    # arms (KayKit lowercase .l/.r; Marcus uses .L/.R)
    "shoulder.l": "shoulder.L",
    "shoulder.r": "shoulder.R",
    "upperarm.l": "upper_arm.L",
    "upperarm.r": "upper_arm.R",
    "lowerarm.l": "forearm.L",
    "lowerarm.r": "forearm.R",
    "hand.l":     "hand.L",
    "hand.r":     "hand.R",
    # legs
    "upperleg.l": "thigh.L",
    "upperleg.r": "thigh.R",
    "lowerleg.l": "shin.L",
    "lowerleg.r": "shin.R",
    "foot.l":     "foot.L",
    "foot.r":     "foot.R",
    "toes.l":     "toe.L",
    "toes.r":     "toe.R",
}

# KayKit animations to retarget (mapped to our combat/locomotion names)
# Selection per §17 combat table + §12 required animation list
ANIMS_TO_RETARGET = {
    # Locomotion
    "Idle":                    "idle",
    "Walking_A":               "walk",
    "Running_A":               "run",
    "Walking_Backwards":       "walk_back",
    "Running_Strafe_Left":     "strafe_left",
    "Running_Strafe_Right":    "strafe_right",
    "Jump_Start":              "jump_start",
    "Jump_Idle":               "jump_idle",
    "Jump_Land":               "jump_land",
    # Combat — Brawler (§17 table)
    "Unarmed_Melee_Attack_Punch_A":  "punch_light",   # jab
    "Unarmed_Melee_Attack_Punch_B":  "punch_heavy",   # straight
    "Unarmed_Melee_Attack_Kick":     "kick",          # roundhouse (closest)
    # Combat — block/hitstun/dodge
    "Block":                          "block",
    "Block_Hit":                      "hitstun",
    "Dodge_Backward":                 "dodge_back",
    "Dodge_Forward":                  "dodge_forward",
    "Dodge_Left":                     "dodge_left",
    "Dodge_Right":                    "dodge_right",
    # Combat — weapon disciplines (§17)
    "1H_Melee_Attack_Chop":           "baton_strike",   # Weapon discipline
    "1H_Melee_Attack_Slice_Diagonal": "pipe_swing",
    "2H_Melee_Attack_Spin":           "drunk_swing",    # Drunken Fighting
    # Other useful
    "Hit_A":                          "hit_react_a",
    "Hit_B":                          "hit_react_b",
    "Death_A":                        "knockout",
    "Lie_StandUp":                    "get_up",
    "Interact":                       "interact_bend",
    "PickUp":                         "interact_pickup",
    "Throw":                          "throw_distraction",
}


def log(msg):
    print(f"[R05] {msg}")


# ---------- step 1: open Marcus blend ----------
log("Opening Marcus source blend...")
bpy.ops.wm.open_mainfile(filepath=MARCUS_BLEND_SRC)

marcus_armature = None
for obj in bpy.data.objects:
    if obj.type == 'ARMATURE':
        marcus_armature = obj
        break

if marcus_armature is None:
    log("ERROR: No armature in Marcus blend")
    sys.exit(1)

log(f"Marcus armature: {marcus_armature.name} ({len(marcus_armature.data.bones)} bones)")

# Set Marcus armature as active
bpy.context.view_layer.objects.active = marcus_armature
marcus_armature.select_set(True)

# ---------- step 2: import KayKit GLB ----------
log("Importing KayKit Barbarian GLB...")
bpy.ops.import_scene.gltf(filepath=KAYKIT_GLB)

kaykit_armature = None
for obj in bpy.data.objects:
    if obj.type == 'ARMATURE' and obj is not marcus_armature:
        kaykit_armature = obj
        break

if kaykit_armature is None:
    log("ERROR: KayKit armature not imported")
    sys.exit(1)

log(f"KayKit armature: {kaykit_armature.name} ({len(kaykit_armature.data.bones)} bones)")
log(f"KayKit actions available: {len([a for a in bpy.data.actions])}")

# ---------- step 3: retarget animations ----------
# Strategy: For each KayKit action, copy its fcurves onto a NEW action
# attached to the Marcus armature, mapping bone names via BONE_MAP.
# We use bone pose matrices — for each frame in source action, evaluate
# source bone pose, apply same local rotation/translation to mapped Marcus bone.

log("Starting animation retarget...")

# Build inverse map: Marcus bone -> KayKit bone
inverse_map = {v: k for k, v in BONE_MAP.items()}

# Get Marcus's existing action (Idle) so we can preserve it
existing_marcus_actions = [a.name for a in bpy.data.actions if marcus_armature in [o for o in bpy.data.objects if o.animation_data and o.animation_data.action == a]]
log(f"Marcus existing actions: {existing_marcus_actions}")

retargeted_count = 0
failed_anims = []

# Deselect all
bpy.ops.object.select_all(action='DESELECT')

for kaykit_anim_name, marcus_anim_name in ANIMS_TO_RETARGET.items():
    log(f"Retargeting: {kaykit_anim_name} -> {marcus_anim_name}")
    
    # Find the source action
    source_action = None
    for action in bpy.data.actions:
        if action.name == kaykit_anim_name:
            source_action = action
            break
    
    if source_action is None:
        log(f"  WARN: source action '{kaykit_anim_name}' not found, skipping")
        failed_anims.append((kaykit_anim_name, "source not found"))
        continue
    
    # Get frame range
    frame_start = int(source_action.frame_range[0])
    frame_end = int(source_action.frame_range[1])
    log(f"  Source frame range: {frame_start}-{frame_end}")
    
    # Apply the source action to KayKit armature temporarily
    kaykit_armature.animation_data_create()
    kaykit_armature.animation_data.action = source_action
    
    # Create new action for Marcus
    new_action = bpy.data.actions.new(name=marcus_anim_name)
    
    # Set Marcus armature to use the new action
    if marcus_armature.animation_data is None:
        marcus_armature.animation_data_create()
    marcus_armature.animation_data.action = new_action
    
    # Switch to POSE mode for Marcus
    bpy.context.view_layer.objects.active = marcus_armature
    marcus_armature.select_set(True)
    bpy.ops.object.mode_set(mode='POSE')
    
    # For each frame, copy pose from KayKit bones to Marcus bones
    scene = bpy.context.scene
    scene.frame_set(frame_start)
    
    for frame in range(frame_start, frame_end + 1):
        scene.frame_set(frame)
        bpy.context.view_layer.update()
        
        # For each mapped bone, copy pose
        for kk_bone_name, marcus_bone_name in BONE_MAP.items():
            kk_pb = kaykit_armature.pose.bones.get(kk_bone_name)
            marcus_pb = marcus_armature.pose.bones.get(marcus_bone_name)
            
            if kk_pb is None or marcus_pb is None:
                continue
            
            # Copy local rotation (quaternion) and location
            marcus_pb.rotation_quaternion = kk_pb.rotation_quaternion.copy()
            marcus_pb.rotation_euler = kk_pb.rotation_euler.copy()
            marcus_pb.location = kk_pb.location.copy()
            marcus_pb.scale = kk_pb.scale.copy()
        
        # Insert keyframes on Marcus bones for this frame
        for kk_bone_name, marcus_bone_name in BONE_MAP.items():
            marcus_pb = marcus_armature.pose.bones.get(marcus_bone_name)
            if marcus_pb is None:
                continue
            marcus_pb.keyframe_insert(data_path="rotation_quaternion", frame=frame)
            marcus_pb.keyframe_insert(data_path="rotation_euler", frame=frame)
            marcus_pb.keyframe_insert(data_path="location", frame=frame)
    
    bpy.ops.object.mode_set(mode='OBJECT')
    log(f"  Retargeted: {frame_end - frame_start + 1} frames")
    retargeted_count += 1

# Clear KayKit armature's action (don't export KayKit)
kaykit_armature.animation_data.action = None

# Remove KayKit object from scene (we only want Marcus in export)
bpy.data.objects.remove(kaykit_armature, do_unlink=True)
log(f"Removed KayKit armature from scene")

log(f"Retargeted {retargeted_count} animations; failed: {len(failed_anims)}")
if failed_anims:
    for name, reason in failed_anims:
        log(f"  FAILED: {name} - {reason}")

# ---------- step 4: list final Marcus actions ----------
log(f"Final Marcus actions ({len(bpy.data.actions)}):")
for action in bpy.data.actions:
    # Blender 5.2: actions use slots/layers, but frame_range still works
    try:
        fr = action.frame_range
        log(f"  {action.name}: range {fr}")
    except Exception as e:
        log(f"  {action.name}: (cannot read range: {e})")

# ---------- step 5: save .blend ----------
log(f"Saving blend: {OUT_BLEND}")
bpy.ops.wm.save_as_mainfile(filepath=OUT_BLEND)

# ---------- step 6: export GLB ----------
log(f"Exporting GLB: {OUT_GLB}")

# Select only Marcus armature + child meshes
bpy.ops.object.select_all(action='DESELECT')
marcus_armature.select_set(True)
# Select Marcus's child meshes
for obj in bpy.data.objects:
    if obj.type == 'MESH' and obj.parent is not None:
        # Check if parent is Marcus armature or its descendants
        p = obj.parent
        while p is not None:
            if p == marcus_armature:
                obj.select_set(True)
                break
            p = p.parent

bpy.context.view_layer.objects.active = marcus_armature

# Export GLB with all actions as animations (Blender 5.2 API)
# Use only the parameters we know work — defaults handle the rest
bpy.ops.export_scene.gltf(
    filepath=OUT_GLB,
    export_format='GLB',
    use_selection=True,
    export_apply=True,
    export_animations=True,
    export_animation_mode='ACTIONS',
    export_skins=True,
    export_morph=False,
    export_cameras=False,
    export_lights=False,
    export_extras=False,
)

# Verify export
if os.path.exists(OUT_GLB):
    sz = os.path.getsize(OUT_GLB)
    log(f"GLB exported: {sz} bytes ({sz/1024:.1f} KB)")
else:
    log("ERROR: GLB export failed")
    sys.exit(1)

# ---------- step 7: validate GLB ----------
import struct, json as _json
log("Validating GLB structure...")
with open(OUT_GLB, 'rb') as f:
    magic = f.read(4)
    version = struct.unpack('<I', f.read(4))[0]
    length = struct.unpack('<I', f.read(4))[0]
    chunk_length = struct.unpack('<I', f.read(4))[0]
    chunk_type = f.read(4)
    json_data = _json.loads(f.read(chunk_length).decode('utf-8'))

n_meshes = len(json_data.get('meshes', []))
n_anims = len(json_data.get('animations', []))
n_skins = len(json_data.get('skins', []))
n_nodes = len(json_data.get('nodes', []))
n_materials = len(json_data.get('materials', []))

log(f"GLB structure: {n_nodes} nodes, {n_meshes} meshes, {n_materials} materials, {n_skins} skins, {n_anims} animations")

if n_anims < 6:
    log(f"FAIL: Expected >=6 animations, got {n_anims}")
    sys.exit(1)
if n_skins < 1:
    log(f"FAIL: Expected >=1 skin, got {n_skins}")
    sys.exit(1)

log(f"Animation names in GLB:")
for anim in json_data.get('animations', []):
    log(f"  - {anim.get('name')}")

log("=== R05 RETARGET COMPLETE ===")
log(f"Output: {OUT_GLB}")
log(f"Animations: {n_anims}")
log(f"Skins: {n_skins}")
