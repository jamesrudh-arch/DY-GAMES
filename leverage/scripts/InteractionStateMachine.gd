extends Node
# InteractionStateMachine.gd — Run 14: Interaction system
# LEVERAGE: CINDER CITY · Run 14 Camera, traversal and interaction
#
# Manages all player interactions:
#   - Prompt detection (raycast-based)
#   - Door open/close
#   - Ladder climb
#   - Cover system
#   - Object interaction
#   - contextual actions

signal prompt_changed(prompt: String, action: String)
signal interaction_started(target: Node, action: String)
signal interaction_completed(target: Node, action: String)
signal interaction_cancelled()

@export var player_path: NodePath = ""
@export var interaction_range: float = 2.5
@export var prompt_check_interval: float = 0.1

var _player: CharacterBody3D = null
var _ray: RayCast3D = null
var _current_target: Node = null
var _current_prompt: String = ""
var _current_action: String = ""
var _interaction_active: bool = false
var _check_timer: float = 0.0

# Interaction types
enum InteractionType {
        NONE,
        DOOR,
        LADDER,
        COVER,
        OBJECT,
        NPC,
        PHONE,
        READABLE
}

func _ready() -> void:
        if player_path != NodePath(""):
                _player = get_node_or_null(player_path)
        if not _player:
                var parent = get_parent()
                if parent:
                        _player = parent.get_node_or_null("Player")
        if _player:
                print("[INTERACT] Player found: ", _player.name)

        # Setup interaction ray
        _ray = RayCast3D.new()
        _ray.enabled = true
        _ray.target_position = Vector3(0, 0, -interaction_range)
        _ray.collision_mask = 1  # world
        if _player:
                _player.add_child(_ray)
                print("[INTERACT] Ray attached to player")

func _process(delta: float) -> void:
        if not _player:
                return

        if _interaction_active:
                # Check for cancel
                if Input.is_action_just_pressed("cancel"):
                        _cancel_interaction()
                return

        # Periodic prompt check
        _check_timer += delta
        if _check_timer >= prompt_check_interval:
                _check_timer = 0.0
                _check_prompt()

        # Handle interaction input
        if Input.is_action_just_pressed("interact") and _current_target:
                _start_interaction()

func _check_prompt() -> void:
        if not _ray:
                return

        _ray.force_raycast_update()
        var new_target = null
        var new_prompt = ""
        var new_action = ""

        if _ray.is_colliding():
                var collider = _ray.get_collider()
                if collider and collider.has_method("get_interaction_prompt"):
                        new_target = collider
                        new_prompt = collider.get_interaction_prompt()
                        new_action = collider.get_interaction_action()
                elif collider and collider.is_in_group("interactable"):
                        new_target = collider
                        new_prompt = _get_default_prompt(collider)
                        new_action = "interact"

        # Update prompt if changed
        if new_target != _current_target:
                _current_target = new_target
                _current_prompt = new_prompt
                _current_action = new_action
                prompt_changed.emit(new_prompt, new_action)
                print("[INTERACT] Prompt: ", new_prompt, " target: ", new_target)

func _get_default_prompt(node: Node) -> String:
        if node.is_in_group("door"):
                return "Open door"
        if node.is_in_group("ladder"):
                return "Climb ladder"
        if node.is_in_group("cover"):
                return "Take cover"
        if node.is_in_group("readable"):
                return "Read"
        if node.is_in_group("phone"):
                return "Answer phone"
        return "Interact"

func _start_interaction() -> void:
        if not _current_target:
                return

        _interaction_active = true
        interaction_started.emit(_current_target, _current_action)
        print("[INTERACT] Started: ", _current_action, " on ", _current_target.name)

        # Route to specific handler
        if _current_target.has_method("interact"):
                _current_target.interact()
        elif _current_target.is_in_group("door"):
                _handle_door(_current_target)
        elif _current_target.is_in_group("ladder"):
                _handle_ladder(_current_target)
        elif _current_target.is_in_group("cover"):
                _handle_cover(_current_target)

        # Complete after a short delay (simulated interaction time)
        await get_tree().create_timer(0.5).timeout
        interaction_completed.emit(_current_target, _current_action)
        _interaction_active = false

func _handle_door(door: Node) -> void:
        if "open" in door:
                var is_open = door.get("open")
                door.set("open", not is_open)
                print("[INTERACT] Door ", "opened" if not is_open else "closed")

func _handle_ladder(ladder: Node) -> void:
        print("[INTERACT] Climbing ladder")
        # TODO: trigger ladder climb animation on player

func _handle_cover(cover: Node) -> void:
        print("[INTERACT] Taking cover")
        # TODO: trigger cover stance on player

func _cancel_interaction() -> void:
        _interaction_active = false
        interaction_cancelled.emit()
        print("[INTERACT] Cancelled")

func get_current_prompt() -> String:
        return _current_prompt

func get_current_target() -> Node:
        return _current_target

func is_interacting() -> bool:
        return _interaction_active
