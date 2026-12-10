"""
build_marcus.py — Blender authoring of a rigged humanoid character (Marcus)
LEVERAGE: CINDER CITY · V10.3 P05-M1 (character foundation)

Self-authored (CC0 / project-owned) so there is zero licence/download uncertainty.
Builds a low-poly humanoid mesh with a proper armature (pelvis->spine->neck->head,
shoulders->arms, hips->legs), skinning, and two animation clips (idle, walk) using
forward-kinematic keyframes on the bones. Exports GLB with skeleton + animations
for Godot import and retargeting.

Run headless:
  blender-4.2.10-linux-x64/blender --background --python build_marcus.py
"""
import bpy, math, os

OUT = "/home/z/my-project/leverage/assets/glb/marcus.glb"

bpy.ops.wm.read_factory_settings(use_empty=True)
scene = bpy.context.scene
for o in list(bpy.data.objects): bpy.data.objects.remove(o, do_unlink=True)

# ---------- materials ----------
def mat(name, color, rough=0.7):
    m = bpy.data.materials.new(name); m.use_nodes = True
    b = m.node_tree.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value = (*color, 1.0)
    b.inputs["Roughness"].default_value = rough
    return m

MAT_SKIN  = mat("skin", (0.82, 0.66, 0.52), 0.6)
MAT_SHIRT = mat("shirt", (0.14, 0.16, 0.22), 0.85)
MAT_PANTS = mat("pants", (0.09, 0.10, 0.13), 0.9)
MAT_HAIR  = mat("hair", (0.12, 0.08, 0.06), 0.7)
MAT_SHOE  = mat("shoe", (0.05, 0.05, 0.06), 0.5)

# ---------- armature (humanoid skeleton) ----------
# Bone names follow a Godot-retargetable convention.
bpy.ops.object.armature_add(enter_editmode=True, location=(0,0,0))
arm = bpy.context.object
arm.name = "Armature"
# remove the default bone
bpy.ops.armature.select_all(action='SELECT'); bpy.ops.armature.delete()

def add_bone(name, head, tail, parent=None, connect=False):
    b = arm.data.edit_bones.new(name)
    b.head = head; b.tail = tail
    if parent: b.parent = parent; b.use_connect = connect
    return b

# pelvis is root
pelvis = add_bone("pelvis", (0,0,0.95), (0,0,1.05))
spine  = add_bone("spine", (0,0,1.05), (0,0,1.30), pelvis, True)
chest  = add_bone("chest", (0,0,1.30), (0,0,1.50), spine, True)
neck   = add_bone("neck",  (0,0,1.50), (0,0,1.60), chest, True)
head   = add_bone("head",  (0,0,1.60), (0,0,1.78), neck, True)

# arms
sh_l = add_bone("shoulder.L", (0.06,0,1.48), (0.20,0,1.45), chest, False)
arm_l = add_bone("upper_arm.L", (0.20,0,1.45), (0.20,0,1.10), sh_l, False)
fore_l = add_bone("forearm.L", (0.20,0,1.10), (0.20,0,0.82), arm_l, True)
hand_l = add_bone("hand.L", (0.20,0,0.82), (0.20,0,0.72), fore_l, True)

sh_r = add_bone("shoulder.R", (-0.06,0,1.48), (-0.20,0,1.45), chest, False)
arm_r = add_bone("upper_arm.R", (-0.20,0,1.45), (-0.20,0,1.10), sh_r, False)
fore_r = add_bone("forearm.R", (-0.20,0,1.10), (-0.20,0,0.82), arm_r, True)
hand_r = add_bone("hand.R", (-0.20,0,0.82), (-0.20,0,0.72), fore_r, True)

# legs
hip_l = add_bone("hip.L", (0.08,0,0.95), (0.10,0,0.50), pelvis, False)
knee_l = add_bone("knee.L", (0.10,0,0.50), (0.10,0,0.25), hip_l, True)
foot_l = add_bone("foot.L", (0.10,0,0.25), (0.10,0.08,0.05), knee_l, True)
toe_l = add_bone("toe.L", (0.10,0.08,0.05), (0.10,0.18,0.05), foot_l, True)

hip_r = add_bone("hip.R", (-0.08,0,0.95), (-0.10,0,0.50), pelvis, False)
knee_r = add_bone("knee.R", (-0.10,0,0.50), (-0.10,0,0.25), hip_r, True)
foot_r = add_bone("foot.R", (-0.10,0,0.25), (-0.10,0.08,0.05), knee_r, True)
toe_r = add_bone("toe.R", (-0.10,0.08,0.05), (-0.10,0.18,0.05), foot_r, True)

