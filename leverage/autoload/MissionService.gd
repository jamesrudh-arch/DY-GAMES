# MissionService.gd — Autoload singleton
# LEVERAGE: CINDER CITY · V10 §4 (Mission runtime: objective graphs, branch records,
# triggers, checkpoints, validator) and §4.1 MissionDefinition contract.
#
# Missions are data-driven. Each MissionDefinition has an objective graph with
# explicit transition rules, branch records, and a validator that must pass
# before the mission is marked READY (§4.5). State is separate from scene
# topology (§3.4) and persisted through SaveService.
extends Node

var _defs: Dictionary = {}          # mission_id -> MissionDefinition (Dictionary)
var _active: String = ""            # current mission_id
var _completed_objectives: Dictionary = {}  # mission_id -> Array[String]
var _branch_records: Dictionary = {}        # mission_id -> Dictionary of choices

func _ready() -> void:
	_load_all_definitions()
	_load_progress_from_save()

func _load_all_definitions() -> void:
	var dir := DirAccess.open("res://data/missions/")
	if dir == null: return
	dir.list_dir_begin()
	var fn := dir.get_next()
	while fn != "":
		if fn.ends_with(".json"):
			var f := FileAccess.open("res://data/missions/" + fn, FileAccess.READ)
			if f:
				var d: Variant = JSON.parse_string(f.get_as_text())
				f.close()
				if typeof(d) == TYPE_DICTIONARY and validate(d) == OK:
					_defs[d["id"]] = d
		fn = dir.get_next()

func _load_progress_from_save() -> void:
	var st: Dictionary = SaveService.get_state().get("campaign", {})
	_completed_objectives.clear()
	for m in st.get("completed_missions", []):
		_completed_objectives[m] = ["__MISSION_COMPLETE__"]
	for m in st.get("active_objectives", []):
		if not _completed_objectives.has(m):
			_completed_objectives[m] = []
	_active = str(st.get("current_mission", "M01"))

# --- Validator (§4.5 / §4.7 graph validation) ---
func validate(d: Dictionary) -> int:
	# Returns OK or an error code. Checks mandatory fields + objective graph.
	if not d.has("id"): return ERR_INVALID_PARAMETER
	if not d.has("title"): return ERR_INVALID_PARAMETER
	if not d.has("objectives") or not (d["objectives"] is Array): return ERR_INVALID_PARAMETER
	if d["objectives"].is_empty(): return ERR_INVALID_DATA
	var ids := {}
	for o in d["objectives"]:
		if not (o is Dictionary) or not o.has("id"): return ERR_INVALID_DATA
		if ids.has(o["id"]): return ERR_DUPLICATE_SYMBOL
		ids[o["id"]] = true
	# There must be exactly one entry objective.
	var entries := 0
	for o in d["objectives"]:
		if not o.get("requires", []).size() > 0: entries += 1
	if entries != 1: return ERR_CYCLIC_LINK
	return OK

func definition(id: String) -> Dictionary: return _defs.get(id, {})
func all_definitions() -> Dictionary: return _defs
func active_id() -> String: return _active

func start(mission_id: String) -> bool:
	if not _defs.has(mission_id):
		push_error("Unknown mission: " + mission_id); return false
	_active = mission_id
	_completed_objectives[mission_id] = []
	var st := SaveService.get_state()
	st["campaign"]["current_mission"] = mission_id
	SaveService.commit()
	Events.mission_started.emit(mission_id)
	return true

func complete_objective(objective_id: String) -> void:
	if not _defs.has(_active): return
	if not _completed_objectives.has(_active):
		_completed_objectives[_active] = []
	var arr: Array = _completed_objectives[_active]
	if arr.has(objective_id): return
	arr.append(objective_id)
	Events.mission_objective_completed.emit(_active, objective_id)
	_check_mission_complete()

func fail_objective(objective_id: String) -> void:
	Events.mission_objective_failed.emit(_active, objective_id)

func record_choice(key: String, value: String) -> void:
	if not _branch_records.has(_active):
		_branch_records[_active] = {}
	var br: Dictionary = _branch_records[_active]
	br[key] = value

func choice(key: String) -> String:
	return str(_branch_records.get(_active, {}).get(key, ""))

func _check_mission_complete() -> void:
	var def: Dictionary = _defs[_active]
	var done: Array = _completed_objectives[_active]
	var required: Array = def.get("required_objectives", [])
	if required.is_empty():
		# default: all objectives are required
		required = []
		for o in def["objectives"]:
			required.append(o["id"])
	for r in required:
		if not done.has(r): return
	# Mission complete.
	var st := SaveService.get_state()
	if not st["campaign"]["completed_missions"].has(_active):
		st["campaign"]["completed_missions"].append(_active)
	SaveService.commit()
	Events.mission_completed.emit(_active)

func is_mission_complete(id: String) -> bool:
	var st := SaveService.get_state()
	return st["campaign"]["completed_missions"].has(id)

func completed_objectives(id: String) -> Array:
	return _completed_objectives.get(id, [])

# §10.5 — boss defeat writes an irreversible event.
func defeat_boss(boss_id: String) -> void:
	var st := SaveService.get_state()
	if not st["bosses_defeated"].has(boss_id):
		st["bosses_defeated"].append(boss_id)
		SaveService.commit()
	Events.boss_defeated.emit(boss_id)
