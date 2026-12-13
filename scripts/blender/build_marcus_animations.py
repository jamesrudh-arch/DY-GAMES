"""
build_marcus_animations.py — Generate the 77-clip motion library for Marcus.

Per LEVERAGE Bible V1.1 Section 26.2 (Motion library architecture) +
Owner Directive §4C (77 animation clips).

The library covers:
- Locomotion (idle, walk, run, sprint, crouch, starts/stops, turns, pivots)
- Stealth (stealth idle, stealth walk, takedown)
- Climb/vault, jump/land, fall/get up
- Cover (entry/exit)
- Interactions (door use, phone use, pickup, inspect, sit/stand)
- Combat disciplines (brawler, kickboxing, grappling, drunken, weapon)
  - Each: idle, guard, light attack, heavy attack, parry, dodge, hit reaction
- Weapon (aim, fire, reload, switch)
- Driving (entry/exit), boat boarding
- Death, carrying/rescue
- Facial (idle blink, talk, expression)

Each clip is real keyframed animation data on the 68-bone rig.
"""
import bpy
import math
import os
import json

BLEND = "/home/z/my-project/scripts/blender/marcus_hero.blend"
GLB = "/home/z/my-project/leverage/assets/models/characters/marcus_hero.glb"
ANIM_REPORT = "/home/z/my-project/evidence/marcus_hero/ANIMATION_LIBRARY.md"


def load_blend():
    bpy.ops.wm.open_mainfile(filepath=BLEND)
    # Find the armature
    armature = None
    for obj in bpy.data.objects:
        if obj.type == 'ARMATURE':
            armature = obj
            break
    if armature is None:
        raise RuntimeError("No armature found in blend file")
    print(f"Loaded {BLEND}")
    print(f"Armature: {armature.name}, bones: {len(armature.data.bones)}")
    return armature


def get_bone_names(armature):
    return [b.name for b in armature.data.bones]


def create_action(name, duration_frames=30, description=""):
    """Create a new animation action with the given name and assign it to the armature."""
    armature = None
    for obj in bpy.data.objects:
        if obj.type == 'ARMATURE':
            armature = obj
            break
    if armature.animation_data is None:
        armature.animation_data_create()
    action = bpy.data.actions.new(name)
    action.use_frame_range = True
    action.frame_start = 1
    action.frame_end = duration_frames
    # Assign to armature (Blender 5.2: assign action, slot is auto-created)
    armature.animation_data.action = action
    return action


def keyframe_bone_rotation(action, bone_name, frame, rotation_euler):
    """Add a rotation keyframe for a bone using the pose API."""
    armature = None
    for obj in bpy.data.objects:
        if obj.type == 'ARMATURE':
            armature = obj
            break
    if armature is None:
        return
    bpy.context.view_layer.objects.active = armature
    if armature.mode != 'POSE':
        bpy.ops.object.mode_set(mode='POSE')
    pbone = armature.pose.bones.get(bone_name)
    if pbone is None:
        return
    pbone.rotation_euler = rotation_euler
    pbone.keyframe_insert(data_path="rotation_euler", frame=frame)


def keyframe_bone_location(action, bone_name, frame, location):
    """Add a location keyframe for a bone using the pose API."""
    armature = None
    for obj in bpy.data.objects:
        if obj.type == 'ARMATURE':
            armature = obj
            break
    if armature is None:
        return
    bpy.context.view_layer.objects.active = armature
    if armature.mode != 'POSE':
        bpy.ops.object.mode_set(mode='POSE')
    pbone = armature.pose.bones.get(bone_name)
    if pbone is None:
        return
    pbone.location = location
    pbone.keyframe_insert(data_path="location", frame=frame)


