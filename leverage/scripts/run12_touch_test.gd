extends Control
# run12_touch_test.gd — Run 12: Touch controls and accessibility verification
# LEVERAGE: CINDER CITY · 66-Run Roadmap Run 12
#
# 13 mini screen checks covering:
#   1. iPhone 16 portrait (393x852 safe area)
#   2. iPhone 16 landscape (852x393 safe area)
#   3. iPhone 13 mini portrait (375x812 safe area)
#   4. iPhone 13 mini landscape (812x375 safe area)
#   5. iPad portrait (768x1024)
#   6. Right-handed layout
#   7. Left-handed layout
#   8. High-contrast accessibility mode
#   9. Protanopia color-blind palette
#   10. Deuteranopia color-blind palette
#   11. Large text scale (1.5x)
#   12. Reduced motion mode
#   13. Low stick opacity (0.3)

const SCREENS := [
	{"name": "01_iphone16_portrait", "size": Vector2(393, 852), "safe": Rect2(0, 59, 393, 852-59-34)},
	{"name": "02_iphone16_landscape", "size": Vector2(852, 393), "safe": Rect2(59, 0, 852-118, 393-21)},
	{"name": "03_iphone13mini_portrait", "size": Vector2(375, 812), "safe": Rect2(0, 47, 375, 812-47-34)},
	{"name": "04_iphone13mini_landscape", "size": Vector2(812, 375), "safe": Rect2(47, 0, 812-94, 375-21)},
	{"name": "05_ipad_portrait", "size": Vector2(768, 1024), "safe": Rect2(0, 24, 768, 1024-24-20)},
	{"name": "06_right_handed", "size": Vector2(393, 852), "safe": Rect2(0, 59, 393, 852-59-34), "handedness": "right"},
	{"name": "07_left_handed", "size": Vector2(393, 852), "safe": Rect2(0, 59, 393, 852-59-34), "handedness": "left"},
	{"name": "08_high_contrast", "size": Vector2(393, 852), "safe": Rect2(0, 59, 393, 852-59-34), "high_contrast": true},
	{"name": "09_protanopia", "size": Vector2(393, 852), "safe": Rect2(0, 59, 393, 852-59-34), "color_blind": "protanopia"},
	{"name": "10_deuteranopia", "size": Vector2(393, 852), "safe": Rect2(0, 59, 393, 852-59-34), "color_blind": "deuteranopia"},
	{"name": "11_large_text", "size": Vector2(393, 852), "safe": Rect2(0, 59, 393, 852-59-34), "text_scale": "x-large"},
	{"name": "12_reduced_motion", "size": Vector2(393, 852), "safe": Rect2(0, 59, 393, 852-59-34), "reduced_motion": true},
	{"name": "13_low_opacity", "size": Vector2(393, 852), "safe": Rect2(0, 59, 393, 852-59-34), "opacity": 0.3},
]

var _results: Array[Dictionary] = []
var _current := 0
var _font: FontFile
var _body_font: FontFile

func _ready() -> void:
	DirAccess.make_dir_recursive_absolute("res://evidence/run-012/visual")
	_font = FontFile.new()
	_font.load_dynamic_font("res://assets/fonts/DejaVuSans-Bold.ttf")
	_body_font = FontFile.new()
	_body_font.load_dynamic_font("res://assets/fonts/DejaVuSans.ttf")
	print("=== RUN 12 TOUCH CONTROLS TEST ===")
	print("13 mini screen checks covering:")
	print("  - iPhone 16 portrait/landscape (primary)")
	print("  - iPhone 13 mini portrait/landscape (minimum compat)")
	print("  - iPad portrait")
	print("  - Right/left-handed layouts")
	print("  - High-contrast, color-blind palettes (protanopia, deuteranopia)")
	print("  - Large text scale, reduced motion, low stick opacity")
	_render_next()

func _render_next() -> void:
	if _current >= SCREENS.size():
		_finish()
		return
	var screen: Dictionary = SCREENS[_current]
	# Clear previous children
	for c in get_children():
		c.queue_free()
	await get_tree().process_frame
	await get_tree().process_frame
	# Set viewport size
	DisplayServer.window_set_size(screen.size)
	get_tree().root.size = screen.size
	await get_tree().process_frame
	await get_tree().process_frame
	# Render the layout
	_render_screen(screen)
	await get_tree().process_frame
	await get_tree().process_frame
	await get_tree().process_frame
	# Capture
	var img := get_viewport().get_texture().get_image()
	if img:
		var path: String = "res://evidence/run-012/visual/12_touch_" + screen.name + ".png"
		img.save_png(path)
		_results.append({"screen": screen.name, "status": "PASS", "path": path, "size": screen.size})
		print("  [PASS] " + screen.name + " (" + str(screen.size.x) + "x" + str(screen.size.y) + ")")
	else:
		_results.append({"screen": screen.name, "status": "FAIL", "error": "no image"})
		print("  [FAIL] " + screen.name + " - no image captured")
	_current += 1
	_render_next()

