# Player.gd — third-person controller for Marcus
# LEVERAGE: CINDER CITY · V10 §05 (movement, camera, interaction) and §20 (combat)
#
# Responsive third-person movement: acceleration, deceleration, walk/jog/sprint,
# pivot, stop, slope handling. Independent camera rig (touch right-side drag /
# mouse). Combat is an authoritative state machine (§20.1) with five disciplines.
extends CharacterBody3D

# --- tuning (mobile-first, §12) ---
const WALK_SPEED := 2.2
const JOG_SPEED := 4.5
const SPRINT_SPEED := 6.5
const ACCEL := 12.0
const DECEL := 14.0
const ROT_SPEED := 12.0
const GRAVITY := 22.0
const JUMP_VEL := 7.0
const CAM_PITCH_LIMIT := 1.2

# --- combat (§20) ---
enum Discipline { BRAWLER, KICKBOXING, GRAPPLING, DRUNKEN, WEAPON }
enum CState { FREE, STARTUP, ACTIVE, RECOVERY, BLOCK, HITSTUN, DODGE }
var discipline: int = Discipline.BRAWLER
var cstate: int = CState.FREE
var _cstate_timer: float = 0.0
var _buffered_action: String = ""
var _buffer_timer: float = 0.0
const BUFFER_WINDOW := 0.18

var health: float = 100.0
var max_health: float = 100.0
var stamina: float = 100.0
var max_stamina: float = 100.0

# --- stealth (§18) ---
var crouching: bool = false
var stealth_modifier: float = 1.0   # <1.0 when crouching = harder for NPCs to see

@onready var cam_pivot: Node3D = $CameraPivot
@onready var cam: Camera3D = $CameraPivot/Camera3D
@onready var rig: Node3D = $MarcusRig
@onready var anim: AnimationPlayer = _find_anim_player()
@onready var interact_ray: RayCast3D = $InteractRay

var _current_anim: String = ""
var _last_action: String = ""   # last combat action triggered (drives anim clip selection)

func _find_anim_player() -> AnimationPlayer:
        # The imported Marcus GLB nests an AnimationPlayer under the Armature root.
        for c in rig.get_children():
                if c is AnimationPlayer: return c
                for cc in c.get_children():
                        if cc is AnimationPlayer: return cc
        return null

var _cam_yaw: float = 0.0
var _cam_pitch: float = -0.35
var _move_input: Vector2 = Vector2.ZERO
var _cam_dragging: bool = false

func _ready() -> void:
        # load persisted health if present
        var st: Dictionary = SaveService.get_state().get("player", {})
        if st.has("health"): health = float(st["health"])
        if st.has("max_health"): max_health = float(st["max_health"])
        add_to_group("player")
        # touch input regions are handled by TouchControls (instantiated by the scene)

func _physics_process(delta: float) -> void:
        _apply_gravity(delta)
        _handle_movement(delta)
        _handle_combat_state(delta)
        move_and_slide()
        # update model facing toward velocity
        if velocity.length() > 0.6:
                var target_yaw := atan2(-velocity.x, -velocity.z)
                rotation.y = lerp_angle(rotation.y, target_yaw, ROT_SPEED * delta)
        _update_animation()

func _update_animation() -> void:
        if anim == null: return
        # horizontal speed determines idle vs walk
        var hspeed := Vector2(velocity.x, velocity.z).length()
        var want := "walk" if hspeed > 0.8 else "idle"
        # combat states override locomotion with the appropriate clip
        # The clip plays through startup→active→recovery; we only switch when CState changes.
        match cstate:
                CState.STARTUP, CState.ACTIVE, CState.RECOVERY:
                        # play the clip matching the current buffered action
                        if _last_action != "" and anim.has_animation(_last_action):
                                want = _last_action
                        else:
                                want = "idle"
                CState.HITSTUN: want = "hitstun"
                CState.DODGE:   want = "dodge"
                CState.BLOCK:   want = "block"
        if _current_anim == want: return
        _current_anim = want
        if anim.has_animation(want):
                # restart the clip from frame 0 on transition (combat clips must replay)
                anim.stop()
                anim.play(want)

func _apply_gravity(delta: float) -> void:
        if not is_on_floor():
                velocity.y -= GRAVITY * delta

