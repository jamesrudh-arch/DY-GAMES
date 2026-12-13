extends Node3D
# Mission01.gd — M01: The Empty Room.
# Per OWNER_MASTER_SPEC §4: Marcus returns to warehouse home, finds room stripped,
# phone charging, unknown caller confirms Theo alive.
#
# This is the first playable sequence (vertical slice per Owner Directive §6):
# - Functional player movement (WASD + analog)
# - Third-person camera
# - Interaction system (approach phone, press interact)
# - Mission objective (find the phone, answer the call)
# - Mission completion (dialogue ends, objective complete)
# - UI (objective text, interaction prompt)

const MARCUS_GLB := "res://assets/models/characters/marcus_hero.glb"

var _camera: Camera3D
var _env: WorldEnvironment
var _light: DirectionalLight3D
var _marcus: Node3D
var _anim_player: AnimationPlayer
var _phone: MeshInstance3D
var _objective_label: Label
var _prompt_label: Label
var _dialogue_label: Label

var _player_pos := Vector3(0, 0, 3.0)
var _player_rot := 0.0
var _move_speed := 3.0
var _camera_offset := Vector3(0, 2.5, 5.0)
var _phone_pos := Vector3(0, 0.8, -3.0)
var _interact_distance := 1.5
var _can_interact := false
var _is_interacting := false
var _dialogue_step := 0
var _mission_complete := false


func _ready() -> void:
	Log.info("Mission01: The Empty Room — starting")
	_setup_environment()
	_setup_camera()
	_load_marcus()
	_setup_warehouse()
	_setup_phone()
	_setup_ui()
	set_process(true)
	set_process_input(true)
	Bus.mission_started.emit("M01")


func _setup_environment() -> void:
	_env = WorldEnvironment.new()
	var env := Environment.new()
	env.background_mode = Environment.BG_COLOR
	env.background_color = Color(0.03, 0.035, 0.05, 1.0)
	env.ambient_light_source = Environment.AMBIENT_SOURCE_COLOR
	env.ambient_light_color = Color(0.2, 0.2, 0.25, 1.0)
	env.ambient_light_energy = 0.5
	_env.environment = env
	add_child(_env)

	_light = DirectionalLight3D.new()
	_light.light_energy = 0.8
	_light.light_color = Color(1.0, 0.9, 0.7, 1.0)
	_light.rotation = Vector3(deg_to_rad(40), deg_to_rad(-20), 0)
	add_child(_light)


func _setup_camera() -> void:
	_camera = Camera3D.new()
	_camera.fov = 55
	add_child(_camera)
	_update_camera()


func _load_marcus() -> void:
	var packed := load(MARCUS_GLB) as PackedScene
	if packed == null:
		Log.error("Mission01: failed to load Marcus GLB")
		return
	_marcus = packed.instantiate() as Node3D
	add_child(_marcus)
	_marcus.global_position = _player_pos
	_anim_player = _find_animation_player(_marcus)
	if _anim_player:
		var anims := _anim_player.get_animation_list()
		if "idle" in anims:
			_anim_player.play("idle")


func _setup_warehouse() -> void:
	# Floor
	var floor_mesh := BoxMesh.new()
	floor_mesh.size = Vector3(10, 0.1, 10)
	var floor_mi := MeshInstance3D.new()
	floor_mi.mesh = floor_mesh
	floor_mi.position = Vector3(0, 0, 0)
	var floor_mat := StandardMaterial3D.new()
	floor_mat.albedo_color = Color(0.18, 0.16, 0.14, 1.0)
	floor_mat.roughness = 0.9
	floor_mi.material_override = floor_mat
	add_child(floor_mi)

	# Walls
	for wall_data in [
		[Vector3(0, 2, -5), Vector3(10, 4, 0.1)],
		[Vector3(-5, 2, 0), Vector3(0.1, 4, 10)],
		[Vector3(5, 2, 0), Vector3(0.1, 4, 10)],
	]:
		var wm := BoxMesh.new()
		wm.size = wall_data[1]
		var wmi := MeshInstance3D.new()
		wmi.mesh = wm
		wmi.position = wall_data[0]
		var wmat := StandardMaterial3D.new()
		wmat.albedo_color = Color(0.12, 0.11, 0.10, 1.0)
		wmat.roughness = 0.85
		wmi.material_override = wmat
		add_child(wmi)


