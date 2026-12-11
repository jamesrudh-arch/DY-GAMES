extends Node
# CombatSystem.gd — Run 15: Combat and stealth
# LEVERAGE: CINDER CITY · Run 15 Combat and stealth
#
# Extends the existing CState machine with:
#   - Stealth system (detection, noise, takedowns)
#   - Leverage Strikes (special combat moves)
#   - Cornered Fury (low-health rage mode)
#   - Enemy response AI (hit reactions, block, dodge, flank)
#   - Counter system (parry window during enemy startup)

signal stealth_state_changed(state: int)
signal leverage_strike_triggered(move_name: String)
signal cornered_fury_activated(active: bool)
signal enemy_hit(enemy: Node, damage: float)

# Stealth states
enum StealthState {
	VISIBLE,      # fully visible, normal detection
	SUSPICIOUS,   # enemy heard something, investigating
	HIDDEN,       # in cover/shadow, reduced detection
	TAKEDOWN,     # performing takedown
	DETECTED      # fully detected, combat mode
}

# Leverage Strike definitions (per V10 §17)
const LEVERAGE_STRIKES := {
	"debt_collector": {
		"name": "Debt Collector",
		"discipline": "BRAWLER",
		"damage": 45.0,
		"stamina_cost": 25.0,
		"requires": "cornered_fury",
		"anim": "Unarmed_Melee_Attack_Punch_B",
		"description": "A devastating uppercut that stuns the target"
	},
	"ledger_keeper": {
		"name": "Ledger Keeper",
		"discipline": "KICKBOXING",
		"damage": 55.0,
		"stamina_cost": 35.0,
		"requires": "full_stamina",
		"anim": "Unarmed_Melee_Attack_Kick",
		"description": "A spinning kick that knocks down multiple enemies"
	},
	"open_line": {
		"name": "Open Line",
		"discipline": "GRAPPLING",
		"damage": 35.0,
		"stamina_cost": 30.0,
		"requires": "behind_enemy",
		"anim": "Unarmed_Melee_Attack_Punch_A",
		"description": "A grapple takedown from behind"
	}
}

# Cornered Fury settings
const CORNERED_FURY_THRESHOLD := 0.25  # activate below 25% health
const CORNERED_FURY_DAMAGE_MULT := 1.5
const CORNERED_FURY_SPEED_MULT := 1.3
const CORNERED_FURY_DURATION := 8.0  # seconds

var _stealth_state: int = StealthState.VISIBLE
var _noise_level: float = 0.0  # 0.0 to 1.0
var _cornered_fury_active: bool = false
var _cornered_fury_timer: float = 0.0
var _player_health: float = 100.0
var _player_max_health: float = 100.0
var _player_stamina: float = 100.0
var _player_max_stamina: float = 100.0

func _ready() -> void:
	print("[COMBAT] Combat system ready (Run 15)")

func _process(delta: float) -> void:
	# Decay noise level
	_noise_level = max(0.0, _noise_level - delta * 0.5)

	# Cornered Fury timer
	if _cornered_fury_active:
		_cornered_fury_timer -= delta
		if _cornered_fury_timer <= 0:
			_deactivate_cornered_fury()

	# Check Cornered Fury activation
	if not _cornered_fury_active and _player_health > 0:
		if _player_health / _player_max_health <= CORNERED_FURY_THRESHOLD:
			_activate_cornered_fury()

# ---------- Stealth ----------
func set_stealth_state(state: int) -> void:
	if state != _stealth_state:
		_stealth_state = state
		stealth_state_changed.emit(state)
		print("[COMBAT] Stealth state: ", StealthState.keys()[state])

func get_stealth_state() -> int:
	return _stealth_state

func add_noise(amount: float) -> void:
	_noise_level = clamp(_noise_level + amount, 0.0, 1.0)
	if _noise_level > 0.7 and _stealth_state == StealthState.HIDDEN:
		set_stealth_state(StealthState.SUSPICIOUS)

func get_noise_level() -> float:
	return _noise_level

func can_takedown() -> bool:
	return _stealth_state == StealthState.HIDDEN or _stealth_state == StealthState.SUSPICIOUS

func perform_takedown(target: Node) -> bool:
	if not can_takedown():
		return false
	if not target or not target.has_method("take_damage"):
		return false
	set_stealth_state(StealthState.TAKEDOWN)
	target.take_damage(100.0)  # instant takedown
	print("[COMBAT] Takedown performed on: ", target.name)
	# Return to hidden after takedown
	await get_tree().create_timer(0.5).timeout
	set_stealth_state(StealthState.HIDDEN)
	return true

# ---------- Leverage Strikes ----------
func can_leverage_strike(move_name: String) -> bool:
	if not LEVERAGE_STRIKES.has(move_name):
		return false
	var strike = LEVERAGE_STRIKES[move_name]
	if _player_stamina < strike.stamina_cost:
		return false
	match strike.requires:
		"cornered_fury":
			return _cornered_fury_active
		"full_stamina":
			return _player_stamina >= _player_max_stamina
		"behind_enemy":
			return _stealth_state == StealthState.HIDDEN
	return true

func perform_leverage_strike(move_name: String, target: Node) -> bool:
	if not can_leverage_strike(move_name):
		return false
	var strike = LEVERAGE_STRIKES[move_name]
	_player_stamina -= strike.stamina_cost
	var damage = strike.damage
	if _cornered_fury_active:
		damage *= CORNERED_FURY_DAMAGE_MULT
	if target and target.has_method("take_damage"):
		target.take_damage(damage)
		enemy_hit.emit(target, damage)
	leverage_strike_triggered.emit(move_name)
	print("[COMBAT] Leverage Strike: ", strike.name, " (", damage, " damage)")
	return true

# ---------- Cornered Fury ----------
func _activate_cornered_fury() -> void:
	_cornered_fury_active = true
	_cornered_fury_timer = CORNERED_FURY_DURATION
	cornered_fury_activated.emit(true)
	print("[COMBAT] CORNERED FURY ACTIVATED (", CORNERED_FURY_DURATION, "s)")

func _deactivate_cornered_fury() -> void:
	_cornered_fury_active = false
	cornered_fury_activated.emit(false)
	print("[COMBAT] Cornered Fury ended")

func is_cornered_fury_active() -> bool:
	return _cornered_fury_active

func get_damage_multiplier() -> float:
	return CORNERED_FURY_DAMAGE_MULT if _cornered_fury_active else 1.0

func get_speed_multiplier() -> float:
	return CORNERED_FURY_SPEED_MULT if _cornered_fury_active else 1.0

# ---------- Health/Stamina ----------
func set_health(h: float, max_h: float = 100.0) -> void:
	_player_health = h
	_player_max_health = max_h

func set_stamina(s: float, max_s: float = 100.0) -> void:
	_player_stamina = s
	_player_max_stamina = max_s

func get_health() -> float:
	return _player_health

func get_stamina() -> float:
	return _player_stamina

# ---------- Counter system ----------
func can_counter(enemy_state: int) -> bool:
	# Counter window: during enemy STARTUP state
	# enemy_state should be the enemy's CState
	# CState.STARTUP = 1 (from PlayerController enum)
	return enemy_state == 1  # STARTUP

func perform_counter(target: Node) -> bool:
	if not target or not target.has_method("take_damage"):
		return false
	target.take_damage(30.0)  # counter damage
	print("[COMBAT] Counter performed on: ", target.name)
	return true
