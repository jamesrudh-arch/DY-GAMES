# NPCSpawner.gd — populates a district with runtime NPCs
# LEVERAGE: CINDER CITY · V10.4 R17 · §14 NPC perception, §15 police, §20 combat
#
# Spawns civilians (wander waypoints), enemies (patrol near mission hotspots),
# and police (reactive: spawned when district Heat crosses threshold).
# Used by district controllers (Ashfield.gd, etc.).
extends Node

const NPC_SCENE := preload("res://scenes/NPC.tscn")
const KAYKIT_GLBS := {
	"Barbarian": "res://assets/glb/npc/Barbarian.glb",
	"Knight":   "res://assets/glb/npc/Knight.glb",
	"Mage":     "res://assets/glb/npc/Mage.glb",
	"Rogue":    "res://assets/glb/npc/Rogue.glb",
	"Rogue_Hooded": "res://assets/glb/npc/Rogue_Hooded.glb",
}

# Ashfield civilian waypoints (street-level wander points)
const ASHFIELD_CIVILIAN_WAYPOINTS := [
	Vector3(-20, 0.1, 0), Vector3(0, 0.1, 0), Vector3(20, 0.1, 0),
	Vector3(0, 0.1, 20), Vector3(0, 0.1, -20), Vector3(-40, 0.1, 0),
	Vector3(40, 0.1, 0), Vector3(15, 0.1, -15), Vector3(-15, 0.1, 15),
]

# Ashfield enemy spawn points (near tannery + depot — Knuckles' territory)
const ASHFIELD_ENEMY_SPAWNS := [
	{"pos": Vector3(33, 0.1, 28), "mesh": "Rogue_Hooded", "hp": 60.0, "dmg": 10.0},
	{"pos": Vector3(37, 0.1, 32), "mesh": "Rogue",        "hp": 55.0, "dmg": 9.0},
	{"pos": Vector3(-13, 0.1, -8), "mesh": "Barbarian",   "hp": 70.0, "dmg": 12.0},
]

var _civilians: Array = []
var _enemies: Array = []
var _police: Array = []
var _heat_check_timer: float = 0.0
var _district: String = "ASHFIELD"

func setup(district: String) -> void:
	_district = district
	# civilians and enemies spawn immediately; police are reactive
	_spawn_civilians()
	_spawn_enemies()
	Events.heat_changed.connect(_on_heat_changed)

func setup_for_district(district: String, wps: PackedVector3Array, enemies: Array) -> void:
	_district = district
	# use provided waypoints + enemy spawns (generic path for non-Ashfield districts)
	if wps.is_empty():
		wps = _default_waypoints_for(district)
	if enemies.is_empty():
		enemies = _default_enemies_for(district)
	_spawn_civilians_at(wps)
	_spawn_enemies_from(enemies)
	Events.heat_changed.connect(_on_heat_changed)

func _default_waypoints_for(district: String) -> PackedVector3Array:
	# generic street-level waypoints for any district
	return PackedVector3Array([
		Vector3(-20, 0.1, 0), Vector3(0, 0.1, 0), Vector3(20, 0.1, 0),
		Vector3(0, 0.1, 20), Vector3(0, 0.1, -20), Vector3(-15, 0.1, 15),
		Vector3(15, 0.1, -15), Vector3(15, 0.1, 15),
	])

func _default_enemies_for(district: String) -> Array:
	# 2-3 generic enemies near the district's mission hotspot
	return [
		{"pos": Vector3(15, 0.1, -15), "mesh": "Rogue_Hooded", "hp": 60.0, "dmg": 10.0},
		{"pos": Vector3(-15, 0.1, 15), "mesh": "Barbarian", "hp": 70.0, "dmg": 12.0},
	]

func _spawn_civilians_at(wps: PackedVector3Array) -> void:
	var n := 5
	for i in range(n):
		var npc: CharacterBody3D = NPC_SCENE.instantiate()
		npc.profile = 0   # CIVILIAN
		npc.max_health = 30.0
		npc.move_speed = 1.2
		npc.flee_speed = 4.0
		npc.npc_mesh_path = KAYKIT_GLBS.values()[i % KAYKIT_GLBS.size()]
		var subset := PackedVector3Array()
		for j in range(4):
			subset.append(wps[(i * 2 + j) % wps.size()])
		npc.waypoints = subset
		npc.global_position = wps[i % wps.size()]
		get_parent().add_child(npc)
		_civilians.append(npc)

