# NPC.gd — runtime NPC AI base (civilian / enemy / police)
# LEVERAGE: CINDER CITY · V10.4 R17 · §14 (NPC perception), §15 (police), §20 (combat)
#
# Three behaviour profiles share this base:
#   CIVILIAN — wanders between waypoints; flees from combat/Heat
#   ENEMY    — patrols; aggros on player within sight; attacks in melee range
#   POLICE   — spawns when district Heat crosses threshold; pursues + arrests
#
# Each NPC instances a KayKit GLB (76 anims: Idle, Running_A, Hit_A, Death_A,
# Block, Dodge_Backward, Unarmed_Melee_Attack_Punch_A, etc.). The AnimationPlayer
# is auto-located the same way Player.gd finds Marcus's.
extends CharacterBody3D

enum Profile { CIVILIAN, ENEMY, POLICE }
enum State   { IDLE, WANDER, PATROL, FLEE, AGGRO, ATTACK, STUNNED, DEAD }

@export var profile: int = Profile.CIVILIAN
@export var max_health: float = 50.0
@export var move_speed: float = 1.6
@export var flee_speed: float = 4.5
@export var chase_speed: float = 3.2
@export var sight_range: float = 12.0
@export var sight_fov_deg: float = 110.0
@export var attack_range: float = 1.8
@export var attack_damage: float = 8.0
@export var attack_cooldown: float = 1.2
@export var waypoints: PackedVector3Array = PackedVector3Array()
@export var npc_mesh_path: String = "res://assets/glb/npc/Rogue.glb"

var health: float = max_health
var state: int = State.IDLE
var _target: Node3D = null          # current chase/attack target (usually the player)
var _wp_index: int = 0
var _stun_timer: float = 0.0
var _attack_cd: float = 0.0
var _flee_timer: float = 0.0
var _respawn_safe: Vector3 = Vector3.ZERO
var _rig: Node3D = null
var _anim: AnimationPlayer = null
var _current_anim: String = ""

const GRAVITY := 22.0

func _ready() -> void:
	health = max_health
	_respawn_safe = global_position
	# load the KayKit mesh
	var glb := load(npc_mesh_path)
	if glb:
		_rig = glb.instantiate() as Node3D
		add_child(_rig)
		_anim = _find_anim_player(_rig)
	_play("Idle")

func _find_anim_player(root: Node) -> AnimationPlayer:
	for c in root.get_children():
		if c is AnimationPlayer: return c
		for cc in c.get_children():
			if cc is AnimationPlayer: return cc
	return null

func _physics_process(delta: float) -> void:
	if state == State.DEAD: return
	if not is_inside_tree(): return
	_apply_gravity(delta)
	_attack_cd = maxf(0.0, _attack_cd - delta)
	if state == State.STUNNED:
		_stun_timer -= delta
		if _stun_timer <= 0.0:
			state = State.AGGRO if profile == Profile.ENEMY else State.FLEE
		return
	_update_behaviour(delta)
	move_and_slide()
	_face_velocity(delta)
	_update_animation()

# ---------- behaviour per profile ----------
func _update_behaviour(delta: float) -> void:
	var player := _find_player()
	match profile:
		Profile.CIVILIAN: _behaviour_civilian(player, delta)
		Profile.ENEMY:    _behaviour_enemy(player, delta)
		Profile.POLICE:   _behaviour_police(player, delta)

func _behaviour_civilian(player: Node3D, delta: float) -> void:
	# flee if combat nearby or being targeted
	if _in_combat_proximity(player):
		state = State.FLEE
		_flee_timer = 4.0
	if state == State.FLEE:
		_flee_timer -= delta
		if _flee_timer <= 0.0:
			state = State.IDLE
		else:
			_run_from(player, flee_speed, delta)
		return
	# otherwise wander between waypoints
	_wander(delta)

func _behaviour_enemy(player: Node3D, delta: float) -> void:
	if player == null: return
	var dist := global_position.distance_to(player.global_position)
	if dist <= attack_range and _attack_cd <= 0.0:
		state = State.ATTACK
		_perform_attack(player)
		return
	if _can_see(player):
		state = State.AGGRO
		_target = player
		_chase(player, chase_speed, delta)
	else:
		state = State.PATROL
		_patrol(delta)

func _behaviour_police(player: Node3D, delta: float) -> void:
	if player == null: return
	var dist := global_position.distance_to(player.global_position)
	if dist <= attack_range and _attack_cd <= 0.0:
		state = State.ATTACK
		_perform_attack(player)
		return
	# Police always aggro once spawned (they only spawn on Heat threshold)
	state = State.AGGRO
	_target = player
	_chase(player, chase_speed * 1.1, delta)

