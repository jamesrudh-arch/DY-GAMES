# TouchControls.gd — iPhone-first control overlay
# LEVERAGE: CINDER CITY · V10 §12.2 (Touch input ownership) and §12.3 (Control contract)
#
# Left thumb drag = movement joystick (pointer ownership persists until release).
# Right side drag = camera orbit, independent of action controls.
# X punch / Y heavy / A kick / B dodge(in combat) or contextual interaction.
# Input router resolves state first — no ambiguous dual execution per frame.
extends CanvasLayer

@onready var move_base: Control = $MoveBase
@onready var move_knob: Control = $MoveBase/Knob
@onready var cam_area: Control = $CamArea
@onready var btn_x: Control = $ActionCluster/X
@onready var btn_y: Control = $ActionCluster/Y
@onready var btn_a: Control = $ActionCluster/A
@onready var btn_b: Control = $ActionCluster/B

var _move_pointer: int = -1
var _cam_pointer: int = -1
var _move_origin: Vector2 = Vector2.ZERO
var _cam_last: Vector2 = Vector2.ZERO
var _move_vector: Vector2 = Vector2.ZERO
var player: Node = null

const DEAD_ZONE := 0.18
const JOY_RADIUS := 90.0

func _ready() -> void:
	# On desktop, hide touch overlay but keep logic; show on touch devices.
	var touch := DisplayServer.is_touchscreen_available()
	visible = true
	_bind_buttons()

func bind_player(p: Node) -> void: player = p

func _bind_buttons() -> void:
	for btn in [btn_x, btn_y, btn_a, btn_b]:
		btn.gui_input.connect(_on_action_gui_input.bind(btn))

func _on_action_gui_input(event: InputEvent, btn: Control) -> void:
	if event is InputEventScreenTouch:
		if event.pressed:
			_dispatch_button(btn.name)

func _dispatch_button(name: String) -> void:
	if player == null: return
	match name:
		"X": player.buffer_action("punch")
		"Y": player.buffer_action("heavy")
		"A": player.buffer_action("kick")
		"B":
			if GameState.in_combat: player.buffer_action("dodge")
			else: player._try_interact()

func _unhandled_input(event: InputEvent) -> void:
	if event is InputEventScreenTouch:
		_handle_screen_touch(event)
	elif event is InputEventScreenDrag:
		_handle_screen_drag(event)

func _handle_screen_touch(event: InputEventScreenTouch) -> void:
	if event.pressed:
		# Movement joystick owns left half.
		if event.position.x < get_viewport().get_visible_rect().size.x * 0.5 and _move_pointer == -1:
			_move_pointer = event.index
			_move_origin = event.position
			move_base.position = _move_origin - move_base.size / 2.0
			move_base.visible = true
		elif _cam_pointer == -1:
			_cam_pointer = event.index
			_cam_last = event.position
	else:
		if event.index == _move_pointer:
			_move_pointer = -1
			_move_vector = Vector2.ZERO
			move_base.visible = false
			move_knob.position = move_base.size / 2.0 - move_knob.size / 2.0
		elif event.index == _cam_pointer:
			_cam_pointer = -1

func _handle_screen_drag(event: InputEventScreenDrag) -> void:
	if event.index == _move_pointer:
		var d: Vector2 = event.position - _move_origin
		if d.length() > JOY_RADIUS: d = d.normalized() * JOY_RADIUS
		move_knob.position = move_base.size / 2.0 - move_knob.size / 2.0 + d
		_move_vector = d / JOY_RADIUS
		if _move_vector.length() < DEAD_ZONE: _move_vector = Vector2.ZERO
		if player: player.set_move_input(_move_vector)
	elif event.index == _cam_pointer:
		var dx: float = event.position.x - _cam_last.x
		var dy: float = event.position.y - _cam_last.y
		_cam_last = event.position
		if player: player.rotate_camera(dx, dy)
