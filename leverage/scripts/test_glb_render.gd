extends Node3D

func _ready():
    print("=== GLB RENDER TEST ===")
    var cam = Camera3D.new()
    cam.position = Vector3(0, 0, 8)
    cam.fov = 50
    add_child(cam)
    await get_tree().process_frame
    cam.current = true
    cam.make_current()
    
    var light = DirectionalLight3D.new()
    light.position = Vector3(3, 3, 5)
    light.light_energy = 3.0
    light.look_at(Vector3.ZERO)
    add_child(light)
    
    var light2 = DirectionalLight3D.new()
    light2.position = Vector3(-3, 2, 3)
    light2.light_energy = 1.5
    light2.light_color = Color(0.6, 0.7, 1.0)
    light2.look_at(Vector3.ZERO)
    add_child(light2)
    
    var we = WorldEnvironment.new()
    var env = Environment.new()
    env.background_mode = Environment.BG_COLOR
    env.background_color = Color(0.1, 0.1, 0.15)
    env.ambient_light_source = Environment.AMBIENT_SOURCE_COLOR
    env.ambient_light_color = Color(0.3, 0.3, 0.4)
    env.ambient_light_energy = 0.5
    we.environment = env
    add_child(we)
    
    # Try loading the dygames identity GLB
    var packed = load("res://assets/models/dygames_identity.glb")
    if packed:
        var inst = packed.instantiate()
        add_child(inst)
        print("GLB instantiated. Children: ", inst.get_child_count())
        # Print all meshes
        var meshes = []
        _find_meshes(inst, meshes)
        print("Mesh instances found: ", meshes.size())
        for m in meshes:
            var aabb = m.get_aabb()
            print("  ", m.name, " aabb=", aabb, " visible=", m.visible)
    else:
        print("FAIL: could not load GLB")
    
    await get_tree().process_frame
    await get_tree().process_frame
    await get_tree().process_frame
    
    var img = get_viewport().get_texture().get_image()
    if img:
        img.save_png("res://evidence/glb_render_test.png")
        print("Saved glb_render_test.png")
        var c = img.get_pixel(img.get_width()/2, img.get_height()/2)
        print("Center pixel: ", c)
    get_tree().quit(0)

func _find_meshes(node, list):
    if node is MeshInstance3D:
        list.append(node)
    for child in node.get_children():
        _find_meshes(child, list)
