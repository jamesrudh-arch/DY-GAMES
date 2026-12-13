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
	[12.0, "07_main_menu"],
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
	if _timer > 13.0 and not _captured.has("_done"):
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
