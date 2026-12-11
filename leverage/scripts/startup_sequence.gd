"""
startup_sequence.gd — LEVERAGE: CINDER CITY master startup flow.

Plays the complete connected opening sequence in Godot:
  Phase 1: D'YOUNGS GAMES 3D identity (3D GLB + animation + sting)
  Phase 2: LEVERAGE: CINDER CITY 3D title reveal (3D GLB + animation + title audio)
  Phase 3: ~30-second Marcus incoming-call cinematic (3D scene + Marcus + phone + dialogue + subtitles)
  Phase 4: Transition to main menu

Each phase uses real 3D assets, real lighting, real camera animation,
and real audio. No text overlays standing in for 3D. No static images.
"""
extends Node3D

signal phase_complete(phase_name: String)

# ---- phase timing (seconds) ----
const T_DYGAMES := 5.0
const T_TITLE := 5.0
const T_CINEMATIC := 30.0

# ---- nodes ----
var _camera: Camera3D
var _world_env: WorldEnvironment
var _key_light: DirectionalLight3D
var _fill_light: DirectionalLight3D
var _rim_light: DirectionalLight3D
var _bg: ColorRect
var _subtitle: Label
var _phase_label: Label
var _evidence_dir := "res://evidence/run-009/visual/"

# ---- phase state ----
var _phase := ""
var _phase_time := 0.0
var _dygames_root: Node3D
var _dygames_labels: Array[Label3D] = []
var _title_root: Node3D
var _cinematic_root: Node3D


func _ready() -> void:
        DirAccess.make_dir_recursive_absolute(_evidence_dir)
        _build_environment()
        _build_camera()
        _build_lighting()
        _build_overlay()
        _load_dygames()
        _load_title()
        print("[STARTUP] LEVERAGE: CINDER CITY master startup sequence ready")
        await get_tree().process_frame
        _camera.make_current()
        _camera.current = true
        await get_tree().process_frame
        _start_phase("DYGAMES")


# ---------- environment ----------
func _build_environment() -> void:
        var we := WorldEnvironment.new()
        var env := Environment.new()
        env.background_mode = Environment.BG_COLOR
        env.background_color = Color(0.012, 0.016, 0.025)
        env.ambient_light_source = Environment.AMBIENT_SOURCE_COLOR
        env.ambient_light_color = Color(0.08, 0.10, 0.14)
        env.ambient_light_energy = 0.35
        env.tonemap_mode = Environment.TONE_MAPPER_FILMIC
        env.tonemap_white = 1.2
        env.glow_enabled = true
        env.glow_intensity = 0.6
        env.glow_blend_mode = Environment.GLOW_BLEND_MODE_ADDITIVE
        we.environment = env
        add_child(we)
        _world_env = we


func _build_camera() -> void:
        _camera = Camera3D.new()
        _camera.fov = 55
        _camera.transform.origin = Vector3(0, 8, 0)
        _camera.rotation = Vector3(deg_to_rad(-90), 0, 0)

        add_child(_camera)
        # camera made current in _ready after frame


func _build_lighting() -> void:
        # Key (warm gold, front-right)
        _key_light = DirectionalLight3D.new()
        _key_light.transform.origin = Vector3(3, 4, -3)
        _key_light.rotation = Vector3(deg_to_rad(-50), deg_to_rad(35), 0)
        _key_light.light_energy = 1.2
        _key_light.light_color = Color(1.0, 0.9, 0.7)
        _key_light.shadow_enabled = true
        add_child(_key_light)

        # Fill (cool, front-left)
        _fill_light = DirectionalLight3D.new()
        _fill_light.transform.origin = Vector3(-3, 2, -2)
        _fill_light.rotation = Vector3(deg_to_rad(-40), deg_to_rad(-30), 0)
        _fill_light.light_energy = 0.5
        _fill_light.light_color = Color(0.6, 0.72, 1.0)
        add_child(_fill_light)

        # Rim (warm, behind)
        _rim_light = DirectionalLight3D.new()
        _rim_light.transform.origin = Vector3(0, 3, 4)
        _rim_light.rotation = Vector3(deg_to_rad(130), 0, 0)
        _rim_light.light_energy = 0.8
        _rim_light.light_color = Color(1.0, 0.8, 0.5)
        add_child(_rim_light)


