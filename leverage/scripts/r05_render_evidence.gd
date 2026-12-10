extends Node3D
# r05_render_evidence.gd — Capture frame screenshots of Marcus combat animations
# LEVERAGE: CINDER CITY · R05 / P05-M2 acceptance evidence (§24 visual QA)
#
# Run as a normal scene (extends Node3D, not SceneTree) so we get viewport access.

var _player: Node
var _anim_player: AnimationPlayer
var _skeleton: Skeleton3D
var _camera: Camera3D
var _evidence_dir := "res://evidence/r05_combat_anims"
var _sequence: Array = []
var _seq_idx: int = 0

func _ready() -> void:
	print("=== R05 RENDER EVIDENCE CAPTURE ===")
	_setup_scene()
	await get_tree().process_frame
	_start_sequence()

func _setup_scene() -> void:
	# World environment
	var world_env := WorldEnvironment.new()
	var env := Environment.new()
	env.background_mode = Environment.BG_COLOR
	env.background_color = Color(0.06, 0.07, 0.09)
	env.ambient_light_source = Environment.AMBIENT_SOURCE_COLOR
	env.ambient_light_color = Color(0.18, 0.19, 0.22)
	env.ambient_light_energy = 0.6
	env.tonemap_mode = Environment.TONE_MAPPER_FILMIC
	env.glow_enabled = true
	env.glow_intensity = 0.4
	world_env.environment = env
	add_child(world_env)
	
	# Key light
	var key := DirectionalLight3D.new()
	var key_basis := Basis(Vector3(0.7, 0.5, -0.5).normalized(), Vector3(-0.5, 0.866, 0).normalized(), Vector3(0.5, 0, 0.866).normalized())
	key.transform = Transform3D(key_basis, Vector3(4, 5, 4))
	key.light_energy = 1.2
	key.shadow_enabled = true
	add_child(key)
	
	# Fill light
	var fill := DirectionalLight3D.new()
	var fill_basis := Basis(Vector3(-0.7, 0.5, 0.5).normalized(), Vector3(-0.5, -0.866, 0).normalized(), Vector3(0.5, 0, -0.866).normalized())
	fill.transform = Transform3D(fill_basis, Vector3(-4, 3, 4))
	fill.light_energy = 0.4
	fill.shadow_enabled = false
	add_child(fill)
	
	# Floor
	var floor_mesh := BoxMesh.new()
	floor_mesh.size = Vector3(20, 0.1, 20)
	var floor_mi := MeshInstance3D.new()
	floor_mi.mesh = floor_mesh
	floor_mi.transform.origin = Vector3(0, 0, 0)
	var mat := StandardMaterial3D.new()
	mat.albedo_color = Color(0.18, 0.18, 0.20)
	mat.roughness = 0.8
	floor_mi.material_override = mat
	add_child(floor_mi)
	
	# Camera
	_camera = Camera3D.new()
	_camera.transform.origin = Vector3(0, 1.5, 4)
	_camera.transform = _camera.transform.looking_at(Vector3(0, 1.0, 0), Vector3.UP)
	_camera.fov = 50
	add_child(_camera)
	
	# Load Marcus combat GLB
	var packed := load("res://assets/models/marcus_combat.glb")
	_player = packed.instantiate()
	add_child(_player)
	await get_tree().process_frame
	
	# Find AnimationPlayer + Skeleton3D
	_find_anim_and_skeleton(_player)
	
	if _anim_player == null:
		push_error("No AnimationPlayer found")
		return
	
	# Sequence of (anim_name, label, wait_frames) entries
	_sequence = [
		{ "anim": "Idle",            "label": "01_idle",            "wait": 30 },
		{ "anim": "Walking_A",            "label": "02_walk",            "wait": 15 },
		{ "anim": "Running_A",             "label": "03_run",             "wait": 10 },
		{ "anim": "Unarmed_Melee_Attack_Punch_A",     "label": "04_punch_light_active", "wait": 8 },
		{ "anim": "Unarmed_Melee_Attack_Punch_B",     "label": "05_punch_heavy_active", "wait": 10 },
		{ "anim": "Unarmed_Melee_Attack_Kick",            "label": "06_kick_active",     "wait": 12 },
		{ "anim": "1H_Melee_Attack_Chop",    "label": "07_baton_strike",    "wait": 12 },
		{ "anim": "2H_Melee_Attack_Spin",     "label": "08_drunk_swing",     "wait": 20 },
		{ "anim": "Block",           "label": "09_block",           "wait": 10 },
		{ "anim": "Block_Hit",         "label": "10_hitstun",         "wait": 10 },
		{ "anim": "Dodge_Backward",      "label": "11_dodge_back",      "wait": 5 },
		{ "anim": "Death_A",        "label": "12_knockout",        "wait": 15 },
	]
	_seq_idx = 0
	DirAccess.make_dir_recursive_absolute(_evidence_dir)

