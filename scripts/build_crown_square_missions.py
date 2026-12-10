#!/usr/bin/env python3
"""build_crown_square_missions.py — author M41-M48 Crown Square district missions.
Act 3 finale. Includes M46 THEO REVELATION, M47 finale branch, M48 Vane finale + 4 endings.
"""
import json, os
OUT_DIR = "/home/z/my-project/leverage/data/missions"
os.makedirs(OUT_DIR, exist_ok=True)

missions = [
    {
        "id":"M41","title":"The Old Money","district":"CROWN_SQUARE","act":3,
        "canon_purpose":"Marcus arrives in Crown Square — old money, marble, glass. Sen. Holloway is the political face of Vane (M31 spare route gives his aide as contact; otherwise harder). Marcus's goal: build leverage on Holloway to get access to Vane's penthouse (M45). Holloway is hosting a campaign fundraiser. Marcus attends (cover: Mags gets him a catering uniform). Social engineering mission: photograph Holloway meeting Vane's lawyer, plant a listening device.",
        "characters":["Marcus","Sen. Holloway","Holloway's aide (if M31 spare)","Vane's lawyer","Mags (cover help)"],
        "location":"Crown Square fundraiser venue (Holloway estate)",
        "min_duration_min":13,
        "objectives":[
            {"id":"obj_arrive_crown_square","text":"Arrive at Crown Square (interlude I5 transition)","requires":[],"kind":"reach_trigger"},
            {"id":"obj_mags_cover","text":"Get catering uniform from Mags (cover)","requires":["obj_arrive_crown_square"],"kind":"dialogue"},
            {"id":"obj_use_aide_contact","text":"[If M31 spare] Use the Sen. Holloway aide contact for inside access","requires":["obj_mags_cover"],"kind":"dialogue"},
            {"id":"obj_enter_venue","text":"Enter the fundraiser venue (catering staff entrance)","requires":["obj_mags_cover"],"kind":"reach_trigger"},
            {"id":"obj_find_holloway","text":"Find Sen. Holloway on the floor","requires":["obj_enter_venue"],"kind":"interact"},
            {"id":"obj_observe_lawyer_meet","text":"Observe Holloway meeting Vane's lawyer in the side room","requires":["obj_find_holloway"],"kind":"interact"},
            {"id":"obj_photograph_meeting","text":"Photograph the meeting (3 angles)","requires":["obj_observe_lawyer_meet"],"kind":"interact_count","count":3},
            {"id":"obj_plant_bug","text":"Plant a listening device under the side-room table","requires":["obj_photograph_meeting"],"kind":"interact"},
            {"id":"obj_escape_venue","text":"Escape the venue before the bug is found","requires":["obj_plant_bug"],"kind":"reach_trigger"},
            {"id":"obj_hear_bug_audio","text":"Hear the bug audio: Holloway + lawyer discuss Vane's penthouse security protocols","requires":["obj_escape_venue"],"kind":"dialogue"}
        ],
        "required_objectives":["obj_arrive_crown_square","obj_mags_cover","obj_enter_venue","obj_find_holloway","obj_observe_lawyer_meet","obj_photograph_meeting","obj_plant_bug","obj_escape_venue","obj_hear_bug_audio"],
        "branch":None,
        "persistent_consequence":"Holloway leverage built (Blue Ledger link). Vane penthouse security protocols partially learned (full protocols if M40 spare). M42 unlocks: Councilwoman Rhee offers a back-channel.",
        "gameplay_tags":["dialogue","social_engineering","introduce_npc:sen_holloway","introduce_district:crown_square","blue_ledger_link","conditional:m31_spare","story_thread:vane_penthouse_security"],
        "asset_requirements":"Fundraiser venue (marble, chandeliers, catering kitchen); Sen. Holloway NPC (polished, political); Vane's lawyer NPC; listening device prop; camera prop; Mags cover uniform."
    },
    {
        "id":"M42","title":"Rhee's Bargain","district":"CROWN_SQUARE","act":3,
        "canon_purpose":"Councilwoman Rhee is the only Crown Square politician not in Vane's pocket. She Open Lines Marcus: she wants Vane gone as much as he does, but she can't be seen working with him. She offers a back-channel: she'll give Marcus the Vane penthouse building codes IF Marcus agrees to expose Vane publicly (which serves her political career). Choice: take Rhee's deal (penthouse codes, but obligation to expose Vane — feeds Burn It Down ending) or refuse (no codes, M45 infiltration harder, but no obligation).",
        "characters":["Marcus","Councilwoman Rhee"],
        "location":"Rhee's private office, Crown Square municipal building",
        "min_duration_min":9,
        "objectives":[
            {"id":"obj_rhee_call","text":"Rhee Open Lines Marcus — back-channel offer","requires":[],"kind":"dialogue"},
            {"id":"obj_meet_rhee","text":"Meet Rhee at her private office","requires":[],"kind":"reach_trigger"},
            {"id":"obj_hear_rhee_offer","text":"Hear Rhee's offer: penthouse codes for public Vane exposure","requires":[],"kind":"dialogue"},
            {"id":"obj_decide_rhee_deal","text":"DECIDE: take Rhee's deal (codes + exposure obligation) or refuse","requires":["obj_hear_rhee_offer"],"kind":"dialogue"},
            {"id":"obj_route_take","text":"[Take route] Take the deal — penthouse codes received; Burn It Down ending path advanced","requires":["obj_decide_rhee_deal"],"kind":"dialogue"},
            {"id":"obj_route_refuse","text":"[Refuse route] Refuse — no codes; M45 harder; no exposure obligation","requires":["obj_decide_rhee_deal"],"kind":"dialogue"}
        ],
        "required_objectives":["obj_rhee_call","obj_meet_rhee","obj_hear_rhee_offer","obj_decide_rhee_deal"],
        "branch":{"key":"m42_rhee_deal","prompt":"Take Rhee's deal (penthouse codes + obligation to expose Vane publicly = Burn It Down ending path) or refuse (no codes, M45 harder, no obligation)?",
                  "options":{"take":"Take the deal. Penthouse building codes. Obligation: expose Vane publicly (M48 Burn It Down ending path advanced). Rhee trust +5.","refuse":"Refuse. No codes. M45 infiltration harder (must crack security manually). No exposure obligation. Rhee trust 0."}},
        "persistent_consequence":"Take route: penthouse codes gained (M45 easier); Burn It Down ending path advanced; Rhee trust +5. Refuse route: no codes (M45 harder); no obligation. Either way, Rhee becomes a recurring contact.",
        "gameplay_tags":["dialogue","branch:rhee_deal","ending_path:burn_it_down","introduce_npc:councilwoman_rhee","story_thread:vane_penthouse_codes"],
        "asset_requirements":"Rhee's office (clean, modern, municipal); Rhee NPC (sharp, political); no combat."
    },
    {
        "id":"M43","title":"The Long Walk","district":"CROWN_SQUARE","act":3,
        "canon_purpose":"Public set-piece. Marcus walks through Crown Square's main plaza to meet a Vane intermediary who claims to want peace. It's a trap — Vane's enforcers attack in the open, in front of civilians. Police response escalates Heat. Marcus must fight through 3 waves + escape. The civilians react (some film, some flee, some help). Exposure tier rises by 1.",
        "characters":["Marcus","Vane enforcers x6 (3 waves)","Crown Square civilians","Police (Heat response)"],
        "location":"Crown Square main plaza",
        "min_duration_min":12,
        "objectives":[
            {"id":"obj_walk_to_plaza","text":"Walk to Crown Square main plaza for the meet","requires":[],"kind":"reach_trigger"},
            {"id":"obj_meet_intermediary","text":"Meet the Vane intermediary (he's nervous)","requires":[],"kind":"interact"},
            {"id":"obj_ambush_wave_1","text":"Ambush wave 1: 2 enforcers — civilians scatter","requires":["obj_meet_intermediary"],"kind":"combat"},
            {"id":"obj_ambush_wave_2","text":"Ambush wave 2: 2 enforcers + police arrive (Heat spike)","requires":["obj_ambush_wave_1"],"kind":"combat"},
            {"id":"obj_ambush_wave_3","text":"Ambush wave 3: 2 enforcers (Vane's best)","requires":["obj_ambush_wave_2"],"kind":"combat"},
            {"id":"obj_civilian_reaction","text":"Civilian reaction: some film Marcus (Exposure tier +1)","requires":["obj_ambush_wave_3"],"kind":"interact"},
            {"id":"obj_escape_plaza","text":"Escape the plaza before police backup arrives","requires":["obj_civilian_reaction"],"kind":"reach_trigger"}
        ],
        "required_objectives":["obj_walk_to_plaza","obj_meet_intermediary","obj_ambush_wave_1","obj_ambush_wave_2","obj_ambush_wave_3","obj_civilian_reaction","obj_escape_plaza"],
        "branch":None,
        "persistent_consequence":"Exposure tier +1 (civilians filmed Marcus). Heat spike (Crown Square Heat +5). Marcus is now publicly known as Vane's enemy. M44 unlocks: if Nina trust conditions met, she returns.",
        "gameplay_tags":["combat","crowd","heat_spike","exposure_increase","public_set_piece","story_flag:m43_public_exposure"],
        "asset_requirements":"Crown Square main plaza (open, marble, fountain); 6 enforcer NPCs (3 waves); civilian NPCs (filming, fleeing); police NPCs (Heat response); escape route."
    },
    {
        "id":"M44","title":"Switch Returns","district":"CROWN_SQUARE","act":3,
        "canon_purpose":"CONDITIONAL mission. Only appears if Nina trust ≥ +10 at M38 (the betrayal) AND M13 help route. Nina has been hiding since M38, wracked with guilt. She Open Lines Marcus: she's found Vane's shipments ledger location (the one Marcus lost in M38). She wants to make it right. Marcus meets her. She gives him the ledger location AND her sister (Vane's hostage) is freed by Marcus's network. Nina becomes a full ally again — her trust resets to +15.",
        "characters":["Marcus","Nina Okafor (Switch)","Nina's sister (rescued)"],
        "location":"Crown Square safehouse",
        "min_duration_min":8,
        "objectives":[
            {"id":"obj_nina_calls_again","text":"Nina Open Lines Marcus — she's found the shipments ledger location","requires":[],"kind":"dialogue"},
            {"id":"obj_decide_meet_nina","text":"DECIDE: meet Nina (forgive) or refuse (hold grudge)","requires":[],"kind":"dialogue"},
            {"id":"obj_route_meet","text":"[Meet route] Go to the Crown Square safehouse","requires":["obj_decide_meet_nina"],"kind":"reach_trigger"},
            {"id":"obj_meet_nina_again","text":"Meet Nina — she's been tracking the ledger","requires":["obj_route_meet"],"kind":"interact"},
            {"id":"obj_nina_apology","text":"Hear Nina's apology — Vane had her sister","requires":["obj_meet_nina_again"],"kind":"dialogue"},
            {"id":"obj_nina_gives_ledger_location","text":"Nina gives Marcus the shipments ledger location (Crown Square Vane archive)","requires":["obj_nina_apology"],"kind":"interact"},
            {"id":"obj_nina_sister_freed","text":"Marcus's network frees Nina's sister (offscreen, M39 contacts deliver)","requires":["obj_nina_gives_ledger_location"],"kind":"dialogue"},
            {"id":"obj_nina_trust_reset","text":"Nina trust resets to +15 — full ally","requires":["obj_nina_sister_freed"],"kind":"dialogue"},
            {"id":"obj_route_refuse","text":"[Refuse route] Refuse — Nina stays in hiding; no ledger location","requires":["obj_decide_meet_nina"],"kind":"dialogue"}
        ],
        "required_objectives":["obj_nina_calls_again","obj_decide_meet_nina"],
        "branch":{"key":"m44_forgive_nina","prompt":"Forgive Nina (meet her; she gives ledger location; trust resets to +15) or refuse (hold grudge; no ledger location; Hidden Debt Paid ending path closed)?",
                  "options":{"forgive":"Forgive. Meet Nina. She gives shipments ledger location. Nina's sister freed. Nina trust +15. Hidden Debt Paid ending path OPENED.","refuse":"Refuse. Hold grudge. Nina stays in hiding. No ledger location. Hidden Debt Paid ending path CLOSED."}},
        "persistent_consequence":"PERMANENT. Forgive route: Nina trust +15; shipments ledger location gained (M48 ending objective); Hidden Debt Paid ending path opened. Refuse route: Nina gone; no ledger location; Hidden Debt Paid closed. The m13_help_switch + m38_nina_betrayal + m44_forgive_nina chain determines M48 ending accessibility.",
        "gameplay_tags":["conditional","branch:nina_returns","conditional_dialogue:m13_help_switch","conditional_dialogue:m38_nina_betrayal","ending_path:hidden_debt_paid","trust_gate:switch_final","permanent"],
        "asset_requirements":"Crown Square safehouse (small, private); Nina NPC (emotional, relieved variant); Nina's sister NPC (rescued); phone-call UI."
    },
    {
        "id":"M45","title":"Vane's Door","district":"CROWN_SQUARE","act":3,
        "canon_purpose":"Infiltrate Vane's Crown Square penthouse. The penthouse is a fortress: doormen, security system, guards. Marcus uses the building codes (M42 take route OR M40 spare route OR cracked manually). 3 floors of stealth + 1 combat phase. The penthouse itself is opulent — Vane's office has the shipments ledger (if M44 forgive) OR Marcus must search for it.",
        "characters":["Marcus","Vane's guards x4","Vane (offscreen)"],
        "location":"Vane's Crown Square penthouse (3 floors + office)",
        "min_duration_min":15,
        "objectives":[
            {"id":"obj_get_building_codes","text":"Get building codes (M42 take OR M40 spare OR crack manually)","requires":[],"kind":"dialogue"},
            {"id":"obj_enter_building","text":"Enter Vane's building (service entrance)","requires":[],"kind":"reach_trigger"},
            {"id":"obj_avoid_floor_1","text":"Avoid floor 1 security (doorman patrol)","requires":["obj_enter_building"],"kind":"reach_trigger"},
            {"id":"obj_avoid_floor_2","text":"Avoid floor 2 (guard patrol + cameras)","requires":["obj_avoid_floor_1"],"kind":"reach_trigger"},
            {"id":"obj_combat_floor_3","text":"Combat: floor 3 guards (2) — stealth failed or chosen","requires":["obj_avoid_floor_2"],"kind":"combat"},
            {"id":"obj_enter_penthouse","text":"Enter the penthouse","requires":["obj_combat_floor_3"],"kind":"reach_trigger"},
            {"id":"obj_search_office","text":"Search Vane's office for the shipments ledger","requires":["obj_enter_penthouse"],"kind":"interact_count","count":3},
            {"id":"obj_find_ledger","text":"Find the shipments ledger (if M44 forgive: known location; else: search)","requires":["obj_search_office"],"kind":"interact"},
            {"id":"obj_find_theo_file","text":"Find Theo's file — Vane knows where Theo is","requires":["obj_find_ledger"],"kind":"interact"},
            {"id":"obj_escape_penthouse","text":"Escape the penthouse before Vane returns","requires":["obj_find_theo_file"],"kind":"reach_trigger"}
        ],
        "required_objectives":["obj_get_building_codes","obj_enter_building","obj_avoid_floor_1","obj_avoid_floor_2","obj_combat_floor_3","obj_enter_penthouse","obj_search_office","obj_find_ledger","obj_find_theo_file","obj_escape_penthouse"],
        "branch":None,
        "persistent_consequence":"Marcus has the shipments ledger (M48 ending objective). Marcus has Theo's location (M46 unlocks). The M45 infiltration success depends on M40 spare + M42 take + M44 forgive (each makes part easier).",
        "gameplay_tags":["stealth","infiltrate","blue_ledger_link","story_thread:theo_location_found","unlock:m46_theo_revelation"],
        "asset_requirements":"3-floor penthouse building (service entrance, doormen, cameras, guards); penthouse office (opulent, desk, safe, files); shipments ledger prop; Theo file prop."
    },
    {
        "id":"M46","title":"Brother","district":"CROWN_SQUARE","act":3,
        "canon_purpose":"THE REVELATION. Marcus goes to the location from Vane's file — a Crown Square apartment. Theo opens the door. He's alive. He's not a prisoner. He's been working with Vane the entire time. THEO WAS COMPLICIT. Theo explains: he discovered the shipments operation, but instead of stopping it, he partnered with Vane to control it — to 'minimise harm'. Marcus is horrified. Theo begs Marcus to take the Vane deal (Vane will let Marcus walk if Marcus hands over the shipments ledger). Choice: accept Theo's plea (hand over ledger; Vane wins; Hidden Debt Paid ending path) or reject (confront Theo; the actual debt is Theo's, not Vane's).",
        "characters":["Marcus","Theo","Vane (voice over comms, optional)"],
        "location":"Theo's Crown Square apartment",
        "min_duration_min":12,
        "objectives":[
            {"id":"obj_go_to_theo_apartment","text":"Go to the address from Vane's file","requires":[],"kind":"reach_trigger"},
            {"id":"obj_knock_door","text":"Knock — Theo opens","requires":["obj_go_to_theo_apartment"],"kind":"interact"},
            {"id":"obj_see_theo_alive","text":"See Theo — alive, calm, not a prisoner","requires":["obj_knock_door"],"kind":"interact"},
            {"id":"obj_hear_theo_confession","text":"Hear Theo's confession — he partnered with Vane to 'minimise harm'","requires":["obj_see_theo_alive"],"kind":"dialogue"},
            {"id":"obj_theo_pleads","text":"Theo pleads: take the Vane deal (hand over ledger; walk away)","requires":["obj_hear_theo_confession"],"kind":"dialogue"},
            {"id":"obj_decide_theo_response","text":"DECIDE: accept Theo's plea (hand over ledger) or reject (the debt is Theo's)","requires":["obj_theo_pleads"],"kind":"dialogue"},
            {"id":"obj_route_accept","text":"[Accept route] Accept — give Theo the ledger; Vane wins; Hidden Debt Paid ending path","requires":["obj_decide_theo_response"],"kind":"interact"},
            {"id":"obj_route_reject","text":"[Reject route] Reject — the debt is Theo's, not Vane's; confront Theo","requires":["obj_decide_theo_response"],"kind":"dialogue"},
            {"id":"obj_route_reject_theo_breaks","text":"[Reject route] Theo breaks — he gives Marcus Vane's penthouse personal security codes","requires":["obj_route_reject"],"kind":"dialogue"}
        ],
        "required_objectives":["obj_go_to_theo_apartment","obj_knock_door","obj_see_theo_alive","obj_hear_theo_confession","obj_theo_pleads","obj_decide_theo_response"],
        "branch":{"key":"m46_theo_response","prompt":"Accept Theo's plea (hand over ledger; Vane wins; Hidden Debt Paid ending) or reject (the debt is Theo's; confront him; Vane finale still ahead)?",
                  "options":{"accept":"Accept. Hand over the ledger. Vane wins. Marcus walks away with Theo. Hidden Debt Paid ending path (the actual debt was Theo's — Marcus chose family over justice).","reject":"Reject. The debt is Theo's. Confront him. Theo breaks, gives Marcus Vane's personal penthouse codes (M48 easier). Vane finale still ahead. Hidden Debt Paid ending path remains open via different route."}},
        "persistent_consequence":"PERMANENT. THE REVELATION: Theo was complicit. m46_theo_revelation = true. m46_theo_choice (accept vs reject) feeds M47 (finale branch) and M48 (ending selector). Accept route: Hidden Debt Paid ending path opened (the actual debt is Theo's — Marcus chose family). Reject route: Vane personal penthouse codes gained (M48 easier); Hidden Debt Paid still possible via M47 'hunt Theo' branch.",
        "gameplay_tags":["dialogue","revelation","PERMANENT","the_revelation","story_flag:m46_theo_revelation","branch:m46_theo_response","ending_path:hidden_debt_paid","campaign_pivot","no_combat"],
        "asset_requirements":"Theo's apartment (modest, Crown Square middle-class); Theo NPC (alive, calm, guilty); no combat; voice-over for Vane (text subtitle fallback)."
    },
    {
        "id":"M47","title":"Reckoning","district":"CROWN_SQUARE","act":3,
        "canon_purpose":"Marcus chooses his finale path. Two branches: CONFRONT VANE (go to his penthouse, end this) or HUNT THEO (Theo escaped with the ledger if M46 accept; Marcus must find him). The confrontation path is the main Vane finale (M48). The hunt path leads to a different M48 variant — Marcus confronting Theo instead of Vane, and Vane wins either way.",
        "characters":["Marcus","Theo (if hunt)","Nina (if M44 forgive, supports Marcus)","Mags, Mendez, Linh (radio support)"],
        "location":"Crown Square — Marcus's safehouse",
        "min_duration_min":9,
        "objectives":[
            {"id":"obj_return_safehouse","text":"Return to the Crown Square safehouse","requires":[],"kind":"reach_trigger"},
            {"id":"obj_decide_finale_path","text":"DECIDE: confront Vane or hunt Theo","requires":[],"kind":"dialogue"},
            {"id":"obj_route_vane","text":"[Vane route] Prepare for Vane penthouse assault","requires":["obj_decide_finale_path"],"kind":"dialogue"},
            {"id":"obj_route_vane_call_nina","text":"[Vane route, if M44 forgive] Call Nina — she'll help in the finale","requires":["obj_route_vane"],"kind":"dialogue"},
            {"id":"obj_route_vane_call_all","text":"[Vane route] Call all surviving allies — they'll create distractions during the assault","requires":["obj_route_vane"],"kind":"dialogue"},
            {"id":"obj_route_hunt","text":"[Hunt route] Track Theo — he fled to the Crown Square metro","requires":["obj_decide_finale_path"],"kind":"reach_trigger"},
            {"id":"obj_route_hunt_find_theo","text":"[Hunt route] Find Theo at the metro platform","requires":["obj_route_hunt"],"kind":"interact"},
            {"id":"obj_route_hunt_dialogue","text":"[Hunt route] Confront Theo — he has the ledger","requires":["obj_route_hunt_find_theo"],"kind":"dialogue"}
        ],
        "required_objectives":["obj_return_safehouse","obj_decide_finale_path"],
        "branch":{"key":"m47_finale_path","prompt":"Confront Vane (assault his penthouse; end this; M48 Vane finale) or hunt Theo (the actual debt is his; M48 Theo finale; Vane wins either way)?",
                  "options":{"vane":"Confront Vane. Penthouse assault. M48 = Vane finale. Standard ending selector (Clean Hands / Iron Hand / Burn It Down / Hidden Debt Paid).","hunt":"Hunt Theo. He fled with the ledger. M48 = Theo finale. Vane wins either way. Hidden Debt Paid ending path (the debt was Theo's)."}},
        "persistent_consequence":"PERMANENT. m47_finale_path determines M48 variant. Vane route: standard M48 boss fight + 4-way ending selector. Hunt route: M48 Theo confrontation; Hidden Debt Paid ending only. The M46 + M47 combo determines which endings are reachable.",
        "gameplay_tags":["branch:finale_path","PERMANENT","story_flag:m47_finale_path","campaign_pivot","conditional_dialogue:m44_forgive_nina"],
        "asset_requirements":"Crown Square safehouse; phone-call UI for allies; metro platform (hunt route); Theo NPC (hunt route)."
    },
    {
        "id":"M48","title":"Cinder","district":"CROWN_SQUARE","act":3,
        "canon_purpose":"FINALE. Two variants based on M47. VANE FINALE (M47 vane route): Marcus assaults Vane's penthouse. Boss fight: Augustin Vane himself — all 5 disciplines available. 4-phase fight (Vane uses each discipline's counter). After the fight, the ending selector fires based on Ledger state + Exposure tier + branch decisions (M14, M21, M23, M31, M38, M46, M47). THEO FINALE (M47 hunt route): Marcus confronts Theo on the metro platform. Theo has the ledger. Dialogue-only finale. Either Marcus forgives (Hidden Debt Paid ending) or executes (Iron Hand ending variant). Vane wins either way in the Theo finale — the organisation continues under new management.",
        "characters":["Marcus","Augustin Vane (Vane finale)","Theo (Theo finale)","Nina (if M44 forgive, Vane finale support)"],
        "location":"Vane's penthouse (Vane finale) / Crown Square metro (Theo finale)",
        "min_duration_min":20,
        "objectives":[
            {"id":"obj_vane_assault_start","text":"[Vane route] Begin the penthouse assault","requires":[],"kind":"reach_trigger"},
            {"id":"obj_vane_ally_distractions","text":"[Vane route] Surviving allies create distractions (Linh, Mendez, Mags, Salim, Yuki/Diego/Pulse conditional)","requires":[],"kind":"dialogue"},
            {"id":"obj_vane_phase_1_brawler","text":"[Vane route] Phase 1: Vane uses Brawler counter — deplete to 25%","requires":[],"kind":"combat"},
            {"id":"obj_vane_phase_2_kickboxing","text":"[Vane route] Phase 2: Vane switches to Kickboxing counter","requires":[],"kind":"combat"},
            {"id":"obj_vane_phase_3_weapon","text":"[Vane route] Phase 3: Vane draws a sword (Weapon Fighting)","requires":[],"kind":"combat"},
            {"id":"obj_vane_phase_4_cornered","text":"[Vane route] Phase 4: Vane's Cornered Fury — finish him","requires":[],"kind":"combat"},
            {"id":"obj_vane_defeated","text":"[Vane route] Vane defeated","requires":[],"kind":"combat"},
            {"id":"obj_ending_selector","text":"[Vane route] Ending selector fires based on Ledger + Exposure + branch decisions","requires":["obj_vane_defeated"],"kind":"dialogue"},
            {"id":"obj_hunt_find_theo_metro","text":"[Hunt route] Find Theo on the metro platform","requires":[],"kind":"reach_trigger"},
            {"id":"obj_hunt_theo_dialogue","text":"[Hunt route] Confront Theo — he has the ledger","requires":[],"kind":"dialogue"},
            {"id":"obj_hunt_decide_theo_fate","text":"[Hunt route] DECIDE: forgive Theo (Hidden Debt Paid) or execute (Iron Hand variant)","requires":[],"kind":"dialogue"},
            {"id":"obj_ending_resolution","text":"FINALE: ending resolution cutscene","requires":["obj_ending_selector","obj_hunt_decide_theo_fate"],"kind":"dialogue"}
        ],
        "required_objectives":["obj_ending_resolution"],
        "branch":{"key":"m48_finale_outcome","prompt":"M48 ending is determined by accumulated branch decisions and M47 finale path. The selector computes one of: Clean Hands, Iron Hand, Burn It Down, Hidden Debt Paid.",
                  "options":{"clean_hands":"Clean Hands: Ledger ≥3 mercy tokens + Exposure ≤2 + M47 vane + M46 reject + spare Vane. Marcus walks away. Theo lives. Vane organisation fractures.","iron_hand":"Iron Hand: Ledger ≥3 leverage tokens used + M47 vane + M48 kill Vane. Marcus kills Vane, takes the organisation. Becomes what he hunted.","burn_it_down":"Burn It Down: Exposure ≥4 OR (M14 destroy + M31 spare) + M47 vane. Marcus burns the Vane network publicly. City underworld collapses.","hidden_debt_paid":"Hidden Debt Paid: M46 accept OR (M44 forgive + M47 hunt + forgive Theo). The actual debt was Theo's. Marcus chose family. Vane wins."}},
        "persistent_consequence":"CAMPAIGN COMPLETE. The ending is recorded in the save file as campaign.ending_path. New Game+ unlocks (carries over discipline unlocks but not story flags). The 4 endings are: Clean Hands, Iron Hand, Burn It Down, Hidden Debt Paid. Each ending has a unique outro cutscene (text + static art fallback; full cinematics BLOCKED on audio device).",
        "gameplay_tags":["boss_finale","ending_branch","cornered_fury_forced","campaign_complete","branch:m48_finale_outcome","conditional:m47_finale_path","four_endings","unlock:new_game_plus"],
        "asset_requirements":"Vane's penthouse (boss arena, opulent); Vane NPC (final boss, all-discipline); metro platform (hunt route); Theo NPC (hunt route); ending-resolution cutscene (4 variants)."
    }
]

for m in missions:
    path = os.path.join(OUT_DIR, m["id"] + ".json")
    with open(path, "w") as f:
        json.dump(m, f, indent=2)
    print(f"WROTE {path}  ({len(m['objectives'])} objectives, branch={m.get('branch', None) is not None})")

print(f"\nTotal: {len(missions)} Crown Square missions authored. M46 = THEO REVELATION. M48 = FINALE + 4 ENDINGS.")
print("ALL 48 MISSIONS NOW AUTHORED.")
