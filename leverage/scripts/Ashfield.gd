# Ashfield.gd — M01 gameplay scene controller
# LEVERAGE: CINDER CITY · Ashfield district cell + M01 "The Empty Room"
#
# Loads the Blender-authored Ashfield GLB, spawns the player, places M01
# interactable props at coordinates matching the Blender export, starts the
# mission, and routes the M01 branch decision (protect/expose Mags).
extends Node3D

const PLAYER_SCENE_PATH := "res://scenes/Player.tscn"
const ASHFIELD_GLB := "res://assets/glb/ashfield_cell.glb"

# M01 interactable placement (matches build_ashfield.py coordinates)
# Blender used Y-forward; Godot GLB import with export_yup keeps Y-up.
const INTERACTABLES := [
        {"name":"i_drawer_unit",     "pos":Vector3(-7, 0.6, 6),  "obj":"obj_search_room", "kind":"interact_count", "prompt":"Search the drawers", "msg":"Drawer pulled out. Theo's notes are gone."},
        {"name":"i_clothing_pile",   "pos":Vector3(-2, 0.15, 7), "obj":"obj_search_room", "kind":"interact_count", "prompt":"Search the clothing", "msg":"Theo's jacket. Still warm from the dryer."},
        {"name":"i_phone_charger",   "pos":Vector3(0, 0.85, 7.2),"obj":"obj_phone_call",  "kind":"interact",       "prompt":"Answer the phone",   "msg":"Unknown caller: 'Theo is alive. Don't make this harder.'"},
        {"name":"i_window_latch",    "pos":Vector3(-1, 2.7, 0),  "obj":"obj_inspect_window","kind":"interact",      "prompt":"Inspect the window latch", "msg":"Pry marks on the latch. Someone forced this from outside."},
        {"name":"i_yard_footprints", "pos":Vector3(-4, 0.1, 11), "obj":"obj_yard_footprints","kind":"interact",     "prompt":"Examine the footprints", "msg":"Two sets of prints leading to the window. Then gone."},
        {"name":"i_delivery_receipt","pos":Vector3(-3, 0.9, 5.5),"obj":"obj_question_calloway","kind":"interact",   "prompt":"Read the delivery receipt", "msg":"A collection address. Calloway's name."},
]

@onready var player_spawn: Node3D = $PlayerSpawn
var player: Node = null
var _branch_shown: bool = false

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
        # spawn M01 interactables
        for spec in INTERACTABLES:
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
        # start M01
        MissionService.start("M01")
        Events.notification_shown.emit("M01 · THE EMPTY ROOM")
        # listen for completion
        Events.mission_completed.connect(_on_m01_complete)
        Events.mission_objective_completed.connect(_on_obj_complete)

func _on_obj_complete(mid: String, oid: String) -> void:
        if mid != "M01": return
        # after questioning Mags, offer the branch decision (§M01 leverage)
        if oid == "obj_question_mags" and not _branch_shown:
                _branch_shown = true
                _show_branch()

func _show_branch() -> void:
        # The branch is offered; default to 'protect' if unattended (fair default).
        # In a full build this is a UI modal; here we surface it as a notification
        # and record the choice when the player interacts with Calloway's receipt.
        Events.notification_shown.emit("Choice: protect Mags, or expose her to force Calloway's hand?")

func _on_m01_complete(mid: String) -> void:
        if mid != "M01": return
        Events.notification_shown.emit("M01 COMPLETE · First debt token gained")
        LedgerService.add_debt_token("M01 — Theo's disappearance tied to an organised collection network.")
        OpenLine.adjust_trust("Calloway", -5)
        OpenLine.send_message("Unknown", "You found the receipt. Smart. Now stop looking.")
        # transition to next mission would go here; for the vertical slice we stay.
