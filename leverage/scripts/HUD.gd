# HUD.gd — in-game heads-up display
# LEVERAGE: CINDER CITY · §05 (UI/HUD), §10.6 (M38 unreliable HUD)
#
# Shows: health, stamina, current mission + active objective, heat/exposure,
# notification toast, interaction prompt, Open Line indicator. Honours
# hud_deception for M38: objective text may be falsified but NEVER health,
# controls, accessibility, save status or critical safety info.
extends CanvasLayer

@onready var health_bar: ProgressBar = $Root/TopLeft/HealthBar
@onready var stamina_bar: ProgressBar = $Root/TopLeft/StaminaBar
@onready var mission_label: Label = $Root/TopRight/MissionLabel
@onready var objective_label: Label = $Root/TopRight/ObjectiveLabel
@onready var heat_label: Label = $Root/TopRight/HeatLabel
@onready var prompt: Label = $Root/BottomCenter/Prompt
@onready var toast: Label = $Root/Center/Toast
@onready var openline: Label = $Root/BottomLeft/OpenLine

var _toast_t: float = 0.0

func _ready() -> void:
	health_bar.value = 100
	stamina_bar.value = 100
	heat_label.text = "ASHFIELD heat: 0"
	Events.notification_shown.connect(_on_toast)
	Events.player_health_changed.connect(_on_health)
	Events.mission_started.connect(_on_mission_started)
	Events.mission_objective_completed.connect(_on_obj)
	Events.hud_deception_active.connect(_on_deception)

func _process(delta: float) -> void:
	if _toast_t > 0:
		_toast_t -= delta
		if _toast_t <= 0: toast.text = ""
	# stamina read from player
	var p := get_tree().get_first_node_in_group("player")
	if p and p.get("stamina") != null:
		stamina_bar.value = p.stamina

func _on_health(v: float, mv: float) -> void:
	# Health is NEVER falsified by hud_deception (§10.6 fairness rule)
	health_bar.max_value = mv
	health_bar.value = v

func _on_mission_started(mid: String) -> void:
	var def := MissionService.definition(mid)
	mission_label.text = "%s · %s" % [mid, def.get("title", "")]
	_update_objective()

func _on_obj(_m: String, _o: String) -> void: _update_objective()

func _update_objective() -> void:
	var mid := MissionService.active_id()
	var def := MissionService.definition(mid)
	var done := MissionService.completed_objectives(mid)
	var next := ""
	for o in def.get("objectives", []):
		if not done.has(o["id"]):
			next = o.get("text", "")
			break
	# M38 unreliable HUD: objective text may be deceptive when active.
	if GameState.hud_deception and not next.is_empty() and randf() < 0.3:
		next = "[unreliable] " + next
	objective_label.text = next if not next.is_empty() else "Objective complete"

func _on_deception(active: bool) -> void:
	if not active:
		_update_objective()

func _on_toast(text: String) -> void:
	toast.text = text
	_toast_t = 4.0

func show_prompt(text: String) -> void:
	prompt.text = text
	prompt.visible = not text.is_empty()