func _handle_movement(delta: float) -> void:
        if cstate == CState.HITSTUN or cstate == CState.ACTIVE:
                # movement constrained during active combat frames
                velocity.x = move_toward(velocity.x, 0.0, DECEL * delta)
                velocity.z = move_toward(velocity.z, 0.0, DECEL * delta)
                return
        var input := _move_input
        var speed := JOG_SPEED
        if crouching:
                speed = WALK_SPEED   # crouch = slow + quiet (stealth)
        elif Input.is_action_pressed("sprint") and stamina > 0.0 and input.length() > 0.1:
                speed = SPRINT_SPEED; stamina = maxf(0.0, stamina - 18.0 * delta)
        elif input.length() < 0.1:
                stamina = minf(max_stamina, stamina + 22.0 * delta)
        if input.length() < 0.1:
                speed = 0.0
        # camera-relative movement
        var fwd := -cam_pivot.global_transform.basis.z
        fwd.y = 0; fwd = fwd.normalized()
        var right := cam_pivot.global_transform.basis.x
        right.y = 0; right = right.normalized()
        var wish := (fwd * -input.y + right * input.x)
        if wish.length() > 0.01: wish = wish.normalized() * speed
        velocity.x = move_toward(velocity.x, wish.x, ACCEL * delta)
        velocity.z = move_toward(velocity.z, wish.z, ACCEL * delta)

func set_move_input(v: Vector2) -> void: _move_input = v

func rotate_camera(dx: float, dy: float) -> void:
        _cam_yaw -= dx * 0.005
        _cam_pitch = clamp(_cam_pitch - dy * 0.004, -CAM_PITCH_LIMIT, 0.2)
        cam_pivot.rotation.y = _cam_yaw
        cam_pivot.rotation.x = _cam_pitch

# --- Combat (§20) ---
func _handle_combat_state(delta: float) -> void:
        if _buffer_timer > 0.0: _buffer_timer -= delta
        if _cstate_timer > 0.0:
                _cstate_timer -= delta
                if _cstate_timer <= 0.0:
                        _advance_state()
        # consume buffered action when free
        if cstate == CState.FREE and _buffer_timer > 0.0 and _buffered_action != "":
                _begin_action(_buffered_action)
                _buffered_action = ""

func _advance_state() -> void:
        match cstate:
                CState.STARTUP:
                        cstate = CState.ACTIVE; _cstate_timer = _active_frames()
                        # R18: melee hit detection fires on entering ACTIVE — damage NPCs in front
                        _perform_melee_hit()
                CState.ACTIVE:   cstate = CState.RECOVERY; _cstate_timer = _recovery_frames()
                CState.RECOVERY: cstate = CState.FREE;     _last_action = ""
                CState.HITSTUN:  cstate = CState.FREE;     _last_action = ""
                CState.DODGE:    cstate = CState.FREE;     _last_action = ""
                CState.BLOCK:    cstate = CState.FREE;     _last_action = ""

func _perform_melee_hit() -> void:
        # Damage any NPC within melee range in front of the player.
        # Uses a forward sphere overlap so it works without a precise hitbox.
        if not is_inside_tree(): return
        var hit_range := 2.2
        var hit_radius := 1.4
        var fwd := -global_transform.basis.z
        fwd.y = 0; fwd = fwd.normalized()
        var hit_pos := global_position + fwd * hit_range
        var space := get_world_3d().direct_space_state
        var shape := SphereShape3D.new()
        shape.radius = hit_radius
        var query := PhysicsShapeQueryParameters3D.new()
        query.shape = shape
        query.transform.origin = hit_pos
        query.collide_with_areas = true
        query.collide_with_bodies = true
        var hits := space.intersect_shape(query)
        var damage := _melee_damage_for(_last_action)
        for hit in hits:
                var collider = hit.collider
                if collider and collider.has_method("take_damage") and collider != self:
                        collider.take_damage(damage)
        # player attacks raise Heat (3 = ASSAULT incident kind, witnessed=0 if no NPC sees)
        HeatService.report_incident(3, _current_district(), 0)
        HeatService.add_heat(_current_district(), 2)

func _melee_damage_for(clip: String) -> float:
        match clip:
                "punch_light":  return 8.0
                "punch_heavy":  return 16.0
                "kick":         return 12.0
                _:              return 6.0

func _current_district() -> String:
        # Default to Ashfield; district controllers can override via set_district()
        return _district_override

