extends Node3D

func _ready():
    print("=== RENDER TEST v3 ===")
    var cam = Camera3D.new()
    # Camera at +z looking back towards -z (default Godot camera looks -z)
    # So put camera at z=5, box at origin, camera looks at -z which sees the box
    cam.position = Vector3(0, 0, 5)
    cam.fov = 70
    add_child(cam)
    await get_tree().process_frame
    cam.current = true
    cam.make_current()
    print("Camera at ", cam.position)
    
    var light = OmniLight3D.new()
    light.position = Vector3(0, 2, 0)
    light.light_energy = 5.0
    light.omni_range = 20.0
    add_child(light)
    
    # Big bright box
    var mesh = MeshInstance3D.new()
    var box = BoxMesh.new()
    box.size = Vector3(3, 3, 3)
    mesh.mesh = box
    mesh.position = Vector3.ZERO
    var mat = StandardMaterial3D.new()
    mat.albedo_color = Color(1, 0, 0)
    mat.emission_enabled = true
    mat.emission = Color(1, 0, 0)
    mat.emission_energy_multiplier = 5.0
    mat.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
    mat.cull_mode = BaseMaterial3D.CULL_DISABLED
    mesh.material_override = mat
    add_child(mesh)
    
    var we = WorldEnvironment.new()
    var env = Environment.new()
    env.background_mode = Environment.BG_COLOR
    env.background_color = Color(0.2, 0.2, 0.3)
    we.environment = env
    add_child(we)
    
    await get_tree().process_frame
    await get_tree().process_frame
    await get_tree().process_frame
    
    var vp = get_viewport()
    var tex = vp.get_texture()
    var img = tex.get_image()
    if img:
        img.save_png("res://evidence/render_test_v3.png")
        print("Saved. Size: ", img.get_width(), "x", img.get_height())
        var c = img.get_pixel(img.get_width()/2, img.get_height()/2)
        print("Center pixel: ", c)
        # Count red-ish
        var red_count = 0
        for y in range(0, img.get_height(), 5):
            for x in range(0, img.get_width(), 5):
                var pc = img.get_pixel(x, y)
                if pc.r > 0.3 and pc.g < 0.2:
                    red_count += 1
        print("Red-ish sampled pixels: ", red_count)
    get_tree().quit(0)
