extends Node3D
func _ready():
	await get_tree().create_timer(0.5).timeout
	var packed = load("res://assets/models/dygames_identity.glb")
	var root = packed.instantiate()
	add_child(root)
	root.scale = Vector3(2.2, 2.2, 2.2)
	# Force final pose
	_force_final(root)
	await get_tree().create_timer(1.0).timeout
	_check(root)
	get_tree().quit(0)

func _force_final(node):
	if node is MeshInstance3D:
		node.scale = Vector3.ONE
	for c in node.get_children():
		_force_final(c)

func _check(node):
	if node is MeshInstance3D:
		var aabb = node.get_aabb()
		print("  " + node.name + ": scale " + str(node.scale) + " aabb " + str(aabb.size))
	for c in node.get_children():
		_check(c)
