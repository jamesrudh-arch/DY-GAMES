extends Control
# Boot.gd — LEVERAGE: CINDER CITY entry point
# Boots the master startup sequence: D'YOUNGS -> Title -> Cinematic -> Menu/M01

func _ready() -> void:
	print("[BOOT] LEVERAGE: CINDER CITY — D'YOUNGS GAMES production")
	print("[BOOT] Starting master startup sequence")
	await get_tree().process_frame
	get_tree().change_scene_to_file("res://scenes/StartupSequence.tscn")

func _input(event: InputEvent) -> void:
	if event.is_action_pressed("skip"):
		get_tree().quit()
