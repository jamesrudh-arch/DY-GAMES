extends Camera3D
# JunctionPilotCam.gd — captures day + night lighting states for R24 evidence

var _t := 0.0
var _shot_index := 0
var _shot_timer := 0.0
var _phase := 0   # 0=day orbit, 1=night orbit
const SHOT_INTERVAL := 1.2
const SHOTS_PER_PHASE := 4
var _sun: DirectionalLight3D
var _env: Environment
var _world_env: WorldEnvironment

func _ready() -> void:
    _sun = get_node("../DirectionalLight3D")
    _world_env = get_node("../WorldEnvironment")
    _env = _world_env.environment
    await get_tree().process_frame
    _capture("day_00")

func _process(delta: float) -> void:
    _t += delta
    _shot_timer += delta
    var a = _t * 0.18
    var radius = 18.0
    var height = 8.0 + sin(_t * 0.3) * 2.0
    global_position = Vector3(sin(a) * radius, height, cos(a) * radius)
    look_at(Vector3(0, 0, 0), Vector3.UP)
    if _shot_timer >= SHOT_INTERVAL and _shot_index < SHOTS_PER_PHASE * 2:
        _shot_timer = 0.0
        if _shot_index == SHOTS_PER_PHASE:
            _switch_to_night()
        _capture("%s_%02d" % ["day" if _phase == 0 else "night", _shot_index % SHOTS_PER_PHASE])
        _shot_index += 1
    elif _shot_index >= SHOTS_PER_PHASE * 2:
        print("[JUNCTION_PILOT] capture complete: ", _shot_index, " shots (day + night)")
        get_tree().quit(0)

func _switch_to_night() -> void:
    _phase = 1
    _sun.light_energy = 0.1
    _sun.light_color = Color(0.3, 0.35, 0.5)
    _env.ambient_light_energy = 0.15
    _env.background_color = Color(0.01, 0.01, 0.02, 1)
    _world_env.environment = _env
    print("[JUNCTION_PILOT] switched to NIGHT lighting")

func _capture(label: String) -> void:
    var img := get_viewport().get_texture().get_image()
    var dir := "user://screenshots"
    DirAccess.make_dir_recursive_absolute(dir)
    var path := "%s/junction_pilot_%s.png" % [dir, label]
    img.save_png(path)
    print("SCREENSHOT_SAVED ", path, " ", img.get_size())