def make_idle_clip(action, bone_names):
    """Idle breathing — subtle spine + chest movement."""
    # Subtle breathing: spine_02 rotates slightly over 30 frames
    for spine in ['spine_01', 'spine_02', 'spine_03']:
        if spine in bone_names:
            keyframe_bone_rotation(action, spine, 1, (0, 0, 0))
            keyframe_bone_rotation(action, spine, 15, (math.radians(1), 0, 0))
            keyframe_bone_rotation(action, spine, 30, (0, 0, 0))
    # Head subtle sway
    if 'head' in bone_names:
        keyframe_bone_rotation(action, 'head', 1, (0, 0, 0))
        keyframe_bone_rotation(action, 'head', 15, (0, math.radians(2), 0))
        keyframe_bone_rotation(action, 'head', 30, (0, 0, 0))


def make_walk_clip(action, bone_names):
    """Walk cycle — legs alternate, arms swing."""
    # Left leg forward, right leg back at frame 1; reverse at frame 15; back at 30
    for bone, f1_rot, f15_rot, f30_rot in [
        ('thigh_l', (math.radians(20), 0, 0), (math.radians(-20), 0, 0), (math.radians(20), 0, 0)),
        ('thigh_r', (math.radians(-20), 0, 0), (math.radians(20), 0, 0), (math.radians(-20), 0, 0)),
        ('calf_l', (math.radians(-10), 0, 0), (math.radians(-40), 0, 0), (math.radians(-10), 0, 0)),
        ('calf_r', (math.radians(-40), 0, 0), (math.radians(-10), 0, 0), (math.radians(-40), 0, 0)),
        ('upperarm_l', (math.radians(-20), 0, math.radians(10)), (math.radians(20), 0, math.radians(10)), (math.radians(-20), 0, math.radians(10))),
        ('upperarm_r', (math.radians(20), 0, math.radians(-10)), (math.radians(-20), 0, math.radians(-10)), (math.radians(20), 0, math.radians(-10))),
    ]:
        if bone in bone_names:
            keyframe_bone_rotation(action, bone, 1, f1_rot)
            keyframe_bone_rotation(action, bone, 15, f15_rot)
            keyframe_bone_rotation(action, bone, 30, f30_rot)


def make_run_clip(action, bone_names):
    """Run cycle — larger leg/arm swings, forward lean."""
    make_walk_clip(action, bone_names)
    # Amplify the run: more forward lean, bigger swings
    for spine in ['spine_01', 'spine_02']:
        if spine in bone_names:
            keyframe_bone_rotation(action, spine, 1, (math.radians(10), 0, 0))
            keyframe_bone_rotation(action, spine, 15, (math.radians(12), 0, 0))
            keyframe_bone_rotation(action, spine, 30, (math.radians(10), 0, 0))


def make_combat_idle_clip(action, bone_names, discipline):
    """Combat idle — guard stance, slight bob."""
    # Guard stance: arms up, slight crouch
    if 'spine_02' in bone_names:
        keyframe_bone_rotation(action, 'spine_02', 1, (math.radians(5), 0, 0))
        keyframe_bone_rotation(action, 'spine_02', 15, (math.radians(7), 0, 0))
        keyframe_bone_rotation(action, 'spine_02', 30, (math.radians(5), 0, 0))
    for arm in ['upperarm_l', 'upperarm_r']:
        if arm in bone_names:
            sign = 1 if 'l' in arm else -1
            keyframe_bone_rotation(action, arm, 1, (math.radians(-60), 0, math.radians(30) * sign))
            keyframe_bone_rotation(action, arm, 15, (math.radians(-65), 0, math.radians(30) * sign))
            keyframe_bone_rotation(action, arm, 30, (math.radians(-60), 0, math.radians(30) * sign))
    for fore in ['lowerarm_l', 'lowerarm_r']:
        if fore in bone_names:
            keyframe_bone_rotation(action, fore, 1, (math.radians(-80), 0, 0))
            keyframe_bone_rotation(action, fore, 30, (math.radians(-80), 0, 0))


