extends Node3D
# Boot.gd — Entry point. Loads the studio ident sequence.
# Per V1.1 Section 21.2: D'YOUNGS GAMES studio logo first.

func _ready() -> void:
	Log.info("LEVERAGE: CINDER CITY — Boot")
	# Transition to studio ident
	Trans.load_scene("res://scenes/StudioIdent.tscn")