func _setup_phone() -> void:
	# A phone on a table (charging) — the mission objective
	var phone_mesh := BoxMesh.new()
	phone_mesh.size = Vector3(0.15, 0.02, 0.08)
	_phone = MeshInstance3D.new()
	_phone.mesh = phone_mesh
	_phone.position = _phone_pos
	var phone_mat := StandardMaterial3D.new()
	phone_mat.albedo_color = Color(0.05, 0.05, 0.08, 1.0)
	phone_mat.emission_enabled = true
	phone_mat.emission = Color(0.2, 0.4, 0.6, 1.0)
	phone_mat.emission_energy_multiplier = 1.5
	_phone.material_override = phone_mat
	add_child(_phone)

	# Table under the phone
	var table_mesh := BoxMesh.new()
	table_mesh.size = Vector3(0.6, 0.7, 0.4)
	var table_mi := MeshInstance3D.new()
	table_mi.mesh = table_mesh
	table_mi.position = Vector3(_phone_pos.x, 0.35, _phone_pos.z)
	var table_mat := StandardMaterial3D.new()
	table_mat.albedo_color = Color(0.25, 0.20, 0.15, 1.0)
	table_mat.roughness = 0.7
	table_mi.material_override = table_mat
	add_child(table_mi)


func _setup_ui() -> void:
	# Objective label (top)
	_objective_label = Label.new()
	_objective_label.text = "Objective: Find the phone and answer the call"
	_objective_label.set_anchors_preset(Control.PRESET_TOP_WIDE)
	_objective_label.offset_left = 20
	_objective_label.offset_top = 20
	_objective_label.offset_right = -20
	_objective_label.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	_objective_label.add_theme_font_size_override("font_size", 18)
	_objective_label.add_theme_color_override("font_color", Color(0.95, 0.82, 0.38))
	_objective_label.add_theme_color_override("font_shadow_color", Color(0, 0, 0, 0.8))
	add_child(_objective_label)

	# Interaction prompt (bottom center)
	_prompt_label = Label.new()
	_prompt_label.text = ""
	_prompt_label.set_anchors_preset(Control.PRESET_BOTTOM_WIDE)
	_prompt_label.offset_top = -80
	_prompt_label.offset_bottom = -30
	_prompt_label.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	_prompt_label.add_theme_font_size_override("font_size", 20)
	_prompt_label.add_theme_color_override("font_color", Color(0.92, 0.93, 0.95))
	add_child(_prompt_label)

	# Dialogue label (bottom, larger)
	_dialogue_label = Label.new()
	_dialogue_label.text = ""
	_dialogue_label.set_anchors_preset(Control.PRESET_BOTTOM_WIDE)
	_dialogue_label.offset_top = -140
	_dialogue_label.offset_bottom = -60
	_dialogue_label.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	_dialogue_label.vertical_alignment = VERTICAL_ALIGNMENT_CENTER
	_dialogue_label.add_theme_font_size_override("font_size", 22)
	_dialogue_label.add_theme_color_override("font_color", Color(0.95, 0.95, 0.95))
	_dialogue_label.add_theme_color_override("font_shadow_color", Color(0, 0, 0, 0.9))
	_dialogue_label.visible = false
	add_child(_dialogue_label)


func _find_animation_player(node: Node) -> AnimationPlayer:
	if node is AnimationPlayer:
		return node
	for child in node.get_children():
		var found := _find_animation_player(child)
		if found:
			return found
	return null


