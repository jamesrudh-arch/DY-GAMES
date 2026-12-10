# RegressionTests.gd — headless automated regression suite (autoload runner)
# LEVERAGE: CINDER CITY · V10.3 P03-M7
#
# Registered as a project autoload so all service autoloads are available.
# Runs on _ready when the project is launched with --headless and the
# RUN_REGRESSION env/feature flag set, then quits with the test exit code.
#
# Run:    godot --headless --path <project> -- --run-regression
#   (the bare `--` arg is detected in _ready to gate execution so the suite
#    does not run during normal gameplay.)
#
# Each test asserts the actual service behaviour (not mocks). Deterministic-logic
# layer per V10 §13; complements — never replaces — interactive/visual/audio tests.
extends Node

var _passed: int = 0
var _failed: int = 0
var _results: Array = []
var _test_failed: bool = false
var _test_msg: String = ""

func _ready() -> void:
        # Only run when invoked explicitly via the command-line sentinel.
        # In Godot 4.7 args after `--` go to get_cmdline_user_args().
        var run := false
        for a in OS.get_cmdline_args() + OS.get_cmdline_user_args():
                if a == "--run-regression":
                        run = true
        if not run:
                queue_free()   # do nothing during normal game launch
                return
        print("=== LEVERAGE regression suite start ===")
        _run("save_blank_and_commit", _test_save_blank_and_commit)
        _run("save_migration_rev0_to_1", _test_save_migration)
        _run("save_integrity_check", _test_save_integrity)
        _run("mission_validator_m01_ok", _test_mission_validator_ok)
        _run("mission_validator_m02_ok", _test_mission_validator_m02_ok)
        _run("mission_validator_m03_ok", _test_mission_validator_m03_ok)
        _run("mission_validator_m04_ok", _test_mission_validator_m04_ok)
        _run("mission_validator_m05_ok", _test_mission_validator_m05_ok)
        _run("mission_validator_m06_ok", _test_mission_validator_m06_ok)
        _run("mission_validator_m07_ok", _test_mission_validator_m07_ok)
        _run("mission_validator_m08_ok", _test_mission_validator_m08_ok)
        _run("mission_validator_m09_m16_ok", _test_mission_validator_m09_m16_ok)
        _run("mission_validator_m17_m24_ok", _test_mission_validator_m17_m24_ok)
        _run("mission_validator_m25_m32_ok", _test_mission_validator_m25_m32_ok)
        _run("mission_validator_m33_m40_ok", _test_mission_validator_m33_m40_ok)
        _run("mission_validator_m41_m48_ok", _test_mission_validator_m41_m48_ok)
        _run("mission_validator_rejects_no_entry", _test_mission_validator_rejects)
        _run("mission_state_machine_complete", _test_mission_state_machine)
        _run("mission_m02_state_machine", _test_m02_state_machine)
        _run("mission_m03_state_machine", _test_m03_state_machine)
        _run("mission_m04_state_machine", _test_m04_state_machine)
        _run("mission_m05_state_machine", _test_m05_state_machine)
        _run("mission_m06_state_machine", _test_m06_state_machine)
        _run("mission_m07_state_machine", _test_m07_state_machine)
        _run("mission_m08_state_machine", _test_m08_state_machine)
        _run("mission_m09_m16_state_machine", _test_m09_m16_state_machine)
        _run("mission_m17_m24_state_machine", _test_m17_m24_state_machine)
        _run("mission_m25_m32_state_machine", _test_m25_m32_state_machine)
        _run("mission_m33_m40_state_machine", _test_m33_m40_state_machine)
        _run("mission_m41_m48_state_machine", _test_m41_m48_state_machine)
        _run("campaign_full_walkthrough", _test_campaign_full_walkthrough)
        _run("heat_incident_distinct_deltas", _test_heat_distinct)
        _run("openline_trust_gating", _test_openline_trust)
        _run("ledger_debt_token", _test_ledger_token)
        _write_xml()
        print("=== %d passed, %d failed ===" % [_passed, _failed])
        get_tree().quit(1 if _failed > 0 else 0)

func _run(name: String, fn: Callable) -> void:
        print("RUN  " + name)
        # reset save to blank for deterministic tests
        SaveService.set_state(SaveService.blank_state())
        SaveService.commit("__test__")
        LedgerService._load_from_save()
        HeatService._load_from_save()
        OpenLine._load_from_save()
        MissionService._load_progress_from_save()
        _test_failed = false
        _test_msg = ""
        fn.call()
        if _test_failed:
                _failed += 1
                _results.append({"name": name, "status": "FAIL", "msg": _test_msg})
                print("  FAIL: " + _test_msg)
        else:
                _passed += 1
                _results.append({"name": name, "status": "PASS", "msg": ""})
                print("  PASS")

func _assert(cond: bool, msg: String = "assertion failed") -> void:
        if not cond:
                _test_failed = true
                _test_msg = msg
                push_error("ASSERT FAIL: " + msg)

# ---- SaveService ----
func _test_save_blank_and_commit() -> void:
        var s := SaveService.blank_state()
        _assert(s.has("schema_rev"), "blank state missing schema_rev")
        _assert(s.has("campaign"), "blank state missing campaign")
        _assert(s["heat"].size() == 6, "heat should have 6 districts")
        _assert(s["bosses_defeated"] is Array, "bosses_defeated not array")
        var ok := SaveService.commit("__test__")
        _assert(ok, "commit returned false")
        var ic := SaveService.integrity_check("__test__")
        _assert(ic["valid"] == true, "integrity_check not valid after commit")
        _assert(ic["schema_rev"] == SaveService.SCHEMA_REV, "schema rev mismatch")

