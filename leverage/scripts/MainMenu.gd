extends Control
# MainMenu.gd — Functional main menu for LEVERAGE: CINDER CITY.
# Per OWNER_MASTER_SPEC §9: New Game, Continue, Settings, Quit — all functional.
# No dead controls, no placeholder screens.

const SAVE_PATH := "user://savegame.json"
const SETTINGS_PATH := "user://settings.json"

var _title_label: Label
var _tagline_label: Label
var _button_container: VBoxContainer
var _buttons: Dictionary = {}
var _settings_panel: Control
var _is_settings_open: bool = false


func _ready() -> void:
	Log.info("MainMenu: ready (functional)")
	_build_ui()
	_load_settings()


func _build_ui() -> void:
	# Dark background
	var bg := ColorRect.new()
	bg.color = Color(0.012, 0.018, 0.028, 1.0)
	bg.set_anchors_preset(PRESET_FULL_RECT)
	add_child(bg)

	# Main container
	var container := VBoxContainer.new()
	container.set_anchors_preset(PRESET_FULL_RECT)
	container.alignment = BoxContainer.ALIGNMENT_CENTER
	container.add_theme_constant_override("separation", 20)
	add_child(container)

	# Title
	_title_label = Label.new()
	_title_label.text = "LEVERAGE"
	_title_label.add_theme_font_size_override("font_size", 72)
	_title_label.add_theme_color_override("font_color", Color(0.85, 0.88, 0.92))
	_title_label.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	container.add_child(_title_label)

	var subtitle := Label.new()
	subtitle.text = "CINDER CITY"
	subtitle.add_theme_font_size_override("font_size", 28)
	subtitle.add_theme_color_override("font_color", Color(0.95, 0.42, 0.14))
	subtitle.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	container.add_child(subtitle)

	# Tagline
	_tagline_label = Label.new()
	_tagline_label.text = "Everybody has something on you."
	_tagline_label.add_theme_font_size_override("font_size", 16)
	_tagline_label.add_theme_color_override("font_color", Color(0.72, 0.74, 0.78))
	_tagline_label.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	container.add_child(_tagline_label)

	# Spacer
	var spacer := Control.new()
	spacer.custom_minimum_size = Vector2(0, 40)
	container.add_child(spacer)

	# Button container
	_button_container = VBoxContainer.new()
	_button_container.alignment = BoxContainer.ALIGNMENT_CENTER
	_button_container.add_theme_constant_override("separation", 12)
	_button_container.custom_minimum_size = Vector2(300, 0)
	container.add_child(_button_container)

	# Create buttons
	_create_button("new_game", "New Game", _on_new_game)
	_create_button("continue", "Continue", _on_continue)
	_create_button("settings", "Settings", _on_settings)
	_create_button("quit", "Quit", _on_quit)

	# Disable Continue if no save exists
	_update_continue_state()

	# Settings panel (hidden by default)
	_build_settings_panel()

	# Grab focus on New Game button for keyboard navigation
	if _buttons.has("new_game"):
		_buttons["new_game"].grab_focus()

	# Auto-advance for flow testing (if CAPTURE_TEST env is set, auto-press New Game after 2s)
	if OS.has_feature("editor") or OS.get_environment("CAPTURE_TEST") == "1":
		_auto_advance_timer = 2.0


var _auto_advance_timer := 0.0


func _process(delta: float) -> void:
	if _auto_advance_timer > 0 and not _is_settings_open:
		_auto_advance_timer -= delta
		if _auto_advance_timer <= 0:
			_on_new_game()


func _create_button(key: String, text: String, callback: Callable) -> void:
	var btn := Button.new()
	btn.text = text
	btn.custom_minimum_size = Vector2(280, 56)
	btn.add_theme_font_size_override("font_size", 22)
	btn.add_theme_color_override("font_color", Color(0.85, 0.88, 0.92))
	btn.add_theme_color_override("font_hover_color", Color(1.0, 0.82, 0.38))
	btn.add_theme_color_override("font_pressed_color", Color(0.95, 0.42, 0.14))
	btn.pressed.connect(callback)
	_button_container.add_child(btn)
	_buttons[key] = btn