func _process(delta: float) -> void:
	if _mission_complete:
		return

	if not _is_interacting:
		_handle_movement(delta)
		_check_interaction()

	_update_camera()

	# Play walk/idle based on movement
	if _anim_player:
		var current := _anim_player.current_animation
		if _player_pos.distance_to(Vector3(_player_pos.x, 0, _player_pos.z)) > 0.01:
			pass  # movement handled in _handle_movement


func _handle_movement(delta: float) -> void:
	var input_dir := Vector2.ZERO
	if Input.is_action_pressed("move_forward") or Input.is_key_pressed(KEY_W):
		input_dir.y -= 1
	if Input.is_key_pressed(KEY_S):
		input_dir.y += 1
	if Input.is_key_pressed(KEY_A):
		input_dir.x -= 1
	if Input.is_key_pressed(KEY_D):
		input_dir.x += 1

	if input_dir.length() > 0:
		input_dir = input_dir.normalized()
		var move := Vector3(input_dir.x, 0, input_dir.y) * _move_speed * delta
		_player_pos += move
		_player_pos.x = clamp(_player_pos.x, -4.5, 4.5)
		_player_pos.z = clamp(_player_pos.z, -4.5, 4.5)
		# Rotate Marcus to face movement direction
		_player_rot = atan2(input_dir.x, input_dir.y)
		# Play walk animation
		if _anim_player and _anim_player.current_animation != "walk_fwd":
			if "walk_fwd" in _anim_player.get_animation_list():
				_anim_player.play("walk_fwd")
	else:
		# Play idle
		if _anim_player and _anim_player.current_animation != "idle":
			if "idle" in _anim_player.get_animation_list():
				_anim_player.play("idle")

	if _marcus:
		_marcus.global_position = _player_pos
		_marcus.rotation = Vector3(0, _player_rot, 0)


func _check_interaction() -> void:
	var dist := _player_pos.distance_to(_phone_pos)
	_can_interact = dist < _interact_distance
	if _can_interact:
		_prompt_label.text = "Press E / Tap to answer the phone"
		Bus.interaction_prompt_shown.emit("answer_phone")
	else:
		_prompt_label.text = ""
		Bus.interaction_prompt_hidden.emit()


func _update_camera() -> void:
	_camera.global_position = _player_pos + _camera_offset
	_camera.look_at(_player_pos + Vector3(0, 1.0, 0))


func _input(event: InputEvent) -> void:
	if _mission_complete:
		return
	if _can_interact and (event.is_action_pressed("advance") or (event is InputEventKey and event.keycode == KEY_E)):
		_start_interaction()
	if _is_interacting and (event.is_action_pressed("advance") or (event is InputEventKey and event.keycode == KEY_E)):
		_advance_dialogue()


func _start_interaction() -> void:
	if _is_interacting:
		return
	_is_interacting = true
	_dialogue_step = 0
	_dialogue_label.visible = true
	_prompt_label.text = ""
	if _anim_player and "phone_use" in _anim_player.get_animation_list():
		_anim_player.play("phone_use")
	_show_dialogue()


func _advance_dialogue() -> void:
	_dialogue_step += 1
	if _dialogue_step >= 5:
		_complete_mission()
	else:
		_show_dialogue()


func _show_dialogue() -> void:
	var lines := [
		"MARCUS: ...Hello?",
		"UNKNOWN: Your brother is alive, Marcus.",
		"UNKNOWN: Theo owes a debt he can't pay. Find him before someone else does.",
		"UNKNOWN: Everyone has something on you.",
		"[The line goes dead. The room is empty. Theo is gone.]",
	]
	if _dialogue_step < lines.size():
		_dialogue_label.text = lines[_dialogue_step]


func _complete_mission() -> void:
	_mission_complete = true
	_dialogue_label.visible = false
	_objective_label.text = "Mission Complete: M01 — The Empty Room"
	State.complete_mission("M01")
	Log.info("Mission01: complete")
	# Transition back to menu after a delay
	await get_tree().create_timer(3.0).timeout
	Trans.load_scene("res://scenes/MainMenu.tscn")
