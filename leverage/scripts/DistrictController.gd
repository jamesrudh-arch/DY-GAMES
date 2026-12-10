# DistrictController.gd — generic district scene controller
# LEVERAGE: CINDER CITY · V10.4 R20
#
# Replaces the per-district script pattern with a single configurable
# controller. Each district scene sets export vars (glb path, district id,
# mission interactables) and this script does the rest:
#   - load district GLB
#   - spawn player + wire touch controls
#   - spawn NPCs (civilians + enemies; police reactive to Heat)
#   - spawn a vehicle
#   - place mission interactables with visible hint markers
#   - start the active mission (continue from save)
#   - route objective completion + mission completion + consequences
extends Node3D

@export var district_id: String = "HARBOR_ROW"
@export var district_glb: String = "res://assets/glb/harbor_row_district.glb"
@export var player_spawn_pos: Vector3 = Vector3(0, 0.1, 10)
@export var vehicle_spawn_pos: Vector3 = Vector3(10, 0.5, 0)
@export var mission_interactables: Dictionary = {}   # mission_id -> Array of interactable specs
@export var mission_titles: Dictionary = {}
@export var civilian_waypoints: PackedVector3Array = PackedVector3Array()
@export var enemy_spawns: Array = []   # Array of {pos, mesh, hp, dmg}

const PLAYER_SCENE_PATH := "res://scenes/Player.tscn"

@onready var player_spawn: Node3D = $PlayerSpawn
var player: Node = null
var _branch_shown: bool = false
var _active_mission: String = ""
var _npc_spawner: Node = null

func _ready() -> void:
	var glb := load(district_glb)
	if glb:
		var inst: Node = glb.instantiate()
		add_child(inst)
	var psc := load(PLAYER_SCENE_PATH)
	if psc:
		player = psc.instantiate() as Node
		add_child(player)
		player.global_position = player_spawn.global_position if player_spawn else player_spawn_pos
		# find TouchControls in the instanced UIOverlay
		var tc := _find_touch_controls()
		if tc and tc.has_method("bind_player"): tc.bind_player(player)
		if player.has_method("set_district"): player.set_district(district_id)
	# pick next mission from save
	var save := SaveService.get_state()
	var campaign: Dictionary = save.get("campaign", {})
	var missions_done: Array = campaign.get("completed_missions", [])
	_active_mission = _pick_next_mission(missions_done)
	if _active_mission != "":
		_spawn_interactables(mission_interactables.get(_active_mission, []))
		_position_player_for_mission(_active_mission)
		MissionService.start(_active_mission)
		print("[%s] Active mission: %s" % [district_id, _active_mission])
		Events.notification_shown.emit("%s · %s" % [_active_mission, mission_titles.get(_active_mission, "")])
	Events.mission_completed.connect(_on_mission_complete)
	Events.mission_objective_completed.connect(_on_obj_complete)
	# spawn NPCs + vehicle
	_spawn_npcs()
	_spawn_vehicle()

func _pick_next_mission(done: Array) -> String:
	# find the first mission in this district that's not done
	var district_missions := _district_mission_list()
	for mid in district_missions:
		if not done.has(mid):
			return mid
	return ""

func _district_mission_list() -> Array:
	# derived from mission_interactables keys, sorted
	var keys := mission_interactables.keys()
	keys.sort()
	return keys

func _position_player_for_mission(mid: String) -> void:
	if player == null: return
	# default: stay at spawn; specific positioning can be added per-district
	player.global_position = player_spawn.global_position if player_spawn else player_spawn_pos

