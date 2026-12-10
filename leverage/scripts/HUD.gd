extends CanvasLayer
# HUD.gd — Player HUD: objective tracker + interaction prompt
# LEVERAGE: CINDER CITY · §4.4 feedback + §8 front end/HUD

@onready var _prompt_label: Label = $Margin/Prompt
@onready var _objective_label: Label = $Margin/Objectives
@onready var _mission_title: Label = $Margin/MissionTitle

func _ready() -> void:
	_prompt_label.text = ""
	_objective_label.text = ""
	_mission_title.text = ""
	# connect to player (set externally)
	# connect to mission service
	if has_node("/root/MissionService"):
		var ms = get_node("/root/MissionService")
		ms.mission_started.connect(_on_mission_started)
		ms.objective_completed.connect(_on_objective_completed)
		ms.progress_changed.connect(_on_progress_changed)

func set_player(player: Node) -> void:
	if player.has_signal("interaction_prompt_changed"):
		player.interaction_prompt_changed.connect(_on_prompt_changed)

func _on_prompt_changed(prompt: String) -> void:
	_prompt_label.text = "[E] " + prompt if prompt != "" else ""

func _on_mission_started(mission_id: String) -> void:
	var ms = get_node("/root/MissionService")
	var data = ms.get_mission_data(mission_id)
	_mission_title.text = data.get("title", mission_id)
	_refresh_objectives()

func _on_objective_completed(_m: String, _o: String) -> void:
	_refresh_objectives()

func _on_progress_changed(_m: String, _completed: int, _total: int) -> void:
	_refresh_objectives()

func _refresh_objectives() -> void:
	var ms = get_node("/root/MissionService")
	var objs = ms.get_objectives()
	var lines: Array[String] = []
	for obj_id in objs:
		var obj = objs[obj_id]
		var mark = "[x] " if obj.done else "[ ] "
		lines.append(mark + obj.text)
	_objective_label.text = "\n".join(lines)
