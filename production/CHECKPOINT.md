# Production Checkpoint — LEVERAGE: CINDER CITY
**Saved:** 2026-12-10 03:18 UTC (V10.4 batches R04-R10)

## Git state (preserved, not reset)
- Branch: `main`
- HEAD: `ee9dcbc` (V10.4 R10 — Harbor Row district complete)
- Working tree: clean
- Commits this V10.4 run: 8 (R04 toolchain → R05 combat → R06 M02 → R07 M03+M04 → R08 M05+M06 → R09 M07+M08 → R10 M09-M16 + gitignore cleanup)

## Where execution stopped
- **Phase:** P11 (mission production) — Ashfield + Harbor Row districts COMPLETE (16/48 missions)
- **Next:** P12 Neon Mile district (M17-M24)

## What is complete (evidence-backed, 21 PASS / 7 IN_PROGRESS / 13 NOT_STARTED / 6 BLOCKED_EXTERNAL)

### Toolchain (corrected this run)
- Godot 4.7.2 stable (released 2026-08-18) — downloaded + verified
- Blender 5.2.0 LTS (released 2026-07-14) — downloaded + scripts verified
- Xvfb :99 + llvmpipe OpenGL3, no audio device, no macOS/Xcode/iPhone

### Master documents
- production/master/MASTER_BUILD_DOCUMENT.html (65 KB, 25 sections per V10.4 Rule 4)
- production/roadmap/MASTER_ROADMAP_STATUS.json + .html (V10.4 reconciled)
- production/CHECKPOINT.md (this file)

### Code + assets
- 10 autoload services (Events, SaveService, LedgerService, HeatService, OpenLine, MissionService, GameState, Logger, ScreenshotGrabber, RegressionTests)
- Marcus rig: 21 bones, 8 animations (idle, walk, punch_light, punch_heavy, kick, dodge, block, hitstun)
- 5 KayKit NPC prefabs (CC0, 76 anims each) — Barbarian, Knight, Mage, Rogue, Rogue_Hooded
- Ashfield GLB environment (31 nodes)
- 16 mission JSON files (M01-M16, all validate + state-machine tested)

### Regression suite (25/25 PASS under Godot 4.7.2)
- Save: blank/migrate/integrity (3)
- Mission validator: M01-M08 individual + M09-M16 sweep (9)
- Mission state machines: M01 + M02-M08 individual + M09-M16 sweep (9)
- Heat distinct deltas, OpenLine trust gating, Ledger debt token (3)
- Mission validator rejects bad graph (1)

### Districts complete
- **Ashfield (M01-M08)** — 8/8 PASS including boss Knuckles Dunne (3-phase, forced Cornered Fury)
- **Harbor Row (M09-M16)** — 8/8 PASS including boss The Captain Hayes (chain weapon, 3-phase)

### Story branches implemented (feed M48 ending selector)
- m04_escort_or_hidden (Ashfield)
- m07_diego_fate (PERMANENT morality — Burn It Down vs Clean Hands component)
- m08_knuckles_fate (kill vs spare district boss)
- m11_bribe_or_intel (economy unlock vs intel)
- m14_copy_or_destroy (Burn It Down ending path)
- m15_yuki_loyalty (Yuki ally flag for M48)

### Story threads opened (cross-act)
- theo_shipment (M05 opened, M12 confirmed) — Act 3 Foundry hook
- nina_trust (M13) — accumulates to M38 betrayal
- the_captain (M10) — M16 boss identity
- linh (M11 intel route) — Act 3 Foundry opener
- m06_knuckles_respect — gates M08 dialogue
- m15_yuki_ally — feeds M44 + M48

## What is partial
- P04 art direction (Ashfield only; 6-district palette table authored in master doc)
- P05 Marcus (locomotion + 6 Brawler combat anims; Kickboxing/Grappling/Drunken/Weapon pending)
- P07-ASH Ashfield scene (cell + M01 + M02 props; M03-M08 + boss arena missing in-scene)
- P08 core systems (services exist; enemy AI/vehicles/inventory missing)
- P10 cinematic (works but <30s, no music/dialogue VO)
- P17 UI (HUD+touch yes; menus/map/inventory missing)
- P12 Neon Mile + Hollows (data-driven missions next batch)
- P13 Foundry + Crown Square (data-driven missions after Neon Mile + Hollows)

## What is BLOCKED (external, per V10.4 + spec honesty clauses)
- P03-M5 / P16 audio — no audio device in sandbox
- P19-M1 iOS signed export — no macOS/Xcode (spec: BLOCKED permitted, IPA not fabricated)
- P19-M2 Xogot playtest — no iPhone device
- P19-M3 Instruments profiling — no Mac (spec: use runtime telemetry fallback)

## Next executable task (R11)
**P12 — Neon Mile district (M17-M24):** 8 missions following the same data-driven
pattern. Per master doc canon:
- M17 Neon Pulse, M18 The Lana Star, M19 Rex's Rules (baton unlock),
  M20 Mr. Kim's Margin (economy), M21 The Pulse Drops (branch),
  M22 Strobe and Shadow (stealth), M23 Star Power (branch),
  M24 Last Call (boss: Lana Star, Grappling)

After R11: R12 Hollows (M25-M32), R13 Foundry (M33-M40 incl. M38 betrayal),
R14 Crown Square (M41-M48 incl. M46 revelation + M48 finale).

## Do-not-do list (V10.4)
No destructive reset. No fabricated PASS. No IPA. No Instruments fabrication. No silent scope reduction.
No replacement of canon. Toolchain is Godot 4.7.2 + Blender 5.2 LTS — both real, both verified.
