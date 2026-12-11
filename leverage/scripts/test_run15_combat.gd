extends Node

var _pass_count := 0
var _fail_count := 0
var _results := []

func _ready():
        print("=== RUN 15: COMBAT AND STEALTH TEST ===")
        await get_tree().process_frame
        await _test_combat_system()
        await _test_stealth_states()
        await _test_leverage_strikes()
        await _test_cornered_fury()
        await _test_enemy_ai()
        await _test_hit_reactions()
        await _test_counter_system()
        await _test_takedown()
        _print_results()
        get_tree().quit(0)

func _test_combat_system():
        var cs = Node.new()
        cs.set_script(load("res://scripts/CombatSystem.gd"))
        add_child(cs)
        await get_tree().process_frame

        if cs.get_health() > 0:
                _pass("combat_system_loads", "CombatSystem health=" + str(cs.get_health()))
        else:
                _fail("combat_system_loads", "No health")

        if LEVERAGE_STRIKES_COUNT(cs) >= 3:
                _pass("leverage_strikes_defined", "3 Leverage Strikes defined")
        else:
                _fail("leverage_strikes_defined", "Not enough strikes")

        cs.queue_free()
        await get_tree().process_frame

func LEVERAGE_STRIKES_COUNT(cs) -> int:
        # Access the LEVERAGE_STRIKES const
        var script = cs.get_script()
        if script:
                var ls = script.get_script_constant_map().get("LEVERAGE_STRIKES", {})
                return ls.size() if typeof(ls) == TYPE_DICTIONARY else 0
        return 0

func _test_stealth_states():
        var cs = Node.new()
        cs.set_script(load("res://scripts/CombatSystem.gd"))
        add_child(cs)
        await get_tree().process_frame

        cs.set_stealth_state(2)  # HIDDEN
        if cs.get_stealth_state() == 2:
                _pass("stealth_hidden", "Stealth state HIDDEN set")
        else:
                _fail("stealth_hidden", "Stealth state not set")

        if cs.can_takedown():
                _pass("can_takedown_hidden", "Can takedown when hidden")
        else:
                _fail("can_takedown_hidden", "Cannot takedown when hidden")

        cs.add_noise(0.8)
        if cs.get_noise_level() > 0.7:
                _pass("noise_level", "Noise level tracked: " + str(cs.get_noise_level()))
        else:
                _fail("noise_level", "Noise not tracked")

        cs.queue_free()
        await get_tree().process_frame

func _test_leverage_strikes():
        var cs = Node.new()
        cs.set_script(load("res://scripts/CombatSystem.gd"))
        add_child(cs)
        await get_tree().process_frame

        # Set full stamina
        cs.set_stamina(100.0, 100.0)

        # Test debt_collector requires cornered_fury (should fail)
        if not cs.can_leverage_strike("debt_collector"):
                _pass("strike_requires_fury", "debt_collector requires cornered_fury")
        else:
                _fail("strike_requires_fury", "Should require cornered_fury")

        # Test ledger_keeper requires full stamina (should pass)
        if cs.can_leverage_strike("ledger_keeper"):
                _pass("strike_full_stamina", "ledger_keeper available with full stamina")
        else:
                _fail("strike_full_stamina", "Should be available")

        cs.queue_free()
        await get_tree().process_frame

func _test_cornered_fury():
        var cs = Node.new()
        cs.set_script(load("res://scripts/CombatSystem.gd"))
        add_child(cs)
        await get_tree().process_frame

        # Set health below threshold
        cs.set_health(20.0, 100.0)  # 20% < 25% threshold
        await get_tree().process_frame
        await get_tree().process_frame

        if cs.is_cornered_fury_active():
                _pass("fury_activates", "Cornered Fury activates at low health")
        else:
                _fail("fury_activates", "Cornered Fury did not activate")

        if cs.get_damage_multiplier() > 1.0:
                _pass("fury_damage_mult", "Damage multiplier: " + str(cs.get_damage_multiplier()))
        else:
                _fail("fury_damage_mult", "No damage multiplier")

        cs.queue_free()
        await get_tree().process_frame

