extends Node3D
var _player
var _anim_player
var _skeleton

func _ready():
    var packed = load("res://assets/models/marcus_combat.glb")
    _player = packed.instantiate()
    add_child(_player)
    await get_tree().process_frame
    
    _find_nodes(_player)
    print("Anim player: " + str(_anim_player))
    print("Skeleton: " + str(_skeleton))
    if _skeleton:
        print("Bone count: " + str(_skeleton.get_bone_count()))
        # Check bone pose for spine bone
        var bone_names = ["spine", "spine.001", "spine.002", "face", "upper_arm.L", "upper_arm.R", "thigh.L"]
        for bn in bone_names:
            var idx = _skeleton.find_bone(bn)
            if idx >= 0:
                var pose = _skeleton.get_bone_global_pose(idx)
                print("  " + bn + " (idx=" + str(idx) + "): pos=" + str(pose.origin) + " rot=" + str(pose.basis.get_euler()))
    
    if _anim_player:
        print("Available animations:")
        var anims = _anim_player.get_animation_list()
        for a in anims[:5]:
            print("  - " + a)
        print("  ... (" + str(len(anims)) + " total)")
        
        # Play idle and check if pose changes
        _anim_player.play("idle")
        await get_tree().process_frame
        await get_tree().process_frame
        await get_tree().process_frame
        var idx = _skeleton.find_bone("upper_arm.L") if _skeleton else -1
        if idx >= 0:
            var pose = _skeleton.get_bone_global_pose(idx)
            print("After idle, upper_arm.L: pos=" + str(pose.origin) + " rot=" + str(pose.basis.get_euler()))
        
        # Play punch_heavy and check
        _anim_player.play("punch_heavy")
        for i in range(15):
            await get_tree().process_frame
        if idx >= 0:
            var pose2 = _skeleton.get_bone_global_pose(idx)
            print("After punch_heavy frame 15, upper_arm.L: pos=" + str(pose2.origin) + " rot=" + str(pose2.basis.get_euler()))
        
        print("Diff position: " + str((pose2.origin - pose.origin).length()))
    
    await get_tree().create_timer(0.5).timeout
    get_tree().quit(0)

func _find_nodes(node):
    if node is AnimationPlayer and _anim_player == null:
        _anim_player = node
    if node is Skeleton3D and _skeleton == null:
        _skeleton = node
    for c in node.get_children():
        _find_nodes(c)
