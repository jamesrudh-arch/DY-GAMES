extends Camera3D
# WarehousePilotCam.gd — exterior + interior walkthrough for R25 evidence

var _t := 0.0
var _shot_index := 0
var _shot_timer := 0.0

# Camera keyframes: (position, look_at, label)
const SHOTS := [
    # Exterior shots
    [Vector3(12, 6, 14), Vector3(0, 2, 0), "ext_wide"],
    [Vector3(6, 3, 9), Vector3(0, 2, 0), "ext_medium"],
    [Vector3(3, 2, 6), Vector3(1.6, 2.5, 0), "ext_window"],
    # Interior shots (camera inside the warehouse)
    [Vector3(0, 1.7, 2), Vector3(-3.5, 1.0, -2.5), "int_drawers"],
    [Vector3(0, 1.7, 0), Vector3(-1.5, 0.3, -2.8), "int_clothing"],
    [Vector3(-1, 1.7, 0), Vector3(-0.5, 1.2, -2.8), "int_phone"],
    [Vector3(2, 1.7, 0), Vector3(3.5, 1.5, 2.0), "int_lamp"],
    [Vector3(0, 1.7, -2), Vector3(0, 1.5, 4), "int_door_view"],
]

func _ready() -> void:
    await get_tree().process_frame
    _capture_current()

func _process(delta: float) -> void:
    _t += delta
    _shot_timer += delta
    if _shot_timer >= 1.5 and _shot_index < SHOTS.size():
        _shot_timer = 0.0
        _shot_index += 1
        _capture_current()
    elif _shot_index >= SHOTS.size():
        print("[WAREHOUSE_PILOT] capture complete: ", SHOTS.size(), " shots")
        get_tree().quit(0)

func _capture_current() -> void:
    if _shot_index >= SHOTS.size(): return
    var shot = SHOTS[_shot_index]
    global_position = shot[0]
    look_at(shot[1], Vector3.UP)
    await get_tree().process_frame
    await get_tree().process_frame
    var img := get_viewport().get_texture().get_image()
    var dir := "user://screenshots"
    DirAccess.make_dir_recursive_absolute(dir)
    var path := "%s/warehouse_%s.png" % [dir, shot[2]]
    img.save_png(path)
    print("SCREENSHOT_SAVED ", path, " ", img.get_size())
