extends Node3D
# TitleSequence.gd — LEVERAGE: CINDER CITY title runtime sequence.
# Per V1.1 Section 20 + 21.2: LEVERAGE title emerges in depth,
# CINDER CITY reveal, tagline, hold, transition to opening cinematic.

const LEVERAGE_GLB := "res://assets/models/leverage_title.glb"
const DURATION := 5.0
const SKIP_TARGET := "res://scenes/MainMenu.tscn"  # placeholder until opening cinematic built

var _player: AnimationPlayer
var _elapsed := 0.0
var _skipped := false
var _root: Node3D
var _camera: Camera3D


func _ready() -> void:
	Log.info("TitleSequence: starting LEVERAGE: CINDER CITY title (5s)")
	_setup_camera()
	_load_title()
	set_process_input(true)
	set_process(true)


func _setup_camera() -> void:
	_camera = Camera3D.new()
	_camera.fov = 42
	add_child(_camera)
	_camera.global_position = Vector3(0, -0.08, 4.2)
	_camera.look_at(Vector3(0, -0.08, 0))
	_camera.make_current()


func _load_title() -> void:
	var packed := load(LEVERAGE_GLB) as PackedScene
	if packed == null:
		Log.error("TitleSequence: failed to load %s" % LEVERAGE_GLB)
		_advance()
		return
	_root = packed.instantiate() as Node3D
	if _root == null:
		Log.error("TitleSequence: instantiated node is not Node3D")
		_advance()
		return
	add_child(_root)
	_player = _find_animation_player(_root)
	if _player:
		var anim_list := _player.get_animation_list()
		Log.info("TitleSequence: %d animations available" % anim_list.size())
		if anim_list.size() > 0:
			_player.play(anim_list[0])
			for i in range(1, anim_list.size()):
				_player.play(anim_list[i], 0.0, 1.0, false)
	else:
		Log.warn("TitleSequence: no AnimationPlayer found; static display")


func _find_animation_player(node: Node) -> AnimationPlayer:
	if node is AnimationPlayer:
		return node
	for child in node.get_children():
		var found := _find_animation_player(child)
		if found:
			return found
	return null


func _process(delta: float) -> void:
	_elapsed += delta
	if _elapsed >= DURATION and not _skipped:
		_advance()


func _input(event: InputEvent) -> void:
	if event.is_action_pressed("skip") or event.is_action_pressed("advance"):
		_skip()


func _skip() -> void:
	if _skipped:
		return
	_skipped = true
	Log.info("TitleSequence: skipped at %.2fs" % _elapsed)
	_advance()


func _advance() -> void:
	Bus.title_sequence_completed.emit()
	Trans.load_scene(SKIP_TARGET)
