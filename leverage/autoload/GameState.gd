# GameState.gd — Autoload singleton
# LEVERAGE: CINDER CITY · top-level runtime context
#
# Holds non-persistent runtime context (current district, paused state,
# HUD-deception toggle for §10.6 M38, Cornered Fury state for §10.4) and routes
# high-level transitions. Persistent state lives in SaveService.
extends Node

var current_district: String = "ASHFIELD"
var paused: bool = false
var in_combat: bool = false
var in_cinematic: bool = false
var hud_deception: bool = false          # §10.6 — turns on at M38
var cornered_fury_active: bool = false   # §10.4
var cornered_fury_cooldown: float = 0.0

const FURY_DURATION := 6.0
const FURY_COOLDOWN := 18.0

func _process(delta: float) -> void:
	if cornered_fury_cooldown > 0.0:
		cornered_fury_cooldown = maxf(0.0, cornered_fury_cooldown - delta)

func trigger_cornered_fury() -> void:
	if cornered_fury_active or cornered_fury_cooldown > 0.0: return
	cornered_fury_active = true
	Events.cornered_fury_triggered.emit()
	await get_tree().create_timer(FURY_DURATION).timeout
	cornered_fury_active = false
	cornered_fury_cooldown = FURY_COOLDOWN
	Events.cornered_fury_ended.emit()

func set_hud_deception(on: bool) -> void:
	hud_deception = on
	Events.hud_deception_active.emit(on)

func request_scene(path: String) -> void:
	Events.scene_transition_requested.emit(path)
	get_tree().change_scene_to_file(path)
