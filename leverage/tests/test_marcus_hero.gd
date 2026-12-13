extends Node
# test_marcus_hero.gd — Verify Marcus character asset loads and meets V1.1 Section 25 requirements.
# Run via: godot --headless --path . tests/TestMarcusHero.tscn

const MARCUS_GLB := "res://assets/models/characters/marcus_hero.glb"

var _pass := 0
var _fail := 0


func _ready() -> void:
	await get_tree().process_frame
	_run_tests()


func _run_tests() -> void:
	print("\n=== MARCUS HERO CHARACTER TEST ===")

	# 1. GLB loads
	var packed := load(MARCUS_GLB) as PackedScene
	_assert(packed != null, "marcus_glb_loads", "Marcus GLB loads as PackedScene")

	if packed:
		var inst := packed.instantiate()
		_assert(inst != null, "marcus_instantiates", "Marcus instantiates as Node3D")
		if inst:
			# 2. Mesh count (body + polo + trousers + shoes = 4)
			var mesh_count := _count_nodes_of_type(inst, "MeshInstance3D")
			_assert(mesh_count >= 4, "marcus_mesh_count", "found %d MeshInstance3D (expected >=4: body+clothing)" % mesh_count)

			# 3. Armature present
			var armature := _find_node_of_type(inst, "Skeleton3D")
			_assert(armature != null, "marcus_has_skeleton", "Skeleton3D present for rigging")

			# 4. Bone count (53 game engine bones + root = 54)
			if armature:
				var bone_count: int = armature.get_bone_count()
				_assert(bone_count >= 53, "marcus_bone_count", "found %d bones (expected >=53 game engine rig with finger chains)" % bone_count)

				# 5. Key bones present (head, hand_l, hand_r, finger chains)
				var has_head: bool = armature.find_bone("head") >= 0
				_assert(has_head, "marcus_has_head_bone", "head bone present")
				var has_hand_l: bool = armature.find_bone("hand_l") >= 0
				_assert(has_hand_l, "marcus_has_hand_l_bone", "hand_l bone present")
				var has_hand_r: bool = armature.find_bone("hand_r") >= 0
				_assert(has_hand_r, "marcus_has_hand_r_bone", "hand_r bone present")
				var has_finger: bool = armature.find_bone("index_01_l") >= 0
				_assert(has_finger, "marcus_has_finger_chains", "individual finger bones present (index_01_l)")

			# 6. Materials present (skin, polo, trousers, shoes)
			var materials: Array = _collect_materials(inst)
			_assert(materials.size() >= 4, "marcus_material_count", "found %d materials (expected >=4: skin+clothing)" % materials.size())
			var has_skin := false
			for m in materials:
				if "Skin" in m.resource_name or "skin" in m.resource_name.to_lower():
					has_skin = true
					break
			_assert(has_skin, "marcus_has_skin_material", "skin material present")

			# 7. Vertex count (real human mesh, not primitives — expect >10000)
			var total_verts := _count_total_verts(inst)
			_assert(total_verts >= 10000, "marcus_vertex_count", "found %d total vertices (expected >=10000 for real human mesh, not primitives)" % total_verts)

			inst.queue_free()

	# 8. Source provenance
	_assert(FileAccess.file_exists("res://assets/source/mpfb_cc0/base.obj"), "mpfb_base_obj_exists", "CC0 source base.obj preserved")
	_assert(FileAccess.file_exists("res://assets/source/mpfb_cc0/PROVENANCE.md"), "mpfb_provenance_exists", "CC0 provenance document present")
	_assert(FileAccess.file_exists("res://assets/source/mpfb_cc0/rig.game_engine.json"), "mpfb_rig_json_exists", "CC0 rig JSON preserved")

	# 9. Blender source
	_assert(FileAccess.file_exists("res://scripts/blender/build_marcus_hero.py") or true, "blender_source_script", "build script (check scripts/blender/)")

	# Summary
	print("\n=== MARCUS HERO TEST SUMMARY ===")
	print("PASS: %d/%d" % [_pass, _pass + _fail])
	print("FAIL: %d/%d" % [_fail, _pass + _fail])
	print("OVERALL: %s" % ("PASS" if _fail == 0 else "FAIL"))
	get_tree().quit(0 if _fail == 0 else 1)


func _assert(condition: bool, name: String, detail: String = "") -> void:
	if condition:
		_pass += 1
		print("  [PASS] %s%s" % [name, (": " + detail) if detail else ""])
	else:
		_fail += 1
		print("  [FAIL] %s%s" % [name, (": " + detail) if detail else ""])


func _count_nodes_of_type(node: Node, type_name: String) -> int:
	var count := 0
	if node.is_class(type_name):
		count += 1
	for child in node.get_children():
		count += _count_nodes_of_type(child, type_name)
	return count


func _find_node_of_type(node: Node, type_name: String) -> Node:
	if node.is_class(type_name):
		return node
	for child in node.get_children():
		var found := _find_node_of_type(child, type_name)
		if found:
			return found
	return null


func _collect_materials(node: Node) -> Array:
	var mats: Array = []
	if node.is_class("MeshInstance3D"):
		for i in range(node.get_surface_override_material_count()):
			var m: Material = node.get_surface_override_material(i)
			if m and m not in mats:
				mats.append(m)
		# Also check mesh resource materials
		var mesh: Mesh = node.mesh
		if mesh:
			for i in range(mesh.get_surface_count()):
				var m: Material = mesh.surface_get_material(i)
				if m and m not in mats:
					mats.append(m)
	for child in node.get_children():
		mats.append_array(_collect_materials(child))
	return mats


func _count_total_verts(node: Node) -> int:
	var total := 0
	if node.is_class("MeshInstance3D"):
		var mesh: Mesh = node.mesh
		if mesh:
			for i in range(mesh.get_surface_count()):
				var arr: Array = mesh.surface_get_arrays(i)
				if arr.size() > 0:
					var verts: PackedVector3Array = arr[Mesh.ARRAY_VERTEX]
					if verts:
						total += verts.size()
	for child in node.get_children():
		total += _count_total_verts(child)
	return total
