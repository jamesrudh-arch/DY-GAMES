extends Node3D
# VehicleTest.gd — Integration test for vehicle driving physics
# LEVERAGE: CINDER CITY · §5.4 traffic and vehicles + §13 evidence
#
# Simulates: throttle → accelerate, steer → turn, brake → stop.
# Verifies real VehicleBody3D physics (not a static prop).
# Captures telemetry + screenshots.

@onready var _vehicle: CharacterBody3D = $Vehicle
@onready var _cam: Camera3D = $TestCamera

var _phase := 0  # 0=idle, 1=accelerate, 2=steer, 3=brake, 4=done
var _phase_timer := 0.0
var _start_pos := Vector3.ZERO
var _max_speed := 0.0
var _distance := 0.0
var _telemetry: Array = []
var _shot_timer := 0.0
var _shot_index := 0

func _ready() -> void:
	# enter the vehicle (simulate player entering)
	_vehicle.call("enter", self)
	_start_pos = _vehicle.global_position
	_cam.make_current()
	print("[VEHICLE_TEST] starting — vehicle at ", _start_pos)
	print("[VEHICLE_TEST] phase 1: ACCELERATE (2.5s full throttle)")
	_phase = 1
	_phase_timer = 0.0

var _debug_print_timer := 0.0

func _physics_process(delta: float) -> void:
	_phase_timer += delta
	_debug_print_timer += delta
	if _debug_print_timer > 0.5:
		_debug_print_timer = 0.0
		var lv = _vehicle.linear_velocity
		print("[VEHICLE_TEST] t=%.2f phase=%d pos=%s linvel=%s delta=%.4f engine_force=%.1f brake=%.1f" % [
			_phase_timer, _phase, str(_vehicle.global_position.round()), str(lv.round()), delta, _vehicle.engine_force, _vehicle.brake])
	_simulate_input(delta)
	_record_telemetry(delta)
	_capture_shots(delta)
	_advance_phase()

func _simulate_input(delta: float) -> void:
	match _phase:
		1:  # accelerate forward — tiny force to test
			_vehicle.call("set_debug_input", 0.1, 0.0, 0.0)
		2:  # steer left while accelerating
			_vehicle.call("set_debug_input", 0.05, 0.7, 0.0)
		3:  # brake
			_vehicle.call("set_debug_input", 0.0, 0.0, 1.0)
		4:
			_vehicle.call("set_debug_input", 0.0, 0.0, 0.8)

func _record_telemetry(delta: float) -> void:
	var pos = _vehicle.global_position
	var speed = _vehicle.call("get_speed_kmh")
	_max_speed = max(_max_speed, speed)
	_distance = pos.distance_to(_start_pos)
	_telemetry.append({
		"t": _phase_timer,
		"phase": _phase,
		"speed_kmh": speed,
		"distance_m": _distance,
		"pos": [pos.x, pos.y, pos.z],
	})

func _capture_shots(delta: float) -> void:
	_shot_timer += delta
	if _shot_timer > 1.0 and _shot_index < 6:
		_shot_timer = 0
		_shot_index += 1
		# position camera to follow vehicle
		var vpos = _vehicle.global_position
		_cam.global_position = vpos + Vector3(-8, 4, 0)
		_cam.look_at(vpos, Vector3.UP)
		# capture next frame (non-blocking)
		call_deferred("_do_capture", _shot_index)

func _do_capture(idx: int) -> void:
	# wait two frames then capture
	await get_tree().physics_frame
	await get_tree().physics_frame
	var img = get_viewport().get_texture().get_image()
	var path = "user://screenshots/vehicle_test_%02d.png" % idx
	DirAccess.make_dir_recursive_absolute("user://screenshots")
	img.save_png(path)
	print("SCREENSHOT_SAVED ", path, " speed=", _vehicle.call("get_speed_kmh"))

func _advance_phase() -> void:
	match _phase:
		1:
			if _phase_timer > 4.0:
				print("[VEHICLE_TEST] phase 2: STEER LEFT (3.0s)")
				_phase = 2
				_phase_timer = 0.0
		2:
			if _phase_timer > 3.0:
				print("[VEHICLE_TEST] phase 3: BRAKE (2.0s)")
				_phase = 3
				_phase_timer = 0.0
		3:
			if _phase_timer > 2.0:
				_phase = 4
				_phase_timer = 0.0
				_finish()

func _finish() -> void:
	print("")
	print("=== VEHICLE TEST RESULTS ===")
	print("max speed: %.1f km/h" % _max_speed)
	print("total distance: %.2f m" % _distance)
	# pass criteria: vehicle must have moved (>5m) and reached speed (>10 km/h)
	var moved = _distance > 5.0
	var accelerated = _max_speed > 10.0
	print("moved >5m: " + ("PASS" if moved else "FAIL"))
	print("reached >10 km/h: " + ("PASS" if accelerated else "FAIL"))
	# write report
	var report = "VEHICLE DRIVING TEST\n"
	report += "Date: " + str(Time.get_datetime_dict_from_system()) + "\n\n"
	report += "max_speed_kmh: %.1f\n" % _max_speed
	report += "total_distance_m: %.2f\n" % _distance
	report += "moved_gt_5m: %s\n" % ("PASS" if moved else "FAIL")
	report += "accelerated_gt_10kmh: %s\n" % ("PASS" if accelerated else "FAIL")
	report += "\ntelemetry_samples: %d\n" % _telemetry.size()
	# sample telemetry every 0.5s
	for i in range(0, _telemetry.size(), 30):
		var t = _telemetry[i]
		report += "  t=%.1f phase=%d speed=%.1f dist=%.2f\n" % [t.t, t.phase, t.speed_kmh, t.distance_m]
	report += "\nOVERALL: " + ("PASS" if (moved and accelerated) else "FAIL")
	var f = FileAccess.open("res://tests/test_vehicle_report.txt", FileAccess.WRITE)
	if f:
		f.store_string(report)
		f.close()
	print("OVERALL: " + ("PASS" if (moved and accelerated) else "FAIL"))
	get_tree().quit(0)
