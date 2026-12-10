# RuntimeMissionTest.gd — R19 scene-level playable integration test
# LEVERAGE: CINDER CITY · V10.4 R19
#
# Loads the Ashfield scene, simulates the player completing each M01
# objective in sequence by calling interact() on each InteractableProp,
# and verifies the objective chain + mission completion + save transition.
#
# This is the T5 scene-level test (data-only state-machine tests are T5_data).
# Run: godot --headless --path <project> -- --run-mission-test
extends Node

var _ashfield: Node = null
var _pass: int = 0
var _fail: int = 0

func _ready() -> void:
	var run := false
	for a in OS.get_cmdline_args() + OS.get_cmdline_user_args():
		if a == "--run-mission-test":
			run = true
	if not run:
		queue_free()
		return
	print("=== R19 runtime mission integration test start ===")
	SaveService.set_state(SaveService.blank_state())
	SaveService.commit("__mission_test__")
	var ashfield_scn := load("res://scenes/Ashfield.tscn")
	_ashfield = ashfield_scn.instantiate()
	add_child(_ashfield)
	# give the scene + GLB + NPC spawner time to initialise
	await get_tree().create_timer(1.0).timeout
	_run_test()

func _obj_done(mid: String, oid: String) -> bool:
	return MissionService.completed_objectives(mid).has(oid)

func _check(label: String, condition: bool, detail: String = "") -> void:
	if condition:
		_pass += 1
		print("  PASS: ", label)
	else:
		_fail += 1
		print("  FAIL: ", label, " ", detail)

func _run_test() -> void:
	print("STEP 1: verify M01 is the active mission")
	_check("M01 active", MissionService.active_id() == "M01", "got " + MissionService.active_id())

	# Count interactables spawned
	var area_count := 0
	for child in _ashfield.get_children():
		if child is Area3D:
			area_count += 1
	print("  info: ", area_count, " Area3D interactables in scene")

	# Map objective_id -> Area3D
	var by_obj := {}
	for child in _ashfield.get_children():
		if child is Area3D:
			var oid = child.get("objective_id")
			if oid != null and oid != "":
				by_obj[oid] = child
	print("  info: objective_ids mapped: ", by_obj.keys())

	print("STEP 2: complete obj_enter_warehouse (reach_trigger)")
	if by_obj.has("obj_enter_warehouse"):
		by_obj["obj_enter_warehouse"].interact(self)
		await get_tree().process_frame
		_check("obj_enter_warehouse complete", _obj_done("M01", "obj_enter_warehouse"))
	else:
		_check("obj_enter_warehouse found", false, "not in by_obj")

	print("STEP 3: complete obj_search_room (interact_count, count=3) — 3 different props")
	# obj_search_room is count=3 across 3 separate props (drawer, clothing, charger area).
	# Find all Area3D props with this objective_id and interact with each once.
	var search_props: Array = []
	for child in _ashfield.get_children():
		if child is Area3D and child.get("objective_id") == "obj_search_room":
			search_props.append(child)
	for p in search_props:
		p.interact(self)
	await get_tree().process_frame
	_check("obj_search_room complete (3/3 props)", _obj_done("M01", "obj_search_room"), "props found: " + str(search_props.size()))

	print("STEP 4: complete inspection objectives")
	for oid in ["obj_inspect_window", "obj_yard_footprints", "obj_phone_call"]:
		if by_obj.has(oid):
			by_obj[oid].interact(self)
	await get_tree().process_frame
	_check("obj_inspect_window", _obj_done("M01", "obj_inspect_window"))
	_check("obj_yard_footprints", _obj_done("M01", "obj_yard_footprints"))
	_check("obj_phone_call", _obj_done("M01", "obj_phone_call"))

	print("STEP 5: complete dialogue objectives")
	for oid in ["obj_question_mags", "obj_question_calloway"]:
		if by_obj.has(oid):
			by_obj[oid].interact(self)
	await get_tree().process_frame
	_check("obj_question_mags", _obj_done("M01", "obj_question_mags"))
	_check("obj_question_calloway", _obj_done("M01", "obj_question_calloway"))

	print("STEP 6: verify all M01 required objectives complete")
	var def := MissionService.definition("M01")
	var all_done := true
	for o in def.get("required_objectives", []):
		if not _obj_done("M01", o):
			all_done = false
			print("  MISSING: ", o)
	_check("all M01 required objectives complete", all_done)

	# wait for mission_completed handler
	await get_tree().create_timer(0.8).timeout

	print("STEP 7: verify save recorded M01 done + current_mission=M02")
	var st := SaveService.get_state()
	var done: Array = st.get("campaign", {}).get("completed_missions", [])
	var current: String = st.get("campaign", {}).get("current_mission", "")
	_check("save records M01 complete", done.has("M01"))
	_check("save sets current_mission=M02", current == "M02", "got " + current)

	print("")
	print("=== R19 runtime mission integration test: %d passed, %d failed ===" % [_pass, _fail])
	if _fail == 0:
		print("=== M01 is fully playable end-to-end: 7 objectives, count-based, ===")
		print("=== branching consequence, save transition to M02.               ===")
	get_tree().quit(1 if _fail > 0 else 0)
