extends Camera3D
# ThirdPersonCamera.gd — Run 14: Third-person camera with collision avoidance
# LEVERAGE: CINDER CITY · Run 14 Camera, traversal and interaction
#
# Features:
#   - Smooth follow behind player
#   - Collision avoidance (camera doesn't clip walls)
#   - Touch-camera coexistence (virtual stick input)
#   - Mouse look (desktop)
#   - Target framing (aim mode)
#   - Obstruction checks via raycast

signal camera_moved(position: Vector3)
signal aim_mode_changed(active: bool)

@export var target: NodePath = ""  # player node to follow
@export var follow_distance: float = 4.5
@export var follow_height: float = 2.0
@export var rotation_speed: float = 8.0
@export var collision_margin: float = 0.3
@export var min_distance: float = 1.5
@export var max_distance: float = 6.0
@export var aim_distance: float = 1.8
@export var aim_height: float = 1.5

var _target_node: Node3D = null
var _yaw: float = 0.0  # horizontal angle
var _pitch: float = -0.3  # vertical angle (slightly looking down)
var _current_distance: float = 4.5
var _aim_mode: bool = false
var _touch_look: Vector2 = Vector2.ZERO  # input from virtual stick

# Collision
var _ray: RayCast3D = null

func _ready() -> void:
	if target != NodePath(""):
		_target_node = get_node_or_null(target)
	if not _target_node:
		# Try to find player in parent
		var parent = get_parent()
		if parent:
			_target_node = parent.get_node_or_null("Player")
	if _target_node:
		print("[CAMERA] Following: ", _target_node.name)

	# Setup collision ray
	_ray = RayCast3D.new()
	_ray.enabled = true
	_ray.collision_mask = 1  # world collision
	add_child(_ray)

func set_target(node: Node3D) -> void:
	_target_node = node
	print("[CAMERA] Target set: ", node.name)

func set_touch_look(delta: Vector2) -> void:
	_touch_look = delta

func set_aim_mode(active: bool) -> void:
	_aim_mode = active
	aim_mode_changed.emit(active)
	print("[CAMERA] Aim mode: ", active)

func _process(delta: float) -> void:
	if not _target_node:
		return

	# Apply touch look
	_yaw += _touch_look.x * delta * rotation_speed
	_pitch = clamp(_pitch + _touch_look.y * delta * rotation_speed, -1.2, 0.3)

	# Mouse look (desktop)
	if Input.is_action_pressed("camera_left"):
		_yaw += delta * rotation_speed
	if Input.is_action_pressed("camera_right"):
		_yaw -= delta * rotation_speed
	if Input.is_action_pressed("camera_up"):
		_pitch = clamp(_pitch + delta * rotation_speed, -1.2, 0.3)
	if Input.is_action_pressed("camera_down"):
		_pitch = clamp(_pitch - delta * rotation_speed, -1.2, 0.3)

	# Determine target distance based on mode
	var target_dist = aim_distance if _aim_mode else follow_distance
	var target_height = aim_height if _aim_mode else follow_height
	_current_distance = lerp(_current_distance, target_dist, delta * 5.0)

	# Calculate desired camera position
	var offset = Vector3.ZERO
	offset.x = sin(_yaw) * cos(_pitch) * _current_distance
	offset.y = target_height + sin(-_pitch) * _current_distance
	offset.z = cos(_yaw) * cos(_pitch) * _current_distance

	var desired_pos = _target_node.global_transform.origin + offset

	# Collision avoidance: raycast from target to desired position
	var target_pos = _target_node.global_transform.origin + Vector3(0, target_height * 0.5, 0)
	var direction = (desired_pos - target_pos).normalized()
	var distance = target_pos.distance_to(desired_pos)

	_ray.global_transform.origin = target_pos
	_ray.target_position = direction * distance

	_ray.force_raycast_update()
	if _ray.is_colliding():
		var hit_point = _ray.get_collision_point()
		var safe_distance = target_pos.distance_to(hit_point) - collision_margin
		safe_distance = max(safe_distance, min_distance)
		desired_pos = target_pos + direction * safe_distance

	# Smooth position
	global_transform.origin = global_transform.origin.lerp(desired_pos, delta * 10.0)

	# Look at target
	var look_target = _target_node.global_transform.origin + Vector3(0, target_height * 0.5, 0)
	look_at(look_target)

	camera_moved.emit(global_transform.origin)

func get_yaw() -> float:
	return _yaw

func get_forward_direction() -> Vector3:
	# Camera forward (excluding Y for movement)
	return Vector3(sin(_yaw), 0, cos(_yaw)).normalized()

func get_right_direction() -> Vector3:
	return Vector3(cos(_yaw), 0, -sin(_yaw)).normalized()
