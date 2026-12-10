# Ashfield.gd — Ashfield district scene controller
# LEVERAGE: CINDER CITY · V10.4 R16 · Ashfield district · M01–M08
#
# Loads the R16 Ashfield district GLB (5 mission locations + filler +
# street lights + vegetation), spawns the player, places mission
# interactables at coordinates matching build_ashfield_district.py,
# starts the active mission, and routes branch decisions.
extends Node3D

const PLAYER_SCENE_PATH := "res://scenes/Player.tscn"
const ASHFIELD_GLB := "res://assets/glb/ashfield_district.glb"

# ---- District coordinates (match build_ashfield_district.py) ----
# Warehouse home (M01/M03):    (-30, -30)
# Calloway's depot (M02):      (-15, -10)
# Mags's workshop (M02/M04):   (  5, -25)
# Ashfield diner (M05):        ( 25, -10)
# Old tannery (M06/M07/M08):   ( 35,  30)

# M01 interactable placement — inside warehouse home + Mags's workshop
# Matches M01.json required_objectives: enter_warehouse, search_room (count=3),
# inspect_window, yard_footprints, phone_call, question_mags, question_calloway
const INTERACTABLES_M01 := [
	{"name":"m01_warehouse_door",  "pos":Vector3(-28, 0.1, -25),   "obj":"obj_enter_warehouse",   "kind":"reach_trigger", "prompt":"Enter the warehouse home", "msg":"You step inside. The room is stripped. Theo is gone."},
	{"name":"i_drawer_unit",       "pos":Vector3(-31, 0.6, -29),   "obj":"obj_search_room",       "kind":"interact_count", "prompt":"Search the drawers", "msg":"Drawer pulled out. Theo's notes are gone."},
	{"name":"i_clothing_pile",     "pos":Vector3(-29, 0.15, -29),  "obj":"obj_search_room",       "kind":"interact_count", "prompt":"Search the clothing", "msg":"Theo's jacket. Still warm from the dryer."},
	{"name":"i_phone_charger_search","pos":Vector3(-30, 1.05, -29.5),"obj":"obj_search_room",     "kind":"interact_count", "prompt":"Search around the phone charger", "msg":"A receipt under the charger. Calloway's name."},
	{"name":"i_window_latch",      "pos":Vector3(-30, 2.7, -25.8), "obj":"obj_inspect_window",   "kind":"interact",       "prompt":"Inspect the window latch", "msg":"Pry marks on the latch. Someone forced this from outside."},
	{"name":"i_yard_footprints",   "pos":Vector3(-33, 0.1, -33),   "obj":"obj_yard_footprints",  "kind":"interact",       "prompt":"Examine the footprints", "msg":"Two sets of prints leading to the window. Then gone."},
	{"name":"i_phone_charger",     "pos":Vector3(-30, 1.05, -29.5),"obj":"obj_phone_call",       "kind":"interact",       "prompt":"Answer the phone", "msg":"Unknown caller: 'Theo is alive. Don't make this harder.'"},
	{"name":"i_delivery_receipt",  "pos":Vector3(-29, 0.9, -28),   "obj":"obj_question_calloway","kind":"interact",       "prompt":"Read the delivery receipt", "msg":"A collection address. Calloway's name."},
	{"name":"i_mags_workshop",     "pos":Vector3(5, 0.1, -25),     "obj":"obj_question_mags",    "kind":"dialogue",       "prompt":"Question Mags at her workshop", "msg":"Mags: 'I saw a van two nights back. No plates. Calloway runs deliveries for someone bigger.'"},
]

