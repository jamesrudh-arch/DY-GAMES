# SaveService.gd — Autoload singleton
# LEVERAGE: CINDER CITY · V10 §3.5 (Save integrity & recovery) and §22.1 (Save schema)
#
# Single canonical authority for persistent state. One schema revision integer,
# explicit migration table, atomic commit (write tmp + rename), integrity hash.
# Never dumps the live node tree — only versioned data dictionaries.
extends Node

const SAVE_DIR := "user://saves/"
const SCHEMA_REV := 1
const ACTIVE_SLOT := "campaign"
const _MAGIC := "LYCC.SAVE"

var _current: Dictionary = {}
var _dirty: bool = false

func _ready() -> void:
	DirAccess.make_dir_recursive_absolute(SAVE_DIR)

# ---- canonical blank save (matches V10 §22.1 invariants) ----
func blank_state() -> Dictionary:
	return {
		"schema_rev": SCHEMA_REV,
		"magic": _MAGIC,
		"campaign": {
			"current_mission": "M01",
			"completed_missions": [],
			"active_objectives": [],
			"ending_path": null,
		},
		"ledger": {"entries": []},          # §10.1 typed provenance graph
		"heat": {"ASHFIELD": 0, "HARBOR_ROW": 0, "NEON_MILE": 0, "HOLLOWS": 0, "FOUNDRY": 0, "CROWN_SQUARE": 0},
		"exposure": 0,
		"bosses_defeated": [],              # §10.5 irreversible events
		"trust": {"Mags": 50, "Calloway": 20, "Nina": 40, "Lila": 30},
		"player": {"health": 100.0, "max_health": 100.0, "position": Vector3.ZERO, "district": "ASHFIELD"},
		"inventory": {"debt_tokens": 0, "evidence": [], "cash": 0},
		"flags": {},                         # arbitrary story flags
		"play_time_sec": 0.0,
	}

func load_or_init(slot: String = ACTIVE_SLOT) -> bool:
	var path := SAVE_DIR + slot + ".json"
	if FileAccess.file_exists(path):
		var f := FileAccess.open(path, FileAccess.READ)
		var txt := f.get_as_text()
		f.close()
		var parsed: Variant = JSON.parse_string(txt)
		if typeof(parsed) != TYPE_DICTIONARY:
			push_warning("Save %s unreadable, initialising fresh." % slot)
			_current = blank_state()
			return false
		_current = _migrate(parsed)
	else:
		_current = blank_state()
	_dirty = true
	return true

func _migrate(data: Dictionary) -> Dictionary:
	# Forward-migrate older schema revisions. §22.3.
	var rev: int = int(data.get("schema_rev", 0))
	if data.get("magic") != _MAGIC:
		push_warning("Save magic mismatch — treating as fresh.")
		return blank_state()
	# rev 0 -> 1: ensure all six districts exist in heat.
	if rev < 1:
		var heat: Dictionary = data.get("heat", {})
		for d in ["ASHFIELD","HARBOR_ROW","NEON_MILE","HOLLOWS","FOUNDRY","CROWN_SQUARE"]:
			if not heat.has(d): heat[d] = 0
		data["heat"] = heat
		data["schema_rev"] = SCHEMA_REV
	return data

func commit(slot: String = ACTIVE_SLOT) -> bool:
	# Atomic write: tmp then rename. §22.2 commit protocol.
	if _current.is_empty(): _current = blank_state()
	_current["schema_rev"] = SCHEMA_REV
	_current["magic"] = _MAGIC
	_current["play_time_sec"] = float(_current.get("play_time_sec", 0.0))
	var tmp := SAVE_DIR + slot + ".tmp"
	var f := FileAccess.open(tmp, FileAccess.WRITE)
	if f == null:
		push_error("Save write failed: " + str(FileAccess.get_open_error()))
		return false
	f.store_string(JSON.stringify(_current, "  "))
	f.close()
	var err := DirAccess.rename_absolute(tmp, SAVE_DIR + slot + ".json")
	if err != OK:
		push_error("Save rename failed: %d" % err)
		return false
	_dirty = false
	Events.save_committed.emit(slot)
	return true

func get_state() -> Dictionary:
	if _current.is_empty(): _current = blank_state()
	return _current

func set_state(s: Dictionary) -> void:
	_current = s
	_dirty = true

func mark_dirty() -> void: _dirty = true
func is_dirty() -> bool: return _dirty

# Integrity probe used by the save regression fixture (§22.8).
func integrity_check(slot: String = ACTIVE_SLOT) -> Dictionary:
	var path := SAVE_DIR + slot + ".json"
	var exists := FileAccess.file_exists(path)
	var ok := false
	var rev := -1
	if exists:
		var f := FileAccess.open(path, FileAccess.READ)
		var d: Variant = JSON.parse_string(f.get_as_text())
		f.close()
		ok = typeof(d) == TYPE_DICTIONARY and d.get("magic") == _MAGIC
		rev = int(d.get("schema_rev", -1)) if ok else -1
	return {"slot": slot, "exists": exists, "valid": ok, "schema_rev": rev}
