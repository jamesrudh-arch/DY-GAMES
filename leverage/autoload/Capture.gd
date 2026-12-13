extends Node
# Capture.gd — Runtime evidence capture (autoload, temporary for acceptance gate)
# Captures screenshots at timed intervals during the boot sequence.

var _timer := 0.0
var _step := 0
var _dir := "/home/z/my-project/download/runtime_evidence"
var _captured := {}
var _captures := [
	[1.5, "01_studio_ident_early"],
	[3.0, "02_studio_ident_mid"],
	[4.5, "03_studio_ident_late"],
	[6.5, "04_title_early"],
	[8.5, "05_title_mid"],
	[10.5, "06_title_late"],
	[13.0, "07_main_menu"],
	[17.0, "08_cinematic_start"],
	[22.0, "09_cinematic_mid"],
	[30.0, "10_cinematic_late"],
	[42.0, "11_mission01"],
	[47.0, "12_mission01_play"],
]
var _auto_inputs := [
	[12.5, "skip"],        # skip title to menu
	[14.5, "ui_accept"],   # press New Game (focused button) on menu
	[40.0, "skip"],        # skip cinematic to mission (after it plays)
]


func _ready() -> void:
	await get_tree().create_timer(0.3).timeout
	_do_capture("00_boot")


func _process(delta: float) -> void:
	_timer += delta
	for entry in _captures:
		var time_val: float = entry[0]
		var name: String = entry[1]
		if _timer >= time_val and name not in _captured:
			_do_capture(name)
			_captured[name] = true
			_step += 1
	# Auto-advance inputs for flow testing
	for entry in _auto_inputs:
		var time_val: float = entry[0]
		var action: String = entry[1]
		if _timer >= time_val and action not in _captured:
			_captured[action] = true
			print("Capture: auto-pressing '%s' at %.1fs" % [action, _timer])
			_send_input_action(action)
	if _timer > 52.0 and not _captured.has("_done"):
		_captured["_done"] = true
		print("Capture: all evidence captured, exiting")
		get_tree().quit(0)


func _do_capture(name: String) -> void:
	var img := get_viewport().get_texture().get_image()
	if img:
		var path := _dir + "/runtime_" + name + ".png"
		var err := img.save_png(path)
		if err == OK:
			print("Capture: saved " + path)
		else:
			print("Capture: FAILED to save " + path + " (error %d)" % err)
	else:
		print("Capture: no viewport image for " + name)


func _send_input_action(action: String) -> void:
	# Send a real input event so the UI system (buttons) responds.
	# Map action to a physical key and send press + release.
	var key := KEY_ENTER
	if action == "skip":
		key = KEY_ESCAPE
	elif action == "ui_accept":
		key = KEY_ENTER
	elif action == "advance":
		key = KEY_SPACE
	var press := InputEventKey.new()
	press.physical_keycode = key
	press.pressed = true
	Input.parse_input_event(press)
	var t := get_tree().create_timer(0.05)
	t.timeout.connect(func():
		var release := InputEventKey.new()
		release.physical_keycode = key
		release.pressed = false
		Input.parse_input_event(release)
	)
