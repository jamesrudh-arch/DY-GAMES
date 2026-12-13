extends Node3D
# OpeningCinematic.gd — ~30 second opening cinematic.
# Per OWNER_MASTER_SPEC §9: Marcus receives phone call, unknown caller, Theo alive.
# Uses the real Marcus character (marcus_hero.glb) in a warehouse environment.

const MARCUS_GLB := "res://assets/models/characters/marcus_hero.glb"
const DURATION := 30.0

var _camera: Camera3D
var _env: WorldEnvironment
var _light: DirectionalLight3D
var _marcus: Node3D
var _anim_player: AnimationPlayer
var _elapsed := 0.0
var _phase := 0  # 0=intro, 1=phone rings, 2=answer, 3=dialogue, 4=transition
var _subtitle: Label
var _subtitle_text := ""
var _subtitle_timer := 0.0


func _ready() -> void:
	Log.info("OpeningCinematic: starting (~30s)")
	_setup_environment()
	_setup_camera()
	_load_marcus()
	_setup_warehouse()
	_setup_subtitle()
	set_process(true)
	set_process_input(true)


func _setup_environment() -> void:
	_env = WorldEnvironment.new()
	var env := Environment.new()
	env.background_mode = Environment.BG_COLOR
	env.background_color = Color(0.02, 0.025, 0.04, 1.0)
	env.ambient_light_source = Environment.AMBIENT_SOURCE_COLOR
	env.ambient_light_color = Color(0.15, 0.16, 0.20, 1.0)
	env.ambient_light_energy = 0.4
	env.glow_enabled = true
	env.glow_intensity = 0.5
	_env.environment = env
	add_child(_env)

	# Dim warehouse light
	_light = DirectionalLight3D.new()
	_light.light_energy = 0.6
	_light.light_color = Color(1.0, 0.85, 0.6, 1.0)
	_light.rotation = Vector3(deg_to_rad(35), deg_to_rad(-30), 0)
	add_child(_light)


func _setup_camera() -> void:
	_camera = Camera3D.new()
	_camera.fov = 40
	add_child(_camera)
	# Camera starts at warehouse door, moves to Marcus
	_camera.global_position = Vector3(3.0, 1.6, 4.0)
	_camera.look_at(Vector3(0, 1.0, 0))


func _load_marcus() -> void:
	var packed := load(MARCUS_GLB) as PackedScene
	if packed == null:
		Log.error("OpeningCinematic: failed to load Marcus GLB")
		return
	_marcus = packed.instantiate() as Node3D
	add_child(_marcus)
	_marcus.global_position = Vector3(0, 0, 0)
	_marcus.rotation = Vector3(0, deg_to_rad(180), 0)  # face camera
	# Find and play idle animation
	_anim_player = _find_animation_player(_marcus)
	if _anim_player:
		var anims := _anim_player.get_animation_list()
		Log.info("OpeningCinematic: Marcus has %d animations" % anims.size())
		if "idle" in anims:
			_anim_player.play("idle")
		elif anims.size() > 0:
			_anim_player.play(anims[0])


func _setup_warehouse() -> void:
	# Simple warehouse floor (placeholder geometry — will be replaced with real warehouse in district build)
	var floor_mesh := BoxMesh.new()
	floor_mesh.size = Vector3(12, 0.1, 12)
	var floor_mi := MeshInstance3D.new()
	floor_mi.mesh = floor_mesh
	floor_mi.position = Vector3(0, 0, 0)
	var floor_mat := StandardMaterial3D.new()
	floor_mat.albedo_color = Color(0.15, 0.14, 0.12, 1.0)
	floor_mat.roughness = 0.9
	floor_mi.material_override = floor_mat
	add_child(floor_mi)

	# Back wall
	var wall_mesh := BoxMesh.new()
	wall_mesh.size = Vector3(12, 4, 0.1)
	var wall_mi := MeshInstance3D.new()
	wall_mi.mesh = wall_mesh
	wall_mi.position = Vector3(0, 2, -5)
	var wall_mat := StandardMaterial3D.new()
	wall_mat.albedo_color = Color(0.10, 0.10, 0.12, 1.0)
	wall_mat.roughness = 0.85
	wall_mi.material_override = wall_mat
	add_child(wall_mi)