# ---------- helpers ----------
func _find_player() -> Node3D:
	if not is_inside_tree(): return null
	var p := get_tree().get_first_node_in_group("player")
	return p as Node3D if p else null

func _in_combat_proximity(player: Node3D) -> bool:
	if player == null: return false
	# flee if player is currently in a combat state (startup/active/recovery/
	# hitstun/dodge/block) or has attacked recently. Player exposes is_in_combat().
	if player.has_method("is_in_combat") and player.is_in_combat(): return true
	# also flee if very close and player is moving fast
	return global_position.distance_to(player.global_position) < 3.0

func _can_see(target: Node3D) -> bool:
	if target == null: return false
	var to := target.global_position - global_position
	var dist := to.length()
	# stealth: if the target exposes a stealth_modifier, reduce effective sight range
	var effective_sight := sight_range
	if "stealth_modifier" in target:
		effective_sight *= float(target.get("stealth_modifier"))
	if dist > effective_sight: return false
	# FOV check: NPC faces -Z (forward). Compare angle to forward vector.
	var forward := -global_transform.basis.z
	var angle := rad_to_deg(forward.angle_to(to.normalized()))
	return angle <= sight_fov_deg / 2.0

func _wander(delta: float) -> void:
	if waypoints.is_empty():
		state = State.IDLE
		return
	state = State.WANDER
	var wp := waypoints[_wp_index]
	_move_toward(wp, move_speed, delta)
	if global_position.distance_to(wp) < 1.0:
		_wp_index = (_wp_index + 1) % waypoints.size()

func _patrol(delta: float) -> void:
	_wander(delta)   # same mechanic, different semantic label
	if state == State.WANDER: state = State.PATROL

func _chase(target: Node3D, speed: float, delta: float) -> void:
	_move_toward(target.global_position, speed, delta)

func _run_from(threat: Node3D, speed: float, delta: float) -> void:
	if threat == null: return
	var away := (global_position - threat.global_position).normalized()
	away.y = 0
	velocity.x = away.x * speed
	velocity.z = away.z * speed

func _move_toward(point: Vector3, speed: float, delta: float) -> void:
	var to := point - global_position
	to.y = 0
	var dist := to.length()
	if dist < 0.1:
		velocity.x = 0; velocity.z = 0
		return
	var dir := to / dist
	velocity.x = dir.x * speed
	velocity.z = dir.z * speed

func _perform_attack(target: Node3D) -> void:
	_attack_cd = attack_cooldown
	_play("Unarmed_Melee_Attack_Punch_A")
	if target.has_method("take_damage"):
		target.take_damage(attack_damage)
	# enemy attacks raise Heat slightly (1 = MINOR incident kind)
	HeatService.report_incident(1, get_district(), 0)
	HeatService.add_heat(get_district(), 1)

func get_district() -> String:
	# default to Ashfield; overridden by spawn context
	return "ASHFIELD"

func _apply_gravity(delta: float) -> void:
	if not is_on_floor():
		velocity.y -= GRAVITY * delta

func _face_velocity(delta: float) -> void:
	if not is_inside_tree(): return
	var h := Vector2(velocity.x, velocity.z)
	if h.length() > 0.1:
		var target_yaw := atan2(-velocity.x, -velocity.z)
		rotation.y = lerp_angle(rotation.y, target_yaw, 10.0 * delta)

# ---------- damage + death ----------
func take_damage(amount: float) -> void:
	if state == State.DEAD: return
	health = maxf(0.0, health - amount)
	if health <= 0.0:
		_die()
	else:
		state = State.STUNNED
		_stun_timer = 0.4
		_play("Hit_A")

func _die() -> void:
	state = State.DEAD
	_play("Death_A")
	# disable collision so the body stays but doesn't block
	$CollisionShape3D.set_deferred("disabled", true)
	if profile == Profile.ENEMY:
		Events.boss_defeated.emit("npc_" + str(get_instance_id()))

# ---------- animation ----------
func _play(anim_name: String) -> void:
	if _anim == null: return
	if not _anim.has_animation(anim_name): return
	if _current_anim == anim_name and state not in [State.ATTACK, State.STUNNED]: return
	_current_anim = anim_name
	_anim.play(anim_name)

func _update_animation() -> void:
	if _anim == null: return
	match state:
		State.DEAD:    _play("Death_A")
		State.STUNNED: _play("Hit_A")
		State.ATTACK:  _play("Unarmed_Melee_Attack_Punch_A")
		State.FLEE, State.AGGRO:
			_play("Running_A")
		State.WANDER, State.PATROL:
			var h := Vector2(velocity.x, velocity.z).length()
			_play("Running_A" if h > 0.5 else "Idle")
		State.IDLE:
			_play("Idle")
