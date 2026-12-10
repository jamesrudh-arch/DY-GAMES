extends Node3D
var _emblem: Node
var _camera: Camera3D
var _sun: DirectionalLight3D
var _frame: int = 0

func _ready():
    DirAccess.make_dir_recursive_absolute("res://evidence/run-008/visual")
    # World env
    var we := WorldEnvironment.new()
    var env := Environment.new()
    env.background_mode = Environment.BG_COLOR
    env.background_color = Color(0.04, 0.05, 0.08)
    env.ambient_light_source = Environment.AMBIENT_SOURCE_COLOR
    env.ambient_light_color = Color(0.15, 0.16, 0.20)
    env.ambient_light_energy = 0.4
    env.tonemap_mode = Environment.TONE_MAPPER_FILMIC
    env.glow_enabled = true
    env.glow_intensity = 0.5
    we.environment = env
    add_child(we)
    
    # Key light
    var key := DirectionalLight3D.new()
    key.transform.origin = Vector3(3, 3, 4)
    key.rotation = Vector3(deg_to_rad(45), deg_to_rad(30), deg_to_rad(45))
    key.light_energy = 1.5
    key.shadow_enabled = true
    key.light_color = Color(1.0, 0.95, 0.85)
    add_child(key)
    
    # Fill
    var fill := DirectionalLight3D.new()
    fill.transform.origin = Vector3(-3, 2, 3)
    fill.rotation = Vector3(deg_to_rad(50), deg_to_rad(-30), deg_to_rad(-45))
    fill.light_energy = 0.5
    fill.light_color = Color(0.7, 0.8, 1.0)
    add_child(fill)
    
    # Rim
    var rim := DirectionalLight3D.new()
    rim.transform.origin = Vector3(0, -3, 4)
    rim.rotation = Vector3(deg_to_rad(-30), 0, deg_to_rad(180))
    rim.light_energy = 0.8
    add_child(rim)
    
    # Camera
    _camera = Camera3D.new()
    _camera.transform.origin = Vector3(0, 0, 5)
    _camera.fov = 50
    add_child(_camera)
    
    # Load emblem
    var packed := load("res://assets/models/dygames_emblem.glb")
    if packed:
        _emblem = packed.instantiate()
        add_child(_emblem)
        print("Emblem loaded")
    else:
        print("ERROR: Cannot load emblem")
        get_tree().quit(1)
        return
    
    # Find animation player
    var ap: AnimationPlayer = null
    var stack: Array[Node] = [_emblem]
    while stack.size() > 0:
        var n = stack.pop_back()
        if n is AnimationPlayer:
            ap = n
            break
        for c in n.get_children():
            stack.append(c)
    
    if ap:
        print("AnimationPlayer found: ", ap.name)
        print("Animations: ", ap.get_animation_list())
        # Play first animation
        if ap.has_animation("Action"):
            ap.play("Action")
    
    # Capture after a few frames
    for i in range(30):
        await get_tree().process_frame
    
    # Capture screenshot
    var img: Image = get_viewport().get_texture().get_image()
    if img:
        img.save_png("res://evidence/run-008/visual/08_dygames_emblem.png")
        print("SAVED 08_dygames_emblem.png")
    
    # Capture close-up
    _camera.transform.origin = Vector3(1.5, 0.5, 3)
    _camera.fov = 30
    for i in range(10):
        await get_tree().process_frame
    img = get_viewport().get_texture().get_image()
    if img:
        img.save_png("res://evidence/run-008/visual/08_dygames_emblem_closeup.png")
        print("SAVED 08_dygames_emblem_closeup.png")
    
    # Scaling test: render at smaller size for legibility check
    # (simulate small screen by moving camera back)
    _camera.transform.origin = Vector3(0, 0, 10)
    _camera.fov = 50
    for i in range(10):
        await get_tree().process_frame
    img = get_viewport().get_texture().get_image()
    if img:
        img.save_png("res://evidence/run-008/visual/08_dygames_emblem_distant.png")
        print("SAVED 08_dygames_emblem_distant.png")
    
    print("=== RUN 08 RENDER COMPLETE ===")
    await get_tree().create_timer(0.2).timeout
    get_tree().quit(0)