# M02 interactable placement — alley + depot + Mags's workshop
const INTERACTABLES_M02 := [
	{"name":"m02_back_door",      "pos":Vector3(-30, 1.0, -25),  "obj":"obj_leave_warehouse",    "kind":"reach_trigger", "prompt":"Leave via the back door",   "msg":"You step into the alley behind the warehouse."},
	{"name":"m02_depot_gate",     "pos":Vector3(-15, 0.0, -7),  "obj":"obj_follow_receipt",     "kind":"reach_trigger", "prompt":"Approach Calloway's depot", "msg":"The depot address on the receipt matches. You hear voices."},
	{"name":"m02_peek_window",    "pos":Vector3(-15, 2.0, -7),  "obj":"obj_observe_collection", "kind":"interact",      "prompt":"Observe through the depot window", "msg":"Two of Knuckles' men. A shopkeeper against the wall. 'Pay or we break the second knee.'"},
	{"name":"m02_thug_a",         "pos":Vector3(-13, 0.0, -10), "obj":"obj_identify_thugs",     "kind":"interact_count","prompt":"Identify Thug A",            "msg":"Sleeve tattoo: a knuckle-duster. 'Knuckles says hi.'"},
	{"name":"m02_thug_b",         "pos":Vector3(-12, 0.0, -8),  "obj":"obj_identify_thugs",     "kind":"interact_count","prompt":"Identify Thug B",            "msg":"Scar from his ear to his jaw. Knuckles Dunne's named collector."},
	{"name":"m02_mags_workshop",  "pos":Vector3(5, 0.0, -25),   "obj":"obj_witness_mags",       "kind":"interact",      "prompt":"Watch Mags's workshop door", "msg":"Mags steps out: 'Hey! That's my neighbor you're shaking down.' The thugs turn."},
	{"name":"m02_decision_point", "pos":Vector3(0, 0.0, -15),   "obj":"obj_decide_intervention","kind":"dialogue",     "prompt":"Choose: intervene openly, or stay hidden and learn the route", "msg":"The thugs close on Mags. You have one move."},
	{"name":"m02_aftermath_mags", "pos":Vector3(5, 0.0, -25),   "obj":"obj_aftermath",          "kind":"dialogue",     "prompt":"Talk to Mags after",        "msg":"Mags: 'I owe you. Don't make a habit of it.' She nods you toward the next address."},
]

# M03 interactable placement — warehouse home, boiler in back room
const INTERACTABLES_M03 := [
	{"name":"m03_warehouse_return","pos":Vector3(-30, 0.1, -28), "obj":"obj_return_warehouse",    "kind":"reach_trigger", "prompt":"Return to the warehouse home", "msg":"The room is as you left it. But Theo's notes mentioned a boiler."},
	{"name":"m03_find_boiler",     "pos":Vector3(-33, 1.2, -32), "obj":"obj_find_boiler",         "kind":"interact",      "prompt":"Find the boiler in the back room", "msg":"An old boiler, bolted to the wall. Behind it: a gap."},
	{"name":"m03_pry_boiler",      "pos":Vector3(-33, 1.2, -32), "obj":"obj_pry_boiler",          "kind":"interact",      "prompt":"Pry the boiler aside (needs crowbar)", "msg":"The crowbar bites. The boiler swings out. A hollow behind the wall."},
	{"name":"m03_retrieve_cache",  "pos":Vector3(-33, 0.5, -32.5),"obj":"obj_retrieve_cache",     "kind":"interact",      "prompt":"Retrieve Theo's cache",      "msg":"A ledger scrap. Theo's handwriting: 'If you're reading this, I'm already gone. Follow the addresses.'"},
	{"name":"m03_get_crowbar",     "pos":Vector3(5, 0.5, -24),   "obj":"obj_get_crowbar",         "kind":"interact",      "prompt":"Ask Mags for a crowbar",     "msg":"Mags: 'Take it. And take this — a name. Pratt. He counts Knuckles' money.'"},
]

# M04 interactable placement — Mags's workshop alarm + backstreets
const INTERACTABLES_M04 := [
	{"name":"m04_alarm_call",      "pos":Vector3(-30, 1.5, -28), "obj":"obj_hear_alarm",          "kind":"dialogue",      "prompt":"Hear the workshop alarm over Open Line", "msg":"Open Line: Mags — 'They're here. Booth 4. Pratt knows. Hurry—' The line cuts."},
	{"name":"m04_run_workshop",    "pos":Vector3(5, 0.1, -25),   "obj":"obj_run_to_workshop",     "kind":"reach_trigger", "prompt":"Run to Mags's workshop (90s timer)", "msg":"The workshop door is open. Glass on the floor."},
	{"name":"m04_find_mags",       "pos":Vector3(6, 0.5, -24),   "obj":"obj_find_mags_wounded",   "kind":"interact",      "prompt":"Find Mags inside, wounded", "msg":"Mags, behind the workbench. Bleeding. 'They wanted Pratt's name. I didn't give it.'"},
	{"name":"m04_first_aid",       "pos":Vector3(5, 0.5, -23),   "obj":"obj_administer_first_aid", "kind":"interact",      "prompt":"Administer first aid",       "msg":"You bandage Mags. She'll live. She grabs your arm: 'Pratt. The diner. Booth 4. Go.'"},
]

