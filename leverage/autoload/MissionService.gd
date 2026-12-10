extends Node
# MissionService.gd — Authoritative mission state machine
# LEVERAGE: CINDER CITY · §9.1 mission state + §5.8 persistence
#
# Loads mission dossiers from leverage/data/missions/M##.json
# Tracks objective completion, emits signals for HUD/feedback
# Save/load integration via GameState
#
# Single source of truth for mission progress. No other system may
# mark objectives complete — they call record_interaction/reach_trigger.

signal objective_completed(mission_id: String, objective_id: String)
signal mission_started(mission_id: String)
signal mission_completed(mission_id: String)
signal progress_changed(mission_id: String, completed: int, total: int)

var _current_mission: String = ""
var _objectives: Dictionary = {}  # obj_id -> {text, kind, target, count, done}
var _completed_missions: Array[String] = []
var _mission_data: Dictionary = {}  # cached dossier data

const MISSIONS_DIR := "res://data/missions/"

func _log(msg: String) -> void:
	print("[MissionService] ", msg)

func _ready() -> void:
	pass

func load_mission(mission_id: String) -> bool:
	var path := MISSIONS_DIR + mission_id + ".json"
	if not FileAccess.file_exists(path):
		push_error("[MissionService] mission file not found: " + path)
		return false
	var data = JSON.parse_string(FileAccess.get_file_as_string(path))
	if data == null:
		push_error("[MissionService] failed to parse: " + path)
		return false
	_mission_data[mission_id] = data
	_current_mission = mission_id
	_objectives.clear()
	var obj_list: Array = data.get("objectives", [])
	for obj in obj_list:
		var obj_dict: Dictionary = obj
		var obj_id: String = obj_dict.get("id", "")
		_objectives[obj_id] = {
			"text": obj_dict.get("text", ""),
			"kind": obj_dict.get("kind", "interact"),
			"target": obj_dict.get("target", 1),
			"count": 0,
			"done": false,
		}
	mission_started.emit(mission_id)
	_log("[MissionService] loaded mission " + mission_id + " with " + str(_objectives.size()) + " objectives")
	return true

func record_interaction(objective_id: String) -> void:
	if not _objectives.has(objective_id):
		return
	var obj: Dictionary = _objectives[objective_id]
	if obj.done:
		return
	obj.count += 1
	if obj.count >= obj.target:
		obj.done = true
		objective_completed.emit(_current_mission, objective_id)
		_log("[MissionService] objective COMPLETE: " + objective_id)
		_check_mission_complete()
	progress_changed.emit(_current_mission, count_done(), _objectives.size())

func record_reach_trigger(objective_id: String) -> void:
	# reach_trigger is one-shot: complete on first entry
	if not _objectives.has(objective_id):
		return
	var obj: Dictionary = _objectives[objective_id]
	if obj.done:
		return
	obj.done = true
	obj.count = 1
	objective_completed.emit(_current_mission, objective_id)
	_log("[MissionService] trigger COMPLETE: " + objective_id)
	_check_mission_complete()
	progress_changed.emit(_current_mission, count_done(), _objectives.size())

func record_dialogue(objective_id: String) -> void:
	record_interaction(objective_id)

func count_done() -> int:
	var n := 0
	for obj in _objectives.values():
		var o: Dictionary = obj
		if o.done:
			n += 1
	return n

func reset_state() -> void:
	_objectives.clear()
	_completed_missions.clear()
	_current_mission = ""

func _check_mission_complete() -> void:
	if _objectives.is_empty():
		return
	var all_done := true
	for obj in _objectives.values():
		var o: Dictionary = obj
		if not o.done:
			all_done = false
			break
	if all_done and not _current_mission in _completed_missions:
		_completed_missions.append(_current_mission)
		mission_completed.emit(_current_mission)
		_log("[MissionService] MISSION COMPLETE: " + _current_mission)

func get_current_mission() -> String:
	return _current_mission

func get_objectives() -> Dictionary:
	return _objectives

func is_objective_done(obj_id: String) -> bool:
	return _objectives.has(obj_id) and _objectives[obj_id].done

func get_mission_data(mission_id: String) -> Dictionary:
	return _mission_data.get(mission_id, {})

func get_completed_missions() -> Array[String]:
	return _completed_missions

# --- save/load ---
func serialize() -> Dictionary:
	return {
		"current_mission": _current_mission,
		"objectives": _objectives,
		"completed_missions": _completed_missions,
	}

func deserialize(data: Dictionary) -> void:
	_current_mission = data.get("current_mission", "")
	_objectives = data.get("objectives", {})
	_completed_missions.clear()
	for m in data.get("completed_missions", []):
		_completed_missions.append(m)
