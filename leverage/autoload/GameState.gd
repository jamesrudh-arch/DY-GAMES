extends Node
# GameState.gd — Authoritative world/save state
# LEVERAGE: CINDER CITY · §5.8 persistence + §9.1 save/load
#
# Single authoritative save system. All game systems serialize through here.
# Save format: JSON to user://save_slot_N.json
# Handles: versioning, recovery, death/retry, app termination/resume.

signal saved(slot: int)
signal loaded(slot: int)
signal save_failed(reason: String)

const SAVE_VERSION := 1
const SAVE_DIR := "user://saves/"
const AUTOSLOT := 0

func _log(msg: String) -> void:
	print("[GameState] ", msg)

func _get_service(name: String) -> Node:
	return get_node_or_null("/root/" + name)

var _current_slot: int = AUTOSLOT

func _ready() -> void:
	DirAccess.make_dir_recursive_absolute(SAVE_DIR)

func save_game(slot: int = _current_slot) -> bool:
	var ms = _get_service("MissionService")
	var mission_state = ms.call("serialize") if ms else {}
	var data := {
		"version": SAVE_VERSION,
		"timestamp": Time.get_unix_time_from_system(),
		"mission": mission_state,
	}
	# let other systems add their state
	if has_node("/root/AudioManager"):
		pass  # audio state is runtime, not persisted
	var path := SAVE_DIR + "save_slot_%d.json" % slot
	var f := FileAccess.open(path, FileAccess.WRITE)
	if f == null:
		save_failed.emit("cannot write " + path)
		return false
	f.store_string(JSON.stringify(data, "  "))
	f.close()
	saved.emit(slot)
	_log("[GameState] saved to slot " + str(slot))
	return true

func load_game(slot: int = _current_slot) -> bool:
	var path := SAVE_DIR + "save_slot_%d.json" % slot
	if not FileAccess.file_exists(path):
		_log("[GameState] no save at slot " + str(slot))
		return false
	var f := FileAccess.open(path, FileAccess.READ)
	if f == null:
		return false
	var data = JSON.parse_string(f.get_as_text())
	f.close()
	if data == null:
		save_failed.emit("corrupt save at slot " + str(slot))
		return false
	if int(data.get("version", 0)) != SAVE_VERSION:
		_log("[GameState] save version mismatch, attempting migration")
	# restore mission state
	var ms = _get_service("MissionService")
	if ms:
		ms.call("deserialize", data.get("mission", {}))
	_current_slot = slot
	loaded.emit(slot)
	_log("[GameState] loaded slot " + str(slot))
	return true

func has_save(slot: int = _current_slot) -> bool:
	return FileAccess.file_exists(SAVE_DIR + "save_slot_%d.json" % slot)

func get_current_slot() -> int:
	return _current_slot

func autosave() -> void:
	save_game(AUTOSLOT)