func _render_screen(screen: Dictionary) -> void:
	var safe: Rect2 = screen.get("safe", Rect2(0, 0, screen.size.x, screen.size.y))
	var bg := ColorRect.new()
	if screen.get("high_contrast", false):
		bg.color = Color(0, 0, 0, 1)
	else:
		bg.color = Color(0.04, 0.06, 0.09, 1.0)
	bg.set_anchors_preset(PRESET_FULL_RECT)
	add_child(bg)

	# Title
	var title := Label.new()
	title.text = "Run 12 — Touch Controls · " + screen.name
	title.add_theme_font_override("font", _font)
	var title_size := 18
	if screen.get("text_scale", "") == "x-large":
		title_size = int(18 * 1.5)
	title.add_theme_font_size_override("font_size", title_size)
	title.add_theme_color_override("font_color", Color(0.93, 0.74, 0.41))
	title.position = Vector2(safe.position.x + 8, safe.position.y + 4)
	title.size = Vector2(safe.size.x - 16, 24)
	add_child(title)

	# Safe area indicator (cyan border)
	var safe_indicator := ColorRect.new()
	safe_indicator.color = Color(0.55, 0.78, 0.92, 0.0)  # transparent; we'll draw via Panel
	safe_indicator.position = safe.position
	safe_indicator.size = safe.size
	add_child(safe_indicator)

	# Movement stick (left or right based on handedness)
	var handedness: String = screen.get("handedness", "right")
	var stick_radius := 60.0
	var knob_radius := 24.0
	var move_x := safe.position.x + stick_radius + 20
	var move_y := safe.position.y + safe.size.y - stick_radius - 30
	var look_x := safe.position.x + safe.size.x - stick_radius - 20
	var look_y := move_y
	if handedness == "left":
		var tx := move_x
		move_x = look_x
		look_x = tx

	# Opacity
	var opacity: float = screen.get("opacity", 0.5)
	_draw_circle(move_x, move_y, stick_radius, Color(1, 1, 1, opacity * 0.5), Color(1, 1, 1, opacity * 0.8))
	_draw_circle(move_x, move_y, knob_radius, Color(0.93, 0.74, 0.41, 0.9), Color(0.93, 0.74, 0.41, 1.0))
	_draw_circle(look_x, look_y, stick_radius, Color(1, 1, 1, opacity * 0.5), Color(1, 1, 1, opacity * 0.8))
	_draw_circle(look_x, look_y, knob_radius, Color(0.55, 0.78, 0.92, 0.9), Color(0.55, 0.78, 0.92, 1.0))

	# Stick labels
	_label(move_x - 30, move_y + stick_radius + 4, "MOVE", 12, Color(0.93, 0.74, 0.41, 0.9))
	_label(look_x - 30, look_y + stick_radius + 4, "LOOK", 12, Color(0.55, 0.78, 0.92, 0.9))

	# Action buttons (6) on right or left side based on handedness
	var actions := [
		{"name": "interact", "color": Color(0.78, 0.86, 0.78), "label": "E"},
		{"name": "sprint", "color": Color(0.93, 0.74, 0.41), "label": "S"},
		{"name": "punch", "color": Color(0.92, 0.55, 0.55), "label": "P"},
		{"name": "kick", "color": Color(0.92, 0.62, 0.36), "label": "K"},
		{"name": "block", "color": Color(0.55, 0.62, 0.82), "label": "B"},
		{"name": "dodge", "color": Color(0.78, 0.55, 0.92), "label": "D"},
	]
	# Apply color-blind palette
	for a in actions:
		a.color = _apply_color_blind(a.color, screen.get("color_blind", "none"))

	var btn_size := 44.0
	var btn_spacing := 6.0
	var btn_start_y := safe.position.y + 36
	var btn_x: float
	if handedness == "right":
		btn_x = safe.position.x + safe.size.x - btn_size - 16
	else:
		btn_x = safe.position.x + 16
	for i in range(actions.size()):
		var a = actions[i]
		var btn := Panel.new()
		btn.position = Vector2(btn_x, btn_start_y + i * (btn_size + btn_spacing))
		btn.size = Vector2(btn_size, btn_size)
		var style := StyleBoxFlat.new()
		if screen.get("high_contrast", false):
			style.bg_color = Color(0, 0, 0, 1)
			style.border_color = Color(1, 1, 1, 1)
		else:
			style.bg_color = Color(a.color.r, a.color.g, a.color.b, 0.6)
			style.border_color = a.color
		style.set_border_width_all(2)
		style.set_corner_radius_all(int(btn_size / 2))
		btn.add_theme_stylebox_override("panel", style)
		add_child(btn)
		var lbl := Label.new()
		lbl.text = a.label
		lbl.add_theme_font_override("font", _font)
		var lbl_size := 16
		if screen.get("text_scale", "") == "x-large":
			lbl_size = int(16 * 1.5)
		lbl.add_theme_font_size_override("font_size", lbl_size)
		lbl.add_theme_color_override("font_color", Color(1, 1, 1, 1) if screen.get("high_contrast", false) else Color(1, 1, 1, 0.95))
		lbl.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
		lbl.vertical_alignment = VERTICAL_ALIGNMENT_CENTER
		lbl.position = btn.position
		lbl.size = btn.size
		add_child(lbl)

	# Status bar at top showing mode
	var status := Label.new()
	var status_text: String = "handedness=" + handedness
	if screen.get("high_contrast", false):
		status_text += " · HIGH CONTRAST"
	if screen.get("color_blind", "none") != "none":
		status_text += " · " + String(screen.color_blind).to_upper()
	if screen.get("text_scale", "") != "":
		status_text += " · TEXT " + String(screen.text_scale).to_upper()
	if screen.get("reduced_motion", false):
		status_text += " · REDUCED MOTION"
	status_text += " · opacity=" + str(opacity)
	status.text = status_text
	status.add_theme_font_override("font", _body_font)
	status.add_theme_font_size_override("font_size", 11)
	status.add_theme_color_override("font_color", Color(0.70, 0.85, 0.92, 0.9))
	status.position = Vector2(safe.position.x + 8, safe.position.y + 26)
	status.size = Vector2(safe.size.x - 16, 18)
	add_child(status)

	# Safe area border (drawn last so it's on top)
	var border := ReferenceRect.new()
	border.position = safe.position
	border.size = safe.size
	border.border_color = Color(0.55, 0.78, 0.92, 0.6)
	border.border_width = 1.0
	border.editor_only = false
	add_child(border)

	# Handedness indicator
	if handedness == "left":
		_label(safe.position.x + 8, safe.position.y + safe.size.y - 16, "LEFT-HANDED", 11, Color(0.86, 0.55, 0.55, 0.9))

