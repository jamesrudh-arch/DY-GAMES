extends Node

var _pass_count := 0
var _fail_count := 0
var _results := []

var _armory: Node

func _ready():
        print("=== RUN 16: ARMORY AND EQUIPMENT TEST ===")
        await get_tree().process_frame
        _armory = Node.new()
        _armory.set_script(load("res://scripts/ArmorySystem.gd"))
        add_child(_armory)
        await get_tree().process_frame
        await get_tree().process_frame

        await _test_inventory()
        await _test_weapon_categories()
        await _test_equip_holster()
        await _test_weapon_switching()
        await _test_ammo_system()
        await _test_reload()
        await _test_reload_interrupt()
        await _test_inspection()
        await _test_attachments()
        await _test_save_restore()
        await _test_weapon_restrictions()
        await _test_combat_integration()
        await _test_negative_controls()

        _print_results()
        get_tree().quit(0)

func _test_inventory():
        # Start with fists
        if _armory.owns("fists"):
                _pass("inventory_starts_fists", "Starts with fists")
        else:
                _fail("inventory_starts_fists", "No fists")

        # Acquire baton
        if _armory.acquire("baton"):
                _pass("acquire_baton", "Baton acquired")
        else:
                _fail("acquire_baton", "Failed to acquire")

        # Cannot acquire invalid weapon
        if not _armory.acquire("invalid_weapon"):
                _pass("reject_invalid", "Invalid weapon rejected")
        else:
                _fail("reject_invalid", "Invalid weapon accepted")

        # Cannot acquire duplicate
        if not _armory.acquire("fists"):
                _pass("reject_duplicate", "Duplicate rejected")
        else:
                _fail("reject_duplicate", "Duplicate accepted")

        # Inventory count
        if _armory.get_weapon_count() == 2:
                _pass("inventory_count", "2 weapons in inventory")
        else:
                _fail("inventory_count", "Wrong count: " + str(_armory.get_weapon_count()))

func _test_weapon_categories():
        var fists_info = _armory.get_weapon_info("fists")
        if fists_info.get("category") == 0:  # MELEE
                _pass("fists_melee", "Fists are MELEE")
        else:
                _fail("fists_melee", "Fists not MELEE")

        var pistol_info = _armory.get_weapon_info("pistol")
        if pistol_info.get("category") == 1:  # RANGED
                _pass("pistol_ranged", "Pistol is RANGED")
        else:
                _fail("pistol_ranged", "Pistol not RANGED")

func _test_equip_holster():
        # Equip baton
        if _armory.equip("baton"):
                _pass("equip_baton", "Baton equipped")
        else:
                _fail("equip_baton", "Failed to equip")

        if _armory.get_equipped() == "baton":
                _pass("equipped_is_baton", "Equipped is baton")
        else:
                _fail("equipped_is_baton", "Wrong equipped")

        # Holster
        _armory.holster()
        if _armory.is_holstered():
                _pass("holster_works", "Weapon holstered")
        else:
                _fail("holster_works", "Not holstered")

        # Unholster
        _armory.unholster()
        if not _armory.is_holstered():
                _pass("unholster_works", "Weapon unholstered")
        else:
                _fail("unholster_works", "Still holstered")

func _test_weapon_switching():
        _armory.acquire("pipe")
        _armory.acquire("knife")
        # Switch to pipe
        if _armory.switch_weapon("pipe"):
                _pass("switch_to_pipe", "Switched to pipe")
        else:
                _fail("switch_to_pipe", "Failed to switch")

        if _armory.get_equipped() == "pipe":
                _pass("equipped_is_pipe", "Equipped is pipe")
        else:
                _fail("equipped_is_pipe", "Wrong equipped")

        # Cycle weapon
        var before = _armory.get_equipped()
        _armory.cycle_weapon()
        var after = _armory.get_equipped()
        if before != after:
                _pass("cycle_weapon", "Cycled from " + before + " to " + after)
        else:
                _fail("cycle_weapon", "Did not cycle")