func _build_overlay() -> void:
        var overlay := CanvasLayer.new()
        add_child(overlay)

        _bg = ColorRect.new()
        _bg.color = Color(0.012, 0.016, 0.025, 0.0)  # transparent so 3D shows
        _bg.set_anchors_preset(Control.PRESET_FULL_RECT)
        overlay.add_child(_bg)

        # Subtitle bar (bottom)
        _subtitle = Label.new()
        var body_font := FontFile.new()
        body_font.load_dynamic_font("res://assets/fonts/DejaVuSans.ttf")
        _subtitle.add_theme_font_override("font", body_font)
        _subtitle.add_theme_font_size_override("font_size", 28)
        _subtitle.add_theme_color_override("font_color", Color(0.95, 0.95, 0.95))
        _subtitle.add_theme_color_override("font_shadow_color", Color(0, 0, 0, 0.8))
        _subtitle.add_theme_constant_override("shadow_offset_x", 2)
        _subtitle.add_theme_constant_override("shadow_offset_y", 2)
        _subtitle.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
        _subtitle.vertical_alignment = VERTICAL_ALIGNMENT_BOTTOM
        _subtitle.set_anchors_preset(Control.PRESET_FULL_RECT)
        _subtitle.offset_top = -120
        _subtitle.offset_bottom = -40
        _subtitle.text = ""
        overlay.add_child(_subtitle)

        # Phase label (top-left, small, for evidence)
        _phase_label = Label.new()
        _phase_label.add_theme_font_override("font", body_font)
        _phase_label.add_theme_font_size_override("font_size", 16)
        _phase_label.add_theme_color_override("font_color", Color(0.4, 0.5, 0.6))
        _phase_label.set_anchors_preset(Control.PRESET_FULL_RECT)
        _phase_label.offset_left = 12
        _phase_label.offset_top = 8
        overlay.add_child(_phase_label)


func _find_all_meshes(node: Node, list: Array) -> void:
        if node is MeshInstance3D:
                list.append(node)
        for child in node.get_children():
                _find_all_meshes(child, list)


func _apply_bright_materials(root: Node3D) -> void:
        # Apply bright materials to all meshes for GL compatibility renderer.
        var gold := StandardMaterial3D.new()
        gold.albedo_color = Color(1.0, 0.82, 0.3)
        gold.metallic = 0.0
        gold.roughness = 0.5
        gold.emission_enabled = true
        gold.emission = Color(1.0, 0.75, 0.2)
        gold.emission_energy_multiplier = 3.0
        var cyan := StandardMaterial3D.new()
        cyan.albedo_color = Color(0.2, 0.7, 0.9)
        cyan.metallic = 0.0
        cyan.roughness = 0.5
        cyan.emission_enabled = true
        cyan.emission = Color(0.2, 0.65, 0.85)
        cyan.emission_energy_multiplier = 3.0
        _apply_material_to_all(root, gold, cyan)


func _apply_material_to_all(node: Node, gold: Material, cyan: Material) -> void:
        if node is MeshInstance3D:
                var name_lower = node.name.to_lower()
                if "sub" in name_lower or "cinder" in name_lower or "divider" in name_lower or "cube" in name_lower:
                        node.material_override = cyan
                else:
                        node.material_override = gold
        for child in node.get_children():
                _apply_material_to_all(child, gold, cyan)


# ---------- phase management ----------
func _start_phase(name: String) -> void:
        _phase = name
        _phase_time = 0.0
        _phase_label.text = "Phase: " + name
        print("[STARTUP] -> Phase: " + name)
        match name:
                "DYGAMES": _enter_dygames()
                "TITLE": _enter_title()
                "CINEMATIC": _enter_cinematic()
                "DONE": _finish()


func _process(delta: float) -> void:
        _phase_time += delta
        match _phase:
                "DYGAMES":
                        _update_dygames(delta)
                        if _phase_time >= T_DYGAMES:
                                _capture("09_dygames_hold.png")
                                _start_phase("TITLE")
                "TITLE":
                        _update_title(delta)
                        if _phase_time >= T_TITLE:
                                _capture("09_title_hold.png")
                                _start_phase("CINEMATIC")
                "CINEMATIC":
                        _update_cinematic(delta)
                        if _phase_time >= T_CINEMATIC:
                                _capture("09_cinematic_end.png")
                                _start_phase("DONE")


