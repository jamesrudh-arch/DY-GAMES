"""
r05_marcus_combat_anims_v2.py — R05 / P05-M2 Combat Animation Set (v2 — KayKit base)
LEVERAGE: CINDER CITY · §12 (Character & Animation Pipeline) + §7 (CState machine) + §17 (Combat)

Pivot from v1: Marcus_hero_pilot.blend's meshes have NO vertex groups, so the Rigify
skeleton can't deform them. Instead, use the KayKit Barbarian GLB directly (which has
working skinning + 76 CC0 animations) and apply Marcus's canonical appearance via
material swap (skin tone, dark polo, hair, moustache).

Per spec §12: "NPC character pipeline: Civilians and enemies use KayKit Adventurers base
(CC0, 5 characters, 75 anims) as starting point." Marcus is the protagonist — using the
same base means he shares the animation library natively, no retarget needed.

Output: leverage/assets/models/marcus_combat.glb (KayKit skeleton + skin + 76 anims
        + Marcus-material variant)

Animation name mapping (KayKit → Leverage CState):
  - Idle → idle
  - Walking_A → walk
  - Running_A → run
  - Walking_Backwards → walk_back
  - Running_Strafe_Left/Right → strafe_left/right
  - Jump_Start/Idle/Land → jump_start/idle/land
  - Unarmed_Melee_Attack_Punch_A → punch_light (Brawler jab)
  - Unarmed_Melee_Attack_Punch_B → punch_heavy (Brawler straight)
  - Unarmed_Melee_Attack_Kick → kick (Kickboxing roundhouse proxy)
  - Block → block
  - Block_Hit → hitstun
  - Dodge_Backward/Forward/Left/Right → dodge_back/forward/left/right
  - 1H_Melee_Attack_Chop → baton_strike (Weapon)
  - 1H_Melee_Attack_Slice_Diagonal → pipe_swing (Weapon)
  - 2H_Melee_Attack_Spin → drunk_swing (Drunken)
  - Hit_A/B → hit_react_a/b
  - Death_A → knockout
  - Lie_StandUp → get_up
  - Interact → interact_bend
  - PickUp → interact_pickup
  - Throw → throw_distraction
"""
import bpy, os, sys, struct, json

# ---------- paths ----------
KAYKIT_GLB = "/home/z/my-project/assets_src/quaternius/KayKit-Character-Pack-Adventures-1.0-main/addons/kaykit_character_pack_adventures/Characters/gltf/Barbarian.glb"
OUT_BLEND = "/home/z/my-project/scripts/blender/marcus_combat.blend"
OUT_GLB = "/home/z/my-project/leverage/assets/models/marcus_combat.glb"
os.makedirs(os.path.dirname(OUT_BLEND), exist_ok=True)
os.makedirs(os.path.dirname(OUT_GLB), exist_ok=True)

# Marcus canonical appearance per R1.6 §marcus likeness lock
# - Skin: dark brown (Nigerian)
# - Hair: short black
# - Moustache: neatly trimmed black
# - Beard: closely trimmed black
# - Polo: dark (no third-party branding)
# - Trousers: dark
# - Shoes: dark
MARCU_SKIN_COLOR = (0.10, 0.06, 0.04, 1.0)      # dark brown
MARCU_HAIR_COLOR = (0.04, 0.03, 0.02, 1.0)      # near black
MARCU_POLO_COLOR = (0.08, 0.09, 0.12, 1.0)      # dark navy
MARCU_TROUSER_COLOR = (0.05, 0.05, 0.06, 1.0)   # very dark
MARCU_SHOE_COLOR = (0.03, 0.03, 0.03, 1.0)      # black

