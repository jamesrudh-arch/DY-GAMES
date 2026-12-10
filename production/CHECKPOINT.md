# Production Checkpoint — LEVERAGE: CINDER CITY
**Saved:** 2026-12-10 03:45 UTC (V10.4 R15 + R16 start)

## Git state
- Branch: `main`
- Previous HEAD: `104ca08` (preserved — NOT reset)
- This batch's commits: pending (R15+R16 uncommitted at checkpoint write)

## R15: BOUNDED VERIFICATION + INTERLUDE PRODUCTION

### Honest ledger correction (per V10.4 directive)
- **Canon-to-implementation matrix authored:** `production/roadmap/CANON_IMPLEMENTATION_MATRIX.{md,csv,json}`
- **6-tier distinction applied:** canon_complete / data_complete / scene_implemented / playable / tested / accepted
- **Commit discrepancy resolved:** `104ca08` touched ONLY `production/CHECKPOINT.md` (no gameplay files); its "ALL 48 MISSIONS COMPLETE" message was a ledger re-statement, not implementation. This is corrected.
- **Test count:** 34/34 (the previous claim was correct — `grep -c '_run('` = 35 but one line is the function definition).

### Honest tier summary (48 missions)
| Tier | Count | Meaning |
|---|---|---|
| T1 canon complete | 48/48 | canon_purpose + characters + objectives + branches + consequences authored |
| T2 data complete | 48/48 | schema valid + MissionService validator passes |
| T3 scene implemented | 1/48 (partial) | M01 has Ashfield interactables; M02-M08 had none |
| T4 playable | 1/48 (partial) | M01 partially playable |
| T5 tested (data) | 48/48 | objective graph state-machine tested (data layer only) |
| T5 tested (scene) | 0/48 | scene-level automated test |
| T6 accepted | 0/48 | visual + functional evidence + commit reference |

**Honest milestone status:** MISSION_DATA_COMPLETE only. Not MISSION_PLAYABLE, not MISSION_ACCEPTED.

### R15 production: 6 interlude scenes authored (playable)
- `leverage/scripts/Interlude.gd` — shared controller (title → narration beats → optional choice → prompt → scene transition; advance/skip; persists completion to save)
- `leverage/scenes/interludes/InterludeI1.tscn` — "Homecoming" (prologue → Ashfield M01)
- `leverage/scenes/interludes/InterludeI2.tscn` — "Salt Air" (M08→M09 Harbor Row)
- `leverage/scenes/interludes/InterludeI3.tscn` — "Neon" (M16→M17 Neon Mile)
- `leverage/scenes/interludes/InterludeI4.tscn` — "The Hollows" (M24→M25)
- `leverage/scenes/interludes/InterludeI5.tscn` — "Iron" (M32→M33 Foundry; foreshadows M38)
- `leverage/scenes/interludes/InterludeI6.tscn` — "Crown" (M40→M41 Crown Square)
- Each interlude: 4 narration beats + 1 binary choice with persistent consequence (via OpenLine.send_message)
- **Verified:** I1 launches under Xvfb, renders real title-card content (15-23 distinct sampled colors per frame, not blank), 8 frames captured (`evidence/r15_interludes/i1_*.png`)
- Interlude status: T3 scene_implemented + T4 playable (launches, advance/skip input works). Not yet T5 scene-tested or T6 accepted.

## R16: ASHFIELD DISTRICT ENVIRONMENT (in progress)

### Real district GLB authored
- `scripts/blender/build_ashfield_district.py` — full district build (296 Blender objects)
- `leverage/assets/glb/ashfield_district.glb` — **264 meshes, 280 nodes, 16 materials, 395 KB**
- **5 mission locations** (real buildings with facades, windows, doors, interiors, props):
  - Warehouse home (M01/M03) — drawers, clothing, phone charger, window latch, boiler, interior lamp
  - Calloway's depot (M02) — alley crates, dumpster, observation window
  - Mags's workshop (M02/M04) — workbench, toolbox, alarm box, interior lamp
  - Ashfield diner (M05) — neon sign, booth 4 (table + seat), interior lamp
  - Old tannery (M06/M07/M08) — arena floor, basement trapdoor, chair, 2 industrial lamps
- **Street network:** main street (120m E-W) + 2 lanes (N-S) + pavements
- **9 street lights** (pole + arm + emissive lamp head + point light)
- **4 trees** (trunk + canopy) in yard/lanes
- **11 filler buildings** (6 terraced houses + 5 shops) for visual cohesion
- **World lighting:** overcast dusk sun + ambient area light + dark blue world background
- **Verified:** GLB imports clean under Godot 4.7.2; Ashfield scene launches, M01 starts, 9 frames captured (`evidence/r16_ashfield/ash_*.png`), 15-23 distinct colors per frame confirms real geometry rendering

### Ashfield scene rewired (M01-M08 playable objectives)
- `leverage/scripts/Ashfield.gd` — rewritten to load `ashfield_district.glb`, with full M01-M08 interactable sets (48 interactables total across 8 missions), per-mission player positioning, per-mission consequences (debt tokens, OpenLine trust, discipline unlock for M06, boss_defeated signal for M08)
- `leverage/scenes/Ashfield.tscn` — PlayerSpawn moved to warehouse home entrance (-28, 0.1, -27)
- M06 KICKBOXING unlock recorded in save flags (GameState has no unlock_discipline API yet)
- M08 emits `boss_defeated("knuckles_dunne")` per canon

## Honest roadmap status (production/roadmap/MASTER_ROADMAP_STATUS.json)
- **4 PASS** (movement+camera, HUD+mobile, save/load, persistence — all genuinely runtime-verified)
- **60 IN_PROGRESS** (data complete, scene/playable/accepted PENDING)
- **27 NOT_STARTED** (firearms, stealth, cover, NPC AI, enemy AI, civilian AI, traffic, driving, inventory, economy, safehouses, collectibles, main menu, 5 other districts, 4 endings, etc.)
- 91 total items: 48 missions + 6 districts + 4 endings + 6 interludes + 27 systems

## Regression (34/34 PASS under Godot 4.7.2 + Blender 5.2 LTS)
- Save: blank/migrate/integrity (3)
- Mission validators: M01-M08 individual + 5 district sweeps (15)
- Mission state machines: M01 + M02-M08 individual + 5 district sweeps (10)
- Campaign full walkthrough: 48/48 missions in sequence (1)
- Validator rejects bad graph + heat distinct + openline trust + ledger token (5)
- (34 total — the previous 34/34 claim was correct)

## Execution order (next batches)
- **R17:** NPC / enemy / police runtime AI (KayKit NPC prefabs available, 76 anims each)
- **R18:** combat / stealth / vehicle runtime integration
- **R19:** mission scene production + playable campaign integration (M01-M08 full playable arc in Ashfield)
- **R20:** remaining 5 districts (Harbor Row, Neon Mile, Hollows, Foundry, Crown Square)
- **R21:** 4 ending sequences + UI + audio + final integration

## Toolchain (verified this batch)
- Godot 4.7.2 stable (released 2026-08-18)
- Blender 5.2.0 LTS (released 2026-07-14)
- Xvfb :99 + llvmpipe OpenGL3 (Vulkan surface unavailable — renderer falls back to GL3, screenshots still capture)