func _spawn_interactables(specs: Array) -> void:
	for spec in specs:
		var area := Area3D.new()
		area.name = spec["name"]
		var col := CollisionShape3D.new()
		var box := BoxShape3D.new()
		box.size = Vector3(1.2, 1.6, 1.2)
		col.shape = box
		area.add_child(col)
		var vis := MeshInstance3D.new()
		vis.name = "hint_marker"
		var sphere := SphereMesh.new()
		sphere.radius = 0.18
		sphere.height = 0.36
		vis.mesh = sphere
		var mat := StandardMaterial3D.new()
		mat.emission_enabled = true
		mat.emission_energy_multiplier = 2.0
		match spec["kind"]:
			"interact", "interact_count":
				mat.emission = Color(0.2, 0.9, 0.4)
			"reach_trigger":
				mat.emission = Color(0.3, 0.6, 1.0)
			"dialogue":
				mat.emission = Color(1.0, 0.85, 0.2)
			"combat":
				mat.emission = Color(1.0, 0.2, 0.2)
			_:
				mat.emission = Color(0.8, 0.8, 0.8)
		vis.material_override = mat
		vis.position = Vector3(0, 1.2, 0)
		area.add_child(vis)
		add_child(area)
		area.global_position = spec["pos"]
		area.set_script(load("res://scripts/InteractableProp.gd"))
		area.prompt = spec["prompt"]
		area.objective_id = spec["obj"]
		area.kind = spec["kind"]
		area.on_use_message = spec["msg"]

func _spawn_npcs() -> void:
	_npc_spawner = load("res://scripts/NPCSpawner.gd").new()
	add_child(_npc_spawner)
	# pass district-specific spawn data
	_npc_spawner.setup_for_district(district_id, civilian_waypoints, enemy_spawns)
	print("[%s] NPCs spawned: %s" % [district_id, _npc_spawner.npc_counts()])

func _spawn_vehicle() -> void:
	var vsc := load("res://scenes/Vehicle.tscn")
	if vsc:
		var vehicle: CharacterBody3D = vsc.instantiate()
		vehicle.global_position = vehicle_spawn_pos
		add_child(vehicle)

func _find_touch_controls() -> Node:
	# UIOverlay is instanced as a child; TouchControls is under CanvasLayer.
	for child in get_children():
		if child.name == "UIOverlay":
			var cl := child.get_node_or_null("CanvasLayer")
			if cl:
				return cl.get_node_or_null("TouchControls")
	return null

func _on_obj_complete(mid: String, oid: String) -> void:
	if mid != _active_mission: return

func _on_mission_complete(mid: String) -> void:
	if mid != _active_mission: return
	var st := SaveService.get_state()
	if not st.get("campaign", {}).get("completed_missions", []).has(mid):
		st["campaign"]["completed_missions"].append(mid)
	var next_mid := _next_mission_in_district(mid)
	if next_mid != "":
		st["campaign"]["current_mission"] = next_mid
	SaveService.set_state(st)
	_apply_mission_consequences(mid)
	SaveService.commit("m" + mid.substr(1) + "_complete")
	Events.notification_shown.emit("%s COMPLETE" % mid)
	if next_mid != "":
		Events.notification_shown.emit("%s unlocked" % next_mid)
	else:
		# district arc complete
		Events.notification_shown.emit("%s district arc complete — interlude transition" % district_id)
	# R21: M48 completion triggers the ending selector
	if mid == "M48":
		Events.notification_shown.emit("CAMPAIGN COMPLETE · selecting ending…")
		var selector := load("res://scripts/EndingSelector.gd").new()
		add_child(selector)
		# wait one frame so the completion notification renders, then select
		await get_tree().create_timer(1.5).timeout
		selector.select_and_play()

func _next_mission_in_district(mid: String) -> String:
	var order := _district_mission_list()
	var idx := order.find(mid)
	if idx >= 0 and idx < order.size() - 1:
		return order[idx + 1]
	return ""

func _apply_mission_consequences(mid: String) -> void:
	# Generic: add a debt token. Specific consequences (discipline unlock,
	# boss_defeated, etc.) are handled in mission-specific overrides or
	# via the mission JSON's persistent_consequence field.
	var def := MissionService.definition(mid)
	var consequence: String = def.get("persistent_consequence", "")
	if not consequence.is_empty():
		LedgerService.add_debt_token("%s — %s" % [mid, consequence])