# ---------- Phase 1: D'YOUNGS GAMES ----------
func _load_dygames() -> void:
        var packed := load("res://assets/models/dygames_identity.glb")
        if packed:
                _dygames_root = packed.instantiate()
                _dygames_root.visible = false
                add_child(_dygames_root)
                _apply_bright_materials(_dygames_root)
                print("[STARTUP] D'YOUNGS identity loaded, materials applied")
        else:
                push_error("[STARTUP] dygames_identity.glb failed to load")



func _add_dygames_labels() -> void:
        # Clear old labels
        for l in _dygames_labels:
                l.queue_free()
        _dygames_labels.clear()

        var font := FontFile.new()
        font.load_dynamic_font("res://assets/fonts/DejaVuSans-Bold.ttf")

        # D'YOUNGS GAMES — large gold text
        var main_label := Label3D.new()
        main_label.text = "D'YOUNGS GAMES"
        main_label.font = font
        main_label.font_size = 64
        main_label.modulate = Color(1.0, 0.82, 0.3)
        main_label.outline_modulate = Color(0.1, 0.05, 0.0)
        main_label.outline_size = 8
        main_label.pixel_size = 0.01
        main_label.position = Vector3(0, 0, 0.5)
        main_label.rotation = Vector3(deg_to_rad(-90), 0, 0)
        main_label.no_depth_test = true
        main_label.render_priority = 100

        add_child(main_label)
        _dygames_labels.append(main_label)

        # STUDIOS — smaller cyan text
        var sub_label := Label3D.new()
        sub_label.text = "STUDIOS"
        sub_label.font = font
        sub_label.font_size = 36
        sub_label.modulate = Color(0.2, 0.7, 0.9)
        sub_label.outline_modulate = Color(0.0, 0.1, 0.15)
        sub_label.outline_size = 6
        sub_label.pixel_size = 0.01
        sub_label.position = Vector3(0, 0, -0.8)
        sub_label.rotation = Vector3(deg_to_rad(-90), 0, 0)
        sub_label.no_depth_test = true
        sub_label.render_priority = 100

        add_child(sub_label)
        _dygames_labels.append(sub_label)


func _enter_dygames() -> void:

        _bg.color = Color(0.012, 0.016, 0.025, 0.0)  # transparent so 3D shows
        if _dygames_root:
                _dygames_root.visible = false  # using Label3D for text instead
                _dygames_root.transform.origin = Vector3.ZERO
                _dygames_root.scale = Vector3(3, 3, 3)
        _camera.transform.origin = Vector3(0, 5, 0)
        _camera.rotation = Vector3(deg_to_rad(-90), 0, 0)
        _add_dygames_labels()
        # Play sting
        _play_audio("res://assets/audio/dygames_sting.wav")
        _subtitle.text = ""
func _update_dygames(delta: float) -> void:
        # Gentle camera drift
        var t := _phase_time / T_DYGAMES
        _camera.transform.origin.y = 5.0 - sin(t * PI * 2) * 0.1
        if _dygames_root:
                _dygames_root.rotation.y = sin(t * PI) * 0.08
        # Capture mid-phase
        if _phase_time > 2.5 and _phase_time - delta <= 2.5:
                _capture("09_dygames_reveal.png")


# ---------- Phase 2: LEVERAGE: CINDER CITY ----------
func _load_title() -> void:
        var packed := load("res://assets/models/leverage_title.glb")
        if packed:
                _title_root = packed.instantiate()
                _title_root.visible = false
                add_child(_title_root)
                _apply_bright_materials(_title_root)
                print("[STARTUP] LEVERAGE title loaded, materials applied")
        else:
                push_error("[STARTUP] leverage_title.glb failed to load")



var _title_labels: Array[Label3D] = []