# M05 interactable placement — Ashfield diner, booth 4
const INTERACTABLES_M05 := [
	{"name":"m05_calloway_call",   "pos":Vector3(5, 1.5, -24),   "obj":"obj_calloway_call",       "kind":"dialogue",      "prompt":"Receive Calloway's call",    "msg":"Calloway, scared: 'Pratt's at the diner. Booth 4. He'll count for you. But hurry — Knuckles knows.'"},
	{"name":"m05_walk_diner",      "pos":Vector3(25, 0.1, -10),  "obj":"obj_walk_to_diner",       "kind":"reach_trigger", "prompt":"Walk to the Ashfield diner", "msg":"The diner sign buzzes neon. Through the glass: a thin man in booth 4, counting bills."},
	{"name":"m05_find_booth4",     "pos":Vector3(24, 0.5, -11),  "obj":"obj_find_booth_4",        "kind":"interact",      "prompt":"Find booth 4 — Pratt",       "msg":"Pratt. He doesn't look up. 'Sit. You want Knuckles' arithmetic. Everyone does.'"},
	{"name":"m05_pratt_terms",     "pos":Vector3(24, 0.8, -11),  "obj":"obj_hear_terms",          "kind":"dialogue",      "prompt":"Hear Pratt's terms",         "msg":"'Knuckles will see you at the tannery. East edge. Bring nothing. He counts for you, or he counts against you.'"},
]

# M06 interactable placement — old tannery, east edge
const INTERACTABLES_M06 := [
	{"name":"m06_approach_tannery","pos":Vector3(35, 0.1, 22),   "obj":"obj_approach_tannery",    "kind":"reach_trigger", "prompt":"Approach the tannery (cautious entry)", "msg":"The tannery looms at the east edge. The smell of old leather and new fear."},
	{"name":"m06_meet_knuckles",   "pos":Vector3(35, 0.1, 30),   "obj":"obj_meet_knuckles",       "kind":"dialogue",      "prompt":"Meet Knuckles Dunne inside", "msg":"Knuckles, in a chair like a throne. 'You counted. Good. Now my turn.'"},
	{"name":"m06_arithmetic",      "pos":Vector3(35, 1.0, 30),   "obj":"obj_arithmetic_speech",   "kind":"dialogue",      "prompt":"Hear Knuckles' 'arithmetic' speech", "msg":"'Debt is a number. Numbers go up, numbers come down. You are a number now, Marcus.'"},
	{"name":"m06_unlock_kickboxing","pos":Vector3(35, 1.0, 30),  "obj":"obj_unlock_kickboxing",   "kind":"interact",      "prompt":"Knuckles demonstrates Kickboxing — discipline unlocked", "msg":"Knuckles shows you the kickboxing stance. DISCIPLINE UNLOCKED: KICKBOXING."},
]

# M07 interactable placement — tannery basement
const INTERACTABLES_M07 := [
	{"name":"m07_knuckles_message","pos":Vector3(35, 1.5, 30),   "obj":"obj_knuckles_message",    "kind":"dialogue",      "prompt":"Receive Knuckles' Open Line message", "msg":"Knuckles: 'Basement. Now. You owe a debt of blood.'"},
	{"name":"m07_return_basement", "pos":Vector3(37, 0.1, 28),   "obj":"obj_return_basement",     "kind":"reach_trigger", "prompt":"Return to the tannery basement", "msg":"The trapdoor. Below: a bare bulb, a chair, a man tied to it."},
	{"name":"m07_find_diego",      "pos":Vector3(37, 0.45, 27),  "obj":"obj_find_diego",          "kind":"interact",      "prompt":"Find Diego tied to a chair", "msg":"Diego. Beat half to death. 'They said you'd come. They said to make you choose.'"},
	{"name":"m07_decision",        "pos":Vector3(37, 1.0, 28),   "obj":"obj_decide_spare",        "kind":"dialogue",      "prompt":"DECIDE: spare Diego (Stealth token) or execute (Heat +3, Cornered Fury path)", "msg":"Diego: 'I collected for Knuckles. I'm sorry. But I'll never stop. You know what you have to do.'"},
]

