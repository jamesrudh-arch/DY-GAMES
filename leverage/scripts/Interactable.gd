extends Area3D
class_name Interactable
# Interactable.gd — Base class for all interactive objects
# LEVERAGE: CINDER CITY · §9.1 interaction framework + §4.4 agency/feedback
#
# Subclasses override get_interaction_prompt() and interact(player).
# The PlayerController's InteractionRay detects these via their Area3D collision.
# Mission objectives subscribe to the interacted signal to advance state.

signal interacted(player: Node)

@export var prompt: String = "Interact"
@export var one_shot: bool = false
@export var objective_id: String = ""  # links to mission objective

var _used: bool = false

func get_interaction_prompt() -> String:
	return prompt

func interact(player: Node) -> void:
	if one_shot and _used:
		return
	_used = true
	interacted.emit(player)
	# notify mission system if linked
	if objective_id != "":
		var ms = _get_service("MissionService")
		if ms and ms.has_method("record_interaction"):
			ms.record_interaction(objective_id)

func _get_service(name: String) -> Node:
	var n = get_node_or_null("/root/" + name)
	if n:
		return n
	return null

func reset() -> void:
	_used = false
