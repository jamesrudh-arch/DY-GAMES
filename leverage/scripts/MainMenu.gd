extends Control
# MainMenu.gd — Main menu placeholder (to be properly built in UI run).
# Currently a simple text menu that confirms the boot->ident->title->menu flow works.

func _ready() -> void:
	Log.info("MainMenu: ready (placeholder)")
	var label := Label.new()
	label.text = "LEVERAGE: CINDER CITY\n\nMain Menu (placeholder)\n\nBoot -> Studio Ident -> Title -> Menu flow verified."
	label.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	label.vertical_alignment = VERTICAL_ALIGNMENT_CENTER
	label.set_anchors_preset(PRESET_FULL_RECT)
	add_child(label)
