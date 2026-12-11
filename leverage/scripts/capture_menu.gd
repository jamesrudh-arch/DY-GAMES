extends Control
func _ready():
    await get_tree().process_frame
    await get_tree().process_frame
    await get_tree().process_frame
    var img = get_viewport().get_texture().get_image()
    if img:
        DirAccess.make_dir_recursive_absolute("res://evidence/run-014/visual/")
        img.save_png("res://evidence/run-014/visual/14_main_menu.png")
        print("Saved menu screenshot")
    get_tree().quit(0)
