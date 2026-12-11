extends SceneTree
# test_touch_controls.gd — Run 12: TouchControls functional test
# Verifies the TouchControls autoload API: settings, handedness, sensitivity,
# accessibility, persistence via GameState.
#
# Runs as a SceneTree script. Autoloads ARE available in this mode for
# Godot 4.x, so GameState is accessible. TouchControls is instantiated manually.

var _results: Dictionary = {}
var _failures: Array[String] = []
var _tc: Node
var _gs: Node

func _init():
	print("=== RUN 12 TOUCH CONTROLS FUNCTIONAL TEST ===")
	_run()

func _run():
	_gs = get_root().get_node_or_null("/root/GameState")
	# TouchControls is not an autoload yet — instantiate manually for test
	var script = load("res://scripts/TouchControls.gd")
	_tc = script.new()
	_tc.name = "TouchControls"
	get_root().add_child(_tc)
	await process_frame
	await process_frame

	# 1. TouchControls instantiated
	_pass("tc_instantiated", "TouchControls node created", _tc != null)
	if _tc == null:
		_finish()
		return

	# 2. Default handedness is right
	_pass("default_handedness_right", "handedness=" + _tc.handedness, _tc.handedness == "right")

	# 3. Set left-handed
	_tc.set_handedness("left")
	_pass("set_left_handed", "handedness=" + _tc.handedness, _tc.handedness == "left")

	# 4. Set right-handed back
	_tc.set_handedness("right")
	_pass("set_right_handed", "handedness=" + _tc.handedness, _tc.handedness == "right")

	# 5. Look sensitivity clamps to [0.5, 2.0]
	_tc.set_look_sensitivity(5.0)
	_pass("look_sensitivity_clamped_high", "look=" + str(_tc.look_sensitivity), _tc.look_sensitivity == 2.0)
	_tc.set_look_sensitivity(0.1)
	_pass("look_sensitivity_clamped_low", "look=" + str(_tc.look_sensitivity), _tc.look_sensitivity == 0.5)
	_tc.set_look_sensitivity(1.5)
	_pass("look_sensitivity_set", "look=" + str(_tc.look_sensitivity), _tc.look_sensitivity == 1.5)

	# 6. Move sensitivity
	_tc.set_move_sensitivity(1.25)
	_pass("move_sensitivity_set", "move=" + str(_tc.move_sensitivity), _tc.move_sensitivity == 1.25)

	# 7. Text scale
	_tc.set_text_scale("x-large")
	_pass("text_scale_xlarge", "text_scale=" + _tc.text_scale, _tc.text_scale == "x-large")
	var mult = _tc.get_text_scale_multiplier()
	_pass("text_scale_multiplier_1.5", "multiplier=" + str(mult), abs(mult - 1.5) < 0.01)

	# 8. High contrast
	_tc.set_high_contrast(true)
	_pass("high_contrast_enabled", "high_contrast=" + str(_tc.high_contrast), _tc.high_contrast == true)

	# 9. Color blind mode
	_tc.set_color_blind_mode("protanopia")
	_pass("color_blind_protanopia", "mode=" + _tc.color_blind_mode, _tc.color_blind_mode == "protanopia")
	var cb_color = _tc.apply_color_blind_palette(Color(1.0, 0.5, 0.3, 1.0))
	_pass("color_blind_palette_applied", "applied=" + str(cb_color), cb_color != Color(1.0, 0.5, 0.3, 1.0))

	# 10. Reduced motion
	_tc.set_reduced_motion(true)
	_pass("reduced_motion_enabled", "reduced_motion=" + str(_tc.reduced_motion), _tc.reduced_motion == true)

	# 11. Haptics toggle
	_tc.set_haptics(false)
	_pass("haptics_disabled", "haptics=" + str(_tc.haptics_enabled), _tc.haptics_enabled == false)
	_tc.set_haptics(true)
	_pass("haptics_enabled", "haptics=" + str(_tc.haptics_enabled), _tc.haptics_enabled == true)

	# 12. Stick opacity
	_tc.set_stick_opacity(0.3)
	_pass("stick_opacity_set", "opacity=" + str(_tc.virtual_stick_opacity), abs(_tc.virtual_stick_opacity - 0.3) < 0.01)

	# 13. Settings persisted to GameState
	if _gs:
		var data = _gs.get_user_setting("touch_controls", {})
		_pass("settings_persisted", "keys=" + str(data.keys()) if data else "empty", data.size() > 0)
		_pass("settings_has_handedness", "handedness=" + str(data.get("handedness", "MISSING")), data.get("handedness") == "right")
		_pass("settings_has_look_sens", "look=" + str(data.get("look_sensitivity", "MISSING")), abs(float(data.get("look_sensitivity", 0))) - 1.5 < 0.01)
	else:
		_fail("gamestate_unavailable", "GameState autoload not available")

	# 14. get_move_vector / get_look_vector return Vector2
	var mv = _tc.get_move_vector()
	_pass("move_vector_type", "type=" + str(typeof(mv)), typeof(mv) == TYPE_VECTOR2)
	var lv = _tc.get_look_vector()
	_pass("look_vector_type", "type=" + str(typeof(lv)), typeof(lv) == TYPE_VECTOR2)

	# 15. get_pinch_zoom returns float
	var pz = _tc.get_pinch_zoom()
	_pass("pinch_zoom_type", "type=" + str(typeof(pz)) + " value=" + str(pz), typeof(pz) == TYPE_FLOAT)

	_finish()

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
	# Write JSON report
	var report = {
		"total": _results.size(),
		"pass": pass_count,
		"fail": fail_count,
		"results": _results,
		"failures": _failures,
	}
	DirAccess.make_dir_recursive_absolute("res://evidence/run-012/testing")
	var f = FileAccess.open("res://evidence/run-012/testing/touch_controls_test.json", FileAccess.WRITE)
	if f:
		f.store_string(JSON.stringify(report, "  "))
		f.close()
	quit(0)

