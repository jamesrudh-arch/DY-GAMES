# Boot.gd — opening experience state machine
# LEVERAGE: CINDER CITY · V10 §10 (Opening experience acceptance)
#
# Sequence: D'YOUNGS GAMES logo → LEVERAGE title (animated) → CINDER CITY reveal
# → cinematic intro → transition into opening playable sequence.
# Supports advance (Enter/Space) and skip (Esc). Tested from clean launch.
extends Control

enum Stage { DYOUNGS, LEVERAGE_TITLE, CINDER_REVEAL, CINEMATIC, TO_PLAYABLE }
var stage: int = Stage.DYOUNGS
var _t: float = 0.0

@onready var bg: ColorRect = $BG
@onready var center: CenterContainer = $Center
@onready var label: Label = $Center/VBox/Title
@onready var sub: Label = $Center/VBox/Sub
@onready var tagline: Label = $Center/VBox/Tagline
@onready var hint: Label = $Hint
@onready var anim: AnimationPlayer = $Anim

const STAGE_DURATIONS := {
	Stage.DYOUNGS: 3.0,
	Stage.LEVERAGE_TITLE: 3.5,
	Stage.CINDER_REVEAL: 2.5,
	Stage.CINEMATIC: 7.0,
}

func _ready() -> void:
	# If running the headless regression suite, do not play the opening sequence.
	for a in OS.get_cmdline_args():
		if a == "--run-regression":
			set_process(false)
			set_process_input(false)
			queue_free()
			return
	# Boot the save system immediately.
	SaveService.load_or_init()
	_start_stage(Stage.DYOUNGS)

func _start_stage(s: int) -> void:
	stage = s
	_t = 0.0
	label.visible = false; sub.visible = false; tagline.visible = false
	match s:
		Stage.DYOUNGS:
			bg.color = Color.BLACK
			label.text = "D'YOUNGS GAMES"; label.visible = true
			label.modulate.a = 0.0
			sub.text = ""; 
			hint.text = "Enter to advance · Esc to skip"
		Stage.LEVERAGE_TITLE:
			label.text = "LEVERAGE"; label.visible = true
			label.modulate.a = 0.0
			sub.text = ""; sub.visible = false
			tagline.text = "EVERYBODY HAS SOMETHING ON YOU"; tagline.visible = true
			tagline.modulate.a = 0.0
			# animated visual behind the title (scale pulse)
			var tw := create_tween()
			tw.tween_property(label, "modulate:a", 1.0, 0.6)
			tw.parallel().tween_property(label, "scale", Vector2.ONE, 0.6).from(Vector2(0.9,0.9))
			tw.parallel().tween_property(tagline, "modulate:a", 1.0, 0.8).set_delay(0.6)
		Stage.CINDER_REVEAL:
			label.text = "CINDER CITY"; label.visible = true
			label.modulate.a = 0.0
			sub.visible = false
			tagline.visible = false
			var tw := create_tween()
			tw.tween_property(label, "modulate:a", 1.0, 0.8)
			tw.tween_property(label, "modulate:a", 1.0, 1.0)
			tw.tween_property(label, "modulate:a", 0.0, 0.7)
		Stage.CINEMATIC:
			label.text = ""; label.visible = false
			tagline.visible = false
			sub.text = "Ashfield is quiet tonight. Marcus is coming home to a room that is no longer his."
			sub.visible = true; sub.modulate.a = 0.0
			var tw := create_tween()
			tw.tween_property(sub, "modulate:a", 1.0, 1.0)
			tw.tween_interval(4.5)
			tw.tween_property(sub, "modulate:a", 0.0, 1.0)
		Stage.TO_PLAYABLE:
			_go_playable()

func _process(delta: float) -> void:
	_t += delta
	# fade-in for D'YOUNGS
	if stage == Stage.DYOUNGS:
		label.modulate.a = clamp(_t / 1.2, 0.0, 1.0)
	if STAGE_DURATIONS.has(stage) and _t >= STAGE_DURATIONS[stage]:
		_start_stage(stage + 1)

func _input(event: InputEvent) -> void:
	if event.is_action_pressed("advance"):
		_advance()
	elif event.is_action_pressed("skip"):
		_go_playable()

func _advance() -> void:
	# advance to next stage immediately
	if stage < Stage.TO_PLAYABLE:
		_start_stage(stage + 1)

func _go_playable() -> void:
	set_process(false)
	set_process_input(false)
	GameState.request_scene("res://scenes/Ashfield.tscn")
