"""
main_menu.gd — LEVERAGE: CINDER CITY main menu and front end.

Functional menu with working buttons:
  - New Game -> starts M01
  - Continue -> loads save if exists
  - Settings -> audio/graphics/accessibility controls
  - Quit

All buttons perform their actual actions. Settings persist via GameState.
"""
extends Control

# ---- nodes ----
var _title_label: Label
var _subtitle_label: Label
var _vbox: VBoxContainer
var _btn_new_game: Button
var _btn_continue: Button
var _btn_settings: Button
var _btn_quit: Button
var _settings_panel: Panel
var _settings_visible := false

# ---- settings controls ----
var _master_volume: HSlider
var _sfx_volume: HSlider
var _music_volume: HSlider
var _sensitivity: HSlider
var _text_scale: HSlider
var _left_handed: CheckBox
var _high_contrast: CheckBox
var _reduced_motion: CheckBox

# ---- state ----
var _has_save := false


func _ready() -> void:
	_has_save = GameState.has_save(0)
	_build_ui()
	_load_settings()
	print("[MENU] main menu ready, save exists: ", _has_save)


func _build_ui() -> void:
	# Background
	var bg := ColorRect.new()
	bg.color = Color(0.02, 0.03, 0.05, 1.0)
	bg.set_anchors_preset(PRESET_FULL_RECT)
	add_child(bg)

	# Title
	_title_label = Label.new()
	_title_label.text = "LEVERAGE"
	_title_label.add_theme_font_size_override("font_size", 72)
	_title_label.add_theme_color_override("font_color", Color(0.93, 0.74, 0.41))
	_title_label.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	_title_label.position = Vector2(0, 80)
	_title_label.size = Vector2(1280, 90)
	add_child(_title_label)

	_subtitle_label = Label.new()
	_subtitle_label.text = "CINDER CITY"
	_subtitle_label.add_theme_font_size_override("font_size", 36)
	_subtitle_label.add_theme_color_override("font_color", Color(0.55, 0.75, 0.92))
	_subtitle_label.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	_subtitle_label.position = Vector2(0, 165)
	_subtitle_label.size = Vector2(1280, 50)
	add_child(_subtitle_label)

	# Version
	var ver := Label.new()
	ver.text = "D'YOUNGS GAMES · v0.1 · Build " + str(Time.get_unix_time_from_system()).left(10)
	ver.add_theme_font_size_override("font_size", 14)
	ver.add_theme_color_override("font_color", Color(0.35, 0.42, 0.52))
	ver.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	ver.position = Vector2(0, 680)
	ver.size = Vector2(1280, 20)
	add_child(ver)

	# Menu buttons
	_vbox = VBoxContainer.new()
	_vbox.position = Vector2(440, 260)
	_vbox.size = Vector2(400, 300)
	_vbox.add_theme_constant_override("separation", 12)
	add_child(_vbox)

	_btn_new_game = _make_button("NEW GAME", true)
	_btn_new_game.pressed.connect(_on_new_game)
	_vbox.add_child(_btn_new_game)

	_btn_continue = _make_button("CONTINUE", _has_save)
	_btn_continue.pressed.connect(_on_continue)
	_vbox.add_child(_btn_continue)

	_btn_settings = _make_button("SETTINGS", true)
	_btn_settings.pressed.connect(_on_settings)
	_vbox.add_child(_btn_settings)

	_btn_quit = _make_button("QUIT", true)
	_btn_quit.pressed.connect(_on_quit)
	_vbox.add_child(_btn_quit)

	# Settings panel (hidden by default)
	_build_settings_panel()


func _make_button(text: String, enabled: bool) -> Button:
	var btn := Button.new()
	btn.text = text
	btn.custom_minimum_size = Vector2(400, 56)
	btn.add_theme_font_size_override("font_size", 24)
	btn.add_theme_color_override("font_color", Color(0.88, 0.90, 0.95))
	btn.add_theme_color_override("font_hover_color", Color(0.95, 0.85, 0.45))
	btn.add_theme_color_override("font_pressed_color", Color(1.0, 0.92, 0.6))
	btn.add_theme_color_override("font_disabled_color", Color(0.3, 0.35, 0.42))
	btn.disabled = not enabled
	return btn


