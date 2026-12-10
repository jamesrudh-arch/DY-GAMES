extends Camera3D
# MarcusPilotCam.gd — captures hero-character close-up + gameplay distance + profile

var _t := 0.0
var _shot_index := 0
var _shot_timer := 0.0

# Camera positions: close-up (face), medium (upper body), wide (full body), profile
const SHOTS := [
    [Vector3(0.4, -0.1, 1.78), Vector3(0, 0.0, 1.75), "closeup_face"],   # face close-up
    [Vector3(0.9, -0.8, 1.55), Vector3(0, 0.0, 1.40), "medium_body"],     # upper body
    [Vector3(2.5, -2.5, 1.5), Vector3(0, 0.0, 1.0), "wide_full"],         # full body
    [Vector3(2.0, 0.0, 1.5), Vector3(0, 0.0, 1.5), "profile"],            # side profile
    [Vector3(-1.5, -2.0, 1.5), Vector3(0, 0.0, 1.0), "three_quarter"],    # 3/4 view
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
        print("[MARCUS_PILOT] capture complete: ", SHOTS.size(), " shots")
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
    var path := "%s/marcus_%s.png" % [dir, shot[2]]
    img.save_png(path)
    print("SCREENSHOT_SAVED ", path, " ", img.get_size())