func _test_ammo_system():
        _armory.acquire("pistol")
        _armory.equip("pistol")
        var ammo = _armory.get_ammo("pistol")
        if ammo.get("current", 0) > 0:
                _pass("pistol_has_ammo", "Pistol has " + str(ammo["current"]) + " rounds")
        else:
                _fail("pistol_has_ammo", "No ammo")

        # Consume ammo
        var before = ammo["current"]
        if _armory.consume_ammo("pistol"):
                var after = _armory.get_ammo("pistol")["current"]
                if after == before - 1:
                        _pass("consume_ammo", "Ammo consumed: " + str(before) + " -> " + str(after))
                else:
                        _fail("consume_ammo", "Wrong ammo count")
        else:
                _fail("consume_ammo", "Failed to consume")

        # Add reserve ammo
        _armory.add_ammo("pistol", 30)
        var reserve = _armory.get_ammo("pistol")["reserve"]
        if reserve > 0:
                _pass("add_ammo", "Reserve ammo: " + str(reserve))
        else:
                _fail("add_ammo", "No reserve ammo")

func _test_reload():
        # Fire some rounds first
        _armory.consume_ammo("pistol")
        _armory.consume_ammo("pistol")
        var ammo_before = _armory.get_ammo("pistol")
        var current_before = ammo_before["current"]

        # Start reload
        if _armory.start_reload():
                _pass("reload_started", "Reload started")
        else:
                _fail("reload_started", "Failed to start reload")

        if _armory.is_reloading():
                _pass("is_reloading", "Is reloading")
        else:
                _fail("is_reloading", "Not reloading")

        # Wait for reload to complete
        await get_tree().create_timer(2.0).timeout

        if not _armory.is_reloading():
                _pass("reload_completed", "Reload completed")
        else:
                _fail("reload_completed", "Still reloading")

        var ammo_after = _armory.get_ammo("pistol")
        if ammo_after["current"] > current_before:
                _pass("ammo_refilled", "Ammo refilled: " + str(current_before) + " -> " + str(ammo_after["current"]))
        else:
                _fail("ammo_refilled", "Ammo not refilled")

func _test_reload_interrupt():
        _armory.consume_ammo("pistol")
        _armory.consume_ammo("pistol")
        _armory.start_reload()
        await get_tree().create_timer(0.3).timeout
        _armory.interrupt_reload()
        await get_tree().create_timer(0.3).timeout

        if not _armory.is_reloading():
                _pass("reload_interrupted", "Reload was interrupted")
        else:
                _fail("reload_interrupted", "Reload not interrupted")

func _test_inspection():
        _armory.toggle_inspect()
        if _armory.is_inspecting():
                _pass("inspect_on", "Inspect mode on")
        else:
                _fail("inspect_on", "Not inspecting")
        _armory.toggle_inspect()
        if not _armory.is_inspecting():
                _pass("inspect_off", "Inspect mode off")
        else:
                _fail("inspect_off", "Still inspecting")

func _test_attachments():
        if _armory.attach("pistol", "scope"):
                _pass("attach_scope", "Scope attached")
        else:
                _fail("attach_scope", "Failed to attach")
        var atts = _armory.get_attachments("pistol")
        if atts.has("scope"):
                _pass("has_scope", "Pistol has scope attachment")
        else:
                _fail("has_scope", "No scope")

func _test_save_restore():
        _armory.acquire("knife")
        _armory.equip("knife")
        var saved = _armory.save_state()

        # Create new armory and restore
        var new_armory = Node.new()
        new_armory.set_script(load("res://scripts/ArmorySystem.gd"))
        add_child(new_armory)
        await get_tree().process_frame
        new_armory.load_state(saved)

        if new_armory.get_equipped() == "knife":
                _pass("restore_equipped", "Equipped restored: " + new_armory.get_equipped())
        else:
                _fail("restore_equipped", "Wrong equipped: " + new_armory.get_equipped())

        if new_armory.owns("baton"):
                _pass("restore_inventory", "Inventory restored")
        else:
                _fail("restore_inventory", "Inventory not restored")

        new_armory.queue_free()
        await get_tree().process_frame