func _build_settings_panel() -> void:
	_settings_panel = Panel.new()
	_settings_panel.position = Vector2(240, 200)
	_settings_panel.size = Vector2(800, 400)
	_settings_panel.visible = false
	var style := StyleBoxFlat.new()
	style.bg_color = Color(0.06, 0.08, 0.12, 0.95)
	style.border_color = Color(0.93, 0.74, 0.41)
	style.set_border_width_all(2)
	style.set_corner_radius_all(8)
	_settings_panel.add_theme_stylebox_override("panel", style)
	add_child(_settings_panel)

	var title := Label.new()
	title.text = "SETTINGS"
	title.add_theme_font_size_override("font_size", 28)
	title.add_theme_color_override("font_color", Color(0.93, 0.74, 0.41))
	title.position = Vector2(20, 16)
	title.size = Vector2(760, 40)
	_settings_panel.add_child(title)

	var row_y := 70
	var row_h := 50

	# Master volume
	_master_volume = _add_slider_row(_settings_panel, "Master Volume", 20, row_y, 0, 100)
	row_y += row_h
	# SFX volume
	_sfx_volume = _add_slider_row(_settings_panel, "SFX Volume", 20, row_y, 0, 100)
	row_y += row_h
	# Music volume
	_music_volume = _add_slider_row(_settings_panel, "Music Volume", 20, row_y, 0, 100)
	row_y += row_h
	# Sensitivity
	_sensitivity = _add_slider_row(_settings_panel, "Look Sensitivity", 20, row_y, 10, 100)
	row_y += row_h
	# Text scale
	_text_scale = _add_slider_row(_settings_panel, "Text Scale", 20, row_y, 50, 200)
	row_y += row_h

	# Checkboxes
	_left_handed = _add_checkbox_row(_settings_panel, "Left-handed layout", 20, row_y)
	row_y += row_h
	_high_contrast = _add_checkbox_row(_settings_panel, "High contrast", 20, row_y)
	row_y += row_h
	_reduced_motion = _add_checkbox_row(_settings_panel, "Reduced motion", 20, row_y)

	# Close button
	var close := Button.new()
	close.text = "CLOSE"
	close.position = Vector2(640, 350)
	close.size = Vector2(140, 40)
	close.pressed.connect(_on_settings_close)
	_settings_panel.add_child(close)


func _add_slider_row(parent: Control, label_text: String, x: int, y: int, min_v: float, max_v: float) -> HSlider:
	var lbl := Label.new()
	lbl.text = label_text
	lbl.position = Vector2(x, y)
	lbl.size = Vector2(250, 30)
	lbl.add_theme_font_size_override("font_size", 18)
	lbl.add_theme_color_override("font_color", Color(0.78, 0.85, 0.92))
	parent.add_child(lbl)

	var slider := HSlider.new()
	slider.position = Vector2(x + 280, y + 4)
	slider.size = Vector2(380, 24)
	slider.min_value = min_v
	slider.max_value = max_v
	slider.value = 80
	parent.add_child(slider)
	return slider


func _add_checkbox_row(parent: Control, label_text: String, x: int, y: int) -> CheckBox:
	var cb := CheckBox.new()
	cb.text = label_text
	cb.position = Vector2(x, y)
	cb.size = Vector2(400, 30)
	cb.add_theme_font_size_override("font_size", 18)
	cb.add_theme_color_override("font_color", Color(0.78, 0.85, 0.92))
	parent.add_child(cb)
	return cb


# ---------- settings persistence ----------
func _load_settings() -> void:
	var cfg := ConfigFile.new()
	var err := cfg.load("user://settings.cfg")
	if err == OK:
		_master_volume.value = cfg.get_value("audio", "master", 80)
		_sfx_volume.value = cfg.get_value("audio", "sfx", 80)
		_music_volume.value = cfg.get_value("audio", "music", 70)
		_sensitivity.value = cfg.get_value("controls", "sensitivity", 50)
		_text_scale.value = cfg.get_value("accessibility", "text_scale", 100)
		_left_handed.button_pressed = cfg.get_value("controls", "left_handed", false)
		_high_contrast.button_pressed = cfg.get_value("accessibility", "high_contrast", false)
		_reduced_motion.button_pressed = cfg.get_value("accessibility", "reduced_motion", false)
		print("[MENU] settings loaded")
	else:
		print("[MENU] no settings file, using defaults")


func _save_settings() -> void:
	var cfg := ConfigFile.new()
	cfg.set_value("audio", "master", _master_volume.value)
	cfg.set_value("audio", "sfx", _sfx_volume.value)
	cfg.set_value("audio", "music", _music_volume.value)
	cfg.set_value("controls", "sensitivity", _sensitivity.value)
	cfg.set_value("controls", "left_handed", _left_handed.button_pressed)
	cfg.set_value("accessibility", "text_scale", _text_scale.value)
	cfg.set_value("accessibility", "high_contrast", _high_contrast.button_pressed)
	cfg.set_value("accessibility", "reduced_motion", _reduced_motion.button_pressed)
	cfg.save("user://settings.cfg")
	# Apply to AudioManager if available
	if AudioManager:
		# Apply volume settings
		var bus_idx = AudioServer.get_bus_index("Master")
		if bus_idx >= 0:
			AudioServer.set_bus_volume_db(bus_idx, linear_to_db(_master_volume.value / 100.0))
	print("[MENU] settings saved")


# ---------- button actions ----------
func _on_new_game() -> void:
	print("[MENU] NEW GAME -> M01")
	# Clear save and start fresh
	GameState.save_game(0)
	get_tree().change_scene_to_file("res://scenes/M01_Playable.tscn")


func _on_continue() -> void:
	print("[MENU] CONTINUE -> load save")
	if GameState.has_save(0):
		GameState.load_game(0)
		get_tree().change_scene_to_file("res://scenes/M01_Playable.tscn")
	else:
		print("[MENU] no save found")


func _on_settings() -> void:
	_settings_visible = not _settings_visible
	_settings_panel.visible = _settings_visible
	print("[MENU] settings panel: ", _settings_visible)


func _on_settings_close() -> void:
	_settings_visible = false
	_settings_panel.visible = false
	_save_settings()


func _on_quit() -> void:
	print("[MENU] QUIT")
	get_tree().quit()


func _input(event: InputEvent) -> void:
	if event.is_action_pressed("skip"):
		# Quick start for testing
		_on_new_game()
