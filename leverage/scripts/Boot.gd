extends Control
# Boot.gd — Arena R1.6 rebuild entry point

func _ready() -> void:
	print("[BOOT] LEVERAGE: CINDER CITY — Arena R1.6 rebuild")
	print("[BOOT] Enter: road pilot · Esc: quit")

func _input(event: InputEvent) -> void:
	if event.is_action_pressed("advance"):
		get_tree().change_scene_to_file("res://scenes/RoadPilot.tscn")
	elif event.is_action_pressed("skip"):
		get_tree().quit()
