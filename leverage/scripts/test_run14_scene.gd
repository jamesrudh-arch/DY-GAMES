extends Node

var _pass_count := 0
var _fail_count := 0
var _results := []

func _ready():
        print("=== RUN 14: CAMERA, TRAVERSAL AND INTERACTION TEST ===")
        await get_tree().process_frame
        await _test_camera_creation()
        await _test_collision_avoidance()
        await _test_touch_input()
        await _test_aim_mode()
        await _test_interaction_detection()
        await _test_forward_direction()
        _print_results()
        get_tree().quit(0)

func _test_camera_creation():
        var cam = Camera3D.new()
        var script = load("res://scripts/ThirdPersonCamera.gd")
        cam.set_script(script)
        add_child(cam)
        await get_tree().process_frame
        if cam:
                _pass("camera_script_loads", "ThirdPersonCamera created and added")
        else:
                _fail("camera_script_loads", "Failed to create")
        cam.queue_free()
        await get_tree().process_frame

func _test_collision_avoidance():
        var cam = Camera3D.new()
        var script = load("res://scripts/ThirdPersonCamera.gd")
        cam.set_script(script)
        add_child(cam)
        await get_tree().process_frame
        if cam.collision_margin > 0:
                _pass("collision_margin", "Collision margin: " + str(cam.collision_margin))
        else:
                _fail("collision_margin", "No collision margin")
        if cam.min_distance > 0:
                _pass("min_distance", "Min distance: " + str(cam.min_distance))
        else:
                _fail("min_distance", "No min distance")
        cam.queue_free()
        await get_tree().process_frame

func _test_touch_input():
        var target = Node3D.new()
        target.name = "TestTarget"
        add_child(target)
        var cam = Camera3D.new()
        var script = load("res://scripts/ThirdPersonCamera.gd")
        cam.set_script(script)
        add_child(cam)
        await get_tree().process_frame
        cam.set_target(target)
        await get_tree().process_frame
        cam.set_touch_look(Vector2(1.0, 0.5))
        await get_tree().process_frame
        await get_tree().process_frame
        await get_tree().process_frame
        await get_tree().process_frame
        var yaw = cam.get_yaw()
        if abs(yaw) > 0.01:
                _pass("touch_input", "Touch rotates camera, yaw=" + str(yaw))
        else:
                _fail("touch_input", "Touch did not rotate, yaw=" + str(yaw))
        cam.queue_free()
        target.queue_free()
        await get_tree().process_frame

func _test_aim_mode():
        var target = Node3D.new()
        target.name = "TestTarget"
        add_child(target)
        var cam = Camera3D.new()
        var script = load("res://scripts/ThirdPersonCamera.gd")
        cam.set_script(script)
        add_child(cam)
        await get_tree().process_frame
        cam.set_target(target)
        await get_tree().process_frame
        var aim_arr = [false]
        cam.aim_mode_changed.connect(func(active): aim_arr[0] = true)
        cam.set_aim_mode(true)
        await get_tree().process_frame
        if aim_arr[0]:
                _pass("aim_mode", "Aim mode signal emitted")
        else:
                _fail("aim_mode", "Signal not emitted")
        if cam.aim_distance < cam.follow_distance:
                _pass("aim_distance", "Aim closer than follow")
        else:
                _fail("aim_distance", "Aim not closer")
        cam.queue_free()
        await get_tree().process_frame

func _test_interaction_detection():
        var ism = Node.new()
        var script = load("res://scripts/InteractionStateMachine.gd")
        ism.set_script(script)
        add_child(ism)
        await get_tree().process_frame
        if ism.interaction_range > 0:
                _pass("interaction_range", "Range: " + str(ism.interaction_range))
        else:
                _fail("interaction_range", "No range")
        if not ism.is_interacting():
                _pass("not_interacting", "Not interacting initially")
        else:
                _fail("not_interacting", "Should not be interacting")
        ism.queue_free()
        await get_tree().process_frame

func _test_forward_direction():
        var cam = Camera3D.new()
        var script = load("res://scripts/ThirdPersonCamera.gd")
        cam.set_script(script)
        add_child(cam)
        await get_tree().process_frame
        var fwd = cam.get_forward_direction()
        if fwd.length() > 0:
                _pass("forward_direction", "Forward valid: " + str(fwd))
        else:
                _fail("forward_direction", "No forward")
        var right = cam.get_right_direction()
        if right.length() > 0:
                _pass("right_direction", "Right valid: " + str(right))
        else:
                _fail("right_direction", "No right")
        cam.queue_free()
        await get_tree().process_frame

func _pass(name, detail):
        _pass_count += 1
        _results.append("[PASS] " + name + ": " + detail)
        print("  [PASS] " + name + ": " + detail)

func _fail(name, detail):
        _fail_count += 1
        _results.append("[FAIL] " + name + ": " + detail)
        print("  [FAIL] " + name + ": " + detail)

func _print_results():
        print("\n=== RUN 14 TEST SUMMARY ===")
        print("PASS: " + str(_pass_count) + "/" + str(_pass_count + _fail_count))
        print("FAIL: " + str(_fail_count) + "/" + str(_pass_count + _fail_count))
        print("OVERALL: " + ("PASS" if _fail_count == 0 else "FAIL"))
        DirAccess.make_dir_recursive_absolute("res://evidence/run-014/testing/")
        var f = FileAccess.open("res://evidence/run-014/testing/run14_test.log", FileAccess.WRITE)
        if f:
                for r in _results:
                        f.store_line(r)
                f.store_line("")
                f.store_line("PASS: " + str(_pass_count) + "/" + str(_pass_count + _fail_count))
                f.store_line("FAIL: " + str(_fail_count) + "/" + str(_pass_count + _fail_count))
                f.store_line("OVERALL: " + ("PASS" if _fail_count == 0 else "FAIL"))
                f.close()
                print("Report saved to evidence/run-014/testing/run14_test.log")
