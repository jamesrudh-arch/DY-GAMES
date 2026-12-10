# EndingController.gd — playable ending sequence controller
# LEVERAGE: CINDER CITY · V10.4 R21 · §4 (four endings)
#
# Four endings, each a playable narrative sequence:
#   CLEAN HANDS        — Marcus took Vane down with minimal bloodshed.
#                        Low Exposure, no execute branches, M38 Nina spared.
#   IRON HAND          — Marcus ruled through violence. High body count.
#                        Execute branches (M07 Diego, M47 Theo), high Heat.
#   BURN IT DOWN       — Marcus destroyed the network and the city's trust.
#                        Burned the Ledger publicly, maximum Exposure.
#   HIDDEN DEBT PAID   — Theo route: Marcus forgave Theo. Vane wins.
#                        The organisation continues under new management.
#
# Each ending: title → epilogue narration (5 beats) → consequence summary
# → credits → return to boot. Records campaign.ending_path in save.
extends Control

signal ending_finished

@export var ending_id: String = "CLEAN_HANDS"
@export var ending_title: String = "Clean Hands"
@export var epilogue_beats: PackedStringArray = PackedStringArray()
@export var consequence_summary: String = ""
@export var credits: PackedStringArray = PackedStringArray()

enum Stage { TITLE, EPILOGUE, SUMMARY, CREDITS, DONE }
var stage: int = Stage.TITLE
var _beat_index: int = 0
var _t: float = 0.0

@onready var bg: ColorRect = $BG
@onready var title_label: Label = $Center/VBox/Title
@onready var beat_label: Label = $Center/VBox/Beat
@onready var summary_label: Label = $Center/VBox/Summary
@onready var credits_label: Label = $Center/VBox/Credits
@onready var hint_label: Label = $Hint

const BEAT_DURATION := 5.5
const TITLE_DURATION := 3.5

func _ready() -> void:
	for a in OS.get_cmdline_args() + OS.get_cmdline_user_args():
		if a == "--run-regression" or a == "--run-mission-test":
			set_process(false)
			set_process_input(false)
			queue_free()
			return
	SaveService.load_or_init()
	# record ending in save
	var st := SaveService.get_state()
	st["campaign"]["ending_path"] = ending_id
	SaveService.set_state(st)
	SaveService.commit("ending_" + ending_id)
	_start_stage(Stage.TITLE)

func _start_stage(s: int) -> void:
	stage = s
	_t = 0.0
	title_label.visible = false
	beat_label.visible = false
	summary_label.visible = false
	credits_label.visible = false
	match s:
		Stage.TITLE:
			Events.notification_shown.emit("ENDING · %s" % ending_title)
			bg.color = Color(0.01, 0.01, 0.02, 1.0)
			title_label.text = ending_title
			title_label.modulate.a = 0.0
			title_label.visible = true
			hint_label.text = "Enter to advance · Esc to skip"
			var tw := create_tween()
			tw.tween_property(title_label, "modulate:a", 1.0, 1.0)
		Stage.EPILOGUE:
			_beat_index = 0
			_show_beat()
		Stage.SUMMARY:
			title_label.visible = false
			beat_label.visible = false
			summary_label.text = consequence_summary
			summary_label.modulate.a = 0.0
			summary_label.visible = true
			hint_label.text = "Enter to continue"
			var tw := create_tween()
			tw.tween_property(summary_label, "modulate:a", 1.0, 0.8)
		Stage.CREDITS:
			summary_label.visible = false
			credits_label.text = "\n".join(credits)
			credits_label.modulate.a = 0.0
			credits_label.visible = true
			hint_label.text = "Enter to return to title"
			var tw := create_tween()
			tw.tween_property(credits_label, "modulate:a", 1.0, 1.0)
		Stage.DONE:
			ending_finished.emit()
			GameState.request_scene("res://scenes/Boot.tscn")

func _show_beat() -> void:
	if _beat_index >= epilogue_beats.size():
		_start_stage(Stage.SUMMARY)
		return
	beat_label.text = epilogue_beats[_beat_index]
	beat_label.modulate.a = 0.0
	beat_label.visible = true
	var tw := create_tween()
	tw.tween_property(beat_label, "modulate:a", 1.0, 0.8)
	tw.tween_interval(BEAT_DURATION - 1.6)
	tw.tween_property(beat_label, "modulate:a", 0.0, 0.8)
	tw.tween_callback(Callable(self, "_advance_beat"))

func _advance_beat() -> void:
	_beat_index += 1
	_show_beat()

func _process(delta: float) -> void:
	_t += delta

func _input(event: InputEvent) -> void:
	if event.is_action_pressed("advance"):
		_advance_input()
	elif event.is_action_pressed("skip"):
		_start_stage(Stage.DONE)

func _advance_input() -> void:
	match stage:
		Stage.TITLE:    _start_stage(Stage.EPILOGUE)
		Stage.EPILOGUE: _advance_beat()
		Stage.SUMMARY:  _start_stage(Stage.CREDITS)
		Stage.CREDITS:  _start_stage(Stage.DONE)
