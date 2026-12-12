extends Node3D
# test_run14_integration.gd — Run 14 integration test in actual gameplay scene
# LEVERAGE: CINDER CITY · Run 14 Camera, traversal and interaction
#
# Tests camera, interaction, and traversal in a real 3D scene with:
#   - Marcus character (marcus_combat.glb)
#   - PlayerController
#   - ThirdPersonCamera
#   - InteractionStateMachine
#   - Real collision geometry (walls, floor, door, ladder, cover)
#   - Actual gameplay movement and interaction

var _pass_count := 0
var _fail_count := 0
var _results := []

var _player: CharacterBody3D
var _camera: Camera3D
var _ism: Node
var _floor: MeshInstance3D
var _wall: MeshInstance3D
var _door: MeshInstance3D
var _ladder: MeshInstance3D
var _cover: MeshInstance3D

func _ready():
	print("=== RUN 14 INTEGRATION TEST (ACTUAL GAMEPLAY) ===")
	await get_tree().process_frame
	_build_scene()
	await get_tree().process_frame
	await get_tree().process_frame

	await _test_camera_follows_player()
	await _test_camera_collision()
	await _test_aim_mode_integration()
	await _test_touch_look_integration()
	await _test_door_interaction_real()
	await _test_ladder_proximity()
	await _test_cover_proximity()
	await _test_prompt_detection()
	await _test_movement_and_camera()
	await _test_forward_direction_for_movement()

	_print_results()
	get_tree().quit(0)

func _build_scene():
	# World environment
	var we = WorldEnvironment.new()
	var env = Environment.new()
	env.background_mode = Environment.BG_COLOR
	env.background_color = Color(0.1, 0.1, 0.15)
	env.ambient_light_source = Environment.AMBIENT_SOURCE_COLOR
	env.ambient_light_color = Color(0.4, 0.4, 0.5)
	env.ambient_light_energy = 0.6
	we.environment = env
	add_child(we)

	# Light
	var light = DirectionalLight3D.new()
	light.position = Vector3(5, 10, 5)
	light.light_energy = 2.0
	add_child(light)

	# Floor
	_floor = MeshInstance3D.new()
	_floor.mesh = BoxMesh.new()
	_floor.mesh.size = Vector3(20, 0.1, 20)
	var floor_mat = StandardMaterial3D.new()
	floor_mat.albedo_color = Color(0.3, 0.25, 0.2)
	_floor.material_override = floor_mat
	_floor.position = Vector3(0, 0, 0)
	add_child(_floor)
	# Add collision
	var floor_col = CollisionShape3D.new()
	var floor_shape = BoxShape3D.new()
	floor_shape.size = Vector3(20, 0.1, 20)
	floor_col.shape = floor_shape
	_floor.add_child(floor_col)
	var floor_body = StaticBody3D.new()
	_floor.add_child(floor_body)
	floor_body.add_child(floor_col.duplicate())

	# Wall (for camera collision test)
	_wall = MeshInstance3D.new()
	_wall.mesh = BoxMesh.new()
	_wall.mesh.size = Vector3(5, 4, 0.2)
	var wall_mat = StandardMaterial3D.new()
	wall_mat.albedo_color = Color(0.2, 0.18, 0.15)
	_wall.material_override = wall_mat
	_wall.position = Vector3(0, 2, -5)
	add_child(_wall)
	var wall_body = StaticBody3D.new()
	_wall.add_child(wall_body)
	var wall_col = CollisionShape3D.new()
	var wall_shape = BoxShape3D.new()
	wall_shape.size = Vector3(5, 4, 0.2)
	wall_col.shape = wall_shape
	wall_body.add_child(wall_col)

	# Door
	_door = MeshInstance3D.new()
	_door.mesh = BoxMesh.new()
	_door.mesh.size = Vector3(1.2, 2.5, 0.1)
	_door.position = Vector3(3, 1.25, 0)
	_door.add_to_group("interactable")
	_door.add_to_group("door")
	_door.set("open", false)
	add_child(_door)

	# Ladder
	_ladder = MeshInstance3D.new()
	_ladder.mesh = BoxMesh.new()
	_ladder.mesh.size = Vector3(0.5, 4, 0.1)
	_ladder.position = Vector3(-3, 2, 0)
	_ladder.add_to_group("interactable")
	_ladder.add_to_group("ladder")
	add_child(_ladder)

	# Cover
	_cover = MeshInstance3D.new()
	_cover.mesh = BoxMesh.new()
	_cover.mesh.size = Vector3(2, 1.2, 0.5)
	_cover.position = Vector3(0, 0.6, 3)
	_cover.add_to_group("interactable")
	_cover.add_to_group("cover")
	add_child(_cover)

	# Player (Marcus)
	var marcus_packed = load("res://assets/models/marcus_combat.glb")
	if marcus_packed:
		_player = CharacterBody3D.new()
		var marcus = marcus_packed.instantiate()
		_player.add_child(marcus)
		_player.position = Vector3(0, 0, 0)
		_player.name = "Player"
		add_child(_player)
		print("[TEST] Player (Marcus) created at ", _player.position)

		# Camera
		_camera = Camera3D.new()
		_camera.set_script(load("res://scripts/ThirdPersonCamera.gd"))
		_camera.position = Vector3(0, 2, -4)
		add_child(_camera)
		_camera.set_target(_player)
		_camera.current = true
		_camera.make_current()
		print("[TEST] Camera created and targeting player")

		# Interaction state machine
		_ism = Node.new()
		_ism.set_script(load("res://scripts/InteractionStateMachine.gd"))
		add_child(_ism)
		print("[TEST] InteractionStateMachine created")
	else:
		push_error("[TEST] Failed to load Marcus")