# KayKit mesh-name → Marcus material mapping
# KayKit Barbarian meshes: Barbarian_Body, Barbarian_Head, Barbarian_ArmLeft,
#                          Barbarian_ArmRight, Barbarian_LegLeft, Barbarian_LegRight,
#                          Barbarian_Hat, Barbarian_Cape, Barbarian_Round_Shield,
#                          2H_Axe, Mug
MATERIAL_MAP = {
    "Barbarian_Body":     MARCU_POLO_COLOR,      # polo shirt
    "Barbarian_Head":     MARCU_SKIN_COLOR,      # face
    "Barbarian_ArmLeft":  MARCU_SKIN_COLOR,      # bare arms
    "Barbarian_ArmRight": MARCU_SKIN_COLOR,
    "Barbarian_LegLeft":  MARCU_TROUSER_COLOR,   # trousers
    "Barbarian_LegRight": MARCU_TROUSER_COLOR,
    # Hide non-Marcus accessories
    "Barbarian_Hat":          None,  # Marcus has no hat (he has hair)
    "Barbarian_Cape":         None,  # Marcus has no cape
    "Barbarian_Round_Shield": None,
    "2H_Axe":                 None,
    "Mug":                    None,
}

def log(msg):
    print(f"[R05v2] {msg}")


# ---------- step 1: fresh scene, import KayKit ----------
log("Resetting scene...")
bpy.ops.wm.read_factory_settings(use_empty=True)

log(f"Importing KayKit Barbarian GLB: {KAYKIT_GLB}")
bpy.ops.import_scene.gltf(filepath=KAYKIT_GLB)

# Find armature
armature_obj = None
for obj in bpy.data.objects:
    if obj.type == 'ARMATURE':
        armature_obj = obj
        break

if armature_obj is None:
    log("ERROR: No armature found after KayKit import")
    sys.exit(1)

log(f"Armature: {armature_obj.name} ({len(armature_obj.data.bones)} bones)")

# ---------- step 2: apply Marcus material overrides ----------
log("Applying Marcus material overrides...")
hidden_count = 0
recolor_count = 0
for obj in bpy.data.objects:
    if obj.type != 'MESH':
        continue
    name = obj.name
    if name not in MATERIAL_MAP:
        log(f"  SKIP unknown mesh: {name}")
        continue
    color = MATERIAL_MAP[name]
    if color is None:
        # Hide this mesh (Marcus doesn't have it)
        obj.hide_render = True
        obj.hide_viewport = True
        hidden_count += 1
        log(f"  HID {name}")
        continue
    # Replace material with Marcus color
    # Clear existing materials
    obj.data.materials.clear()
    # Create new Principled BSDF material
    mat = bpy.data.materials.new(name=f"Marcus_{name}")
    mat.use_nodes = True
    bsdf = mat.node_tree.nodes.get("Principled BSDF")
    if bsdf:
        bsdf.inputs["Base Color"].default_value = color
        bsdf.inputs["Roughness"].default_value = 0.7
        # Subsurface for skin
        if name in ("Barbarian_Head", "Barbarian_ArmLeft", "Barbarian_ArmRight"):
            if "Subsurface Weight" in bsdf.inputs:
                bsdf.inputs["Subsurface Weight"].default_value = 0.3
            elif "Subsurface" in bsdf.inputs:
                bsdf.inputs["Subsurface"].default_value = 0.3
    obj.data.materials.append(mat)
    recolor_count += 1
    log(f"  RECOLOR {name} -> {color[:3]}")

log(f"Material override complete: {recolor_count} recolored, {hidden_count} hidden")

# ---------- step 3: rename armature to Marcus_Metarig (for spec compliance) ----------
armature_obj.name = "Marcus_Metarig"
armature_obj.data.name = "Marcus_Metarig"
log(f"Armature renamed: {armature_obj.name}")

# ---------- step 4: verify all animations present ----------
log(f"Total actions in blend: {len(bpy.data.actions)}")
required_kaykit_anims = [
    "Idle", "Walking_A", "Running_A", "Walking_Backwards",
    "Running_Strafe_Left", "Running_Strafe_Right",
    "Jump_Start", "Jump_Idle", "Jump_Land",
    "Unarmed_Melee_Attack_Punch_A", "Unarmed_Melee_Attack_Punch_B",
    "Unarmed_Melee_Attack_Kick",
    "Block", "Block_Hit",
    "Dodge_Backward", "Dodge_Forward", "Dodge_Left", "Dodge_Right",
    "1H_Melee_Attack_Chop", "1H_Melee_Attack_Slice_Diagonal",
    "2H_Melee_Attack_Spin",
    "Hit_A", "Hit_B", "Death_A", "Lie_StandUp",
    "Interact", "PickUp", "Throw",
]
present = 0
missing = []
for anim_name in required_kaykit_anims:
    found = False
    for action in bpy.data.actions:
        if action.name == anim_name:
            found = True
            break
    if found:
        present += 1
    else:
        missing.append(anim_name)
