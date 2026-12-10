extends CharacterBody3D
# PlayerController.gd — Core playable architecture: Marcus player controller
# LEVERAGE: CINDER CITY · §9.1 core playable architecture + §4.4 agency/feedback
#
# A real third-person player controller:
#   - WASD/arrows movement relative to camera
#   - Mouse look (desktop) + virtual joystick ready (mobile)
#   - Gravity + floor collision
#   - Interaction raycast (forward-facing, finds Interactable nodes)
#   - Smooth rotation toward movement direction
#   - Sprint (Shift) + walk toggle
#   - Emits signals for HUD/mission systems

signal interacted_with(node: Node, prompt: String)
signal interaction_prompt_changed(prompt: String)
signal moved(position: Vector3)

@export var walk_speed: float = 3.5
@export var sprint_speed: float = 6.0
@export var rotation_speed: float = 12.0
@export var camera_distance: float = 4.5
@export var camera_height: float = 2.2
@export var camera_lerp: float = 8.0
@export var mouse_sensitivity: float = 0.003
@export var interaction_range: float = 2.5

var _camera_yaw: float = 0.0
var _camera_pitch: float = -0.3
var _current_interactable: Node = null
var _sprinting: bool = false
var _spring_arm: SpringArm3D
var _model: Node3D
var _interaction_ray: RayCast3D

const GRAVITY: float = 9.8

func _ready() -> void:
	# Find child nodes
	_spring_arm = $SpringArm3D
	_model = $Model
	_interaction_ray = $InteractionRay
	if _spring_arm:
		_spring_arm.spring_length = camera_distance
		_spring_arm.position = Vector3(0, camera_height, 0)
	if _interaction_ray:
		_interaction_ray.target_position = Vector3.FORWARD * interaction_range
	# capture mouse on desktop
	if not OS.has_feature("mobile"):
		Input.mouse_mode = Input.MOUSE_MODE_CAPTURED

func _physics_process(delta: float) -> void:
	_apply_gravity(delta)
	_handle_movement(delta)
	_handle_camera(delta)
	_update_interaction()
	move_and_slide()
	emit_signal("moved", global_position)

func _apply_gravity(delta: float) -> void:
	if not is_on_floor():
		velocity.y -= GRAVITY * delta

func _handle_movement(delta: float) -> void:
	var input_dir := Input.get_vector("move_left", "move_right", "move_up", "move_down")
	var direction := Vector3.ZERO
	# camera-relative movement
	var cam_basis := _spring_arm.global_transform.basis if _spring_arm else global_transform.basis
	var forward := -cam_basis.z
	forward.y = 0
	forward = forward.normalized()
	var right := cam_basis.x
	right.y = 0
	right = right.normalized()
	direction = (forward * -input_dir.y + right * input_dir.x)
	
	_sprinting = Input.is_action_pressed("sprint") and input_dir.y < 0
	var speed := sprint_speed if _sprinting else walk_speed
	
	if direction.length() > 0.1:
		direction = direction.normalized() * speed
		# rotate model toward movement
		var target_angle := atan2(direction.x, direction.z)
		if _model:
			_model.rotation.y = lerp_angle(_model.rotation.y, target_angle, rotation_speed * delta)
	
	velocity.x = direction.x
	velocity.z = direction.z

func _handle_camera(delta: float) -> void:
	if not _spring_arm: return
	_spring_arm.rotation.x = _camera_pitch
	_spring_arm.rotation.y = _camera_yaw
	# spring arm follows player
	_spring_arm.global_position = global_position + Vector3(0, camera_height, 0)

func _update_interaction() -> void:
	if not _interaction_ray: return
	_interaction_ray.global_rotation = _spring_arm.global_rotation if _spring_arm else global_rotation
	_interaction_ray.force_raycast_update()
	var collider := _interaction_ray.get_collider()
	var new_interactable: Node = null
	var prompt := ""
	if collider:
		# walk up to find an Interactable ancestor
		var node = collider
		while node:
			if node.has_method("get_interaction_prompt"):
				new_interactable = node
				prompt = node.get_interaction_prompt()
				break
			node = node.get_parent()
	if new_interactable != _current_interactable:
		_current_interactable = new_interactable
		emit_signal("interaction_prompt_changed", prompt if new_interactable else "")

func _input(event: InputEvent) -> void:
	# mouse look (desktop)
	if event is InputEventMouseMotion and Input.mouse_mode == Input.MOUSE_MODE_CAPTURED:
		_camera_yaw -= event.relative.x * mouse_sensitivity
		_camera_pitch = clamp(_camera_pitch - event.relative.y * mouse_sensitivity, -1.2, 0.2)
	# touch look (mobile) — handled by VirtualJoystick node, calls set_camera_delta()
	if event.is_action_pressed("interact") and _current_interactable:
		_current_interactable.interact(self)
		emit_signal("interacted_with", _current_interactable, _current_interactable.get_interaction_prompt())

# Called by mobile virtual-look joystick
func set_camera_delta(dx: float, dy: float) -> void:
	_camera_yaw -= dx * mouse_sensitivity * 60.0
	_camera_pitch = clamp(_camera_pitch - dy * mouse_sensitivity * 60.0, -1.2, 0.2)

func get_current_interactable() -> Node:
	return _current_interactable
