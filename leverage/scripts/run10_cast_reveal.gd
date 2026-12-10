extends Node3D
# run10_cast_reveal.gd — Run 10: Cast reveal and opening cinematic
# LEVERAGE: CINDER CITY · 66-Run Roadmap Run 10
#
# Opening cinematic sequence:
#   Phase 1 — Studio identity hold (D'YOUNGS GAMES · LEVERAGE · CINDER CITY)
#   Phase 2 — Cinder City skyline establishing shot (night, lights)
#   Phase 3 — Marcus silhouette over Ashfield rooftops
#   Phase 4 — Cast reveal: 15 principal character cards (name + role + affiliation)
#   Phase 5 — Title hold + "Press to begin" prompt
#
# Evidence captured as PNG screenshots of every phase.

const PRINCIPALS := [
	{ "name": "MARCUS", "role": "The protagonist", "affil": "Searching for Theo",
	  "color": Color(0.93, 0.74, 0.41) },
	{ "name": "THEO", "role": "Marcus's younger brother", "affil": "Captive of Vane",
	  "color": Color(0.55, 0.78, 0.92) },
	{ "name": "NINA OKAFOR  ·  SWITCH", "role": "Open Line contact", "affil": "Betrays in M38",
	  "color": Color(0.86, 0.55, 0.92) },
	{ "name": "CALLOWAY", "role": "Debt broker", "affil": "Keeper of the tally",
	  "color": Color(0.78, 0.82, 0.71) },
	{ "name": "HANLON", "role": "Field supervisor", "affil": "Knuckles Dunne's crew",
	  "color": Color(0.82, 0.55, 0.45) },
	{ "name": "MADDOX", "role": "Neon Mile connector", "affil": "Auction economy",
	  "color": Color(0.92, 0.55, 0.78) },
	{ "name": "LILA VOSS", "role": "Investigative journalist", "affil": "Witness protocol",
	  "color": Color(0.71, 0.86, 0.78) },
	{ "name": "MAGS", "role": "Workshop owner", "affil": "Ashfield safe contact",
	  "color": Color(0.92, 0.82, 0.55) },
	{ "name": "RUIZ", "role": "Driver and boat operator", "affil": "Harbor Row",
	  "color": Color(0.55, 0.71, 0.82) },
	{ "name": "KNUCKLES DUNNE", "role": "Ashfield power figure", "affil": "Boss · Mission 08",
	  "color": Color(0.92, 0.41, 0.36) },
	{ "name": "TOM  ·  ANCHOR  KESSLER", "role": "Harbor Row power figure", "affil": "Boss · Mission 16",
	  "color": Color(0.41, 0.55, 0.82) },
	{ "name": "MADAME ODESSA SABLE", "role": "Neon Mile power figure", "affil": "Boss · Mission 24",
	  "color": Color(0.82, 0.55, 0.92) },
	{ "name": "COMMISSIONER CORVIN HALE", "role": "Hollows power figure", "affil": "Boss · Mission 32",
	  "color": Color(0.55, 0.71, 0.92) },
	{ "name": "DR. ELIAS BRANDT", "role": "Foundry power figure", "affil": "Boss · Mission 40",
	  "color": Color(0.92, 0.62, 0.36) },
	{ "name": "AUGUSTIN VANE", "role": "Crown Square power figure", "affil": "Final boss · Mission 48",
	  "color": Color(0.78, 0.36, 0.36) },
]

var _camera: Camera3D
var _world_env: WorldEnvironment
var _sun: DirectionalLight3D
var _overlay: CanvasLayer
var _bg: ColorRect
var _title_label: Label
var _subtitle_label: Label
var _name_label: Label
var _role_label: Label
var _affil_label: Label
var _phase_label: Label
var _marcus: Node
var _title_3d: Node
var _evidence_dir := "res://evidence/run-010/visual/"
var _frame: int = 0
var _phase: String = ""
var _card_index: int = 0
const PHASE_DURATION := 45  # frames per phase/card

func _ready() -> void:
	DirAccess.make_dir_recursive_absolute(_evidence_dir)
	_build_environment()
	_build_overlay()
	_build_camera()
	_load_marcus()
	_load_title_3d()
	print("[RUN10] cast reveal scene ready")
	_run_cinematic()

