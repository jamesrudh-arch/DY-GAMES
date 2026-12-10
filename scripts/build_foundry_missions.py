#!/usr/bin/env python3
"""build_foundry_missions.py — author M33-M40 Foundry district missions.
Act 3 opener. Includes M38 THE BETRAYAL (Nina coerced) — pivotal campaign moment.
"""
import json, os
OUT_DIR = "/home/z/my-project/leverage/data/missions"
os.makedirs(OUT_DIR, exist_ok=True)

missions = [
    {
        "id":"M33","title":"Iron Mountain","district":"FOUNDRY","act":3,
        "canon_purpose":"Act 3 opens. Marcus arrives in Foundry — the industrial heart of Cinder City. Big Pete is the union foreman; Linh is a welder and union organiser (M11 intel route OR M29 absolve route gives her contact). The union is being crushed by Vane's man Sully (M23 deal route OR M26 Sook confirms name). Marcus's goal: build leverage on Sully to find the shipments ledger. First Foundry mission: meet Linh, win the union's trust by helping break up a Vane scab confrontation.",
        "characters":["Marcus","Big Pete","Linh","Vane scabs x2"],
        "location":"Foundry main gate + union hall",
        "min_duration_min":12,
        "objectives":[
            {"id":"obj_arrive_foundry","text":"Arrive at Foundry (interlude I4 transition)","requires":[],"kind":"reach_trigger"},
            {"id":"obj_find_union_hall","text":"Find the union hall","requires":["obj_arrive_foundry"],"kind":"reach_trigger"},
            {"id":"obj_meet_big_pete","text":"Meet Big Pete (union foreman)","requires":["obj_find_union_hall"],"kind":"interact"},
            {"id":"obj_hear_union_brief","text":"Hear the union brief: Vane scabs breaking the strike","requires":["obj_meet_big_pete"],"kind":"dialogue"},
            {"id":"obj_meet_linh","text":"Meet Linh (welder, organiser) — she recognises Marcus if M11 intel or M29 absolve","requires":["obj_hear_union_brief"],"kind":"interact"},
            {"id":"obj_go_to_main_gate","text":"Go to the Foundry main gate — Vane scabs confronting workers","requires":["obj_meet_linh"],"kind":"reach_trigger"},
            {"id":"obj_scab_combat","text":"Fight off 2 Vane scabs","requires":["obj_go_to_main_gate"],"kind":"combat"},
            {"id":"obj_report_pete","text":"Report back to Pete — union trust +5","requires":["obj_scab_combat"],"kind":"dialogue"},
            {"id":"obj_linh_sully_hook","text":"Linh gives Marcus the Sully hook — he runs the Foundry for Vane","requires":["obj_report_pete"],"kind":"dialogue"}
        ],
        "required_objectives":["obj_arrive_foundry","obj_find_union_hall","obj_meet_big_pete","obj_hear_union_brief","obj_meet_linh","obj_go_to_main_gate","obj_scab_combat","obj_report_pete","obj_linh_sully_hook"],
        "branch":None,
        "persistent_consequence":"Foundry arc opened. Linh trust +5 (Open Line). Sully identified as the Vane Foundry lieutenant. Big Pete becomes a recurring contact. M34 unlocks: Linh knows about the Engineer.",
        "gameplay_tags":["investigate","combat","act_3_opening","introduce_npc:big_pete","introduce_npc:linh_confirmed","introduce_district:foundry","story_thread:sully_confirmed"],
        "asset_requirements":"Foundry main gate (industrial, smokestacks); union hall interior; 2 scab NPCs (Brawler variants); Big Pete NPC (large, tired); Linh NPC (welder, mid-30s)."
    },
    {
        "id":"M34","title":"The Engineer","district":"FOUNDRY","act":3,
        "canon_purpose":"Linh tells Marcus about the Engineer — a mysterious Vane operative building something in the Foundry basement. Marcus infiltrates the Foundry at night to find out what. Stealth mission: avoid Sully's patrols, reach the basement, observe the Engineer at work. The Engineer is building an industrial furnace — for what? Marcus photographs the plans. The Engineer notices something — Marcus must escape before being identified.",
        "characters":["Marcus","Linh (radio)","The Engineer","Sully's patrols x2"],
        "location":"Foundry interior + basement engineering lab",
        "min_duration_min":13,
        "objectives":[
            {"id":"obj_linh_engineer_brief","text":"Linh briefs Marcus on the Engineer — building something in the basement","requires":[],"kind":"dialogue"},
            {"id":"obj_infiltrate_foundry_night","text":"Infiltrate the Foundry at night","requires":["obj_linh_engineer_brief"],"kind":"reach_trigger"},
            {"id":"obj_avoid_patrol_1","text":"Avoid Sully's patrol 1 (factory floor)","requires":["obj_infiltrate_foundry_night"],"kind":"reach_trigger"},
            {"id":"obj_avoid_patrol_2","text":"Avoid Sully's patrol 2 (stairwell)","requires":["obj_avoid_patrol_1"],"kind":"reach_trigger"},
            {"id":"obj_find_basement","text":"Find the basement engineering lab","requires":["obj_avoid_patrol_2"],"kind":"reach_trigger"},
            {"id":"obj_observe_engineer","text":"Observe the Engineer at work — building an industrial furnace","requires":["obj_find_basement"],"kind":"interact"},
            {"id":"obj_photograph_plans","text":"Photograph the furnace plans (5 pages)","requires":["obj_observe_engineer"],"kind":"interact_count","count":5},
            {"id":"obj_engineer_alert","text":"The Engineer notices something — escape!","requires":["obj_photograph_plans"],"kind":"reach_trigger"},
            {"id":"obj_escape_foundry","text":"Escape the Foundry before being identified","requires":["obj_engineer_alert"],"kind":"reach_trigger"}
        ],
        "required_objectives":["obj_linh_engineer_brief","obj_infiltrate_foundry_night","obj_avoid_patrol_1","obj_avoid_patrol_2","obj_find_basement","obj_observe_engineer","obj_photograph_plans","obj_engineer_alert","obj_escape_foundry"],
        "branch":None,
        "persistent_consequence":"Marcus has photographs of the furnace plans — but doesn't yet know what they're for. Blue Ledger link added. The Engineer is now a known entity (M40 boss). Story thread opened: vane_furnace_project.",
        "gameplay_tags":["stealth","infiltrate","introduce_npc:the_engineer","blue_ledger_link","story_thread:vane_furnace_project"],
        "asset_requirements":"Foundry interior at night (industrial, dim, sparks); 2 patrol NPCs; basement lab (workbench, furnace prototype, blueprints); Engineer NPC (masked, focused); 5 photographable plans."
    },
    {
        "id":"M35","title":"Sully's Cut","district":"FOUNDRY","act":3,
        "canon_purpose":"Sully (Vane Foundry lieutenant) makes his first physical appearance. He's at the Foundry workers' canteen, openly intimidating union leaders. Marcus goes to read him — to find leverage. Sully is calm, dangerous, well-dressed. He notices Marcus immediately. The conversation is a knife-fight in dialogue: Sully reveals he knows about Marcus's Ashfield/Harbor Row/Neon Mile/Hollows work. Sully offers Marcus a job — come work for Vane. Marcus refuses. Sully implies he knows where Theo is.",
        "characters":["Marcus","Sully","Union leaders (background)"],
        "location":"Foundry workers' canteen",
        "min_duration_min":9,
        "objectives":[
            {"id":"obj_linh_sully_location","text":"Linh tells Marcus Sully is at the canteen","requires":[],"kind":"dialogue"},
            {"id":"obj_go_to_canteen","text":"Go to the workers' canteen","requires":["obj_linh_sully_location"],"kind":"reach_trigger"},
            {"id":"obj_observe_sully","text":"Observe Sully intimidating union leaders","requires":["obj_go_to_canteen"],"kind":"interact"},
            {"id":"obj_approach_sully","text":"Approach Sully — he's been expecting you","requires":["obj_observe_sully"],"kind":"interact"},
            {"id":"obj_sully_offer","text":"Hear Sully's offer: work for Vane","requires":["obj_approach_sully"],"kind":"dialogue"},
            {"id":"obj_refuse_sully","text":"Refuse Sully's offer","requires":["obj_sully_offer"],"kind":"dialogue"},
            {"id":"obj_sully_theo_hint","text":"Sully implies he knows where Theo is","requires":["obj_refuse_sully"],"kind":"interact"},
            {"id":"obj_leave_canteen","text":"Leave the canteen — Sully lets you walk (for now)","requires":["obj_sully_theo_hint"],"kind":"reach_trigger"}
        ],
        "required_objectives":["obj_linh_sully_location","obj_go_to_canteen","obj_observe_sully","obj_approach_sully","obj_sully_offer","obj_refuse_sully","obj_sully_theo_hint","obj_leave_canteen"],
        "branch":None,
        "persistent_consequence":"Sully is now Marcus's personal enemy. Sully's Theo hint feeds M38 (Nina will reveal what Sully knows). The vane_furnace_project is still mysterious. M36 unlocks: Linh proposes the union help Marcus learn Grappling.",
        "gameplay_tags":["dialogue","intimidation","introduce_npc:sully_confirmed","story_thread:theo_location_hint","story_thread:sully_enemy"],
        "asset_requirements":"Canteen interior (industrial, fluorescent); Sully NPC (well-dressed, calm, dangerous); union leader NPCs (background)."
    },
    {
        "id":"M36","title":"Weld and Wire","district":"FOUNDRY","act":3,
        "canon_purpose":"Linh proposes the union teach Marcus Grappling discipline (the 5th and final combat discipline). Foundry workers use Grappling — close-quarters throws and slams, ideal for the Foundry's tight spaces. Marcus trains with Linh and a union wrestler. Three training rounds, then a 'live exercise' — a Vane scab tries to jump the union hall, Marcus must use Grappling to subdue without killing (no Heat spike).",
        "characters":["Marcus","Linh","Union wrestler","Vane scab"],
        "location":"Union hall back room (training mat)",
        "min_duration_min":11,
        "objectives":[
            {"id":"obj_linh_proposes_training","text":"Linh proposes Grappling training — Foundry close-quarters style","requires":[],"kind":"dialogue"},
            {"id":"obj_accept_training","text":"Accept the training","requires":["obj_linh_proposes_training"],"kind":"dialogue"},
            {"id":"obj_training_round_1","text":"Training round 1: basic throws with the union wrestler","requires":["obj_accept_training"],"kind":"combat"},
            {"id":"obj_training_round_2","text":"Training round 2: counters and slams","requires":["obj_training_round_1"],"kind":"combat"},
            {"id":"obj_training_round_3","text":"Training round 3: environmental throws (using union hall props)","requires":["obj_training_round_2"],"kind":"combat"},
            {"id":"obj_unlock_grappling","text":"Grappling discipline unlocks","requires":["obj_training_round_3"],"kind":"interact"},
            {"id":"obj_live_exercise","text":"Live exercise: Vane scab jumps the union hall — subdue with Grappling (no kill)","requires":["obj_unlock_grappling"],"kind":"combat"},
            {"id":"obj_linh_thanks","text":"Linh thanks Marcus — union trust +10","requires":["obj_live_exercise"],"kind":"dialogue"}
        ],
        "required_objectives":["obj_linh_proposes_training","obj_accept_training","obj_training_round_1","obj_training_round_2","obj_training_round_3","obj_unlock_grappling","obj_live_exercise","obj_linh_thanks"],
        "branch":None,
        "persistent_consequence":"Grappling discipline unlocked — 5th and final discipline. Marcus now has all 5: Brawler, Kickboxing, Weapon Fighting, Drunken, Grappling. Linh trust +10 (high). Union becomes a strong ally. M37 unlocks: an industrial set-piece using environmental combat.",
        "gameplay_tags":["combat_tutorial","grappling","unlock_discipline:grappling","trust:linh","union_ally"],
        "asset_requirements":"Union hall back room (training mat, props for environmental throws); union wrestler NPC; Vane scab NPC; Grappling animations (throws, slams, counters)."
    },
    {
        "id":"M37","title":"The Long Shift","district":"FOUNDRY","act":3,
        "canon_purpose":"Industrial set-piece. Marcus, Linh, and 2 union workers infiltrate the Foundry during a shift change to steal the Engineer's furnace component manifest. The Foundry is fully operational — molten metal, conveyor lines, sparks. Marcus must use environmental combat (Grappling throws into machinery, Weapon Fighting with pipes) to clear a path. The manifest reveals the furnace is for cremating bodies — Vane's 'special shipments' are people.",
        "characters":["Marcus","Linh","Union workers x2","Sully's enforcers x4"],
        "location":"Foundry main floor (operational)",
        "min_duration_min":14,
        "objectives":[
            {"id":"obj_plan_shift_infiltration","text":"Plan the shift-change infiltration with Linh","requires":[],"kind":"dialogue"},
            {"id":"obj_enter_foundry_shift","text":"Enter the Foundry during shift change","requires":["obj_plan_shift_infiltration"],"kind":"reach_trigger"},
            {"id":"obj_combat_conveyor","text":"Combat: clear the conveyor line area (2 enforcers)","requires":["obj_enter_foundry_shift"],"kind":"combat"},
            {"id":"obj_combat_molten","text":"Combat: clear the molten metal pour area (2 enforcers) — environmental kills possible","requires":["obj_combat_conveyor"],"kind":"combat"},
            {"id":"obj_find_manifest_office","text":"Find the manifest office","requires":["obj_combat_molten"],"kind":"reach_trigger"},
            {"id":"obj_steal_manifest","text":"Steal the furnace component manifest","requires":["obj_find_manifest_office"],"kind":"interact"},
            {"id":"obj_read_manifest_horror","text":"Read the manifest — the furnace is for cremating bodies. Vane's 'special shipments' are people.","requires":["obj_steal_manifest"],"kind":"interact"},
            {"id":"obj_escape_foundry_active","text":"Escape the active Foundry (alarm raised)","requires":["obj_read_manifest_horror"],"kind":"reach_trigger"}
        ],
        "required_objectives":["obj_plan_shift_infiltration","obj_enter_foundry_shift","obj_combat_conveyor","obj_combat_molten","obj_find_manifest_office","obj_steal_manifest","obj_read_manifest_horror","obj_escape_foundry_active"],
        "branch":None,
        "persistent_consequence":"HORROR REVELATION: Vane's 'special shipments' are people. The furnace is for body disposal. Theo was investigating this — that's why he was disappeared. Story thread theo_shipment_confirmed becomes theo_shipment_horror. Blue Ledger link added. M38 unlocks: Marcus knows too much — Vane moves against him through Nina.",
        "gameplay_tags":["combat","weapon:pipe","environmental_combat","revelation","blue_ledger_link","story_thread:theo_shipment_horror","horror_revelation"],
        "asset_requirements":"Operational Foundry floor (molten metal, conveyors, sparks); 4 enforcer NPCs; manifest document prop; environmental hazards (molten pit, conveyor, steam pipes)."
    },
    {
        "id":"M38","title":"The Switch","district":"FOUNDRY","act":3,
        "canon_purpose":"THE BETRAYAL. Nina Okafor (Switch) has been Marcus's ally since M13. But Vane has her sister. Vane forces Nina to bring Marcus to a Foundry catwalk trap. Nina fights Marcus (Grappling, her discipline) under Vane's coercion — she apologises the entire time. Boss fight: Nina. Marcus CANNOT kill her (game prevents it — she surrenders at 0 health). After the fight, Vane's men take Marcus's Blue Ledger evidence and Theo's ledger scraps. Marcus loses a major asset. Nina escapes, ashamed. THE CAMPAIGN PIVOTS HERE.",
        "characters":["Marcus","Nina Okafor (Switch)","Vane's men x2 (cutscene)","Vane (voice over comms)"],
        "location":"Foundry catwalk, high above the main floor",
        "min_duration_min":15,
        "objectives":[
            {"id":"obj_nina_calls_meet","text":"Nina Open Lines Marcus — urgent meet at Foundry catwalk","requires":[],"kind":"dialogue"},
            {"id":"obj_go_to_catwalk","text":"Go to the Foundry catwalk","requires":["obj_nina_calls_meet"],"kind":"reach_trigger"},
            {"id":"obj_meet_nina","text":"Meet Nina — she's shaking, armed","requires":["obj_go_to_catwalk"],"kind":"interact"},
            {"id":"obj_nina_confession","text":"Nina confesses: Vane has her sister; she has to fight Marcus","requires":["obj_meet_nina"],"kind":"dialogue"},
            {"id":"obj_phase_1_grappling","text":"Phase 1: Nina Grappling — she apologises throughout","requires":["obj_nina_confession"],"kind":"combat"},
            {"id":"obj_phase_2_desperate","text":"Phase 2: Nina fights desperately (Vane watching)","requires":["obj_phase_1_grappling"],"kind":"combat"},
            {"id":"obj_phase_3_cornered","text":"Phase 3: forced Cornered Fury — but Marcus cannot kill Nina","requires":["obj_phase_2_desperate"],"kind":"combat"},
            {"id":"obj_nina_surrenders","text":"Nina surrenders at 0 health — Vane's men take the Blue Ledger evidence","requires":["obj_phase_3_cornered"],"kind":"dialogue"},
            {"id":"obj_vane_taunt","text":"Hear Vane's voice over comms — 'Thank you, Marcus. You've been very useful.'","requires":["obj_nina_surrenders"],"kind":"dialogue"},
            {"id":"obj_nina_escapes","text":"Nina escapes, ashamed — Marcus loses major assets","requires":["obj_vane_taunt"],"kind":"dialogue"},
            {"id":"obj_aftermath_alone","text":"Aftermath: Marcus is alone on the catwalk — campaign pivots","requires":["obj_nina_escapes"],"kind":"interact"}
        ],
        "required_objectives":["obj_nina_calls_meet","obj_go_to_catwalk","obj_meet_nina","obj_nina_confession","obj_phase_1_grappling","obj_phase_2_desperate","obj_phase_3_cornered","obj_nina_surrenders","obj_vane_taunt","obj_nina_escapes","obj_aftermath_alone"],
        "branch":None,
        "persistent_consequence":"PERMANENT. Marcus loses the Blue Ledger evidence + Theo's ledger scraps. Nina trust set to -10 (she betrayed him, even under coercion). Story flag m38_nina_betrayal = true. The m13_help_switch flag matters here: if Marcus helped Nina in M13, the post-betrayal dialogue is different (she cries; she promises to make it right). M44 (Crown Square) will check m38_nina_betrayal + m13_help_switch to determine if Nina returns. M39 unlocks: Marcus must recover from the loss.",
        "gameplay_tags":["boss_grappling","cornered_fury_forced","permanent","story_flag:m38_nina_betrayal","the_betrayal","campaign_pivot","no_kill_boss","conditional_dialogue:m13_help_switch"],
        "asset_requirements":"Foundry catwalk (high, dramatic lighting); Nina NPC (boss, Grappling, emotional variant); Vane's men NPCs (cutscene only); voice-over audio for Vane (BLOCKED — text subtitle fallback)."
    },
    {
        "id":"M39","title":"Aftermath","district":"FOUNDRY","act":3,
        "canon_purpose":"Marcus recovers. He's lost the Blue Ledger evidence, but he still has his contacts. Linh, Big Pete, Mendez, Mags, Salim, Yuki (if M15 ally), Diego (if M07 spare), Pulse (if M21 rescue) — Marcus's network is still intact. Marcus calls them all. They agree to help him rebuild. Linh reveals Sully's vulnerability: Sully has a daughter in a Crown Square private school — leverage.",
        "characters":["Marcus","Linh","Big Pete","Father Mendez","Mags","Salim","Yuki (conditional)","Diego (conditional)","DJ Pulse (conditional)"],
        "location":"Union hall (rally point)",
        "min_duration_min":10,
        "objectives":[
            {"id":"obj_return_union_hall","text":"Return to the union hall","requires":[],"kind":"reach_trigger"},
            {"id":"obj_call_linh","text":"Call Linh — she's still in","requires":[],"kind":"dialogue"},
            {"id":"obj_call_big_pete","text":"Call Big Pete — union backs Marcus","requires":[],"kind":"dialogue"},
            {"id":"obj_call_mendez","text":"Call Mendez — Hollows backs Marcus","requires":[],"kind":"dialogue"},
            {"id":"obj_call_mags","text":"Call Mags — Ashfield backs Marcus","requires":[],"kind":"dialogue"},
            {"id":"obj_call_salim","text":"Call Salim — Harbor Row backs Marcus","requires":[],"kind":"dialogue"},
            {"id":"obj_call_yuki","text":"[If M15 ally] Call Yuki — she's still in","requires":[],"kind":"dialogue"},
            {"id":"obj_call_diego","text":"[If M07 spare] Call Diego — Harbor Row backchannels open","requires":[],"kind":"dialogue"},
            {"id":"obj_call_pulse","text":"[If M21 rescue] Call Pulse — Neon Mile backchannels open","requires":[],"kind":"dialogue"},
            {"id":"obj_linh_sully_vulnerability","text":"Linh reveals Sully's vulnerability: his daughter in Crown Square private school","requires":["obj_call_linh"],"kind":"dialogue"}
        ],
        "required_objectives":["obj_return_union_hall","obj_call_linh","obj_call_big_pete","obj_call_mendez","obj_call_mags","obj_call_salim","obj_linh_sully_vulnerability"],
        "branch":None,
        "persistent_consequence":"Marcus's network confirmed. Sully's vulnerability (his daughter) becomes leverage for M40 boss fight. Conditional contacts (Yuki, Diego, Pulse) appear in M44 Crown Square if their flags are set. Story thread sully_vulnerability opened.",
        "gameplay_tags":["recovery","dialogue","network_rally","conditional_dialogue:m15_yuki_ally","conditional_dialogue:m07_spare","conditional_dialogue:m21_pulse_rescue","story_thread:sully_vulnerability"],
        "asset_requirements":"Union hall (return visit); phone-call UI for 5-8 contacts; no combat."
    },
    {
        "id":"M40","title":"Engineer's End","district":"FOUNDRY","act":3,
        "canon_purpose":"Boss fight: The Engineer AND Sully. Marcus uses Sully's daughter as leverage (parley first, then combat when Sully refuses). The fight has two phases: Engineer first (with prototype furnace weapons), then Sully (Grappling + Weapon Fighting pipe). After the fight, Marcus takes the Foundry ledger — Foundry is unlocked past. The furnace is shut down (lives saved going forward). Campaign transitions to Crown Square (M41).",
        "characters":["Marcus","The Engineer","Sully","Linh (radio support)","Big Pete (radio support)"],
        "location":"Foundry basement + main floor (boss arena)",
        "min_duration_min":17,
        "objectives":[
            {"id":"obj_use_sully_daughter_leverage","text":"Use Sully's daughter as leverage (parley attempt)","requires":[],"kind":"dialogue"},
            {"id":"obj_sully_refuses","text":"Sully refuses — combat begins","requires":["obj_use_sully_daughter_leverage"],"kind":"dialogue"},
            {"id":"obj_engineer_phase_1","text":"Phase 1: The Engineer with prototype furnace weapons — deplete to 0","requires":[],"kind":"combat"},
            {"id":"obj_engineer_defeated","text":"Engineer defeated","requires":["obj_engineer_phase_1"],"kind":"combat"},
            {"id":"obj_sully_phase_2","text":"Phase 2: Sully (Grappling + pipe) — deplete to 40%","requires":["obj_engineer_defeated"],"kind":"combat"},
            {"id":"obj_sully_phase_3","text":"Phase 3: Sully Cornered Fury — finish him","requires":["obj_sully_phase_2"],"kind":"combat"},
            {"id":"obj_take_foundry_ledger","text":"Take the Foundry ledger (district complete token)","requires":["obj_sully_phase_3"],"kind":"interact"},
            {"id":"obj_shut_down_furnace","text":"Shut down the furnace — lives saved going forward","requires":["obj_take_foundry_ledger"],"kind":"interact"},
            {"id":"obj_decide_sully_fate","text":"DECIDE: kill Sully or spare him (use daughter leverage)","requires":["obj_shut_down_furnace"],"kind":"dialogue"},
            {"id":"obj_linh_call","text":"Linh Open Lines — Foundry is ours; union celebrates","requires":["obj_decide_sully_fate"],"kind":"dialogue"},
            {"id":"obj_leave_foundry","text":"Leave Foundry for Crown Square (campaign transition)","requires":["obj_linh_call"],"kind":"reach_trigger"}
        ],
        "required_objectives":["obj_use_sully_daughter_leverage","obj_sully_refuses","obj_engineer_phase_1","obj_engineer_defeated","obj_sully_phase_2","obj_sully_phase_3","obj_take_foundry_ledger","obj_shut_down_furnace","obj_decide_sully_fate","obj_linh_call","obj_leave_foundry"],
        "branch":{"key":"m40_sully_fate","prompt":"Kill Sully (closure, Heat +5, Exposure +1, leverage token) or spare him (use daughter leverage; he gives you Vane's Crown Square security protocols)?",
                  "options":{"kill":"Kill Sully. Foundry Heat +5. Exposure +1. Leverage token. No Vane security protocols.","spare":"Spare Sully. Use daughter leverage. He gives you Vane's Crown Square security protocols (M45 easier). Mercy token."}},
        "persistent_consequence":"Boss The Engineer AND Sully defeated — fifth district boss clear (dual boss). Foundry district 'unlocked past'. Furnace shut down — Vane's body disposal operation disrupted. Campaign transitions to Crown Square (M41). If spare route: Vane security protocols gained (M45 easier).",
        "gameplay_tags":["boss_weapon:firearm","boss_grappling","cornered_fury_forced","branch:m40_sully_fate","district_complete:foundry","unlock_district:crown_square","transition_act_3","furnace_shut_down","dual_boss"],
        "asset_requirements":"Foundry basement (return visit, boss arena); Engineer NPC (boss, furnace weapons); Sully NPC (boss, Grappling + pipe); furnace prop (shut-down interaction); Foundry ledger prop; campaign-transition cutscene."
    }
]

for m in missions:
    path = os.path.join(OUT_DIR, m["id"] + ".json")
    with open(path, "w") as f:
        json.dump(m, f, indent=2)
    print(f"WROTE {path}  ({len(m['objectives'])} objectives, branch={m.get('branch', None) is not None})")

print(f"\nTotal: {len(missions)} Foundry missions authored. M38 = THE BETRAYAL.")
