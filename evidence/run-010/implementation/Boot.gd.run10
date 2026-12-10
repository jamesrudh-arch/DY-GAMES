extends Control
# Boot.gd — LEVERAGE: CINDER CITY entry point (Run 10 cast reveal integration)
#
# Boots the cinematic flow:
#   Boot (this) → R10 CastReveal → M01 Playable (Run 11)
# The cast reveal cinematic plays first, then advances to the first mission.

func _ready() -> void:
	print("[BOOT] LEVERAGE: CINDER CITY — D'YOUNGS GAMES production")
	print("[BOOT] Starting cast reveal cinematic → M01")
	# Advance to the cast reveal cinematic after one frame
	await get_tree().process_frame
	get_tree().change_scene_to_file("res://scenes/R10_CastReveal.tscn")

func _input(event: InputEvent) -> void:
	if event.is_action_pressed("skip"):
		get_tree().quit()