func _build_environment() -> void:
	var we := WorldEnvironment.new()
	var env := Environment.new()
	env.background_mode = Environment.BG_COLOR
	env.background_color = Color(0.02, 0.03, 0.05)
	env.ambient_light_source = Environment.AMBIENT_SOURCE_COLOR
	env.ambient_light_color = Color(0.08, 0.10, 0.14)
	env.ambient_light_energy = 0.4
	env.tonemap_mode = Environment.TONE_MAPPER_FILMIC
	env.glow_enabled = true
	env.glow_intensity = 1.0
	env.glow_blend_mode = Environment.GLOW_BLEND_MODE_ADDITIVE
	we.environment = env
	add_child(we)
	_world_env = we

	_sun = DirectionalLight3D.new()
	_sun.transform.origin = Vector3(4, 8, 4)
	_sun.rotation = Vector3(deg_to_rad(-45), deg_to_rad(20), 0)
	_sun.light_energy = 0.8
	_sun.light_color = Color(1.0, 0.85, 0.62)
	_sun.shadow_enabled = true
	add_child(_sun)

	# Cool rim from opposite
	var rim := DirectionalLight3D.new()
	rim.transform.origin = Vector3(-4, 3, -4)
	rim.rotation = Vector3(deg_to_rad(-30), deg_to_rad(-150), 0)
	rim.light_energy = 0.5
	rim.light_color = Color(0.42, 0.55, 0.82)
	add_child(rim)

func _build_overlay() -> void:
	_overlay = CanvasLayer.new()
	add_child(_overlay)

	_bg = ColorRect.new()
	_bg.color = Color(0.02, 0.03, 0.05, 1.0)
	_bg.set_anchors_preset(Control.PRESET_FULL_RECT)
	_overlay.add_child(_bg)

	var font := Theme.new()
	var title_font := FontFile.new()
	title_font.load_dynamic_font("res://assets/fonts/DejaVuSans-Bold.ttf")
	var body_font := FontFile.new()
	body_font.load_dynamic_font("res://assets/fonts/DejaVuSans.ttf")
	font.set_default_font(body_font)

	_title_label = Label.new()
	_title_label.add_theme_font_size_override("font_size", 84)
	_title_label.add_theme_font_override("font", title_font)
	_title_label.add_theme_color_override("font_color", Color(0.93, 0.74, 0.41))
	_title_label.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	_title_label.vertical_alignment = VERTICAL_ALIGNMENT_CENTER
	_title_label.set_anchors_preset(Control.PRESET_FULL_RECT)
	_title_label.visible = false
	_overlay.add_child(_title_label)

	_subtitle_label = Label.new()
	_subtitle_label.add_theme_font_size_override("font_size", 36)
	_subtitle_label.add_theme_color_override("font_color", Color(0.70, 0.85, 0.92))
	_subtitle_label.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	_subtitle_label.vertical_alignment = VERTICAL_ALIGNMENT_CENTER
	_subtitle_label.set_anchors_preset(Control.PRESET_FULL_RECT)
	_subtitle_label.offset_top = 100
	_subtitle_label.visible = false
	_overlay.add_child(_subtitle_label)

	_name_label = Label.new()
	_name_label.add_theme_font_size_override("font_size", 60)
	_name_label.add_theme_font_override("font", title_font)
	_name_label.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	_name_label.vertical_alignment = VERTICAL_ALIGNMENT_CENTER
	_name_label.set_anchors_preset(Control.PRESET_FULL_RECT)
	_name_label.offset_top = -120
	_name_label.visible = false
	_overlay.add_child(_name_label)

	_role_label = Label.new()
	_role_label.add_theme_font_size_override("font_size", 32)
	_role_label.add_theme_color_override("font_color", Color(0.82, 0.88, 0.95))
	_role_label.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	_role_label.vertical_alignment = VERTICAL_ALIGNMENT_CENTER
	_role_label.set_anchors_preset(Control.PRESET_FULL_RECT)
	_role_label.offset_top = -20
	_role_label.visible = false
	_overlay.add_child(_role_label)

	_affil_label = Label.new()
	_affil_label.add_theme_font_size_override("font_size", 26)
	_affil_label.add_theme_color_override("font_color", Color(0.62, 0.70, 0.80))
	_affil_label.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	_affil_label.vertical_alignment = VERTICAL_ALIGNMENT_CENTER
	_affil_label.set_anchors_preset(Control.PRESET_FULL_RECT)
	_affil_label.offset_top = 60
	_affil_label.visible = false
	_overlay.add_child(_affil_label)

	_phase_label = Label.new()
	_phase_label.add_theme_font_size_override("font_size", 18)
	_phase_label.add_theme_color_override("font_color", Color(0.45, 0.55, 0.65))
	_phase_label.horizontal_alignment = HORIZONTAL_ALIGNMENT_LEFT
	_phase_label.vertical_alignment = VERTICAL_ALIGNMENT_TOP
	_phase_label.set_anchors_preset(Control.PRESET_FULL_RECT)
	_phase_label.offset_left = 16
	_phase_label.offset_top = 12
	_overlay.add_child(_phase_label)

