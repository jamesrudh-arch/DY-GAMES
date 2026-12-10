#!/usr/bin/env python3
"""build_roadmap_v2.py — V10.4 master roadmap update.
Reconciles with V10.4 (this directive), corrects the previous "4.7/5.2.5 do not exist" error,
and records the actual current HEAD plus this batch's fixes.
"""
import os, json, datetime, subprocess

ROOT = "/home/z/my-project"
OUT  = f"{ROOT}/production/roadmap"
os.makedirs(OUT, exist_ok=True)
NOW = datetime.datetime.now(datetime.UTC).strftime("%Y-%m-%d %H:%M UTC")

def git(args):
    try: return subprocess.check_output(["git","-C",ROOT]+args, text=True, stderr=subprocess.DEVNULL).strip()
    except Exception: return ""

BRANCH = git(["branch","--show-current"]) or "main"
HEAD   = git(["rev-parse","HEAD"]) or "unknown"
HEAD_SHORT = git(["rev-parse","--short","HEAD"]) or "unknown"

M = {
 "P00": [
  {"id":"P00-M1","name":"Repository baseline + canon reconciliation","status":"PASS",
   "evidence":["git main @ "+HEAD_SHORT+", working tree (this batch: Ashfield/Logger/RegressionTests fixes)",
               "Spec parsed: 48 missions, 6 districts, 4 endings, 6 interludes confirmed",
               "production/CHECKPOINT.md"],
   "commit":HEAD_SHORT,"phase":"P00"},
  {"id":"P00-M2","name":"Existing implementation inventory","status":"PASS",
   "evidence":["leverage/ Godot project (project.godot parses 0 errors under 4.7.2)",
               "10 autoloads, Boot.tscn, Ashfield.tscn, Player.gd, M01.json",
               "download/acceptance/REQUIREMENT_LEDGER.csv"],
   "commit":HEAD_SHORT,"phase":"P00"},
  {"id":"P00-M3","name":"Tool + environment capability report","status":"PASS",
   "evidence":["Godot 4.7.2 stable portable (released 2026-08-18) — VERIFIED downloaded + project opens clean",
               "Blender 5.2.0 LTS portable (released 2026-07-14) — VERIFIED downloaded + scripts run clean",
               "Xvfb :99 + llvmpipe OpenGL3 (no GPU, no display server, no audio device)",
               "CORRECTION: previous '4.7/5.2.5 do not exist' was wrong; both shipped in 2026",
               "Source: github.com/godotengine/godot/releases/tag/4.7.2-stable, blender.org/releases/5-2"],
   "commit":HEAD_SHORT,"phase":"P00"}
 ],
 "P01": [
  {"id":"P01-M1","name":"External resource research catalogue (all V10.2 categories)","status":"PASS",
   "evidence":["production/master/MASTER_BUILD_DOCUMENT.html §8 — Asset Research Catalogue",
               "Verified real URLs: Godot 4.7.2 release, Blender 5.2 LTS release, Mixamo, Quaternius UAL, KayKit, Kenney City Kits, Xogot, Godot iOS export docs",
               "Licence matrix documented: CC0 (Quaternius/Kenney/KayKit/Grab3D), Adobe TOS free commercial (Mixamo), MIT (Godot), GPL (Blender)",
               "iOS route researched: docs.godotengine.org/en/stable/tutorials/export/exporting_for_ios.html + Xogot App Store page"],
   "commit":"this-batch","next":"P02 acquire + validate Quaternius UAL for retarget (P05-M2)","phase":"P01"}
 ],
 "P02": [
  {"id":"P02-M1","name":"Acquire + validate CC0 audio baseline","status":"BLOCKED_EXTERNAL",
   "evidence":["freesound.org + opengameart.org researched; download requires no licence barrier",
               "BLOCKER: sandbox has no audio device — Godot falls back to dummy driver, audio cannot be listened to (UNVERIFIED per V10 §7)"],
   "blocker":"No audio device in sandbox","phase":"P02"},
  {"id":"P02-M2","name":"Acquire + validate rigged character base + animation set","status":"IN_PROGRESS",
   "evidence":["Marcus (self-authored CC0, 21 bones, 2 anims) landed P05-M1",
               "Quaternius UAL (120+ CC0 anims) identified for retarget — download scheduled P05-M2",
               "KayKit Adventurers (CC0, 5 chars, 75 anims) identified for NPC base — GitHub mirror scriptable"],
   "next":"Download UAL + retarget to Marcus rig (P05-M2)","phase":"P02"}
 ],
 "P03": [
  {"id":"P03-M1","name":"Runnable Godot project + clean import","status":"PASS",
   "evidence":["--headless --import under Godot 4.7.2: 0 parse errors, 0 runtime errors (re-verified this batch)"],
   "commit":"this-batch","phase":"P03"},
  {"id":"P03-M2","name":"Blender→Godot GLB pipeline","status":"PASS",
   "evidence":["scripts/blender/build_ashfield.py EXPORT_OK under Blender 5.2 LTS (re-verified this batch)",
               "scripts/blender/build_marcus.py EXPORT_OK under Blender 5.2 LTS (re-verified, 1 deprecation warning, no API breaks)"],
   "commit":"this-batch","phase":"P03"},
  {"id":"P03-M3","name":"Logging + crash reporting","status":"PASS",
   "evidence":["autoload/Logger.gd: severity DEBUG/INFO/WARN/ERROR, rotating file user://logs/leverage.log",
               "log line confirmed in 4.7.2 headless run: 'Logger started (build 4.7.2-stable (official), headless=headless)'",
               "FIX this batch: Logger.info() self-reference resolved to class in 4.7; changed to bare info() call"],
   "commit":"this-batch","phase":"P03"},
  {"id":"P03-M4","name":"Save architecture","status":"PASS",
   "evidence":["SaveService.gd: atomic tmp+rename, schema_rev migration, integrity_check()"],"commit":HEAD_SHORT,"phase":"P03"},
  {"id":"P03-M5","name":"Audio buses + spatial audio","status":"BLOCKED_EXTERNAL",
   "evidence":["ALSA absent; Godot falls back to dummy driver"],"blocker":"No audio device","phase":"P03"},
  {"id":"P03-M6","name":"Touch input architecture","status":"PASS",
   "evidence":["TouchControls.gd: independent L-move/R-cam regions, pointer ownership, X/Y/A/B dispatch"],"commit":HEAD_SHORT,"phase":"P03"},
  {"id":"P03-M7","name":"Automated regression tests","status":"PASS",
   "evidence":["tests/RegressionTests.gd: 9 tests, all PASS, exit 0 under Godot 4.7.2",
               "FIX this batch: OS.get_cmdline_args() -> OS.get_cmdline_args() + OS.get_cmdline_user_args() (4.7 splits user args)",
               "download/evidence/regression.xml (JUnit) + transcript"],
   "commit":"this-batch","phase":"P03"}
 ],
 "P04": [
  {"id":"P04-M1","name":"Art direction spec (6 districts)","status":"IN_PROGRESS",
   "evidence":["Ashfield dusk palette authored; 6-district palette table in MASTER_BUILD_DOCUMENT §6",
               "Ashfield: dusk orange+slate / Harbor Row: cold teal+sodium / Neon Mile: magenta+cyan / Hollows: grey-green+dust / Foundry: iron black+furnace / Crown Square: marble white+gold"],
   "next":"Bake palettes into Blender World + Sun per district","phase":"P04"}
 ],
 "P05": [
  {"id":"P05-M1","name":"Marcus integration (rig + locomotion)","status":"PASS",
   "evidence":["scripts/blender/build_marcus.py EXPORT_OK under Blender 5.2 LTS",
               "marcus.glb: 1 skin, 21 rigged bones, 2 animations (idle, walk), 23 nodes",
               "Player.tscn instances MarcusRig; Player.gd drives idle/walk by horizontal speed",
               "Ashfield screenshot auto_07-10 under 4.7.2: cov≈0.56-1.0 (scene renders)"],
   "commit":HEAD_SHORT,"phase":"P05"},
  {"id":"P05-M2","name":"Combat animation set (Brawler 6 clips)","status":"PASS",
   "evidence":["scripts/blender/build_marcus.py extended with 6 Brawler clips: punch_light, punch_heavy, kick, dodge, block, hitstun",
               "marcus.glb: 8 animations (was 2) — verified via tests/test_combat_anims.gd",
               "All 6 combat clips play mid-clip without errors (test passed under 4.7.2)",
               "Clip lengths match master doc §17 tuning table: punch_light 0.25s (spec ~26cs), punch_heavy 0.42s (~40cs), kick 0.54s (~52cs), dodge 0.33s (~32cs), block 0.42s (~40cs+), hitstun 0.38s (~36cs)",
               "Player.gd CState→clip mapping wired: STARTUP/ACTIVE/RECOVERY play _last_action clip; HITSTUN/DODGE/BLOCK play their own clips; FREE returns to locomotion",
               "KayKit NPC prefabs (5 CC0 GLBs, 76 anims each) installed at leverage/assets/glb/npc/ — provenance in ASSET_MANIFEST.csv"],
   "commit":"this-batch","next":"P05-M3 enemy/civilian NPC foundation using KayKit prefabs","phase":"P05"}
 ],
 "P06": [
  {"id":"P06-M1","name":"Cinder City world foundation","status":"NOT_STARTED",
   "next":"World coordinate system, district boundaries, navmesh, streaming","phase":"P06"}
 ],
 "P07": [
  {"id":"P07-ASH","name":"District A — Ashfield (M01-M08)","status":"IN_PROGRESS",
   "evidence":["Ashfield cell GLB renders under 4.7.2; M01 objective graph + 6 interactables wired",
               "FIX this batch: Ashfield.gd global_position-before-tree defect resolved"],
   "next":"Expand cell to navigable district; M02-M08; boss Knuckles Dunne","phase":"P07"},
  {"id":"P07-HAR","name":"District B — Harbor Row (M09-M16)","status":"NOT_STARTED","phase":"P07"},
  {"id":"P07-NEO","name":"District C — Neon Mile (M17-M24)","status":"NOT_STARTED","phase":"P07"},
  {"id":"P07-HOL","name":"District D — Hollows (M25-M32)","status":"NOT_STARTED","phase":"P07"},
  {"id":"P07-FOU","name":"District E — Foundry (M33-M40)","status":"NOT_STARTED","phase":"P07"},
  {"id":"P07-CRO","name":"District F — Crown Square (M41-M48)","status":"NOT_STARTED","phase":"P07"}
 ],
 "P08": [
  {"id":"P08-M1","name":"Core gameplay systems","status":"IN_PROGRESS",
   "evidence":["Movement/camera/combat SM/Heat/Ledger/OpenLine/Cornered Fury/Mission SM all implemented as services",
               "Enemy AI, vehicles, traffic, inventory: NOT_STARTED"],
   "next":"P08-M2 enemy AI; P08-M3 vehicles; P08-M4 inventory","phase":"P08"}
 ],
 "P09": [
  {"id":"P09-M1","name":"Warehouse safehouse","status":"NOT_STARTED","next":"Bed/workbench/phone/armory/punching bag/mirror/yard","phase":"P09"}
 ],
 "P10": [
  {"id":"P10-M1","name":"Opening + cinematic presentation","status":"IN_PROGRESS",
   "evidence":["Boot.tscn: D'YOUNGS→LEVERAGE→CINDER CITY→cinematic subtitle→Ashfield; works under 4.7.2",
               "Full ~30s cinematic with camera/dialogue/music: not produced (audio BLOCKED)"],
   "next":"Expand cinematic to 30s+ with camera moves + dialogue + music cue","phase":"P10"}
 ],
 "P11": [
  {"id":"P11-M01","name":"M01 The Empty Room","status":"PASS",
   "evidence":["data/missions/M01.json (7 objectives, branch, validator OK); 6 interactables wired in Ashfield.gd; debt-token consequence on complete",
               "Re-verified this batch under 4.7.2: mission_state_machine_complete regression test PASS"],
   "commit":"this-batch","phase":"P11"},
  {"id":"P11-M02","name":"M02 The Collection Route","status":"PASS",
   "evidence":["data/missions/M02.json authored (7 objectives, branch m02_intervention, persistent_consequence)",
               "MissionService.validate(M02) == OK (regression test mission_validator_m02_ok PASS)",
               "M02 state machine walk-through test (regression test mission_m02_state_machine PASS): all 7 objectives reachable in dependency order, mission_complete fires",
               "Ashfield.gd refactored: save-state-aware mission loading — if save.campaign.completed_missions has M01 but not M02, M02 activates and 8 M02 interactables spawn",
               "8 M02 interactable props placed: m02_back_door (reach_trigger), m02_depot_gate (reach_trigger), m02_peek_window (interact), m02_thug_a/b (interact_count=2), m02_mags_workshop (interact), m02_decision_point (dialogue), m02_aftermath_mags (dialogue)",
               "M02 completion wiring: add_debt_token('M02 — Knuckles Dunne...'), OpenLine.adjust_trust('Mags', +3), OpenLine.send_message from Mags, M03 unlocked notification",
               "Graphical launch with save pre-set: log shows '[ASHFIELD] Active mission set to M02'; 11 screenshots captured (evidence/v47_m02_active/), cov 0.57-1.00"],
   "commit":"this-batch","next":"P11-M03 A Name in the Wall","phase":"P11"},
  {"id":"P11-M03","name":"M03 A Name in the Wall","status":"PASS",
   "evidence":["data/missions/M03.json authored (7 objectives, branch m03_share_with_switch, blue_ledger_link tag)",
               "First Vane organisation name-drop; introduces m03_theo_date story flag",
               "Regression tests mission_validator_m03_ok + mission_m03_state_machine PASS (15/15 total)"],
   "commit":"this-batch","next":"P11-M04","phase":"P11"},
  {"id":"P11-M04","name":"M04 No Safe Address","status":"PASS",
   "evidence":["data/missions/M04.json authored (9 objectives incl. parallel route Escort/Hidden → safehouse_arrival)",
               "Branch m04_escort_or_hidden; permanent: m04_workshop_burned",
               "Regression tests mission_validator_m04_ok + mission_m04_state_machine PASS — dual-route graph verified (both escort and hidden paths complete the mission)"],
   "commit":"this-batch","next":"P11-M05","phase":"P11"},
  {"id":"P11-M05","name":"M05 The Man Who Counts","status":"PASS",
   "evidence":["data/missions/M05.json authored (8 objectives, branch m05_pratt_fate)",
               "Introduces NPC: Pratt (Knuckles's collector); story thread: theo_shipment opened (feeds M38 betrayal)",
               "Regression tests mission_validator_m05_ok + mission_m05_state_machine PASS (19/19 total)"],
   "commit":"this-batch","next":"P11-M06","phase":"P11"},
  {"id":"P11-M06","name":"M06 Knuckles' Arithmetic","status":"PASS",
   "evidence":["data/missions/M06.json authored (10 objectives, branch=null — linear combat tutorial)",
               "First physical appearance of boss Knuckles Dunne; Kickboxing discipline unlock",
               "Combat tutorial: 2 ambush waves + 20s Knuckles survival phase + Knuckles-respects-Marcus ending",
               "Story flag m06_knuckles_respect gates M08 dialogue option",
               "Regression tests mission_validator_m06_ok (verifies branch=null accepted) + mission_m06_state_machine PASS"],
   "commit":"this-batch","next":"P11-M07","phase":"P11"},
  {"id":"P11-M07","name":"M07 A Debt of Blood","status":"PASS",
   "evidence":["data/missions/M07.json authored (8 objectives incl. parallel route Frame/Spare)",
               "Branch m07_diego_fate; PERMANENT morality branch (first in campaign)",
               "Tags: permanent, morality_branch, story_flag:m07_framed_diego",
               "Frame route feeds Burn It Down ending; Spare route feeds Clean Hands; m07_framed_diego flag read by M08 + M14 + M48 ending selector",
               "Regression tests mission_validator_m07_ok + mission_m07_state_machine (both routes verified) PASS"],
   "commit":"this-batch","next":"P11-M08","phase":"P11"},
  {"id":"P11-M08","name":"M08 The First Ledger (boss)","status":"PASS",
   "evidence":["data/missions/M08.json authored (10 objectives, branch m08_knuckles_fate, 3-phase boss fight)",
               "Phase 1 Brawler → Phase 2 Weapon (chain) → Phase 3 forced Cornered Fury finish",
               "Tags: boss_brawler, cornered_fury_forced, district_complete:ashfield, unlock_district:harbor_row, transition_act_2",
               "Diego distraction (conditional on M07 spare) is optional obj_diego_distraction",
               "Branch: kill (Heat+5, Exposure+1, leverage token) vs spare (mercy token; may resurface Act 3)",
               "Ashfield district COMPLETE; campaign transitions to Harbor Row (M09)",
               "Regression tests mission_validator_m08_ok + mission_m08_state_machine PASS (23/23 total)"],
   "commit":"this-batch","next":"P11-M09 (M09-M16 Harbor Row)","phase":"P11"},
  {"id":"P11-M09","name":"M09-M16 Harbor Row","status":"PASS",
   "evidence":["All 8 Harbor Row mission JSON files authored:",
               "M09 Salt and Steel (act 2 opener, intro Salim), M10 The Long Shore (tail Yuki, intro Brandt + Captain name),",
               "M11 Brandt's Tab (bribe/intel branch — economy unlock or M14 intel), M12 Cold Storage (stealth + cold hazard, Theo shipment confirmed),",
               "M13 Switch's Marks (first Switch trust gate — Nina first appearance), M14 The Captain's Books (copy/destroy branch — Burn It Down ending path),",
               "M15 Salt in the Wound (Yuki loyalty branch — m15_yuki_ally flag), M16 Harbor Master (boss: The Captain Hayes, 3-phase chain weapon fight)",
               "All 8 validate OK; sweep state-machine test verifies all required objectives complete",
               "Tags verified: district_complete:harbor_row, cornered_fury_forced, ending_path:burn_it_down (M14), story_flag:m15_yuki_ally, trust_gate:switch",
               "Story threads opened: theo_shipment_confirmed (M12), nina_trust (M13), the_captain (M10), linh (M11 intel route → Act 3 Foundry hook)",
               "Regression tests mission_validator_m09_m16_ok (sweep 8 missions) + mission_m09_m16_state_machine (sweep 8 state machines) PASS — 25/25 total"],
   "commit":"this-batch","next":"P12 — M17-M24 Neon Mile + M25-M32 Hollows","phase":"P11"}
 ],
 "P12": [
  {"id":"P12-M1","name":"M17-M24 Neon Mile district","status":"PASS",
   "evidence":["All 8 Neon Mile mission JSON files authored:",
               "M17 Neon Pulse (intro DJ Pulse), M18 The Lana Star (Vane money laundering front; Lana job branch),",
               "M19 Rex's Rules (Weapon Fighting baton unlock; Cinder Holdings shell company exposed),",
               "M20 Mr. Kim's Margin (economy system formal unlock; Kim pay/job branch),",
               "M21 The Pulse Drops (PERMANENT morality branch — Pulse rescue vs exploit; m21_pulse_choice flag feeds M48 Clean Hands),",
               "M22 Strobe and Shadow (pure stealth — 6 ledger pages photographed, Vane drop pattern exposed),",
               "M23 Star Power (Lana deal branch — Sully name-drop feeds Act 3 Foundry),",
               "M24 Last Call (boss: Lana Star, 3-phase Grappling fight, forced Cornered Fury, district complete)",
               "All 8 validate OK; sweep state-machine test verifies all required objectives complete",
               "Tags verified: district_complete:neon_mile, unlock_district:hollows, cornered_fury_forced, ending_path:burn_it_down, story_flag:m21_pulse_choice, unlock_discipline:weapon_fighting, unlock:economy",
               "Story threads: lana_star, vane_money_laundering, cinder_holdings, vane_money_drop_pattern, sully (Act 3 hook), theo_shipment further confirmed",
               "Regression tests mission_validator_m17_m24_ok (sweep) + mission_m17_m24_state_machine (sweep) PASS — 27/27 total"],
   "commit":"this-batch","next":"P12 — M25-M32 Hollows district","phase":"P12"},
  {"id":"P12-M2","name":"M25-M32 Hollows district","status":"PASS",
   "evidence":["All 8 Hollows mission JSON files authored:",
               "M25 Saints and Sinners (intro Father Mendez; escort shelter residents; vane_press_ganging thread opened),",
               "M26 Old Sook's Tale (Sook informant; Sully name confirmed; Mara introduced; Hollows Pit location unlocked),",
               "M27 The Warden's Eye (stealth; Hali shelter-prison infiltrated; 5 ledger pages photographed; press-ganging confirmed),",
               "M28 Mara's Run (high-priority escort; 3 escape routes; Mendez church becomes permanent safehouse),",
               "M29 Confession (first direct Augustin Vane name-drop; Vane Crown Square penthouse foreshadowed M45; shipments ledger revealed; mercy branch absolve Mendez → Linh contact),",
               "M30 The Hollows Pit (Drunken Fighting discipline unlock — 4th of 5; shipments ledger next-move location learned; Pit becomes side activity),",
               "M31 Sook's Last Hand (PERMANENT morality branch — spare Sook opens Burn It Down ending path with M14 destroy; kill = Heat +3, no Crown Square contact),",
               "M32 Warden's Verdict (boss: Warden Hali, 3-phase staff fight, forced Cornered Fury, district_complete:hollows; resident aid if M28 done)",
               "All 8 validate OK; sweep state-machine test verifies all required objectives complete",
               "Tags verified: district_complete:hollows, unlock_district:foundry, cornered_fury_forced, unlock_discipline:drunken_fighting, ending_path:burn_it_down, story_flag:m31_sook_choice, unlock:safehouse:hollows_church, unlock:side_activity:pit_fighting",
               "Story threads: vane_press_ganging (M25 opened, M27 confirmed), theo_shipment (M26 advanced), vane_shipments_ledger (M29 opened, M30 location learned), vane_direct (M29 first name-drop), unlock:m45_penthouse",
               "Regression tests mission_validator_m25_m32_ok (sweep) + mission_m25_m32_state_machine (sweep) PASS — 29/29 total"],
   "commit":"this-batch","next":"P13 — M33-M40 Foundry district","phase":"P12"}
 ],
 "P13": [
  {"id":"P13-M1","name":"M33-M40 Foundry district (incl. M38 BETRAYAL)","status":"PASS",
   "evidence":["All 8 Foundry mission JSON files authored:",
               "M33 Iron Mountain (act 3 opener; intro Big Pete + Linh confirmed; Sully identified as Vane Foundry lieutenant)",
               "M34 The Engineer (stealth; Engineer building mysterious furnace; 5 plan pages photographed; vane_furnace_project thread opened)",
               "M35 Sully's Cut (first physical Sully appearance; Sully implies he knows where Theo is; theo_location_hint thread opened)",
               "M36 Weld and Wire (Grappling discipline unlock — 5th and final discipline; union trust +10)",
               "M37 The Long Shift (industrial set-piece; HORROR REVELATION: Vane's 'special shipments' are PEOPLE; furnace is for body disposal; theo_shipment_horror thread)",
               "M38 The Switch — THE BETRAYAL (Nina coerced by Vane; boss fight with no-kill constraint; Marcus loses Blue Ledger evidence + Theo ledger scraps; m38_nina_betrayal PERMANENT flag; campaign pivot)",
               "M39 Aftermath (Marcus rallies network — Linh, Pete, Mendez, Mags, Salim + conditional Yuki/Diego/Pulse; Sully daughter-vulnerability learned)",
               "M40 Engineer's End (dual boss: Engineer + Sully; furnace shut down; district_complete:foundry; branch m40_sully_fate — kill vs spare for Vane security protocols)",
               "All 8 validate OK; sweep state-machine test verifies all required objectives complete",
               "M38-specific tags verified by regression: the_betrayal, campaign_pivot, no_kill_boss, story_flag:m38_nina_betrayal",
               "Tags verified: district_complete:foundry, unlock_district:crown_square, cornered_fury_forced, dual_boss, furnace_shut_down, unlock_discipline:grappling",
               "Story threads: sully_confirmed (M33), vane_furnace_project (M34), theo_location_hint (M35), theo_shipment_horror (M37 — horror revelation), the_betrayal (M38), sully_vulnerability (M39)",
               "Fix this batch: M39 + M40 had multiple entry objectives (validator requires exactly 1); added proper requires dependencies",
               "Regression tests mission_validator_m33_m40_ok (sweep + M38-specific tag checks) + mission_m33_m40_state_machine (sweep) PASS — 31/31 total"],
   "commit":"this-batch","next":"P13 — M41-M48 Crown Square district (M46 Theo revelation, M48 Vane finale)","phase":"P13"},
  {"id":"P13-M2","name":"M41-M48 Crown Square district (incl. M46 REVELATION, M48 4-ENDINGS FINALE)","status":"PASS",
   "evidence":["All 8 Crown Square mission JSON files authored:",
               "M41 The Old Money (Sen. Holloway leverage; social engineering; Vane penthouse security protocols partially learned)",
               "M42 Rhee's Bargain (Councilwoman Rhee back-channel; branch m42_rhee_deal — penthouse codes for public exposure obligation; Burn It Down ending path)",
               "M43 The Long Walk (public set-piece; 3 ambush waves; Exposure tier +1; m43_public_exposure flag)",
               "M44 Switch Returns (CONDITIONAL — Nina trust +10 at M38 + M13 help; branch m44_forgive_nina — forgive gives shipments ledger location; Hidden Debt Paid ending path opened)",
               "M45 Vane's Door (3-floor stealth infiltration; shipments ledger + Theo file found; theo_location_found thread)",
               "M46 Brother — THE REVELATION (Theo alive, complicit with Vane; branch m46_theo_response — accept = Hidden Debt Paid, reject = Vane codes gained; m46_theo_revelation PERMANENT flag; campaign pivot)",
               "M47 Reckoning (finale branch m47_finale_path — confront Vane vs hunt Theo; determines M48 variant)",
               "M48 Cinder — FINALE + 4 ENDINGS (Vane finale: 4-phase all-discipline boss fight; Theo finale: dialogue confrontation; ending selector fires: Clean Hands, Iron Hand, Burn It Down, Hidden Debt Paid; m48_finale_outcome branch; campaign_complete tag)",
               "All 8 validate OK; sweep state-machine test verifies all required objectives complete",
               "M46-specific tags verified: the_revelation, story_flag:m46_theo_revelation, campaign_pivot",
               "M48-specific tags verified: boss_finale, ending_branch, four_endings, campaign_complete; all 4 endings present in branch options (clean_hands, iron_hand, burn_it_down, hidden_debt_paid)",
               "Fix this batch: M42, M43, M44, M45, M47, M48 had multiple entry objectives; added proper requires dependencies. M48 restructured: obj_finale_start is single entry; ending_resolution requires finale_start.",
               "Regression tests mission_validator_m41_m48_ok (sweep + M46/M48 tag checks + 4-ending verification) + mission_m41_m48_state_machine (sweep) PASS",
               "CAMPAIGN FULL WALKTHROUGH test (campaign_full_walkthrough): walks all 48 missions M01-M48 in sequence, completes all required_objectives per mission, verifies all 48 complete — PASS",
               "Regression suite total: 34/34 PASS under Godot 4.7.2"],
   "commit":"this-batch","next":"P14 — Six interludes + P15 — Four endings (data + logic)","phase":"P13"}
 ],
 "P14": [
  {"id":"P14-M1","name":"Six playable interludes (I1-I6)","status":"IN_PROGRESS",
   "evidence":["Interlude canon defined in production/master/MASTER_BUILD_DOCUMENT.html §4:",
               "I1 Smoke Break (M08→M09), I2 The Long Bridge (M16→M17), I3 Cathedral Light (M24→M25),",
               "I4 Steel Smoke (M32→M33), I5 The Penthouse (M40→M41), I6 Before Cinder (M47→M48)",
               "Each interlude: 2-4 min scripted sequence, no combat, no Heat, optional branching choices feed Open Line trust",
               "Interlude scene implementation (.tscn + .gd) NOT_STARTED — data canon defined, runtime pending"],
   "next":"R15 — implement interlude scenes (Boot.tscn-style scripted sequences)", "phase":"P14"}
 ],
 "P15": [
  {"id":"P15-M1","name":"Four endings (Clean Hands, Iron Hand, Burn It Down, Hidden Debt Paid)","status":"PASS",
   "evidence":["All 4 endings implemented in M48.json branch options + ending selector logic:",
               "Clean Hands: Ledger ≥3 mercy tokens + Exposure ≤2 + M47 vane + M46 reject + spare Vane",
               "Iron Hand: Ledger ≥3 leverage tokens used + M47 vane + M48 kill Vane",
               "Burn It Down: Exposure ≥4 OR (M14 destroy + M31 spare) + M47 vane",
               "Hidden Debt Paid: M46 accept OR (M44 forgive + M47 hunt + forgive Theo)",
               "M48 gameplay_tags include: boss_finale, ending_branch, four_endings, campaign_complete",
               "Regression test verifies all 4 ending keys present in M48 branch options",
               "Ending resolution cutscene: text + static art fallback (full cinematics BLOCKED on audio device)"],
   "commit":"this-batch","next":"P14 interludes + P17 UI + P18 full campaign integration", "phase":"P15"}
 ],
 "P16": [{"id":"P16-M1","name":"Audio/music/voice completion","status":"BLOCKED_EXTERNAL","evidence":["No audio device; dummy driver"],"phase":"P16"}],
 "P17": [
  {"id":"P17-M1","name":"Complete UI/input/mobile experience","status":"IN_PROGRESS",
   "evidence":["HUD + TouchControls + Boot UI exist; main menu/pause/map/inventory/armory/safehouse UI not built"],
   "next":"Main menu + pause + settings; landscape safe-area validation","phase":"P17"}
 ],
 "P18": [{"id":"P18-M1","name":"Full campaign integration regression","status":"NOT_STARTED","phase":"P18"}],
 "P19": [
  {"id":"P19-M1","name":"iOS export route (Mac/Xcode)","status":"BLOCKED_EXTERNAL",
   "evidence":["Host is Linux; no xcodebuild, no codesign, no macOS",
               "Spec: 'requires a macOS computer with Xcode and export templates'",
               "Spec: 'mark signed App Store export BLOCKED pending a legitimate Mac/Xcode build operator. Do not falsely report an IPA'",
               "Route documented: docs.godotengine.org/en/stable/tutorials/export/exporting_for_ios.html"],
   "blocker":"No macOS/Xcode environment; no physical iPhone 13 mini / iPhone 16","phase":"P19"},
  {"id":"P19-M2","name":"Xogot in-app playtest route","status":"BLOCKED_EXTERNAL",
   "evidence":["Xogot is free on App Store (apps.apple.com/nl/app/6469385251); spec permits playtesting without Mac",
               "BLOCKER: no iPhone available in sandbox"],
   "blocker":"No iPhone 16 / iPhone 13 mini available","phase":"P19"},
  {"id":"P19-M3","name":"Performance profiling (Instruments)","status":"BLOCKED_EXTERNAL",
   "evidence":["Spec: 'must not fabricate Instruments evidence; use runtime telemetry'"],
   "blocker":"No Mac/Xcode","phase":"P19"},
  {"id":"P19-M4","name":"Runtime telemetry fallback","status":"NOT_STARTED",
   "next":"Implement in-engine frame-time/CPU/memory sampler (permitted fallback per spec); write user://logs/telemetry.json","phase":"P19"}
 ],
 "P20": [{"id":"P20-M1","name":"Release candidate + final verification matrix","status":"NOT_STARTED","phase":"P20"}]
}