func _test_weapon_restrictions():
        # Fists should be unlocked by default
        var fists = _armory.get_weapon_info("fists")
        if fists.get("unlocked", false):
                _pass("fists_unlocked", "Fists unlocked by default")
        else:
                _fail("fists_unlocked", "Fists not unlocked")

        # Baton should not be unlocked initially (must acquire)
        var baton = _armory.get_weapon_info("baton")
        if not baton.get("unlocked", false):
                _pass("baton_locked", "Baton not unlocked initially")
        else:
                _fail("baton_locked", "Baton should be locked")

func _test_combat_integration():
        # Check that weapon disciplines match combat system
        var baton_info = _armory.get_weapon_info("baton")
        if baton_info.get("discipline") == "WEAPON":
                _pass("baton_weapon_discipline", "Baton uses WEAPON discipline")
        else:
                _fail("baton_weapon_discipline", "Wrong discipline")

        var fists_info = _armory.get_weapon_info("fists")
        if fists_info.get("discipline") == "BRAWLER":
                _pass("fists_brawler_discipline", "Fists use BRAWLER discipline")
        else:
                _fail("fists_brawler_discipline", "Wrong discipline")

        # Melee weapons can always "fire"
        if _armory.can_fire("baton"):
                _pass("melee_can_fire", "Melee weapon can fire")
        else:
                _fail("melee_can_fire", "Melee cannot fire")

func _test_negative_controls():
        # Cannot equip weapon not in inventory
        # First, create fresh armory for clean test
        var fresh = Node.new()
        fresh.set_script(load("res://scripts/ArmorySystem.gd"))
        add_child(fresh)
        await get_tree().process_frame

        if not fresh.equip("baton"):
                _pass("reject_not_owned", "Cannot equip unowned weapon")
        else:
                _fail("reject_not_owned", "Equipped unowned weapon")

        # Cannot fire empty ranged weapon
        fresh.acquire("pistol")
        fresh.equip("pistol")
        # Drain all ammo (both current and reserve)
        var ammo = fresh.get_ammo("pistol")
        for i in range(ammo["current"]):
                fresh.consume_ammo("pistol")
        # Also drain reserve by setting it to 0
        fresh._ammo["pistol"]["reserve"] = 0
        if not fresh.can_fire("pistol"):
                _pass("empty_cannot_fire", "Empty weapon cannot fire")
        else:
                _fail("empty_cannot_fire", "Empty weapon can fire")

        # Cannot reload without reserve
        if not fresh.start_reload():
                _pass("no_reserve_no_reload", "Cannot reload without reserve")
        else:
                _fail("no_reserve_no_reload", "Reloaded without reserve")

        fresh.queue_free()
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
        print("\n=== RUN 16 TEST SUMMARY ===")
        print("PASS: " + str(_pass_count) + "/" + str(_pass_count + _fail_count))
        print("FAIL: " + str(_fail_count) + "/" + str(_pass_count + _fail_count))
        print("OVERALL: " + ("PASS" if _fail_count == 0 else "FAIL"))
        DirAccess.make_dir_recursive_absolute("res://evidence/run-016/testing/")
        var f = FileAccess.open("res://evidence/run-016/testing/run16_test.log", FileAccess.WRITE)
        if f:
                for r in _results:
                        f.store_line(r)
                f.store_line("")
                f.store_line("PASS: " + str(_pass_count) + "/" + str(_pass_count + _fail_count))
                f.store_line("FAIL: " + str(_fail_count) + "/" + str(_pass_count + _fail_count))
                f.store_line("OVERALL: " + ("PASS" if _fail_count == 0 else "FAIL"))
                f.close()
                print("Report saved to evidence/run-016/testing/run16_test.log")
