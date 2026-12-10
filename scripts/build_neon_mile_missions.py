#!/usr/bin/env python3
"""build_neon_mile_missions.py — author M17-M24 Neon Mile district missions.
Per master doc canon table. Each mission follows the same JSON schema as Ashfield/Harbor Row.
"""
import json, os

OUT_DIR = "/home/z/my-project/leverage/data/missions"
os.makedirs(OUT_DIR, exist_ok=True)

missions = [
    {
        "id":"M17","title":"Neon Pulse","district":"NEON_MILE","act":2,
        "canon_purpose":"Marcus arrives in Neon Mile. DJ Pulse, a club promoter with debts to Lana Star, hires Marcus to find a missing promoter named Rex. Marcus walks the Neon Mile strip — neon signage, crowds, clubs. First impression of the district's criminal underbelly. The case looks simple. It isn't.",
        "characters":["Marcus","DJ Pulse","Club bouncer"],
        "location":"Neon Mile strip, Pulse's office above Club 88",
        "min_duration_min":11,
        "objectives":[
            {"id":"obj_arrive_neon_mile","text":"Arrive at Neon Mile strip (interlude I2 continuation)","requires":[],"kind":"reach_trigger"},
            {"id":"obj_find_pulse_office","text":"Find DJ Pulse's office above Club 88","requires":["obj_arrive_neon_mile"],"kind":"reach_trigger"},
            {"id":"obj_meet_pulse","text":"Meet DJ Pulse — hear his missing-promoter problem","requires":["obj_find_pulse_office"],"kind":"interact"},
            {"id":"obj_hear_brief","text":"Hear the brief: Rex went missing 3 days ago; Pulse owes Lana Star","requires":["obj_meet_pulse"],"kind":"dialogue"},
            {"id":"obj_walk_strip","text":"Walk the strip — ask at 3 clubs about Rex","requires":["obj_hear_brief"],"kind":"interact_count","count":3},
            {"id":"obj_find_rex_car","text":"Find Rex's car in the Club 88 parking lot","requires":["obj_walk_strip"],"kind":"interact"},
            {"id":"obj_search_car","text":"Search the car — find Lana Star's calling card","requires":["obj_find_rex_car"],"kind":"interact"}
        ],
        "required_objectives":["obj_arrive_neon_mile","obj_find_pulse_office","obj_meet_pulse","obj_hear_brief","obj_walk_strip","obj_find_rex_car","obj_search_car"],
        "branch":None,
        "persistent_consequence":"Marcus learns Lana Star is the power behind Neon Mile. The calling card in Rex's car opens M18. DJ Pulse becomes a recurring Open Line contact.",
        "gameplay_tags":["investigate","club_infiltration","introduce_npc:dj_pulse","introduce_district:neon_mile","story_thread:lana_star"],
        "asset_requirements":"Neon Mile strip exterior (neon signage, crowds, 3 club fronts); Pulse's office (small, messy); Rex's car (parking lot); Lana Star calling card prop."
    },
    {
        "id":"M18","title":"The Lana Star","district":"NEON_MILE","act":2,
        "canon_purpose":"Marcus takes Lana Star's calling card to her club — The Lana Star. The club is a front for Vane money laundering. Lana is polished, dangerous, and immediately figures out Marcus isn't a customer. She offers him a job: find Rex (yes, the same Rex) before her people do. She knows Marcus has been asking. Choice: take Lana's job (cover to investigate) or refuse (open hostility from her goons).",
        "characters":["Marcus","Lana Star","Rex (referenced)","Lana's goons x2"],
        "location":"The Lana Star club, VIP lounge",
        "min_duration_min":12,
        "objectives":[
            {"id":"obj_take_card_to_club","text":"Take the calling card to The Lana Star club","requires":[],"kind":"reach_trigger"},
            {"id":"obj_get_past_bouncer","text":"Get past the bouncer (bribe, fight, or use card)","requires":["obj_take_card_to_club"],"kind":"interact_count","count":1},
            {"id":"obj_enter_vip","text":"Enter the VIP lounge","requires":["obj_get_past_bouncer"],"kind":"reach_trigger"},
            {"id":"obj_meet_lana","text":"Meet Lana Star","requires":["obj_enter_vip"],"kind":"interact"},
            {"id":"obj_hear_lana_offer","text":"Hear Lana's offer: find Rex before her people do","requires":["obj_meet_lana"],"kind":"dialogue"},
            {"id":"obj_decide_lana_job","text":"DECIDE: take Lana's job (cover) or refuse (open hostility)","requires":["obj_hear_lana_offer"],"kind":"dialogue"},
            {"id":"obj_route_accept","text":"[Accept route] Take Lana's retainer — investigate Rex as her agent","requires":["obj_decide_lana_job"],"kind":"dialogue"},
            {"id":"obj_route_refuse","text":"[Refuse route] Refuse; Lana's goons escort you out (Heat +1)","requires":["obj_decide_lana_job"],"kind":"combat"}
        ],
        "required_objectives":["obj_take_card_to_club","obj_get_past_bouncer","obj_enter_vip","obj_meet_lana","obj_hear_lana_offer","obj_decide_lana_job"],
        "branch":{"key":"m18_lana_job","prompt":"Take Lana's job (cover to investigate; she funds you) or refuse (open hostility; Heat +1; harder investigation)?",
                  "options":{"accept":"Take the job. Lana's retainer (cash). Cover to investigate her operation. Lana trust +3.","refuse":"Refuse. Lana's goons attack. Heat +1. No retainer. Investigation is harder but no obligation to Lana."}},
        "persistent_consequence":"Lana trust +/-3 (route-dependent). Either way, Marcus now has access to investigate the club. The Vane money-laundering trail is exposed — Blue Ledger link added. M19 unlocks: Lana's bouncer Rex (the same Rex from M17) is alive and willing to talk.",
        "gameplay_tags":["stealth","social_engineering","branch:m18_lana_job","introduce_npc:lana_star","blue_ledger_link","story_thread:vane_money_laundering"],
        "asset_requirements":"Club interior (main floor + VIP lounge); bouncer NPC; Lana Star NPC (polished, dangerous); 2 goon NPCs; calling card prop; bribe cash prop."
    },
    {
        "id":"M19","title":"Rex's Rules","district":"NEON_MILE","act":2,
        "canon_purpose":"Rex is alive — he's been hiding in the club's back office as Lana's bouncer. He's willing to talk IF Marcus can beat him in a fair fight (Rex's rules: baton-only, no kicking). Combat encounter: Weapon Fighting discipline (baton) unlocks after Rex's first swing. After the fight, Rex reveals Lana's money trail leads to a Vane shell company called Cinder Holdings.",
        "characters":["Marcus","Rex (bouncer)","Lana Star (referenced)"],
        "location":"Club 88 back office / sparring room",
        "min_duration_min":10,
        "objectives":[
            {"id":"obj_find_rex_back_office","text":"Find Rex in the club back office","requires":[],"kind":"reach_trigger"},
            {"id":"obj_rex_proposes_fight","text":"Rex proposes a fair fight (baton-only, no kicking)","requires":["obj_find_rex_back_office"],"kind":"dialogue"},
            {"id":"obj_accept_rules","text":"Accept Rex's rules","requires":["obj_rex_proposes_fight"],"kind":"dialogue"},
            {"id":"obj_combat_phase_1","text":"Combat phase 1: Rex with baton — deplete to 50%","requires":["obj_accept_rules"],"kind":"combat"},
            {"id":"obj_unlock_weapon_fighting","text":"Weapon Fighting discipline (baton) unlocks","requires":["obj_combat_phase_1"],"kind":"interact"},
            {"id":"obj_combat_phase_2","text":"Combat phase 2: Rex escalates — finish the fight","requires":["obj_unlock_weapon_fighting"],"kind":"combat"},
            {"id":"obj_rex_talks","text":"Rex talks: Lana's money trail → Cinder Holdings shell company","requires":["obj_combat_phase_2"],"kind":"dialogue"}
        ],
        "required_objectives":["obj_find_rex_back_office","obj_rex_proposes_fight","obj_accept_rules","obj_combat_phase_1","obj_unlock_weapon_fighting","obj_combat_phase_2","obj_rex_talks"],
        "branch":None,
        "persistent_consequence":"Weapon Fighting discipline (baton) unlocked. Cinder Holdings shell company exposed — major Blue Ledger link, feeds M48 ending selector (Burn It Down path requires this intel). Rex becomes a recurring contact if spared.",
        "gameplay_tags":["combat","weapon:baton","unlock_discipline:weapon_fighting","introduce_npc:rex","blue_ledger_link","story_thread:cinder_holdings"],
        "asset_requirements":"Back office / sparring room; Rex NPC (large, baton); baton weapon prop; combat arena with environmental props; Cinder Holdings document prop."
    },
    {
        "id":"M20","title":"Mr. Kim's Margin","district":"NEON_MILE","act":2,
        "canon_purpose":"Mr. Kim is a Neon Mile loan shark with ties to Vane. Marcus visits his office to ask about Cinder Holdings. Kim won't talk for free — Marcus must either pay off a small debt Kim holds against DJ Pulse (economy system unlocks formally here), or do a job for Kim (retrieve a stolen ledger from a rival). Either path reveals Kim is a Vane money conduit, and Cinder Holdings is the shell.",
        "characters":["Marcus","Mr. Kim","DJ Pulse (referenced)"],
        "location":"Mr. Kim's loan office, Neon Mile side street",
        "min_duration_min":9,
        "objectives":[
            {"id":"obj_find_kim_office","text":"Find Mr. Kim's loan office","requires":[],"kind":"reach_trigger"},
            {"id":"obj_meet_kim","text":"Meet Mr. Kim — hear his terms","requires":["obj_find_kim_office"],"kind":"interact"},
            {"id":"obj_kim_terms","text":"Kim's terms: pay Pulse's debt (cash) or do a job (retrieve stolen ledger)","requires":["obj_meet_kim"],"kind":"dialogue"},
            {"id":"obj_decide_payment","text":"DECIDE: pay the debt or do the job","requires":["obj_kim_terms"],"kind":"dialogue"},
            {"id":"obj_route_pay","text":"[Pay route] Pay Pulse's debt — economy system unlocks","requires":["obj_decide_payment"],"kind":"interact"},
            {"id":"obj_route_job","text":"[Job route] Retrieve the stolen ledger from Kim's rival","requires":["obj_decide_payment"],"kind":"reach_trigger"},
            {"id":"obj_route_job_combat","text":"[Job route] Fight the rival's bodyguard","requires":["obj_route_job"],"kind":"combat"},
            {"id":"obj_route_job_return","text":"[Job route] Return the ledger to Kim","requires":["obj_route_job_combat"],"kind":"interact"},
            {"id":"obj_kim_reveals","text":"Kim reveals: Cinder Holdings is a Vane shell company (Blue Ledger link)","requires":["obj_route_pay","obj_route_job_return"],"kind":"dialogue"}
        ],
        "required_objectives":["obj_find_kim_office","obj_meet_kim","obj_kim_terms","obj_decide_payment","obj_kim_reveals"],
        "branch":{"key":"m20_pay_or_job","prompt":"Pay Pulse's debt (economy system unlocks, fast) or do Kim's job (no cost, combat, slower)?",
                  "options":{"pay":"Pay the debt. Economy system unlocks formally. Kim reveals Cinder Holdings intel immediately.","job":"Do the job. Combat encounter. No cash spent. Kim reveals intel after ledger returned."}},
        "persistent_consequence":"Economy system formally unlocks (pay route) — Marcus can now purchase consumables, weapon upgrades, fast-travel from any district vendor. Cinder Holdings confirmed as Vane shell (Blue Ledger link). M21 unlocks: DJ Pulse goes silent.",
        "gameplay_tags":["dialogue","economy","branch:m20_pay_or_job","unlock:economy","blue_ledger_link"],
        "asset_requirements":"Kim's loan office (small, cluttered, safe); Kim NPC (small, glasses, calculating); stolen ledger prop; bodyguard NPC (job route); cash prop."
    },
    {
        "id":"M21","title":"The Pulse Drops","district":"NEON_MILE","act":2,
        "canon_purpose":"DJ Pulse stops answering the Open Line. Marcus goes to Club 88 and finds it trashed — Lana's people hit it. Pulse is missing. Marcus tracks Pulse's last signal to a Neon Mile back alley. Choice: rescue Pulse openly (Lana hostility, Heat +3) or exploit Pulse's disappearance to grab his client list (intel token, no Pulse rescue).",
        "characters":["Marcus","DJ Pulse (captured)","Lana's goons x2"],
        "location":"Club 88 (trashed) + Neon Mile back alley",
        "min_duration_min":11,
        "objectives":[
            {"id":"obj_pulse_silent","text":"Open Line Pulse — no answer","requires":[],"kind":"dialogue"},
            {"id":"obj_go_to_club_88","text":"Go to Club 88 — find it trashed","requires":["obj_pulse_silent"],"kind":"reach_trigger"},
            {"id":"obj_search_club","text":"Search the trashed club (3 clues)","requires":["obj_go_to_club_88"],"kind":"interact_count","count":3},
            {"id":"obj_find_pulse_signal","text":"Find Pulse's phone signal (back alley coordinates)","requires":["obj_search_club"],"kind":"interact"},
            {"id":"obj_go_to_alley","text":"Go to the back alley","requires":["obj_find_pulse_signal"],"kind":"reach_trigger"},
            {"id":"obj_observe_pulse_captive","text":"Observe Pulse held by 2 of Lana's goons","requires":["obj_go_to_alley"],"kind":"interact"},
            {"id":"obj_decide_pulse_rescue","text":"DECIDE: rescue Pulse openly or exploit to grab his client list","requires":["obj_observe_pulse_captive"],"kind":"dialogue"},
            {"id":"obj_route_rescue","text":"[Rescue route] Fight the 2 goons — free Pulse","requires":["obj_decide_pulse_rescue"],"kind":"combat"},
            {"id":"obj_route_rescue_pulse_thanks","text":"[Rescue route] Pulse thanks Marcus; trust +5; client list shared freely","requires":["obj_route_rescue"],"kind":"dialogue"},
            {"id":"obj_route_exploit","text":"[Exploit route] Sneak past; grab the client list from Pulse's pocket while he's distracted","requires":["obj_decide_pulse_rescue"],"kind":"interact"},
            {"id":"obj_route_exploit_pulse_dies","text":"[Exploit route] Pulse is killed by the goons; you have the list","requires":["obj_route_exploit"],"kind":"dialogue"}
        ],
        "required_objectives":["obj_pulse_silent","obj_go_to_club_88","obj_search_club","obj_find_pulse_signal","obj_go_to_alley","obj_observe_pulse_captive","obj_decide_pulse_rescue"],
        "branch":{"key":"m21_pulse_rescue","prompt":"Rescue Pulse openly (Heat +3, Pulse trust +5, client list freely shared) or exploit his disappearance (Heat 0, intel token, Pulse dies)?",
                  "options":{"rescue":"Rescue Pulse. Combat with 2 goons. Heat +3. Pulse trust +5. Client list shared. Pulse survives as a contact.","exploit":"Exploit. Sneak past. Grab the client list from Pulse's pocket. Heat 0. Intel token. Pulse is killed."}},
        "persistent_consequence":"PERMANENT. The m21_pulse_choice flag is read by M23 (Lana's offer branches on Pulse's fate) and M48 (Clean Hands requires rescue). The client list (either route) is the M22 stealth mission objective.",
        "gameplay_tags":["branch:pulse_rescue","permanent","morality_branch","story_flag:m21_pulse_choice","heat_spike"],
        "asset_requirements":"Trashed Club 88 interior; back alley; Pulse NPC (captive variant); 2 goon NPCs; client list prop; combat arena (rescue route); stealth route (exploit)."
    },
    {
        "id":"M22","title":"Strobe and Shadow","district":"NEON_MILE","act":2,
        "canon_purpose":"Pure stealth mission. Marcus uses Pulse's client list to infiltrate a working nightclub — Neon Mile's hottest spot, Club Euphoria — to photograph Vane's monthly ledger drop. The club is fully operational: crowd, strobes, bouncers. Marcus must move through the crowd, avoid sight cones, photograph 6 pages of the ledger in the manager's office, and exit before the drop ends.",
        "characters":["Marcus","Club crowd (non-combat)","Bouncers x3","Vane courier (referenced)"],
        "location":"Club Euphoria, main floor + manager's office",
        "min_duration_min":13,
        "objectives":[
            {"id":"obj_use_client_list","text":"Use Pulse's client list to get past Club Euphoria's door","requires":[],"kind":"interact"},
            {"id":"obj_enter_club","text":"Enter Club Euphoria (working nightclub — crowd, strobes)","requires":["obj_use_client_list"],"kind":"reach_trigger"},
            {"id":"obj_blend_with_crowd","text":"Blend with the crowd — move to the back corridor","requires":["obj_enter_club"],"kind":"reach_trigger"},
            {"id":"obj_avoid_bouncer_1","text":"Avoid bouncer 1 (sight cone through dance floor)","requires":["obj_blend_with_crowd"],"kind":"reach_trigger"},
            {"id":"obj_avoid_bouncer_2","text":"Avoid bouncer 2 (back corridor patrol)","requires":["obj_avoid_bouncer_1"],"kind":"reach_trigger"},
            {"id":"obj_find_manager_office","text":"Find the manager's office (locked)","requires":["obj_avoid_bouncer_2"],"kind":"reach_trigger"},
            {"id":"obj_pick_office_lock","text":"Pick the office lock (5-second timer)","requires":["obj_find_manager_office"],"kind":"interact"},
            {"id":"obj_photograph_ledger","text":"Photograph 6 pages of the Vane ledger","requires":["obj_pick_office_lock"],"kind":"interact_count","count":6},
            {"id":"obj_avoid_bouncer_3","text":"Avoid bouncer 3 (returning to office for refill)","requires":["obj_photograph_ledger"],"kind":"reach_trigger"},
            {"id":"obj_exit_club","text":"Exit the club before the ledger drop ends (3-minute timer)","requires":["obj_avoid_bouncer_3"],"kind":"reach_trigger"}
        ],
        "required_objectives":["obj_use_client_list","obj_enter_club","obj_blend_with_crowd","obj_avoid_bouncer_1","obj_avoid_bouncer_2","obj_find_manager_office","obj_pick_office_lock","obj_photograph_ledger","obj_avoid_bouncer_3","obj_exit_club"],
        "branch":None,
        "persistent_consequence":"6 photographed ledger pages added to Blue Ledger. The Vane monthly drop pattern is exposed — feeds M24 boss strategy (Lana's weak point). Marcus now has hard evidence of Vane's money flow through Neon Mile.",
        "gameplay_tags":["stealth","crowd_navigation","timer","blue_ledger_link","story_thread:vane_money_drop_pattern"],
        "asset_requirements":"Club Euphoria interior (dance floor, bar, VIP, back corridor, manager's office); crowd NPCs (non-combat, ambient); 3 bouncer NPCs with patrol routes; 6 ledger pages; lockpick minigame; 3-minute timer UI; strobe lighting effect."
    },
    {
        "id":"M23","title":"Star Power","district":"NEON_MILE","act":2,
        "canon_purpose":"Lana Star calls Marcus to her VIP lounge. She knows about the photographs (M22). She offers a deal: hand over the photographs, walk away with a substantial payment, and she'll give Marcus a name — the Vane lieutenant who knows where Theo is. Choice: take the deal (cash, the name, but lose the photographs) or refuse (Lana's full hostility, M24 boss fight becomes harder, but photographs stay as evidence).",
        "characters":["Marcus","Lana Star","Lana's bodyguard"],
        "location":"The Lana Star club, VIP lounge (return visit)",
        "min_duration_min":8,
        "objectives":[
            {"id":"obj_lana_call","text":"Lana Open Lines Marcus — she knows about the photographs","requires":[],"kind":"dialogue"},
            {"id":"obj_return_to_vip","text":"Return to the VIP lounge","requires":["obj_lana_call"],"kind":"reach_trigger"},
            {"id":"obj_lana_offer","text":"Hear Lana's offer: photographs + walk away for cash + a name","requires":["obj_return_to_vip"],"kind":"dialogue"},
            {"id":"obj_decide_lana_deal","text":"DECIDE: take the deal or refuse","requires":["obj_lana_offer"],"kind":"dialogue"},
            {"id":"obj_route_deal","text":"[Deal route] Hand over photographs; receive cash + the name (Sully, Vane Foundry lieutenant)","requires":["obj_decide_lana_deal"],"kind":"interact"},
            {"id":"obj_route_refuse","text":"[Refuse route] Refuse; Lana's bodyguard attacks; photographs retained","requires":["obj_decide_lana_deal"],"kind":"combat"},
            {"id":"obj_route_refuse_escape","text":"[Refuse route] Escape the VIP lounge","requires":["obj_route_refuse"],"kind":"reach_trigger"}
        ],
        "required_objectives":["obj_lana_call","obj_return_to_vip","obj_lana_offer","obj_decide_lana_deal"],
        "branch":{"key":"m23_lana_deal","prompt":"Take Lana's deal (cash + Sully's name, lose photographs) or refuse (combat, photographs retained, M24 harder)?",
                  "options":{"deal":"Take the deal. Cash. Sully's name (Act 3 Foundry hook). Photographs lost. M24 boss fight normal difficulty.","refuse":"Refuse. Combat with bodyguard. Photographs retained. M24 boss fight harder (Lana has more security)."}},
        "persistent_consequence":"DEAL route: Sully name-drop feeds M33 (Act 3 Foundry opener). REFUSE route: photographs retained, M48 Burn It Down ending path component (combined with M14 destroy + M31 spare). Lana's hostility is locked in either way — M24 boss fight unavoidable.",
        "gameplay_tags":["dialogue","branch:lana_deal","story_thread:sully","ending_path:burn_it_down","introduce_npc:sully_referenced"],
        "asset_requirements":"VIP lounge (return visit); Lana NPC; bodyguard NPC; photographs prop; cash prop; Sully dossier prop (deal route)."
    },
    {
        "id":"M24","title":"Last Call","district":"NEON_MILE","act":2,
        "canon_purpose":"Boss fight: Lana Star. The fight takes place in the closed Club Euphoria (after hours). Lana uses Grappling discipline — throws, slams, environmental damage. Three phases: standing grapple, weaponized environment (she uses the bar), and cornered phase (her own Cornered Fury — she's not going back to Vane alive). After the fight, Marcus takes Lana's ledger — Neon Mile is unlocked past. Campaign transitions to Hollows (M25).",
        "characters":["Marcus","Lana Star","Lana's last bodyguard"],
        "location":"Club Euphoria (closed, after-hours)",
        "min_duration_min":15,
        "objectives":[
            {"id":"obj_enter_closed_club","text":"Enter Club Euphoria (closed, after-hours — Lana is waiting)","requires":[],"kind":"reach_trigger"},
            {"id":"obj_lana_taunt","text":"Hear Lana's taunt — 'You should have taken the deal.'","requires":["obj_enter_closed_club"],"kind":"dialogue"},
            {"id":"obj_bodyguard_ambush","text":"Survive Lana's last bodyguard ambush","requires":["obj_lana_taunt"],"kind":"combat"},
            {"id":"obj_phase_1_grappling","text":"Phase 1: Lana Grappling — deplete to 40% (throws, slams)","requires":["obj_bodyguard_ambush"],"kind":"combat"},
            {"id":"obj_phase_2_bar","text":"Phase 2: Lana weaponizes the bar (bottles, shaker, environment)","requires":["obj_phase_1_grappling"],"kind":"combat"},
            {"id":"obj_phase_3_cornered","text":"Phase 3: Lana's Cornered Fury (forced — she won't go back to Vane alive)","requires":["obj_phase_2_bar"],"kind":"combat"},
            {"id":"obj_take_lana_ledger","text":"Take Lana's ledger (district complete token)","requires":["obj_phase_3_cornered"],"kind":"interact"},
            {"id":"obj_decide_lana_fate","text":"DECIDE: kill Lana or spare her","requires":["obj_take_lana_ledger"],"kind":"dialogue"},
            {"id":"obj_pulse_call","text":"Open Line Pulse (if M21 rescue) — he's heard; backchannels open","requires":["obj_decide_lana_fate"],"kind":"dialogue"},
            {"id":"obj_leave_neon_mile","text":"Leave Neon Mile for Hollows (campaign transition)","requires":["obj_pulse_call"],"kind":"reach_trigger"}
        ],
        "required_objectives":["obj_enter_closed_club","obj_lana_taunt","obj_bodyguard_ambush","obj_phase_1_grappling","obj_phase_2_bar","obj_phase_3_cornered","obj_take_lana_ledger","obj_decide_lana_fate","obj_leave_neon_mile"],
        "branch":{"key":"m24_lana_fate","prompt":"Kill Lana (Heat +5, Exposure +1, leverage token) or spare her (mercy token; she gives you one last Vane contact)?",
                  "options":{"kill":"Kill Lana. Neon Mile Heat +5. Exposure tier +1. Leverage token. She does not return.","spare":"Spare Lana. Mercy token. She gives you one last Vane contact (a Hollows priest who owes her). May resurface in M32 Hollows."}},
        "persistent_consequence":"Boss Lana Star defeated — third district boss clear. Neon Mile district 'unlocked past' (fast-travel point). Campaign transitions to Hollows (M25). If M21 rescue was chosen, Pulse calls during the outro. The Sully name (M23 deal route) is the Act 3 Foundry opener hook.",
        "gameplay_tags":["boss_grappling","cornered_fury_forced","branch:m24_lana_fate","district_complete:neon_mile","unlock_district:hollows","transition_act_2"],
        "asset_requirements":"Closed Club Euphoria (no crowd, dramatic lighting); Lana Star NPC (boss, Grappling discipline); bar environment (bottles, shaker, surface for slams); last bodyguard NPC; ledger pickup prop; campaign-transition cutscene."
    }
]

for m in missions:
    path = os.path.join(OUT_DIR, m["id"] + ".json")
    with open(path, "w") as f:
        json.dump(m, f, indent=2)
    print(f"WROTE {path}  ({len(m['objectives'])} objectives, branch={m.get('branch', None) is not None})")

print(f"\nTotal: {len(missions)} Neon Mile missions authored.")