func _test_save_migration() -> void:
        var old := SaveService.blank_state()
        old["schema_rev"] = 0
        old["heat"] = {"ASHFIELD": 5}
        var migrated: Dictionary = SaveService._migrate(old.duplicate(true))
        _assert(migrated["schema_rev"] == SaveService.SCHEMA_REV, "migration did not bump rev")
        _assert(migrated["heat"].size() == 6, "migration did not add missing districts")

func _test_save_integrity() -> void:
        var ic := SaveService.integrity_check("__test__")
        _assert(ic["exists"] == true, "test save should exist")
        _assert(ic["valid"] == true, "test save should be valid")

# ---- MissionService ----
func _test_mission_validator_ok() -> void:
        var f := FileAccess.open("res://data/missions/M01.json", FileAccess.READ)
        var d: Variant = JSON.parse_string(f.get_as_text())
        f.close()
        _assert(MissionService.validate(d) == OK, "M01 should validate OK")

func _test_mission_validator_m02_ok() -> void:
        var f := FileAccess.open("res://data/missions/M02.json", FileAccess.READ)
        var d: Variant = JSON.parse_string(f.get_as_text())
        f.close()
        _assert(d != null, "M02.json could not be parsed")
        _assert(MissionService.validate(d) == OK, "M02 should validate OK")
        # also assert M02 has the branch key spec requires
        var dd: Dictionary = d
        _assert(dd.has("branch"), "M02 missing branch block")
        _assert(dd["branch"].has("key") and dd["branch"]["key"] == "m02_intervention", "M02 branch key mismatch")
        _assert(dd.has("persistent_consequence"), "M02 missing persistent_consequence")

func _test_mission_validator_m03_ok() -> void:
        var f := FileAccess.open("res://data/missions/M03.json", FileAccess.READ)
        var d: Variant = JSON.parse_string(f.get_as_text())
        f.close()
        _assert(d != null, "M03.json could not be parsed")
        _assert(MissionService.validate(d) == OK, "M03 should validate OK")
        var dd: Dictionary = d
        _assert(dd.has("branch") and dd["branch"]["key"] == "m03_share_with_switch", "M03 branch key mismatch")
        _assert(dd["gameplay_tags"].has("blue_ledger_link"), "M03 should tag blue_ledger_link")

func _test_mission_validator_m04_ok() -> void:
        var f := FileAccess.open("res://data/missions/M04.json", FileAccess.READ)
        var d: Variant = JSON.parse_string(f.get_as_text())
        f.close()
        _assert(d != null, "M04.json could not be parsed")
        _assert(MissionService.validate(d) == OK, "M04 should validate OK")
        var dd: Dictionary = d
        _assert(dd["branch"]["key"] == "m04_escort_or_hidden", "M04 branch key mismatch")
        # M04 has two parallel route objectives both feeding into safehouse_arrival — verify the graph
        var obj_ids: Array = []
        for o in dd["objectives"]: obj_ids.append(o["id"])
        _assert(obj_ids.has("obj_route_escort") and obj_ids.has("obj_route_hidden"), "M04 missing route objectives")
        _assert(obj_ids.has("obj_safehouse_arrival"), "M04 missing safehouse_arrival")

func _test_mission_validator_m05_ok() -> void:
        var f := FileAccess.open("res://data/missions/M05.json", FileAccess.READ)
        var d: Variant = JSON.parse_string(f.get_as_text())
        f.close()
        _assert(d != null, "M05.json could not be parsed")
        _assert(MissionService.validate(d) == OK, "M05 should validate OK")
        var dd: Dictionary = d
        _assert(dd["branch"]["key"] == "m05_pratt_fate", "M05 branch key mismatch")

func _test_mission_validator_m06_ok() -> void:
        var f := FileAccess.open("res://data/missions/M06.json", FileAccess.READ)
        var d: Variant = JSON.parse_string(f.get_as_text())
        f.close()
        _assert(d != null, "M06.json could not be parsed")
        _assert(MissionService.validate(d) == OK, "M06 should validate OK (branch=null is permitted)")
        var dd: Dictionary = d
        # M06 has no branch (linear mission) — spec permits null branch
        _assert(dd.get("branch", null) == null, "M06 should have null branch")
        # M06 unlocks Kickboxing — verify the tag
        _assert(dd["gameplay_tags"].has("unlock_discipline:kickboxing"), "M06 should tag unlock_discipline:kickboxing")

func _test_mission_validator_m07_ok() -> void:
        var f := FileAccess.open("res://data/missions/M07.json", FileAccess.READ)
        var d: Variant = JSON.parse_string(f.get_as_text())
        f.close()
        _assert(d != null, "M07.json could not be parsed")
        _assert(MissionService.validate(d) == OK, "M07 should validate OK")
        var dd: Dictionary = d
        _assert(dd["branch"]["key"] == "m07_diego_fate", "M07 branch key mismatch")
        # M07 is the campaign's first permanent morality branch
        _assert(dd["gameplay_tags"].has("permanent"), "M07 should tag permanent")
        _assert(dd["gameplay_tags"].has("morality_branch"), "M07 should tag morality_branch")

func _test_mission_validator_m08_ok() -> void:
        var f := FileAccess.open("res://data/missions/M08.json", FileAccess.READ)
        var d: Variant = JSON.parse_string(f.get_as_text())
        f.close()
        _assert(d != null, "M08.json could not be parsed")
        _assert(MissionService.validate(d) == OK, "M08 should validate OK")
        var dd: Dictionary = d
        _assert(dd["branch"]["key"] == "m08_knuckles_fate", "M08 branch key mismatch")
        # M08 is a district-complete boss — verify the tag
        _assert(dd["gameplay_tags"].has("district_complete:ashfield"), "M08 should tag district_complete:ashfield")
        _assert(dd["gameplay_tags"].has("boss_brawler"), "M08 should tag boss_brawler")
        _assert(dd["gameplay_tags"].has("cornered_fury_forced"), "M08 should tag cornered_fury_forced")