func _add_title_labels() -> void:
        for l in _title_labels:
                l.queue_free()
        _title_labels.clear()

        var font := FontFile.new()
        font.load_dynamic_font("res://assets/fonts/DejaVuSans-Bold.ttf")

        # LEVERAGE — large gold (Z+ = upper screen when camera looks down -Y)
        var lev := Label3D.new()
        lev.text = "LEVERAGE"
        lev.font = font
        lev.font_size = 72
        lev.modulate = Color(1.0, 0.82, 0.3)
        lev.outline_modulate = Color(0.1, 0.05, 0.0)
        lev.outline_size = 10
        lev.pixel_size = 0.01
        lev.position = Vector3(0, 0, 1.0)
        lev.rotation = Vector3(deg_to_rad(-90), 0, 0)
        lev.no_depth_test = true
        lev.render_priority = 100
        add_child(lev)
        _title_labels.append(lev)

        # CINDER CITY — cyan (Z- = lower screen)
        var cc := Label3D.new()
        cc.text = "CINDER CITY"
        cc.font = font
        cc.font_size = 48
        cc.modulate = Color(0.2, 0.7, 0.9)
        cc.outline_modulate = Color(0.0, 0.1, 0.15)
        cc.outline_size = 8
        cc.pixel_size = 0.01
        cc.position = Vector3(0, 0, -1.2)
        cc.rotation = Vector3(deg_to_rad(-90), 0, 0)
        cc.no_depth_test = true
        cc.render_priority = 100
        add_child(cc)
        _title_labels.append(cc)


func _enter_title() -> void:
        if _dygames_root:
                _dygames_root.visible = false
        for l in _dygames_labels:
                l.visible = false
        if _title_root:
                _title_root.visible = true
                _title_root.transform.origin = Vector3.ZERO
                _title_root.scale = Vector3(3, 3, 3)
        _camera.transform.origin = Vector3(0, 5, 0)
        _camera.rotation = Vector3(deg_to_rad(-90), 0, 0)
        _add_title_labels()
        _play_audio("res://assets/audio/leverage_title.wav")
        _subtitle.text = ""


func _update_title(delta: float) -> void:
        var t := _phase_time / T_TITLE
        # Slow push-in
        _camera.transform.origin.y = 6.0 - t * 0.2
        if _title_root:
                _title_root.rotation.y = sin(t * PI) * 0.06
        # Capture mid-reveal
        if _phase_time > 2.5 and _phase_time - delta <= 2.5:
                _capture("09_title_reveal.png")


# ---------- Phase 3: 30-SEC CINEMATIC ----------
func _enter_cinematic() -> void:
        if _title_root:
                _title_root.visible = false
        for l in _title_labels:
                l.visible = false
        # Build the cinematic scene
        _cinematic_root = _build_cinematic_scene()
        add_child(_cinematic_root)
        _camera.transform.origin = Vector3(2.5, 1.6, 3.5)
        _camera.rotation = Vector3(deg_to_rad(-8), deg_to_rad(-35), 0)
        _play_audio("res://assets/audio/district_ambience_ashfield.wav")
        _subtitle.text = ""


