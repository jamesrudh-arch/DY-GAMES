extends Node3D
# run09_cinematic_title.gd — Run 09: LEVERAGE cinematic title sequence (v3)
# Rebuilt to use the proven-working inline construction approach from the minimal test.
#
# Full cinematic sequence with:
#   - Beveled metallic LEVERAGE logo (forge-cooling reveal animation)
#   - 3 character silhouettes (fighter, operative, boss) lit from behind
#   - Smoke billboard planes
#   - Drifting ember spheres (orange + cyan)
#   - Parallax city silhouette backdrop
#   - Cinematic camera: dolly-in + handheld shake + focus pull
#   - Proven-working environment (no fog/shadows/adjustments that break llvmpipe)

var _camera: Camera3D
var _logo: Node3D
var _smoke_planes: Array[MeshInstance3D] = []
var _ember_spheres: Array[MeshInstance3D] = []
var _key_light: DirectionalLight3D
var _ember_light: OmniLight3D
var _evidence_dir := "res://evidence/run-009/visual/"

const DOLLY_FRAMES := 240
const LOGO_REVEAL_FRAMES := 90

func _ready() -> void:
	DirAccess.make_dir_recursive_absolute(_evidence_dir)
	_build_scene()
	print("[RUN09v3] scene built")
	# Warmup
	await get_tree().process_frame
	await get_tree().process_frame
	await get_tree().process_frame
	await get_tree().process_frame
	await get_tree().process_frame
	_capture("09v2_cinematic_00_immediate.png")
	_run_cinematic()