bpy.ops.object.mode_set(mode='OBJECT')

# ---------- mesh (low-poly body parts as separate cubes, joined) ----------
def add_part(name, loc, size, mat, parent_arm=arm):
    bpy.ops.mesh.primitive_cube_add(size=1, location=loc)
    o = bpy.context.object; o.name = name
    o.scale = (size[0]/2, size[1]/2, size[2]/2)
    bpy.ops.object.transform_apply(scale=True)
    o.data.materials.append(mat)
    # parent to armature with automatic weights later; for now keep as mesh
    return o

parts = []
parts.append(add_part("m_hips",   (0,0,0.98), (0.22,0.16,0.22), MAT_PANTS))
parts.append(add_part("m_torso",  (0,0,1.30), (0.30,0.18,0.40), MAT_SHIRT))
parts.append(add_part("m_chest",  (0,0,1.45), (0.32,0.20,0.22), MAT_SHIRT))
parts.append(add_part("m_neck",   (0,0,1.55), (0.10,0.10,0.10), MAT_SKIN))
parts.append(add_part("m_head",   (0,0,1.68), (0.22,0.22,0.26), MAT_SKIN))
parts.append(add_part("m_hair",   (0,0.02,1.80),(0.24,0.24,0.10), MAT_HAIR))
# arms
parts.append(add_part("m_uarm_l", (0.20,0,1.27),(0.09,0.09,0.36), MAT_SHIRT))
parts.append(add_part("m_farm_l", (0.20,0,0.96),(0.08,0.08,0.30), MAT_SKIN))
parts.append(add_part("m_hand_l", (0.20,0,0.77),(0.09,0.09,0.10), MAT_SKIN))
parts.append(add_part("m_uarm_r", (-0.20,0,1.27),(0.09,0.09,0.36), MAT_SHIRT))
parts.append(add_part("m_farm_r", (-0.20,0,0.96),(0.08,0.08,0.30), MAT_SKIN))
parts.append(add_part("m_hand_r", (-0.20,0,0.77),(0.09,0.09,0.10), MAT_SKIN))
# legs
parts.append(add_part("m_uleg_l", (0.10,0,0.72),(0.11,0.11,0.44), MAT_PANTS))
parts.append(add_part("m_lleg_l", (0.10,0,0.37),(0.10,0.10,0.34), MAT_PANTS))
parts.append(add_part("m_shoe_l", (0.10,0.04,0.06),(0.12,0.22,0.07), MAT_SHOE))
parts.append(add_part("m_uleg_r", (-0.10,0,0.72),(0.11,0.11,0.44), MAT_PANTS))
parts.append(add_part("m_lleg_r", (-0.10,0,0.37),(0.10,0.10,0.34), MAT_PANTS))
parts.append(add_part("m_shoe_r", (-0.10,0.04,0.06),(0.12,0.22,0.07), MAT_SHOE))

# join all parts into one mesh
bpy.ops.object.select_all(action='DESELECT')
for p in parts: p.select_set(True)
bpy.context.view_layer.objects.active = parts[0]
bpy.ops.object.join()
body = bpy.context.object
body.name = "MarcusBody"

# parent body to armature with automatic weights
body.select_set(True)
arm.select_set(True)
bpy.context.view_layer.objects.active = arm
bpy.ops.object.parent_set(type='ARMATURE_AUTO')

# ---------- animations ----------
scene.frame_start = 1; scene.frame_end = 24
if arm.animation_data is None:
    arm.animation_data_create()
anim_data = arm.animation_data

def set_rot(bone_name, frame, rot):
    # rot is a tuple of euler XYZ in radians
    pb = arm.pose.bones[bone_name]
    pb.rotation_mode = 'XYZ'
    pb.rotation_euler = rot
    pb.keyframe_insert(data_path="rotation_euler", frame=frame)

# --- IDLE clip: subtle breathing ---
action_idle = bpy.data.actions.new("idle")
anim_data.action = action_idle
for f in [1, 12, 24]:
    breathe = 0.03 if f == 12 else 0.0
    set_rot("chest", f, (breathe, 0, 0))
    set_rot("head", f, (0, 0, 0))
    set_rot("upper_arm.L", f, (0, 0, 0.04 - breathe))
    set_rot("upper_arm.R", f, (0, 0, -0.04 + breathe))

