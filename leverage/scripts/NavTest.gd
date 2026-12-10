extends Node3D
# NavTest.gd — Navigation + NPC pathfinding integration test
# LEVERAGE: CINDER CITY · §9.1 navigation + §5.1 NPC foundations
#
# Builds the scene in code: floor + obstacle + NavigationRegion3D (baked
# at runtime) + NPC with NavNPC script. NPC pathfinds to waypoints.
# Verifies: navmesh bakes, NPC pathfinds, NPC reaches target.

@onready var _cam: Camera3D = $Camera3D

var _npc: CharacterBody3D
var _nav_region: NavigationRegion3D
var _nav_agent: NavigationAgent3D
var _waypoints: Array[Vector3] = []
var _current_wp := 0
var _reached_count := 0
var _test_done := false
var _t := 0.0
var _bake_done := false

func _ready() -> void:
	_build_scene()
	_cam.make_current()
	_cam.global_position = Vector3(0, 18, 0.1)
	_cam.look_at(Vector3(0, 0, 0), Vector3.UP)
	print("[NAV_TEST] scene built, baking navmesh...")

func _build_scene() -> void:
	# floor
	var floor_body = StaticBody3D.new()
	floor_body.collision_layer = 1
	var floor_mesh = MeshInstance3D.new()
	var box_mesh = BoxMesh.new()
	box_mesh.size = Vector3(20, 0.1, 20)
	floor_mesh.mesh = box_mesh
	var floor_col = CollisionShape3D.new()
	var box_shape = BoxShape3D.new()
	box_shape.size = Vector3(20, 0.1, 20)
	floor_col.shape = box_shape
	floor_body.add_child(floor_mesh)
	floor_body.add_child(floor_col)
	add_child(floor_body)
	# obstacle (box in the middle)
	var obs = StaticBody3D.new()
	obs.position = Vector3(3, 0.5, 0)
	obs.collision_layer = 1
	var obs_mesh = MeshInstance3D.new()
	var om = BoxMesh.new()
	om.size = Vector3(2, 1, 2)
	obs_mesh.mesh = om
	var obs_col = CollisionShape3D.new()
	var os = BoxShape3D.new()
	os.size = Vector3(2, 1, 2)
	obs_col.shape = os
	obs.add_child(obs_mesh)
	obs.add_child(obs_col)
	add_child(obs)
	# navigation region
	_nav_region = NavigationRegion3D.new()
	_nav_region.enabled = true
	var nmesh = NavigationMesh.new()
	nmesh.parsed_geometry_type = 1  # PARSED_GEOMETRY_MESH_INSTANCES
	nmesh.source_geometry_mode = 0  # SOURCE_GEOMETRY_ROOT_NODE_CHILDREN
	nmesh.cell_size = 0.25
	nmesh.agent_radius = 0.3
	nmesh.agent_height = 1.7
	# add the floor mesh as a source (parse from this region's children)
	_nav_region.navigation_mesh = nmesh
	# add a floor mesh as child of the region (source geometry)
	var nav_floor = MeshInstance3D.new()
	var nav_box = BoxMesh.new()
	nav_box.size = Vector3(20, 0.1, 20)
	nav_floor.mesh = nav_box
	_nav_region.add_child(nav_floor)
	add_child(_nav_region)
	# NPC
	_npc = CharacterBody3D.new()
	_npc.position = Vector3(-8, 0.9, -8)
	var npc_col = CollisionShape3D.new()
	var cap = CapsuleShape3D.new()
	cap.radius = 0.3
	cap.height = 1.7
	npc_col.shape = cap
	npc_col.position = Vector3(0, 0.85, 0)
	_npc.add_child(npc_col)
	var npc_mesh = MeshInstance3D.new()
	var cm = CapsuleMesh.new()
	cm.radius = 0.3
	cm.height = 1.7
	npc_mesh.mesh = cm
	npc_mesh.position = Vector3(0, 0.85, 0)
	_npc.add_child(npc_mesh)
	_nav_agent = NavigationAgent3D.new()
	_nav_agent.set_script(load("res://scripts/NavNPC.gd"))
	_npc.add_child(_nav_agent)
	add_child(_npc)
	# waypoints (4 corners of the floor, avoiding obstacle)
	_waypoints = [
		Vector3(8, 0, 8),
		Vector3(-8, 0, 8),
		Vector3(8, 0, -8),
		Vector3(-8, 0, -8),
	]

