# Interlude.gd — playable interlude scene controller
# LEVERAGE: CINDER CITY · V10.4 R15 — Six interludes (I1-I6)
#
# An interlude is a short playable narrative beat between districts:
#   1. Title card (interlude name + district transition)
#   2. Context narration (sets up the next act/district)
#   3. Optional interactive choice (carries a small persistent consequence)
#   4. "Press advance to continue" prompt
#   5. Scene transition into the next district's opening mission
#
# Each Interlude.tscn instance sets its own beats via export vars in the
# scene file (no code duplication). The controller drives the timeline,
# handles advance/skip, fires Events signals, and transitions.
extends Control

signal interlude_finished

@export var interlude_id: String = "I1"
@export var interlude_title: String = "Prologue"
@export var next_scene_path: String = "res://scenes/Ashfield.tscn"
@export var next_mission_id: String = "M01"
@export var narration_beats: PackedStringArray = PackedStringArray()
@export var choice_prompt: String = ""
@export var choice_options: PackedStringArray = PackedStringArray()
@export var choice_consequence: String = ""

enum Stage { TITLE, NARRATION, CHOICE, PROMPT, TRANSITION }
var stage: int = Stage.TITLE
var _beat_index: int = 0
var _t: float = 0.0
var _choice_made: int = -1

@onready var bg: ColorRect = $BG
@onready var title_label: Label = $Center/VBox/Title
@onready var sub_label: Label = $Center/VBox/Sub
@onready var beat_label: Label = $Center/VBox/Beat
@onready var choice_label: Label = $Center/VBox/Choice
@onready var hint_label: Label = $Hint
@onready var tween: AnimationPlayer = $Anim

const BEAT_DURATION := 4.5
const TITLE_DURATION := 2.8

func _ready() -> void:
	# Do not run during headless regression
	for a in OS.get_cmdline_args() + OS.get_cmdline_user_args():
		if a == "--run-regression":
			set_process(false)
			set_process_input(false)
			queue_free()
			return
	SaveService.load_or_init()
	# hide everything first
	title_label.visible = false
	sub_label.visible = false
	beat_label.visible = false
	choice_label.visible = false
	_start_stage(Stage.TITLE)

func _start_stage(s: int) -> void:
	stage = s
	_t = 0.0
	match s:
		Stage.TITLE:
			Events.notification_shown.emit("%s · %s" % [interlude_id, interlude_title])
			bg.color = Color(0.02, 0.02, 0.03, 1.0)
			title_label.text = "%s\n%s" % [interlude_id, interlude_title]
			title_label.modulate.a = 0.0
			title_label.visible = true
			sub_label.visible = false
			beat_label.visible = false
			choice_label.visible = false
			hint_label.text = "Enter to advance · Esc to skip"
			var tw := create_tween()
			tw.tween_property(title_label, "modulate:a", 1.0, 0.8)
		Stage.NARRATION:
			_beat_index = 0
			_show_beat()
		Stage.CHOICE:
			if choice_prompt.is_empty() or choice_options.is_empty():
				_start_stage(Stage.PROMPT)
				return
			title_label.visible = false
			sub_label.visible = false
			beat_label.visible = false
			choice_label.text = _format_choice()
			choice_label.modulate.a = 0.0
			choice_label.visible = true
			hint_label.text = "1 / 2 to choose · Enter to confirm"
			var tw := create_tween()
			tw.tween_property(choice_label, "modulate:a", 1.0, 0.6)
		Stage.PROMPT:
			choice_label.visible = false
			beat_label.text = "Press Enter to continue…"
			beat_label.modulate.a = 0.0
			beat_label.visible = true
			var tw := create_tween()
			tw.tween_property(beat_label, "modulate:a", 1.0, 0.4)
			hint_label.text = "Enter to continue"
		Stage.TRANSITION:
			_commit_choice_consequence()
			_go_next()

func _show_beat() -> void:
	if _beat_index >= narration_beats.size():
		_start_stage(Stage.CHOICE if not choice_prompt.is_empty() else Stage.PROMPT)
		return
	beat_label.text = narration_beats[_beat_index]
	beat_label.modulate.a = 0.0
	beat_label.visible = true
	sub_label.visible = false
	title_label.visible = false
	var tw := create_tween()
	tw.tween_property(beat_label, "modulate:a", 1.0, 0.8)
	tw.tween_interval(BEAT_DURATION - 1.6)
	tw.tween_property(beat_label, "modulate:a", 0.0, 0.8)
	tw.tween_callback(Callable(self, "_advance_beat"))

func _advance_beat() -> void:
	_beat_index += 1
	_show_beat()

func _format_choice() -> String:
	var s := choice_prompt + "\n\n"
	for i in range(choice_options.size()):
		s += "%d. %s\n" % [i + 1, choice_options[i]]
	return s

func _process(delta: float) -> void:
	_t += delta

func _input(event: InputEvent) -> void:
	if event.is_action_pressed("advance"):
		_advance_input()
	elif event.is_action_pressed("skip"):
		_start_stage(Stage.TRANSITION)
	elif stage == Stage.CHOICE and event is InputEventKey and event.pressed:
		match event.keycode:
			KEY_1: _choice_made = 0
			KEY_2: _choice_made = 1 if choice_options.size() > 1 else _choice_made
			KEY_ENTER, KEY_KP_ENTER:
				if _choice_made >= 0:
					_start_stage(Stage.PROMPT)

func _advance_input() -> void:
	match stage:
		Stage.TITLE:
			_start_stage(Stage.NARRATION)
		Stage.NARRATION:
			# skip current beat to next
			_advance_beat()
		Stage.PROMPT:
			_start_stage(Stage.TRANSITION)

func _commit_choice_consequence() -> void:
	if _choice_made < 0 or choice_consequence.is_empty(): return
	# Record a small persistent consequence via OpenLine message + notification.
	# OpenLine has no add_note(); send_message() persists to the save.
	OpenLine.send_message(interlude_id, choice_consequence)
	Events.notification_shown.emit(choice_consequence)

func _go_next() -> void:
	set_process(false)
	set_process_input(false)
	# Mark the interlude complete in the save so the campaign knows it played.
	# SaveService.set_state() takes a full dict; merge the interludes flag in.
	var st: Dictionary = SaveService.get_state()
	var progress: Dictionary = st.get("progress", {})
	var interludes: Dictionary = progress.get("interludes", {})
	interludes[interlude_id] = true
	progress["interludes"] = interludes
	st["progress"] = progress
	SaveService.set_state(st)
	SaveService.commit(interlude_id + "_done")
	interlude_finished.emit()
	GameState.request_scene(next_scene_path)