# --- WALK clip: leg + arm swing ---
action_walk = bpy.data.actions.new("walk")
anim_data.action = action_walk
for f in range(1, 25):
    phase = (f - 1) / 24.0 * 2 * math.pi
    swing = math.sin(phase) * 0.5
    set_rot("hip.L", f, (swing, 0, 0))
    set_rot("hip.R", f, (-swing, 0, 0))
    set_rot("knee.L", f, (max(0, -swing) * 0.6, 0, 0))
    set_rot("knee.R", f, (max(0, swing) * 0.6, 0, 0))
    set_rot("upper_arm.L", f, (-swing, 0, 0))
    set_rot("upper_arm.R", f, (swing, 0, 0))
    set_rot("forearm.L", f, (max(0, swing) * 0.4, 0, 0))
    set_rot("forearm.R", f, (max(0, -swing) * 0.4, 0, 0))
    set_rot("pelvis", f, (0, 0, math.sin(phase*2)*0.03))

# keep both actions in the NLA tracks so both export
anim_data.action = None
for act in [action_idle, action_walk]:
    track = anim_data.nla_tracks.new()
    track.name = act.name
    strip = track.strips.new(act.name, 1, act)
    strip.action_frame_end = 24

# ---------- COMBAT CLIPS (P05-M2) ----------
# Per master doc §17 combat tuning (centisecond resolution @ 24 fps → ~4 frames per 10 cs).
# Brawler discipline: punch_light, punch_heavy, kick, dodge, block, hitstun.
# Each clip is a single repetition; Player.gd loops/restarts based on CState.

def reset_pose(action):
    """Insert a t-pose keyframe at frame 1 so every clip starts from neutral."""
    anim_data.action = action
    for bn in ["pelvis","spine","chest","neck","head",
               "shoulder.L","upper_arm.L","forearm.L","hand.L",
               "shoulder.R","upper_arm.R","forearm.R","hand.R",
               "hip.L","knee.L","foot.L","toe.L",
               "hip.R","knee.R","foot.R","toe.R"]:
        set_rot(bn, 1, (0, 0, 0))

# --- PUNCH_LIGHT (Brawler jab): quick right-hand jab, 8cs startup + 4cs active + 14cs recovery ≈ 26cs ≈ 6 frames ---
a_punch_light = bpy.data.actions.new("punch_light")
reset_pose(a_punch_light)
# frame 1: neutral. frame 2 (8cs): windup — right elbow pulls back slightly. frame 3 (12cs): full extension. frame 6 (24cs): recovery to neutral.
set_rot("upper_arm.R", 2, (0, 0.4, -0.3))    # windup: elbow back
set_rot("forearm.R",   2, (1.2, 0, 0))       # elbow bent
set_rot("chest",       2, (0, 0, -0.08))     # torso pre-rotate
set_rot("upper_arm.R", 3, (0, 0.0, -1.4))    # extend forward (negative = forward)
set_rot("forearm.R",   3, (0.1, 0, 0))       # straight elbow
set_rot("chest",       3, (0, 0, -0.18))     # torso rotated with punch
set_rot("shoulder.R",  3, (-0.3, 0, 0))      # shoulder reach
set_rot("upper_arm.L", 3, (0, 0, 0.5))       # left arm tucks
set_rot("forearm.L",   3, (1.0, 0, 0))
set_rot("pelvis",      3, (0, 0.1, 0))       # hips rotate
for bn in ["upper_arm.R","forearm.R","chest","shoulder.R","upper_arm.L","forearm.L","pelvis"]:
    set_rot(bn, 6, (0, 0, 0))                # recover to neutral
set_rot("upper_arm.L", 6, (0, 0, 0.04))      # slight idle offset