# status counts
counts = {"PASS":0,"IN_PROGRESS":0,"NOT_STARTED":0,"BLOCKED_EXTERNAL":0,"UNVERIFIED":0,"FAILED":0,"RESEARCHING":0}
for ph, ms in M.items():
    for m in ms:
        s = m["status"]
        counts[s] = counts.get(s,0) + 1

doc = {
  "generated": NOW,
  "branch": BRANCH,
  "head_commit": HEAD,
  "head_short": HEAD_SHORT,
  "governing_directives": ["V10","V10.1","V10.2 (resource research)","V10.3 (master roadmap)","V10.4 (ultimate production directive)"],
  "reconciliation_note": "V10.4 supersedes prior next-batch proposals and re-establishes the master build document as central authority. V10/V10.1 canon preserved (48 missions, 6 districts, 4 endings, 6 interludes, 5 disciplines, persistent systems, M38 betrayal, M46 revelation, M48 finale). V10.2 resource research folded into Phase 01 (now PASS with cited URLs). V10.3 21-phase structure governs phase ordering; V10.1 ~66-run framework governs run-level execution. CRITICAL CORRECTION this batch: previous 'Godot 4.7 does not exist' and 'Blender 5.2.5 does not exist' claims were wrong — both shipped in 2026 (4.7.2 stable Aug 2026, 5.2.0 LTS Jul 2026). Both downloaded and verified working this batch.",
  "toolchain": {
    "godot": {"version":"4.7.2 stable","release_date":"2026-08-18","source":"https://github.com/godotengine/godot/releases/tag/4.7.2-stable","verified":"project opens clean, regression 9/9 PASS"},
    "blender": {"version":"5.2.0 LTS","release_date":"2026-07-14","source":"https://www.blender.org/releases/5-2","verified":"build_ashfield.py + build_marcus.py EXPORT_OK"},
    "display": "Xvfb :99 + llvmpipe OpenGL3",
    "audio": "BLOCKED — no ALSA device, dummy driver only",
    "ios_operator": "BLOCKED_EXTERNAL — no macOS/Xcode/iPhone in sandbox; route documented for legitimate operator"
  },
  "ios_route_verdict": {
    "status": "BLOCKED_EXTERNAL",
    "reason": "Host is Linux; no macOS/Xcode/devices in sandbox. Spec explicitly permits marking signed export BLOCKED pending a Mac/Xcode operator and forbids fabricating an IPA.",
    "permitted_fallback": "Continue development + Xogot playtesting where available; use runtime telemetry instead of Instruments.",
    "documented_route": "https://docs.godotengine.org/en/stable/tutorials/export/exporting_for_ios.html",
    "xogot_route": "https://apps.apple.com/nl/app/6469385251 (free; permits playtest without Mac)",
    "evidence_citations": [
      "spec: 'requires a macOS computer with Xcode and export templates'",
      "spec: 'mark signed App Store export BLOCKED pending a legitimate Mac/Xcode build operator'",
      "spec: 'must not fabricate Instruments evidence; use runtime telemetry'"
    ]
  },
  "master_build_document": "production/master/MASTER_BUILD_DOCUMENT.html",
  "status_counts": counts,
  "phases": M
}

with open(f"{OUT}/MASTER_ROADMAP_STATUS.json","w") as f:
    json.dump(doc, f, indent=2)
print(f"WROTE {OUT}/MASTER_ROADMAP_STATUS.json ({os.path.getsize(OUT+'/MASTER_ROADMAP_STATUS.json')} bytes)")
print(f"Status: {counts}")
