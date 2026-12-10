# Ashfield.gd — Ashfield district scene controller
# LEVERAGE: CINDER CITY · Ashfield district · M01 + M02 missions
#
# Loads the Blender-authored Ashfield GLB, spawns the player, places mission
# interactables at coordinates matching the Blender export, starts the active
# mission, and routes branch decisions.
extends Node3D

const PLAYER_SCENE_PATH := "res://scenes/Player.tscn"
const ASHFIELD_GLB := "res://assets/glb/ashfield_cell.glb"

# M01 interactable placement (matches build_ashfield.py coordinates)
const INTERACTABLES_M01 := [
        {"name":"i_drawer_unit",     "pos":Vector3(-7, 0.6, 6),  "obj":"obj_search_room", "kind":"interact_count", "prompt":"Search the drawers", "msg":"Drawer pulled out. Theo's notes are gone."},
        {"name":"i_clothing_pile",   "pos":Vector3(-2, 0.15, 7), "obj":"obj_search_room", "kind":"interact_count", "prompt":"Search the clothing", "msg":"Theo's jacket. Still warm from the dryer."},
        {"name":"i_phone_charger",   "pos":Vector3(0, 0.85, 7.2),"obj":"obj_phone_call",  "kind":"interact",       "prompt":"Answer the phone",   "msg":"Unknown caller: 'Theo is alive. Don't make this harder.'"},
        {"name":"i_window_latch",    "pos":Vector3(-1, 2.7, 0),  "obj":"obj_inspect_window","kind":"interact",      "prompt":"Inspect the window latch", "msg":"Pry marks on the latch. Someone forced this from outside."},
        {"name":"i_yard_footprints", "pos":Vector3(-4, 0.1, 11), "obj":"obj_yard_footprints","kind":"interact",     "prompt":"Examine the footprints", "msg":"Two sets of prints leading to the window. Then gone."},
        {"name":"i_delivery_receipt","pos":Vector3(-3, 0.9, 5.5),"obj":"obj_question_calloway","kind":"interact",   "prompt":"Read the delivery receipt", "msg":"A collection address. Calloway's name."},
]

# M02 interactable placement — Calloway's depot + Mags's workshop alley
const INTERACTABLES_M02 := [
        {"name":"m02_back_door",      "pos":Vector3(4, 1.0, 14),  "obj":"obj_leave_warehouse",    "kind":"reach_trigger", "prompt":"Leave via the back door",   "msg":"You step into the alley behind the warehouse."},
        {"name":"m02_depot_gate",     "pos":Vector3(10, 0.0, 6), "obj":"obj_follow_receipt",     "kind":"reach_trigger", "prompt":"Approach Calloway's depot", "msg":"The depot address on the receipt matches. You hear voices."},
        {"name":"m02_peek_window",    "pos":Vector3(9, 1.6, 4),  "obj":"obj_observe_collection", "kind":"interact",      "prompt":"Observe through the depot window", "msg":"Two of Knuckles' men. A shopkeeper against the wall. 'Pay or we break the second knee.'"},
        {"name":"m02_thug_a",         "pos":Vector3(11, 0.0, 3), "obj":"obj_identify_thugs",     "kind":"interact_count","prompt":"Identify Thug A",            "msg":"Sleeve tattoo: a knuckle-duster. 'Knuckles says hi.'"},
        {"name":"m02_thug_b",         "pos":Vector3(12, 0.0, 5), "obj":"obj_identify_thugs",     "kind":"interact_count","prompt":"Identify Thug B",            "msg":"Scar from his ear to his jaw. Knuckles Dunne's named collector."},
        {"name":"m02_mags_workshop",  "pos":Vector3(13, 0.0, 9), "obj":"obj_witness_mags",       "kind":"interact",      "prompt":"Watch Mags's workshop door", "msg":"Mags steps out: 'Hey! That's my neighbor you're shaking down.' The thugs turn."},
        {"name":"m02_decision_point", "pos":Vector3(11, 0.0, 7), "obj":"obj_decide_intervention","kind":"dialogue",     "prompt":"Choose: intervene openly, or stay hidden and learn the route", "msg":"The thugs close on Mags. You have one move."},
        {"name":"m02_aftermath_mags", "pos":Vector3(13, 0.0, 9), "obj":"obj_aftermath",          "kind":"dialogue",     "prompt":"Talk to Mags after",        "msg":"Mags: 'I owe you. Don't make a habit of it.' She nods you toward the next address."},
]

@onready var player_spawn: Node3D = $PlayerSpawn
var player: Node = null
var _branch_shown: bool = false
var _active_mission: String = "M01"

func _ready() -> void:
        # load the authored geometry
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
                # wire touch controls
                var tc: Node = $CanvasLayer/TouchControls
                if tc and tc.has_method("bind_player"): tc.bind_player(player)
        # determine which mission to start: continue from save, else M01
        var save := SaveService.get_state()
        var campaign: Dictionary = save.get("campaign", {})
        var missions_done: Array = campaign.get("completed_missions", [])
        if missions_done.has("M01") and not missions_done.has("M02"):
                _active_mission = "M02"
                _spawn_interactables(INTERACTABLES_M02)
                # advance player position to back door start of M02
                player.global_position = Vector3(4, 0.1, 14)
        elif missions_done.has("M02"):
                # both done; default back to M01 for re-test
                _active_mission = "M01"
                _spawn_interactables(INTERACTABLES_M01)
                player.global_position = player_spawn.global_position
        else:
                _active_mission = "M01"
                _spawn_interactables(INTERACTABLES_M01)
        # start the active mission
        MissionService.start(_active_mission)
        print("[ASHFIELD] Active mission set to ", _active_mission)
        Events.notification_shown.emit("%s · %s" % [_active_mission, _mission_title(_active_mission)])
        # listen for completion
        Events.mission_completed.connect(_on_mission_complete)
        Events.mission_objective_completed.connect(_on_obj_complete)

func _mission_title(mid: String) -> String:
        match mid:
                "M01": return "THE EMPTY ROOM"
                "M02": return "THE COLLECTION ROUT"
                _:     return ""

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

func _on_mission_complete(mid: String) -> void:
        if mid != _active_mission: return
        match mid:
                "M01":
                        Events.notification_shown.emit("M01 COMPLETE · First debt token gained")
                        LedgerService.add_debt_token("M01 — Theo's disappearance tied to an organised collection network.")
                        OpenLine.adjust_trust("Calloway", -5)
                        OpenLine.send_message("Unknown", "You found the receipt. Smart. Now stop looking.")
                        # M02 is the next mission; mark M01 done so next launch goes to M02
                        var st := SaveService.get_state()
                        if not st["campaign"]["completed_missions"].has("M01"):
                                st["campaign"]["completed_missions"].append("M01")
                        st["campaign"]["current_mission"] = "M02"
                        SaveService.set_state(st)
                        SaveService.commit("m01_complete")
                        Events.notification_shown.emit("M02 unlocked · THE COLLECTION ROUTE")
                "M02":
                        Events.notification_shown.emit("M02 COMPLETE · 'Knuckles Dunne' learned")
                        LedgerService.add_debt_token("M02 — Knuckles Dunne runs the Ashfield collection route.")
                        OpenLine.adjust_trust("Mags", +3)
                        OpenLine.send_message("Mags", "If you're going after Knuckles, you'll need more than fists. Come by the workshop.")
                        Events.notification_shown.emit("M03 unlocked · A NAME IN THE WALL")
