extends NavigationAgent3D
# NavNPC.gd — NPC that pathfinds using NavigationServer3D
# LEVERAGE: CINDER CITY · §9.1 navigation + §5.1 NPC population tiers
#
# A simple navigation-using NPC: set a target, it pathfinds and walks there.
# This proves the NavigationServer3D + navmesh works.
# Foundation for full NPC AI (perception, schedules, reactions) next.

signal reached_target(position: Vector3)

@export var move_speed: float = 1.5
@export var rotation_speed: float = 8.0
@export var arrival_distance: float = 0.8

var _target: Vector3 = Vector3.ZERO
var _has_target: bool = false
var _parent: CharacterBody3D

func _ready() -> void:
	_parent = get_parent() as CharacterBody3D
	if _parent == null:
		push_error("[NavNPC] parent must be CharacterBody3D")
	path_desired_distance = 0.5
	target_desired_distance = arrival_distance

func set_target(pos: Vector3) -> void:
	_target = pos
	_has_target = true
	target_position = _target

func clear_target() -> void:
	_has_target = false

func has_target() -> bool:
	return _has_target

func _physics_process(delta: float) -> void:
	if not _has_target or _parent == null:
		return
	if is_navigation_finished():
		_has_target = false
		emit_signal("reached_target", _parent.global_position)
		return
	var next_pos = get_next_path_position()
	var direction = (next_pos - _parent.global_position)
	direction.y = 0
	direction = direction.normalized()
	# move
	_parent.velocity = direction * move_speed
	_parent.move_and_slide()
	# rotate toward movement
	if direction.length() > 0.1:
		var target_angle = atan2(direction.x, direction.z)
		_parent.rotation.y = lerp_angle(_parent.rotation.y, target_angle, rotation_speed * delta)