var _district_override: String = "ASHFIELD"
func set_district(d: String) -> void: _district_override = d

func _active_frames() -> float:
        match discipline:
                Discipline.BRAWLER:    return 0.10
                Discipline.KICKBOXING: return 0.12
                Discipline.GRAPPLING:  return 0.18
                Discipline.DRUNKEN:    return 0.14
                Discipline.WEAPON:     return 0.08
        return 0.10
func _recovery_frames() -> float:
        match discipline:
                Discipline.BRAWLER:    return 0.18
                Discipline.KICKBOXING: return 0.20
                Discipline.GRAPPLING:  return 0.34
                Discipline.DRUNKEN:    return 0.16
                Discipline.WEAPON:     return 0.22
        return 0.18

func _begin_action(action: String) -> void:
        if cstate != CState.FREE: return
        # map action → animation clip name (Marcus rig convention)
        var clip_name: String = ""
        match action:
                "punch":  clip_name = "punch_light"
                "heavy":  clip_name = "punch_heavy"
                "kick":   clip_name = "kick"
                "dodge":  clip_name = "dodge"
                "block":  clip_name = "block"
        _last_action = clip_name
        match action:
                "punch":
                        cstate = CState.STARTUP; _cstate_timer = 0.06
                "heavy":
                        cstate = CState.STARTUP; _cstate_timer = 0.12
                "kick":
                        cstate = CState.STARTUP; _cstate_timer = 0.08
                "dodge":
                        cstate = CState.DODGE; _cstate_timer = 0.30
                        _dodge_dash()
                "block":
                        cstate = CState.BLOCK; _cstate_timer = 0.4

func _dodge_dash() -> void:
        var fwd := -cam_pivot.global_transform.basis.z
        fwd.y = 0; fwd = fwd.normalized()
        velocity += fwd * 6.0

func is_in_combat() -> bool:
        # Public read accessor for NPC AI: true when the player is in any
        # combat state (startup/active/recovery/hitstun/dodge/block).
        return cstate != CState.FREE

func buffer_action(action: String) -> void:
        # §20 input buffer: store within BUFFER_WINDOW
        _buffered_action = action
        _buffer_timer = BUFFER_WINDOW
        # immediate attempt if free
        if cstate == CState.FREE:
                _begin_action(action)
                _buffered_action = ""

func take_damage(amount: float) -> void:
        if cstate == CState.BLOCK: amount *= 0.3
        health = maxf(0.0, health - amount)
        Events.player_health_changed.emit(health, max_health)
        if health <= 0.0:
                _respawn()
        cstate = CState.HITSTUN; _cstate_timer = 0.25

func _respawn() -> void:
        health = max_health
        var st := SaveService.get_state()
        var pos = st.get("player", {}).get("position", Vector3.ZERO)
        global_position = pos

func _input(event: InputEvent) -> void:
        if event is InputEventMouseMotion and _cam_dragging:
                rotate_camera(event.relative.x, event.relative.y)
        if event.is_action_pressed("punch"): buffer_action("punch")
        if event.is_action_pressed("heavy"): buffer_action("heavy")
        if event.is_action_pressed("kick"): buffer_action("kick")
        if event.is_action_pressed("action_b"):
                if GameState.in_combat: buffer_action("dodge")
                else: _try_interact()
        if event.is_action_pressed("interact"): _try_interact()
        if event.is_action_pressed("sprint"): pass
        if event.is_action_pressed("crouch"):
                crouching = not crouching
                stealth_modifier = 0.5 if crouching else 1.0
                Events.notification_shown.emit("STEALTH %s" % ("ON — crouched, harder to detect" if crouching else "OFF"))

func _try_interact() -> void:
        if not is_inside_tree(): return
        # R18: if near a vehicle, enter it instead of interacting with a prop
        if _try_enter_vehicle(): return
        interact_ray.force_raycast_update()
        if interact_ray.is_colliding():
                var c = interact_ray.get_collider()
                if c and c.has_method("interact"):
                        c.interact(self)

func _try_enter_vehicle() -> bool:
        # Find any vehicle within 3m and enter it.
        for v in get_tree().get_nodes_in_group("vehicle"):
                if v is CharacterBody3D and not v.is_occupied():
                        if global_position.distance_to(v.global_position) < 3.0:
                                v.enter(self)
                                return true
        return false
