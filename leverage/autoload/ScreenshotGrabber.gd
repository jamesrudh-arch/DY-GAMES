# ScreenshotGrabber.gd — autoload that saves a viewport screenshot on demand
# LEVERAGE: CINDER CITY · evidence capture (V10 §15 / §6 real-time visual inspection)
#
# Captures the actual rendered game viewport (not the X11 root window), so it
# works regardless of window manager / compositing. Triggered by a timer and by
# the F12 key. This is the authoritative in-engine capture for visual QA.
extends Node

var _shots: int = 0
var _auto_timer: float = 0.0
var _enabled: bool = true
const AUTO_INTERVAL := 2.0
const OUT_DIR := "user://screenshots/"

func _ready() -> void:
	DirAccess.make_dir_recursive_absolute(OUT_DIR)
	# Disable entirely under --headless: the dummy renderer has no real viewport
	# texture and get_image() errors out. Under Xvfb the DisplayServer is "x11".
	_enabled = DisplayServer.get_name() != "headless"

func _process(delta: float) -> void:
	if not _enabled: return
	_auto_timer += delta
	if _auto_timer >= AUTO_INTERVAL:
		_auto_timer = 0.0
		capture("auto_%02d" % _shots)
		_shots += 1

func _input(event: InputEvent) -> void:
	if not _enabled: return
	if event is InputEventKey and event.pressed and event.keycode == KEY_F12:
		capture("manual_%02d" % _shots)
		_shots += 1

func capture(name: String) -> void:
	var vp := get_viewport()
	if vp == null: return
	var tex := vp.get_texture()
	if tex == null or tex.get_width() == 0: return
	var img := tex.get_image()
	if img == null: return
	var path := OUT_DIR + name + ".png"
	var err := img.save_png(path)
	if err == OK:
		prints("SCREENSHOT_SAVED", path, img.get_size())
	else:
		push_error("Screenshot failed: %d" % err)
