extends CharacterBody3D
# PlayerController.gd — Core playable architecture: Marcus player controller
# LEVERAGE: CINDER CITY · §9.1 core playable architecture + §7 CState machine + §17 Combat
#
# A real third-person player controller with combat state machine:
#   - WASD/arrows movement relative to camera
#   - Mouse look (desktop) + virtual joystick ready (mobile)
#   - Gravity + floor collision
#   - Interaction raycast (forward-facing, finds Interactable nodes)
#   - Smooth rotation toward movement direction
#   - Sprint (Shift) + walk toggle
#   - Emits signals for HUD/mission systems
#   - CState machine: FREE → STARTUP → ACTIVE → RECOVERY → FREE (per §7)
#   - AnimationPlayer drives CState transitions via marcus_combat.glb clips

signal interacted_with(node: Node, prompt: String)
signal interaction_prompt_changed(prompt: String)
signal moved(position: Vector3)
signal cstate_changed(old_state: int, new_state: int)
signal attack_hit(active: bool)

# §7 CState enum — authoritative per-actor combat state machine
enum CState { FREE, STARTUP, ACTIVE, RECOVERY, BLOCK, HITSTUN, DODGE }

# §7 Discipline enum — five fighting disciplines unlocked across campaign
enum Discipline { BRAWLER, KICKBOXING, GRAPPLING, DRUNKEN, WEAPON }

@export var walk_speed: float = 3.5
@export var sprint_speed: float = 6.0
@export var rotation_speed: float = 12.0
@export var camera_distance: float = 4.5
@export var camera_height: float = 2.2
@export var camera_lerp: float = 8.0
@export var mouse_sensitivity: float = 0.003
@export var interaction_range: float = 2.5
@export var max_health: float = 100.0
@export var max_stamina: float = 100.0
@export var stamina_regen: float = 18.0  # per second
@export var discipline: Discipline = Discipline.BRAWLER

# Combat tuning per §17 table (centiseconds → seconds)
# Format: { state: { "duration_s": float, "anim": string, "stamina": float } }
# Animations come from marcus_combat.glb (R05 — KayKit base with Marcus materials)
# KayKit native animation names are used directly (no rename)
const COMBAT_MOVES = {
        "punch_light":  { "startup": 0.08, "active": 0.04, "recovery": 0.14, "stamina": 6.0,  "discipline": Discipline.BRAWLER,    "anim": "Unarmed_Melee_Attack_Punch_A" },
        "punch_heavy":  { "startup": 0.12, "active": 0.06, "recovery": 0.22, "stamina": 14.0, "discipline": Discipline.BRAWLER,    "anim": "Unarmed_Melee_Attack_Punch_B" },
        "kick":         { "startup": 0.16, "active": 0.08, "recovery": 0.28, "stamina": 18.0, "discipline": Discipline.KICKBOXING, "anim": "Unarmed_Melee_Attack_Kick" },
        "baton_strike": { "startup": 0.10, "active": 0.06, "recovery": 0.20, "stamina": 10.0, "discipline": Discipline.WEAPON,      "anim": "1H_Melee_Attack_Chop" },
        "pipe_swing":   { "startup": 0.14, "active": 0.08, "recovery": 0.24, "stamina": 12.0, "discipline": Discipline.WEAPON,      "anim": "1H_Melee_Attack_Slice_Diagonal" },
        "drunk_swing":  { "startup": 0.20, "active": 0.12, "recovery": 0.18, "stamina": 12.0, "discipline": Discipline.DRUNKEN,    "anim": "2H_Melee_Attack_Spin" },
}

const DODGE_DURATION: float = 0.40
const BLOCK_DURATION: float = 0.50
const HITSTUN_DURATION: float = 0.30

var _camera_yaw: float = 0.0
var _camera_pitch: float = -0.3
var _current_interactable: Node = null
var _sprinting: bool = false
var _spring_arm: SpringArm3D
var _model: Node3D
var _interaction_ray: RayCast3D
var _anim_player: AnimationPlayer = null
var _skeleton: Skeleton3D = null

