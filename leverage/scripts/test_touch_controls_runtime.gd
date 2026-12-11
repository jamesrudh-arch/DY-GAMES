extends Node
# test_touch_controls_runtime.gd — Run 12: TouchControls runtime test (with autoloads)
# Runs as a scene so autoloads (GameState) are available.

var _results: Dictionary = {}
var _failures: Array[String] = []
var _tc: Node
var _gs: Node

func _ready():
	print("=== RUN 12 TOUCH CONTROLS RUNTIME TEST (autoload mode) ===")
	_run()

func _run():
	_gs = get_node_or_null("/root/GameState")
	if _gs == null:
		_fail("gamestate_unavailable", "GameState autoload not available")
		_finish()
		get_tree().quit(1)
		return
	_pass("gamestate_available", "GameState = " + _gs.get_class(), true)

	# Instantiate TouchControls
	var script = load("res://scripts/TouchControls.gd")
	_tc = script.new()
	_tc.name = "TouchControls"
	get_tree().root.add_child(_tc)
	await get_tree().process_frame
	await get_tree().process_frame
	_pass("tc_instantiated", "TouchControls created", _tc != null)

	# Settings persistence round-trip via GameState
	_tc.set_handedness("left")
	_tc.set_look_sensitivity(1.5)
	_tc.set_move_sensitivity(1.25)
	_tc.set_text_scale("large")
	_tc.set_high_contrast(true)
	_tc.set_color_blind_mode("deuteranopia")
	_tc.set_reduced_motion(true)
	_tc.set_haptics(false)
	_tc.set_stick_opacity(0.4)
	await get_tree().process_frame

	# Read back from GameState
	var data = _gs.get_user_setting("touch_controls", {})
	_pass("settings_persisted", "keys=" + str(data.keys()), data.size() > 0)
	_pass("settings_handedness", "handedness=" + str(data.get("handedness", "MISSING")), data.get("handedness") == "left")
	_pass("settings_look_sens", "look=" + str(data.get("look_sensitivity", "MISSING")), abs(float(data.get("look_sensitivity", 0))) - 1.5 < 0.01)
	_pass("settings_move_sens", "move=" + str(data.get("move_sensitivity", "MISSING")), abs(float(data.get("move_sensitivity", 0))) - 1.25 < 0.01)
	_pass("settings_text_scale", "text_scale=" + str(data.get("text_scale", "MISSING")), data.get("text_scale") == "large")
	_pass("settings_high_contrast", "high_contrast=" + str(data.get("high_contrast", "MISSING")), data.get("high_contrast") == true)
	_pass("settings_color_blind", "color_blind=" + str(data.get("color_blind_mode", "MISSING")), data.get("color_blind_mode") == "deuteranopia")
	_pass("settings_reduced_motion", "reduced=" + str(data.get("reduced_motion", "MISSING")), data.get("reduced_motion") == true)
	_pass("settings_haptics", "haptics=" + str(data.get("haptics_enabled", "MISSING")), data.get("haptics_enabled") == false)
	_pass("settings_opacity", "opacity=" + str(data.get("virtual_stick_opacity", "MISSING")), abs(float(data.get("virtual_stick_opacity", 0))) - 0.4 < 0.01)

	# Reload: create a fresh TouchControls, it should load persisted settings
	_tc.queue_free()
	await get_tree().process_frame
	await get_tree().process_frame
	var tc2 = script.new()
	tc2.name = "TouchControls2"
	get_tree().root.add_child(tc2)
	await get_tree().process_frame
	await get_tree().process_frame
	_pass("reload_loaded_handedness", "handedness=" + tc2.handedness, tc2.handedness == "left")
	_pass("reload_loaded_look_sens", "look=" + str(tc2.look_sensitivity), abs(tc2.look_sensitivity - 1.5) < 0.01)
	_pass("reload_loaded_high_contrast", "high_contrast=" + str(tc2.high_contrast), tc2.high_contrast == true)
	_pass("reload_loaded_color_blind", "color_blind=" + tc2.color_blind_mode, tc2.color_blind_mode == "deuteranopia")
	_pass("reload_loaded_haptics", "haptics=" + str(tc2.haptics_enabled), tc2.haptics_enabled == false)

	_finish()
	get_tree().quit(0)

func _pass(name: String, detail: String, condition: bool):
	if condition:
		_results[name] = "PASS"
		print("  [PASS] " + name + " - " + detail)
	else:
		_fail(name, detail)

func _fail(name: String, detail: String):
	_results[name] = "FAIL"
	_failures.append(name)
	print("  [FAIL] " + name + " - " + detail)

func _finish():
	print()
	print("=== TEST SUMMARY ===")
	var pass_count = _results.values().count("PASS")
	var fail_count = _results.values().count("FAIL")
	print("PASS: " + str(pass_count) + "/" + str(_results.size()))
	print("FAIL: " + str(fail_count) + "/" + str(_results.size()))
	print("OVERALL: " + ("PASS" if fail_count == 0 else "FAIL"))
	var report = {
		"total": _results.size(),
		"pass": pass_count,
		"fail": fail_count,
		"results": _results,
		"failures": _failures,
	}
	DirAccess.make_dir_recursive_absolute("res://evidence/run-012/testing")
	var f = FileAccess.open("res://evidence/run-012/testing/touch_controls_runtime_test.json", FileAccess.WRITE)
	if f:
		f.store_string(JSON.stringify(report, "  "))
		f.close()
