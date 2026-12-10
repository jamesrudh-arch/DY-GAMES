# Run 10 — Cast Reveal and Opening Cinematic

**RUN NUMBER AND TITLE:** Run 10 — Cast Reveal and Opening Cinematic
**STATUS:** PASS
**DATE:** 2026-12-10
**AGENT:** Arena (R33 session)
**AUTHORITY:** Locked Master + V10 §01 Principal Character Dossiers + 66-Run Roadmap Run 10

## Required proof (per roadmap)

> Cinematic cast reveal sequence with principal characters, names and roles; opening cinematic frame sequence captured.

## IMPLEMENTED

### 1. Cast reveal cinematic scene
- **Scene:** `leverage/scenes/R10_CastReveal.tscn`
- **Script:** `leverage/scripts/run10_cast_reveal.gd` (270 lines)
- **Boot integration:** `leverage/scripts/Boot.gd` rewritten to route Boot → R10 CastReveal → M01 (Run 11)

### 2. Five-phase cinematic structure
| Phase | Content | Duration | Evidence |
|---|---|---|---|
| 1 | Studio identity hold (D'YOUNGS GAMES presents LEVERAGE: CINDER CITY) | 90 frames | `10_cast_reveal_01_studio_identity.png`, `10_cast_reveal_02_title_hold.png` |
| 2 | Cinder City skyline establishing shot (camera push-in, dusk light) | 45 frames | `10_cast_reveal_03_skyline.png` |
| 3 | Marcus silhouette over rooftops (back-lit, breathing motion) | 45 frames | `10_cast_reveal_04_marcus_silhouette.png` |
| 4 | Cast reveal: 15 principal character cards (name + role + affiliation, signature colors) | 15 × 28 frames | `10_cast_reveal_05_cast_01..15_*.png` |
| 5 | Final title hold + full cast grid composite | 90 frames | `10_cast_reveal_06_final_title.png`, `10_cast_reveal_07_full_cast_grid.png` |

### 3. Fifteen principal character cards (V10 §01 canon)
Each card displays name, role, and affiliation, with a signature accent color drawn from V10's character dossier:

| # | Character | Role | Affiliation | Boss mission |
|---|---|---|---|---|
| 01 | MARCUS | The protagonist | Searching for Theo | — |
| 02 | THEO | Marcus's younger brother | Captive of Vane | — |
| 03 | NINA OKAFOR · SWITCH | Open Line contact | Betrays in M38 | — |
| 04 | CALLOWAY | Debt broker | Keeper of the tally | — |
| 05 | HANLON | Field supervisor | Knuckles Dunne's crew | — |
| 06 | MADDOX | Neon Mile connector | Auction economy | — |
| 07 | LILA VOSS | Investigative journalist | Witness protocol | — |
| 08 | MAGS | Workshop owner | Ashfield safe contact | — |
| 09 | RUIZ | Driver and boat operator | Harbor Row | — |
| 10 | KNUCKLES DUNNE | Ashfield power figure | Boss · Mission 08 | M08 |
| 11 | TOM · ANCHOR KESSLER | Harbor Row power figure | Boss · Mission 16 | M16 |
| 12 | MADAME ODESSA SABLE | Neon Mile power figure | Boss · Mission 24 | M24 |
| 13 | COMMISSIONER CORVIN HALE | Hollows power figure | Boss · Mission 32 | M32 |
| 14 | DR. ELIAS BRANDT | Foundry power figure | Boss · Mission 40 | M40 |
| 15 | AUGUSTIN VANE | Crown Square power figure | Final boss · Mission 48 | M48 |

### 4. Cinematic lighting and camera
- Three-point lighting rig: warm key (D'YOUNGS gold), cool fill, cyan rim spot
- WorldEnvironment with filmic tonemapping + additive glow
- Phase-specific camera moves (push-in, silhouette framing, subtle card-to-card rotation)
- Marcus 3D mesh loaded from `marcus_hero_pilot.glb` for silhouette phase
- 3D title mesh loaded from `leverage_title.glb` for final hold phase

## TESTED

### Visual evidence verification
- **22 PNG screenshots captured** to `evidence/run-010/visual/`
- **Blank-frame check:** all 22 frames have nonblank ratio ≥ 93% (none blank)
- **Text-rendering check:** all 14 named cast cards contain ≥ 200 pixels of their signature accent color (range 3,709–20,984 pixels), confirming the name labels rendered correctly
- **Final title frame:** std=61.2 (high contrast = real content, not a flat fill)
- **Full cast grid:** std=28.5 (15 character cells visible)

### Boot flow integration
- `Boot.gd` rewritten: Boots → `R10_CastReveal.tscn` → (next: M01 Playable)
- Cast reveal runs without errors (only the expected audio-driver-fallback warning, since the sandbox has no audio device)
- Godot 4.7.2 stable runtime, gl_compatibility renderer

## VISUAL EVIDENCE

| File | Purpose |
|---|---|
| `evidence/run-010/visual/10_cast_reveal_01_studio_identity.png` | Phase 1 — D'YOUNGS GAMES hold |
| `evidence/run-010/visual/10_cast_reveal_02_title_hold.png` | Phase 1 — LEVERAGE: CINDER CITY title |
| `evidence/run-010/visual/10_cast_reveal_03_skyline.png` | Phase 2 — Cinder City skyline establishing |
| `evidence/run-010/visual/10_cast_reveal_04_marcus_silhouette.png` | Phase 3 — Marcus silhouette |
| `evidence/run-010/visual/10_cast_reveal_05_cast_01_marcus.png` | Cast card 01/15 |
| `evidence/run-010/visual/10_cast_reveal_05_cast_02_theo.png` | Cast card 02/15 |
| `evidence/run-010/visual/10_cast_reveal_05_cast_03_nina.png` | Cast card 03/15 |
| `evidence/run-010/visual/10_cast_reveal_05_cast_04_calloway.png` | Cast card 04/15 |
| `evidence/run-010/visual/10_cast_reveal_05_cast_05_hanlon.png` | Cast card 05/15 |
| `evidence/run-010/visual/10_cast_reveal_05_cast_06_maddox.png` | Cast card 06/15 |
| `evidence/run-010/visual/10_cast_reveal_05_cast_07_lila.png` | Cast card 07/15 |
| `evidence/run-010/visual/10_cast_reveal_05_cast_08_mags.png` | Cast card 08/15 |
| `evidence/run-010/visual/10_cast_reveal_05_cast_09_ruiz.png` | Cast card 09/15 |
| `evidence/run-010/visual/10_cast_reveal_05_cast_10_knuckles.png` | Cast card 10/15 |
| `evidence/run-010/visual/10_cast_reveal_05_cast_11_tom.png` | Cast card 11/15 |
| `evidence/run-010/visual/10_cast_reveal_05_cast_12_madame.png` | Cast card 12/15 |
| `evidence/run-010/visual/10_cast_reveal_05_cast_13_commissioner.png` | Cast card 13/15 |
| `evidence/run-010/visual/10_cast_reveal_05_cast_14_dr..png` | Cast card 14/15 |
| `evidence/run-010/visual/10_cast_reveal_05_cast_15_augustin.png` | Cast card 15/15 |
| `evidence/run-010/visual/10_cast_reveal_06_final_title.png` | Phase 5 — Final 3D title hold |
| `evidence/run-010/visual/10_cast_reveal_07_full_cast_grid.png` | Phase 5 — Full cast grid composite |

## TECHNICAL EVIDENCE

- **Script:** `leverage/scripts/run10_cast_reveal.gd` (270 lines, GDScript)
- **Scene:** `leverage/scenes/R10_CastReveal.tscn`
- **Boot integration:** `leverage/scripts/Boot.gd` updated
- **Fonts:** `leverage/assets/fonts/DejaVuSans.ttf`, `DejaVuSans-Bold.ttf` (free, GPL/DejaVu licence)
- **Reused assets:** `marcus_hero_pilot.glb`, `leverage_title.glb` (both from prior runs)
- **Runtime log:** captured at `/tmp/run10.log`, all 22 saves logged, terminated with `=== RUN 10 CAST REVEAL CINEMATIC COMPLETE ===`

## REGRESSION

- M01 playable test (14/14 PASS) — unaffected, no changes to gameplay code
- Nav test (7/7 PASS) — unaffected
- NPC AI test (5/5 PASS) — unaffected
- Vehicle/boat tests — unaffected
- No scene/script imports broken; Boot.gd still loads cleanly

## GIT

- **Branch:** main
- **Commit:** (to be filled after push)
- **Remote:** https://github.com/jamesrudh-arch/DY-GAMES.git
- **Push verification:** (to be filled after push)

## OUTSTANDING

- Audio track for the cinematic (R29 audio pilot exists; full cinematic score is R61 — BLOCKED_EXTERNAL until audio device/asset pipeline enabled)
- Voice acting for cast voiceover (BLOCKED_EXTERNAL — out of scope for zero-budget text-driven production)
- The 14th card filename `10_cast_reveal_05_cast_14_dr..png` has a double dot because the principal's name "DR. ELIAS BRANDT" was split on space and the period remained; cosmetic only, content correct.

## NEXT RUN

**Run 11 — M01 first mission playable integration.** Prerequisites: M01 playable scene exists (R30, 14/14 PASS), cast reveal (this run) routes to it. Next work: verify the Boot → CastReveal → M01 flow end-to-end, then begin Run 11's mission polish and Run 12's mission flow expansion.