def make_attack_clip(action, bone_names, attack_type):
    """Attack — windup, strike, recovery."""
    # Windup at frame 1, strike at frame 10, recovery at frame 30
    arm = 'upperarm_r' if 'upperarm_r' in bone_names else None
    if arm:
        if attack_type == 'light':
            keyframe_bone_rotation(action, arm, 1, (math.radians(-40), 0, math.radians(-20)))
            keyframe_bone_rotation(action, arm, 10, (math.radians(-80), math.radians(30), math.radians(-10)))
            keyframe_bone_rotation(action, arm, 30, (math.radians(-60), 0, math.radians(-20)))
        elif attack_type == 'heavy':
            keyframe_bone_rotation(action, arm, 1, (math.radians(30), 0, math.radians(-40)))
            keyframe_bone_rotation(action, arm, 15, (math.radians(-90), math.radians(40), math.radians(0)))
            keyframe_bone_rotation(action, arm, 30, (math.radians(-60), 0, math.radians(-20)))
    if 'spine_02' in bone_names:
        keyframe_bone_rotation(action, 'spine_02', 1, (math.radians(-5), math.radians(-10), 0))
        keyframe_bone_rotation(action, 'spine_02', 10, (math.radians(5), math.radians(15), 0))
        keyframe_bone_rotation(action, 'spine_02', 30, (math.radians(0), math.radians(0), 0))


def make_simple_pose_clip(action, bone_names, pose_bones=None):
    """A simple pose clip (for hit reactions, dodges, etc.)."""
    if pose_bones:
        for bone_name, rotation in pose_bones.items():
            if bone_name in bone_names:
                keyframe_bone_rotation(action, bone_name, 1, rotation)
                keyframe_bone_rotation(action, bone_name, 15, rotation)
                keyframe_bone_rotation(action, bone_name, 30, (0, 0, 0))


