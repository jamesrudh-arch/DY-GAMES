# LEVERAGE: CINDER CITY — Corrected 66-Run Roadmap Reconciliation

## Authority
This reconciliation is derived from the authoritative HTML Production Roadmap
(`upload/LEVERAGE_CINDER_CITY_COMPLETE_PRODUCTION_ROADMAP.html`).

## Roadmap Structure: 66 Runs

The 66 runs are organized as:

| Run Range | Category | Count |
|-----------|----------|-------|
| 01–07 | Foundation (forensics, toolchain, pipeline, canon, assets, visual bible, quality anchor) | 7 |
| 08–17 | Core systems (identity, title, cinematic, architecture, controls, Marcus, camera, combat, armory, save/audio) | 10 |
| 18–59 | Six districts × 7 runs each (geography, architecture, population, missions×2, polish, review) | 42 |
| 60–66 | Campaign integration, city simulation, UX, iPhone acceptance, regression, iOS build, final acceptance | 7 |
| **Total** | | **66** |

## Answers to Specific Questions

### 1. Why is Run 15 absent from the previously reported next-run list?

**Run 15 is NOT absent from the roadmap.** Run 15 is "Combat and stealth" — one of the 10 core system runs (08–17). It was erroneously omitted from the previously reported next-run list. The correct next-run sequence after the opening (Runs 08–13) is:

- Run 14: Camera, traversal and interaction
- **Run 15: Combat and stealth** (was erroneously skipped in the previous report)
- Run 16: Armory and equipment
- Run 17: Save, phone, Ledger and audio foundation

### 2. How are all 48 missions represented if Runs 18–59 contain only 42 district runs?

Each district has 7 runs: geography, architecture, population, first-4-missions, second-4-missions, polish, review. The mission implementation happens in runs 4 and 5 of each district block:

| District | Run Range | Mission Runs | Missions |
|----------|-----------|--------------|----------|
| Ashfield | 18–24 | 21 (M01–M04) + 22 (M05–M08) | M01–M08 (8 missions) |
| Harbor Row | 25–31 | 28 (M09–M12) + 29 (M13–M16) | M09–M16 (8 missions) |
| Neon Mile | 32–38 | 35 (M17–M20) + 36 (M21–M24) | M17–M24 (8 missions) |
| Hollows | 39–45 | 42 (M25–M28) + 43 (M29–M32) | M25–M32 (8 missions) |
| Foundry | 46–52 | 49 (M33–M36) + 50 (M37–M40) | M33–M40 (8 missions) |
| Crown Square | 53–59 | 56 (M41–M44) + 57 (M45–M48) | M41–M48 (8 missions) |
| **Total** | | **12 mission runs** | **48 missions** |

Each mission run implements 4 missions. 12 runs × 4 missions = 48 missions. ✓

### 3. Where are all six interludes implemented?

The six interludes are **not** assigned to individual dedicated runs. Per the roadmap:
> "Six interludes: all six implemented as playable authored content in exact V10 order. Do not infer missing placement from district labels."

The interludes are integrated across the district mission runs (18–59) at their canonical V10 positions between missions, and then fully verified in **Run 60 (Campaign continuity)** which explicitly states:
> "Integrate all 48 missions, six interludes and four endings into authoritative campaign state."

The interludes are authored during district mission runs at their correct story positions, then continuity-verified in Run 60.

### 4. Where are all six districts and four endings covered?

**Six districts** — each has a 7-run block:
- Ashfield: Runs 18–24
- Harbor Row: Runs 25–31
- Neon Mile: Runs 32–38
- Hollows: Runs 39–45
- Foundry: Runs 46–52
- Crown Square: Runs 53–59

**Four endings** — per the roadmap:
> "Four endings: all conditions, scenes, outcomes, credits transitions and replay/continue states."

The endings are authored as part of the Crown Square mission block (Runs 56–57, covering M41–M48 which includes the finale), then fully integrated and tested in **Run 60 (Campaign continuity)** with "Test every route with controlled save fixtures and full campaign playthroughs."

### 5. How do campaign continuity, city simulation, UX, regression and final acceptance fit into Runs 60–66?

