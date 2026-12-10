extends Node3D
# AshfieldDistrictRender.gd — render Ashfield district from multiple angles

@onready var _cam: Camera3D = $Camera3D
var _t := 0.0
var _shot := 0
const SHOTS := [
	[Vector3(25, 18, 25), Vector3(0, 1, 0), "overview"],
	[Vector3(0, 8, 15), Vector3(0, 2, 0), "street_view"],
	[Vector3(-15, 6, 12), Vector3(-12, 3, 8), "warehouse_area"],
	[Vector3(15, 6, 12), Vector3(14, 3, 8), "diner_workshop"],
	[Vector3(25, 5, 8), Vector3(22, 3, 0), "tannery"],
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
		print("[ASHFIELD] done")
		get_tree().quit(0)

func _capture() -> void:
	if _shot >= SHOTS.size(): return
	var s = SHOTS[_shot]
	_cam.global_position = s[0]
	_cam.look_at(s[1], Vector3.UP)
	await get_tree().process_frame
	await get_tree().process_frame
	var img = get_viewport().get_texture().get_image()
	var path = "user://screenshots/ashfield_%s.png" % s[2]
	DirAccess.make_dir_recursive_absolute("user://screenshots")
	img.save_png(path)
	print("SCREENSHOT_SAVED ", path, " ", img.get_size())