func _spawn_enemies_from(enemies: Array) -> void:
	for spec in enemies:
		var npc: CharacterBody3D = NPC_SCENE.instantiate()
		npc.profile = 1   # ENEMY
		npc.max_health = spec.get("hp", 60.0)
		npc.attack_damage = spec.get("dmg", 10.0)
		npc.move_speed = 1.4
		npc.chase_speed = 3.0
		npc.sight_range = 14.0
		npc.npc_mesh_path = KAYKIT_GLBS.get(spec.get("mesh", "Rogue"), KAYKIT_GLBS["Rogue"])
		var wps := PackedVector3Array([spec["pos"], spec["pos"] + Vector3(3, 0, 3)])
		npc.waypoints = wps
		npc.global_position = spec["pos"]
		get_parent().add_child(npc)
		_enemies.append(npc)

func _spawn_civilians() -> void:
	var n := 6
	for i in range(n):
		var npc: CharacterBody3D = NPC_SCENE.instantiate()
		npc.profile = 0   # NPC.Profile.CIVILIAN
		npc.max_health = 30.0
		npc.move_speed = 1.2
		npc.flee_speed = 4.0
		npc.npc_mesh_path = KAYKIT_GLBS.values()[i % KAYKIT_GLBS.size()]
		# distribute civilians along waypoints with per-NPC subset
		var wps := PackedVector3Array()
		for j in range(4):
			wps.append(ASHFIELD_CIVILIAN_WAYPOINTS[(i * 2 + j) % ASHFIELD_CIVILIAN_WAYPOINTS.size()])
		npc.waypoints = wps
		npc.global_position = ASHFIELD_CIVILIAN_WAYPOINTS[i % ASHFIELD_CIVILIAN_WAYPOINTS.size()]
		get_parent().add_child(npc)
		_civilians.append(npc)

func _spawn_enemies() -> void:
	for spec in ASHFIELD_ENEMY_SPAWNS:
		var npc: CharacterBody3D = NPC_SCENE.instantiate()
		npc.profile = 1   # NPC.Profile.ENEMY
		npc.max_health = spec["hp"]
		npc.attack_damage = spec["dmg"]
		npc.move_speed = 1.4
		npc.chase_speed = 3.0
		npc.sight_range = 14.0
		npc.npc_mesh_path = KAYKIT_GLBS[spec["mesh"]]
		# patrol between spawn and a nearby point
		var wps := PackedVector3Array([spec["pos"], spec["pos"] + Vector3(3, 0, 3)])
		npc.waypoints = wps
		npc.global_position = spec["pos"]
		get_parent().add_child(npc)
		_enemies.append(npc)

func _on_heat_changed(district: String, value: int) -> void:
	if district != _district: return
	# Spawn police when Heat crosses 20; add more at 40, 60.
	if value >= 20 and _police.size() < 1:
		_spawn_police(1)
	if value >= 40 and _police.size() < 2:
		_spawn_police(1)
	if value >= 60 and _police.size() < 3:
		_spawn_police(1)

func _spawn_police(count: int) -> void:
	for i in range(count):
		var npc: CharacterBody3D = NPC_SCENE.instantiate()
		npc.profile = 2   # NPC.Profile.POLICE
		npc.max_health = 80.0
		npc.attack_damage = 12.0
		npc.chase_speed = 3.5
		npc.sight_range = 18.0
		npc.sight_fov_deg = 140.0   # police have wider awareness
		npc.npc_mesh_path = KAYKIT_GLBS["Knight"]
		# spawn at district edge (entrance to Ashfield main street)
		npc.global_position = Vector3(-50 + i * 4, 0.1, 0)
		get_parent().add_child(npc)
		_police.append(npc)
		Events.notification_shown.emit("POLICE RESPONSE · %s Heat %d" % [_district, HeatService.heat(_district)])

func _process(delta: float) -> void:
	# periodic Heat re-check (in case signals were missed)
	_heat_check_timer += delta
	if _heat_check_timer >= 3.0:
		_heat_check_timer = 0.0
		_on_heat_changed(_district, HeatService.heat(_district))

func npc_counts() -> Dictionary:
	return {"civilians": _civilians.size(), "enemies": _enemies.size(), "police": _police.size()}