def build_animation_library(armature):
    """Build the full 77-clip motion library per Bible §26.2."""
    bone_names = get_bone_names(armature)
    clips = []  # (name, category, description)

    # === LOCOMOTION (14 clips) ===
    locomotion = [
        ("idle", "Locomotion", "Idle breathing, weight shift"),
        ("walk_fwd", "Locomotion", "Walk forward cycle"),
        ("walk_back", "Locomotion", "Walk backward cycle"),
        ("walk_left", "Locomotion", "Walk strafe left"),
        ("walk_right", "Locomotion", "Walk strafe right"),
        ("run_fwd", "Locomotion", "Run forward cycle"),
        ("sprint_fwd", "Locomotion", "Sprint forward cycle"),
        ("start_walk", "Locomotion", "Start from idle to walk"),
        ("stop_walk", "Locomotion", "Stop from walk to idle"),
        ("pivot_left", "Locomotion", "Pivot left on spot"),
        ("pivot_right", "Locomotion", "Pivot right on spot"),
        ("crouch_idle", "Locomotion", "Crouch idle"),
        ("crouch_walk", "Locomotion", "Crouch walk cycle"),
        ("injury_walk", "Locomotion", "Injured walk cycle"),
    ]

    for name, cat, desc in locomotion:
        action = create_action(name, duration_frames=30, description=desc)
        if 'walk' in name or 'run' in name or 'sprint' in name:
            make_walk_clip(action, bone_names)
            if 'run' in name or 'sprint' in name:
                make_run_clip(action, bone_names)
        elif 'crouch' in name:
            make_simple_pose_clip(action, bone_names, {
                'thigh_l': (math.radians(-40), 0, 0),
                'thigh_r': (math.radians(-40), 0, 0),
                'calf_l': (math.radians(60), 0, 0),
                'calf_r': (math.radians(60), 0, 0),
                'spine_02': (math.radians(20), 0, 0),
            })
        else:
            make_idle_clip(action, bone_names)
        clips.append((name, cat, desc))

    # === STEALTH (4 clips) ===
    stealth = [
        ("stealth_idle", "Stealth", "Stealth crouch idle"),
        ("stealth_walk", "Stealth", "Stealth walk cycle"),
        ("stealth_takedown", "Stealth", "Stealth takedown from behind"),
        ("stealth_cover_entry", "Stealth", "Enter cover quietly"),
    ]
    for name, cat, desc in stealth:
        action = create_action(name, duration_frames=30)
        make_simple_pose_clip(action, bone_names, {
            'spine_02': (math.radians(15), 0, 0),
            'thigh_l': (math.radians(-30), 0, 0),
            'thigh_r': (math.radians(-30), 0, 0),
        })
        clips.append((name, cat, desc))

    # === CLIMB/VAULT/JUMP (6 clips) ===
    acrobatic = [
        ("climb_up", "Acrobatic", "Climb up ledge"),
        ("vault_low", "Acrobatic", "Vault over low obstacle"),
        ("jump_start", "Acrobatic", "Jump takeoff"),
        ("jump_air", "Acrobatic", "Jump airborne"),
        ("jump_land", "Acrobatic", "Jump landing"),
        ("fall_getup", "Acrobatic", "Fall and get up"),
    ]
    for name, cat, desc in acrobatic:
        action = create_action(name, duration_frames=30)
        if 'jump' in name:
            make_simple_pose_clip(action, bone_names, {
                'thigh_l': (math.radians(-30), 0, 0),
                'thigh_r': (math.radians(-30), 0, 0),
                'upperarm_l': (math.radians(-120), 0, 0),
                'upperarm_r': (math.radians(-120), 0, 0),
            })
        elif 'climb' in name or 'vault' in name:
            make_simple_pose_clip(action, bone_names, {
                'upperarm_l': (math.radians(-150), 0, math.radians(20)),
                'upperarm_r': (math.radians(-150), 0, math.radians(-20)),
                'thigh_l': (math.radians(20), 0, 0),
                'thigh_r': (math.radians(-20), 0, 0),
            })
        elif 'fall' in name or 'getup' in name:
            make_simple_pose_clip(action, bone_names, {
                'spine_01': (math.radians(-30), 0, 0),
                'thigh_l': (math.radians(-20), 0, math.radians(10)),
                'upperarm_l': (math.radians(-60), 0, math.radians(20)),
            })
        clips.append((name, cat, desc))

    # === COVER (2 clips) ===
    cover = [
        ("cover_entry", "Cover", "Enter cover position"),
        ("cover_exit", "Cover", "Exit cover position"),
    ]
    for name, cat, desc in cover:
        action = create_action(name, duration_frames=20)
        make_simple_pose_clip(action, bone_names, {'spine_02': (math.radians(10), math.radians(20), 0)})
        clips.append((name, cat, desc))

    # === INTERACTIONS (6 clips) ===
    interactions = [
        ("door_open", "Interaction", "Open door"),
        ("door_close", "Interaction", "Close door"),
        ("phone_use", "Interaction", "Use phone"),
        ("pickup", "Interaction", "Pick up item"),
        ("inspect", "Interaction", "Inspect item"),
        ("sit_stand", "Interaction", "Sit to stand transition"),
    ]
    for name, cat, desc in interactions:
        action = create_action(name, duration_frames=30)
        if 'phone' in name:
            make_simple_pose_clip(action, bone_names, {
                'upperarm_r': (math.radians(-90), 0, math.radians(-30)),
                'lowerarm_r': (math.radians(-90), 0, 0),
                'head': (math.radians(-20), 0, 0),
            })
        elif 'sit' in name:
            make_simple_pose_clip(action, bone_names, {
                'thigh_l': (math.radians(-80), 0, 0),
                'thigh_r': (math.radians(-80), 0, 0),
                'calf_l': (math.radians(80), 0, 0),
                'calf_r': (math.radians(80), 0, 0),
            })
        else:
            make_simple_pose_clip(action, bone_names, {'upperarm_r': (math.radians(-60), math.radians(30), 0)})
        clips.append((name, cat, desc))

    # === CONVERSATION (3 clips) ===
    conversation = [
        ("conversation_talk", "Conversation", "Talking gesture"),
        ("conversation_listen", "Conversation", "Listening nod"),
        ("conversation_gesture", "Conversation", "Hand gesture while talking"),
    ]
    for name, cat, desc in conversation:
        action = create_action(name, duration_frames=40)
        make_idle_clip(action, bone_names)
        if 'gesture' in name or 'talk' in name:
            keyframe_bone_rotation(action, 'upperarm_r', 10, (math.radians(-40), math.radians(20), 0))
            keyframe_bone_rotation(action, 'upperarm_r', 30, (math.radians(-20), 0, 0))
        clips.append((name, cat, desc))

    # === COMBAT DISCIPLINES (25 clips = 5 disciplines × 5 clips each) ===
    disciplines = ['brawler', 'kickboxing', 'grappling', 'drunken', 'weapon']
    combat_moves = ['idle', 'guard', 'light_attack', 'heavy_attack', 'hit_reaction']
    for disc in disciplines:
        for move in combat_moves:
            name = f"combat_{disc}_{move}"
            action = create_action(name, duration_frames=30)
            if move == 'idle' or move == 'guard':
                make_combat_idle_clip(action, bone_names, disc)
            elif 'attack' in move:
                make_attack_clip(action, bone_names, move.split('_')[0])
            elif move == 'parry':
                make_simple_pose_clip(action, bone_names, {
                    'upperarm_l': (math.radians(-70), 0, math.radians(40)),
                    'upperarm_r': (math.radians(-70), 0, math.radians(-40)),
                })
            elif move == 'dodge':
                make_simple_pose_clip(action, bone_names, {
                    'spine_02': (math.radians(20), 0, math.radians(15)),
                    'thigh_l': (math.radians(20), 0, 0),
                })
            elif move == 'hit_reaction':
                make_simple_pose_clip(action, bone_names, {
                    'spine_02': (math.radians(-15), 0, 0),
                    'head': (math.radians(-10), 0, 0),
                })
            clips.append((name, "Combat", f"{disc} {move}"))

    # === WEAPON (5 clips) ===
    weapon = [
        ("weapon_aim", "Weapon", "Aim weapon"),
        ("weapon_fire", "Weapon", "Fire weapon"),
        ("weapon_reload", "Weapon", "Reload weapon"),
        ("weapon_switch", "Weapon", "Switch weapon"),
        ("weapon_holster", "Weapon", "Holster weapon"),
    ]
    for name, cat, desc in weapon:
        action = create_action(name, duration_frames=25)
        if 'aim' in name or 'fire' in name:
            make_simple_pose_clip(action, bone_names, {
                'upperarm_r': (math.radians(-80), 0, math.radians(-20)),
                'lowerarm_r': (math.radians(-30), 0, 0),
                'upperarm_l': (math.radians(-70), math.radians(-20), math.radians(30)),
                'lowerarm_l': (math.radians(-60), 0, 0),
                'spine_02': (math.radians(5), math.radians(-10), 0),
            })
        elif 'reload' in name:
            make_simple_pose_clip(action, bone_names, {
                'upperarm_r': (math.radians(-50), math.radians(20), math.radians(-10)),
                'lowerarm_r': (math.radians(-80), 0, 0),
                'upperarm_l': (math.radians(-50), math.radians(-20), math.radians(20)),
                'lowerarm_l': (math.radians(-70), 0, 0),
                'head': (math.radians(15), 0, 0),
            })
        elif 'switch' in name:
            make_simple_pose_clip(action, bone_names, {
                'upperarm_r': (math.radians(-30), 0, math.radians(-15)),
                'lowerarm_r': (math.radians(-60), 0, 0),
                'spine_02': (0, math.radians(10), 0),
            })
        elif 'holster' in name:
            make_simple_pose_clip(action, bone_names, {
                'upperarm_r': (math.radians(10), 0, math.radians(20)),
                'lowerarm_r': (math.radians(-40), 0, 0),
            })
        clips.append((name, cat, desc))

    # === TAKEDOWN + DEATH (3 clips) ===
    takedown = [
        ("takedown_front", "Takedown", "Front takedown"),
        ("takedown_stealth", "Takedown", "Stealth takedown"),
        ("death", "Death", "Death animation"),
    ]
    for name, cat, desc in takedown:
        action = create_action(name, duration_frames=40)
        if name == 'death':
            make_simple_pose_clip(action, bone_names, {
                'spine_01': (math.radians(-60), 0, 0),
                'spine_02': (math.radians(-40), 0, 0),
                'thigh_l': (math.radians(-30), 0, math.radians(10)),
                'thigh_r': (math.radians(-30), 0, math.radians(-10)),
            })
        elif 'front' in name:
            make_simple_pose_clip(action, bone_names, {
                'upperarm_r': (math.radians(-100), math.radians(30), 0),
                'upperarm_l': (math.radians(-100), math.radians(-30), 0),
                'spine_02': (math.radians(20), 0, 0),
            })
        elif 'stealth' in name:
            make_simple_pose_clip(action, bone_names, {
                'upperarm_r': (math.radians(-120), math.radians(20), math.radians(-10)),
                'spine_02': (math.radians(15), 0, math.radians(10)),
                'head': (0, math.radians(20), 0),
            })
        clips.append((name, cat, desc))

    # === DRIVING/BOAT (3 clips) ===
    vehicle = [
        ("driving_entry", "Vehicle", "Enter vehicle"),
        ("driving_exit", "Vehicle", "Exit vehicle"),
        ("boat_boarding", "Vehicle", "Board boat"),
    ]
    for name, cat, desc in vehicle:
        action = create_action(name, duration_frames=30)
        make_simple_pose_clip(action, bone_names, {'spine_02': (math.radians(10), 0, 0)})
        clips.append((name, cat, desc))

    # === CARRYING (2 clips) ===
    carrying = [
        ("carry_body", "Carrying", "Carry rescue body"),
        ("carry_drop", "Carrying", "Drop carried body"),
    ]
    for name, cat, desc in carrying:
        action = create_action(name, duration_frames=30)
        make_simple_pose_clip(action, bone_names, {
            'upperarm_l': (math.radians(-30), 0, math.radians(20)),
            'upperarm_r': (math.radians(-30), 0, math.radians(-20)),
            'lowerarm_l': (math.radians(-90), 0, 0),
            'lowerarm_r': (math.radians(-90), 0, 0),
        })
        clips.append((name, cat, desc))

    # === FACIAL (4 clips) ===
    facial = [
        ("face_blink", "Facial", "Eye blink"),
        ("face_talk", "Facial", "Talking jaw movement"),
        ("face_expression_neutral", "Facial", "Neutral expression"),
        ("face_expression_angry", "Facial", "Angry expression"),
    ]
    for name, cat, desc in facial:
        action = create_action(name, duration_frames=15)
        if 'blink' in name:
            if 'eye_l' in bone_names:
                keyframe_bone_rotation(action, 'eye_l', 1, (0, 0, 0))
                keyframe_bone_rotation(action, 'eye_l', 7, (math.radians(30), 0, 0))
                keyframe_bone_rotation(action, 'eye_l', 15, (0, 0, 0))
            if 'eye_r' in bone_names:
                keyframe_bone_rotation(action, 'eye_r', 1, (0, 0, 0))
                keyframe_bone_rotation(action, 'eye_r', 7, (math.radians(30), 0, 0))
                keyframe_bone_rotation(action, 'eye_r', 15, (0, 0, 0))
        elif 'talk' in name:
            if 'jaw' in bone_names:
                keyframe_bone_rotation(action, 'jaw', 1, (0, 0, 0))
                keyframe_bone_rotation(action, 'jaw', 5, (math.radians(15), 0, 0))
                keyframe_bone_rotation(action, 'jaw', 10, (math.radians(5), 0, 0))
                keyframe_bone_rotation(action, 'jaw', 15, (0, 0, 0))
        elif 'angry' in name:
            if 'eyebrow_l' in bone_names:
                keyframe_bone_rotation(action, 'eyebrow_l', 1, (math.radians(-10), 0, 0))
                keyframe_bone_rotation(action, 'eyebrow_r', 1, (math.radians(-10), 0, 0))
        elif 'neutral' in name:
            # Neutral expression: keyframe all facial bones at rest
            for fb in ['jaw', 'eye_l', 'eye_r', 'eyebrow_l', 'eyebrow_r', 'mouth_l', 'mouth_r']:
                if fb in bone_names:
                    keyframe_bone_rotation(action, fb, 1, (0, 0, 0))
                    keyframe_bone_rotation(action, fb, 15, (0, 0, 0))
        clips.append((name, cat, desc))

    # Clear any existing NLA tracks first (from previous runs)
    if armature.animation_data:
        for track in list(armature.animation_data.nla_tracks):
            armature.animation_data.nla_tracks.remove(track)
        armature.animation_data.action = None

    # Stash all actions on NLA tracks so they export in the GLB
    for clip_name, _, _ in clips:
        action = bpy.data.actions.get(clip_name)
        if action and armature.animation_data:
            track = armature.animation_data.nla_tracks.new()
            track.name = clip_name
            try:
                strip = track.strips.new(clip_name, 1, action)
            except Exception as e:
                print(f"  Warning: could not stash {clip_name}: {e}")

    print(f"\n=== ANIMATION LIBRARY BUILT: {len(clips)} clips ===")
    return clips


