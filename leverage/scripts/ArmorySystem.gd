extends Node
# ArmorySystem.gd — Run 16: Armory and equipment
# LEVERAGE: CINDER CITY · Run 16 Armory and equipment
#
# Complete weapon inventory and equipment system:
#   - Weapon inventory and ownership
#   - Weapon categories (MELEE, RANGED)
#   - Weapon selection and equipping
#   - Holstering and unholstering
#   - Weapon switching
#   - Ammunition and reserve ammunition
#   - Reloading and reload interruption
#   - Weapon inspection
#   - Attachments and upgrades
#   - Save persistence and restoration
#   - UI feedback signals

signal weapon_equipped(weapon_id: String)
signal weapon_holstered(weapon_id: String)
signal weapon_switched(from_id: String, to_id: String)
signal ammo_changed(weapon_id: String, current: int, reserve: int)
signal reload_started(weapon_id: String)
signal reload_completed(weapon_id: String)
signal reload_interrupted(weapon_id: String)
signal inventory_changed()

# Weapon categories
enum Category { MELEE, RANGED }

# Weapon definitions (canonical per V10)
const WEAPONS := {
	"fists": {
		"name": "Fists",
		"category": Category.MELEE,
		"discipline": "BRAWLER",
		"damage": 12.0,
		"stamina_cost": 6.0,
		"model_path": "",  # no model, uses Marcus hands
		"anim_prefix": "Unarmed_Melee_Attack",
		"two_handed": false,
		"unlocked": true,
		"restricted": false
	},
	"baton": {
		"name": "Police Baton",
		"category": Category.MELEE,
		"discipline": "WEAPON",
		"damage": 25.0,
		"stamina_cost": 10.0,
		"model_path": "res://assets/models/weapons/baton.glb",
		"anim_prefix": "1H_Melee_Attack",
		"two_handed": false,
		"unlocked": false,
		"restricted": false
	},
	"pipe": {
		"name": "Metal Pipe",
		"category": Category.MELEE,
		"discipline": "WEAPON",
		"damage": 30.0,
		"stamina_cost": 12.0,
		"model_path": "res://assets/models/weapons/pipe.glb",
		"anim_prefix": "1H_Melee_Attack",
		"two_handed": false,
		"unlocked": false,
		"restricted": false
	},
	"knife": {
		"name": "Combat Knife",
		"category": Category.MELEE,
		"discipline": "WEAPON",
		"damage": 20.0,
		"stamina_cost": 8.0,
		"model_path": "res://assets/models/weapons/knife.glb",
		"anim_prefix": "1H_Melee_Attack",
		"two_handed": false,
		"unlocked": false,
		"restricted": false
	},
	"pistol": {
		"name": "Semi-Auto Pistol",
		"category": Category.RANGED,
		"discipline": "WEAPON",
		"damage": 35.0,
		"stamina_cost": 5.0,
		"model_path": "res://assets/models/weapons/pistol.glb",
		"anim_prefix": "1H_Ranged",
		"two_handed": false,
		"unlocked": false,
		"restricted": false,
		"mag_size": 12,
		"reserve_max": 60,
		"reload_time": 1.5
	}
}

# State
var _inventory: Array[String] = ["fists"]  # owned weapons
var _equipped: String = "fists"
var _holstered: String = ""  # weapon in holster (empty if drawn)
var _is_holstered: bool = false
var _ammo: Dictionary = {}  # weapon_id -> {current, reserve}
var _reloading: bool = false
var _reload_timer: float = 0.0
var _reload_interrupt: bool = false
var _inspect_mode: bool = false
var _attachments: Dictionary = {}  # weapon_id -> {attachment_id: true}

func _ready():
	# Initialize ammo for ranged weapons
	for weapon_id in WEAPONS:
		var w = WEAPONS[weapon_id]
		if w.get("category") == Category.RANGED:
			_ammo[weapon_id] = {
				"current": w.get("mag_size", 0),
				"reserve": w.get("reserve_max", 0)
			}
	print("[ARMORY] System ready, inventory: ", _inventory)

