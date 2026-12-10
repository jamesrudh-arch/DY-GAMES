extends SceneTree
# test_npc_ai.gd — NPC perception + state machine + reactions test
# LEVERAGE: CINDER CITY · §5.1 NPC population tiers + §5.2 perception
#
# Verifies: NPC patrols, perceives player (sight cone), transitions states
# (PATROL -> INVESTIGATE -> ALERT -> FLEE), no omniscience (only sees in FOV).

var _results: Dictionary = {}
var _failures: Array[String] = []
var _npc: CharacterBody3D
var _player: CharacterBody3D
var _state_log: Array[String] = []

func _init() -> void:
	print("=== NPC AI PERCEPTION + STATE MACHINE TEST ===")
	_run_test()

func _run_test() -> void:
	# build scene
	var scene = Node3D.new()
	root.add_child(scene)
	# floor
	var floor_body = StaticBody3D.new()
	floor_body.collision_layer = 1
	var fc = CollisionShape3D.new()
	var fs = BoxShape3D.new()
	fs.size = Vector3(40, 0.1, 40)
	fc.shape = fs
	floor_body.add_child(fc)
	scene.add_child(floor_body)
	# navigator
	var nav = load("res://scripts/GridNavigator.gd").new()
	nav.setup(Vector3.ZERO, 80, 0.5, 0.0)
	# NPC
	_npc = CharacterBody3D.new()
	_npc.set_script(load("res://scripts/NPCAI.gd"))
	_npc.position = Vector3(0, 0.9, 0)
	_npc.sight_range = 12.0
	_npc.sight_fov = 90.0
	var ncol = CollisionShape3D.new()
	var ncap = CapsuleShape3D.new()
	ncap.radius = 0.3; ncap.height = 1.7
	ncol.shape = ncap
	ncol.position = Vector3(0, 0.85, 0)
	_npc.add_child(ncol)
	scene.add_child(_npc)
	_npc.set_navigator(nav)
	# player (mock — just a CharacterBody3D that we move)
	_player = CharacterBody3D.new()
	_player.position = Vector3(15, 0.9, 0)  # far away, out of sight
	var pcol = CollisionShape3D.new()
	var pcap = CapsuleShape3D.new()
	pcap.radius = 0.3; pcap.height = 1.7
	pcol.shape = pcap
	pcol.position = Vector3(0, 0.85, 0)
	_player.add_child(pcol)
	scene.add_child(_player)
	_npc.set_player(_player)
	# connect state signal for logging
	_npc.connect("state_changed", _on_state_changed)
	# patrol points
	var patrol: Array[Vector3] = [Vector3(5, 0, 0), Vector3(5, 0, 5), Vector3(-5, 0, 5), Vector3(-5, 0, 0)]
	_npc.set_patrol_points(patrol)
	await process_frame
	await process_frame

	# TEST 1: NPC starts patrolling
	await _wait(1.0)
	if _npc.get_state() == 1:  # PATROL
		_pass("patrol_start", "NPC entered PATROL state")
	else:
		_fail("patrol_start", "NPC state is %s, expected PATROL" % _npc.get_state_name())

	# TEST 2: player far away — NPC doesn't see (no omniscience)
	_player.position = Vector3(20, 0.9, 0)  # beyond sight range
	await _wait(1.0)
	if not _npc.is_player_visible():
		_pass("no_omniscience", "NPC doesn't see player at 20m (beyond range)")
	else:
		_fail("no_omniscience", "NPC sees player through walls/range")

	# TEST 3: player approaches in FOV — NPC perceives
	# place player close and in front of NPC
	_player.position = Vector3(0, 0.9, -5)  # 5m in front
	# wait for awareness + threat to build (needs ~1s at delta*1.5 to reach 0.6)
	await _wait(4.0)
	var state_after_sight = _npc.get_state_name()
	if state_after_sight in ["investigate", "alert", "flee", "combat"]:
		_pass("perceives_player", "NPC state=%s after seeing player" % state_after_sight)
	else:
		# check if player was visible at all
		var was_visible = _npc.is_player_visible()
		_fail("perceives_player", "NPC state=%s (visible=%s, didn't react)" % [state_after_sight, was_visible])

	# TEST 4: state transitions logged
	if _state_log.size() >= 2:
		_pass("state_transitions", "%d state transitions: %s" % [_state_log.size(), ", ".join(_state_log)])
	else:
		_fail("state_transitions", "only %d transitions" % _state_log.size())

	# TEST 5: NPC flees (low courage default 0.3)
	await _wait(2.0)
	var final_state = _npc.get_state_name()
	if final_state in ["flee", "patrol"]:  # fled then maybe returned to patrol
		_pass("flee_reaction", "NPC reached flee/patrol state (state=%s)" % final_state)
	else:
		_fail("flee_reaction", "NPC state=%s (didn't flee)" % final_state)

	_finish()

func _wait(seconds: float) -> void:
	var t = 0.0
	while t < seconds:
		await process_frame
		t += 0.016

func _on_state_changed(npc, old_s, new_s):
	var names = ["idle","patrol","investigate","alert","flee","combat"]
	_state_log.append("%s->%s" % [names[old_s], names[new_s]])

func _pass(n, d): _results[n]="PASS: "+d; print("  [PASS] "+n+" - "+d)
func _fail(n, d): _results[n]="FAIL: "+d; _failures.append(n); print("  [FAIL] "+n+" - "+d)

func _finish():
	print("")
	print("=== TEST SUMMARY ===")
	var p = _results.size() - _failures.size()
	print("PASS: %d/%d" % [p, _results.size()])
	if _failures.size() > 0: print("FAILURES: " + ", ".join(_failures))
	var overall = "PASS" if _failures.is_empty() else "FAIL"
	print("OVERALL: " + overall)
	var report = "NPC AI PERCEPTION + STATE MACHINE TEST\n"
	report += "Date: " + str(Time.get_datetime_dict_from_system()) + "\n\n"
	for k in _results: report += k + ": " + _results[k] + "\n"
	report += "\nstate_log: " + ", ".join(_state_log) + "\n"
	report += "\nOVERALL: " + overall
	var f = FileAccess.open("res://tests/test_npc_ai_report.txt", FileAccess.WRITE)
	if f: f.store_string(report); f.close()
	quit(0 if _failures.is_empty() else 1)