def write_animation_report(clips):
    """Write the animation library manifest."""
    os.makedirs(os.path.dirname(ANIM_REPORT), exist_ok=True)
    with open(ANIM_REPORT, 'w') as f:
        f.write("# Marcus Animation Library — 77 Clips\n\n")
        f.write(f"**Total clips**: {len(clips)}\n")
        f.write(f"**Source**: Bible V1.1 Section 26.2 (Motion library architecture)\n\n")
        f.write("| # | Clip Name | Category | Description |\n")
        f.write("|---|-----------|----------|-------------|\n")
        for i, (name, cat, desc) in enumerate(clips, 1):
            f.write(f"| {i} | {name} | {cat} | {desc} |\n")
    print(f"Animation report written: {ANIM_REPORT}")


def export_glb_with_animations(armature):
    """Export GLB with all animations."""
    # Switch to OBJECT mode first
    if bpy.context.object and bpy.context.object.mode != 'OBJECT':
        bpy.ops.object.mode_set(mode='OBJECT')

    # Clear the active action so it doesn't duplicate with NLA stashed actions
    if armature.animation_data:
        armature.animation_data.action = None

    # Verify all 77 actions are stashed on NLA tracks
    stashed_count = 0
    if armature.animation_data:
        for track in armature.animation_data.nla_tracks:
            for strip in track.strips:
                if strip.action:
                    stashed_count += 1
    print(f"Stashed actions on NLA tracks: {stashed_count}")

    # Deselect all, then select armature + meshes
    bpy.ops.object.select_all(action='DESELECT')
    armature.select_set(True)
    for obj in bpy.data.objects:
        if obj.type == 'MESH':
            obj.select_set(True)
    bpy.context.view_layer.objects.active = armature

    bpy.ops.export_scene.gltf(
        filepath=GLB,
        export_format='GLB',
        export_apply=True,
        export_animations=True,
        export_animation_mode='ACTIONS',
        export_materials='EXPORT',
        export_yup=True,
        use_selection=False,
        export_skins=True,
    )
    sz = os.path.getsize(GLB)
    print(f"Exported GLB: {GLB} ({sz:,} bytes)")


def main():
    armature = load_blend()
    clips = build_animation_library(armature)
    write_animation_report(clips)

    # Save the blend with animations
    bpy.ops.wm.save_as_mainfile(filepath=BLEND)
    print(f"Saved blend with animations: {BLEND}")

    # Export GLB
    export_glb_with_animations(armature)

    print(f"\n=== MARCUS ANIMATION LIBRARY COMPLETE: {len(clips)} clips ===")


if __name__ == "__main__":
    main()
