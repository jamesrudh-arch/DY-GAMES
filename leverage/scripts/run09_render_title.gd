extends Node3D
var _title: Node
var _camera: Camera3D

func _ready():
    DirAccess.make_dir_recursive_absolute("res://evidence/run-009/visual")
    
    var we := WorldEnvironment.new()
    var env := Environment.new()
    env.background_mode = Environment.BG_COLOR
    env.background_color = Color(0.03, 0.04, 0.06)
    env.ambient_light_source = Environment.AMBIENT_SOURCE_COLOR
    env.ambient_light_color = Color(0.10, 0.12, 0.15)
    env.ambient_light_energy = 0.3
    env.tonemap_mode = Environment.TONE_MAPPER_FILMIC
    env.glow_enabled = true
    env.glow_intensity = 0.8
    
    we.environment = env
    add_child(we)
    
    # Key light (warm)
    var key := DirectionalLight3D.new()
    key.transform.origin = Vector3(2, 2, 4)
    key.rotation = Vector3(deg_to_rad(40), deg_to_rad(20), deg_to_rad(30))
    key.light_energy = 1.5
    key.light_color = Color(1.0, 0.92, 0.78)
    add_child(key)
    
    # Fill (cool)
    var fill := DirectionalLight3D.new()
    fill.transform.origin = Vector3(-3, 1, 3)
    fill.rotation = Vector3(deg_to_rad(45), deg_to_rad(-25), deg_to_rad(-30))
    fill.light_energy = 0.6
    fill.light_color = Color(0.6, 0.75, 1.0)
    add_child(fill)
    
    # Rim (cyan)
    var rim := SpotLight3D.new()
    rim.transform.origin = Vector3(0, -3, 2)
    rim.rotation = Vector3(deg_to_rad(-50), 0, 0)
    rim.light_energy = 2.0
    rim.spot_angle = 60
    rim.light_color = Color(0.5, 0.85, 1.0)
    add_child(rim)
    
    _camera = Camera3D.new()
    _camera.transform.origin = Vector3(0, -5, 1.5)
    _camera.rotation = Vector3(deg_to_rad(75), 0, 0)
    _camera.fov = 50
    add_child(_camera)
    
    var packed := load("res://assets/models/leverage_title.glb")
    if packed:
        _title = packed.instantiate()
        add_child(_title)
        print("Title loaded")
    
    # Find AnimationPlayer
    var ap: AnimationPlayer = null
    var stack: Array[Node] = [_title]
    while stack.size() > 0:
        var n = stack.pop_back()
        if n is AnimationPlayer:
            ap = n
            break
        for c in n.get_children():
            stack.append(c)
    
    if ap:
        print("Animations: ", ap.get_animation_list())
        # Play the LEVERAGE text animation (first one)
        var anims = ap.get_animation_list()
        if anims.size() > 0:
            ap.play(anims[0])
    
    # Wait for animation
    for i in range(60):
        await get_tree().process_frame
    
    # Capture screenshot (mid-animation)
    var img: Image = get_viewport().get_texture().get_image()
    if img:
        img.save_png("res://evidence/run-009/visual/09_leverage_title.png")
        print("SAVED 09_leverage_title.png")
    
    # Mobile-safe layout test: portrait orientation crop
    # Render again at end of animation
    for i in range(60):
        await get_tree().process_frame
    img = get_viewport().get_texture().get_image()
    if img:
        img.save_png("res://evidence/run-009/visual/09_leverage_title_final.png")
        print("SAVED 09_leverage_title_final.png")
    
    # Mobile portrait: adjust camera for 9:16 aspect
    _camera.fov = 65
    _camera.transform.origin = Vector3(0, -6, 2.5)
    for i in range(10):
        await get_tree().process_frame
    img = get_viewport().get_texture().get_image()
    if img:
        img.save_png("res://evidence/run-009/visual/09_leverage_title_mobile.png")
        print("SAVED 09_leverage_title_mobile.png")
    
    print("=== RUN 09 RENDER COMPLETE ===")
    await get_tree().create_timer(0.2).timeout
    get_tree().quit(0)