# M08 interactable placement — tannery main floor (arena, boss fight)
const INTERACTABLES_M08 := [
	{"name":"m08_enter_arena",     "pos":Vector3(35, 0.05, 30),  "obj":"obj_enter_arena",         "kind":"reach_trigger", "prompt":"Enter the tannery main floor (arena)", "msg":"The arena locks behind you. Knuckles, in the centre. 'You counted. Now pay.'"},
	{"name":"m08_knuckles_taunt",  "pos":Vector3(35, 1.0, 30),   "obj":"obj_knuckles_taunt",      "kind":"dialogue",      "prompt":"Hear Knuckles's taunt",     "msg":"'Three phases, Marcus. Brawler. Kickboxing. Cornered Fury. Let's count.'"},
	{"name":"m08_phase_1",         "pos":Vector3(35, 1.0, 30),   "obj":"obj_phase_1_brawler",     "kind":"combat",        "prompt":"Phase 1: Knuckles Brawler — deplete to 60%", "msg":"Knuckles opens with Brawler. Heavy hooks. You read his tells."},
	{"name":"m08_phase_2",         "pos":Vector3(35, 1.0, 30),   "obj":"obj_phase_2_kickboxing",  "kind":"combat",        "prompt":"Phase 2: Knuckles switches to Kickboxing", "msg":"He shifts stance. Kicks now. Your Guard discipline matters."},
	{"name":"m08_phase_3",         "pos":Vector3(35, 1.0, 30),   "obj":"obj_phase_3_cornered",    "kind":"combat",        "prompt":"Phase 3: Knuckles Cornered Fury — finish him", "msg":"CORNERED FURY. He's desperate. The arena is yours to end."},
	{"name":"m08_first_ledger",    "pos":Vector3(35, 1.0, 30),   "obj":"obj_retrieve_first_ledger","kind":"interact",      "prompt":"Retrieve the First Ledger from Knuckles' body", "msg":"The First Ledger. Knuckles' books. The collection network — every name, every debt. Act 1 ends here."},
]

@onready var player_spawn: Node3D = $PlayerSpawn
var player: Node = null
var _branch_shown: bool = false
var _active_mission: String = "M01"
var _npc_spawner: Node = null

const MISSION_INTERACTABLES := {
	"M01": INTERACTABLES_M01,
	"M02": INTERACTABLES_M02,
	"M03": INTERACTABLES_M03,
	"M04": INTERACTABLES_M04,
	"M05": INTERACTABLES_M05,
	"M06": INTERACTABLES_M06,
	"M07": INTERACTABLES_M07,
	"M08": INTERACTABLES_M08,
}

const MISSION_TITLES := {
	"M01": "THE EMPTY ROOM",
	"M02": "THE COLLECTION ROUTE",
	"M03": "A NAME IN THE WALL",
	"M04": "NO SAFE ADDRESS",
	"M05": "THE MAN WHO COUNTS",
	"M06": "KNUCKLES' ARITHMETIC",
	"M07": "A DEBT OF BLOOD",
	"M08": "THE FIRST LEDGER",
}

