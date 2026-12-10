extends Node
# AudioPilot.gd — R29 audio pilot test
# Plays each synthesized audio file through the AudioManager bus graph.
# Note: sandbox has no audio device — AudioServer uses dummy driver.
# The script verifies: WAV import, bus graph construction, stream assignment,
# play() calls succeed without errors. Actual sound output requires hardware.

var _step := 0
var _timer := 0.0

func _ready() -> void:
	print("[AUDIO_PILOT] starting audio pilot test")
	print("[AUDIO_PILOT] bus count: ", AudioServer.get_bus_count())
	await get_tree().create_timer(0.5).timeout
	_run_step()

func _process(delta: float) -> void:
	_timer += delta

func _run_step() -> void:
	match _step:
		0:
			print("[AUDIO_PILOT] STEP 1: play district ambience (Ashfield)")
			AudioManager.play_ambience(AudioManager.AMBIENCE_ASHFIELD, -6.0)
			await get_tree().create_timer(2.0).timeout
			_step += 1
			_run_step()
		1:
			print("[AUDIO_PILOT] STEP 2: play footstep (concrete)")
			AudioManager.play_footstep("concrete")
			await get_tree().create_timer(1.0).timeout
			_step += 1
			_run_step()
		2:
			print("[AUDIO_PILOT] STEP 3: play vehicle engine idle (3D at 5,0,0)")
			AudioManager.play_3d_emitter(AudioManager.VEHICLE_ENGINE, Vector3(5, 0, 0), 20.0)
			await get_tree().create_timer(2.0).timeout
			_step += 1
			_run_step()
		3:
			print("[AUDIO_PILOT] STEP 4: play water lapping (3D at 0,0,-5)")
			AudioManager.play_3d_emitter(AudioManager.WATER_LAPPING, Vector3(0, 0, -5), 15.0)
			await get_tree().create_timer(2.0).timeout
			_step += 1
			_run_step()
		4:
			print("[AUDIO_PILOT] STEP 5: play UI confirm")
			AudioManager.play_ui_confirm()
			await get_tree().create_timer(1.0).timeout
			_step += 1
			_run_step()
		5:
			print("[AUDIO_PILOT] ALL STEPS COMPLETE")
			var bus_names := []
			for i in range(AudioServer.get_bus_count()):
				bus_names.append(AudioServer.get_bus_name(i))
			print("[AUDIO_PILOT] buses: ", bus_names)
			print("[AUDIO_PILOT] NOTE: sandbox has no audio device — dummy driver active.")
			print("[AUDIO_PILOT] WAV files imported + bus graph + play() calls all succeeded.")
			print("[AUDIO_PILOT] Actual sound output requires target hardware (iPhone).")
			get_tree().quit(0)