func _test_mission_validator_m09_m16_ok() -> void:
        # Sweep-validate all 8 Harbor Row missions
        var branch_keys := {
                "M09": null,                          # linear
                "M10": null,                          # linear tail
                "M11": "m11_bribe_or_intel",          # branch
                "M12": null,                          # linear stealth
                "M13": "m13_help_switch",             # branch (Switch trust gate)
                "M14": "m14_copy_or_destroy",         # branch (ending-path)
                "M15": "m15_yuki_loyalty",            # branch
                "M16": "m16_captain_fate"             # boss branch
        }
        for mid in ["M09","M10","M11","M12","M13","M14","M15","M16"]:
                var path: String = "res://data/missions/" + mid + ".json"
                var f := FileAccess.open(path, FileAccess.READ)
                _assert(f != null, mid + ".json could not be opened")
                if f == null: continue
                var d: Variant = JSON.parse_string(f.get_as_text())
                f.close()
                _assert(d != null, mid + ".json could not be parsed")
                if d == null: continue
                _assert(MissionService.validate(d) == OK, mid + " should validate OK")
                var dd: Dictionary = d
                # Verify the expected branch key (or null)
                var expected: Variant = branch_keys[mid]
                if expected == null:
                        _assert(dd.get("branch", null) == null, mid + " should have null branch")
                else:
                        _assert(dd.has("branch") and dd["branch"].has("key"), mid + " missing branch key")
                        _assert(dd["branch"]["key"] == expected, mid + " branch key mismatch")
                # Verify district tag
                _assert(dd["district"] == "HARBOR_ROW", mid + " should be in HARBOR_ROW district")
                # Verify canon_purpose is non-empty (not a stub)
                _assert(dd.has("canon_purpose") and dd["canon_purpose"].length() > 50, mid + " canon_purpose too short (stub?)")
                # Verify persistent_consequence is present
                _assert(dd.has("persistent_consequence") and dd["persistent_consequence"].length() > 30, mid + " missing persistent_consequence")

func _test_mission_validator_rejects() -> void:
        var bad := {
                "id":"BAD","title":"Bad",
                "objectives":[
                        {"id":"a","requires":[]},{"id":"b","requires":[]}
                ]
        }
        _assert(MissionService.validate(bad) != OK, "validator should reject two-root graph")

func _test_mission_state_machine() -> void:
        _assert(MissionService.start("M01") == true, "start M01 failed")
        _assert(MissionService.active_id() == "M01", "active not M01")
        MissionService.complete_objective("obj_enter_warehouse")
        _assert(MissionService.completed_objectives("M01").has("obj_enter_warehouse"), "objective not recorded")
        _assert(not MissionService.is_mission_complete("M01"), "M01 should not be complete yet")
        for o in ["obj_search_room","obj_inspect_window","obj_yard_footprints","obj_phone_call","obj_question_mags","obj_question_calloway"]:
                MissionService.complete_objective(o)
        _assert(MissionService.is_mission_complete("M01"), "M01 should be complete after all required objectives")

func _test_m02_state_machine() -> void:
        _assert(MissionService.start("M02") == true, "start M02 failed")
        _assert(MissionService.active_id() == "M02", "active not M02")
        # walk M02's objective graph in dependency order
        var order := ["obj_leave_warehouse","obj_follow_receipt","obj_observe_collection",
                      "obj_identify_thugs","obj_witness_mags","obj_decide_intervention","obj_aftermath"]
        for o in order:
                MissionService.complete_objective(o)
                _assert(MissionService.completed_objectives("M02").has(o), "M02 objective not recorded: " + o)
        _assert(MissionService.is_mission_complete("M02"), "M02 should be complete after all required objectives")

func _test_m03_state_machine() -> void:
        _assert(MissionService.start("M03") == true, "start M03 failed")
        _assert(MissionService.active_id() == "M03", "active not M03")
        var order := ["obj_return_warehouse","obj_find_boiler","obj_move_boiler","obj_read_wall",
                      "obj_find_vane_name","obj_find_circled_date","obj_call_switch"]
        for o in order:
                MissionService.complete_objective(o)
                _assert(MissionService.completed_objectives("M03").has(o), "M03 objective not recorded: " + o)
        _assert(MissionService.is_mission_complete("M03"), "M03 should be complete after all required objectives")

func _test_m04_state_machine() -> void:
        _assert(MissionService.start("M04") == true, "start M04 failed")
        _assert(MissionService.active_id() == "M04", "active not M04")
        # M04 has two parallel routes; either one alone completes the safehouse arrival
        var common := ["obj_hear_alarm","obj_run_to_workshop","obj_find_mags","obj_assess_threat","obj_decide_escort"]
        for o in common:
                MissionService.complete_objective(o)
                _assert(MissionService.completed_objectives("M04").has(o), "M04 objective not recorded: " + o)
        # take the escort route
        MissionService.complete_objective("obj_route_escort")
        MissionService.complete_objective("obj_safehouse_arrival")
        _assert(MissionService.is_mission_complete("M04"), "M04 should be complete via escort route")
        # verify hidden route also works (restart)
        MissionService.start("M04")
        for o in common:
                MissionService.complete_objective(o)
        MissionService.complete_objective("obj_route_hidden")
        MissionService.complete_objective("obj_safehouse_arrival")
        _assert(MissionService.is_mission_complete("M04"), "M04 should be complete via hidden route")