func _ready() -> void:
	# load the R16 district geometry (5 mission locations + filler + lighting)
	var glb := load(ASHFIELD_GLB)
	if glb:
		var inst: Node = glb.instantiate()
		add_child(inst)
	# spawn player
	var psc := load(PLAYER_SCENE_PATH)
	if psc:
		player = psc.instantiate() as Node
		add_child(player)
		player.global_position = player_spawn.global_position
		var tc: Node = $CanvasLayer/TouchControls
		if tc and tc.has_method("bind_player"): tc.bind_player(player)
	# determine which mission to start: continue from save, else M01
	var save := SaveService.get_state()
	var campaign: Dictionary = save.get("campaign", {})
	var missions_done: Array = campaign.get("completed_missions", [])
	_active_mission = _pick_next_mission(missions_done)
	_spawn_interactables(MISSION_INTERACTABLES.get(_active_mission, []))
	_position_player_for_mission(_active_mission)
	MissionService.start(_active_mission)
	print("[ASHFIELD] Active mission set to ", _active_mission)
	Events.notification_shown.emit("%s · %s" % [_active_mission, MISSION_TITLES.get(_active_mission, "")])
	Events.mission_completed.connect(_on_mission_complete)
	Events.mission_objective_completed.connect(_on_obj_complete)
	# R17: spawn the district's NPC population (civilians + enemies; police reactive to Heat)
	_npc_spawner = load("res://scripts/NPCSpawner.gd").new()
	add_child(_npc_spawner)
	_npc_spawner.setup("ASHFIELD")
	print("[ASHFIELD] NPCs spawned: ", _npc_spawner.npc_counts())
	# R18: spawn a drivable vehicle on the main street + set district override for Heat
	if player and player.has_method("set_district"):
		player.set_district("ASHFIELD")
	var vsc := load("res://scenes/Vehicle.tscn")
	if vsc:
		var vehicle: CharacterBody3D = vsc.instantiate()
		vehicle.global_position = Vector3(-10, 0.5, 0)
		add_child(vehicle)
		print("[ASHFIELD] Vehicle spawned at main street")

func _pick_next_mission(done: Array) -> String:
	# Walk the Ashfield arc in order; start the first not-yet-completed mission.
	for mid in ["M01","M02","M03","M04","M05","M06","M07","M08"]:
		if not done.has(mid):
			return mid
	return "M01"   # all done — replay M01

func _position_player_for_mission(mid: String) -> void:
	if player == null: return
	match mid:
		"M01", "M03": player.global_position = Vector3(-28, 0.1, -27)   # warehouse home entrance
		"M02":        player.global_position = Vector3(-28, 0.1, -24)   # warehouse back door
		"M04":        player.global_position = Vector3(-28, 0.1, -27)   # start at warehouse, run to workshop
		"M05":        player.global_position = Vector3(5, 0.1, -15)     # near workshop, walk to diner
		"M06", "M07", "M08": player.global_position = Vector3(30, 0.1, 22)  # tannery approach
		_:           player.global_position = player_spawn.global_position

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
		# R19: visible prompt beacon — a small emissive sphere so the player
		# can find interactables in the district. Colour-coded by kind.
		var sphere := SphereMesh.new()
		sphere.radius = 0.18
		sphere.height = 0.36
		vis.mesh = sphere
		var mat := StandardMaterial3D.new()
		mat.emission_enabled = true
		mat.emission_energy_multiplier = 2.0
		match spec["kind"]:
			"interact", "interact_count":
				mat.emission = Color(0.2, 0.9, 0.4)   # green = interact
			"reach_trigger":
				mat.emission = Color(0.3, 0.6, 1.0)   # blue = reach
			"dialogue":
				mat.emission = Color(1.0, 0.85, 0.2)  # gold = dialogue
			"combat":
				mat.emission = Color(1.0, 0.2, 0.2)   # red = combat
			_:
				mat.emission = Color(0.8, 0.8, 0.8)
		vis.material_override = mat
		vis.position = Vector3(0, 1.2, 0)   # float above the interaction point
		area.add_child(vis)
		add_child(area)                      # add to tree first so global_position is valid
		area.global_position = spec["pos"]
		area.set_script(load("res://scripts/InteractableProp.gd"))
		area.prompt = spec["prompt"]
		area.objective_id = spec["obj"]
		area.kind = spec["kind"]
		area.on_use_message = spec["msg"]

func _on_obj_complete(mid: String, oid: String) -> void:
	if mid != _active_mission: return
	# M01 branch offer
	if mid == "M01" and oid == "obj_question_mags" and not _branch_shown:
		_branch_shown = true
		Events.notification_shown.emit("Choice: protect Mags, or expose her to force Calloway's hand?")
	# M02 branch offer
	if mid == "M02" and oid == "obj_witness_mags" and not _branch_shown:
		_branch_shown = true
		Events.notification_shown.emit("Choice: intervene openly (Heat +2, Mags trust +5), or stay hidden (intel token, Heat 0)?")
	# M07 branch offer (spare/execute Diego)
	if mid == "M07" and oid == "obj_decide_spare" and not _branch_shown:
		_branch_shown = true
		Events.notification_shown.emit("Choice: spare Diego (Stealth token, M08 ally) or execute (Heat +3, Cornered Fury path)")