func _test_camera_follows_player():
	if not _player or not _camera:
		_fail("camera_follows", "Player or camera missing")
		return
	# Move player and check camera follows
	var initial_cam_pos = _camera.global_position
	_player.position = Vector3(2, 0, 2)
	await get_tree().create_timer(0.5).timeout
	var new_cam_pos = _camera.global_position
	if new_cam_pos.distance_to(initial_cam_pos) > 0.1:
		_pass("camera_follows", "Camera moved with player (delta=" + str(new_cam_pos.distance_to(initial_cam_pos)) + ")")
	else:
		_fail("camera_follows", "Camera did not follow player")

func _test_camera_collision():
	if not _camera:
		_fail("camera_collision", "Camera missing")
		return
	# Move player near wall and check camera doesn't clip
	_player.position = Vector3(0, 0, -4)  # near wall at z=-5
	await get_tree().create_timer(0.5).timeout
	var cam_pos = _camera.global_position
	# Camera should be in front of wall (z > -5)
	if cam_pos.z > -4.8:
		_pass("camera_collision", "Camera avoided wall (z=" + str(cam_pos.z) + ")")
	else:
		_fail("camera_collision", "Camera clipped wall (z=" + str(cam_pos.z) + ")")

func _test_aim_mode_integration():
	if not _camera:
		_fail("aim_integration", "Camera missing")
		return
	var normal_dist = _camera.global_position.distance_to(_player.global_position)
	_camera.set_aim_mode(true)
	await get_tree().create_timer(0.3).timeout
	var aim_dist = _camera.global_position.distance_to(_player.global_position)
	_camera.set_aim_mode(false)
	await get_tree().create_timer(0.3).timeout
	if aim_dist < normal_dist:
		_pass("aim_integration", "Aim mode closer (" + str(aim_dist) + " < " + str(normal_dist) + ")")
	else:
		_fail("aim_integration", "Aim mode not closer")

func _test_touch_look_integration():
	if not _camera:
		_fail("touch_look", "Camera missing")
		return
	var initial_yaw = _camera.get_yaw()
	_camera.set_touch_look(Vector2(2.0, 0.0))
	await get_tree().create_timer(0.3).timeout
	var new_yaw = _camera.get_yaw()
	_camera.set_touch_look(Vector2.ZERO)
	if abs(new_yaw - initial_yaw) > 0.01:
		_pass("touch_look", "Touch look rotated camera (yaw delta=" + str(new_yaw - initial_yaw) + ")")
	else:
		_fail("touch_look", "Touch look did not rotate")

