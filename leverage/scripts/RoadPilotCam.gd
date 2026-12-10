extends Camera3D
# RoadPilotCam.gd — orbits the road pilot and captures screenshots for evidence

var _t := 0.0
var _shot_index := 0
var _shot_timer := 0.0
const SHOT_INTERVAL := 1.5
const MAX_SHOTS := 6

func _ready() -> void:
	# wait for first frame, then start capturing
	await get_tree().process_frame
	_capture("close")

func _process(delta: float) -> void:
	_t += delta
	_shot_timer += delta
	# orbit camera to show road from multiple angles
	var a = _t * 0.2
	var radius = 14.0
	var height = 6.0 + sin(_t * 0.3) * 2.0
	global_position = Vector3(sin(a) * radius, height, cos(a) * radius)
	look_at(Vector3(0, 0, 0), Vector3.UP)
	# capture at intervals
	if _shot_timer >= SHOT_INTERVAL and _shot_index < MAX_SHOTS:
		_shot_timer = 0.0
		_capture("orbit_%02d" % _shot_index)
		_shot_index += 1
	elif _shot_index >= MAX_SHOTS:
		print("[ROAD_PILOT] capture complete, ", MAX_SHOTS, " shots")
		get_tree().quit(0)

func _capture(label: String) -> void:
	var img := get_viewport().get_texture().get_image()
	var dir := "user://screenshots"
	DirAccess.make_dir_recursive_absolute(dir)
	var path := "%s/road_pilot_%s.png" % [dir, label]
	img.save_png(path)
	print("SCREENSHOT_SAVED ", path, " ", img.get_size())