# --- PUNCH_HEAVY (Brawler straight): left-hand cross, 12cs startup + 6cs active + 22cs recovery ≈ 40cs ≈ 10 frames ---
a_punch_heavy = bpy.data.actions.new("punch_heavy")
reset_pose(a_punch_heavy)
# frame 1 neutral. frame 3 (12cs): big windup. frame 5 (18cs): impact. frame 10 (40cs): recovered.
set_rot("chest",         3, (0, 0, 0.25))    # big torso windup
set_rot("pelvis",        3, (0, -0.2, 0))
set_rot("upper_arm.L",   3, (0, -0.5, 0.6))  # left elbow pulls way back
set_rot("forearm.L",     3, (1.4, 0, 0))
set_rot("upper_arm.R",   3, (0, 0, -0.3))    # right guard
set_rot("forearm.R",     3, (1.2, 0, 0))
set_rot("knee.R",        3, (0.4, 0, 0))     # rear knee bends for weight transfer
set_rot("hip.R",         3, (-0.2, 0, 0))
# impact frame
set_rot("chest",         5, (0, 0, -0.30))   # torso whips through
set_rot("pelvis",        5, (0, 0.3, 0))
set_rot("upper_arm.L",   5, (0, 0.0, -1.5))  # full extension
set_rot("forearm.L",     5, (0.05, 0, 0))
set_rot("shoulder.L",    5, (-0.4, 0, 0))
set_rot("knee.R",        5, (0.1, 0, 0))
set_rot("hip.R",         5, (0, 0, 0))
set_rot("upper_arm.R",   5, (0, 0, -0.5))    # right arm counterbalance
set_rot("forearm.R",     5, (0.8, 0, 0))
# recovery
for bn in ["chest","pelvis","upper_arm.L","forearm.L","shoulder.L","knee.R","hip.R","upper_arm.R","forearm.R"]:
    set_rot(bn, 10, (0, 0, 0))
set_rot("upper_arm.L", 10, (0, 0, 0.04))

# --- KICK (Brawler front kick): right-leg front kick, 16cs startup + 8cs active + 28cs recovery ≈ 52cs ≈ 13 frames ---
a_kick = bpy.data.actions.new("kick")
reset_pose(a_kick)
# frame 1 neutral. frame 4 (16cs): chamber. frame 6 (24cs): extend. frame 13 (52cs): recover.
set_rot("hip.R",        4, (1.2, 0, 0))      # knee up (chamber)
set_rot("knee.R",       4, (1.5, 0, 0))      # knee bent
set_rot("chest",        4, (-0.15, 0, 0))    # lean back slightly
set_rot("upper_arm.L",  4, (0, 0.5, 0.4))    # arms out for balance
set_rot("upper_arm.R",  4, (0, -0.5, -0.4))
# extend
set_rot("hip.R",        6, (0.3, 0, 0))      # hip extends forward
set_rot("knee.R",       6, (0.1, 0, 0))      # leg straight
set_rot("foot.R",       6, (-0.5, 0, 0))     # foot pulled up (toes toward shin)
set_rot("chest",        6, (-0.25, 0, 0))    # lean back more for counterbalance
set_rot("upper_arm.L",  6, (0, 0.8, 0.6))
set_rot("upper_arm.R",  6, (0, -0.8, -0.6))
# recover
for bn in ["hip.R","knee.R","foot.R","chest","upper_arm.L","upper_arm.R"]:
    set_rot(bn, 13, (0, 0, 0))
set_rot("upper_arm.L", 13, (0, 0, 0.04))

# --- DODGE (back-step dodge): quick lean + step back, 10cs startup + 6cs active + 16cs recovery ≈ 32cs ≈ 8 frames ---
a_dodge = bpy.data.actions.new("dodge")
reset_pose(a_dodge)
# frame 1 neutral. frame 3 (10cs): lean. frame 4 (16cs): peak. frame 8 (32cs): recover.
set_rot("pelvis",  3, (-0.3, 0, 0))          # pelvis tilts back
set_rot("chest",   3, (-0.2, 0, 0))
set_rot("hip.L",   3, (-0.4, 0, 0))          # knees bend
set_rot("hip.R",   3, (-0.4, 0, 0))
set_rot("knee.L",  3, (0.6, 0, 0))
set_rot("knee.R",  3, (0.6, 0, 0))
set_rot("upper_arm.L", 3, (0, 0, 0.6))       # arms come up to guard
set_rot("upper_arm.R", 3, (0, 0, -0.6))
set_rot("forearm.L",   3, (1.0, 0, 0))
set_rot("forearm.R",   3, (1.0, 0, 0))
# peak (same pose held)
for bn in ["pelvis","chest","hip.L","hip.R","knee.L","knee.R","upper_arm.L","upper_arm.R","forearm.L","forearm.R"]:
    pass  # frame 4 holds the same pose; we just don't insert a keyframe, Blender interpolates
