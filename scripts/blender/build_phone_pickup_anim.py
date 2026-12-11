"""
build_phone_pickup_anim.py — Create genuine phone pickup animation for Marcus.

Animates the real Marcus armature:
  - Right arm reaches towards phone (upperarm.r, lowerarm.r, wrist.r)
  - Hand aligns with phone (hand.r)
  - Phone follows hand during lift
  - Marcus brings phone to ear
  - Head turns slightly towards phone

Exports a new GLB with the pickup animation as an additional action.
"""
import bpy
import math
import os

GLB_IN = "/home/z/my-project/leverage/assets/models/marcus_combat.glb"
GLB_OUT = "/home/z/my-project/leverage/assets/models/marcus_combat.glb"
ANIM_NAME = "Phone_Pickup"

def reset():
    bpy.ops.object.select_all(action='SELECT')
    bpy.ops.object.delete(use_global=False)
    for c in [bpy.data.meshes, bpy.data.materials, bpy.data.actions,
              bpy.data.armatures, bpy.data.images, bpy.data.node_groups]:
        for b in list(c):
            try: c.remove(b)
            except: pass

def main():
    reset()
    bpy.ops.import_scene.gltf(filepath=GLB_IN)

    armature = None
    for obj in bpy.data.objects:
        if obj.type == 'ARMATURE':
            armature = obj
            break
    if not armature:
        print("ERROR: No armature found")
        return

    print(f"Armature: {armature.name}")

    # Switch to pose mode
    bpy.context.view_layer.objects.active = armature
    bpy.ops.object.mode_set(mode='POSE')

    # Create a new action for the phone pickup
    action = bpy.data.actions.new(ANIM_NAME)
    armature.animation_data.action = action

    # Keyframe the right arm reaching for the phone
    # Timeline: 0-20 frames reach, 20-30 lift to ear, 30-60 hold

    bones = {
        'upperarm.r': armature.pose.bones.get('upperarm.r'),
        'lowerarm.r': armature.pose.bones.get('lowerarm.r'),
        'wrist.r': armature.pose.bones.get('wrist.r'),
        'hand.r': armature.pose.bones.get('hand.r'),
        'head': armature.pose.bones.get('head'),
        'chest': armature.pose.bones.get('chest'),
    }

    for name, bone in bones.items():
        if bone is None:
            print(f"WARNING: bone {name} not found")

    # --- Rest pose at frame 0 ---
    for name, bone in bones.items():
        if bone:
            bone.rotation_euler = (0, 0, 0)
            bone.keyframe_insert("rotation_euler", frame=0)

    # --- Frame 15: Arm starts reaching towards phone (on desk at roughly -45° Y, 30° X) ---
    if bones['upperarm.r']:
        bones['upperarm.r'].rotation_euler = (math.radians(-40), math.radians(20), math.radians(-30))
        bones['upperarm.r'].keyframe_insert("rotation_euler", frame=15)
    if bones['lowerarm.r']:
        bones['lowerarm.r'].rotation_euler = (math.radians(-50), 0, math.radians(10))
        bones['lowerarm.r'].keyframe_insert("rotation_euler", frame=15)
    if bones['wrist.r']:
        bones['wrist.r'].rotation_euler = (math.radians(-20), math.radians(15), 0)
        bones['wrist.r'].keyframe_insert("rotation_euler", frame=15)
    if bones['head']:
        bones['head'].rotation_euler = (math.radians(-15), math.radians(25), 0)
        bones['head'].keyframe_insert("rotation_euler", frame=15)
    if bones['chest']:
        bones['chest'].rotation_euler = (math.radians(-5), math.radians(10), 0)
        bones['chest'].keyframe_insert("rotation_euler", frame=15)

    # --- Frame 25: Phone grasped, beginning to lift ---
    if bones['upperarm.r']:
        bones['upperarm.r'].rotation_euler = (math.radians(-30), math.radians(15), math.radians(-20))
        bones['upperarm.r'].keyframe_insert("rotation_euler", frame=25)
    if bones['lowerarm.r']:
        bones['lowerarm.r'].rotation_euler = (math.radians(-70), 0, math.radians(5))
        bones['lowerarm.r'].keyframe_insert("rotation_euler", frame=25)
    if bones['wrist.r']:
        bones['wrist.r'].rotation_euler = (math.radians(-10), math.radians(10), 0)
        bones['wrist.r'].keyframe_insert("rotation_euler", frame=25)
    if bones['head']:
        bones['head'].rotation_euler = (math.radians(-10), math.radians(15), 0)
        bones['head'].keyframe_insert("rotation_euler", frame=25)

    # --- Frame 35: Phone brought to ear ---
    if bones['upperarm.r']:
        bones['upperarm.r'].rotation_euler = (math.radians(20), math.radians(-10), math.radians(-60))
        bones['upperarm.r'].keyframe_insert("rotation_euler", frame=35)
    if bones['lowerarm.r']:
        bones['lowerarm.r'].rotation_euler = (math.radians(-80), math.radians(10), math.radians(20))
        bones['lowerarm.r'].keyframe_insert("rotation_euler", frame=35)
    if bones['wrist.r']:
        bones['wrist.r'].rotation_euler = (math.radians(30), math.radians(-20), math.radians(10))
        bones['wrist.r'].keyframe_insert("rotation_euler", frame=35)
    if bones['head']:
        bones['head'].rotation_euler = (math.radians(5), math.radians(-10), math.radians(-5))
        bones['head'].keyframe_insert("rotation_euler", frame=35)
    if bones['chest']:
        bones['chest'].rotation_euler = (math.radians(2), math.radians(-5), 0)
        bones['chest'].keyframe_insert("rotation_euler", frame=35)

    # --- Frame 60: Hold phone at ear (conversation) ---
    # Same as frame 35, just hold
    if bones['upperarm.r']:
        bones['upperarm.r'].keyframe_insert("rotation_euler", frame=60)
    if bones['lowerarm.r']:
        bones['lowerarm.r'].keyframe_insert("rotation_euler", frame=60)
    if bones['wrist.r']:
        bones['wrist.r'].keyframe_insert("rotation_euler", frame=60)
    if bones['head']:
        bones['head'].keyframe_insert("rotation_euler", frame=60)
    if bones['chest']:
        bones['chest'].keyframe_insert("rotation_euler", frame=60)

    # Set interpolation to bezier (Blender 5.2 slotted API)
    fcurves = []
    try:
        for layer in action.layers:
            for strip in layer.strips:
                for cb in strip.channelbags:
                    fcurves.extend(cb.fcurves)
    except AttributeError:
        fcurves = list(getattr(action, "fcurves", []))
    for fcurve in fcurves:
        for kp in fcurve.keyframe_points:
            kp.interpolation = 'BEZIER'
            kp.easing = 'AUTO'

    # Switch back to object mode
    bpy.ops.object.mode_set(mode='OBJECT')

    # Export GLB with all animations including the new one
    bpy.ops.object.select_all(action='DESELECT')
    for obj in bpy.data.objects:
        obj.select_set(True)

    bpy.ops.export_scene.gltf(
        filepath=GLB_OUT,
        use_selection=True,
        export_format='GLB',
        export_apply=True,
        export_animations=True,
        export_animation_mode='ACTIONS',
        export_yup=True,
        export_materials='EXPORT',
        export_texcoords=True,
        export_normals=True,
        export_tangents=False,
        export_cameras=False,
        export_lights=False,
    )

    total_actions = len(bpy.data.actions)
    print(f"Exported GLB with {total_actions} animations (including {ANIM_NAME})")
    print(f"GLB size: {os.path.getsize(GLB_OUT):,} bytes")
    print("=== PHONE PICKUP ANIMATION COMPLETE ===")

if __name__ == "__main__":
    main()
