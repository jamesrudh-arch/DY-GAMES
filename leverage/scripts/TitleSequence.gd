extends Node3D
# TitleSequence.gd — LEVERAGE: CINDER CITY title runtime sequence.
# Per V1.1 Section 20 + 21.2: LEVERAGE title emerges in depth,
# CINDER CITY reveal, tagline, hold, transition to opening cinematic.
#
# FIX (Owner Directive §4B): The actual Godot runtime MUST display the finished
# sequence correctly. This scene sets up a WorldEnvironment + DirectionalLight3D
# so the 3D title renders correctly in the Godot runtime.

const LEVERAGE_GLB := "res://assets/models/leverage_title.glb"
const DURATION := 5.0
const SKIP_TARGET := "res://scenes/OpeningCinematic.tscn"

var _player: AnimationPlayer
var _elapsed := 0.0
var _skipped := false
var _root: Node3D
var _camera: Camera3D
var _env: WorldEnvironment
var _light: DirectionalLight3D
var _fill: DirectionalLight3D


func _ready() -> void:
	Log.info("TitleSequence: starting LEVERAGE: CINDER CITY title (5s)")
	_setup_environment()
	_setup_camera()
	_load_title()
	set_process_input(true)
	set_process(true)


func _setup_environment() -> void:
	_env = WorldEnvironment.new()
	var env := Environment.new()
	env.background_mode = Environment.BG_COLOR
	env.background_color = Color(0.012, 0.018, 0.028, 1.0)
	env.ambient_light_source = Environment.AMBIENT_SOURCE_COLOR
	env.ambient_light_color = Color(0.35, 0.38, 0.45, 1.0)
	env.ambient_light_energy = 0.6
	env.glow_enabled = true
	env.glow_intensity = 0.8
	env.glow_strength = 1.0
	env.glow_blend_mode = Environment.GLOW_BLEND_MODE_ADDITIVE
	env.tonemap_mode = Environment.TONE_MAPPER_LINEAR
	_env.environment = env
	add_child(_env)

	_light = DirectionalLight3D.new()
	_light.light_energy = 1.2
	_light.light_color = Color(1.0, 0.95, 0.88, 1.0)
	add_child(_light)
	_light.global_position = Vector3(2, 1, 3)
	_light.look_at(Vector3.ZERO)

	_fill = DirectionalLight3D.new()
	_fill.light_energy = 0.5
	_fill.light_color = Color(0.75, 0.85, 1.0, 1.0)
	add_child(_fill)
	_fill.global_position = Vector3(-2, -1, 2)
	_fill.look_at(Vector3.ZERO)


func _setup_camera() -> void:
	_camera = Camera3D.new()
	_camera.fov = 32
	add_child(_camera)
	# Title rotated -90° X, scaled 0.85x: LEVERAGE width ~3.0*0.85=2.55, height ~1.6*0.85=1.36
	# Center Y ≈ -0.08*0.85 = -0.07. Fit width 2.55 at FOV 32: D = 2.55/(2*0.287*0.46) ≈ 4.8
	_camera.global_position = Vector3(0, -0.07, 4.0)
	_camera.look_at(Vector3(0, -0.07, 0))
	_camera.make_current()


func _load_title() -> void:
	var packed := load(LEVERAGE_GLB) as PackedScene
	if packed == null:
		Log.error("TitleSequence: failed to load %s" % LEVERAGE_GLB)
		_advance()
		return
	_root = packed.instantiate() as Node3D
	if _root == null:
		Log.error("TitleSequence: instantiated node is not Node3D")
		_advance()
		return
	add_child(_root)
	# Scale the title to fit the portrait viewport (LEVERAGE is wide, ~3.0 units)
	# Use 0.7x so LEVERAGE = 2.1 units, fits comfortably in portrait width
	_root.scale = Vector3(0.7, 0.7, 0.7)
	# The GLB exports with Blender Y->glTF Z (yup). Rotate +90° about X so the
	# text faces the camera (+Z) and reads correctly (not mirrored).
	_root.rotation = Vector3(deg_to_rad(90), 0, 0)
	# Fix up imported materials for Godot Compatibility/Mobile renderer
	_fixup_materials(_root)
	# Wait a frame for the GLB to fully initialize before controlling animation
	await get_tree().process_frame
	_player = _find_animation_player(_root)
	if _player:
		var anim_list := _player.get_animation_list()
		Log.info("TitleSequence: %d animations available" % anim_list.size())
		# Stop the animation player to prevent it from resetting scales to 0.01
		_player.stop()
	else:
		Log.warn("TitleSequence: no AnimationPlayer found; static display")
	# Force final pose: set all mesh scales to 1.0 (the animation end-state)
	_force_final_pose(_root)


func _force_final_pose(node: Node) -> void:
	if node is Node3D:
		var n3d: Node3D = node
		if n3d is MeshInstance3D:
			n3d.scale = Vector3.ONE
	for child in node.get_children():
		_force_final_pose(child)


func _fixup_materials(node: Node) -> void:
	if node is MeshInstance3D:
		var mi: MeshInstance3D = node
		var mesh: ArrayMesh = mi.mesh as ArrayMesh
		if mesh:
			for i in range(mesh.get_surface_count()):
				var old_mat: Material = mesh.surface_get_material(i)
				var new_mat := StandardMaterial3D.new()
				new_mat.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
				var mat_name := ""
				if old_mat and old_mat.resource_name:
					mat_name = old_mat.resource_name.to_lower()
				if "ember" in mat_name:
					new_mat.albedo_color = Color(0.95, 0.42, 0.14, 1.0)
					new_mat.emission_enabled = true
					new_mat.emission = Color(1.0, 0.42, 0.12, 1.0)
					new_mat.emission_energy_multiplier = 2.0
				elif "gold" in mat_name or "divider" in mat_name:
					new_mat.albedo_color = Color(0.92, 0.74, 0.32, 1.0)
					new_mat.emission_enabled = true
					new_mat.emission = Color(0.6, 0.45, 0.15, 1.0)
					new_mat.emission_energy_multiplier = 1.0
				elif "steel" in mat_name and "tagline" not in mat_name:
					new_mat.albedo_color = Color(0.88, 0.90, 0.94, 1.0)
				elif "tagline" in mat_name:
					new_mat.albedo_color = Color(0.80, 0.82, 0.86, 1.0)
				else:
					new_mat.albedo_color = Color(0.75, 0.78, 0.82, 1.0)
				mi.set_surface_override_material(i, new_mat)
	for child in node.get_children():
		_fixup_materials(child)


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
	if _elapsed >= DURATION and not _skipped:
		_advance()


func _input(event: InputEvent) -> void:
	if event.is_action_pressed("skip") or event.is_action_pressed("advance"):
		_skip()


func _skip() -> void:
	if _skipped:
		return
	_skipped = true
	Log.info("TitleSequence: skipped at %.2fs" % _elapsed)
	_advance()


func _advance() -> void:
	Bus.title_sequence_completed.emit()
	Trans.load_scene(SKIP_TARGET)