func _test_m05_state_machine() -> void:
        _assert(MissionService.start("M05") == true, "start M05 failed")
        _assert(MissionService.active_id() == "M05", "active not M05")
        var order := ["obj_get_call_from_calloway","obj_go_to_diner","obj_find_booth_4","obj_sit_down",
                      "obj_pry_for_knuckles","obj_use_ledger_leverage","obj_learn_tannery","obj_learn_shipment"]
        for o in order:
                MissionService.complete_objective(o)
                _assert(MissionService.completed_objectives("M05").has(o), "M05 objective not recorded: " + o)
        _assert(MissionService.is_mission_complete("M05"), "M05 should be complete after all required objectives")

func _test_m06_state_machine() -> void:
        _assert(MissionService.start("M06") == true, "start M06 failed")
        _assert(MissionService.active_id() == "M06", "active not M06")
        # M06 is linear (no branch) — walk all 10 objectives in order
        var order := ["obj_approach_tannery","obj_meet_knuckles","obj_hear_arithmetic","obj_refuse_offer",
                      "obj_first_ambush","obj_unlock_kickboxing","obj_second_ambush","obj_face_knuckles",
                      "obj_knuckles_stops","obj_leave_tannery"]
        for o in order:
                MissionService.complete_objective(o)
                _assert(MissionService.completed_objectives("M06").has(o), "M06 objective not recorded: " + o)
        _assert(MissionService.is_mission_complete("M06"), "M06 should be complete after all required objectives")

func _test_m07_state_machine() -> void:
        # M07 is the campaign's first permanent morality branch — verify both routes
        _assert(MissionService.start("M07") == true, "start M07 failed")
        _assert(MissionService.active_id() == "M07", "active not M07")
        var common := ["obj_get_knuckles_message","obj_return_tannery","obj_find_diego",
                       "obj_hear_knuckles_offer","obj_decide_diego_fate"]
        for o in common:
                MissionService.complete_objective(o)
                _assert(MissionService.completed_objectives("M07").has(o), "M07 objective not recorded: " + o)
        # Frame route
        MissionService.complete_objective("obj_route_frame")
        _assert(MissionService.is_mission_complete("M07"), "M07 should be complete via frame route")
        # Restart and take spare route
        MissionService.start("M07")
        for o in common:
                MissionService.complete_objective(o)
        MissionService.complete_objective("obj_route_spare")
        MissionService.complete_objective("obj_route_spare_aftermath")
        _assert(MissionService.is_mission_complete("M07"), "M07 should be complete via spare route")

func _test_m08_state_machine() -> void:
        # M08 is the boss fight — 3 phases + Diego distraction (conditional) + branch
        _assert(MissionService.start("M08") == true, "start M08 failed")
        _assert(MissionService.active_id() == "M08", "active not M08")
        var order := ["obj_enter_arena","obj_knuckles_taunt",
                      "obj_phase_1_brawl","obj_phase_2_chain","obj_phase_3_cornered",
                      "obj_take_knuckles_ledger","obj_decide_knuckles_fate",
                      "obj_mags_call","obj_leave_ashfield"]
        for o in order:
                MissionService.complete_objective(o)
                _assert(MissionService.completed_objectives("M08").has(o), "M08 objective not recorded: " + o)
        _assert(MissionService.is_mission_complete("M08"), "M08 should be complete after all required objectives")

func _test_m09_m16_state_machine() -> void:
        # Sweep-test all 8 Harbor Row missions — walk all required objectives per mission
        var mission_required := {
                "M09": ["obj_arrive_bus","obj_meet_salim","obj_hear_theft_brief","obj_walk_docks_night","obj_find_inside_evidence","obj_watchman_challenge","obj_report_salim"],
                "M10": ["obj_salim_names_yuki","obj_find_yuki_office","obj_tail_yuki_start","obj_tail_checkpoint_1","obj_tail_checkpoint_2","obj_tail_checkpoint_3","obj_witness_brandt_meeting","obj_hear_captain_name"],
                "M11": ["obj_set_up_meet","obj_arrive_bar","obj_sit_with_brandt","obj_play_recording","obj_brandt_offers_bribe","obj_demand_intel","obj_decide_bribe_or_intel"],
                "M12": ["obj_salim_tip","obj_approach_pier_9","obj_find_entry","obj_avoid_guard_1","obj_avoid_guard_2","obj_find_manifest","obj_read_manifest","obj_escape_cold_storage"],
                "M13": ["obj_switch_call","obj_meet_switch","obj_hear_proposal","obj_decide_help"],
                "M14": ["obj_get_office_location","obj_infiltrate_admin_building","obj_find_office","obj_pick_lock","obj_decide_copy_or_destroy","obj_escape_before_return"],
                "M15": ["obj_switch_brokers_meet","obj_arrive_container_yard","obj_meet_yuki","obj_hear_yuki_grievance","obj_yuki_proposal","obj_decide_yuki_loyalty"],
                "M16": ["obj_board_ship","obj_deck_ambush","obj_captain_taunt","obj_phase_1_chain","obj_phase_2_hold","obj_phase_3_cornered","obj_take_captain_ledger","obj_decide_captain_fate","obj_leave_harbor_row"]
        }
        for mid in mission_required.keys():
                _assert(MissionService.start(mid) == true, "start " + mid + " failed")
                _assert(MissionService.active_id() == mid, "active not " + mid)
                for o in mission_required[mid]:
                        MissionService.complete_objective(o)
                        _assert(MissionService.completed_objectives(mid).has(o), mid + " objective not recorded: " + o)
                _assert(MissionService.is_mission_complete(mid), mid + " should be complete after all required objectives")

