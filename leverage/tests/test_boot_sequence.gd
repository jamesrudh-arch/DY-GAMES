extends Node
# test_boot_sequence.gd — Verify the boot -> studio ident -> title -> menu flow.
# Per V1.1 Section 34.4: meaningful automated assertions with non-zero exit on failure.
# Run via: godot --headless --path . tests/TestBootSequence.tscn

const STUDIO_IDENT := "res://scenes/StudioIdent.tscn"
const TITLE_SEQUENCE := "res://scenes/TitleSequence.tscn"
const MAIN_MENU := "res://scenes/MainMenu.tscn"
const DYGAMES_GLB := "res://assets/models/dygames_identity.glb"
const LEVERAGE_GLB := "res://assets/models/leverage_title.glb"

var _pass := 0
var _fail := 0
var _results := []


func _assert(condition: bool, name: String, detail: String = "") -> void:
	if condition:
		_pass += 1
		_results.append("[PASS] %s%s" % [name, (": " + detail) if detail else ""])
		print("  [PASS] %s%s" % [name, (": " + detail) if detail else ""])
	else:
		_fail += 1
		_results.append("[FAIL] %s%s" % [name, (": " + detail) if detail else ""])
		print("  [FAIL] %s%s" % [name, (": " + detail) if detail else ""])


func _ready() -> void:
	# Allow autoloads to initialize
	await get_tree().process_frame
	_run_tests()


func _run_tests() -> void:
	print("\n=== BOOT SEQUENCE TEST ===")
	# 1. GLB assets load
	var dyg := load(DYGAMES_GLB) as PackedScene
	_assert(dyg != null, "dygames_glb_loads", "D'YOUNGS GAMES GLB loads as PackedScene")
	var lev := load(LEVERAGE_GLB) as PackedScene
	_assert(lev != null, "leverage_glb_loads", "LEVERAGE title GLB loads as PackedScene")

	# 2. GLB contents (meshes, materials, animations)
	if dyg:
		var dyg_inst := dyg.instantiate()
		_assert(dyg_inst != null, "dygames_instantiates")
		if dyg_inst:
			var mesh_count := _count_nodes_of_type(dyg_inst, "MeshInstance3D")
			_assert(mesh_count >= 5, "dygames_mesh_count", "found %d MeshInstance3D (expected >=5)" % mesh_count)
			var anim_player := _find_node_of_type(dyg_inst, "AnimationPlayer")
			_assert(anim_player != null, "dygames_has_animation_player")
			if anim_player:
				var anim_list: Array = anim_player.get_animation_list()
				_assert(anim_list.size() >= 5, "dygames_animation_count",
					"found %d animations (expected >=5 for component reveals)" % anim_list.size())
			dyg_inst.queue_free()
	
	if lev:
		var lev_inst := lev.instantiate()
		_assert(lev_inst != null, "leverage_instantiates")
		if lev_inst:
			var mesh_count := _count_nodes_of_type(lev_inst, "MeshInstance3D")
			_assert(mesh_count >= 3, "leverage_mesh_count", "found %d MeshInstance3D (expected >=3: wordmark, divider, subtitle, tagline)" % mesh_count)
			var anim_player := _find_node_of_type(lev_inst, "AnimationPlayer")
			_assert(anim_player != null, "leverage_has_animation_player")
			if anim_player:
				var anim_list: Array = anim_player.get_animation_list()
				_assert(anim_list.size() >= 3, "leverage_animation_count",
					"found %d animations (expected >=3 for reveal beats)" % anim_list.size())
			lev_inst.queue_free()

	# 3. Scene files load
	var si := load(STUDIO_IDENT) as PackedScene
	_assert(si != null, "studio_ident_scene_loads")
	var ts := load(TITLE_SEQUENCE) as PackedScene
	_assert(ts != null, "title_sequence_scene_loads")
	var mm := load(MAIN_MENU) as PackedScene
	_assert(mm != null, "main_menu_scene_loads")

	# 4. Autoloads present
	_assert(Log != null, "logger_autoload_present")
	_assert(Bus != null, "events_autoload_present")
	_assert(State != null, "gamestate_autoload_present")
	_assert(Trans != null, "transition_manager_autoload_present")

	# 5. Fonts load
	var barlow := load("res://assets/fonts/barlow_condensed/BarlowCondensed-Black.ttf")
	_assert(barlow != null, "barlow_condensed_loads", "OFL display font")
	var plex := load("res://assets/fonts/ibm_plex_sans/IBMPlexSans-Regular.ttf")
	_assert(plex != null, "ibm_plex_sans_loads", "OFL UI font")

	# 6. SVG masters exist
	_assert(FileAccess.file_exists("res://assets/brand/dygames_primary.svg"), "dygames_svg_exists")
	_assert(FileAccess.file_exists("res://assets/brand/leverage_title_primary.svg"), "leverage_svg_exists")
	_assert(FileAccess.file_exists("res://assets/brand/DYGAMES_BRAND_GUIDE.md"), "dygames_brand_guide_exists")
	_assert(FileAccess.file_exists("res://assets/brand/LEVERAGE_TITLE_BRAND_GUIDE.md"), "leverage_brand_guide_exists")

	# 7. Font licences exist
	_assert(FileAccess.file_exists("res://assets/fonts/barlow_condensed/LICENSE.txt"), "barlow_license_exists")
	_assert(FileAccess.file_exists("res://assets/fonts/ibm_plex_sans/LICENSE.txt"), "plex_license_exists")

	# Summary
	print("\n=== BOOT SEQUENCE TEST SUMMARY ===")
	print("PASS: %d/%d" % [_pass, _pass + _fail])
	print("FAIL: %d/%d" % [_fail, _pass + _fail])
	print("OVERALL: %s" % ("PASS" if _fail == 0 else "FAIL"))
	
	# Non-zero exit on failure (V1.1 Section 34.4)
	get_tree().quit(0 if _fail == 0 else 1)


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