# CState machine state
var _cstate: int = CState.FREE
var _cstate_timer: float = 0.0
var _current_move: String = ""
var _current_discipline: int = Discipline.BRAWLER
var _health: float = 100.0
var _stamina: float = 100.0
var _cornered_fury: bool = false

const GRAVITY: float = 9.8

func _ready() -> void:
        # Find child nodes
        _spring_arm = $SpringArm3D
        _model = $Model
        _interaction_ray = $InteractionRay
        if _spring_arm:
                _spring_arm.spring_length = camera_distance
                _spring_arm.position = Vector3(0, camera_height, 0)
        if _interaction_ray:
                _interaction_ray.target_position = Vector3.FORWARD * interaction_range
        # capture mouse on desktop
        if not OS.has_feature("mobile"):
                Input.mouse_mode = Input.MOUSE_MODE_CAPTURED
        # Locate AnimationPlayer (from Marcus mesh GLB)
        _find_anim_player()
        # Start in idle
        _play_anim("Idle")

func _find_anim_player() -> void:
        # Walk descendants to find AnimationPlayer + Skeleton3D
        var stack: Array[Node] = [self]
        while stack.size() > 0:
                var node = stack.pop_back()
                if node is AnimationPlayer and _anim_player == null:
                        _anim_player = node
                if node is Skeleton3D and _skeleton == null:
                        _skeleton = node
                for child in node.get_children():
                        stack.append(child)
        if _anim_player:
                # Set animation defaults
                _anim_player.playback_process_mode = AnimationPlayer.ANIMATION_PROCESS_PHYSICS
        else:
                push_warning("PlayerController: no AnimationPlayer found in Marcus mesh")

func _physics_process(delta: float) -> void:
        _apply_gravity(delta)
        _update_cstate(delta)
        _handle_movement(delta)
        _handle_camera(delta)
        _handle_combat_input()
        _update_interaction()
        _regen_stamina(delta)
        move_and_slide()
        emit_signal("moved", global_position)
        _update_cornered_fury()
        _update_locomotion_anim()

# ---------- CState machine ----------
func _update_cstate(delta: float) -> void:
        if _cstate == CState.FREE:
                return
        _cstate_timer -= delta
        if _cstate_timer <= 0.0:
                _advance_cstate()

func _advance_cstate() -> void:
        var old := _cstate
        match _cstate:
                CState.STARTUP:
                        # Transition to ACTIVE — hitbox becomes active
                        _set_cstate(CState.ACTIVE, COMBAT_MOVES[_current_move].active)
                        emit_signal("attack_hit", true)
                CState.ACTIVE:
                        # Transition to RECOVERY — hitbox inactive
                        _set_cstate(CState.RECOVERY, COMBAT_MOVES[_current_move].recovery)
                        emit_signal("attack_hit", false)
                CState.RECOVERY:
                        _set_cstate(CState.FREE, 0.0)
                        _current_move = ""
                CState.BLOCK:
                        _set_cstate(CState.FREE, 0.0)
                CState.HITSTUN:
                        _set_cstate(CState.FREE, 0.0)
                CState.DODGE:
                        _set_cstate(CState.FREE, 0.0)

func _set_cstate(new_state: int, duration: float) -> void:
        var old := _cstate
        _cstate = new_state
        _cstate_timer = duration
        emit_signal("cstate_changed", old, new_state)

func _handle_combat_input() -> void:
        if _cstate != CState.FREE:
                return  # Can't start new action until current completes
        # Light punch (Brawler)
        if Input.is_action_just_pressed("punch_light"):
                _start_attack("punch_light")
        elif Input.is_action_just_pressed("punch_heavy"):
                _start_attack("punch_heavy")
        elif Input.is_action_just_pressed("kick"):
                _start_attack("kick")
        elif Input.is_action_just_pressed("block"):
                _start_block()
        elif Input.is_action_just_pressed("dodge"):
                _start_dodge()

