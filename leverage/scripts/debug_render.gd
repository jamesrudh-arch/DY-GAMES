extends Node3D
var _cam: Camera3D
func _ready():
	await get_tree().create_timer(0.5).timeout
	var packed = load("res://assets/models/dygames_identity.glb")
	var root = packed.instantiate()
	add_child(root)
	root.scale = Vector3(2.2, 2.2, 2.2)
	await get_tree().process_frame
	# Stop animation
	var ap = _find_ap(root)
	if ap: ap.stop()
	# Force final pose
	_force(root)
	# Apply bright materials
	_apply_mats(root)
	# Setup camera
	_cam = Camera3D.new()
	_cam.fov = 35
	add_child(_cam)
	_cam.global_position = Vector3(0, -0.2, 4.5)
	_cam.look_at(Vector3(0, -0.2, 0))
	_cam.make_current()
	# Setup environment
	var env = WorldEnvironment.new()
	var e = Environment.new()
	e.background_mode = Environment.BG_COLOR
	e.background_color = Color(0.02, 0.03, 0.05)
	e.ambient_light_source = Environment.AMBIENT_SOURCE_COLOR
	e.ambient_light_color = Color(0.5, 0.5, 0.5)
	e.ambient_light_energy = 1.0
	env.environment = e
	add_child(env)
	# Print mesh info
	_print_meshes(root)
	# Render after 2s
	await get_tree().create_timer(2.0).timeout
	var img = get_viewport().get_texture().get_image()
	img.save_png("/home/z/my-project/download/runtime_evidence/debug_render.png")
	print("Saved debug render")
	get_tree().quit(0)

func _find_ap(node):
	if node is AnimationPlayer: return node
	for c in node.get_children():
		var f = _find_ap(c)
		if f: return f
	return null

func _force(node):
	if node is MeshInstance3D:
		node.scale = Vector3.ONE
	for c in node.get_children():
		_force(c)

func _apply_mats(node):
	if node is MeshInstance3D:
		var mi = node
		var mesh = mi.mesh
		if mesh:
			for i in range(mesh.get_surface_count()):
				var old = mesh.surface_get_material(i)
				var nm = StandardMaterial3D.new()
				nm.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
				var mn = ""
				if old and old.resource_name: mn = old.resource_name.to_lower()
				if "ember" in mn:
					nm.albedo_color = Color(1.0, 0.4, 0.1)
				elif "gold" in mn or "wordmark" in mn:
					nm.albedo_color = Color(1.0, 0.85, 0.4)
				elif "steel" in mn:
					nm.albedo_color = Color(0.9, 0.92, 0.95)
				elif "dark" in mn:
					nm.albedo_color = Color(0.3, 0.3, 0.35)
				else:
					nm.albedo_color = Color(0.8, 0.8, 0.85)
				mi.set_surface_override_material(i, nm)
				print("  Applied " + mn + " -> " + str(nm.albedo_color) + " to " + mi.name)
	for c in node.get_children():
		_apply_mats(c)

func _print_meshes(node):
	if node is MeshInstance3D:
		var aabb = node.get_aabb()
		var gp = node.global_position
		print("MESH " + node.name + " pos=" + str(gp) + " aabb=" + str(aabb.size) + " visible=" + str(node.visible))
	for c in node.get_children():
		_print_meshes(c)