func _test_mission_validator_m17_m24_ok() -> void:
        # Sweep-validate all 8 Neon Mile missions
        var branch_keys := {
                "M17": null,                          # linear
                "M18": "m18_lana_job",                # branch
                "M19": null,                          # linear (combat unlock)
                "M20": "m20_pay_or_job",              # branch (economy)
                "M21": "m21_pulse_rescue",            # branch (PERMANENT morality)
                "M22": null,                          # linear stealth
                "M23": "m23_lana_deal",               # branch
                "M24": "m24_lana_fate"                # boss branch
        }
        for mid in ["M17","M18","M19","M20","M21","M22","M23","M24"]:
                var path: String = "res://data/missions/" + mid + ".json"
                var f := FileAccess.open(path, FileAccess.READ)
                _assert(f != null, mid + ".json could not be opened")
                if f == null: continue
                var d: Variant = JSON.parse_string(f.get_as_text())
                f.close()
                _assert(d != null, mid + ".json could not be parsed")
                if d == null: continue
                _assert(MissionService.validate(d) == OK, mid + " should validate OK")
                var dd: Dictionary = d
                var expected: Variant = branch_keys[mid]
                if expected == null:
                        _assert(dd.get("branch", null) == null, mid + " should have null branch")
                else:
                        _assert(dd.has("branch") and dd["branch"].has("key"), mid + " missing branch key")
                        _assert(dd["branch"]["key"] == expected, mid + " branch key mismatch")
                _assert(dd["district"] == "NEON_MILE", mid + " should be in NEON_MILE district")
                _assert(dd.has("canon_purpose") and dd["canon_purpose"].length() > 50, mid + " canon_purpose too short (stub?)")
                _assert(dd.has("persistent_consequence") and dd["persistent_consequence"].length() > 30, mid + " missing persistent_consequence")

func _test_m17_m24_state_machine() -> void:
        # Sweep-test all 8 Neon Mile missions — walk all required objectives per mission
        var mission_required := {
                "M17": ["obj_arrive_neon_mile","obj_find_pulse_office","obj_meet_pulse","obj_hear_brief","obj_walk_strip","obj_find_rex_car","obj_search_car"],
                "M18": ["obj_take_card_to_club","obj_get_past_bouncer","obj_enter_vip","obj_meet_lana","obj_hear_lana_offer","obj_decide_lana_job"],
                "M19": ["obj_find_rex_back_office","obj_rex_proposes_fight","obj_accept_rules","obj_combat_phase_1","obj_unlock_weapon_fighting","obj_combat_phase_2","obj_rex_talks"],
                "M20": ["obj_find_kim_office","obj_meet_kim","obj_kim_terms","obj_decide_payment","obj_kim_reveals"],
                "M21": ["obj_pulse_silent","obj_go_to_club_88","obj_search_club","obj_find_pulse_signal","obj_go_to_alley","obj_observe_pulse_captive","obj_decide_pulse_rescue"],
                "M22": ["obj_use_client_list","obj_enter_club","obj_blend_with_crowd","obj_avoid_bouncer_1","obj_avoid_bouncer_2","obj_find_manager_office","obj_pick_office_lock","obj_photograph_ledger","obj_avoid_bouncer_3","obj_exit_club"],
                "M23": ["obj_lana_call","obj_return_to_vip","obj_lana_offer","obj_decide_lana_deal"],
                "M24": ["obj_enter_closed_club","obj_lana_taunt","obj_bodyguard_ambush","obj_phase_1_grappling","obj_phase_2_bar","obj_phase_3_cornered","obj_take_lana_ledger","obj_decide_lana_fate","obj_leave_neon_mile"]
        }
        for mid in mission_required.keys():
                _assert(MissionService.start(mid) == true, "start " + mid + " failed")
                _assert(MissionService.active_id() == mid, "active not " + mid)
                for o in mission_required[mid]:
                        MissionService.complete_objective(o)
                        _assert(MissionService.completed_objectives(mid).has(o), mid + " objective not recorded: " + o)
                _assert(MissionService.is_mission_complete(mid), mid + " should be complete after all required objectives")

func _test_mission_validator_m25_m32_ok() -> void:
        # Sweep-validate all 8 Hollows missions
        var branch_keys := {
                "M25": null,                          # linear escort
                "M26": null,                          # linear dialogue
                "M27": null,                          # linear stealth
                "M28": null,                          # linear escort
                "M29": "m29_absolve_mendez",          # branch (mercy)
                "M30": null,                          # linear combat tutorial
                "M31": "m31_sook_fate",               # branch (PERMANENT morality)
                "M32": "m32_hali_fate"                # boss branch
        }
        for mid in ["M25","M26","M27","M28","M29","M30","M31","M32"]:
                var path: String = "res://data/missions/" + mid + ".json"
                var f := FileAccess.open(path, FileAccess.READ)
                _assert(f != null, mid + ".json could not be opened")
                if f == null: continue
                var d: Variant = JSON.parse_string(f.get_as_text())
                f.close()
                _assert(d != null, mid + ".json could not be parsed")
                if d == null: continue
                _assert(MissionService.validate(d) == OK, mid + " should validate OK")
                var dd: Dictionary = d
                var expected: Variant = branch_keys[mid]
                if expected == null:
                        _assert(dd.get("branch", null) == null, mid + " should have null branch")
                else:
                        _assert(dd.has("branch") and dd["branch"].has("key"), mid + " missing branch key")
                        _assert(dd["branch"]["key"] == expected, mid + " branch key mismatch")
                _assert(dd["district"] == "HOLLOWS", mid + " should be in HOLLOWS district")
                _assert(dd.has("canon_purpose") and dd["canon_purpose"].length() > 50, mid + " canon_purpose too short (stub?)")
                _assert(dd.has("persistent_consequence") and dd["persistent_consequence"].length() > 30, mid + " missing persistent_consequence")