func _build_scene() -> void:
	# Environment (proven-working minimal config)
	var we := WorldEnvironment.new()
	var env := Environment.new()
	env.background_mode = Environment.BG_COLOR
	env.background_color = Color(0.015, 0.02, 0.035)
	env.ambient_light_source = Environment.AMBIENT_SOURCE_COLOR
	env.ambient_light_color = Color(0.06, 0.08, 0.12)
	env.ambient_light_energy = 0.4
	env.tonemap_mode = Environment.TONE_MAPPER_FILMIC
	env.glow_enabled = true
	env.glow_intensity = 1.2
	we.environment = env
	add_child(we)
	
	# Key light (warm, from upper right)
	_key_light = DirectionalLight3D.new()
	_key_light.transform.origin = Vector3(5, 6, 4)
	_key_light.rotation = Vector3(deg_to_rad(-35), deg_to_rad(35), deg_to_rad(10))
	_key_light.light_energy = 2.5
	_key_light.light_color = Color(1.0, 0.72, 0.42)
	add_child(_key_light)
	
	# Fill (cool)
	var fill := DirectionalLight3D.new()
	fill.transform.origin = Vector3(-3, 1, 3)
	fill.rotation = Vector3(deg_to_rad(45), deg_to_rad(-25), deg_to_rad(-30))
	fill.light_energy = 0.6
	fill.light_color = Color(0.6, 0.75, 1.0)
	add_child(fill)
	
	# Rim (cyan, from behind)
	var rim := SpotLight3D.new()
	rim.transform.origin = Vector3(0, 3, -5)
	rim.rotation = Vector3(deg_to_rad(150), 0, 0)
	rim.light_energy = 8.0
	rim.spot_angle = 80.0
	rim.spot_range = 15.0
	rim.light_color = Color(0.35, 0.75, 1.0)
	add_child(rim)
	
	# Ember fill (warm, from below)
	_ember_light = OmniLight3D.new()
	_ember_light.transform.origin = Vector3(0, -2.5, 1.5)
	_ember_light.light_energy = 4.0
	_ember_light.omni_range = 8.0
	_ember_light.light_color = Color(1.0, 0.4, 0.12)
	add_child(_ember_light)
	
	# City backdrop (4 parallax layers)
	var city_layers := [
		{"tex": "res://assets/textures/city/sCitySky.png", "z": -28.0, "scale": 18.0, "opacity": 0.6},
		{"tex": "res://assets/textures/city/sCityFar.png", "z": -22.0, "scale": 16.0, "opacity": 0.75},
		{"tex": "res://assets/textures/city/sCityMid.png", "z": -16.0, "scale": 14.0, "opacity": 0.85},
		{"tex": "res://assets/textures/city/sCityClose.png", "z": -10.0, "scale": 12.0, "opacity": 0.95},
	]
	for layer in city_layers:
		var tex: Texture2D = load(layer.tex)
		if tex:
			var sprite := Sprite3D.new()
			sprite.texture = tex
			sprite.pixel_size = 0.01 / layer.scale
			sprite.position = Vector3(0, 1.0, layer.z)
			sprite.billboard = BaseMaterial3D.BILLBOARD_DISABLED
			sprite.transparent = true
			sprite.modulate = Color(0.15, 0.18, 0.25, layer.opacity)
			add_child(sprite)
	
	# Smoke planes (6)
	var smoke_textures := ["res://assets/textures/vfx/smoke_01.png", "res://assets/textures/vfx/smoke_05.png", "res://assets/textures/vfx/smoke_08.png", "res://assets/textures/vfx/smoke_10.png"]
	for i in range(6):
		var stex: Texture2D = load(smoke_textures[i % smoke_textures.size()])
		if stex:
			var plane := MeshInstance3D.new()
			var quad := QuadMesh.new()
			quad.size = Vector2(4.0 + i * 0.5, 3.0 + i * 0.3)
			plane.mesh = quad
			var mat := StandardMaterial3D.new()
			mat.albedo_texture = stex
			mat.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA
			mat.albedo_color = Color(0.12, 0.14, 0.18, 0.35)
			mat.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
			mat.billboard_mode = BaseMaterial3D.BILLBOARD_ENABLED
			plane.material_override = mat
			plane.position = Vector3(randf_range(-4, 4), randf_range(0, 3), -3.0 - i * 0.8)
			plane.rotation.z = randf_range(-0.3, 0.3)
			add_child(plane)
			_smoke_planes.append(plane)
	
	# Ember spheres (30 orange + 12 cyan)
	for i in range(30):
		var ember := MeshInstance3D.new()
		var sphere := SphereMesh.new()
		sphere.radius = 0.03
		sphere.height = 0.06
		var mat := StandardMaterial3D.new()
		mat.albedo_color = Color(1.0, 0.5, 0.15, 1.0)
		mat.emission_enabled = true
		mat.emission = Color(1.0, 0.4, 0.1, 1.0)
		mat.emission_energy_multiplier = 3.0
		sphere.material = mat
		ember.mesh = sphere
		ember.position = Vector3(randf_range(-3, 3), randf_range(-1.5, 2), randf_range(-1, 1))
		add_child(ember)
		_ember_spheres.append(ember)
	for i in range(12):
		var ember := MeshInstance3D.new()
		var sphere := SphereMesh.new()
		sphere.radius = 0.025
		sphere.height = 0.05
		var mat := StandardMaterial3D.new()
		mat.albedo_color = Color(0.3, 0.9, 1.0, 1.0)
		mat.emission_enabled = true
		mat.emission = Color(0.3, 0.9, 1.0, 1.0)
		mat.emission_energy_multiplier = 4.0
		sphere.material = mat
		ember.mesh = sphere
		ember.position = Vector3(randf_range(-2.5, 2.5), randf_range(-1, 2), randf_range(-0.5, 1.5))
		add_child(ember)
		_ember_spheres.append(ember)
	
	# Camera (cinematic position, looking forward at logo)
	_camera = Camera3D.new()
	_camera.fov = 45
	_camera.transform.origin = Vector3(0, 0.8, 7.5)
	_camera.rotation = Vector3(deg_to_rad(-3), 0, 0)
	_camera.current = true
	add_child(_camera)
	
	# Logo
	var logo_packed := load("res://assets/models/leverage_logo_v2.glb")
	if logo_packed:
		_logo = logo_packed.instantiate()
		_logo.position = Vector3(0, 0.5, 0)
		_logo.scale = Vector3(0.7, 0.7, 0.7)
		add_child(_logo)
		print("[RUN09v3] logo loaded")
	
	# Silhouettes (3)
	var sil_configs := [
		{"path": "res://assets/models/sil_fighter.glb", "pos": Vector3(-3.2, -1.2, -2.5), "rot": deg_to_rad(25), "scale": 0.85},
		{"path": "res://assets/models/sil_operative.glb", "pos": Vector3(3.0, -1.2, -2.8), "rot": deg_to_rad(-30), "scale": 0.9},
		{"path": "res://assets/models/sil_boss.glb", "pos": Vector3(0, -1.2, -4.0), "rot": deg_to_rad(0), "scale": 1.05},
	]
	for c in sil_configs:
		var packed: PackedScene = load(c.path)
		if packed:
			var node: Node3D = packed.instantiate()
			node.position = c.pos
			node.rotation.y = c.rot
			node.scale = Vector3(c.scale, c.scale, c.scale)
			add_child(node)
	# Hide logo initially (forge-cooling reveal)
	if _logo:
		_logo.scale = Vector3(0.001, 0.001, 0.001)

