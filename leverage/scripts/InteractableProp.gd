# InteractableProp.gd — generic interaction target
# LEVERAGE: CINDER CITY · M01 investigation objects (drawers, window latch,
# phone charger, footprints, delivery receipt) and any world interactable.
# Drives the MissionService objective system via objective_id + kind.
extends Area3D
class_name InteractableProp

@export var prompt: String = "Interact"
@export var objective_id: String = ""        # M01 objective this satisfies
@export var kind: String = "interact"        # interact | interact_count | reach_trigger | dialogue
@export var one_shot: bool = true
@export var dialogue_key: String = ""        # for kind=dialogue
@export var on_use_message: String = ""

var _used: bool = false
# Shared count across all props with the same objective_id (for interact_count).
# Keyed by objective_id so multiple props contributing to one objective share a counter.
static var _shared_counts: Dictionary = {}

signal used(by: Node)

func interact(by: Node) -> void:
	if one_shot and _used: return
	_used = true
	used.emit(by)
	if not on_use_message.is_empty():
		Events.notification_shown.emit(on_use_message)
	if not objective_id.is_empty():
		# count-based objectives need multiple hits; we record one hit here.
		if kind == "interact_count":
			_register_count_hit()
		else:
			MissionService.complete_objective(objective_id)
	if not dialogue_key.is_empty():
		Events.dialogue_line.emit("", dialogue_key)

func _register_count_hit() -> void:
	# Shared counter across all props with this objective_id.
	_shared_counts[objective_id] = int(_shared_counts.get(objective_id, 0)) + 1
	var def := MissionService.definition(MissionService.active_id())
	for o in def.get("objectives", []):
		if o.get("id") == objective_id and _shared_counts[objective_id] >= int(o.get("count", 1)):
			MissionService.complete_objective(objective_id)
			return

func reset() -> void:
	_used = false
	_shared_counts.erase(objective_id)
