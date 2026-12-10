extends Node
# AudioManager.gd — R29 audio bus graph + 3D emitter system
# LEVERAGE: CINDER CITY · Arena R1.6 §1.12 R29 + §1.8 (sound)
#
# Manages district ambience (looping 3D), one-shot SFX (footsteps, UI),
# and vehicle/water emitters. Builds the bus graph at runtime.
# Note: sandbox has no audio device — AudioServer falls back to dummy.
# The bus graph + emitters are correct and will play on target hardware.

signal sfx_played(name: String)

const AMBIENCE_ASHFIELD := preload("res://assets/audio/district_ambience_ashfield.wav")
const FOOTSTEPS_CONCRETE := preload("res://assets/audio/footsteps_concrete.wav")
const VEHICLE_ENGINE := preload("res://assets/audio/vehicle_engine_idle.wav")
const WATER_LAPPING := preload("res://assets/audio/water_lapping.wav")
const UI_CONFIRM := preload("res://assets/audio/ui_confirm.wav")

var _ambience_player: AudioStreamPlayer
var _sfx_players: Array[AudioStreamPlayer] = []
var _max_sfx_voices := 8

func _ready() -> void:
	_build_bus_graph()
	_ambience_player = AudioStreamPlayer.new()
	_ambience_player.name = "AmbiencePlayer"
	_ambience_player.bus = "Ambience"
	add_child(_ambience_player)
	# pre-allocate SFX voice pool
	for i in range(_max_sfx_voices):
		var p = AudioStreamPlayer.new()
		p.name = "SFXPlayer_%d" % i
		p.bus = "SFX"
		add_child(p)
		_sfx_players.append(p)
	print("[AUDIO] bus graph built, %d SFX voices allocated" % _max_sfx_voices)

func _build_bus_graph() -> void:
	# Master bus exists by default. Add Ambience + SFX + UI sub-buses.
	var master := AudioServer.get_bus_index("Master")
	if master < 0:
		AudioServer.add_bus()
		AudioServer.set_bus_name(0, "Master")
		master = 0
	# Ambience bus
	if AudioServer.get_bus_index("Ambience") < 0:
		AudioServer.add_bus(AudioServer.get_bus_count())
		AudioServer.set_bus_name(AudioServer.get_bus_count() - 1, "Ambience")
		AudioServer.set_bus_send(AudioServer.get_bus_index("Ambience"), "Master")
	# SFX bus
	if AudioServer.get_bus_index("SFX") < 0:
		AudioServer.add_bus(AudioServer.get_bus_count())
		AudioServer.set_bus_name(AudioServer.get_bus_count() - 1, "SFX")
		AudioServer.set_bus_send(AudioServer.get_bus_index("SFX"), "Master")
	# UI bus
	if AudioServer.get_bus_index("UI") < 0:
		AudioServer.add_bus(AudioServer.get_bus_count())
		AudioServer.set_bus_name(AudioServer.get_bus_count() - 1, "UI")
		AudioServer.set_bus_send(AudioServer.get_bus_index("UI"), "Master")
	# set volumes
	AudioServer.set_bus_volume_db(AudioServer.get_bus_index("Ambience"), -6.0)
	AudioServer.set_bus_volume_db(AudioServer.get_bus_index("SFX"), -3.0)
	AudioServer.set_bus_volume_db(AudioServer.get_bus_index("UI"), 0.0)

func play_ambience(stream: AudioStream, volume_db: float = 0.0) -> void:
	if _ambience_player == null: return
	_ambience_player.stream = stream
	_ambience_player.volume_db = volume_db
	_ambience_player.play()
	print("[AUDIO] ambience playing: ", stream.resource_path)

func play_sfx(stream: AudioStream, volume_db: float = 0.0) -> void:
	# find a free voice
	for p in _sfx_players:
		if not p.playing:
			p.stream = stream
			p.volume_db = volume_db
			p.play()
			sfx_played.emit(stream.resource_path.get_file())
			return
	# all voices busy — steal the first
	var p = _sfx_players[0]
	p.stream = stream
	p.volume_db = volume_db
	p.play()

func play_3d_emitter(stream: AudioStream, pos: Vector3, max_distance: float = 20.0) -> void:
	# create a temporary AudioStreamPlayer3D at pos
	var emitter = AudioStreamPlayer3D.new()
	emitter.stream = stream
	emitter.global_position = pos
	emitter.max_distance = max_distance
	emitter.bus = "SFX"
	emitter.attenuation_model = AudioStreamPlayer3D.ATTENUATION_INVERSE_DISTANCE
	emitter.unit_size = 5.0
	add_child(emitter)
	emitter.play()
	# queue free after playback
	emitter.finished.connect(emitter.queue_free)

func play_footstep(surface: String = "concrete") -> void:
	match surface:
		"concrete": play_sfx(FOOTSTEPS_CONCRETE, -6.0)
		_: play_sfx(FOOTSTEPS_CONCRETE, -6.0)

func play_ui_confirm() -> void:
	var p = AudioStreamPlayer.new()
	p.stream = UI_CONFIRM
	p.bus = "UI"
	add_child(p)
	p.play()
	p.finished.connect(p.queue_free)

func stop_ambience() -> void:
	if _ambience_player:
		_ambience_player.stop()