func _find_anim_and_skeleton(node: Node) -> void:
	if node is AnimationPlayer and _anim_player == null:
		_anim_player = node
	if node is Skeleton3D and _skeleton == null:
		_skeleton = node
	for child in node.get_children():
		_find_anim_and_skeleton(child)

func _start_sequence() -> void:
	_process_next()

func _process_next() -> void:
	if _seq_idx >= _sequence.size():
		_finish()
		return
	var entry: Dictionary = _sequence[_seq_idx]
	var anim_name: String = entry.anim
	var label: String = entry.label
	var wait_frames: int = entry.wait
	
	if not _anim_player.has_animation(anim_name):
		print("  SKIP " + label + " - anim not found")
		_seq_idx += 1
		_process_next()
		return
	
	_anim_player.stop()
	_anim_player.play(anim_name)
	# Wait frames
	for i in range(wait_frames):
		await get_tree().process_frame
	
	# Capture screenshot
	var path := _evidence_dir + "/" + label + ".png"
	var img: Image = get_viewport().get_texture().get_image()
	if img != null:
		img.save_png(path)
		print("  SAVED " + path + " (anim=" + anim_name + ", current=" + _anim_player.current_animation + ")")
	else:
		print("  FAILED to capture " + label)
	
	_seq_idx += 1
	# Use a small delay before next
	await get_tree().create_timer(0.05).timeout
	_process_next()

func _finish() -> void:
	# Capture baseline idle + active punch_heavy for visual diff comparison
	if _anim_player.has_animation("Idle") and _anim_player.has_animation("Unarmed_Melee_Attack_Punch_B"):
		_anim_player.play("Idle")
		for i in range(20):
			await get_tree().process_frame
		var idle_img: Image = get_viewport().get_texture().get_image()
		idle_img.save_png(_evidence_dir + "/99_idle_baseline.png")
		
		_anim_player.play("Unarmed_Melee_Attack_Punch_B")
		for i in range(10):
			await get_tree().process_frame
		var punch_img: Image = get_viewport().get_texture().get_image()
		punch_img.save_png(_evidence_dir + "/99_punch_heavy_active.png")
		
		var diff := _compute_pixel_diff(idle_img, punch_img)
		print("Visual diff idle vs punch_heavy_active: " + str(diff))
		if diff > 0.02:
			print("  [PASS] visual difference confirmed (diff=" + str(diff) + ")")
		else:
			print("  [WARN] minimal visual difference (diff=" + str(diff) + ")")
	
	print("=== EVIDENCE CAPTURE COMPLETE ===")
	print("Output dir: " + _evidence_dir)
	await get_tree().create_timer(0.1).timeout
	get_tree().quit(0)

func _compute_pixel_diff(img1: Image, img2: Image) -> float:
	var w: int = min(img1.get_width(), img2.get_width())
	var h: int = min(img1.get_height(), img2.get_height())
	if w == 0 or h == 0:
		return 0.0
	var total_diff: float = 0.0
	var samples: int = 0
	for y in range(0, h, 30):
		for x in range(0, w, 30):
			var p1: Color = img1.get_pixel(x, y)
			var p2: Color = img2.get_pixel(x, y)
			total_diff += abs(p1.r - p2.r) + abs(p1.g - p2.g) + abs(p1.b - p2.b)
			samples += 1
	if samples == 0:
		return 0.0
	return (total_diff / samples) / 3.0
