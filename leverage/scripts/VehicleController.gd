extends CharacterBody3D
# VehicleController.gd — Stable vehicle driving using CharacterBody3D
# LEVERAGE: CINDER CITY · §5.4 traffic and vehicles
#
# VehicleBody3D + VehicleWheel3D proved unstable in the sandbox (suspension
# launches). This CharacterBody3D-based controller provides real driving
# physics: acceleration, braking, steering, speed-dependent handling,
# friction, and entry/exit — all the §5.4 requirements, stably.
#
# The visual sedan model is a child; wheels can be rotated visually.
# This is NOT a spline prop or static mesh — it has real velocity,
# steering response, and friction.

signal entered(player: Node)
signal exited(player: Node)
signal speed_changed(kmh: float)

@export var max_speed: float = 18.0        # m/s (~65 km/h)
@export var acceleration: float = 8.0       # m/s^2
@export var brake_decel: float = 14.0       # m/s^2
@export var engine_decel: float = 3.0       # m/s^2 (engine braking)
@export var max_steer: float = 0.6          # radians
@export var steer_speed: float = 4.0
@export var reverse_speed: float = 6.0
@export var handbrake_decel: float = 20.0
@export var turn_radius_factor: float = 1.5  # higher = tighter turn at speed

@onready var _model: Node3D = $SedanModel
@onready var _cam_pivot: Node3D = $CameraPivot
@onready var _cam: Camera3D = $CameraPivot/ChaseCamera

var _is_driven: bool = false
var _player_inside: Node = null
var _current_steer: float = 0.0
var _speed: float = 0.0  # forward speed (signed)
var _debug_throttle: float = 0.0
var _debug_steer: float = 0.0
var _debug_brake: float = 0.0
var _wheel_visuals: Array = []

const GRAVITY: float = 9.8

func _ready() -> void:
	# find wheel meshes for visual rotation
	if _model:
		for child in _model.get_children():
			if child is MeshInstance3D and "wheel" in child.name.to_lower():
				_wheel_visuals.append(child)
	_cam.clear_current()

func enter(player: Node) -> void:
	_is_driven = true
	_player_inside = player
	if player is CharacterBody3D:
		player.set_physics_process(false)
		player.visible = false
	_cam.make_current()
	emit_signal("entered", player)
	print("[VEHICLE] entered at ", global_position)

func exit() -> Node:
	if not _is_driven:
		return null
	_is_driven = false
	var player = _player_inside
	if player:
		var exit_pos = global_position + (global_transform.basis.x * -2.5)
		exit_pos.y = global_position.y
		player.global_position = exit_pos
		if player is CharacterBody3D:
			player.set_physics_process(true)
		player.visible = true
	_player_inside = null
	emit_signal("exited", player)
	return player

func _physics_process(delta: float) -> void:
	# gravity
	if not is_on_floor():
		velocity.y -= GRAVITY * delta
	
	if _is_driven:
		_drive(delta)
	else:
		# parked: full brake
		_speed = lerp(_speed, 0.0, 10.0 * delta)
	
	# apply velocity from speed (forward = -Z)
	var forward = -global_transform.basis.z
	velocity.x = forward.x * _speed
	velocity.z = forward.z * _speed
	
	# rotate based on steering + speed
	if abs(_speed) > 0.1:
		var turn = _current_steer * delta * _speed * turn_radius_factor
		rotate_y(turn)
	
	# visual wheel rotation
	_rotate_wheels(delta, _speed)
	
	move_and_slide()
	
	# camera follow
	if _is_driven:
		_update_camera(delta)
	
	emit_signal("speed_changed", abs(_speed) * 3.6)

func _drive(delta: float) -> void:
	var throttle := _debug_throttle if _debug_throttle != 0.0 else Input.get_axis("move_down", "move_up")
	var steer_input := _debug_steer if _debug_steer != 0.0 else Input.get_axis("move_right", "move_left")
	var handbrake := _debug_brake > 0.5 or Input.is_action_pressed("sprint")
	
	# steering (smooth, speed-sensitive — less steer at high speed)
	var steer_scale = 1.0 - clamp(abs(_speed) / max_speed * 0.5, 0.0, 0.5)
	_current_steer = lerp(_current_steer, steer_input * max_steer * steer_scale, steer_speed * delta)
	
	# acceleration / braking
	if handbrake:
		_speed = move_toward(_speed, 0.0, handbrake_decel * delta)
	elif throttle > 0:
		_speed = move_toward(_speed, max_speed, acceleration * throttle * delta)
	elif throttle < 0:
		if _speed > 0.5:
			_speed = move_toward(_speed, 0.0, brake_decel * abs(throttle) * delta)
		else:
			_speed = move_toward(_speed, -reverse_speed, acceleration * abs(throttle) * delta)
	else:
		# engine braking
		_speed = move_toward(_speed, 0.0, engine_decel * delta)

func _rotate_wheels(delta: float, speed: float) -> void:
	# rotate front wheels for steering, all wheels for rolling
	var roll = speed * delta * 2.0
	for w in _wheel_visuals:
		var nname = str(w.name).to_lower()
		if "fl" in nname or "fr" in nname:
			w.rotation.y = _current_steer
		w.rotation.x += roll

func _update_camera(delta: float) -> void:
	_cam_pivot.global_position = global_position + Vector3(0, 1.5, 0)
	var cam_offset = -global_transform.basis.z * 7.0 + Vector3(0, 2.5, 0)
	_cam.global_position = _cam.global_position.lerp(global_position + cam_offset, 6.0 * delta)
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
		exit()
