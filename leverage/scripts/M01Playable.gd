extends Node3D
# M01Playable.gd — M01 "The Empty Room" playable scene controller
# LEVERAGE: CINDER CITY · §9.1 vertical gameplay proof + §6 campaign M01

@onready var _player: CharacterBody3D = $Player
@onready var _hud: CanvasLayer = $HUD
var _ms: Node
var _gs: Node

func _ready() -> void:
	_ms = _get_service("MissionService")
	_gs = _get_service("GameState")
	# load M01 mission data into MissionService
	if _ms:
		_ms.load_mission("M01")
	# wire HUD to player interaction signals
	if _hud:
		_hud.set_player(_player)
		# connect HUD to mission signals
		if _ms:
			_ms.mission_started.connect(_hud._on_mission_started)
			_ms.objective_completed.connect(_hud._on_objective_completed)
			_ms.progress_changed.connect(_hud._on_progress_changed)
	# wire each interactable
	for child in get_children():
		if child is Area3D and child.has_method("interact"):
			child.interacted.connect(_on_interacted.bind(child))
	print("[M01] playable scene ready — mission loaded, " +
		str(_ms.get_objectives().size() if _ms else 0) + " objectives")

func _get_service(name: String) -> Node:
	# works whether autoload-registered or manually added to root
	if Engine.has_singleton(name):
		return Engine.get_singleton(name)
	var n = get_node_or_null("/root/" + name)
	if n:
		return n
	return null

func _on_interacted(player: Node, interactable: Node) -> void:
	var prompt = interactable.get_interaction_prompt()
	var obj_id = interactable.objective_id
	print("[M01] interacted: " + prompt + " (obj=" + obj_id + ")")
	# play SFX
	var am = _get_service("AudioManager")
	if am:
		am.play_ui_confirm()
	# autosave
	if _gs and _gs.has_method("autosave"):
		_gs.autosave()

func _input(event: InputEvent) -> void:
	if event.is_action_pressed("skip"):
		get_tree().quit(0)

func _skip_to_end() -> void:
	if not _ms:
		return
	for obj_id in _ms.get_objectives().keys():
		if not _ms.is_objective_done(obj_id):
			_ms.record_interaction(obj_id)
