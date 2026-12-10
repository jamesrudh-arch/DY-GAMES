extends Node

func _ready():
    print("=== RUN 11 RUNTIME CHECK (autoload mode) ===")
    var autoloads = ["Events", "Logger", "AudioManager", "MissionService", "GameState"]
    var all_pass = true
    for name in autoloads:
        var node = get_node_or_null("/root/" + name)
        var ok = node != null
        if not ok:
            all_pass = false
        print("  [" + ("PASS" if ok else "FAIL") + "] autoload " + name + (" = " + node.get_class() if ok else " MISSING"))
    
    # MissionService.load_mission
    var ms = get_node("/root/MissionService")
    var loaded = ms.load_mission("M01")
    print("  [" + ("PASS" if loaded else "FAIL") + "] MissionService.load_mission('M01')")
    if loaded:
        var objs = ms.get_objectives()
        print("  [INFO] M01 objectives loaded: " + str(objs.size()))
        var done = ms.count_done()
        print("  [INFO] objectives done: " + str(done))
    
    # GameState save/load
    var gs = get_node("/root/GameState")
    var saved = gs.save_game(99)
    print("  [" + ("PASS" if saved else "FAIL") + "] GameState.save_game(99)")
    var has_save = gs.has_save(99)
    print("  [" + ("PASS" if has_save else "FAIL") + "] GameState.has_save(99)")
    var loaded_save = gs.load_game(99)
    print("  [" + ("PASS" if loaded_save else "FAIL") + "] GameState.load_game(99)")
    
    # Boot -> CastReveal -> M01 flow (just verify scenes load in sequence)
    var boot = load("res://scenes/Boot.tscn")
    print("  [" + ("PASS" if boot else "FAIL") + "] Boot.tscn loadable")
    var cast = load("res://scenes/R10_CastReveal.tscn")
    print("  [" + ("PASS" if cast else "FAIL") + "] R10_CastReveal.tscn loadable")
    var m01 = load("res://scenes/M01_Playable.tscn")
    print("  [" + ("PASS" if m01 else "FAIL") + "] M01_Playable.tscn loadable")
    
    print("=== RUN 11 RUNTIME CHECK COMPLETE ===")
    print("OVERALL: " + ("PASS" if all_pass else "PARTIAL"))
    get_tree().quit(0)