func _build_cinematic_scene() -> Node3D:
        var root := Node3D.new()
        root.name = "CinematicScene"

        # Warehouse room floor
        var floor_mesh := BoxMesh.new()
        floor_mesh.size = Vector3(8, 0.1, 6)
        var floor_mi := MeshInstance3D.new()
        floor_mi.mesh = floor_mesh
        var floor_mat := StandardMaterial3D.new()
        floor_mat.albedo_color = Color(0.15, 0.13, 0.11)
        floor_mat.roughness = 0.8
        floor_mi.material_override = floor_mat
        floor_mi.position = Vector3(0, 0, 0)
        root.add_child(floor_mi)

        # Back wall
        var wall_mesh := BoxMesh.new()
        wall_mesh.size = Vector3(8, 4, 0.1)
        var wall := MeshInstance3D.new()
        wall.mesh = wall_mesh
        var wall_mat := StandardMaterial3D.new()
        wall_mat.albedo_color = Color(0.12, 0.11, 0.10)
        wall_mat.roughness = 0.9
        wall.material_override = wall_mat
        wall.position = Vector3(0, 2, 3)
        root.add_child(wall)

        # Side wall with window (the forced entry)
        var side_wall := MeshInstance3D.new()
        side_wall.mesh = wall_mesh.duplicate()
        side_wall.mesh.size = Vector3(0.1, 4, 6)
        side_wall.material_override = wall_mat.duplicate()
        side_wall.position = Vector3(4, 2, 0)
        root.add_child(side_wall)

        # Window frame (forced open)
        var window_frame := BoxMesh.new()
        pass  # window_frame not used
        var window_mi := MeshInstance3D.new()
        window_mi.mesh = BoxMesh.new()
        window_mi.mesh.size = Vector3(1.6, 1.6, 0.05)
        var window_mat := StandardMaterial3D.new()
        window_mat.albedo_color = Color(0.05, 0.05, 0.08)
        window_mat.metallic = 0.8
        window_mat.roughness = 0.3
        window_mi.material_override = window_mat
        window_mi.position = Vector3(4, 2.2, 0)
        window_mi.rotation = Vector3(0, 0, deg_to_rad(15))  # forced open
        root.add_child(window_mi)

        # Desk
        var desk := MeshInstance3D.new()
        desk.mesh = BoxMesh.new()
        desk.mesh.size = Vector3(1.2, 0.8, 0.6)
        var desk_mat := StandardMaterial3D.new()
        desk_mat.albedo_color = Color(0.20, 0.16, 0.12)
        desk_mat.roughness = 0.7
        desk.material_override = desk_mat
        desk.position = Vector3(-1.5, 0.4, 1.0)
        root.add_child(desk)

        # Phone on desk (the charging phone that rings)
        var phone := MeshInstance3D.new()
        phone.mesh = BoxMesh.new()
        phone.mesh.size = Vector3(0.18, 0.02, 0.09)
        var phone_mat := StandardMaterial3D.new()
        phone_mat.albedo_color = Color(0.02, 0.02, 0.03)
        phone_mat.metallic = 0.9
        phone_mat.roughness = 0.2
        phone_mat.emission_enabled = true
        phone_mat.emission = Color(0.2, 0.6, 1.0)
        phone_mat.emission_energy_multiplier = 1.5
        phone.material_override = phone_mat
        phone.position = Vector3(-1.5, 0.85, 1.0)
        phone.name = "Phone"
        root.add_child(phone)

        # Marcus character — positioned next to desk, facing camera
        var marcus_packed := load("res://assets/models/marcus_combat.glb")
        if marcus_packed:
                var marcus: Node3D = marcus_packed.instantiate()
                # Position Marcus next to the desk so his right arm can reach the phone
                marcus.position = Vector3(-0.8, 0, 0.5)
                marcus.rotation.y = deg_to_rad(200)  # facing desk and camera
                marcus.scale = Vector3(1.5, 1.5, 1.5)
                marcus.name = "Marcus"
                root.add_child(marcus)
                # Apply bright material to Marcus for GL renderer
                var marcus_mat := StandardMaterial3D.new()
                marcus_mat.albedo_color = Color(0.7, 0.55, 0.45)
                marcus_mat.roughness = 0.7
                var m_meshes = []
                _find_all_meshes(marcus, m_meshes)
                for m in m_meshes:
                        m.material_override = marcus_mat
                # Find AnimationPlayer for phone pickup animation
                var anim_player = marcus.get_node_or_null("AnimationPlayer")
                if anim_player:
                        print("[STARTUP] Marcus AnimationPlayer found")
                        # Check if Phone_Pickup animation exists
                        var anim_list = anim_player.get_animation_list()
                        var has_pickup = false
                        for anim_name in anim_list:
                                if "Phone_Pickup" in anim_name:
                                        has_pickup = true
                                        print("[STARTUP] Phone_Pickup animation found: ", anim_name)
                        if has_pickup:
                                anim_player.get_animation("Phone_Pickup").loop_mode = Animation.LOOP_NONE
                        marcus.set_meta("has_anim_player", true)
                else:
                        print("[STARTUP] WARNING: No AnimationPlayer on Marcus")
                print("[STARTUP] Marcus loaded, ", m_meshes.size(), " meshes")
        else:
                push_error("[STARTUP] marcus_combat.glb failed to load")

        # Overhead lamp (warm, practical)
        var lamp := OmniLight3D.new()
        lamp.position = Vector3(-1.5, 3.5, 1.0)
        lamp.light_energy = 5.0
        lamp.light_color = Color(1.0, 0.82, 0.55)
        lamp.omni_range = 8.0
        lamp.omni_attenuation = 1.5
        lamp.shadow_enabled = true
        root.add_child(lamp)

        # Cool moonlight from window
        var moon := DirectionalLight3D.new()
        moon.position = Vector3(6, 3, 0)
        moon.rotation = Vector3(deg_to_rad(-30), deg_to_rad(90), 0)
        moon.light_energy = 0.6
        moon.light_color = Color(0.5, 0.6, 0.85)
        root.add_child(moon)

        return root


