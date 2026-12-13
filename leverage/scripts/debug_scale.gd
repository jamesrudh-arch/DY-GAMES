extends Node3D
var _elapsed := 0.0
func _ready():
	await get_tree().create_timer(0.5).timeout
	var packed = load("res://assets/models/dygames_identity.glb")
	var root = packed.instantiate()
	add_child(root)
	root.scale = Vector3(2.2, 2.2, 2.2)
	print("Root scale set to: ", root.scale)
	var ap = _find_ap(root)
	if ap:
		var anims = ap.get_animation_list()
		print("Animations: ", anims)
		ap.play(anims[0])
	await get_tree().create_timer(4.0).timeout
	print("After 4s, root scale: ", root.scale)
	_check_meshes(root)
	get_tree().quit(0)

func _find_ap(node):
	if node is AnimationPlayer:
		return node
	for c in node.get_children():
		var f = _find_ap(c)
		if f: return f
	return null

func _check_meshes(node):
	if node is MeshInstance3D:
		var aabb = node.get_aabb()
		print("  Mesh " + node.name + ": aabb size " + str(aabb.size) + " scale " + str(node.scale))
	for c in node.get_children():
		_check_meshes(c)