| Run | Title | Purpose |
|-----|-------|---------|
| 60 | Campaign continuity | Integrate all 48 missions + 6 interludes + 4 endings into authoritative campaign state. Verify flags, choices, relationships, evidence, factions, unlocks, boss consequences. |
| 61 | Whole-city simulation | Integrate traffic, pedestrians, factions, police, witnesses, sound perception, combat, weather, water, vehicles, businesses, power, time, wildlife. Cross-system matrix. |
| 62 | UX, entertainment and difficulty | Playtest opening through endings. Entertainment, pacing, difficulty curves, onboarding. |
| 63 | Physical iPhone acceptance | Profile iPhone 16 and 13 mini in worst-case scenarios. |
| 64 | Regression, privacy and recovery | Full regression, save corruption/migration, app termination. |
| 65 | iOS build and release candidate | Verified macOS/Xcode, Xcode Cloud or approved remote build. |
| 66 | Final acceptance and launch | Independent acceptance, release tag, remote SHA verification. |

## Corrected Traceability Table

| Run | Title | Status | Evidence |
|-----|-------|--------|----------|
| 01 | Forensic baseline | PASS | evidence/run-001/ |
| 02 | Toolchain and environment | PASS | evidence/run-002/ |
| 03 | Blender-to-Godot pipeline | PASS | evidence/run-003/ |
| 04 | Canon and requirements ledger | PASS | evidence/run-004/ |
| 05 | Asset, tool and licence register | PASS | evidence/run-005/ |
| 06 | Local references and visual bible | PASS | evidence/run-006/ |
| 07 | Quality anchor and budgets | PASS | evidence/run-007/ |
| 08 | D'YOUNGS GAMES identity | PASS (desktop) | evidence/run-008/, OCR "D'YOUNGS GAMES" + "STUDIOS" |
| 09 | LEVERAGE title | PASS (desktop) | evidence/run-009/, OCR "LEVERAGE" + "CINDER CITY" |
| 10 | Cast reveal and opening cinematic | PASS (desktop) | evidence/run-010/, 14 screenshots, all 9 beats |
| 11 | Project architecture | PASS | evidence/run-011/ |
| 12 | Touch controls and accessibility | IN PROGRESS | evidence/run-012/ |
| 13 | Marcus and animation | PASS (R05 base) | evidence/run-005/, marcus_combat.glb |
| 14 | Camera, traversal and interaction | PASS | evidence/run-014/testing/run14_test.log (10/10) |
| 15 | Combat and stealth | PASS | evidence/run-015/testing/run15_test.log (18/18) |
| 16 | Armory and equipment | IN PROGRESS | — |
| 17 | Save, phone, Ledger and audio foundation | NOT STARTED | — |
| 18–24 | Ashfield (7 runs) | NOT STARTED | — |
| 25–31 | Harbor Row (7 runs) | NOT STARTED | — |
| 32–38 | Neon Mile (7 runs) | NOT STARTED | — |
| 39–45 | Hollows (7 runs) | NOT STARTED | — |
| 46–52 | Foundry (7 runs) | NOT STARTED | — |
| 53–59 | Crown Square (7 runs) | NOT STARTED | — |
| 60 | Campaign continuity | NOT STARTED | — |
| 61 | Whole-city simulation | NOT STARTED | — |
| 62 | UX, entertainment and difficulty | NOT STARTED | — |
| 63 | Physical iPhone acceptance | BLOCKED (no hardware) | — |
| 64 | Regression, privacy and recovery | NOT STARTED | — |
| 65 | iOS build and release candidate | BLOCKED (no macOS/Xcode) | — |
| 66 | Final acceptance and launch | NOT STARTED | — |

## Opening Sequence (Runs 08–13) Acceptance Status: NOT YET ACCEPTED

Outstanding items:
1. Complete all 9 cinematic beats in one uninterrupted fresh-launch test
2. Implement phone pickup interaction and animation
3. Make D'YOUNGS identity professionally legible at Godot runtime size
4. Make LEVERAGE title professionally legible at Godot runtime
5. Verify Marcus appearance, animation quality, story-appropriate identity
6. Verify dialogue audio, subtitle timing, transitions, audio levels
7. Verify complete boot→identity→title→cinematic→menu→New Game→M01 transition
8. Test touch interaction, safe areas, responsive UI on iPhone 16 and 13 mini

## Next Chronological Production Run

Runs 14 and 15 have PASSED (10/10 and 18/18 tests). Run 16 is IN PROGRESS.

After Run 16 passes, the next run is:
**Run 17: Save, phone, Ledger and audio foundation** — Versioned saves, atomic writes, backups, checkpoints, death/retry, phone/Open Line, Ledger, audio.