# recover
for bn in ["pelvis","chest","hip.L","hip.R","knee.L","knee.R","upper_arm.L","upper_arm.R","forearm.L","forearm.R"]:
    set_rot(bn, 8, (0, 0, 0))
set_rot("upper_arm.L", 8, (0, 0, 0.04))

# --- BLOCK (guard up): bring both forearms up, 8cs startup + held + 12cs release ≈ 20cs+ ≈ 5+ frames ---
a_block = bpy.data.actions.new("block")
reset_pose(a_block)
# frame 1 neutral. frame 2 (8cs): guard up. held until frame 6 (24cs). frame 10 (40cs): recover.
set_rot("upper_arm.L", 2, (0, 0, 0.7))       # arms come up to guard
set_rot("upper_arm.R", 2, (0, 0, -0.7))
set_rot("forearm.L",   2, (1.6, 0, 0))       # forearms vertical
set_rot("forearm.R",   2, (1.6, 0, 0))
set_rot("shoulder.L",  2, (-0.2, 0, 0))      # shoulders raise
set_rot("shoulder.R",  2, (-0.2, 0, 0))
set_rot("chest",       2, (-0.05, 0, 0))     # slight crunch
# held: insert same pose at frame 6
for bn, rot in [("upper_arm.L",(0,0,0.7)),("upper_arm.R",(0,0,-0.7)),
                ("forearm.L",(1.6,0,0)),("forearm.R",(1.6,0,0)),
                ("shoulder.L",(-0.2,0,0)),("shoulder.R",(-0.2,0,0)),
                ("chest",(-0.05,0,0))]:
    set_rot(bn, 6, rot)
# recover
for bn in ["upper_arm.L","upper_arm.R","forearm.L","forearm.R","shoulder.L","shoulder.R","chest"]:
    set_rot(bn, 10, (0, 0, 0))
set_rot("upper_arm.L", 10, (0, 0, 0.04))

# --- HITSTUN (reaction to being hit): torso snaps back, arms fly out, 6cs impact + 30cs stagger ≈ 36cs ≈ 9 frames ---
a_hitstun = bpy.data.actions.new("hitstun")
reset_pose(a_hitstun)
# frame 1 neutral. frame 2 (6cs): impact snap. frame 9 (36cs): recover.
set_rot("chest",       2, (-0.5, 0, 0))      # torso snaps back
set_rot("pelvis",      2, (-0.2, 0, 0))
set_rot("head",        2, (-0.4, 0, 0))      # head whips back
set_rot("neck",        2, (-0.2, 0, 0))
set_rot("upper_arm.L", 2, (0, -0.3, 0.8))    # arms fly out
set_rot("upper_arm.R", 2, (0, 0.3, -0.8))
set_rot("forearm.L",   2, (0.4, 0, 0))
set_rot("forearm.R",   2, (0.4, 0, 0))
set_rot("hip.L",       2, (-0.3, 0, 0))      # knees buckle
set_rot("hip.R",       2, (-0.3, 0, 0))
set_rot("knee.L",      2, (0.5, 0, 0))
set_rot("knee.R",      2, (0.5, 0, 0))
# recover
for bn in ["chest","pelvis","head","neck","upper_arm.L","upper_arm.R","forearm.L","forearm.R","hip.L","hip.R","knee.L","knee.R"]:
    set_rot(bn, 9, (0, 0, 0))
set_rot("upper_arm.L", 9, (0, 0, 0.04))

# push all combat actions into NLA tracks so they export
anim_data.action = None
for act in [a_punch_light, a_punch_heavy, a_kick, a_dodge, a_block, a_hitstun]:
    track = anim_data.nla_tracks.new()
    track.name = act.name
    strip = track.strips.new(act.name, 1, act)
    # set end frame based on clip length
    ends = {"punch_light":6, "punch_heavy":10, "kick":13, "dodge":8, "block":10, "hitstun":9}
    strip.action_frame_end = ends[act.name]

# ---------- export GLB ----------
os.makedirs(os.path.dirname(OUT), exist_ok=True)
bpy.ops.object.select_all(action='DESELECT')
arm.select_set(True); body.select_set(True)
bpy.context.view_layer.objects.active = arm
bpy.ops.export_scene.gltf(filepath=OUT, export_format='GLB', use_selection=True,
                          export_apply=True, export_yup=True,
                          export_animations=True, export_animation_mode='ACTIONS')
print("EXPORT_OK", OUT)