func _start_attack(move_name: String) -> void:
        if not COMBAT_MOVES.has(move_name):
                return
        var move = COMBAT_MOVES[move_name]
        if _stamina < move.stamina:
                return  # Not enough stamina
        _stamina -= move.stamina
        _current_move = move_name
        _current_discipline = move.discipline
        _set_cstate(CState.STARTUP, move.startup)
        _play_anim(move.anim)

func _start_block() -> void:
        if _stamina < 4.0:
                return
        _stamina -= 4.0
        _set_cstate(CState.BLOCK, BLOCK_DURATION)
        _play_anim("Block")

func _start_dodge() -> void:
        if _stamina < 8.0:
                return
        _stamina -= 8.0
        _set_cstate(CState.DODGE, DODGE_DURATION)
        # Dodge direction based on movement input
        var input_dir := Input.get_vector("move_left", "move_right", "move_up", "move_down")
        if abs(input_dir.x) > abs(input_dir.y):
                _play_anim("Dodge_Right" if input_dir.x > 0 else "Dodge_Left")
        elif input_dir.y > 0:
                _play_anim("Dodge_Backward")
        else:
                _play_anim("Dodge_Forward")

func take_hit(damage: float) -> void:
        if _cstate == CState.BLOCK:
                # Block absorbs 80% damage
                _health -= damage * 0.2
                _set_cstate(CState.HITSTUN, HITSTUN_DURATION * 0.5)
                _play_anim("Block_Hit")
        else:
                _health -= damage
                _set_cstate(CState.HITSTUN, HITSTUN_DURATION)
                _play_anim("Hit_A")
        if _health <= 0.0:
                _health = 0.0
                _play_anim("Death_A")

func _regen_stamina(delta: float) -> void:
        if _cstate == CState.FREE or _cstate == CState.BLOCK:
                _stamina = min(_stamina + stamina_regen * delta, max_stamina)

func _update_cornered_fury() -> void:
        var was_fury := _cornered_fury
        _cornered_fury = _health < max_health * 0.25
        if _cornered_fury and not was_fury:
                # Activate visual filter (caller can subscribe)
                pass

func _update_locomotion_anim() -> void:
        if _cstate != CState.FREE:
                return  # Don't override combat anims
        if not _anim_player:
                return
        var current := _anim_player.current_animation
        if _sprinting and velocity.length() > 0.5:
                if current != "Running_A":
                        _play_anim("Running_A")
        elif velocity.length() > 0.5:
                if current != "Walking_A":
                        _play_anim("Walking_A")
        else:
                if current != "Idle":
                        _play_anim("Idle")

func _play_anim(anim_name: String) -> void:
        if not _anim_player:
                return
        if not _anim_player.has_animation(anim_name):
                return
        # Don't restart if already playing
        if _anim_player.current_animation == anim_name:
                return
        _anim_player.play(anim_name, 0.1)

# ---------- Movement ----------
func _apply_gravity(delta: float) -> void:
        if not is_on_floor():
                velocity.y -= GRAVITY * delta