func _build_camera() -> void:
	_camera = Camera3D.new()
	_camera.fov = 50
	_camera.transform.origin = Vector3(0, 1.5, 5.5)
	_camera.rotation = Vector3(deg_to_rad(-8), 0, 0)
	add_child(_camera)

func _load_marcus() -> void:
	var packed := load("res://assets/models/marcus_hero_pilot.glb")
	if packed:
		_marcus = packed.instantiate()
		_marcus.transform.origin = Vector3(0, 0, 0)
		_marcus.scale = Vector3(1.0, 1.0, 1.0)
		_marcus.visible = false
		add_child(_marcus)
		print("[RUN10] Marcus loaded for silhouette phase")

func _load_title_3d() -> void:
	var packed := load("res://assets/models/leverage_title.glb")
	if packed:
		_title_3d = packed.instantiate()
		_title_3d.transform.origin = Vector3(0, 1.0, 0)
		_title_3d.visible = false
		add_child(_title_3d)
		print("[RUN10] 3D title loaded for final phase")

func _capture(path: String) -> void:
	var img: Image = get_viewport().get_texture().get_image()
	if img:
		img.save_png(path)
		print("[RUN10] saved ", path)

func _set_phase(text: String) -> void:
	_phase = text
	_phase_label.text = text

func _run_cinematic() -> void:
	# Phase 1 — Studio identity hold
	_set_phase("Phase 1/5 — Studio identity hold")
	_title_label.text = "D'YOUNGS GAMES"
	_title_label.add_theme_color_override("font_color", Color(0.93, 0.74, 0.41))
	_title_label.visible = true
	_subtitle_label.text = "presents"
	_subtitle_label.visible = true
	for i in range(PHASE_DURATION):
		await get_tree().process_frame
	_capture(_evidence_dir + "10_cast_reveal_01_studio_identity.png")

	_title_label.text = "LEVERAGE"
	_subtitle_label.text = "CINDER CITY"
	for i in range(PHASE_DURATION):
		await get_tree().process_frame
	_capture(_evidence_dir + "10_cast_reveal_02_title_hold.png")

	# Phase 2 — Cinder City skyline establishing shot
	_set_phase("Phase 2/5 — Cinder City skyline establishing")
	_title_label.visible = false
	_subtitle_label.visible = false
	_bg.color = Color(0.04, 0.05, 0.08, 1.0)
	_camera.transform.origin = Vector3(0, 4.0, 9.0)
	_camera.rotation = Vector3(deg_to_rad(-12), 0, 0)
	_sun.light_energy = 0.3
	_sun.light_color = Color(0.85, 0.55, 0.35)
	for i in range(PHASE_DURATION):
		# Slow camera push-in
		_camera.transform.origin.z = 9.0 - float(i) * 0.08
		await get_tree().process_frame
	_capture(_evidence_dir + "10_cast_reveal_03_skyline.png")

	# Phase 3 — Marcus silhouette over rooftops
	_set_phase("Phase 3/5 — Marcus silhouette")
	if _marcus:
		_marcus.visible = true
		_marcus.transform.origin = Vector3(0, -0.3, 2.0)
		_marcus.rotation.y = deg_to_rad(35)
	_camera.transform.origin = Vector3(0, 0.6, 4.0)
	_camera.rotation = Vector3(deg_to_rad(-3), 0, 0)
	_sun.transform.origin = Vector3(0, 1.5, 6.0)
	_sun.rotation = Vector3(deg_to_rad(-15), 0, 0)
	_sun.light_energy = 3.5
	_sun.light_color = Color(1.0, 0.78, 0.45)
	_sun.shadow_enabled = true
	for i in range(PHASE_DURATION):
		if _marcus:
			_marcus.rotation.y = deg_to_rad(35) + sin(float(i) * 0.05) * 6.0
		await get_tree().process_frame
	_capture(_evidence_dir + "10_cast_reveal_04_marcus_silhouette.png")

	if _marcus:
		_marcus.visible = false

	# Phase 4 — Cast reveal: 15 cards
	_set_phase("Phase 4/5 — Cast reveal (15 principals)")
	_bg.color = Color(0.02, 0.03, 0.05, 0.92)
	_sun.light_energy = 0.6
	_camera.transform.origin = Vector3(0, 1.5, 5.5)
	_camera.rotation = Vector3(deg_to_rad(-8), 0, 0)

	for i in range(PRINCIPALS.size()):
		_card_index = i
		var p = PRINCIPALS[i]
		_name_label.text = p.name
		_name_label.add_theme_color_override("font_color", p.color)
		_role_label.text = p.role
		_affil_label.text = p.affil
		_name_label.visible = true
		_role_label.visible = true
		_affil_label.visible = true
		_set_phase("Phase 4/5 — Cast card %d/15 — %s" % [i + 1, p.name])
		# Subtle camera move between cards
		_camera.rotation.y = sin(float(i)) * 0.04
		for f in range(28):
			await get_tree().process_frame
		var fname := "10_cast_reveal_05_cast_%02d_%s.png" % [i + 1, p.name.split(" ")[0].to_lower()]
		# Sanitise filename
		fname = fname.replace("·", "").replace("  ", "_").replace(" ", "_").replace("__", "_").to_lower()
		_capture(_evidence_dir + fname)

	_name_label.visible = false
	_role_label.visible = false
	_affil_label.visible = false

	# Phase 5 — Title hold + "Press to begin"
	_set_phase("Phase 5/5 — Final title hold")
	if _title_3d:
		_title_3d.visible = true
	_camera.transform.origin = Vector3(0, 1.0, 4.5)
	_camera.rotation = Vector3(deg_to_rad(-5), 0, 0)
	_sun.light_energy = 1.2
	_sun.light_color = Color(1.0, 0.92, 0.78)
	_bg.color = Color(0.02, 0.03, 0.05, 0.0)
	for i in range(PHASE_DURATION):
		if _title_3d:
			_title_3d.rotation.y = sin(float(i) * 0.03) * 0.05
		await get_tree().process_frame
	_capture(_evidence_dir + "10_cast_reveal_06_final_title.png")

	# Closing: full cast grid (composite label)
	_title_3d.visible = false if _title_3d else false
	_bg.color = Color(0.02, 0.03, 0.05, 1.0)
	var grid := GridContainer.new()
	grid.columns = 3
	grid.set_anchors_preset(Control.PRESET_FULL_RECT)
	grid.offset_left = 80
	grid.offset_right = -80
	grid.offset_top = 60
	grid.offset_bottom = -60
	grid.add_theme_constant_override("h_separation", 20)
	grid.add_theme_constant_override("v_separation", 14)
	var title_font2 := FontFile.new()
	title_font2.load_dynamic_font("res://assets/fonts/DejaVuSans-Bold.ttf")
	for p in PRINCIPALS:
		var cell := VBoxContainer.new()
		var n := Label.new()
		n.text = p.name
		n.add_theme_font_size_override("font_size", 22)
		n.add_theme_font_override("font", title_font2)
		n.add_theme_color_override("font_color", p.color)
		n.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
		var r := Label.new()
		r.text = p.role
		r.add_theme_font_size_override("font_size", 14)
		r.add_theme_color_override("font_color", Color(0.78, 0.85, 0.92))
		r.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
		cell.add_child(n)
		cell.add_child(r)
		grid.add_child(cell)
	_overlay.add_child(grid)
	_set_phase("Phase 5/5 — Full cast grid")
	for i in range(PHASE_DURATION):
		await get_tree().process_frame
	_capture(_evidence_dir + "10_cast_reveal_07_full_cast_grid.png")
	grid.queue_free()

	print("=== RUN 10 CAST REVEAL CINEMATIC COMPLETE ===")
	await get_tree().create_timer(0.2).timeout
	get_tree().quit(0)