func _build_settings_panel() -> void:
	_settings_panel = Control.new()
	_settings_panel.set_anchors_preset(PRESET_FULL_RECT)
	_settings_panel.visible = false
	add_child(_settings_panel)

	var bg2 := ColorRect.new()
	bg2.color = Color(0, 0, 0, 0.85)
	bg2.set_anchors_preset(PRESET_FULL_RECT)
	_settings_panel.add_child(bg2)

	var panel := PanelContainer.new()
	panel.custom_minimum_size = Vector2(360, 400)
	panel.set_anchors_preset(PRESET_CENTER)
	_settings_panel.add_child(panel)

	var vbox := VBoxContainer.new()
	vbox.alignment = BoxContainer.ALIGNMENT_CENTER
	vbox.add_theme_constant_override("separation", 16)
	panel.add_child(vbox)

	var title := Label.new()
	title.text = "Settings"
	title.add_theme_font_size_override("font_size", 32)
	title.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	vbox.add_child(title)

	# Master volume slider
	var master_row := HBoxContainer.new()
	master_row.add_theme_constant_override("separation", 12)
	var master_label := Label.new()
	master_label.text = "Master Volume"
	master_label.custom_minimum_size = Vector2(160, 0)
	master_row.add_child(master_label)
	var master_slider := HSlider.new()
	master_slider.min_value = 0.0
	master_slider.max_value = 1.0
	master_slider.step = 0.05
	master_slider.value = State.settings.get("master_volume", 1.0)
	master_slider.custom_minimum_size = Vector2(150, 0)
	master_slider.value_changed.connect(func(v): _on_setting_changed("master_volume", v))
	master_row.add_child(master_slider)
	vbox.add_child(master_row)

	# Music volume slider
	var music_row := HBoxContainer.new()
	music_row.add_theme_constant_override("separation", 12)
	var music_label := Label.new()
	music_label.text = "Music Volume"
	music_label.custom_minimum_size = Vector2(160, 0)
	music_row.add_child(music_label)
	var music_slider := HSlider.new()
	music_slider.min_value = 0.0
	music_slider.max_value = 1.0
	music_slider.step = 0.05
	music_slider.value = State.settings.get("music_volume", 0.8)
	music_slider.custom_minimum_size = Vector2(150, 0)
	music_slider.value_changed.connect(func(v): _on_setting_changed("music_volume", v))
	music_row.add_child(music_slider)
	vbox.add_child(music_row)

	# Subtitles toggle
	var sub_row := HBoxContainer.new()
	sub_row.add_theme_constant_override("separation", 12)
	var sub_label := Label.new()
	sub_label.text = "Subtitles"
	sub_label.custom_minimum_size = Vector2(160, 0)
	sub_row.add_child(sub_label)
	var sub_check := CheckBox.new()
	sub_check.button_pressed = State.settings.get("subtitles_enabled", true)
	sub_check.toggled.connect(func(v): _on_setting_changed("subtitles_enabled", v))
	sub_row.add_child(sub_check)
	vbox.add_child(sub_row)

	# Back button
	var back_btn := Button.new()
	back_btn.text = "Back"
	back_btn.custom_minimum_size = Vector2(200, 48)
	back_btn.pressed.connect(_on_settings_back)
	vbox.add_child(back_btn)


func _update_continue_state() -> void:
	var has_save := FileAccess.file_exists(SAVE_PATH)
	if _buttons.has("continue"):
		_buttons["continue"].disabled = not has_save
		_buttons["continue"].visible = has_save


func _on_new_game() -> void:
	Log.info("MainMenu: New Game pressed")
	Trans.load_scene("res://scenes/OpeningCinematic.tscn")


func _on_continue() -> void:
	Log.info("MainMenu: Continue pressed")
	if _load_save():
		Trans.load_scene("res://scenes/Mission01.tscn")
	else:
		Log.error("MainMenu: failed to load save")


func _on_settings() -> void:
	Log.info("MainMenu: Settings pressed")
	_is_settings_open = true
	_settings_panel.visible = true


func _on_settings_back() -> void:
	Log.info("MainMenu: Settings back pressed")
	_is_settings_open = false
	_settings_panel.visible = false
	_save_settings()


func _on_setting_changed(key: String, value) -> void:
	State.settings[key] = value
	Log.info("MainMenu: setting changed: %s = %s" % [key, str(value)])


func _on_quit() -> void:
	Log.info("MainMenu: Quit pressed")
	_save_settings()
	get_tree().quit()


func _save_settings() -> void:
	var file := FileAccess.open(SETTINGS_PATH, FileAccess.WRITE)
	if file:
		file.store_string(JSON.stringify(State.settings))
		file.close()
		Log.info("MainMenu: settings saved to %s" % SETTINGS_PATH)


func _load_settings() -> void:
	if FileAccess.file_exists(SETTINGS_PATH):
		var file := FileAccess.open(SETTINGS_PATH, FileAccess.READ)
		if file:
			var text := file.get_as_text()
			file.close()
			var parsed = JSON.parse_string(text)
			if parsed is Dictionary:
				for key in parsed:
					State.settings[key] = parsed[key]
				Log.info("MainMenu: settings loaded from %s" % SETTINGS_PATH)


func _load_save() -> bool:
	if not FileAccess.file_exists(SAVE_PATH):
		return false
	var file := FileAccess.open(SAVE_PATH, FileAccess.READ)
	if file:
		var text := file.get_as_text()
		file.close()
		var parsed = JSON.parse_string(text)
		if parsed is Dictionary:
			State.current_mission_id = parsed.get("current_mission", "")
			State.current_district = parsed.get("current_district", "")
			State.completed_missions = parsed.get("completed_missions", [])
			State.evidence = parsed.get("evidence", {})
			Log.info("MainMenu: save loaded (mission: %s)" % State.current_mission_id)
			return true
	return false


func _input(event: InputEvent) -> void:
	if _is_settings_open and event.is_action_pressed("skip"):
		_on_settings_back()
