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
    
    var we = WorldEnvironment.new()
    var env = Environment.new()
    env.background_mode = Environment.BG_COLOR
    env.background_color = Color(0.02, 0.02, 0.03)
    we.environment = env
    add_child(we)
    
    var font = FontFile.new()
    font.load_dynamic_font("res://assets/fonts/DejaVuSans-Bold.ttf")
    
    var label = Label3D.new()
    label.text = "D'YOUNGS GAMES"
    label.font = font
    label.font_size = 64
    label.modulate = Color(1, 0.8, 0.2)
    label.outline_modulate = Color(0, 0, 0)
    label.outline_size = 8
    label.pixel_size = 0.01
    label.position = Vector3(0, 0, 0)
    label.rotation = Vector3(deg_to_rad(-90), 0, 0)

    add_child(label)
    print("Label3D created at ", label.position, " rotation ", label.rotation)
    print("Label3D text: ", label.text)
    print("Label3D visible: ", label.visible)
    
    await get_tree().process_frame
    await get_tree().process_frame
    await get_tree().process_frame
    
    var img = get_viewport().get_texture().get_image()
    if img:
        img.save_png("res://evidence/label3d_test.png")
        print("Saved. Center: ", img.get_pixel(640, 360))
        # Sample a grid
        for y in [200, 360, 500]:
            for x in [300, 640, 980]:
                var c = img.get_pixel(x, y)
                if c.r > 0.1 or c.g > 0.1 or c.b > 0.1:
                    print("  bright pixel at ", x, ",", y, ": ", c)
    get_tree().quit(0)