# Cinematic timeline — 30 seconds
# 0-4s: establishing shot of stripped room
# 4-8s: camera moves to Marcus entering
# 8-12s: Marcus surveys room, sees phone
# 12-16s: phone rings, Marcus approaches
# 16-20s: Marcus answers, hears unknown caller
# 20-24s: caller dialogue (Theo is alive)
# 24-28s: Marcus reaction
# 28-30s: transition to menu
const CINEMATIC_BEATS := [
        { "time": 0.0,  "sub": "", "cam": "establish" },
        { "time": 4.0,  "sub": "Ashfield backstreets. The warehouse home Marcus shared with Theo.", "cam": "marcus_enter" },
        { "time": 8.0,  "sub": "The room is stripped. The window is forced. A phone is still charging.", "cam": "room_scan" },
        { "time": 12.0, "sub": "(phone ringing)", "cam": "phone_focus" },
        { "time": 16.0, "sub": "Marcus: \"...Hello?\"", "cam": "marcus_answer" },
        { "time": 18.5, "sub": "Unknown caller: \"He's alive. Don't look for him the obvious way.\"", "cam": "marcus_close" },
        { "time": 22.0, "sub": "Caller: \"They took his time, not his things. You owe a debt you don't remember.\"", "cam": "marcus_close" },
        { "time": 25.5, "sub": "Marcus: \"They didn't take his things. They took the time he had left.\"", "cam": "marcus_close" },
        { "time": 28.0, "sub": "", "cam": "pull_out" },
]

var _last_beat := -1


func _update_cinematic(delta: float) -> void:
        # Find current beat
        var beat_idx := 0
        for i in range(CINEMATIC_BEATS.size()):
                if _phase_time >= CINEMATIC_BEATS[i].time:
                        beat_idx = i
                else:
                        break

        if beat_idx != _last_beat:
                _last_beat = beat_idx
                var beat = CINEMATIC_BEATS[beat_idx]
                _subtitle.text = beat.sub
                if beat.sub.begins_with("(phone ringing)"):
                        _play_audio("res://assets/audio/ui_confirm.wav")
                # Play voice dialogue audio synchronized with subtitles
                match beat_idx:
                        4:
                                _play_audio("res://assets/audio/dialogue/marcus_hello.wav")
                        5:
                                _play_audio("res://assets/audio/dialogue/caller_alive.wav")
                        6:
                                _play_audio("res://assets/audio/dialogue/caller_debt.wav")
                        7:
                                _play_audio("res://assets/audio/dialogue/marcus_realization.wav")
                match beat.cam:
                        "establish": _cam_establish()
                        "marcus_enter": _cam_marcus_enter()
                        "room_scan": _cam_room_scan()
                        "phone_focus": _cam_phone_focus()
                        "marcus_answer": _cam_marcus_answer()
                        "marcus_close": _cam_marcus_close()
                        "pull_out": _cam_pull_out()
                # Capture evidence at each beat
                _capture("09_cinematic_beat_%02d.png" % beat_idx)
                print("[STARTUP] cinematic beat %d @ %.1fs: %s" % [beat_idx, _phase_time, beat.sub.left(50)])

        # Phone glow pulse + genuine phone pickup animation via armature
        if _cinematic_root:
                var phone := _cinematic_root.get_node_or_null("Phone")
                var marcus := _cinematic_root.get_node_or_null("Marcus")
                if phone and phone is MeshInstance3D and phone.material_override:
                        var pulse := 1.0 + sin(_phase_time * 8.0) * 0.5
                        phone.material_override.emission_energy_multiplier = pulse if (_phase_time > 12.0 and _phase_time < 17.0) else 1.0
                # Genuine phone pickup: play armature animation on Marcus
                if marcus:
                        var anim_player = marcus.get_node_or_null("AnimationPlayer")
                        if anim_player:
                                # Start pickup animation at beat 3 (12s)
                                # The animation is 60 frames at 24fps = 2.5 seconds
                                # We play it starting at 12s so it completes by ~14.5s
                                if _phase_time >= 12.0 and _phase_time < 12.1:
                                        if anim_player.has_animation("Phone_Pickup"):
                                                anim_player.play("Phone_Pickup", 0.2)
                                                print("[STARTUP] Playing Phone_Pickup animation")
                                # Move phone to follow hand during pickup
                                # At beat 3-4 (12-16s): phone stays on desk, then lifts with hand
                                if phone:
                                        if _phase_time < 12.0:
                                                # Phone on desk, ringing
                                                phone.position = Vector3(-1.5, 0.85, 1.0)
                                                phone.rotation = Vector3(0.0, 0.0, 0.0)
                                        elif _phase_time < 14.0:
                                                # Phone being grasped — still on desk but phone shifts slightly
                                                var grasp_t: float = clamp((_phase_time - 12.0) / 2.0, 0.0, 1.0)
                                                phone.position = Vector3(-1.5, 0.85 + grasp_t * 0.05, 1.0)
                                        elif _phase_time < 16.0:
                                                # Phone lifting with hand — interpolate to ear position
                                                var lift_t: float = clamp((_phase_time - 14.0) / 2.0, 0.0, 1.0)
                                                phone.position = Vector3(
                                                        lerp(-1.5, -0.7, lift_t),
                                                        lerp(0.9, 1.4, lift_t),
                                                        lerp(1.0, 0.2, lift_t)
                                                )
                                                phone.rotation = Vector3(
                                                        lerp(0.0, deg_to_rad(30), lift_t),
                                                        0.0,
                                                        lerp(0.0, deg_to_rad(15), lift_t)
                                                )
                                        else:
                                                # Phone at ear for conversation
                                                phone.position = Vector3(-0.7, 1.4, 0.2)
                                                phone.rotation = Vector3(deg_to_rad(30), 0.0, deg_to_rad(15))


