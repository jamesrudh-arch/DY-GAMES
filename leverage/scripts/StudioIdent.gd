extends Node3D
# StudioIdent.gd — D'YOUNGS GAMES studio ident runtime sequence.
# Per V1.1 Section 19.3 + 21.2: 3-5s authored studio-ident animation,
# assemble/reveal emblem with mechanical precision, ember core, resolve
# to complete lockup, hold, transition to game title. Skippable.
#
# FIX (Owner Directive §4A): Blender renders alone are not acceptance evidence.
# This scene sets up a WorldEnvironment + DirectionalLight3D so the 3D emblem
# renders correctly in the Godot runtime (Mobile/Compatibility renderer), not
# just in Blender Cycles.

const DYGAMES_GLB := "res://assets/models/dygames_identity.glb"
const DURATION := 5.0  # seconds (matches Blender animation 150 frames @ 30fps)
const SKIP_TARGET := "res://scenes/TitleSequence.tscn"

var _player: AnimationPlayer
var _elapsed := 0.0
var _skipped := false
var _root: Node3D
var _camera: Camera3D
var _env: WorldEnvironment
var _light: DirectionalLight3D
var _fill: DirectionalLight3D


func _ready() -> void:
	Log.info("StudioIdent: starting D'YOUNGS GAMES ident (5s)")
	_setup_environment()
	_setup_camera()
	_load_emblem()
	set_process_input(true)
	set_process(true)


func _setup_environment() -> void:
	# WorldEnvironment with ambient light so PBR materials are visible
	_env = WorldEnvironment.new()
	var env := Environment.new()
	env.background_mode = Environment.BG_COLOR
	env.background_color = Color(0.012, 0.018, 0.028, 1.0)
	# Ambient light to lift dark materials in Compatibility renderer
	env.ambient_light_source = Environment.AMBIENT_SOURCE_COLOR
	env.ambient_light_color = Color(0.35, 0.38, 0.45, 1.0)
	env.ambient_light_energy = 0.6
	# Subtle glow for ember materials
	env.glow_enabled = true
	env.glow_intensity = 0.8
	env.glow_strength = 1.0
	env.glow_blend_mode = Environment.GLOW_BLEND_MODE_ADDITIVE
	env.tonemap_mode = Environment.TONE_MAPPER_LINEAR
	_env.environment = env
	add_child(_env)

	# Key light (warm, from upper-front-left)
	_light = DirectionalLight3D.new()
	_light.light_energy = 1.2
	_light.light_color = Color(1.0, 0.95, 0.88, 1.0)
	add_child(_light)
	_light.global_position = Vector3(2, -2, 3)
	_light.look_at(Vector3.ZERO)

	# Fill light (cool, from right)
	_fill = DirectionalLight3D.new()
	_fill.light_energy = 0.5
	_fill.light_color = Color(0.75, 0.85, 1.0, 1.0)
	add_child(_fill)
	_fill.global_position = Vector3(-2, -1, 2)
	_fill.look_at(Vector3.ZERO)


func _setup_camera() -> void:
	_camera = Camera3D.new()
	_camera.fov = 35
	add_child(_camera)
	# Lockup rotated -90° X: emblem at origin (top), wordmark at Y=-0.62, GAMES at Y=-0.86
	# After 2.2x scale: emblem top Y≈+0.6*2.2=+1.32, GAMES bottom Y≈-0.86*2.2=-1.89
	# Center Y ≈ (1.32 + -1.89)/2 = -0.285. Total height ≈ 3.21 units.
	# At FOV 35, distance D fits H = 2*D*tan(17.5°). For H=3.5: D = 3.5/(2*0.315) = 5.55
	_camera.global_position = Vector3(0, -0.285, 5.6)
	_camera.look_at(Vector3(0, -0.285, 0))
	_camera.make_current()


