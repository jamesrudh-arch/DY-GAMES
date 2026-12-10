extends Camera3D
# SedanPilotCam.gd — exterior + interior + detail shots for R27 evidence

var _t := 0.0
var _shot_index := 0
var _shot_timer := 0.0

const SHOTS := [
    [Vector3(6, -4, 2), Vector3(0, 0.5, 0), "ext_front_quarter"],
    [Vector3(-6, -4, 2), Vector3(0, 0.5, 0), "ext_rear_quarter"],
    [Vector3(0, -5, 2), Vector3(0, 0.5, 0), "ext_side"],
    [Vector3(0, 3, 5), Vector3(0, 0, 0), "ext_top_down"],
    [Vector3(3, -1.5, 1.2), Vector3(-1, 0.5, 1), "int_cockpit"],
    [Vector3(0, -2, 0.8), Vector3(2, 0.9, 1), "int_dashboard"],
    [Vector3(1.5, -0.5, 0.5), Vector3(2.2, 0.5, 0.5), "detail_headlight"],
    [Vector3(-1.5, -1.2, 0.4), Vector3(-2, 0.3, 0.3), "detail_wheel"],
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
        print("[SEDAN_PILOT] capture complete: ", SHOTS.size(), " shots")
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
    var path := "%s/sedan_%s.png" % [dir, shot[2]]
    img.save_png(path)
    print("SCREENSHOT_SAVED ", path, " ", img.get_size())