func _test_enemy_ai():
        var enemy = Node3D.new()
        enemy.set_script(load("res://scripts/EnemyAI.gd"))
        enemy.name = "TestEnemy"
        add_child(enemy)
        await get_tree().process_frame

        if enemy.get_health() > 0:
                _pass("enemy_loads", "EnemyAI hp=" + str(enemy.get_health()))
        else:
                _fail("enemy_loads", "No health")

        if enemy.get_state() == 1:  # PATROL
                _pass("enemy_patrol", "Enemy starts in PATROL")
        else:
                _fail("enemy_patrol", "Not in PATROL")

        # Test damage
        enemy.take_damage(20.0)
        if enemy.get_health() < 50.0:
                _pass("enemy_takes_damage", "Enemy took damage, hp=" + str(enemy.get_health()))
        else:
                _fail("enemy_takes_damage", "No damage taken")

        enemy.queue_free()
        await get_tree().process_frame

func _test_hit_reactions():
        var enemy = Node3D.new()
        enemy.set_script(load("res://scripts/EnemyAI.gd"))
        enemy.name = "HitTestEnemy"
        add_child(enemy)
        await get_tree().process_frame

        # Light hit -> stagger
        enemy.take_damage(10.0)
        await get_tree().process_frame  # let state settle
        if enemy.get_state() == 6:  # STAGGER
                _pass("hit_stagger", "Light hit causes stagger")
        else:
                _fail("hit_stagger", "No stagger, state=" + str(enemy.get_state()))

        # Wait for stagger to fully end
        await get_tree().create_timer(1.0).timeout

        # Heavy hit -> knockdown
        enemy.take_damage(35.0)
        if enemy.get_state() == 7:  # KNOCKDOWN
                _pass("hit_knockdown", "Heavy hit causes knockdown")
        else:
                _fail("hit_knockdown", "No knockdown, state=" + str(enemy.get_state()))

        enemy.queue_free()
        await get_tree().process_frame

func _test_counter_system():
        var cs = Node.new()
        cs.set_script(load("res://scripts/CombatSystem.gd"))
        add_child(cs)
        await get_tree().process_frame

        # Counter window: during enemy STARTUP (state 1)
        if cs.can_counter(1):
                _pass("counter_window", "Counter available during STARTUP")
        else:
                _fail("counter_window", "Counter not available")

        if not cs.can_counter(0):
                _pass("counter_no_free", "Cannot counter during FREE")
        else:
                _fail("counter_no_free", "Should not counter during FREE")

        cs.queue_free()
        await get_tree().process_frame

func _test_takedown():
        var cs = Node.new()
        cs.set_script(load("res://scripts/CombatSystem.gd"))
        add_child(cs)
        await get_tree().process_frame

        # Create a fake enemy
        var enemy = Node3D.new()
        enemy.set_script(load("res://scripts/EnemyAI.gd"))
        enemy.name = "TakedownTarget"
        add_child(enemy)
        await get_tree().process_frame

        # Set stealth to HIDDEN
        cs.set_stealth_state(2)  # HIDDEN

        if cs.can_takedown():
                _pass("takedown_available", "Takedown available when hidden")
        else:
                _fail("takedown_available", "Takedown not available")

        var result = await cs.perform_takedown(enemy)
        if result:
                _pass("takedown_performed", "Takedown performed successfully")
        else:
                _fail("takedown_performed", "Takedown failed")

        cs.queue_free()
        enemy.queue_free()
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
        print("\n=== RUN 15 TEST SUMMARY ===")
        print("PASS: " + str(_pass_count) + "/" + str(_pass_count + _fail_count))
        print("FAIL: " + str(_fail_count) + "/" + str(_pass_count + _fail_count))
        print("OVERALL: " + ("PASS" if _fail_count == 0 else "FAIL"))
        DirAccess.make_dir_recursive_absolute("res://evidence/run-015/testing/")
        var f = FileAccess.open("res://evidence/run-015/testing/run15_test.log", FileAccess.WRITE)
        if f:
                for r in _results:
                        f.store_line(r)
                f.store_line("")
                f.store_line("PASS: " + str(_pass_count) + "/" + str(_pass_count + _fail_count))
                f.store_line("FAIL: " + str(_fail_count) + "/" + str(_pass_count + _fail_count))
                f.store_line("OVERALL: " + ("PASS" if _fail_count == 0 else "FAIL"))
                f.close()
                print("Report saved to evidence/run-015/testing/run15_test.log")
