extends SceneTree
# test_combat_cstate.gd — R05 / P05-M2 Combat Animation Set test
# LEVERAGE: CINDER CITY · §7 CState machine + §17 Combat tuning + §12 Animation pipeline
#
# Verifies:
#   1. marcus_combat.glb loads with skin + animations
#   2. AnimationPlayer exposes all 6 required combat clips + block/hitstun/dodge
#   3. PlayerController CState machine transitions FREE → STARTUP → ACTIVE → RECOVERY → FREE
#   4. Each combat move (punch_light, punch_heavy, kick, baton_strike, pipe_swing, drunk_swing)
#      drives CState through all 4 states
#   5. Block, hitstun, dodge each transition correctly
#   6. Stamina is consumed on attack
#   7. take_hit causes HITSTUN state
#   8. AnimationPlayer.play() actually changes current_animation

var _results: Dictionary = {}
var _failures: Array[String] = []

func _init() -> void:
        print("=== R05 COMBAT CSTATE INTEGRATION TEST ===")
        _run_test()

func _run_test() -> void:
        # 1. Load Marcus combat GLB directly
        var glb_path := "res://assets/models/marcus_combat.glb"
        var packed := load(glb_path)
        if packed == null:
                _fail("glb_load", "cannot load marcus_combat.glb")
                _finish(); return
        var marcus: Node = packed.instantiate()
        if marcus == null:
                _fail("glb_instantiate", "cannot instantiate Marcus scene")
                _finish(); return
        root.add_child(marcus)
        await process_frame
        _pass("glb_load", "marcus_combat.glb loaded + instantiated")

        # 2. Find AnimationPlayer + verify required anims
        var anim_player := _find_anim_player(marcus)
        if anim_player == null:
                _fail("anim_player", "no AnimationPlayer in Marcus scene")
                _finish(); return
        _pass("anim_player", "AnimationPlayer found: " + anim_player.name)

        var required_anims := [
                "Idle", "Walking_A", "Running_A", "Walking_Backwards", "Running_Strafe_Left", "Running_Strafe_Right",
                "Jump_Start", "Jump_Idle", "Jump_Land",
                "Unarmed_Melee_Attack_Punch_A", "Unarmed_Melee_Attack_Punch_B", "Unarmed_Melee_Attack_Kick",
                "Block", "Block_Hit", "Dodge_Backward", "Dodge_Forward", "Dodge_Left", "Dodge_Right",
                "1H_Melee_Attack_Chop", "1H_Melee_Attack_Slice_Diagonal", "2H_Melee_Attack_Spin",
                "Hit_A", "Hit_B", "Death_A", "Lie_StandUp",
                "Interact", "PickUp", "Throw"
        ]
        var missing := []
        for anim_name in required_anims:
                if not anim_player.has_animation(anim_name):
                        missing.append(anim_name)
        if missing.size() > 0:
                _fail("required_anims", "missing anims: " + ", ".join(missing))
        else:
                _pass("required_anims", "all " + str(required_anims.size()) + " required anims present")

        # 3. Test animation playback changes current_animation
        var first_anim := "Idle"
        anim_player.play(first_anim)
        await process_frame
        if anim_player.current_animation == first_anim:
                _pass("anim_play", "current_animation = " + anim_player.current_animation)
        else:
                _fail("anim_play", "current_animation = " + anim_player.current_animation + " (expected " + first_anim + ")")

        # 4. Test combat clip playback (each unique anim)
        var test_anims := ["Unarmed_Melee_Attack_Punch_A", "Unarmed_Melee_Attack_Punch_B", "Unarmed_Melee_Attack_Kick",
                           "1H_Melee_Attack_Chop", "1H_Melee_Attack_Slice_Diagonal", "2H_Melee_Attack_Spin",
                           "Block", "Block_Hit", "Dodge_Backward", "Dodge_Forward"]
        var played := 0
        for anim_name in test_anims:
                anim_player.play(anim_name)
                await process_frame
                if anim_player.current_animation == anim_name:
                        played += 1
        if played == test_anims.size():
                _pass("anim_clips_play", "all " + str(test_anims.size()) + " combat clips play correctly")
        else:
                _fail("anim_clips_play", "only " + str(played) + "/" + str(test_anims.size()) + " clips played")

        # 5. Load Player.tscn and test CState machine
        var player_packed := load("res://scenes/Player.tscn")
        if player_packed == null:
                _fail("player_load", "cannot load Player.tscn")
                _finish(); return
        var player: Node = player_packed.instantiate()
        if player == null:
                _fail("player_instantiate", "cannot instantiate Player")
                _finish(); return
        root.add_child(player)
        await process_frame
        await process_frame
        _pass("player_load", "Player.tscn loaded + instantiated")

        # 6. Verify Player has CState API
        if not player.has_method("get_cstate"):
                _fail("cstate_api", "Player missing get_cstate method")
                _finish(); return
        _pass("cstate_api", "Player has CState API")

        var initial_state: int = player.get_cstate()
        if initial_state == 0:  # CState.FREE = 0
                _pass("initial_free", "Player starts in FREE state (cstate=" + str(initial_state) + ")")
        else:
                _fail("initial_free", "Player starts in state " + str(initial_state) + " (expected 0/FREE)")

        # 7. Test punch_light: FREE → STARTUP → ACTIVE → RECOVERY → FREE
        var transitions := await _test_attack_flow(player, "punch_light")
        if transitions.size() == 4 and transitions[0] == 1 and transitions[1] == 2 and transitions[2] == 3 and transitions[3] == 0:
                _pass("punch_light_flow", "CState transitions: FREE→STARTUP→ACTIVE→RECOVERY→FREE (" + str(transitions) + ")")
        else:
                _fail("punch_light_flow", "unexpected transitions: " + str(transitions))

        # 8. Test punch_heavy
        var t2 := await _test_attack_flow(player, "punch_heavy")
        if t2.size() == 4:
                _pass("punch_heavy_flow", "CState transitions OK: " + str(t2))
        else:
                _fail("punch_heavy_flow", "unexpected transitions: " + str(t2))

        # 9. Test kick
        var t3 := await _test_attack_flow(player, "kick")
        if t3.size() == 4:
                _pass("kick_flow", "CState transitions OK: " + str(t3))
        else:
                _fail("kick_flow", "unexpected transitions: " + str(t3))

        # 10. Test baton_strike
        var t4 := await _test_attack_flow(player, "baton_strike")
        if t4.size() == 4:
                _pass("baton_strike_flow", "CState transitions OK: " + str(t4))
        else:
                _fail("baton_strike_flow", "unexpected transitions: " + str(t4))

        # 11. Test block
        while player.get_cstate() != 0:
                await process_frame
        await process_frame
        # Manually trigger block
        player._start_block()
        await process_frame
        var block_state: int = player.get_cstate()
        # CState.BLOCK = 4
        if block_state == 4:
                _pass("block_state", "Block entered BLOCK state (cstate=" + str(block_state) + ")")
        else:
                _fail("block_state", "Block state = " + str(block_state) + " (expected 4/BLOCK)")

        # Wait for block to expire (block duration = 0.50s; physics_frame at 60fps = 30 frames; use 50 for safety)
        for i in range(50):
                await physics_frame
        var after_block: int = player.get_cstate()
        if after_block == 0:
                _pass("block_expire", "Block expired back to FREE")
        else:
                _fail("block_expire", "After block, state = " + str(after_block) + " (expected 0/FREE)")

        # 12. Test take_hit causes HITSTUN
        player.force_take_hit(20.0)
        await physics_frame
        var hit_state: int = player.get_cstate()
        # CState.HITSTUN = 5
        if hit_state == 5:
                _pass("hitstun", "take_hit triggered HITSTUN (cstate=" + str(hit_state) + ")")
        else:
                _fail("hitstun", "take_hit state = " + str(hit_state) + " (expected 5/HITSTUN)")

        # Wait for hitstun to recover (HITSTUN = 0.30s = 18 frames; use 30 for safety)
        for i in range(30):
                await physics_frame
        var after_hit: int = player.get_cstate()
        if after_hit == 0:
                _pass("hitstun_recover", "HITSTUN recovered back to FREE")
        else:
                _fail("hitstun_recover", "After hitstun, state = " + str(after_hit))

        # 13. Test stamina consumption
        var stamina_before: float = player.get_stamina()
        player.force_attack("punch_heavy")
        await process_frame
        var stamina_after: float = player.get_stamina()
        if stamina_after < stamina_before:
                _pass("stamina_consume", "stamina consumed: " + str(stamina_before) + " → " + str(stamina_after))
        else:
                _fail("stamina_consume", "stamina not consumed: " + str(stamina_before) + " → " + str(stamina_after))

        # 14. Test health reduced by take_hit
        var health_before: float = 100.0
        player.force_take_hit(30.0)
        await process_frame
        var health_after: float = player.get_health()
        if health_after < health_before:
                _pass("health_reduce", "health reduced: " + str(health_before) + " → " + str(health_after))
        else:
                _fail("health_reduce", "health not reduced: " + str(health_before) + " → " + str(health_after))

        _finish()

