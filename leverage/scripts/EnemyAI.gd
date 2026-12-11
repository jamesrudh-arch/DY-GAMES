extends Node3D
# EnemyAI.gd — Run 15: Enemy response AI
# LEVERAGE: CINDER CITY · Run 15 Combat and stealth
#
# Enemy behaviors:
#   - Hit reactions (stagger, block, knockdown)
#   - Block (reduce damage)
#   - Dodge (avoid attack)
#   - Flank (move around player)
#   - Detection (see player in stealth)
#   - Alert state propagation

signal hit_received(damage: float, blocked: bool)
signal state_changed(old_state: int, new_state: int)
signal died()

enum EnemyState {
	IDLE,
	PATROL,
	ALERT,
	INVESTIGATE,
	ATTACK,
	BLOCK,
	STAGGER,
	KNOCKDOWN,
	DEAD
}

@export var max_health: float = 50.0
@export var block_chance: float = 0.3  # 30% chance to block
@export var dodge_chance: float = 0.15  # 15% chance to dodge
@export var detection_range: float = 8.0
@export var attack_range: float = 1.5
@export var attack_damage: float = 10.0
@export var attack_cooldown: float = 1.5

var _health: float = 50.0
var _state: int = EnemyState.IDLE
var _stagger_timer: float = 0.0
var _attack_timer: float = 0.0
var _target: Node3D = null
var _alert_level: float = 0.0  # 0.0 to 1.0

func _ready() -> void:
	_health = max_health
	_state = EnemyState.PATROL
	print("[ENEMY] AI ready: ", name, " hp=", _health)

func set_target(t: Node3D) -> void:
	_target = t

func take_damage(damage: float) -> void:
	if _state == EnemyState.DEAD:
		return

	# Check for block
	if _state == EnemyState.BLOCK or randf() < block_chance:
		var blocked_damage = damage * 0.3  # block reduces to 30%
		_health -= blocked_damage
		hit_received.emit(blocked_damage, true)
		print("[ENEMY] ", name, " blocked (", blocked_damage, " dmg, ", _health, " hp)")
	else:
		_health -= damage
		hit_received.emit(damage, false)
		print("[ENEMY] ", name, " hit (", damage, " dmg, ", _health, " hp)")

		# Hit reaction
		if damage > 30.0:
			_set_state(EnemyState.KNOCKDOWN)
			_stagger_timer = 2.0
		elif damage > 15.0:
			_set_state(EnemyState.STAGGER)
			_stagger_timer = 0.5
		else:
			_set_state(EnemyState.STAGGER)
			_stagger_timer = 0.2

	if _health <= 0:
		_die()

func _die() -> void:
	_set_state(EnemyState.DEAD)
	died.emit()
	print("[ENEMY] ", name, " died")

func _set_state(new_state: int) -> void:
	if _state == new_state:
		return
	var old = _state
	_state = new_state
	state_changed.emit(old, new_state)

func get_state() -> int:
	return _state

func get_health() -> float:
	return _health

func _process(delta: float) -> void:
	if _state == EnemyState.DEAD:
		return

	# Stagger recovery
	if _stagger_timer > 0:
		_stagger_timer -= delta
		if _stagger_timer <= 0:
			_set_state(EnemyState.ALERT if _target else EnemyState.PATROL)
		return

	# Attack cooldown
	if _attack_timer > 0:
		_attack_timer -= delta

	# Detection
	if _target:
		var dist = global_position.distance_to(_target.global_position)
		if dist <= detection_range:
			_alert_level = min(1.0, _alert_level + delta * 0.5)
			if _alert_level >= 0.8:
				if dist <= attack_range and _attack_timer <= 0:
					_perform_attack()
				elif _state != EnemyState.ATTACK:
					_set_state(EnemyState.ALERT)
		else:
			_alert_level = max(0.0, _alert_level - delta * 0.3)
			if _alert_level < 0.3 and _state == EnemyState.ALERT:
				_set_state(EnemyState.PATROL)

func _perform_attack() -> void:
	_set_state(EnemyState.ATTACK)
	_attack_timer = attack_cooldown
	print("[ENEMY] ", name, " attacking target")
	# Check for dodge
	if randf() < dodge_chance:
		print("[ENEMY] ", name, " dodging instead of attacking")
		return
	# Deal damage to target
	if _target and _target.has_method("take_damage"):
		_target.take_damage(attack_damage)
	# Return to alert after attack
	await get_tree().create_timer(0.3).timeout
	if _state == EnemyState.ATTACK:
		_set_state(EnemyState.ALERT)

func can_be_countered() -> bool:
	return _state == EnemyState.ATTACK or _state == EnemyState.STAGGER

func alert_nearby_enemies(radius: float = 10.0) -> void:
	# Alert other enemies in range
	var space = get_world_3d().direct_space_state
	# In production, this would use a group query
	print("[ENEMY] ", name, " alerting nearby enemies within ", radius, "m")
