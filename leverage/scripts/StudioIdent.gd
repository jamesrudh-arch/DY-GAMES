extends Node3D
# StudioIdent.gd — D'YOUNGS GAMES studio ident runtime sequence.
# Per V1.1 Section 19.3 + 21.2: 3-5s authored studio-ident animation,
# assemble/reveal emblem with mechanical precision, ember core, resolve
# to complete lockup, hold, transition to game title. Skippable.

const DYGAMES_GLB := "res://assets/models/dygames_identity.glb"
const DURATION := 5.0  # seconds (matches Blender animation 150 frames @ 30fps)
const SKIP_TARGET := "res://scenes/TitleSequence.tscn"

var _player: AnimationPlayer
var _elapsed := 0.0
var _skipped := false
var _root: Node3D
var _camera: Camera3D


func _ready() -> void:
	Log.info("StudioIdent: starting D'YOUNGS GAMES ident (5s)")
	_setup_camera()
	_load_emblem()
	# Listen for skip input
	set_process_input(true)
	set_process(true)


func _setup_camera() -> void:
	_camera = Camera3D.new()
	_camera.fov = 50
	add_child(_camera)
	_camera.global_position = Vector3(0, -0.2, 3.2)
	_camera.look_at(Vector3(0, -0.2, 0))
	_camera.make_current()


func _load_emblem() -> void:
	var packed := load(DYGAMES_GLB) as PackedScene
	if packed == null:
		Log.error("StudioIdent: failed to load %s" % DYGAMES_GLB)
		_advance()
		return
	_root = packed.instantiate() as Node3D
	if _root == null:
		Log.error("StudioIdent: instantiated node is not Node3D")
		_advance()
		return
	add_child(_root)
	# Find the AnimationPlayer and play all component actions
	_player = _find_animation_player(_root)
	if _player:
		# Play the first available animation (Blender exports as separate actions;
		# Godot merges them into one library). We play the longest one as the master.
		var anim_list := _player.get_animation_list()
		Log.info("StudioIdent: %d animations available" % anim_list.size())
		# Play each action on its track simultaneously by assigning them
		# to the AnimationPlayer. Godot 4 stores them in a library; we play
		# the master timeline by playing the first and letting the others advance.
		if anim_list.size() > 0:
			_player.play(anim_list[0])
			# Also play the rest (they share the timeline)
			for i in range(1, anim_list.size()):
				_player.play(anim_list[i], 0.0, 1.0, false)  # queue blend
	else:
		Log.warn("StudioIdent: no AnimationPlayer found; static display")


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
	Log.info("StudioIdent: skipped at %.2fs" % _elapsed)
	_advance()


func _advance() -> void:
	Bus.studio_ident_completed.emit()
	Trans.load_scene(SKIP_TARGET)
