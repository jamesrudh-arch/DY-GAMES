extends Node3D

func _ready():
    var cam = Camera3D.new()
    cam.position = Vector3(0, 6, 0)
    cam.rotation = Vector3(deg_to_rad(-90), 0, 0)
    cam.fov = 50
    add_child(cam)
    await get_tree().process_frame
    cam.current = true
    cam.make_current()
    
    var light = DirectionalLight3D.new()
    light.position = Vector3(4, 8, 4)
    light.rotation = Vector3(deg_to_rad(-45), deg_to_rad(30), 0)
    light.light_energy = 5.0
    add_child(light)
    
    var light2 = DirectionalLight3D.new()
    light2.position = Vector3(-4, 6, -4)
    light2.rotation = Vector3(deg_to_rad(-50), deg_to_rad(-30), 0)
    light2.light_energy = 2.0
    light2.light_color = Color(0.6, 0.7, 1.0)
    add_child(light2)
    
    var we = WorldEnvironment.new()
    var env = Environment.new()
    env.background_mode = Environment.BG_COLOR
    env.background_color = Color(0.1, 0.1, 0.15)
    env.ambient_light_source = Environment.AMBIENT_SOURCE_COLOR
    env.ambient_light_color = Color(0.5, 0.5, 0.6)
    env.ambient_light_energy = 0.8
    we.environment = env
    add_child(we)
    
    var packed = load("res://assets/models/dygames_identity.glb")
    if packed:
        var inst = packed.instantiate()
        # Scale up 3x to make it visible
        inst.scale = Vector3(5, 5, 5)
        add_child(inst)
        print("GLB loaded, scaled 3x. Children: ", inst.get_child_count())
        var meshes = []
        _find_meshes(inst, meshes)
        print("Meshes: ", meshes.size())
        for m in meshes:
            var aabb = m.get_aabb()
            print("  ", m.name, " aabb=", aabb, " global_pos=", m.global_position)
    
    await get_tree().process_frame
    await get_tree().process_frame
    await get_tree().process_frame
    
    var img = get_viewport().get_texture().get_image()
    if img:
        img.save_png("res://evidence/glb_orient_test.png")
        print("Saved. Center: ", img.get_pixel(640, 360))
        for y in [200, 360, 500]:
            for x in [300, 640, 980]:
                var c = img.get_pixel(x, y)
                print("  pixel ", x, ",", y, ": ", c)
    get_tree().quit(0)

func _find_meshes(node, list):
    if node is MeshInstance3D:
        list.append(node)
    for c in node.get_children():
        _find_meshes(c, list)