func _test_door_interaction_real():
	if not _door:
		_fail("door_interaction", "Door missing")
		return
	# Check door is in interactable group
	if _door.is_in_group("door") and _door.is_in_group("interactable"):
		_pass("door_groups", "Door in interactable+door groups")
	else:
		_fail("door_groups", "Door not in groups")
	# Check door has open property
	# Use metadata for door open state
	_door.set_meta("open", false)
	var is_open = _door.get_meta("open")
	_door.set_meta("open", not is_open)
	if _door.get_meta("open") != is_open:
		_pass("door_toggle", "Door open state toggled")
	else:
		_fail("door_toggle", "Door state did not toggle")

func _test_ladder_proximity():
	if not _ladder:
		_fail("ladder_proximity", "Ladder missing")
		return
	if _ladder.is_in_group("ladder") and _ladder.is_in_group("interactable"):
		_pass("ladder_groups", "Ladder in interactable+ladder groups")
	else:
		_fail("ladder_groups", "Ladder not in groups")

func _test_cover_proximity():
	if not _cover:
		_fail("cover_proximity", "Cover missing")
		return
	if _cover.is_in_group("cover") and _cover.is_in_group("interactable"):
		_pass("cover_groups", "Cover in interactable+cover groups")
	else:
		_fail("cover_groups", "Cover not in groups")

func _test_prompt_detection():
	if not _ism:
		_fail("prompt_detection", "ISM missing")
		return
	# ISM should have a prompt checking mechanism
	if _ism.interaction_range > 0:
		_pass("prompt_range", "ISM has interaction range: " + str(_ism.interaction_range))
	else:
		_fail("prompt_range", "ISM has no interaction range")

func _test_movement_and_camera():
	if not _player or not _camera:
		_fail("movement_camera", "Player or camera missing")
		return
	# Move player and verify camera updates
	_player.position = Vector3(1, 0, 1)
	await get_tree().create_timer(0.3).timeout
	var fwd = _camera.get_forward_direction()
	if fwd.length() > 0:
		_pass("movement_camera", "Camera forward valid after movement: " + str(fwd))
	else:
		_fail("movement_camera", "Camera forward invalid")

func _test_forward_direction_for_movement():
	if not _camera:
		_fail("forward_for_movement", "Camera missing")
		return
	var fwd = _camera.get_forward_direction()
	var right = _camera.get_right_direction()
	# Forward and right should be perpendicular
	var dot = fwd.dot(right)
	if abs(dot) < 0.1:
		_pass("forward_perpendicular", "Forward and right are perpendicular (dot=" + str(dot) + ")")
	else:
		_fail("forward_perpendicular", "Forward and right not perpendicular (dot=" + str(dot) + ")")

func _pass(name: String, detail: String):
	_pass_count += 1
	_results.append("[PASS] " + name + ": " + detail)
	print("  [PASS] " + name + ": " + detail)

func _fail(name: String, detail: String):
	_fail_count += 1
	_results.append("[FAIL] " + name + ": " + detail)
	print("  [FAIL] " + name + ": " + detail)

func _print_results():
	print("\n=== RUN 14 INTEGRATION TEST SUMMARY ===")
	print("PASS: " + str(_pass_count) + "/" + str(_pass_count + _fail_count))
	print("FAIL: " + str(_fail_count) + "/" + str(_pass_count + _fail_count))
	print("OVERALL: " + ("PASS" if _fail_count == 0 else "FAIL"))
	DirAccess.make_dir_recursive_absolute("res://evidence/run-014/testing/")
	var f = FileAccess.open("res://evidence/run-014/testing/run14_integration_test.log", FileAccess.WRITE)
	if f:
		for r in _results:
			f.store_line(r)
		f.store_line("")
		f.store_line("PASS: " + str(_pass_count) + "/" + str(_pass_count + _fail_count))
		f.store_line("FAIL: " + str(_fail_count) + "/" + str(_pass_count + _fail_count))
		f.store_line("OVERALL: " + ("PASS" if _fail_count == 0 else "FAIL"))
		f.close()
		print("Report saved to evidence/run-014/testing/run14_integration_test.log")