func _setup_subtitle() -> void:
	_subtitle = Label.new()
	_subtitle.text = ""
	_subtitle.set_anchors_preset(Control.PRESET_BOTTOM_WIDE)
	_subtitle.offset_top = -120
	_subtitle.offset_bottom = -40
	_subtitle.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	_subtitle.vertical_alignment = VERTICAL_ALIGNMENT_CENTER
	_subtitle.add_theme_font_size_override("font_size", 20)
	_subtitle.add_theme_color_override("font_color", Color(0.92, 0.93, 0.95))
	_subtitle.add_theme_color_override("font_shadow_color", Color(0, 0, 0, 0.8))
	_subtitle.add_theme_constant_override("shadow_offset_x", 2)
	_subtitle.add_theme_constant_override("shadow_offset_y", 2)
	add_child(_subtitle)


func _find_animation_player(node: Node) -> AnimationPlayer:
	if node is AnimationPlayer:
		return node
	for child in node.get_children():
		var found := _find_animation_player(child)
		if found:
			return found
	return null


func _process(delta: float) -> void:
	_elapsed += delta
	_subtitle_timer += delta

	# Cinematic phases
	if _phase == 0 and _elapsed > 2.0:
		_phase = 1
		_subtitle_text = "ASHFIELD DISTRICT — WAREHOUSE HOME"
		_subtitle_timer = 0
	elif _phase == 1 and _elapsed > 6.0:
		_phase = 2
		_subtitle_text = "[Phone ringing]"
		_subtitle_timer = 0
		# Camera moves closer to Marcus
		var tw := create_tween()
		tw.tween_property(_camera, "global_position", Vector3(1.5, 1.5, 2.5), 2.0)
		tw.parallel().tween_method(_camera_look_at_marcus, 0.0, 1.0, 2.0)
	elif _phase == 2 and _elapsed > 9.0:
		_phase = 3
		# Marcus answers phone
		if _anim_player:
			var anims := _anim_player.get_animation_list()
			if "phone_use" in anims:
				_anim_player.play("phone_use")
		_subtitle_text = "MARCUS: Hello?"
		_subtitle_timer = 0
	elif _phase == 3 and _elapsed > 12.0:
		_subtitle_text = "UNKNOWN CALLER: Your brother is alive."
		_subtitle_timer = 0
	elif _phase == 3 and _elapsed > 16.0:
		_subtitle_text = "UNKNOWN CALLER: Theo is alive. But he owes a debt he can't pay."
		_subtitle_timer = 0
	elif _phase == 3 and _elapsed > 20.0:
		_subtitle_text = "UNKNOWN CALLER: Everyone has something on you, Marcus."
		_subtitle_timer = 0
	elif _phase == 3 and _elapsed > 24.0:
		_subtitle_text = "UNKNOWN CALLER: Find him. Before someone else does."
		_subtitle_timer = 0
	elif _phase == 3 and _elapsed > 28.0:
		_phase = 4
		_subtitle_text = "[Call ends]"
		_subtitle_timer = 0

	# Update subtitle display
	if _subtitle_timer < 0.1:
		_subtitle.text = _subtitle_text
		_subtitle.modulate.a = 0.0
	elif _subtitle_timer < 0.5:
		_subtitle.modulate.a = _subtitle_timer / 0.5
	else:
		_subtitle.modulate.a = 1.0

	# End cinematic
	if _elapsed >= DURATION:
		_advance()


func _camera_look_at_marcus(_t: float) -> void:
	_camera.look_at(Vector3(0, 1.2, 0))


func _input(event: InputEvent) -> void:
	if event.is_action_pressed("skip"):
		_skip()


func _skip() -> void:
	Log.info("OpeningCinematic: skipped at %.1fs" % _elapsed)
	_advance()


func _advance() -> void:
	Log.info("OpeningCinematic: complete, transitioning to Mission 01")
	Bus.opening_cinematic_completed.emit()
	# Save initial game state
	_save_initial_state()
	Trans.load_scene("res://scenes/Mission01.tscn")


func _save_initial_state() -> void:
	State.current_mission_id = "M01"
	State.current_district = "Ashfield"
	State.current_act = 1
	State.player_health = 100.0
	var save_data := {
		"current_mission": State.current_mission_id,
		"current_district": State.current_district,
		"current_act": State.current_act,
		"completed_missions": State.completed_missions,
		"evidence": State.evidence,
		"player_health": State.player_health,
	}
	var file := FileAccess.open("user://savegame.json", FileAccess.WRITE)
	if file:
		file.store_string(JSON.stringify(save_data))
		file.close()
		Log.info("OpeningCinematic: initial save created")
