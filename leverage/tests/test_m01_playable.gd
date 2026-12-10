extends SceneTree
# test_m01_playable.gd — Integration test for M01 playable slice
# LEVERAGE: CINDER CITY · §9.1 vertical gameplay proof + §13 evidence
#
# Runs as a SceneTree script. Autoloads are NOT available in this mode,
# so we manually create MissionService + GameState + Logger nodes,
# then load + instantiate the M01 scene and drive it.

var _results: Dictionary = {}
var _failures: Array[String] = []
var _ms: Node
var _gs: Node
var _logger: Node

func _init() -> void:
	print("=== M01 PLAYABLE INTEGRATION TEST ===")
	_run_test()

func _run_test() -> void:
	# 0. Create service nodes manually (autoloads unavailable in SceneTree script mode)
	_logger = load("res://autoload/Logger.gd").new()
	_logger.name = "Logger"
	root.add_child(_logger)
	_ms = load("res://autoload/MissionService.gd").new()
	_ms.name = "MissionService"
	root.add_child(_ms)
	_gs = load("res://autoload/GameState.gd").new()
	_gs.name = "GameState"
	root.add_child(_gs)
	await process_frame

	# 1. Load scene
	var packed = load("res://scenes/M01_Playable.tscn")
	if packed == null:
		_fail("scene_load", "cannot load M01_Playable.tscn")
		_finish(); return
	var scene = packed.instantiate()
	if scene == null:
		_fail("scene_instantiate", "cannot instantiate scene")
		_finish(); return
	root.add_child(scene)
	await process_frame
	await process_frame
	_pass("scene_load", "M01 scene loaded + instantiated")

	# 2. Verify MissionService loaded M01
	if _ms.get_current_mission() != "M01":
		_fail("mission_loaded", "current mission is " + _ms.get_current_mission() + " not M01")
	else:
		_pass("mission_loaded", "MissionService loaded M01")
	var objs = _ms.get_objectives()
	if objs.size() < 5:
		_fail("objectives_count", "expected >=5 objectives, got " + str(objs.size()))
	else:
		_pass("objectives_count", str(objs.size()) + " objectives loaded")

	# 3. Verify player exists + is CharacterBody3D
	var player = scene.get_node_or_null("Player")
	if player == null or not (player is CharacterBody3D):
		_fail("player_exists", "Player node missing or not CharacterBody3D")
	else:
		_pass("player_exists", "Player is CharacterBody3D at " + str(player.global_position))

	# 4. Verify interactables exist
	var interactables = []
	for child in scene.get_children():
		if child is Area3D and child.has_method("interact"):
			interactables.append(child)
	if interactables.size() < 5:
		_fail("interactables", "expected >=5 interactables, got " + str(interactables.size()))
	else:
		_pass("interactables", str(interactables.size()) + " interactables placed")

	# 5. Simulate interacting with each
	var before_done = _ms.count_done()
	for ia in interactables:
		ia.interact(player)
		await process_frame
	var after_done = _ms.count_done()
	if after_done > before_done:
		_pass("interaction_advances", "objectives done: " + str(before_done) + " -> " + str(after_done))
	else:
		_fail("interaction_advances", "no objectives advanced after interactions")

	# 6. Verify expected objectives done
	var expected = ["obj_search_room", "obj_phone_call", "obj_inspect_window", "obj_yard_footprints"]
	for obj_id in expected:
		if _ms.is_objective_done(obj_id):
			_pass("obj_done_" + obj_id, obj_id + " completed")
		else:
			_fail("obj_done_" + obj_id, obj_id + " NOT completed")

	# 7. Test save/load round-trip
	var save_ok = _gs.call("save_game", 99) if _gs else false
	if save_ok:
		_pass("save", "saved to slot 99")
	else:
		_fail("save", "save failed")
	_ms.call("reset_state")
	var load_ok = _gs.call("load_game", 99) if _gs else false
	if load_ok:
		_pass("load", "loaded slot 99")
		var restored = _ms.call("count_done")
		if restored == after_done:
			_pass("save_restore", "state restored: " + str(restored) + " objectives done")
		else:
			_fail("save_restore", "state mismatch: " + str(restored) + " != " + str(after_done))
	else:
		_fail("load", "load failed")
	DirAccess.remove_absolute("user://saves/save_slot_99.json")

	# 8. Verify HUD received signals
	var hud = scene.get_node_or_null("HUD")
	if hud and hud._objective_label and hud._objective_label.text != "":
		_pass("hud_objectives", "HUD objective list populated")
	else:
		_fail("hud_objectives", "HUD objective list empty")

	_finish()

func _pass(n: String, detail: String) -> void:
	_results[n] = "PASS: " + detail
	print("  [PASS] " + n + " - " + detail)

func _fail(n: String, detail: String) -> void:
	_results[n] = "FAIL: " + detail
	_failures.append(n)
	print("  [FAIL] " + n + " - " + detail)

func _finish() -> void:
	print("")
	print("=== TEST SUMMARY ===")
	var pass_count = _results.size() - _failures.size()
	print("PASS: " + str(pass_count) + "/" + str(_results.size()))
	if _failures.size() > 0:
		print("FAILURES: " + ", ".join(_failures))
		print("OVERALL: FAIL")
	else:
		print("OVERALL: PASS")
	var report = "M01 PLAYABLE INTEGRATION TEST\n"
	report += "Date: " + str(Time.get_datetime_dict_from_system()) + "\n\n"
	for k in _results:
		report += k + ": " + _results[k] + "\n"
	report += "\nOVERALL: " + ("PASS" if _failures.is_empty() else "FAIL")
	var f = FileAccess.open("res://tests/test_m01_report.txt", FileAccess.WRITE)
	if f:
		f.store_string(report)
		f.close()
	quit(0 if _failures.is_empty() else 1)