func _run_cinematic() -> void:
	# Phase 1: Establishing — camera far, city + silhouettes visible, no logo
	_camera.transform.origin = Vector3(0, 1.2, 12.0)
	_camera.fov = 35
	for i in range(60):
		_camera.transform.origin.x = sin(float(i) * 0.02) * 0.3
		_camera.transform.origin.y = 1.2 + sin(float(i) * 0.03) * 0.1
		await get_tree().process_frame
	_capture("09v2_cinematic_01_establish.png")
	
	# Phase 2: Dolly-in toward logo position
	var start_pos := _camera.transform.origin
	var end_pos := Vector3(0, 0.8, 5.0)
	for i in range(DOLLY_FRAMES):
		var t := float(i) / DOLLY_FRAMES
		var eased := t * t * (3.0 - 2.0 * t)
		_camera.transform.origin = start_pos.lerp(end_pos, eased)
		_camera.fov = lerp(35.0, 50.0, eased)
		var shake := 0.015 * (0.5 + eased * 0.5)
		_camera.transform.origin.x += sin(float(i) * 0.7) * shake
		_camera.transform.origin.y += cos(float(i) * 0.5) * shake * 0.7
		_camera.rotation.z = sin(float(i) * 0.3) * shake * 0.3
		# Smoke drift
		for j in range(_smoke_planes.size()):
			_smoke_planes[j].position.x += sin(float(i + j * 20) * 0.01) * 0.002
			_smoke_planes[j].rotation.z += 0.0005
		# Ember drift
		for j in range(_ember_spheres.size()):
			_ember_spheres[j].position.y += 0.008
			_ember_spheres[j].position.x += sin(float(i + j) * 0.05) * 0.002
			if _ember_spheres[j].position.y > 3.0:
				_ember_spheres[j].position.y = -1.5
				_ember_spheres[j].position.x = randf_range(-3, 3)
		# At 60% through dolly, start logo reveal
		if i == int(DOLLY_FRAMES * 0.6) and _logo:
			_reveal_logo()
		await get_tree().process_frame
		if i == int(DOLLY_FRAMES * 0.5):
			_capture("09v2_cinematic_02_dolly_mid.png")
	_capture("09v2_cinematic_03_dolly_end.png")
	
	# Phase 3: Logo hold + ember peak + breathing
	for i in range(120):
		_camera.transform.origin.x = sin(float(i) * 0.04) * 0.05
		_camera.transform.origin.y = 0.8 + sin(float(i) * 0.05) * 0.03
		_camera.rotation.z = sin(float(i) * 0.02) * 0.002
		if _logo:
			var breath := 0.7 + sin(float(i) * 0.04) * 0.005
			_logo.scale = Vector3(breath, breath, breath)
		if _ember_light:
			_ember_light.light_energy = 4.0 + sin(float(i) * 0.8) * 0.8 + randf_range(-0.3, 0.3)
		# Continue ember drift
		for j in range(_ember_spheres.size()):
			_ember_spheres[j].position.y += 0.008
			_ember_spheres[j].position.x += sin(float(i + j) * 0.05) * 0.002
			if _ember_spheres[j].position.y > 3.0:
				_ember_spheres[j].position.y = -1.5
				_ember_spheres[j].position.x = randf_range(-3, 3)
		await get_tree().process_frame
		if i == 60:
			_capture("09v2_cinematic_04_logo_hold_mid.png")
	_capture("09v2_cinematic_05_logo_hold_final.png")
	
	# Phase 4: Slow pull-back
	start_pos = _camera.transform.origin
	end_pos = Vector3(0, 1.5, 9.0)
	for i in range(120):
		var t := float(i) / 120.0
		var eased := t * t * (3.0 - 2.0 * t)
		_camera.transform.origin = start_pos.lerp(end_pos, eased)
		_camera.fov = lerp(50.0, 38.0, eased)
		await get_tree().process_frame
	_capture("09v2_cinematic_06_pullback_final.png")
	
	# Phase 5: Portrait/mobile composition
	_camera.transform.origin = Vector3(0, 0.8, 6.5)
	_camera.fov = 55
	for i in range(30):
		await get_tree().process_frame
	_capture("09v2_cinematic_07_mobile_portrait.png")
	
	print("=== RUN 09v3 CINEMATIC TITLE COMPLETE ===")
	await get_tree().create_timer(0.2).timeout
	get_tree().quit(0)

func _reveal_logo() -> void:
	if _logo == null:
		return
	var reveal_light := OmniLight3D.new()
	reveal_light.position = Vector3(0, 0.5, 0.5)
	reveal_light.light_color = Color(3.0, 1.2, 0.4)
	reveal_light.light_energy = 12.0
	reveal_light.omni_range = 6.0
	add_child(reveal_light)
	for i in range(LOGO_REVEAL_FRAMES):
		var t := float(i) / LOGO_REVEAL_FRAMES
		var c1 := 1.70158
		var c3 := c1 + 1.0
		var eased := 1.0 + c3 * pow(t - 1.0, 3) + c1 * pow(t - 1.0, 2)
		var s := 0.001 + eased * 0.699
		_logo.scale = Vector3(s, s, s)
		var col := Color(3.0, 1.2, 0.4).lerp(Color(1, 0.95, 0.9), t)
		reveal_light.light_color = col
		reveal_light.light_energy = 12.0 * (1.0 - t * 0.7)
		await get_tree().process_frame
	reveal_light.queue_free()

func _capture(filename: String) -> void:
	var img := get_viewport().get_texture().get_image()
	if img:
		img.save_png(_evidence_dir + filename)
		print("[RUN09v3] saved ", filename)
