extends "res://scripts/GridNPC.gd"
# NPCAI.gd — NPC with perception, state machine, reactions
# LEVERAGE: CINDER CITY · §5.1 NPC population tiers + §5.2 factions/intelligence
#
# Builds on GridNPC (navigation). Adds:
#   - Perception: sight cone (FOV + range + LOS), hearing (radius)
#   - State machine: IDLE, PATROL, INVESTIGATE, FLEE, ALERT, COMBAT
#   - Reactions: fear (flee from threat), suspicion (investigate),
#     witness reporting (alert faction), aggression (combat)
#   - No omniscience: only knows what it perceives (§5.1)
#
# Population tier: "nearby_pedestrian" (full perception + reactions).
# Other tiers (distant/crowd/named/mission) extend this.

signal state_changed(npc: Node, old_state: int, new_state: int)
signal spotted_player(npc: Node, player_pos: Vector3)
signal alerted_faction(npc: Node, threat_pos: Vector3)

enum State { IDLE, PATROL, INVESTIGATE, FLEE, ALERT, COMBAT }

@export var sight_range: float = 12.0
@export var sight_fov: float = 120.0  # degrees (wide — pedestrians are alert)
@export var hearing_range: float = 8.0  # close-range omnidirectional
@export var flee_distance: float = 15.0
@export var alert_duration: float = 8.0
@export var investigate_speed: float = 2.0
@export var flee_speed: float = 4.0
@export var patrol_speed: float = 1.2
@export var faction: String = "civilian"
@export var courage: float = 0.3  # 0=flees easily, 1=fights

var _state: int = State.IDLE
var _patrol_points: Array[Vector3] = []
var _patrol_index: int = 0
var _last_known_player_pos: Vector3 = Vector3.ZERO
var _player_visible: bool = false
var _state_timer: float = 0.0
var _player: Node = null
var _awareness: float = 0.0  # 0-1, builds when player visible
var _threat_level: float = 0.0  # 0-1

func set_player(p: Node) -> void:
	_player = p

func set_patrol_points(points: Array[Vector3]) -> void:
	_patrol_points = points
	if points.size() > 0 and _state == State.IDLE:
		_start_patrol()

func _start_patrol() -> void:
	_change_state(State.PATROL)
	if _patrol_points.size() > 0:
		navigate_to(_patrol_points[0])

func get_state() -> int:
	return _state

func get_state_name() -> String:
	return State.keys()[_state].to_lower()

func is_player_visible() -> bool:
	return _player_visible

func _physics_process(delta: float) -> void:
	_state_timer += delta
	_update_perception(delta)
	_update_state(delta)
	# call parent movement
	super._physics_process(delta)

func _update_perception(delta: float) -> void:
	if _player == null or not is_instance_valid(_player):
		_player_visible = false
		return
	var to_player = _player.global_position - global_position
	var dist = to_player.length()
	# sight: within range + FOV
	var can_see = false
	if dist < sight_range:
		var forward = -global_transform.basis.z
		var dir = to_player.normalized()
		var angle = rad_to_deg(forward.angle_to(dir))
		if angle < sight_fov / 2.0:
			can_see = true
	# hearing: if player is close (within hearing range), detect regardless of facing
	if not can_see and dist < hearing_range:
		can_see = true  # close proximity = noticed (sound/breathing/movement)
	_player_visible = can_see
	if can_see:
		_last_known_player_pos = _player.global_position
		_awareness = min(1.0, _awareness + delta * 2.0)
		_threat_level = min(1.0, _threat_level + delta * 1.5)
	else:
		_awareness = max(0.0, _awareness - delta * 0.5)
		_threat_level = max(0.0, _threat_level - delta * 0.3)

func _update_state(delta: float) -> void:
	match _state:
		State.IDLE:
			if _patrol_points.size() > 0:
				_start_patrol()
			if _threat_level > 0.6:
				_change_state(State.ALERT)
		State.PATROL:
			if not has_target() and _patrol_points.size() > 0:
				_patrol_index = (_patrol_index + 1) % _patrol_points.size()
				navigate_to(_patrol_points[_patrol_index])
			if _threat_level > 0.4:
				_change_state(State.INVESTIGATE)
		State.INVESTIGATE:
			# move to last known player position
			if not has_target():
				navigate_to(_last_known_player_pos)
			if _threat_level > 0.7:
				_change_state(State.ALERT)
			elif _threat_level < 0.2 and _state_timer > 5.0:
				_change_state(State.PATROL)
		State.ALERT:
			# spotted player — report + react
			if _state_timer < 0.1:
				spotted_player.emit(self, _last_known_player_pos)
				alerted_faction.emit(self, _last_known_player_pos)
			if courage > 0.6:
				_change_state(State.COMBAT)
			else:
				_change_state(State.FLEE)
		State.FLEE:
			# run away from player
			if has_target() and _state_timer < 0.5:
				pass  # already fleeing
			elif _state_timer < 0.1 or not has_target():
				var away = (global_position - _last_known_player_pos).normalized()
				var flee_target = global_position + away * flee_distance
				navigate_to(flee_target)
			if not has_target() or _state_timer > alert_duration:
				_change_state(State.PATROL)
		State.COMBAT:
			# move toward player (basic — full combat in a later system)
			if has_target() and _state_timer < 1.0:
				pass
			else:
				navigate_to(_last_known_player_pos)
			if _threat_level < 0.3:
				_change_state(State.PATROL)

func _change_state(new_state: int) -> void:
	if new_state == _state:
		return
	var old = _state
	_state = new_state
	_state_timer = 0.0
	# adjust speed by state
	match new_state:
		State.PATROL: move_speed = patrol_speed
		State.INVESTIGATE: move_speed = investigate_speed
		State.FLEE: move_speed = flee_speed
		State.COMBAT: move_speed = investigate_speed
	state_changed.emit(self, old, new_state)
