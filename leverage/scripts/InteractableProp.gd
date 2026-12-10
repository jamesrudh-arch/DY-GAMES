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

var _count_hits: int = 0
func _register_count_hit() -> void:
	_count_hits += 1
	var def := MissionService.definition(MissionService.active_id())
	for o in def.get("objectives", []):
		if o.get("id") == objective_id and _count_hits >= int(o.get("count", 1)):
			MissionService.complete_objective(objective_id)
			return

func reset() -> void:
	_used = false
	_count_hits = 0
