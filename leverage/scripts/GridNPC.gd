extends CharacterBody3D
class_name GridNPC
# GridNPC.gd — NPC that pathfinds using GridNavigator
# LEVERAGE: CINDER CITY · §9.1 navigation + §5.1 NPC foundations
#
# Walks along a grid path to a target. Foundation for full NPC AI.

signal reached_target(position: Vector3)

@export var move_speed: float = 1.5
@export var rotation_speed: float = 8.0
@export var arrival_distance: float = 0.5

var _navigator: Node
var _path: Array[Vector3] = []
var _path_index: int = 0
var _target: Vector3 = Vector3.ZERO
var _has_target: bool = false

func set_navigator(nav: Node) -> void:
	_navigator = nav

func navigate_to(target: Vector3) -> bool:
	if _navigator == null:
		push_error("[GridNPC] no navigator set")
		return false
	_target = target
	_path = _navigator.find_path(global_position, target)
	_path_index = 0
	_has_target = _path.size() > 0
	if _has_target:
		print("[GridNPC] path found: %d waypoints from %s to %s" % [_path.size(), str(global_position.round()), str(target.round())])
	else:
		print("[GridNPC] no path found to ", target)
	return _has_target

func has_target() -> bool:
	return _has_target

func _physics_process(delta: float) -> void:
	if not _has_target or _path_index >= _path.size():
		if _has_target:
			_has_target = false
			emit_signal("reached_target", global_position)
		return
	var next = _path[_path_index]
	var direction = (next - global_position)
	direction.y = 0
	var dist = direction.length()
	if dist < arrival_distance:
		_path_index += 1
		if _path_index >= _path.size():
			_has_target = false
			emit_signal("reached_target", global_position)
			return
		next = _path[_path_index]
		direction = (next - global_position)
		direction.y = 0
	direction = direction.normalized()
	velocity = direction * move_speed
	move_and_slide()
	if direction.length() > 0.1:
		var target_angle = atan2(direction.x, direction.z)
		rotation.y = lerp_angle(rotation.y, target_angle, rotation_speed * delta)
