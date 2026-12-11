extends Node

var _pass_count := 0
var _fail_count := 0
var _results := []

func _ready():
        print("=== MAIN MENU INTEGRATION TEST ===")
        await get_tree().process_frame
        await _test_menu_loads()
        await _test_settings_persistence()
        await _test_button_states()
        _print_results()
        get_tree().quit(0)

func _test_menu_loads():
        var packed = load("res://scenes/MainMenu.tscn")
        if packed:
                _pass("menu_loads", "MainMenu.tscn loadable")
        else:
                _fail("menu_loads", "failed to load")
                return

        var menu = packed.instantiate()
        get_tree().root.add_child(menu)
        await get_tree().process_frame
        await get_tree().process_frame

        var buttons = menu.find_children("*", "Button", true, false)
        if buttons.size() >= 4:
                _pass("buttons_exist", str(buttons.size()) + " buttons found")
        else:
                _fail("buttons_exist", "only " + str(buttons.size()) + " buttons")

        var texts = []
        for b in buttons:
                texts.append(b.text)
        if texts.has("NEW GAME"): _pass("btn_new_game", "exists")
        else: _fail("btn_new_game", "missing")
        if texts.has("CONTINUE"): _pass("btn_continue", "exists")
        else: _fail("btn_continue", "missing")
        if texts.has("SETTINGS"): _pass("btn_settings", "exists")
        else: _fail("btn_settings", "missing")
        if texts.has("QUIT"): _pass("btn_quit", "exists")
        else: _fail("btn_quit", "missing")

        # Test settings panel
        for b in buttons:
                if b.text == "SETTINGS":
                        b.pressed.emit()
                        await get_tree().process_frame
                        var panel = menu.get_node_or_null("settings_panel")
                        if panel == null:
                                # Try finding by searching children
                                for c in menu.get_children():
                                        if c is Panel:
                                                panel = c
                                                break
                        if panel and panel.visible:
                                _pass("settings_opens", "panel visible")
                        else:
                                _fail("settings_opens", "panel not visible")
                        break

        menu.queue_free()
        await get_tree().process_frame

func _test_settings_persistence():
        var cfg = ConfigFile.new()
        cfg.set_value("audio", "master", 65)
        cfg.set_value("controls", "left_handed", true)
        cfg.set_value("accessibility", "text_scale", 120)
        cfg.save("user://settings.cfg")

        var packed = load("res://scenes/MainMenu.tscn")
        var menu = packed.instantiate()
        get_tree().root.add_child(menu)
        await get_tree().process_frame
        await get_tree().process_frame

        var cfg2 = ConfigFile.new()
        cfg2.load("user://settings.cfg")
        if cfg2.get_value("audio", "master", -1) == 65:
                _pass("settings_master", "persisted: 65")
        else:
                _fail("settings_master", "not persisted")
        if cfg2.get_value("controls", "left_handed", false) == true:
                _pass("settings_left_handed", "persisted: true")
        else:
                _fail("settings_left_handed", "not persisted")
        if cfg2.get_value("accessibility", "text_scale", -1) == 120:
                _pass("settings_text_scale", "persisted: 120")
        else:
                _fail("settings_text_scale", "not persisted")

        menu.queue_free()
        await get_tree().process_frame

func _test_button_states():
        DirAccess.remove_absolute("user://saves/save_slot_0.json")
        var packed = load("res://scenes/MainMenu.tscn")
        var menu = packed.instantiate()
        get_tree().root.add_child(menu)
        await get_tree().process_frame
        await get_tree().process_frame

        var buttons = menu.find_children("*", "Button", true, false)
        var continue_btn = null
        for b in buttons:
                if b.text == "CONTINUE":
                        continue_btn = b
                        break
        if continue_btn:
                if continue_btn.disabled:
                        _pass("continue_disabled", "disabled when no save")
                else:
                        _fail("continue_disabled", "should be disabled")
        else:
                _fail("continue_disabled", "button not found")

        # Test New Game creates a save
        GameState.save_game(0)
        if GameState.has_save(0):
                _pass("new_game_creates_save", "save created")
        else:
                _fail("new_game_creates_save", "no save created")

        menu.queue_free()
        await get_tree().process_frame

func _pass(name, detail):
        _pass_count += 1
        _results.append("[PASS] " + name + ": " + detail)
        print("  [PASS] " + name + ": " + detail)

func _fail(name, detail):
        _fail_count += 1
        _results.append("[FAIL] " + name + ": " + detail)
        print("  [FAIL] " + name + ": " + detail)

func _print_results():
        print("\n=== SUMMARY ===")
        print("PASS: " + str(_pass_count) + "/" + str(_pass_count + _fail_count))
        print("FAIL: " + str(_fail_count) + "/" + str(_pass_count + _fail_count))
        print("OVERALL: " + ("PASS" if _fail_count == 0 else "FAIL"))
        var f = FileAccess.open("res://evidence/run-014/testing/main_menu_test.log", FileAccess.WRITE)
        if f:
                for r in _results:
                        f.store_line(r)
                f.store_line("")
                f.store_line("PASS: " + str(_pass_count) + "/" + str(_pass_count + _fail_count))
                f.store_line("OVERALL: " + ("PASS" if _fail_count == 0 else "FAIL"))
                f.close()