func _handle_movement(delta: float) -> void:
        # In HITSTUN/DODGE/STARTUP/ACTIVE/RECOVERY, movement is locked or reduced
        var speed_mult := 1.0
        match _cstate:
                CState.HITSTUN, CState.STARTUP, CState.ACTIVE:
                        speed_mult = 0.0  # Frozen during hitstun and active attack
                CState.RECOVERY:
                        speed_mult = 0.3  # Slow recovery
                CState.DODGE:
                        speed_mult = 1.5  # Burst speed during dodge
                CState.BLOCK:
                        speed_mult = 0.4  # Slow while blocking
                _:
                        speed_mult = 1.0
        
        var input_dir := Input.get_vector("move_left", "move_right", "move_up", "move_down")
        var direction := Vector3.ZERO
        # camera-relative movement
        var cam_basis := _spring_arm.global_transform.basis if _spring_arm else global_transform.basis
        var forward := -cam_basis.z
        forward.y = 0
        forward = forward.normalized()
        var right := cam_basis.x
        right.y = 0
        right = right.normalized()
        direction = (forward * -input_dir.y + right * input_dir.x)
        
        _sprinting = Input.is_action_pressed("sprint") and input_dir.y < 0 and _cstate == CState.FREE
        var speed := sprint_speed if _sprinting else walk_speed
        speed *= speed_mult
        
        if direction.length() > 0.1:
                direction = direction.normalized() * speed
                # rotate model toward movement
                var target_angle := atan2(direction.x, direction.z)
                if _model:
                        _model.rotation.y = lerp_angle(_model.rotation.y, target_angle, rotation_speed * delta)
        
        velocity.x = direction.x
        velocity.z = direction.z

func _handle_camera(delta: float) -> void:
        if not _spring_arm: return
        _spring_arm.rotation.x = _camera_pitch
        _spring_arm.rotation.y = _camera_yaw
        # spring arm follows player
        _spring_arm.global_position = global_position + Vector3(0, camera_height, 0)

func _update_interaction() -> void:
        if not _interaction_ray: return
        _interaction_ray.global_rotation = _spring_arm.global_rotation if _spring_arm else global_rotation
        _interaction_ray.force_raycast_update()
        var collider := _interaction_ray.get_collider()
        var new_interactable: Node = null
        var prompt := ""
        if collider:
                # walk up to find an Interactable ancestor
                var node = collider
                while node:
                        if node.has_method("get_interaction_prompt"):
                                new_interactable = node
                                prompt = node.get_interaction_prompt()
                                break
                        node = node.get_parent()
        if new_interactable != _current_interactable:
                _current_interactable = new_interactable
                emit_signal("interaction_prompt_changed", prompt if new_interactable else "")

func _input(event: InputEvent) -> void:
        # mouse look (desktop)
        if event is InputEventMouseMotion and Input.mouse_mode == Input.MOUSE_MODE_CAPTURED:
                _camera_yaw -= event.relative.x * mouse_sensitivity
                _camera_pitch = clamp(_camera_pitch - event.relative.y * mouse_sensitivity, -1.2, 0.2)
        # touch look (mobile) — handled by VirtualJoystick node, calls set_camera_delta()
        if event.is_action_pressed("interact") and _current_interactable:
                _current_interactable.interact(self)
                emit_signal("interacted_with", _current_interactable, _current_interactable.get_interaction_prompt())

# Called by mobile virtual-look joystick
func set_camera_delta(dx: float, dy: float) -> void:
        _camera_yaw -= dx * mouse_sensitivity * 60.0
        _camera_pitch = clamp(_camera_pitch - dy * mouse_sensitivity * 60.0, -1.2, 0.2)

func get_current_interactable() -> Node:
        return _current_interactable

# ---------- Public API (for HUD / tests) ----------
func get_cstate() -> int:
        return _cstate

func get_cstate_name() -> String:
        return CState.keys()[_cstate]

func get_health() -> float:
        return _health

func get_stamina() -> float:
        return _stamina

func is_cornered_fury() -> bool:
        return _cornered_fury

func get_current_move() -> String:
        return _current_move

func force_attack(move_name: String) -> bool:
        """Test/API entry point: forces an attack if state is FREE."""
        if _cstate != CState.FREE:
                return false
        if not COMBAT_MOVES.has(move_name):
                return false
        _stamina = max(_stamina, COMBAT_MOVES[move_name].stamina + 1.0)  # ensure stamina available
        _start_attack(move_name)
        return true

func force_take_hit(damage: float) -> void:
        """Test/API entry point: forces a hit reaction."""
        take_hit(damage)
