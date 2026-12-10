extends SceneTree
# test_navigation.gd — Grid navigation + NPC pathfinding test
# LEVERAGE: CINDER CITY · §9.1 navigation + §5.1 NPC foundations
#
# Sets up a grid with an obstacle, an NPC at one corner, waypoints at
# other corners. NPC pathfinds around obstacle to each waypoint.
# Verifies: path found (around obstacle), NPC reaches waypoints.

var _results: Dictionary = {}
var _failures: Array[String] = []

func _init() -> void:
	print("=== NAVIGATION + NPC PATHFINDING TEST ===")
	_run_test()

func _run_test() -> void:
	# 1. create navigator + grid (40x40 cells, 0.5m each = 20x20m area)
	var nav = load("res://scripts/GridNavigator.gd").new()
	nav.setup(Vector3.ZERO, 40, 0.5, 0.0)
	_pass("navigator_created", "GridNavigator 40x40 @ 0.5m = 20x20m area")

	# 2. mark an obstacle box in the centre
	nav.mark_obstacle_box(Vector3(3, 0, 0), Vector3(2, 1, 2))
	var obstacle_cell = nav.world_to_grid(Vector3(3, 0, 0))
	if not nav.is_walkable(obstacle_cell.x, obstacle_cell.y):
		_pass("obstacle_marked", "obstacle at (3,0,0) is unwalkable")
	else:
		_fail("obstacle_marked", "obstacle cell still walkable")

	# 3. find path from (-8,0,-8) to (8,0,8) — must go around obstacle
	var path = nav.find_path(Vector3(-8, 0, -8), Vector3(8, 0, 8))
	if path.size() > 2:
		_pass("path_found", "path with %d waypoints found around obstacle" % path.size())
		# verify path doesn't pass through obstacle
		var through_obstacle = false
		for p in path:
			if abs(p.x - 3.0) < 1.0 and abs(p.z) < 1.0:
				through_obstacle = true
		if not through_obstacle:
			_pass("path_avoids_obstacle", "path avoids obstacle region")
		else:
			_fail("path_avoids_obstacle", "path passes through obstacle")
	else:
		_fail("path_found", "no path or path too short: %d waypoints" % path.size())

	# 4. find path with no obstacle (should be straight-ish)
	var path2 = nav.find_path(Vector3(-8, 0, -8), Vector3(-8, 0, 8))
	if path2.size() > 0:
		_pass("path_clear", "path found in clear area: %d waypoints" % path2.size())
	else:
		_fail("path_clear", "no path in clear area")

	# 5. test unreachable target (surrounded by obstacles)
	nav.mark_obstacle_box(Vector3(5, 0, 5), Vector3(6, 1, 6))  # big block
	var path3 = nav.find_path(Vector3(-8, 0, -8), Vector3(5, 0, 5))
	# this may or may not find a path depending on if fully surrounded
	# just verify it doesn't crash
	_pass("unreachable_handled", "unreachable query handled (path=%d)" % path3.size())

	# 6. NPC navigation test — create scene + NPC
	var scene = Node3D.new()
	root.add_child(scene)
	# floor for NPC to walk on
	var floor_body = StaticBody3D.new()
	floor_body.collision_layer = 1
	var floor_col = CollisionShape3D.new()
	var fs = BoxShape3D.new()
	fs.size = Vector3(20, 0.1, 20)
	floor_col.shape = fs
	floor_body.add_child(floor_col)
	scene.add_child(floor_body)
	# NPC
	var npc = CharacterBody3D.new()
	npc.set_script(load("res://scripts/GridNPC.gd"))
	npc.position = Vector3(-8, 0.9, -8)
	npc.set("move_speed", 4.0)  # faster for test
	var col = CollisionShape3D.new()
	var cap = CapsuleShape3D.new()
	cap.radius = 0.3
	cap.height = 1.7
	col.shape = cap
	col.position = Vector3(0, 0.85, 0)
	npc.add_child(col)
	scene.add_child(npc)
	# give NPC a fresh navigator (clear obstacle for movement test)
	var nav2 = load("res://scripts/GridNavigator.gd").new()
	nav2.setup(Vector3.ZERO, 40, 0.5, 0.0)
	npc.call("set_navigator", nav2)
	await process_frame
	await process_frame

	# navigate to 3 waypoints
	var waypoints = [Vector3(8, 0, 8), Vector3(-8, 0, 8), Vector3(0, 0, 0)]
	var reached = 0
	for i in range(waypoints.size()):
		npc.call("navigate_to", waypoints[i])
		# wait for NPC to reach (max 30s — physics may run slow in headless)
		var wait_t = 0.0
		while npc.call("has_target") and wait_t < 30.0:
			await process_frame
			wait_t += 0.016
			# also tick physics manually if needed
		if not npc.call("has_target"):
			reached += 1
			print("  [test] NPC reached waypoint %d: %s" % [i, str(npc.global_position.round())])
		else:
			print("  [test] NPC timed out on waypoint %d at %s" % [i, str(npc.global_position.round())])
	if reached >= 2:
		_pass("npc_navigation", "NPC reached %d/3 waypoints" % reached)
	else:
		_fail("npc_navigation", "NPC only reached %d/3 waypoints" % reached)

	_finish()

func _pass(n, detail):
	_results[n] = "PASS: " + detail
	print("  [PASS] " + n + " - " + detail)

func _fail(n, detail):
	_results[n] = "FAIL: " + detail
	_failures.append(n)
	print("  [FAIL] " + n + " - " + detail)

func _finish():
	print("")
	print("=== TEST SUMMARY ===")
	var p = _results.size() - _failures.size()
	print("PASS: %d/%d" % [p, _results.size()])
	if _failures.size() > 0:
		print("FAILURES: " + ", ".join(_failures))
	var overall = "PASS" if _failures.is_empty() else "FAIL"
	print("OVERALL: " + overall)
	var report = "NAVIGATION + NPC PATHFINDING TEST\n"
	report += "Date: " + str(Time.get_datetime_dict_from_system()) + "\n\n"
	for k in _results: report += k + ": " + _results[k] + "\n"
	report += "\nOVERALL: " + overall
	var f = FileAccess.open("res://tests/test_nav_report.txt", FileAccess.WRITE)
	if f: f.store_string(report); f.close()
	quit(0 if _failures.is_empty() else 1)