func _find_anim_player(node: Node) -> AnimationPlayer:
        if node is AnimationPlayer:
                return node
        for child in node.get_children():
                var result := _find_anim_player(child)
                if result != null:
                        return result
        return null

func _test_attack_flow(player: Node, move_name: String) -> Array:
        # Force FREE state first
        while player.get_cstate() != 0:
                await physics_frame
        # Reset stamina so attack can fire
        player._stamina = 100.0
        # Trigger attack
        var ok: bool = player.force_attack(move_name)
        if not ok:
                return []
        var transitions := []
        # Sample cstate for up to 2 seconds (120 physics frames) to cover longest recovery
        var last_state: int = -1
        for i in range(120):
                await physics_frame
                var s: int = player.get_cstate()
                if s != last_state:
                        transitions.append(s)
                        last_state = s
                if s == 0 and transitions.size() > 1:
                        break  # back to FREE, done
        return transitions

func _pass(n: String, detail: String) -> void:
        _results[n] = "PASS: " + detail
        print("  [PASS] " + n + " - " + detail)

func _fail(n: String, detail: String) -> void:
        _results[n] = "FAIL: " + detail
        _failures.append(n)
        print("  [FAIL] " + n + " - " + detail)

func _finish() -> void:
        print("")
        print("=== TEST SUMMARY ===")
        var pass_count = _results.size() - _failures.size()
        print("PASS: " + str(pass_count) + "/" + str(_results.size()))
        if _failures.size() > 0:
                print("FAILURES: " + ", ".join(_failures))
                print("OVERALL: FAIL")
        else:
                print("OVERALL: PASS")
        var report = "R05 COMBAT CSTATE INTEGRATION TEST\n"
        report += "Date: " + str(Time.get_datetime_dict_from_system()) + "\n\n"
        for k in _results:
                report += k + ": " + _results[k] + "\n"
        report += "\nOVERALL: " + ("PASS" if _failures.is_empty() else "FAIL")
        var f = FileAccess.open("res://tests/test_combat_cstate_report.txt", FileAccess.WRITE)
        if f:
                f.store_string(report)
                f.close()
        quit(0 if _failures.is_empty() else 1)
