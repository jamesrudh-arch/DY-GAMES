# test_m02_starts.gd — verify that with M01 done in save, Ashfield launches M02
# Run: godot --headless --path leverage -- --test-m02-starts
extends SceneTree

func _init():
	var args = OS.get_cmdline_args() + OS.get_cmdline_user_args()
	if not args.has("--test-m02-starts"):
		quit(0); return
	print("=== M02 launch test ===")
	# Pre-set the save: M01 done, M02 next
	var st: Dictionary = SaveService.get_state()
	st["campaign"]["completed_missions"] = ["M01"]
	st["campaign"]["current_mission"] = "M02"
	SaveService.set_state(st)
	SaveService.commit("m02_test_setup")
	# Load Ashfield scene
	var scene := load("res://scenes/Ashfield.tscn")
	if scene == null:
		print("FAIL: Ashfield.tscn failed to load"); quit(1); return
	var inst: Node = scene.instantiate()
	root.add_child(inst)
	# Wait one frame for _ready to run
	await process_frame
	# Check the active mission in MissionService
	var active: String = MissionService.active_id()
	print("Active mission after Ashfield _ready: " + active)
	if active != "M02":
		print("FAIL: expected M02, got " + active); quit(1); return
	# Count M02 interactables
	var m02_count: int = 0
	for c in inst.get_children():
		if c is Area3D and (c.name as String).begins_with("m02_"):
			m02_count += 1
	print("M02 interactables spawned: " + str(m02_count))
	if m02_count != 8:
		print("FAIL: expected 8 M02 interactables, got " + str(m02_count)); quit(1); return
	print("=== M02 launches correctly when M01 done in save ===")
	quit(0)
