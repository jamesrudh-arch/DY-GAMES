extends Node3D
# M01SimpleRender.gd — minimal render of warehouse_playable + Marcus + direct camera

@onready var _cam: Camera3D = $Camera3D

var _t := 0.0
var _shot := 0
const SHOTS := [
	[Vector3(6, 3.5, 5), Vector3(0, 1, 0), "overview"],
	[Vector3(3, 2, 3), Vector3(-3.5, 1, -2.5), "drawers"],
	[Vector3(-1, 2, 3), Vector3(-1.5, 0.3, -2.8), "clothing_phone"],
	[Vector3(4, 2, 1), Vector3(3.5, 1.5, 2), "lamp"],
]

func _ready() -> void:
	_cam.make_current()
	await get_tree().process_frame
	await get_tree().process_frame
	_capture()

func _process(delta: float) -> void:
	_t += delta
	if _t > 1.5 and _shot < SHOTS.size():
		_t = 0
		_shot += 1
		_capture()
	elif _shot >= SHOTS.size():
		print("[M01_SIMPLE] done")
		get_tree().quit(0)

func _capture() -> void:
	if _shot >= SHOTS.size(): return
	var s = SHOTS[_shot]
	_cam.global_position = s[0]
	_cam.look_at(s[1], Vector3.UP)
	await get_tree().process_frame
	await get_tree().process_frame
	var img = get_viewport().get_texture().get_image()
	var path = "user://screenshots/m01_simple_%s.png" % s[2]
	DirAccess.make_dir_recursive_absolute("user://screenshots")
	img.save_png(path)
	print("SCREENSHOT_SAVED ", path, " ", img.get_size(), " filesize=", img.get_data().size())