func _test_m25_m32_state_machine() -> void:
        # Sweep-test all 8 Hollows missions — walk all required objectives per mission
        var mission_required := {
                "M25": ["obj_arrive_hollows","obj_find_church","obj_meet_mendez","obj_hear_brief","obj_start_escort","obj_escort_checkpoint_1","obj_escort_combat","obj_escort_checkpoint_2","obj_arrive_secondary_shelter"],
                "M26": ["obj_mendez_vouch","obj_find_sook_apartment","obj_meet_sook","obj_sook_price","obj_accept_price","obj_hear_sook_tale","obj_get_sully_name","obj_get_pit_location","obj_deliver_package"],
                "M27": ["obj_get_shelter_location","obj_approach_shelter","obj_find_entry","obj_avoid_guard_1","obj_find_office","obj_pick_office_lock","obj_avoid_guard_2","obj_find_prisoner_ledger","obj_photograph_ledger","obj_escape_shelter"],
                "M28": ["obj_warn_mara","obj_plan_route","obj_start_run","obj_run_checkpoint_1","obj_run_checkpoint_2","obj_run_checkpoint_3","obj_arrive_church","obj_mendez_thanks"],
                "M29": ["obj_mendez_invites","obj_enter_confessional","obj_hear_confession","obj_hear_vane_name","obj_hear_penthouse","obj_hear_shipments_ledger","obj_decide_absolve"],
                "M30": ["obj_enter_pit","obj_meet_bookmaker","obj_match_1","obj_match_2","obj_match_3_drunken_master","obj_drunken_master_teaches","obj_bookmaker_trust","obj_leave_pit"],
                "M31": ["obj_get_sook_betrayal_evidence","obj_confront_sook","obj_hear_sook_explanation","obj_decide_sook_fate","obj_leave_sook_apartment"],
                "M32": ["obj_return_to_shelter","obj_hali_taunt","obj_guards_combat","obj_phase_1_staff","obj_phase_2_yard","obj_phase_3_cornered","obj_take_hali_ledger","obj_decide_hali_fate","obj_mendez_call","obj_leave_hollows"]
        }
        for mid in mission_required.keys():
                _assert(MissionService.start(mid) == true, "start " + mid + " failed")
                _assert(MissionService.active_id() == mid, "active not " + mid)
                for o in mission_required[mid]:
                        MissionService.complete_objective(o)
                        _assert(MissionService.completed_objectives(mid).has(o), mid + " objective not recorded: " + o)
                _assert(MissionService.is_mission_complete(mid), mid + " should be complete after all required objectives")

func _test_mission_validator_m33_m40_ok() -> void:
        # Sweep-validate all 8 Foundry missions — including M38 THE BETRAYAL
        var branch_keys := {
                "M33": null,                          # linear
                "M34": null,                          # linear stealth
                "M35": null,                          # linear dialogue
                "M36": null,                          # linear combat tutorial
                "M37": null,                          # linear environmental combat
                "M38": null,                          # THE BETRAYAL — linear boss (no kill, no branch)
                "M39": null,                          # linear recovery
                "M40": "m40_sully_fate"               # dual-boss branch
        }
        for mid in ["M33","M34","M35","M36","M37","M38","M39","M40"]:
                var path: String = "res://data/missions/" + mid + ".json"
                var f := FileAccess.open(path, FileAccess.READ)
                _assert(f != null, mid + ".json could not be opened")
                if f == null: continue
                var d: Variant = JSON.parse_string(f.get_as_text())
                f.close()
                _assert(d != null, mid + ".json could not be parsed")
                if d == null: continue
                _assert(MissionService.validate(d) == OK, mid + " should validate OK")
                var dd: Dictionary = d
                var expected: Variant = branch_keys[mid]
                if expected == null:
                        _assert(dd.get("branch", null) == null, mid + " should have null branch")
                else:
                        _assert(dd.has("branch") and dd["branch"].has("key"), mid + " missing branch key")
                        _assert(dd["branch"]["key"] == expected, mid + " branch key mismatch")
                _assert(dd["district"] == "FOUNDRY", mid + " should be in FOUNDRY district")
                _assert(dd.has("canon_purpose") and dd["canon_purpose"].length() > 50, mid + " canon_purpose too short (stub?)")
                _assert(dd.has("persistent_consequence") and dd["persistent_consequence"].length() > 30, mid + " missing persistent_consequence")
                # M38-specific: verify THE BETRAYAL tags
                if mid == "M38":
                        _assert(dd["gameplay_tags"].has("the_betrayal"), "M38 must tag the_betrayal")
                        _assert(dd["gameplay_tags"].has("campaign_pivot"), "M38 must tag campaign_pivot")
                        _assert(dd["gameplay_tags"].has("no_kill_boss"), "M38 must tag no_kill_boss")
                        _assert(dd["gameplay_tags"].has("story_flag:m38_nina_betrayal"), "M38 must set story_flag:m38_nina_betrayal")