func _process(delta: float):
	if _reloading:
		_reload_timer -= delta
		if _reload_interrupt:
			_reloading = false
			_reload_interrupt = false
			reload_interrupted.emit(_equipped)
			print("[ARMORY] Reload interrupted")
		elif _reload_timer <= 0:
			_complete_reload()

# ---------- Inventory ----------
func owns(weapon_id: String) -> bool:
	return _inventory.has(weapon_id)

func acquire(weapon_id: String) -> bool:
	if not WEAPONS.has(weapon_id):
		return false
	if _inventory.has(weapon_id):
		return false
	_inventory.append(weapon_id)
	inventory_changed.emit()
	print("[ARMORY] Acquired: ", weapon_id)
	return true

func get_inventory() -> Array[String]:
	return _inventory

func get_unlocked_weapons() -> Array[String]:
	var result: Array[String] = []
	for w in _inventory:
		if not WEAPONS[w].get("restricted", false):
			result.append(w)
	return result

# ---------- Equipping ----------
func equip(weapon_id: String) -> bool:
	if not _inventory.has(weapon_id):
		print("[ARMORY] Cannot equip ", weapon_id, " — not in inventory")
		return false
	var w = WEAPONS[weapon_id]
	if w.get("restricted", false):
		print("[ARMORY] Cannot equip ", weapon_id, " — restricted")
		return false
	var old = _equipped
	_equipped = weapon_id
	_is_holstered = false
	weapon_equipped.emit(weapon_id)
	if old != weapon_id:
		weapon_switched.emit(old, weapon_id)
	print("[ARMORY] Equipped: ", weapon_id, " (was ", old, ")")
	return true

func get_equipped() -> String:
	return _equipped

func get_equipped_data() -> Dictionary:
	return WEAPONS.get(_equipped, {})

# ---------- Holster ----------
func holster() -> void:
	if _is_holstered or _equipped == "fists":
		return
	_holstered = _equipped
	_is_holstered = true
	weapon_holstered.emit(_holstered)
	print("[ARMORY] Holstered: ", _holstered)

func unholster() -> void:
	if not _is_holstered:
		return
	_is_holstered = false
	weapon_equipped.emit(_holstered)
	print("[ARMORY] Unholstered: ", _holstered)

func is_holstered() -> bool:
	return _is_holstered

func switch_weapon(weapon_id: String) -> bool:
	if not _inventory.has(weapon_id):
		return false
	if _reloading:
		_reload_interrupt = true
	var old = _equipped
	_equipped = weapon_id
	_is_holstered = false
	weapon_switched.emit(old, weapon_id)
	print("[ARMORY] Switched from ", old, " to ", weapon_id)
	return true

func cycle_weapon() -> void:
	if _inventory.size() <= 1:
		return
	var idx = _inventory.find(_equipped)
	idx = (idx + 1) % _inventory.size()
	switch_weapon(_inventory[idx])

# ---------- Ammo ----------
func get_ammo(weapon_id: String) -> Dictionary:
	return _ammo.get(weapon_id, {"current": 0, "reserve": 0})

func can_fire(weapon_id: String = "") -> bool:
	if weapon_id == "":
		weapon_id = _equipped
	var w = WEAPONS.get(weapon_id, {})
	if w.get("category") != Category.RANGED:
		return true  # melee always "can fire"
	var ammo = get_ammo(weapon_id)
	return ammo.get("current", 0) > 0

func consume_ammo(weapon_id: String = "") -> bool:
	if weapon_id == "":
		weapon_id = _equipped
	var w = WEAPONS.get(weapon_id, {})
	if w.get("category") != Category.RANGED:
		return true
	var ammo = _ammo.get(weapon_id, {})
	if ammo.get("current", 0) <= 0:
		return false
	ammo["current"] -= 1
	_ammo[weapon_id] = ammo
	ammo_changed.emit(weapon_id, ammo["current"], ammo.get("reserve", 0))
	return true

