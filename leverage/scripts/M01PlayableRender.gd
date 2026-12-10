extends Node3D
# M01PlayableRender.gd — render M01 playable scene with direct camera
# Uses a standalone Camera3D (not the player's spring arm) to avoid collision snap.

@onready var _player: CharacterBody3D = $Player
@onready var _cam: Camera3D = $RenderCamera

var _t := 0.0
var _shot := 0
const SHOTS := [
	[Vector3(6, 4, 6), Vector3(0, 1, 0), "warehouse_player_overview"],
	[Vector3(3, 2, 3), Vector3(-3.5, 1, -2.5), "player_facing_drawers"],
	[Vector3(0, 2, 5), Vector3(0, 1, -2), "player_near_door"],
	[Vector3(5, 2, 1), Vector3(3.5, 1.5, 2), "player_near_lamp"],
]

func _ready() -> void:
	_player.global_position = Vector3(0, 1, 1)
	# disable the player's spring-arm camera so RenderCamera is the only camera
	var player_cam = _player.get_node_or_null("SpringArm3D/Camera3D")
	if player_cam:
		player_cam.clear_current()
	# make the render camera current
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
		print("[M01_RENDER] done")
		get_tree().quit(0)

func _capture() -> void:
	if _shot >= SHOTS.size(): return
	var s = SHOTS[_shot]
	_cam.global_position = s[0]
	_cam.look_at(s[1], Vector3.UP)
	await get_tree().process_frame
	await get_tree().process_frame
	var img = get_viewport().get_texture().get_image()
	var path = "user://screenshots/m01_playable_%s.png" % s[2]
	DirAccess.make_dir_recursive_absolute("user://screenshots")
	img.save_png(path)
	print("SCREENSHOT_SAVED ", path, " ", img.get_size())