func _test_m33_m40_state_machine() -> void:
        # Sweep-test all 8 Foundry missions
        var mission_required := {
                "M33": ["obj_arrive_foundry","obj_find_union_hall","obj_meet_big_pete","obj_hear_union_brief","obj_meet_linh","obj_go_to_main_gate","obj_scab_combat","obj_report_pete","obj_linh_sully_hook"],
                "M34": ["obj_linh_engineer_brief","obj_infiltrate_foundry_night","obj_avoid_patrol_1","obj_avoid_patrol_2","obj_find_basement","obj_observe_engineer","obj_photograph_plans","obj_engineer_alert","obj_escape_foundry"],
                "M35": ["obj_linh_sully_location","obj_go_to_canteen","obj_observe_sully","obj_approach_sully","obj_sully_offer","obj_refuse_sully","obj_sully_theo_hint","obj_leave_canteen"],
                "M36": ["obj_linh_proposes_training","obj_accept_training","obj_training_round_1","obj_training_round_2","obj_training_round_3","obj_unlock_grappling","obj_live_exercise","obj_linh_thanks"],
                "M37": ["obj_plan_shift_infiltration","obj_enter_foundry_shift","obj_combat_conveyor","obj_combat_molten","obj_find_manifest_office","obj_steal_manifest","obj_read_manifest_horror","obj_escape_foundry_active"],
                "M38": ["obj_nina_calls_meet","obj_go_to_catwalk","obj_meet_nina","obj_nina_confession","obj_phase_1_grappling","obj_phase_2_desperate","obj_phase_3_cornered","obj_nina_surrenders","obj_vane_taunt","obj_nina_escapes","obj_aftermath_alone"],
                "M39": ["obj_return_union_hall","obj_call_linh","obj_call_big_pete","obj_call_mendez","obj_call_mags","obj_call_salim","obj_linh_sully_vulnerability"],
                "M40": ["obj_use_sully_daughter_leverage","obj_sully_refuses","obj_engineer_phase_1","obj_engineer_defeated","obj_sully_phase_2","obj_sully_phase_3","obj_take_foundry_ledger","obj_shut_down_furnace","obj_decide_sully_fate","obj_linh_call","obj_leave_foundry"]
        }
        for mid in mission_required.keys():
                _assert(MissionService.start(mid) == true, "start " + mid + " failed")
                _assert(MissionService.active_id() == mid, "active not " + mid)
                for o in mission_required[mid]:
                        MissionService.complete_objective(o)
                        _assert(MissionService.completed_objectives(mid).has(o), mid + " objective not recorded: " + o)
                _assert(MissionService.is_mission_complete(mid), mid + " should be complete after all required objectives")

func _test_mission_validator_m41_m48_ok() -> void:
        # Sweep-validate all 8 Crown Square missions — including M46 REVELATION + M48 4-ENDINGS FINALE
        var branch_keys := {
                "M41": null,                          # linear social engineering
                "M42": "m42_rhee_deal",               # branch (Burn It Down path)
                "M43": null,                          # linear combat set-piece
                "M44": "m44_forgive_nina",            # branch (Hidden Debt Paid path)
                "M45": null,                          # linear stealth
                "M46": "m46_theo_response",           # THE REVELATION branch
                "M47": "m47_finale_path",             # finale branch (vane vs hunt)
                "M48": "m48_finale_outcome"           # 4-ending branch
        }
        for mid in ["M41","M42","M43","M44","M45","M46","M47","M48"]:
                var path: String = "res://data/missions/" + mid + ".json"
                var f := FileAccess.open(path, FileAccess.READ)
                _assert(f != null, mid + ".json could not be opened")
                if f == null: continue
                var d: Variant = JSON.parse_string(f.get_as_text())
                f.close()
                _assert(d != null, mid + ".json could not be parsed")
                if d == null: continue
                _assert(MissionService.validate(d) == OK, mid + " should validate OK")
                var dd: Dictionary = d
                var expected: Variant = branch_keys[mid]
                if expected == null:
                        _assert(dd.get("branch", null) == null, mid + " should have null branch")
                else:
                        _assert(dd.has("branch") and dd["branch"].has("key"), mid + " missing branch key")
                        _assert(dd["branch"]["key"] == expected, mid + " branch key mismatch")
                _assert(dd["district"] == "CROWN_SQUARE", mid + " should be in CROWN_SQUARE district")
                _assert(dd.has("canon_purpose") and dd["canon_purpose"].length() > 50, mid + " canon_purpose too short (stub?)")
                _assert(dd.has("persistent_consequence") and dd["persistent_consequence"].length() > 30, mid + " missing persistent_consequence")
                # M46-specific: verify THE REVELATION tags
                if mid == "M46":
                        _assert(dd["gameplay_tags"].has("the_revelation"), "M46 must tag the_revelation")
                        _assert(dd["gameplay_tags"].has("story_flag:m46_theo_revelation"), "M46 must set story_flag:m46_theo_revelation")
                        _assert(dd["gameplay_tags"].has("campaign_pivot"), "M46 must tag campaign_pivot")
                # M48-specific: verify 4-ending tags
                if mid == "M48":
                        _assert(dd["gameplay_tags"].has("boss_finale"), "M48 must tag boss_finale")
                        _assert(dd["gameplay_tags"].has("ending_branch"), "M48 must tag ending_branch")
                        _assert(dd["gameplay_tags"].has("four_endings"), "M48 must tag four_endings")
                        _assert(dd["gameplay_tags"].has("campaign_complete"), "M48 must tag campaign_complete")
                        # verify the 4 endings are in the branch options
                        var opts: Dictionary = dd["branch"]["options"]
                        _assert(opts.has("clean_hands"), "M48 must have clean_hands ending")
                        _assert(opts.has("iron_hand"), "M48 must have iron_hand ending")
                        _assert(opts.has("burn_it_down"), "M48 must have burn_it_down ending")
                        _assert(opts.has("hidden_debt_paid"), "M48 must have hidden_debt_paid ending")