func _physics_process(delta: float) -> void:
	_t += delta
	if not _bake_done:
		_nav_region.bake_navigation_mesh(true)
		_bake_done = true
		# wait several frames for region to link to map
		for i in range(5):
			await get_tree().physics_frame
		var rid = _nav_region.get_region_rid()
		var map = NavigationServer3D.region_get_map(rid)
		var default_map = get_world_3d().get_navigation_map()
		print("[NAV_TEST] baked, region=", rid, " region_map=", map, " default_map=", default_map)
		# if region not linked, force it
		if not map.is_valid():
			print("[NAV_TEST] WARNING: no map, creating one")
			map = NavigationServer3D.map_create()
			NavigationServer3D.map_set_active(map, true)
			NavigationServer3D.region_set_map(rid, map)
		# query path
		var path = NavigationServer3D.map_get_path(default_map, Vector3(-8, 0.9, -8), Vector3(8, 0, 8), true)
		print("[NAV_TEST] default_map path_size=", path.size())
		if path.size() == 0:
			# try region's map
			path = NavigationServer3D.map_get_path(map, Vector3(-8, 0.9, -8), Vector3(8, 0, 8), true)
			print("[NAV_TEST] region_map path_size=", path.size())
		if path.size() > 0:
			var first_pts = []
			for i in range(min(5, path.size())):
				first_pts.append(str(path[i].round()))
			print("[NAV_TEST] path first 5: ", ", ".join(first_pts))
		_set_next_waypoint()
		return
	if _test_done:
		return
	# check if NPC reached current waypoint
	if not _nav_agent.has_target():
		_reached_count += 1
		print("[NAV_TEST] reached waypoint %d/%d at %s" % [_current_wp, _waypoints.size(), str(_npc.global_position.round())])
		if _current_wp < _waypoints.size() - 1:
			_current_wp += 1
			_set_next_waypoint()
		else:
			_finish()
	# periodic status
	if int(_t * 2) != int((_t - delta) * 2):
		print("[NAV_TEST] t=%.1f npc=%s target=%s" % [_t, str(_npc.global_position.round()), str(_nav_agent.target_position.round())])

func _set_next_waypoint() -> void:
	var wp = _waypoints[_current_wp]
	_nav_agent.call("set_target", wp)
	print("[NAV_TEST] NPC navigating to waypoint %d: %s (npc pos=%s)" % [_current_wp, str(wp), str(_npc.global_position.round())])

func _process(delta: float) -> void:
	if _bake_done and not _test_done and _nav_agent.has_target():
		# debug: print path info occasionally
		if int(_t * 2) != int((_t - delta) * 2):
			var path = _nav_agent.get_current_navigation_path()
			print("[NAV_TEST] path_size=%d next=%s dist_to_target=%.1f" % [
				path.size() if path else 0,
				str(_nav_agent.get_next_path_position().round()) if _nav_agent.get_next_path_position() else "none",
				_nav_agent.distance_to_target()])

func _finish() -> void:
	_test_done = true
	print("")
	print("=== NAVIGATION TEST RESULTS ===")
	print("waypoints reached: %d/%d" % [_reached_count, _waypoints.size()])
	var total_dist = _npc.global_position.distance_to(Vector3(-8, 0.9, -8))
	print("NPC total travel: %.1f m" % total_dist)
	var passed = _reached_count >= 3  # at least 3 of 4 waypoints
	print("reached >=3 waypoints: " + ("PASS" if passed else "FAIL"))
	var report = "NAVIGATION + NPC PATHFINDING TEST\n"
	report += "Date: " + str(Time.get_datetime_dict_from_system()) + "\n\n"
	report += "waypoints_reached: %d/%d\n" % [_reached_count, _waypoints.size()]
	report += "total_travel_m: %.1f\n" % total_dist
	report += "reached_gt_3: %s\n" % ("PASS" if passed else "FAIL")
	report += "\nOVERALL: " + ("PASS" if passed else "FAIL")
	var f = FileAccess.open("res://tests/test_nav_report.txt", FileAccess.WRITE)
	if f: f.store_string(report); f.close()
	print("OVERALL: " + ("PASS" if passed else "FAIL"))
	get_tree().quit(0)