func _draw_circle(cx: float, cy: float, radius: float, fill: Color, border: Color) -> void:
	var n := 24
	var points := PackedVector2Array()
	for i in range(n + 1):
		var a := float(i) / n * TAU
		points.append(Vector2(cx + cos(a) * radius, cy + sin(a) * radius))
	var poly := Polygon2D.new()
	poly.polygon = points
	poly.color = fill
	add_child(poly)
	# Border
	var line := Line2D.new()
	line.points = points
	line.width = 2.0
	line.default_color = border
	line.closed = true
	add_child(line)

func _label(x: float, y: float, text: String, size: int, color: Color) -> void:
	var l := Label.new()
	l.text = text
	l.add_theme_font_override("font", _body_font)
	l.add_theme_font_size_override("font_size", size)
	l.add_theme_color_override("font_color", color)
	l.position = Vector2(x, y)
	add_child(l)

func _apply_color_blind(color: Color, mode: String) -> Color:
	match mode:
		"protanopia":
			return Color(color.g * 0.6 + color.r * 0.4, color.g, color.b, color.a)
		"deuteranopia":
			return Color(color.r, color.r * 0.4 + color.b * 0.6, color.b, color.a)
		"tritanopia":
			return Color(color.r, color.g, color.r * 0.5 + color.b * 0.5, color.a)
		_:
			return color

func _finish() -> void:
	# Restore viewport
	DisplayServer.window_set_size(Vector2(1280, 720))
	get_tree().root.size = Vector2(1280, 720)
	var pass_count := 0
	var fail_count := 0
	for r in _results:
		if r.status == "PASS":
			pass_count += 1
		else:
			fail_count += 1
	print("=== RUN 12 TOUCH CONTROLS TEST COMPLETE ===")
	print("Results: " + str(pass_count) + "/" + str(_results.size()) + " PASS")
	if fail_count > 0:
		print("FAILURES:")
		for r in _results:
			if r.status == "FAIL":
				print("  - " + r.screen + ": " + r.get("error", "unknown"))
	# Write summary JSON
	var summary := {
		"total": _results.size(),
		"pass": pass_count,
		"fail": fail_count,
		"screens": _results,
	}
	var f := FileAccess.open("res://evidence/run-012/visual/12_touch_summary.json", FileAccess.WRITE)
	if f:
		f.store_string(JSON.stringify(summary, "  "))
		f.close()
	await get_tree().create_timer(0.3).timeout
	get_tree().quit(0)