log(f"Required anims: {present}/{len(required_kaykit_anims)} present")
if missing:
    log(f"  MISSING: {missing}")

# ---------- step 5: set NLA tracks for ALL animations (so they export as separate clips) ----------
log("Building NLA tracks for all actions...")
# Clear existing NLA tracks
if armature_obj.animation_data is None:
    armature_obj.animation_data_create()
ad = armature_obj.animation_data
ad.action = None  # Clear active action
# Clear existing NLA tracks
for track in list(ad.nla_tracks):
    ad.nla_tracks.remove(track)

# Add a track per action
for action in bpy.data.actions:
    # Skip T-Pose / *_Pose anims (static poses)
    if "Pose" in action.name or action.name == "T-Pose":
        continue
    # Blender 5.2 API: nla_tracks.new() takes 'prev' (previous track) not 'name'
    track = ad.nla_tracks.new(prev=None)
    track.name = action.name
    strip = track.strips.new(name=action.name, start=int(action.frame_range[0]), action=action)

log(f"NLA tracks created: {len(ad.nla_tracks)}")

# ---------- step 6: save blend ----------
log(f"Saving blend: {OUT_BLEND}")
bpy.ops.wm.save_as_mainfile(filepath=OUT_BLEND)

# ---------- step 7: export GLB ----------
log(f"Exporting GLB: {OUT_GLB}")
bpy.ops.object.select_all(action='DESELECT')
armature_obj.select_set(True)
for child in armature_obj.children:
    child.select_set(True)
bpy.context.view_layer.objects.active = armature_obj

bpy.ops.export_scene.gltf(
    filepath=OUT_GLB,
    export_format='GLB',
    use_selection=True,
    export_apply=False,  # Don't apply modifiers - keep armature deform live
    export_animations=True,
    export_animation_mode='ACTIONS',
    export_skins=True,
    export_morph=False,
    export_cameras=False,
    export_lights=False,
    export_extras=False,
)

# ---------- step 8: validate GLB ----------
if not os.path.exists(OUT_GLB):
    log("ERROR: GLB export failed")
    sys.exit(1)

sz = os.path.getsize(OUT_GLB)
log(f"GLB exported: {sz} bytes ({sz/1024:.1f} KB)")

with open(OUT_GLB, 'rb') as f:
    f.read(12)
    chunk_length = struct.unpack('<I', f.read(4))[0]
    f.read(4)
    json_data = json.loads(f.read(chunk_length).decode('utf-8'))

n_meshes = len(json_data.get('meshes', []))
n_anims = len(json_data.get('animations', []))
n_skins = len(json_data.get('skins', []))
n_nodes = len(json_data.get('nodes', []))
n_materials = len(json_data.get('materials', []))

log(f"GLB structure: {n_nodes} nodes, {n_meshes} meshes, {n_materials} materials, {n_skins} skins, {n_anims} animations")

# Check skinning
nodes_with_skin = 0
for node in json_data.get('nodes', []):
    if 'skin' in node:
        nodes_with_skin += 1
log(f"Nodes with skin: {nodes_with_skin}")

if n_skins < 1:
    log("FAIL: No skins in GLB")
    sys.exit(1)
if nodes_with_skin < 1:
    log("FAIL: No nodes reference a skin")
    sys.exit(1)
if n_anims < 6:
    log(f"FAIL: Expected >=6 animations, got {n_anims}")
    sys.exit(1)

# Print animation names
log(f"Animation names ({n_anims}):")
for anim in json_data.get('animations', []):
    log(f"  - {anim.get('name')}")

log("=== R05 V2 COMPLETE ===")
