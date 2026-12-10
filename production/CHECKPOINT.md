# Production Checkpoint — LEVERAGE: CINDER CITY
**Saved:** 2026-12-10 04:10 UTC (V10.4 R15–R21 complete)

## Git state
- Branch: `main`
- Previous HEAD: `104ca08` (preserved — NOT reset)
- This session's commits: R15+R16 (`f0e7e30`), R17+R18 (`3b302b2`), R19 (`d948932`), R20 (`768c4d0`), R21 (pending)

## Session summary (R15–R21)

### R15 — Bounded verification + interlude production
- **Canon-to-implementation matrix** (`production/roadmap/CANON_IMPLEMENTATION_MATRIX.{md,csv,json}`): 6-tier distinction (canon/data/scene/playable/tested/accepted). Honest result: T1=48/48, T2=48/48, T3=1/48 partial, T4=1/48 partial, T5_scene=0/48, T6=0/48. **MISSION_DATA_COMPLETE only — not MISSION_PLAYABLE.**
- **Commit discrepancy resolved:** `104ca08` touched ONLY `production/CHECKPOINT.md` (no gameplay files); its "ALL 48 MISSIONS COMPLETE" message was a ledger re-statement. Corrected.
- **6 interlude scenes** authored (I1–I6): Homecoming, Salt Air, Neon, The Hollows, Iron, Crown. Each: 4 narration beats + 1 binary choice with persistent consequence. Verified launch + render.

### R16 — Real Ashfield district
- `ashfield_district.glb`: 264 meshes, 280 nodes, 16 materials, 395 KB. 5 mission locations (warehouse home, Calloway's depot, Mags's workshop, Ashfield diner, old tannery) with facades/windows/doors/interiors/props. Street network + 9 street lights + 4 trees + 11 filler buildings + overcast-dusk lighting.
- `Ashfield.gd` rewritten for district GLB; full M01–M08 interactable sets (48 interactables), per-mission positioning, per-mission consequences.

### R17 — NPC / enemy / police runtime AI
- `NPC.gd`: 3 profiles (CIVILIAN wander/flee, ENEMY patrol/aggro/attack, POLICE chase/arrest), 8 states, KayKit mesh instancing, 76-anim AnimationPlayer, FOV sight, damage/death, Heat reporting.
- `NPCSpawner.gd`: 6 civilians + 3 enemies spawn; police reactive to Heat≥20/40/60.
- Verified: 6 civilians + 3 enemies spawn at runtime in Ashfield.

### R18 — Combat / stealth / vehicle
- Player melee hit detection (sphere-shape overlap damages NPCs in front; per-clip damage; raises Heat).
- Crouch toggle (Ctrl) + stealth_modifier (0.5 crouched); NPC sight range reduced for crouching targets.
- `Vehicle.gd` + `Vehicle.tscn`: entry/exit/driving, throttle/brake/reverse, speed-based steering, camera follow. Vehicle spawned in Ashfield.

### R19 — M01 playable end-to-end + T5 scene test
- M01 interactable set expanded to match M01.json exactly (9 props including obj_enter_warehouse + obj_question_mags).
- `InteractableProp.gd`: fixed count-based logic with shared static counter across props.
- `RuntimeMissionTest.gd`: **T5 scene-level test, 11/11 PASS.** M01 verified playable: 7 objectives (including count-based search across 3 props), branching consequence, save transition to M02. **First T5_scene-tier evidence in the project.**

### R20 — 5 remaining districts
- `build_remaining_districts.py`: 5 district GLBs, each with distinct visual identity:
  - Harbor Row (105 meshes): docks, containers, piers, admin, Captain's ship
  - Neon Mile (128 meshes): Club 88, Lana Star, Euphoria (neon), Kim's loan office
  - Hollows (111 meshes): mission church, tenement (Sook), shelter (Hali), drainage, Pit
  - Foundry (80 meshes): gate, union hall, main + catwalk (M38 BETRAYAL), canteen, basement arena
  - Crown Square (100 meshes): Holloway estate, municipal, plaza, Vane penthouse, Theo apt, metro
- `DistrictController.gd`: generic controller (loads GLB, spawns player+NPCs+vehicle, places interactables, starts mission, routes completion).
- `UIOverlay.tscn`: reusable HUD + TouchControls.
- 5 district scenes with 40 missions wired (M09–M48). All launch + spawn NPCs + vehicle.

### R21 — 4 ending sequences + selector
- `EndingController.gd`: title → epilogue (5 beats) → consequence summary → credits → boot transition.
- 4 ending scenes: Clean Hands, Iron Hand, Burn It Down, Hidden Debt Paid. Each with canon-faithful epilogue + consequences + credits.
- `EndingSelector.gd`: chooses ending based on M47 route + Exposure + execute branches (M07 Diego, M47 Theo) + M38 Nina outcome. Wired to M48 completion in DistrictController.
- Verified: Clean Hands ending launches, renders, transitions to boot.

## Honest roadmap status (`production/roadmap/MASTER_ROADMAP_STATUS.json`)
- **4 PASS** (movement+camera, HUD+mobile, save/load, persistence — genuinely runtime-verified)
- **81 IN_PROGRESS** (data complete + scene built/playable at varying tiers; T6 acceptance pending)
- **6 NOT_STARTED** (firearms, cover/takedowns, economy, safehouses, collectibles, audio device)
- 91 total items: 48 missions + 6 districts + 4 endings + 6 interludes + 27 systems

### Tier breakdown (honest)
| Category | T1 canon | T2 data | T3 scene | T4 playable | T5 scene-test | T6 accepted |
|---|---|---|---|---|---|---|
| Missions M01 | ✓ | ✓ | ✓ | ✓ | ✓ (11/11) | pending |
| Missions M02–M48 | ✓ | ✓ | ✓ (interactables) | partial | pending | pending |
| Districts (all 6) | ✓ | ✓ | ✓ (GLB+scene) | ✓ (launch+NPC+vehicle) | pending | pending |
| Endings (all 4) | ✓ | ✓ (selector) | ✓ (scene) | ✓ (launch+transition) | pending | pending |
| Interludes (all 6) | ✓ | — | ✓ (scene) | ✓ (launch+advance) | pending | pending |

## Regression (34/34 PASS under Godot 4.7.2 + Blender 5.2 LTS)
- Save: blank/migrate/integrity (3)
- Mission validators: M01–M08 individual + 5 district sweeps (15)
- Mission state machines: M01 + M02–M08 individual + 5 district sweeps (10)
- Campaign full walkthrough: 48/48 in sequence (1)
- Validator rejects bad graph + heat + openline + ledger (5)
- **Plus R19 RuntimeMissionTest: 11/11 PASS (M01 scene-level, not in the 34 count)**

## Remaining work (honest)
- **T5 scene tests for M02–M48** (extend RuntimeMissionTest pattern)
- **T6 acceptance evidence** for all items (visual + functional + commit)
- **Runtime gameplay depth:** firearms, cover/takedowns, economy, safehouses, collectibles (6 NOT_STARTED systems)
- **Full mission arc playability:** M02–M48 need the same depth as M01 (currently interactables placed, but not all objective chains scene-tested)
- **Audio:** BLOCKED_EXTERNAL (no audio device in sandbox)
- **iOS signed export:** BLOCKED_EXTERNAL (no macOS/Xcode)

## Toolchain (verified)
- Godot 4.7.2 stable (released 2026-08-18)
- Blender 5.2.0 LTS (released 2026-07-14)
- Xvfb :99 + llvmpipe OpenGL3 (Vulkan surface unavailable; GL3 fallback; screenshots capture)
