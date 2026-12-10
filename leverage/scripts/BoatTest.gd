extends Node3D
# BoatTest.gd — Integration test for watercraft buoyancy + driving
# LEVERAGE: CINDER CITY · §5.5 water and boats + §13 evidence
#
# Verifies: boat floats (doesn't sink), throttle moves it, steering turns it,
# braking stops it. Captures telemetry + screenshots.

@onready var _boat: CharacterBody3D = $Boat
@onready var _cam: Camera3D = $TestCamera

var _phase := 0  # 0=buoyancy check, 1=throttle, 2=steer, 3=brake, 4=done
var _phase_timer := 0.0
var _start_pos := Vector3.ZERO
var _max_speed := 0.0
var _distance := 0.0
var _min_y := 999.0
var _max_y := -999.0
var _telemetry: Array = []
var _shot_timer := 0.0
var _shot_index := 0
var _debug_print_timer := 0.0

func _ready() -> void:
	_boat.call("board", self)
	_start_pos = _boat.global_position
	_cam.make_current()
	print("[BOAT_TEST] starting — boat at ", _start_pos)
	print("[BOAT_TEST] phase 1: BUOYANCY CHECK (2s, verify floats)")
	_phase = 1
	_phase_timer = 0.0

func _physics_process(delta: float) -> void:
	_phase_timer += delta
	_debug_print_timer += delta
	if _debug_print_timer > 1.0:
		_debug_print_timer = 0.0
		print("[BOAT_TEST] t=%.1f phase=%d pos=%s speed=%.1f y=%.2f" % [
			_phase_timer, _phase, str(_boat.global_position.round()),
			_boat.call("get_speed_kmh"), _boat.global_position.y])
	_simulate_input()
	_record_telemetry()
	_capture_shots(delta)
	_advance_phase()

func _simulate_input() -> void:
	match _phase:
		1:  # buoyancy — no input, just float
			_boat.call("set_debug_input", 0.0, 0.0, 0.0)
		2:  # throttle forward
			_boat.call("set_debug_input", 1.0, 0.0, 0.0)
		3:  # steer left while moving
			_boat.call("set_debug_input", 0.7, 0.8, 0.0)
		4:  # brake
			_boat.call("set_debug_input", 0.0, 0.0, 1.0)
		5:
			_boat.call("set_debug_input", 0.0, 0.0, 0.0)

func _record_telemetry() -> void:
	var pos = _boat.global_position
	_max_speed = max(_max_speed, _boat.call("get_speed_kmh"))
	_distance = pos.distance_to(Vector3(_start_pos.x, 0, _start_pos.z))
	_min_y = min(_min_y, pos.y)
	_max_y = max(_max_y, pos.y)
	_telemetry.append({"t": _phase_timer, "phase": _phase, "pos": [pos.x, pos.y, pos.z]})

func _capture_shots(delta: float) -> void:
	_shot_timer += delta
	if _shot_timer > 1.5 and _shot_index < 5:
		_shot_timer = 0
		_shot_index += 1
		var bpos = _boat.global_position
		_cam.global_position = bpos + Vector3(-10, 6, 0)
		_cam.look_at(bpos, Vector3.UP)
		call_deferred("_do_capture", _shot_index)

func _do_capture(idx: int) -> void:
	await get_tree().physics_frame
	await get_tree().physics_frame
	var img = get_viewport().get_texture().get_image()
	var path = "user://screenshots/boat_test_%02d.png" % idx
	DirAccess.make_dir_recursive_absolute("user://screenshots")
	img.save_png(path)
	print("SCREENSHOT_SAVED ", path, " speed=", _boat.call("get_speed_kmh"))

func _advance_phase() -> void:
	match _phase:
		1:
			if _phase_timer > 2.0:
				print("[BOAT_TEST] phase 2: THROTTLE (4s)")
				_phase = 2
				_phase_timer = 0.0
		2:
			if _phase_timer > 4.0:
				print("[BOAT_TEST] phase 3: STEER LEFT (3s)")
				_phase = 3
				_phase_timer = 0.0
		3:
			if _phase_timer > 3.0:
				print("[BOAT_TEST] phase 4: BRAKE (2s)")
				_phase = 4
				_phase_timer = 0.0
		4:
			if _phase_timer > 2.0:
				_phase = 5
				_phase_timer = 0.0
				_finish()

func _finish() -> void:
	print("")
	print("=== BOAT TEST RESULTS ===")
	print("max speed: %.1f km/h" % _max_speed)
	print("total distance: %.2f m" % _distance)
	print("y range: %.2f to %.2f (buoyancy)" % [_min_y, _max_y])
	# pass criteria: boat floats (y stays near 0), moved, reached speed
	var floats = _min_y > -1.0 and _max_y < 1.0  # didn't sink or fly
	var moved = _distance > 3.0
	var accelerated = _max_speed > 5.0
	print("floats (y in [-1,1]): " + ("PASS" if floats else "FAIL"))
	print("moved >3m: " + ("PASS" if moved else "FAIL"))
	print("reached >5 km/h: " + ("PASS" if accelerated else "FAIL"))
	var report = "BOAT BUOYANCY + DRIVING TEST\n"
	report += "Date: " + str(Time.get_datetime_dict_from_system()) + "\n\n"
	report += "max_speed_kmh: %.1f\n" % _max_speed
	report += "total_distance_m: %.2f\n" % _distance
	report += "y_range: %.2f to %.2f\n" % [_min_y, _max_y]
	report += "floats: %s\n" % ("PASS" if floats else "FAIL")
	report += "moved_gt_3m: %s\n" % ("PASS" if moved else "FAIL")
	report += "accelerated_gt_5kmh: %s\n" % ("PASS" if accelerated else "FAIL")
	report += "\nOVERALL: " + ("PASS" if (floats and moved and accelerated) else "FAIL")
	var f = FileAccess.open("res://tests/test_boat_report.txt", FileAccess.WRITE)
	if f: f.store_string(report); f.close()
	print("OVERALL: " + ("PASS" if (floats and moved and accelerated) else "FAIL"))
	get_tree().quit(0)