func add_ammo(weapon_id: String, amount: int) -> void:
	var w = WEAPONS.get(weapon_id, {})
	if w.get("category") != Category.RANGED:
		return
	var ammo = _ammo.get(weapon_id, {})
	ammo["reserve"] = min(ammo.get("reserve", 0) + amount, w.get("reserve_max", 0))
	_ammo[weapon_id] = ammo
	ammo_changed.emit(weapon_id, ammo.get("current", 0), ammo["reserve"])
	print("[ARMORY] Added ", amount, " ammo for ", weapon_id, " (reserve=", ammo["reserve"], ")")

# ---------- Reload ----------
func start_reload() -> bool:
	var weapon_id = _equipped
	var w = WEAPONS.get(weapon_id, {})
	if w.get("category") != Category.RANGED:
		return false
	var ammo = get_ammo(weapon_id)
	if ammo.get("current", 0) >= w.get("mag_size", 0):
		return false  # already full
	if ammo.get("reserve", 0) <= 0:
		return false  # no reserve ammo
	_reloading = true
	_reload_interrupt = false
	_reload_timer = w.get("reload_time", 1.5)
	reload_started.emit(weapon_id)
	print("[ARMORY] Reload started: ", weapon_id, " (", _reload_timer, "s)")
	return true

func _complete_reload():
	_reloading = false
	var weapon_id = _equipped
	var w = WEAPONS.get(weapon_id, {})
	var ammo = _ammo.get(weapon_id, {})
	var needed = w.get("mag_size", 0) - ammo.get("current", 0)
	var available = ammo.get("reserve", 0)
	var to_load = min(needed, available)
	ammo["current"] += to_load
	ammo["reserve"] -= to_load
	_ammo[weapon_id] = ammo
	ammo_changed.emit(weapon_id, ammo["current"], ammo["reserve"])
	reload_completed.emit(weapon_id)
	print("[ARMORY] Reload completed: ", weapon_id, " (loaded ", to_load, ")")

func interrupt_reload() -> void:
	if _reloading:
		_reload_interrupt = true

func is_reloading() -> bool:
	return _reloading

# ---------- Inspection ----------
func toggle_inspect() -> void:
	_inspect_mode = not _inspect_mode
	print("[ARMORY] Inspect mode: ", _inspect_mode)

func is_inspecting() -> bool:
	return _inspect_mode

# ---------- Attachments/Upgrades ----------
func can_attach(weapon_id: String, attachment_id: String) -> bool:
	return WEAPONS.has(weapon_id)

func attach(weapon_id: String, attachment_id: String) -> bool:
	if not can_attach(weapon_id, attachment_id):
		return false
	if not _attachments.has(weapon_id):
		_attachments[weapon_id] = {}
	_attachments[weapon_id][attachment_id] = true
	print("[ARMORY] Attached ", attachment_id, " to ", weapon_id)
	return true

func get_attachments(weapon_id: String) -> Dictionary:
	return _attachments.get(weapon_id, {})

# ---------- Save/Restore ----------
func save_state() -> Dictionary:
	return {
		"inventory": _inventory.duplicate(),
		"equipped": _equipped,
		"holstered": _holstered,
		"is_holstered": _is_holstered,
		"ammo": _ammo.duplicate(true),
		"attachments": _attachments.duplicate(true)
	}

func load_state(state: Dictionary) -> void:
	_inventory = state.get("inventory", ["fists"])
	_equipped = state.get("equipped", "fists")
	_holstered = state.get("holstered", "")
	_is_holstered = state.get("is_holstered", false)
	_ammo = state.get("ammo", {})
	_attachments = state.get("attachments", {})
	inventory_changed.emit()
	print("[ARMORY] State restored: equipped=", _equipped, " inventory=", _inventory)

# ---------- Query ----------
func get_weapon_count() -> int:
	return _inventory.size()

func get_weapon_info(weapon_id: String) -> Dictionary:
	return WEAPONS.get(weapon_id, {})