func _on_mission_complete(mid: String) -> void:
	if mid != _active_mission: return
	# Mark mission complete in save and apply per-mission consequences.
	var st := SaveService.get_state()
	if not st.get("campaign", {}).get("completed_missions", []).has(mid):
		st["campaign"]["completed_missions"].append(mid)
	var next_mid := _next_mission_after(mid)
	if next_mid != "":
		st["campaign"]["current_mission"] = next_mid
	SaveService.set_state(st)
	# Per-mission consequences (canon-faithful)
	match mid:
		"M01":
			Events.notification_shown.emit("M01 COMPLETE · First debt token gained")
			LedgerService.add_debt_token("M01 — Theo's disappearance tied to an organised collection network.")
			OpenLine.adjust_trust("Calloway", -5)
			OpenLine.send_message("Unknown", "You found the receipt. Smart. Now stop looking.")
			Events.notification_shown.emit("M02 unlocked · THE COLLECTION ROUTE")
		"M02":
			Events.notification_shown.emit("M02 COMPLETE · 'Knuckles Dunne' learned")
			LedgerService.add_debt_token("M02 — Knuckles Dunne runs the Ashfield collection route.")
			OpenLine.adjust_trust("Mags", +3)
			OpenLine.send_message("Mags", "If you're going after Knuckles, you'll need more than fists. Come by the workshop.")
			Events.notification_shown.emit("M03 unlocked · A NAME IN THE WALL")
		"M03":
			Events.notification_shown.emit("M03 COMPLETE · Theo's cache retrieved")
			LedgerService.add_debt_token("M03 — Theo's ledger scrap: 'Follow the addresses.'")
			Events.notification_shown.emit("M04 unlocked · NO SAFE ADDRESS")
		"M04":
			Events.notification_shown.emit("M04 COMPLETE · Pratt's name from Mags")
			LedgerService.add_debt_token("M04 — Pratt counts Knuckles' money. Booth 4, Ashfield diner.")
			OpenLine.adjust_trust("Mags", +5)
			Events.notification_shown.emit("M05 unlocked · THE MAN WHO COUNTS")
		"M05":
			Events.notification_shown.emit("M05 COMPLETE · Knuckles' tannery location")
			LedgerService.add_debt_token("M05 — Knuckles counts at the old tannery, east edge of Ashfield.")
			OpenLine.send_message("Pratt", "You'll find him at the tannery. He's expecting you. Don't bring anything.")
			Events.notification_shown.emit("M06 unlocked · KNUCKLES' ARITHMETIC")
		"M06":
			Events.notification_shown.emit("M06 COMPLETE · KICKBOXING discipline unlocked")
			# Record discipline unlock in save flags (GameState has no unlock_discipline API yet).
			var st6 := SaveService.get_state()
			var flags6: Dictionary = st6.get("flags", {})
			var disciplines6: Dictionary = flags6.get("disciplines_unlocked", {})
			disciplines6["KICKBOXING"] = true
			flags6["disciplines_unlocked"] = disciplines6
			st6["flags"] = flags6
			SaveService.set_state(st6)
			Events.notification_shown.emit("M07 unlocked · A DEBT OF BLOOD")
		"M07":
			Events.notification_shown.emit("M07 COMPLETE · Diego decision made")
			Events.notification_shown.emit("M08 unlocked · THE FIRST LEDGER (boss)")
		"M08":
			Events.notification_shown.emit("M08 COMPLETE · FIRST LEDGER retrieved · ACT 1 ENDS")
			LedgerService.add_debt_token("M08 — The First Ledger. Knuckles' books. The collection network.")
			Events.boss_defeated.emit("knuckles_dunne")
			Events.notification_shown.emit("INTERLUDE I2 → HARBOR ROW unlocked")
	SaveService.commit("m" + mid.substr(1) + "_complete")

func _next_mission_after(mid: String) -> String:
	var order := ["M01","M02","M03","M04","M05","M06","M07","M08"]
	var idx := order.find(mid)
	if idx >= 0 and idx < order.size() - 1:
		return order[idx + 1]
	return ""