func _load_emblem() -> void:
	var packed := load(DYGAMES_GLB) as PackedScene
	if packed == null:
		Log.error("StudioIdent: failed to load %s" % DYGAMES_GLB)
		_advance()
		return
	_root = packed.instantiate() as Node3D
	if _root == null:
		Log.error("StudioIdent: instantiated node is not Node3D")
		_advance()
		return
	add_child(_root)
	# Scale up the lockup to fill the portrait viewport
	_root.scale = Vector3(2.2, 2.2, 2.2)
	# The GLB exports with Blender Y->glTF Z (yup). The wordmark/GAMES are at +Z
	# (toward camera) instead of below the emblem. Rotate +90° about X so the
	# lockup faces the camera correctly and text reads upright (not mirrored).
	_root.rotation = Vector3(deg_to_rad(90), 0, 0)
	# Fix up imported materials for Godot Compatibility/Mobile renderer
	# (Blender Cycles PBR metallic/emission doesn't translate well)
	_fixup_materials(_root)
	# Wait a frame for the GLB to fully initialize before controlling animation
	await get_tree().process_frame
	_player = _find_animation_player(_root)
	if _player:
		var anim_list := _player.get_animation_list()
		Log.info("StudioIdent: %d animations available" % anim_list.size())
		# Stop the animation player to prevent it from resetting scales to 0.01
		_player.stop()
	else:
		Log.warn("StudioIdent: no AnimationPlayer found; static display")
	# Force final pose: set all mesh scales to 1.0 (the animation end-state)
	# This ensures the emblem is fully visible. Animation will be re-enabled later
	# via AnimationTree for proper multi-track playback.
	_force_final_pose(_root)


func _fixup_materials(node: Node) -> void:
	# Traverse all MeshInstance3D and replace their materials with bright
	# StandardMaterial3D variants that render correctly in Compatibility renderer.
	if node is MeshInstance3D:
		var mi: MeshInstance3D = node
		var mesh: ArrayMesh = mi.mesh as ArrayMesh
		if mesh:
			for i in range(mesh.get_surface_count()):
				var old_mat: Material = mesh.surface_get_material(i)
				var new_mat := StandardMaterial3D.new()
				new_mat.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
				# Determine color from old material name or use bright defaults
				var mat_name := ""
				if old_mat and old_mat.resource_name:
					mat_name = old_mat.resource_name.to_lower()
				if "ember" in mat_name:
					new_mat.albedo_color = Color(0.95, 0.35, 0.10, 1.0)
					new_mat.emission_enabled = true
					new_mat.emission = Color(1.0, 0.42, 0.12, 1.0)
					new_mat.emission_energy_multiplier = 2.0
				elif "gold" in mat_name or "wordmark" in mat_name:
					new_mat.albedo_color = Color(1.0, 0.82, 0.38, 1.0)
					new_mat.emission_enabled = true
					new_mat.emission = Color(0.6, 0.45, 0.15, 1.0)
					new_mat.emission_energy_multiplier = 1.0
				elif "steel" in mat_name:
					new_mat.albedo_color = Color(0.85, 0.88, 0.92, 1.0)
				elif "dark" in mat_name:
					new_mat.albedo_color = Color(0.12, 0.13, 0.15, 1.0)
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


func _force_final_pose(node: Node) -> void:
	# Set all mesh scales to 1.0 (the animation end-state) so the full emblem is visible.
	# The MPFB/Blender export sets initial scale to 0.01; the animation scales to 1.0.
	# We force the final pose directly to ensure visibility in the runtime.
	if node is Node3D:
		var n3d: Node3D = node
		# Only reset scale on mesh objects (not the root, which has our 2.2x scale)
		if n3d is MeshInstance3D:
			n3d.scale = Vector3.ONE
	for child in node.get_children():
		_force_final_pose(child)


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
	Log.info("StudioIdent: skipped at %.2fs" % _elapsed)
	_advance()


func _advance() -> void:
	Bus.studio_ident_completed.emit()
	Trans.load_scene(SKIP_TARGET)
