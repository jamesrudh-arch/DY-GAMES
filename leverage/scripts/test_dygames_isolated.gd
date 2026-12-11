extends Node3D

func _ready():
    var cam = Camera3D.new()
    cam.position = Vector3(0, 5, 0)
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
    light2.light_energy = 3.0
    light2.light_color = Color(0.6, 0.7, 1.0)
    add_child(light2)
    
    var we = WorldEnvironment.new()
    var env = Environment.new()
    env.background_mode = Environment.BG_COLOR
    env.background_color = Color(0.03, 0.04, 0.06)
    env.ambient_light_source = Environment.AMBIENT_SOURCE_COLOR
    env.ambient_light_color = Color(0.5, 0.5, 0.6)
    env.ambient_light_energy = 1.0
    we.environment = env
    add_child(we)
    
    var packed = load("res://assets/models/dygames_identity.glb")
    if packed:
        var inst = packed.instantiate()
        inst.scale = Vector3(6, 6, 6)
        add_child(inst)
        print("D'YOUNGS loaded, scale 6x")
        
        # Apply bright materials manually
        var meshes = []
        _find_meshes(inst, meshes)
        print("Meshes found: ", meshes.size())
        
        var gold = StandardMaterial3D.new()
        gold.albedo_color = Color(1.0, 0.78, 0.28)
        gold.metallic = 1.0
        gold.roughness = 0.2
        gold.emission_enabled = true
        gold.emission = Color(0.5, 0.35, 0.1)
        gold.emission_energy_multiplier = 0.5
        
        for m in meshes:
            m.material_override = gold
            print("  Applied gold to: ", m.name)
    
    await get_tree().process_frame
    await get_tree().process_frame
    await get_tree().process_frame
    
    var img = get_viewport().get_texture().get_image()
    if img:
        img.save_png("res://evidence/dygames_isolated.png")
        print("Saved. Center: ", img.get_pixel(640, 360))
    get_tree().quit(0)

func _find_meshes(node, list):
    if node is MeshInstance3D:
        list.append(node)
    for c in node.get_children():
        _find_meshes(c, list)