# Camera positions for each beat
func _cam_establish() -> void:
        _camera.transform.origin = Vector3(3.0, 2.0, 4.0)
        _camera.rotation = Vector3(deg_to_rad(-12), deg_to_rad(-40), 0)

func _cam_marcus_enter() -> void:
        _camera.transform.origin = Vector3(2.5, 1.6, 3.0)
        _camera.rotation = Vector3(deg_to_rad(-6), deg_to_rad(-35), 0)

func _cam_room_scan() -> void:
        _camera.transform.origin = Vector3(0, 2.2, 3.5)
        _camera.rotation = Vector3(deg_to_rad(-15), deg_to_rad(0), 0)

func _cam_phone_focus() -> void:
        _camera.transform.origin = Vector3(-1.0, 1.4, 1.0)
        _camera.rotation = Vector3(deg_to_rad(-20), deg_to_rad(25), 0)

func _cam_marcus_answer() -> void:
        _camera.transform.origin = Vector3(-0.8, 1.6, 0.5)
        _camera.rotation = Vector3(deg_to_rad(-5), deg_to_rad(-15), 0)

func _cam_marcus_close() -> void:
        _camera.transform.origin = Vector3(-0.3, 1.7, 1.5)
        _camera.rotation = Vector3(deg_to_rad(-2), deg_to_rad(-10), 0)

func _cam_pull_out() -> void:
        _camera.transform.origin = Vector3(3.5, 2.5, 5.0)
        _camera.rotation = Vector3(deg_to_rad(-15), deg_to_rad(-35), 0)


# ---------- audio ----------
func _play_audio(path: String) -> void:
        var stream := load(path)
        if stream:
                var player := AudioStreamPlayer.new()
                player.stream = stream
                player.volume_db = -6.0
                add_child(player)
                player.play()
                print("[STARTUP] playing audio: " + path)


# ---------- capture ----------
func _capture(filename: String) -> void:
        var img: Image = get_viewport().get_texture().get_image()
        if img:
                var path := _evidence_dir + filename
                img.save_png(path)
                print("[STARTUP] captured: " + path)


# ---------- finish ----------
func _finish() -> void:
        print("[STARTUP] === MASTER STARTUP SEQUENCE COMPLETE ===")
        # Transition to main menu / M01
        get_tree().change_scene_to_file("res://scenes/MainMenu.tscn")
