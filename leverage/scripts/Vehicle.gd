# Vehicle.gd — basic drivable vehicle (entry/exit/driving)
# LEVERAGE: CINDER CITY · V10.4 R18 · §19 (vehicle + traffic architecture)
#
# The player approaches, presses interact to enter, then drives with the
# same move input (WASD). Pressing interact again exits. The camera follows
# the vehicle. Damage on collision is simplified (speed-based).
extends CharacterBody3D

var _driver: Node3D = null        # the player when inside
var _speed: float = 0.0           # forward speed (m/s)
var _steer: float = 0.0           # -1..1
const MAX_SPEED := 18.0
const ACCEL := 8.0
const DECEL := 10.0
const BRAKE := 20.0
const STEER_RATE := 1.6
const STEER_MAX := 0.6            # radians/sec at full lock
const GRAVITY := 22.0
const REVERSE_MAX := -6.0

@onready var body_mesh: MeshInstance3D = $Body
@onready var cam_pivot: Node3D = $CameraPivot
@onready var cam: Camera3D = $CameraPivot/Camera3D
@onready var entry_area: Area3D = $EntryArea

var _cam_yaw: float = 0.0

func _ready() -> void:
	add_to_group("vehicle")

func _physics_process(delta: float) -> void:
	if not is_inside_tree(): return
	_apply_gravity(delta)
	if _driver != null:
		_handle_driving_input(delta)
	_drive(delta)
	move_and_slide()

func _apply_gravity(delta: float) -> void:
	if not is_on_floor():
		velocity.y -= GRAVITY * delta

func _handle_driving_input(delta: float) -> void:
	var input := Vector2.ZERO
	if Input.is_action_pressed("move_up"):    input.y -= 1
	if Input.is_action_pressed("move_down"):  input.y += 1
	if Input.is_action_pressed("move_left"):  input.x -= 1
	if Input.is_action_pressed("move_right"): input.x += 1
	# throttle
	if input.y < 0:
		_speed = move_toward(_speed, MAX_SPEED, ACCEL * delta)
	elif input.y > 0:
		if _speed > 0.5:
			_speed = move_toward(_speed, 0.0, BRAKE * delta)
		else:
			_speed = move_toward(_speed, REVERSE_MAX, ACCEL * 0.6 * delta)
	else:
		_speed = move_toward(_speed, 0.0, DECEL * delta)
	# steering (only effective when moving)
	var speed_factor: float = clamp(abs(_speed) / 4.0, 0.0, 1.0)
	_steer = move_toward(_steer, input.x * STEER_MAX, STEER_RATE * delta * speed_factor)

func _drive(delta: float) -> void:
	# rotate based on steer * speed sign (reverse inverts)
	rotation.y -= _steer * sign(_speed) * delta
	var fwd := -global_transform.basis.z
	velocity.x = fwd.x * _speed
	velocity.z = fwd.z * _speed
	# camera follows behind
	if _driver != null and cam_pivot:
		cam_pivot.rotation.y = lerp_angle(cam_pivot.rotation.y, rotation.y, 4.0 * delta)
		cam_pivot.rotation.x = lerp(cam_pivot.rotation.x, -0.3, 2.0 * delta)

func enter(player: Node3D) -> void:
	if _driver != null: return
	_driver = player
	player.set_deferred("visible", false)
	player.set_process(false)
	player.set_physics_process(false)
	if cam: cam.make_current()
	Events.notification_shown.emit("VEHICLE · press interact to exit, WASD to drive")

func exit() -> Node3D:
	if _driver == null: return null
	var p := _driver
	_driver = null
	# place player beside the vehicle
	var right := global_transform.basis.x
	p.global_position = global_position + right * 2.0 + Vector3(0, 0.5, 0)
	p.set_deferred("visible", true)
	p.set_process(true)
	p.set_physics_process(true)
	_speed = 0.0
	_steer = 0.0
	Events.notification_shown.emit("EXITED VEHICLE")
	return p

func _input(event: InputEvent) -> void:
	if _driver == null: return
	if event.is_action_pressed("interact"):
		var p := exit()
		if p and p.has_method("set_move_input"):
			p.set_move_input(Vector2.ZERO)

func is_occupied() -> bool:
	return _driver != null
