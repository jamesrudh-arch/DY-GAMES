extends Node3D
# test_cinematic_minimal.gd — Minimal version of the cinematic to isolate render issue
# Same assets as the working test, but with the cinematic camera setup

var _camera: Camera3D

func _ready():
	DirAccess.make_dir_recursive_absolute("res://evidence/run-009/visual")
	
	# Same environment as the working test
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
	
	# Lights (same as working test + cinematic extras)
	var key := DirectionalLight3D.new()
	key.transform.origin = Vector3(5, 6, 4)
	key.rotation = Vector3(deg_to_rad(-35), deg_to_rad(35), deg_to_rad(10))
	key.light_energy = 2.5
	key.light_color = Color(1.0, 0.72, 0.42)
	add_child(key)
	
	var fill := DirectionalLight3D.new()
	fill.transform.origin = Vector3(-3, 1, 3)
	fill.rotation = Vector3(deg_to_rad(45), deg_to_rad(-25), deg_to_rad(-30))
	fill.light_energy = 0.6
	fill.light_color = Color(0.6, 0.75, 1.0)
	add_child(fill)
	
	# TEST: Add the cinematic extras (rim spot + ember omni + city sprite)
	var rim := SpotLight3D.new()
	rim.transform.origin = Vector3(0, 3, -5)
	rim.rotation = Vector3(deg_to_rad(150), 0, 0)
	rim.light_energy = 8.0
	rim.spot_angle = 80.0
	rim.spot_range = 15.0
	rim.light_color = Color(0.35, 0.75, 1.0)
	add_child(rim)
	print("Added rim spot light")
	
	var ember_light := OmniLight3D.new()
	ember_light.transform.origin = Vector3(0, -2.5, 1.5)
	ember_light.light_energy = 4.0
	ember_light.omni_range = 8.0
	ember_light.light_color = Color(1.0, 0.4, 0.12)
	add_child(ember_light)
	print("Added ember omni light")
	
	# TEST: Add city backdrop sprite
	var city_tex := load("res://assets/textures/city/sCityMid.png") as Texture2D
	if city_tex:
		var sprite := Sprite3D.new()
		sprite.texture = city_tex
		sprite.pixel_size = 0.01 / 14.0
		sprite.position = Vector3(0, 1.0, -16.0)
		sprite.billboard = BaseMaterial3D.BILLBOARD_DISABLED
		sprite.transparent = true
		sprite.modulate = Color(0.15, 0.18, 0.25, 0.85)
		add_child(sprite)
		print("Added city sprite")
	
	# TEST: Add smoke planes (the suspect)
	var smoke_textures := ["res://assets/textures/vfx/smoke_01.png", "res://assets/textures/vfx/smoke_05.png"]
	for i in range(6):
		var stex := load(smoke_textures[i % 2]) as Texture2D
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
			add_child(plane)
	print("Added 6 smoke planes")

	# TEST: Add ember spheres (42 of them with emissive material)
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
	print("Added 42 ember spheres")

	# Camera — cinematic position (looking forward at logo)
	_camera = Camera3D.new()
	_camera.fov = 45
	_camera.transform.origin = Vector3(0, 0.8, 7.5)
	_camera.rotation = Vector3(deg_to_rad(-3), 0, 0)
	_camera.current = true
	add_child(_camera)
	
	# Logo
	var logo_packed := load("res://assets/models/leverage_logo_v2.glb")
	if logo_packed:
		var logo: Node3D = logo_packed.instantiate()
		logo.position = Vector3(0, 0.5, 0)
		logo.scale = Vector3(0.7, 0.7, 0.7)
		add_child(logo)
		print("Logo loaded at ", logo.position)
	
	# Silhouettes — load ALL 3 (the cinematic loads 3, not 1)
	var sil_packed := load("res://assets/models/sil_fighter.glb")
	if sil_packed:
		var sil: Node3D = sil_packed.instantiate()
		sil.position = Vector3(-3.2, -1.2, -2.5)
		sil.rotation.y = deg_to_rad(25)
		sil.scale = Vector3(0.85, 0.85, 0.85)
		add_child(sil)
		print("Fighter loaded at ", sil.position)
	var op_packed := load("res://assets/models/sil_operative.glb")
	if op_packed:
		var op: Node3D = op_packed.instantiate()
		op.position = Vector3(3.0, -1.2, -2.8)
		op.rotation.y = deg_to_rad(-30)
		op.scale = Vector3(0.9, 0.9, 0.9)
		add_child(op)
		print("Operative loaded")
	var boss_packed := load("res://assets/models/sil_boss.glb")
	if boss_packed:
		var boss: Node3D = boss_packed.instantiate()
		boss.position = Vector3(0, -1.2, -4.0)
		boss.scale = Vector3(1.05, 1.05, 1.05)
		add_child(boss)
		print("Boss loaded")
	
	# Wait for render
	await get_tree().process_frame
	await get_tree().process_frame
	await get_tree().process_frame
	await get_tree().process_frame
	await get_tree().process_frame
	
	# Capture
	var img := get_viewport().get_texture().get_image()
	if img:
		img.save_png("res://evidence/run-009/visual/09v2_test_minimal.png")
		print("SAVED minimal test")
	
	print("=== MINIMAL TEST COMPLETE ===")
	await get_tree().create_timer(0.2).timeout
	get_tree().quit(0)
