#!/usr/bin/env python3
"""build_hollows_missions.py — author M25-M32 Hollows district missions."""
import json, os
OUT_DIR = "/home/z/my-project/leverage/data/missions"
os.makedirs(OUT_DIR, exist_ok=True)

missions = [
    {
        "id":"M25","title":"Saints and Sinners","district":"HOLLOWS","act":2,
        "canon_purpose":"Marcus arrives in Hollows — the poverty ward. Father Mendez runs a small mission church that doubles as a homeless shelter. He's heard Marcus is looking for Theo (Open Line). Mendez hires Marcus to escort a group of 4 shelter residents to a safer location — Vane's men have been press-ganging Hollows residents for Foundry labour. Escort mission with low-pressure combat.",
        "characters":["Marcus","Father Mendez","Shelter residents x4","Vane press-gangers x2"],
        "location":"Hollows mission church + backstreets",
        "min_duration_min":12,
        "objectives":[
            {"id":"obj_arrive_hollows","text":"Arrive in Hollows (interlude I3 transition)","requires":[],"kind":"reach_trigger"},
            {"id":"obj_find_church","text":"Find Father Mendez's mission church","requires":["obj_arrive_hollows"],"kind":"reach_trigger"},
            {"id":"obj_meet_mendez","text":"Meet Father Mendez","requires":["obj_find_church"],"kind":"interact"},
            {"id":"obj_hear_brief","text":"Hear the brief: escort 4 residents to the secondary shelter","requires":["obj_meet_mendez"],"kind":"dialogue"},
            {"id":"obj_start_escort","text":"Begin escort (4 NPCs follow Marcus)","requires":["obj_hear_brief"],"kind":"reach_trigger"},
            {"id":"obj_escort_checkpoint_1","text":"Escort checkpoint 1: alley crossing","requires":["obj_start_escort"],"kind":"reach_trigger"},
            {"id":"obj_escort_combat","text":"Fight off 2 Vane press-gangers","requires":["obj_escort_checkpoint_1"],"kind":"combat"},
            {"id":"obj_escort_checkpoint_2","text":"Escort checkpoint 2: drainage culvert","requires":["obj_escort_combat"],"kind":"reach_trigger"},
            {"id":"obj_arrive_secondary_shelter","text":"Arrive at the secondary shelter — all 4 residents safe","requires":["obj_escort_checkpoint_2"],"kind":"reach_trigger"}
        ],
        "required_objectives":["obj_arrive_hollows","obj_find_church","obj_meet_mendez","obj_hear_brief","obj_start_escort","obj_escort_checkpoint_1","obj_escort_combat","obj_escort_checkpoint_2","obj_arrive_secondary_shelter"],
        "branch":None,
        "persistent_consequence":"Father Mendez trust +5 (Open Line). Marcus learns Vane is press-ganging Hollows residents for Foundry labour — story thread opened (feeds M33 Act 3 Foundry opener). M26 unlocks: Mendez names Old Sook as the informant who knows Theo's last route.",
        "gameplay_tags":["escort","introduce_npc:father_mendez","introduce_district:hollows","story_thread:vane_press_ganging","low_pressure_encounter"],
        "asset_requirements":"Hollows mission church (small, worn); 4 shelter resident NPCs (variants); 2 press-ganger NPCs; backstreet escort route with 2 checkpoints; secondary shelter prop."
    },
    {
        "id":"M26","title":"Old Sook's Tale","district":"HOLLOWS","act":2,
        "canon_purpose":"Old Sook is a Hollows institution — an old woman who knows everything that happens in the district. Mendez vouches for Marcus. Sook tells Marcus that Theo came through Hollows three weeks ago asking about 'special shipments'. She gives Marcus a name (Sully — confirms M23 intel if deal route) and a place (the Hollows Pit, an underground fighting ring). Sook wants payment: a small favour — deliver a package to her granddaughter Mara.",
        "characters":["Marcus","Father Mendez","Old Sook","Mara (referenced)"],
        "location":"Sook's apartment, Hollows tenement block",
        "min_duration_min":9,
        "objectives":[
            {"id":"obj_mendez_vouch","text":"Get Mendez to vouch for you with Sook","requires":[],"kind":"dialogue"},
            {"id":"obj_find_sook_apartment","text":"Find Sook's apartment in the tenement","requires":["obj_mendez_vouch"],"kind":"reach_trigger"},
            {"id":"obj_meet_sook","text":"Meet Old Sook","requires":["obj_find_sook_apartment"],"kind":"interact"},
            {"id":"obj_sook_price","text":"Sook's price: deliver a package to her granddaughter Mara","requires":["obj_meet_sook"],"kind":"dialogue"},
            {"id":"obj_accept_price","text":"Accept the price","requires":["obj_sook_price"],"kind":"dialogue"},
            {"id":"obj_hear_sook_tale","text":"Hear Sook's tale: Theo came through 3 weeks ago, asked about 'special shipments'","requires":["obj_accept_price"],"kind":"dialogue"},
            {"id":"obj_get_sully_name","text":"Get the name Sully (confirms M23 deal-route intel OR new intel if M23 refuse-route)","requires":["obj_hear_sook_tale"],"kind":"interact"},
            {"id":"obj_get_pit_location","text":"Get the Hollows Pit location (underground fighting ring)","requires":["obj_hear_sook_tale"],"kind":"interact"},
            {"id":"obj_deliver_package","text":"Deliver Sook's package to Mara","requires":["obj_get_pit_location"],"kind":"reach_trigger"}
        ],
        "required_objectives":["obj_mendez_vouch","obj_find_sook_apartment","obj_meet_sook","obj_sook_price","obj_accept_price","obj_hear_sook_tale","obj_get_sully_name","obj_get_pit_location","obj_deliver_package"],
        "branch":None,
        "persistent_consequence":"Sully name confirmed (or first learned if M23 refuse route). Hollows Pit location unlocked (M30). Mara introduced — she'll be the M28 escort target. Story thread theo_shipment advanced (Sook confirms Theo asked about it).",
        "gameplay_tags":["dialogue","bribe","introduce_npc:old_sook","introduce_npc:mara","story_thread:theo_shipment","unlock:hollows_pit"],
        "asset_requirements":"Sook's apartment (cluttered, dim); Old Sook NPC (elderly, sharp-eyed); package prop; Mara NPC (young, street kid variant)."
    },
    {
        "id":"M27","title":"The Warden's Eye","district":"HOLLOWS","act":2,
        "canon_purpose":"Warden Hali runs a private shelter-prison — officially a homeless shelter, unofficially a press-gang holding pen for Vane. Marcus infiltrates to find evidence of Hali's arrangement with Vane. Stealth mission: avoid Hali's guards, find the prisoner ledger, photograph 5 pages. The ledger reveals Hali hands over 2-3 residents per week to Vane for Foundry labour.",
        "characters":["Marcus","Warden Hali (offscreen)","Hali's guards x2"],
        "location":"Hali's shelter-prison, Hollows east side",
        "min_duration_min":12,
        "objectives":[
            {"id":"obj_get_shelter_location","text":"Get the shelter-prison location from Sook","requires":[],"kind":"dialogue"},
            {"id":"obj_approach_shelter","text":"Approach the shelter (cautious — Hali's guards patrol)","requires":["obj_get_shelter_location"],"kind":"reach_trigger"},
            {"id":"obj_find_entry","text":"Find an entry point (basement window / roof hatch)","requires":["obj_approach_shelter"],"kind":"interact_count","count":1},
            {"id":"obj_avoid_guard_1","text":"Avoid guard 1 (ground floor patrol)","requires":["obj_find_entry"],"kind":"reach_trigger"},
            {"id":"obj_find_office","text":"Find Hali's office","requires":["obj_avoid_guard_1"],"kind":"reach_trigger"},
            {"id":"obj_pick_office_lock","text":"Pick the office lock (8-second timer)","requires":["obj_find_office"],"kind":"interact"},
            {"id":"obj_avoid_guard_2","text":"Avoid guard 2 (office corridor patrol)","requires":["obj_pick_office_lock"],"kind":"reach_trigger"},
            {"id":"obj_find_prisoner_ledger","text":"Find the prisoner ledger","requires":["obj_avoid_guard_2"],"kind":"interact"},
            {"id":"obj_photograph_ledger","text":"Photograph 5 ledger pages (Hali hands 2-3 residents/week to Vane)","requires":["obj_find_prisoner_ledger"],"kind":"interact_count","count":5},
            {"id":"obj_escape_shelter","text":"Escape the shelter before the guard rotation","requires":["obj_photograph_ledger"],"kind":"reach_trigger"}
        ],
        "required_objectives":["obj_get_shelter_location","obj_approach_shelter","obj_find_entry","obj_avoid_guard_1","obj_find_office","obj_pick_office_lock","obj_avoid_guard_2","obj_find_prisoner_ledger","obj_photograph_ledger","obj_escape_shelter"],
        "branch":None,
        "persistent_consequence":"Hard evidence: Hali hands 2-3 Hollows residents per week to Vane for Foundry labour. Blue Ledger link added. Story thread vane_press_ganging confirmed (M25 opened). M28 unlocks: Marcus knows Mara is on Hali's next-week list.",
        "gameplay_tags":["stealth","infiltrate","blue_ledger_link","story_thread:vane_press_ganging_confirmed","unlock:m28_mara_rescue"],
        "asset_requirements":"Shelter-prison exterior (foreboding); 2 floors + basement; 2 guard NPCs with patrol routes; Hali's office (desk, lamp, safe, ledger); 5 photographable pages; lockpick minigame."
    },
    {
        "id":"M28","title":"Mara's Run","district":"HOLLOWS","act":2,
        "canon_purpose":"Marcus knows from M27 that Mara (Sook's granddaughter, M26) is on Hali's next-week list. He has 3 days to get her out of Hollows. Escort mission under pressure: Hali's people are looking for Marcus after M27. Marcus must move Mara across the district to Mendez's church (safe house) without being spotted by Hali's patrols. If spotted, combat with Hali's enforcers.",
        "characters":["Marcus","Mara","Hali's enforcers x2","Father Mendez"],
        "location":"Hollows backstreets, drainage, church",
        "min_duration_min":14,
        "objectives":[
            {"id":"obj_warn_mara","text":"Warn Mara she's on Hali's list","requires":[],"kind":"dialogue"},
            {"id":"obj_plan_route","text":"Plan the escape route with Mara (3 route options)","requires":["obj_warn_mara"],"kind":"interact_count","count":1},
            {"id":"obj_start_run","text":"Begin Mara's run — Hali's patrols are out","requires":["obj_plan_route"],"kind":"reach_trigger"},
            {"id":"obj_run_checkpoint_1","text":"Run checkpoint 1: drainage culvert (avoid patrol A)","requires":["obj_start_run"],"kind":"reach_trigger"},
            {"id":"obj_run_checkpoint_2","text":"Run checkpoint 2: tenement crossing (avoid patrol B)","requires":["obj_run_checkpoint_1"],"kind":"reach_trigger"},
            {"id":"obj_run_spotted","text":"[If spotted] Fight Hali's enforcers","requires":["obj_run_checkpoint_2"],"kind":"combat"},
            {"id":"obj_run_checkpoint_3","text":"Run checkpoint 3: church approach","requires":["obj_run_checkpoint_2"],"kind":"reach_trigger"},
            {"id":"obj_arrive_church","text":"Arrive at Mendez's church — Mara is safe","requires":["obj_run_checkpoint_3"],"kind":"reach_trigger"},
            {"id":"obj_mendez_thanks","text":"Mendez thanks Marcus; gives him the church as a future safehouse","requires":["obj_arrive_church"],"kind":"dialogue"}
        ],
        "required_objectives":["obj_warn_mara","obj_plan_route","obj_start_run","obj_run_checkpoint_1","obj_run_checkpoint_2","obj_run_checkpoint_3","obj_arrive_church","obj_mendez_thanks"],
        "branch":None,
        "persistent_consequence":"Mara safe. Mendez trust +10 (high). Mendez's church becomes a permanent safehouse fast-travel point (Hollows). M29 unlocks: Mendez offers a confession that ties to Vane.",
        "gameplay_tags":["escort","escort_high_priority","stealth","unlock:safehouse:hollows_church","trust:father_mendez"],
        "asset_requirements":"3 escape route variants (drainage, tenement, church approach); Mara NPC (following); 2 Hali enforcer NPCs; patrol sight cones; Mendez's church interior."
    },
    {
        "id":"M29","title":"Confession","district":"HOLLOWS","act":2,
        "canon_purpose":"Father Mendez, in gratitude for Mara's rescue, makes a confession: 20 years ago, he was a Vane bagman. He helped Vane establish the press-gang network that became Hollows' curse. He gives Marcus a name — Augustin Vane himself, and a place — Vane's Crown Square penthouse (M45 foreshadow). This is the campaign's first direct Vane name-drop. Marcus also learns Vane has a 'shipments ledger' that tracks every person Vane has disappeared.",
        "characters":["Marcus","Father Mendez"],
        "location":"Mendez's church, confessional booth",
        "min_duration_min":8,
        "objectives":[
            {"id":"obj_mendez_invites","text":"Mendez invites Marcus to the confessional","requires":[],"kind":"dialogue"},
            {"id":"obj_enter_confessional","text":"Enter the confessional booth","requires":["obj_mendez_invites"],"kind":"interact"},
            {"id":"obj_hear_confession","text":"Hear Mendez's confession — he was a Vane bagman 20 years ago","requires":["obj_enter_confessional"],"kind":"dialogue"},
            {"id":"obj_hear_vane_name","text":"Hear the name Augustin Vane (first direct Vane name-drop)","requires":["obj_hear_confession"],"kind":"interact"},
            {"id":"obj_hear_penthouse","text":"Hear Vane's Crown Square penthouse location (M45 foreshadow)","requires":["obj_hear_vane_name"],"kind":"interact"},
            {"id":"obj_hear_shipments_ledger","text":"Hear about Vane's shipments ledger (tracks every disappeared person)","requires":["obj_hear_vane_name"],"kind":"interact"},
            {"id":"obj_decide_absolve","text":"DECIDE: absolve Mendez or refuse","requires":["obj_hear_shipments_ledger"],"kind":"dialogue"}
        ],
        "required_objectives":["obj_mendez_invites","obj_enter_confessional","obj_hear_confession","obj_hear_vane_name","obj_hear_penthouse","obj_hear_shipments_ledger","obj_decide_absolve"],
        "branch":{"key":"m29_absolve_mendez","prompt":"Absolve Mendez (mercy token, Mendez trust +5, he gives you a Vane contact) or refuse (no mercy, Mendez trust -5, he gives nothing more)?",
                  "options":{"absolve":"Absolve Mendez. Mercy token. Mendez trust +5. He gives you a Vane contact in Foundry (Linh — confirms M11 intel route).","refuse":"Refuse. No mercy token. Mendez trust -5. No further intel. Mendez survives but stops helping."}},
        "persistent_consequence":"PERMANENT. First direct Augustin Vane name-drop. Vane's Crown Square penthouse location (M45 foreshadow). Vane's shipments ledger revealed (M48 ending objective — Marcus must take it to expose Vane). Absolve route: mercy token, Linh contact confirmed for Act 3. Refuse route: no Linh contact.",
        "gameplay_tags":["dialogue","revelation","introduce_org:vane_direct","branch:m29_absolve_mendez","permanent","mercy_branch","story_thread:vane_shipments_ledger","unlock:m45_penthouse"],
        "asset_requirements":"Confessional booth interior (intimate, dim); Mendez NPC (vulnerable variant); no combat."
    },
    {
        "id":"M30","title":"The Hollows Pit","district":"HOLLOWS","act":2,
        "canon_purpose":"Marcus goes to the Hollows Pit (M26 location) — an underground fighting ring run by Vane loyalists. He fights in 3 matches to earn the trust of the Pit's bookmaker, who knows where the shipments ledger is kept. Third match is against a Drunken Fighting master — Marcus gets beaten, then taught: Drunken Fighting discipline unlocks. The bookmaker gives Marcus the location of the shipments ledger's next move.",
        "characters":["Marcus","Pit bookmaker","Pit fighters x3","Drunken master"],
        "location":"Hollows Pit (underground fighting ring)",
        "min_duration_min":14,
        "objectives":[
            {"id":"obj_enter_pit","text":"Enter the Hollows Pit (underground fighting ring)","requires":[],"kind":"reach_trigger"},
            {"id":"obj_meet_bookmaker","text":"Meet the bookmaker — fight 3 matches to earn trust","requires":["obj_enter_pit"],"kind":"interact"},
            {"id":"obj_match_1","text":"Match 1: pit brawler — win","requires":["obj_meet_bookmaker"],"kind":"combat"},
            {"id":"obj_match_2","text":"Match 2: pit knife-fighter — win","requires":["obj_match_1"],"kind":"combat"},
            {"id":"obj_match_3_drunken_master","text":"Match 3: Drunken master — lose (scripted)","requires":["obj_match_2"],"kind":"combat"},
            {"id":"obj_drunken_master_teaches","text":"Drunken master teaches Marcus — Drunken Fighting discipline unlocks","requires":["obj_match_3_drunken_master"],"kind":"interact"},
            {"id":"obj_bookmaker_trust","text":"Bookmaker trusts Marcus now — gives the shipments ledger next-move location","requires":["obj_drunken_master_teaches"],"kind":"dialogue"},
            {"id":"obj_leave_pit","text":"Leave the Pit","requires":["obj_bookmaker_trust"],"kind":"reach_trigger"}
        ],
        "required_objectives":["obj_enter_pit","obj_meet_bookmaker","obj_match_1","obj_match_2","obj_match_3_drunken_master","obj_drunken_master_teaches","obj_bookmaker_trust","obj_leave_pit"],
        "branch":None,
        "persistent_consequence":"Drunken Fighting discipline unlocked (4th of 5). Shipments ledger next-move location learned — feeds M32 (boss Warden Hali has the ledger fragment). The Pit becomes a recurring side activity (fight-for-cash).",
        "gameplay_tags":["combat_tutorial","drunken","unlock_discipline:drunken_fighting","story_thread:vane_shipments_ledger_location","unlock:side_activity:pit_fighting"],
        "asset_requirements":"Pit interior (concrete, single bulb, chain-link); 3 pit fighter NPCs (escalating difficulty); Drunken master NPC (old, wiry); bookmaker NPC; crowd ambient NPCs."
    },
    {
        "id":"M31","title":"Sook's Last Hand","district":"HOLLOWS","act":2,
        "canon_purpose":"Old Sook betrayed Marcus — she sold his Hollows movements to Hali. Marcus confronts her. Sook confesses: Vane threatened Mara (the granddaughter from M28). Choice: spare Sook (she gives Marcus a key Vane contact in Crown Square) or kill her (closure; Heat +3; but lose the contact). This is the second M48 ending-gating branch (M14 destroy + M31 spare = Burn It Down).",
        "characters":["Marcus","Old Sook","Mara (referenced)","Vane enforcer (referenced)"],
        "location":"Sook's apartment (return visit)",
        "min_duration_min":9,
        "objectives":[
            {"id":"obj_get_sook_betrayal_evidence","text":"Get evidence of Sook's betrayal (from M32 prep or Hali confrontation)","requires":[],"kind":"interact"},
            {"id":"obj_confront_sook","text":"Confront Sook in her apartment","requires":["obj_get_sook_betrayal_evidence"],"kind":"reach_trigger"},
            {"id":"obj_hear_sook_explanation","text":"Hear Sook's explanation — Vane threatened Mara","requires":["obj_confront_sook"],"kind":"dialogue"},
            {"id":"obj_decide_sook_fate","text":"DECIDE: spare Sook (key Crown Square contact) or kill her (closure, Heat +3)","requires":["obj_hear_sook_explanation"],"kind":"dialogue"},
            {"id":"obj_route_spare","text":"[Spare route] Sook gives Marcus a key Crown Square contact (Sen. Holloway aide)","requires":["obj_decide_sook_fate"],"kind":"dialogue"},
            {"id":"obj_route_kill","text":"[Kill route] Kill Sook; Heat +3; no Crown Square contact","requires":["obj_decide_sook_fate"],"kind":"combat"},
            {"id":"obj_leave_sook_apartment","text":"Leave Sook's apartment","requires":["obj_route_spare","obj_route_kill"],"kind":"reach_trigger"}
        ],
        "required_objectives":["obj_get_sook_betrayal_evidence","obj_confront_sook","obj_hear_sook_explanation","obj_decide_sook_fate","obj_leave_sook_apartment"],
        "branch":{"key":"m31_sook_fate","prompt":"Spare Sook (key Crown Square contact for M41; Burn It Down ending path opened) or kill her (closure, Heat +3, no contact)?",
                  "options":{"spare":"Spare Sook. Mercy token. She gives you Sen. Holloway's aide as a Crown Square contact (M41 hook). M48 Burn It Down ending path opened (combined with M14 destroy).","kill":"Kill Sook. Closure. Heat +3. No Crown Square contact. M41 harder (no aide introduction)."}},
        "persistent_consequence":"PERMANENT. The m31_sook_choice flag is read by M41 (Crown Square opener — easier if spare route) and M48 (Burn It Down ending path requires M14 destroy + M31 spare). Sook's granddaughter Mara survives either way (she's at Mendez's church).",
        "gameplay_tags":["branch:sook_spare","permanent","morality_branch","story_flag:m31_sook_choice","ending_path:burn_it_down","heat_spike"],
        "asset_requirements":"Sook's apartment (return visit); Sook NPC (cornered variant); no environmental change."
    },
    {
        "id":"M32","title":"Warden's Verdict","district":"HOLLOWS","act":2,
        "canon_purpose":"Boss fight: Warden Hali. Marcus returns to Hali's shelter-prison (M27 location) to take the shipments ledger fragment Hali keeps. The fight takes place in the shelter's common room and yard. Hali uses a heavy staff (Weapon Fighting variant). If M28 Mara rescue happened, several shelter residents help Marcus during the fight (distraction). After the fight, Marcus takes the ledger fragment — Hollows is unlocked past. Campaign transitions to Foundry (M33).",
        "characters":["Marcus","Warden Hali","Shelter residents (M28 allies, if any)","Hali's guards x2"],
        "location":"Hali's shelter-prison (return visit)",
        "min_duration_min":15,
        "objectives":[
            {"id":"obj_return_to_shelter","text":"Return to Hali's shelter-prison","requires":[],"kind":"reach_trigger"},
            {"id":"obj_hali_taunt","text":"Hear Hali's taunt — 'You think taking Mara broke me? She was nothing.'","requires":["obj_return_to_shelter"],"kind":"dialogue"},
            {"id":"obj_resident_aid","text":"[If M28 done] Shelter residents distract Hali's guards","requires":["obj_hali_taunt"],"kind":"interact"},
            {"id":"obj_guards_combat","text":"Fight Hali's 2 guards","requires":["obj_hali_taunt"],"kind":"combat"},
            {"id":"obj_phase_1_staff","text":"Phase 1: Hali with staff (Weapon Fighting) — deplete to 40%","requires":["obj_guards_combat"],"kind":"combat"},
            {"id":"obj_phase_2_yard","text":"Phase 2: fight moves to the yard — environmental hazards (drainage grate, fence)","requires":["obj_phase_1_staff"],"kind":"combat"},
            {"id":"obj_phase_3_cornered","text":"Phase 3: Hali's Cornered Fury (forced)","requires":["obj_phase_2_yard"],"kind":"combat"},
            {"id":"obj_take_hali_ledger","text":"Take Hali's ledger fragment (district complete token)","requires":["obj_phase_3_cornered"],"kind":"interact"},
            {"id":"obj_decide_hali_fate","text":"DECIDE: kill Hali or spare her","requires":["obj_take_hali_ledger"],"kind":"dialogue"},
            {"id":"obj_mendez_call","text":"Mendez Open Lines — backchannels open; he's heard","requires":["obj_decide_hali_fate"],"kind":"dialogue"},
            {"id":"obj_leave_hollows","text":"Leave Hollows for Foundry (campaign transition)","requires":["obj_mendez_call"],"kind":"reach_trigger"}
        ],
        "required_objectives":["obj_return_to_shelter","obj_hali_taunt","obj_guards_combat","obj_phase_1_staff","obj_phase_2_yard","obj_phase_3_cornered","obj_take_hali_ledger","obj_decide_hali_fate","obj_mendez_call","obj_leave_hollows"],
        "branch":{"key":"m32_hali_fate","prompt":"Kill Hali (Heat +5, Exposure +1, leverage token) or spare her (mercy token; she gives you a Vane Foundry contact)?",
                  "options":{"kill":"Kill Hali. Hollows Heat +5. Exposure tier +1. Leverage token. She does not return.","spare":"Spare Hali. Mercy token. She gives you a Vane Foundry contact (Big Pete — M33 easier)."}},
        "persistent_consequence":"Boss Warden Hali defeated — fourth district boss clear. Hollows district 'unlocked past' (fast-travel point). Campaign transitions to Foundry (M33). The Sully name (M23/M26) and the Linh name (M11 intel / M29 absolve) are the Act 3 Foundry opener hooks.",
        "gameplay_tags":["boss_brawler","cornered_fury_forced","branch:m32_hali_fate","district_complete:hollows","unlock_district:foundry","transition_act_2"],
        "asset_requirements":"Shelter-prison return visit (common room + yard); Hali NPC (boss, heavy staff); 2 guard NPCs; staff weapon prop; ledger fragment prop; campaign-transition cutscene."
    }
]

for m in missions:
    path = os.path.join(OUT_DIR, m["id"] + ".json")
    with open(path, "w") as f:
        json.dump(m, f, indent=2)
    print(f"WROTE {path}  ({len(m['objectives'])} objectives, branch={m.get('branch', None) is not None})")

print(f"\nTotal: {len(missions)} Hollows missions authored.")
