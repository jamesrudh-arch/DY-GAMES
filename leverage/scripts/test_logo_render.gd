extends Node3D
# test_logo_render.gd — Minimal test: does leverage_logo_v2.glb render?

func _ready():
	DirAccess.make_dir_recursive_absolute("res://evidence/run-009/visual")
	
	var we := WorldEnvironment.new()
	var env := Environment.new()
	env.background_mode = Environment.BG_COLOR
	env.background_color = Color(0.03, 0.04, 0.06)
	env.ambient_light_source = Environment.AMBIENT_SOURCE_COLOR
	env.ambient_light_color = Color(0.10, 0.12, 0.15)
	env.ambient_light_energy = 0.5
	env.tonemap_mode = Environment.TONE_MAPPER_FILMIC
	env.glow_enabled = true
	env.glow_intensity = 0.8
	we.environment = env
	add_child(we)
	
	var key := DirectionalLight3D.new()
	key.transform.origin = Vector3(2, 2, 4)
	key.rotation = Vector3(deg_to_rad(40), deg_to_rad(20), deg_to_rad(30))
	key.light_energy = 1.5
	key.light_color = Color(1.0, 0.92, 0.78)
	add_child(key)
	
	var fill := DirectionalLight3D.new()
	fill.transform.origin = Vector3(-3, 1, 3)
	fill.rotation = Vector3(deg_to_rad(45), deg_to_rad(-25), deg_to_rad(-30))
	fill.light_energy = 0.6
	fill.light_color = Color(0.6, 0.75, 1.0)
	add_child(fill)
	
	var cam := Camera3D.new()
	cam.transform.origin = Vector3(0, -5, 1.5)
	cam.rotation = Vector3(deg_to_rad(75), 0, 0)
	cam.fov = 50
	add_child(cam)
	
	# Test 1: Old title (known-good)
	var old_packed := load("res://assets/models/leverage_title.glb")
	if old_packed:
		var old: Node = old_packed.instantiate()
		add_child(old)
		print("Old title loaded")
	
	# Test 2: New logo v2
	var new_packed := load("res://assets/models/leverage_logo_v2.glb")
	if new_packed:
		var logo := new_packed.instantiate() as Node3D
		logo.position = Vector3(0, -2, 0)
		logo.scale = Vector3(0.5, 0.5, 0.5)
		add_child(logo)
		print("New logo v2 loaded, children: ", logo.get_child_count())
		# Inspect the logo structure
		_inspect(logo, 0)
	else:
		print("FAILED to load new logo")
	
	# Test 3: Silhouette
	var sil_packed := load("res://assets/models/sil_fighter.glb")
	if sil_packed:
		var sil := sil_packed.instantiate() as Node3D
		sil.position = Vector3(3, -2, 0)
		add_child(sil)
		print("Silhouette loaded, children: ", sil.get_child_count())
	
	for i in range(60):
		await get_tree().process_frame
	
	var img := get_viewport().get_texture().get_image()
	if img:
		img.save_png("res://evidence/run-009/visual/09v2_test_logo_render.png")
		print("SAVED test render")
	
	print("=== TEST COMPLETE ===")
	await get_tree().create_timer(0.2).timeout
	get_tree().quit(0)

func _inspect(node: Node, depth: int):
	var prefix = ""
	for i in range(depth):
		prefix += "  "
	var info = prefix + node.name + " (" + node.get_class() + ")"
	if node is MeshInstance3D:
		var mi = node as MeshInstance3D
		info += " mesh=" + str(mi.mesh) if mi.mesh else " NO_MESH"
		if mi.material_override:
			info += " mat_override=" + str(mi.material_override)
		# Check surface material
		if mi.mesh and mi.mesh.get_surface_count() > 0:
			var mat = mi.mesh.surface_get_material(0)
			if mat:
				info += " surf_mat=" + str(mat.get_class())
	print(info)
	for c in node.get_children():
		_inspect(c, depth + 1)
