extends CharacterBody3D
# WatercraftController.gd — Boat buoyancy + driving
# LEVERAGE: CINDER CITY · §5.5 water and boats
#
# CharacterBody3D-based boat controller (stable, like the vehicle).
# Buoyancy: boat floats at water level (y=0), bobs with wave motion.
# Throttle: accelerates forward. Steering: turns (rate scales with speed).
# Boarding/disembarking: same enter/exit pattern as vehicle.

signal boarded(player: Node)
signal disembarked(player: Node)
signal speed_changed(kmh: float)

@export var max_speed: float = 12.0       # m/s (~43 km/h, boat speed)
@export var acceleration: float = 4.0      # m/s^2 (slower than car)
@export var brake_decel: float = 6.0
@export var max_steer: float = 0.4
@export var steer_speed: float = 2.0
@export var buoyancy_force: float = 9.8    # counteracts gravity at waterline
@export var bob_amplitude: float = 0.08    # wave bob
@export var bob_frequency: float = 1.2
@export var water_level: float = 0.0

@onready var _model: Node3D = $BoatModel
@onready var _cam_pivot: Node3D = $CameraPivot
@onready var _cam: Camera3D = $CameraPivot/ChaseCamera

var _is_driven: bool = false
var _player_inside: Node = null
var _current_steer: float = 0.0
var _speed: float = 0.0
var _debug_throttle: float = 0.0
var _debug_steer: float = 0.0
var _debug_brake: float = 0.0
var _bob_t: float = 0.0
const GRAVITY: float = 9.8

func _ready() -> void:
	_cam.clear_current()

func board(player: Node) -> void:
	_is_driven = true
	_player_inside = player
	if player is CharacterBody3D:
		player.set_physics_process(false)
		player.visible = false
	_cam.make_current()
	emit_signal("boarded", player)
	print("[BOAT] boarded at ", global_position)

func disembark() -> Node:
	if not _is_driven:
		return null
	_is_driven = false
	var player = _player_inside
	if player:
		var exit_pos = global_position + (global_transform.basis.x * 2.5)
		exit_pos.y = water_level + 0.5
		player.global_position = exit_pos
		if player is CharacterBody3D:
			player.set_physics_process(true)
		player.visible = true
	_player_inside = null
	emit_signal("disembarked", player)
	return player

func _physics_process(delta: float) -> void:
	_bob_t += delta
	# buoyancy: if at/below water level, float (no gravity sink)
	var target_y = water_level + sin(_bob_t * bob_frequency) * bob_amplitude
	if global_position.y < target_y + 0.5:
		# floating — gently move to target y
		velocity.y = (target_y - global_position.y) * 5.0
	else:
		velocity.y -= GRAVITY * delta
	
	if _is_driven:
		_drive(delta)
	else:
		_speed = lerp(_speed, 0.0, 2.0 * delta)  # water drag
	
	# apply forward velocity
	var forward = -global_transform.basis.z
	velocity.x = forward.x * _speed
	velocity.z = forward.z * _speed
	
	# steering (rate scales with speed — boat needs forward motion to turn)
	if abs(_speed) > 0.3:
		var turn = _current_steer * delta * _speed * 0.8
		rotate_y(turn)
	
	move_and_slide()
	
	if _is_driven:
		_update_camera(delta)
	
	emit_signal("speed_changed", abs(_speed) * 3.6)

func _drive(delta: float) -> void:
	var throttle := _debug_throttle if _debug_throttle != 0.0 else Input.get_axis("move_down", "move_up")
	var steer_input := _debug_steer if _debug_steer != 0.0 else Input.get_axis("move_right", "move_left")
	var brake_in := _debug_brake
	
	# steering (less effective at very low speed — boat needs water flow)
	var steer_scale = clamp(abs(_speed) / 2.0, 0.1, 1.0)
	_current_steer = lerp(_current_steer, steer_input * max_steer * steer_scale, steer_speed * delta)
	
	if brake_in > 0.5:
		_speed = move_toward(_speed, 0.0, brake_decel * delta)
	elif throttle > 0:
		_speed = move_toward(_speed, max_speed, acceleration * throttle * delta)
	elif throttle < 0:
		if _speed > 0.5:
			_speed = move_toward(_speed, 0.0, brake_decel * abs(throttle) * delta)
		else:
			_speed = move_toward(_speed, -max_speed * 0.4, acceleration * abs(throttle) * delta)
	else:
		# water drag (natural deceleration)
		_speed = move_toward(_speed, 0.0, 1.5 * delta)

func _update_camera(delta: float) -> void:
	_cam_pivot.global_position = global_position + Vector3(0, 2.0, 0)
	var cam_offset = -global_transform.basis.z * 8.0 + Vector3(0, 3.0, 0)
	_cam.global_position = _cam.global_position.lerp(global_position + cam_offset, 5.0 * delta)
	_cam.look_at(global_position + Vector3(0, 1.0, 0), Vector3.UP)

func set_debug_input(throttle: float, steer: float, brake_val: float = 0.0) -> void:
	_debug_throttle = throttle
	_debug_steer = steer
	_debug_brake = brake_val

func get_speed_kmh() -> float:
	return abs(_speed) * 3.6

func is_driven() -> bool:
	return _is_driven

func _input(event: InputEvent) -> void:
	if _is_driven and event.is_action_pressed("skip"):
		disembark()