func _test_m41_m48_state_machine() -> void:
        # Sweep-test all 8 Crown Square missions
        var mission_required := {
                "M41": ["obj_arrive_crown_square","obj_mags_cover","obj_enter_venue","obj_find_holloway","obj_observe_lawyer_meet","obj_photograph_meeting","obj_plant_bug","obj_escape_venue","obj_hear_bug_audio"],
                "M42": ["obj_rhee_call","obj_meet_rhee","obj_hear_rhee_offer","obj_decide_rhee_deal"],
                "M43": ["obj_walk_to_plaza","obj_meet_intermediary","obj_ambush_wave_1","obj_ambush_wave_2","obj_ambush_wave_3","obj_civilian_reaction","obj_escape_plaza"],
                "M44": ["obj_nina_calls_again","obj_decide_meet_nina"],
                "M45": ["obj_get_building_codes","obj_enter_building","obj_avoid_floor_1","obj_avoid_floor_2","obj_combat_floor_3","obj_enter_penthouse","obj_search_office","obj_find_ledger","obj_find_theo_file","obj_escape_penthouse"],
                "M46": ["obj_go_to_theo_apartment","obj_knock_door","obj_see_theo_alive","obj_hear_theo_confession","obj_theo_pleads","obj_decide_theo_response"],
                "M47": ["obj_return_safehouse","obj_decide_finale_path"],
                "M48": ["obj_finale_start","obj_ending_resolution"]
        }
        for mid in mission_required.keys():
                _assert(MissionService.start(mid) == true, "start " + mid + " failed")
                _assert(MissionService.active_id() == mid, "active not " + mid)
                for o in mission_required[mid]:
                        MissionService.complete_objective(o)
                        _assert(MissionService.completed_objectives(mid).has(o), mid + " objective not recorded: " + o)
                _assert(MissionService.is_mission_complete(mid), mid + " should be complete after all required objectives")

func _test_campaign_full_walkthrough() -> void:
        # THE master test: walk all 48 missions in sequence, completing each.
        # This verifies the entire campaign canon is playable end-to-end.
        print("  (walking all 48 missions in sequence...)")
        var completed: int = 0
        for i in range(1, 49):
                var mid := "M%02d" % i
                _assert(MissionService.start(mid) == true, "CAMPAIGN: failed to start " + mid)
                # for each mission, complete all required objectives
                var def: Dictionary = MissionService.definition(mid)
                _assert(def.size() > 0, "CAMPAIGN: " + mid + " definition missing")
                if def.size() == 0: continue
                var required: Array = def.get("required_objectives", [])
                _assert(required.size() > 0, "CAMPAIGN: " + mid + " has no required_objectives")
                for o in required:
                        MissionService.complete_objective(o)
                _assert(MissionService.is_mission_complete(mid), "CAMPAIGN: " + mid + " did not complete")
                if MissionService.is_mission_complete(mid):
                        completed += 1
        _assert(completed == 48, "CAMPAIGN: expected 48 missions complete, got " + str(completed))
        print("  (campaign complete: %d/48 missions)" % completed)

# ---- HeatService ----
func _test_heat_distinct() -> void:
        var r1 := HeatService.report_incident(HeatService.IncidentKind.PUBLIC_VIOLENCE, "ASHFIELD", 2)
        var h_violence: int = r1["heat_delta"]
        SaveService.set_state(SaveService.blank_state()); SaveService.commit("__test__")
        HeatService._load_from_save()
        var r2 := HeatService.report_incident(HeatService.IncidentKind.TRESPASS, "ASHFIELD", 2)
        _assert(r2["heat_delta"] != h_violence, "public violence and trespass must differ in heat")
        _assert(HeatService.heat("ASHFIELD") == r2["heat_delta"], "heat not recorded")

# ---- OpenLine ----
func _test_openline_trust() -> void:
        _assert(OpenLine.place_call("Unknown") == true, "Unknown should pick up")
        OpenLine.end_call()
        _assert(OpenLine.place_call("Lila") == false, "Lila should not be reachable")
        _assert(OpenLine.missed_calls().has("Lila"), "Lila should be in missed calls")
        OpenLine.adjust_trust("Mags", 10)
        _assert(OpenLine.trust_of("Mags") == 60, "Mags trust should be 60 after +10")

# ---- LedgerService ----
func _test_ledger_token() -> void:
        var id := LedgerService.add_debt_token("test token")
        _assert(not id.is_empty(), "debt token id empty")
        _assert(LedgerService.count("TOKEN") >= 1, "token not counted")
        var st := SaveService.get_state()
        _assert(int(st["inventory"]["debt_tokens"]) >= 1, "debt_tokens not in inventory")
        LedgerService.link_blue(id, id, "self-ref test")
        _assert(LedgerService.blue_links().size() >= 1, "blue link not recorded")

func _write_xml() -> void:
        var dir := "user://logs/"
        DirAccess.make_dir_recursive_absolute(dir)
        var f := FileAccess.open(dir + "regression.xml", FileAccess.WRITE)
        f.store_line('<?xml version="1.0" encoding="UTF-8"?>')
        f.store_line('<testsuite name="leverage" tests="%d" failures="%d">' % [_results.size(), _failed])
        for r in _results:
                var esc: String = r["msg"].replace("&","&amp;").replace("<","&lt;").replace(">","&gt;")
                if r["status"] == "PASS":
                        f.store_line('  <testcase name="%s"/>' % r["name"])
                else:
                        f.store_line('  <testcase name="%s"><failure message="%s"/></testcase>' % [r["name"], esc])
        f.store_line('</testsuite>')
        f.close()
        print("regression XML -> user://logs/regression.xml")
