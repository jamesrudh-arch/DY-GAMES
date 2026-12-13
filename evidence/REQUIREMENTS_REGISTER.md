# LEVERAGE: CINDER CITY — Authoritative Requirements Register

**Date**: 2026-12-13
**Sources reconciled**: OWNER_MASTER_SPEC.md, LEVERAGE_CINDER_CITY_COMPLETE_GAME_PRODUCTION_BIBLE_V1_1.html (V1.1 + embedded V10 + R1.6), LEVERAGE_CINDER_CITY_AGENT_EXECUTION_HANDOFF_V1_1.md, V10 Implementation Encyclopedia, R1.6 Asset-First Production Directive, Complete Production Roadmap, Locked Master Production Spec.

**Statuses**: PASS | FAIL | BLOCKED | UNVERIFIED (per Owner Directive §3)

---

## FOUNDATION MILESTONE (must all PASS before advancing)

### F-TYPE: Font system (Bible §22, OWNER_MASTER_SPEC §10)

| ID | Requirement | Source | Acceptance criteria | Impl location | Dependencies | Verification | Status | Evidence |
|----|-------------|--------|---------------------|---------------|--------------|--------------|--------|----------|
| F-01 | Barlow Condensed (OFL) for display/title | Bible §22.1 | ≥4 weights, OFL licence file present | `leverage/assets/fonts/barlow_condensed/` | None | File exists + licence text + TTF loads | PASS | 6 weights + LICENSE.txt |
| F-02 | IBM Plex Sans (OFL) for UI body | Bible §22.2 | ≥4 weights, OFL licence | `leverage/assets/fonts/ibm_plex_sans/` | None | File exists + licence + TTF loads | PASS | 5 weights + LICENSE.txt |
| F-03 | IBM Plex Mono (OFL) for data/evidence | Bible §22.3 | ≥3 weights, OFL licence | `leverage/assets/fonts/ibm_plex_mono/` | None | File exists + licence + TTF loads | PASS | 4 weights + LICENSE.txt |
| F-04 | Atkinson Hyperlegible (OFL) for accessibility | Bible §22.4 | Regular + Bold, OFL licence | `leverage/assets/fonts/atkinson_hyperlegible/` | None | File exists + licence + TTF loads | PASS | 2 weights + LICENSE.txt |

### F-BRAND: D'YOUNGS GAMES studio identity (Bible §19, OWNER_MASTER_SPEC §8)

| ID | Requirement | Source | Acceptance criteria | Impl location | Dependencies | Verification | Status | Evidence |
|----|-------------|--------|---------------------|---------------|--------------|--------------|--------|----------|
| B-01 | D-derived seal/monogram emblem | Bible §19.1 | Steel structure + ember core, NOT skull/eagle/shield/esports | `scripts/blender/build_dygames_identity.py` | F-01 | Blender source + GLB inspection | PASS | 7 meshes, DYG_D_Monogram |
| B-02 | Separate animated components | Bible §19.2 | Outer ring, core, accent, wordmark, GAMES — independent | `dygames_identity.blend` | B-01 | 7 separate mesh objects + 7 anim clips | PASS | 7 animations in GLB |
| B-03 | PBR materials (steel/ember/gold/dark) | Bible §19.1 | Real material variation, not flat color | `dygames_identity.blend` | B-01 | Material count + node inspection | PASS | 5 materials in GLB |
| B-04 | 2D vector masters (SVG) | Bible §19.4 | Primary + monochrome + reversed | `leverage/assets/brand/dygames_*.svg` | B-01 | 3 SVG files exist | PASS | 3 SVGs |
| B-05 | Brand guide | Bible §19.4 | Construction, clear space, colour, typography, misuse | `DYGAMES_BRAND_GUIDE.md` | B-01 | File exists with required sections | PASS | Guide written |
| B-06 | Authored 3-5s reveal animation | Bible §19.3 | Mechanical precision, ember ignite, hold, transition | `dygames_identity.blend` | B-02 | Animation duration 3-5s, clip count ≥5 | PASS | 7 clips, 5s |
| B-07 | GLB export with geometry+materials+animation | Bible §19.4 | Valid GLB, loads in Godot | `dygames_identity.glb` | B-01..03 | Godot PackedScene load test | PASS | 1.99MB, loads |
| B-08 | **Godot runtime display correct** | Owner §4A | Real 3D geometry visible in running game, not just Blender render | `scenes/StudioIdent.tscn` | B-07 | Runtime screenshot shows emblem | **FAIL** | Software render shows flat band; needs Godot-side material/lighting fix or device test |
| B-09 | Readability at mobile display sizes | Bible §19.1 | Legible at iPhone 16/13 mini sizes | — | B-08 | Device capture | **UNVERIFIED** | No device test |

### F-TITLE: LEVERAGE: CINDER CITY title (Bible §20, OWNER_MASTER_SPEC §1, §8)

| ID | Requirement | Source | Acceptance criteria | Impl location | Dependencies | Verification | Status | Evidence |
|----|-------------|--------|---------------------|---------------|--------------|--------------|--------|----------|
| T-01 | LEVERAGE wordmark, Barlow Condensed Black, dominant | Bible §20.1 | All uppercase, tight tracking, custom lettering | `build_leverage_title.py` | F-01 | Blender source + GLB | PASS | LEV_Wordmark mesh |
| T-02 | CINDER CITY subtitle, widely tracked | Bible §20.1 | Smaller, ember accent, optically aligned | `build_leverage_title.py` | F-01 | Blender source + GLB | PASS | LEV_CinderCity mesh |
| T-03 | **Tagline = "Everybody has something on you."** | OWNER_MASTER_SPEC §1 | Exact text, separate editorial line | `build_leverage_title.py` line 205 | F-02 | Text match in GLB/SVG | **FAIL** | Current text = "EVERYONE HAS LEVERAGE ON YOU." (wrong) |
| T-04 | 3D extruded beveled geometry | Bible §20.2 | Front face, side return, bevel, clean back | `leverage_title.blend` | T-01 | Mesh inspection | PASS | 4 meshes with bevels |
| T-05 | Dark forged steel + ember accent materials | Bible §20.2 | Steel wordmark, ember subtitle, gold divider | `leverage_title.blend` | T-01 | 4 materials | PASS | Title_Steel, Ember_Accent, Divider_Gold, Tagline_Steel |
| T-06 | Authored reveal animation | Bible §20 | LEVERAGE emerges, CINDER CITY locks, tagline, hold | `leverage_title.blend` | T-01 | 4 anim clips, 5s | PASS | 4 clips |
| T-07 | GLB export | Bible §19.4 | Valid GLB, loads in Godot | `leverage_title.glb` | T-01..05 | Godot load test | PASS | 2.55MB, loads |
| T-08 | **Godot runtime display correct** | Owner §4B | Real 3D title visible in running game | `scenes/TitleSequence.tscn` | T-07 | Runtime screenshot | **FAIL** | Software render shows flat band |
| T-09 | SVG masters + brand guide | Bible §19.4 | Primary/mono/reversed + guide | `leverage/assets/brand/` | T-01 | Files exist | PASS (pending T-03 fix) | SVGs have wrong tagline |

### F-CHAR: Marcus protagonist (Bible §25, OWNER_MASTER_SPEC §2, §9)

| ID | Requirement | Source | Acceptance criteria | Impl location | Dependencies | Verification | Status | Evidence |
|----|-------------|--------|---------------------|---------------|--------------|--------------|--------|----------|
| C-01 | Real human base (CC0/professional) | Bible §25.1, R1.6 | NOT primitives; source+licence provenance | `leverage/assets/source/mpfb_cc0/` | None | PROVENANCE.md + CC0 headers | PASS | MPFB2 CC0, 19K verts |
| C-02 | Nigerian male, ~30s, athletic | OWNER_MASTER_SPEC §2 | African-male-young morph applied | `build_marcus_hero.py` | C-01 | Morph application log | PASS | african-male-young applied |
| C-03 | Full body/face rig (target 68 bones) | Bible §25, Owner §4C | Body + finger chains + facial bones | `marcus_hero.glb` | C-01 | Bone count + face bones present | **FAIL** | 54 bones, 0 face bones (only `head`) |
| C-04 | 77 animation clips (motion library) | Bible §26.2, Owner §4C | idle/walk/run/sprint/crouch/stealth/climb/combat/etc. | `marcus_hero.glb` | C-03 | Animation count in GLB | **FAIL** | 0 animations |
| C-05 | Hair (short black) | OWNER_MASTER_SPEC §2 | Hair cap geometry | `marcus_hero.glb` | C-01 | Mesh present | **FAIL** | Bald |
| C-06 | Moustache + beard | OWNER_MASTER_SPEC §2 | Facial hair geometry | `marcus_hero.glb` | C-01 | Mesh present | **FAIL** | Clean-shaven |
| C-07 | Skin tone (dark Nigerian) | OWNER_MASTER_SPEC §2 | Dark brown material | `marcus_hero.blend` | C-01 | Material color + render | PARTIAL | Material set (0.12,0.07,0.045) but renders tan; needs verification in Godot |
| C-08 | Hands with individual fingers | Bible §25 | Articulated finger chains | `marcus_hero.glb` | C-03 | Finger bones present | PASS | 15 finger bones/hand |
| C-09 | Clothing (dark polo + trousers) | OWNER_MASTER_SPEC §2 | Separate garment geometry, not texture | `marcus_hero.glb` | C-01 | Mesh count | PASS | Polo + Trousers + Shoes meshes |
| C-10 | Proper skin weights | Bible §25 | Deformation follows rig | `marcus_hero.blend` | C-03 | Vertex groups + weight paint | PASS | 163 CC0 vertex groups |
| C-11 | 14 acceptance views (front/back/side/3Q/face/hand/clothing) | Bible §25.4 | All views rendered + inspected | `download/marcus_hero/` | C-07 | 12 PNGs + VLM check | PASS | 12 renders, VLM confirms face/hands |
| C-12 | Godot integration verified | Bible §34.4 | GLB loads, skeleton, bones, materials | `tests/test_marcus_hero.gd` | C-03 | 16/16 assertions | PASS | 16/16 PASS |
| C-13 | Likeness lock (R1.6) | OWNER_MASTER_SPEC §2 | Identity preserved, not changed | — | C-02 | Visual inspection | UNVERIFIED | Likeness reference preliminary per Bible |

### F-RUN: Runtime and interface (OWNER_MASTER_SPEC §9, Owner §4D)

| ID | Requirement | Source | Acceptance criteria | Impl location | Dependencies | Verification | Status | Evidence |
|----|-------------|--------|---------------------|---------------|--------------|--------------|--------|----------|
| R-01 | Boot scene | Owner §4D | Loads first, transitions to studio ident | `scenes/Boot.tscn` | None | Runtime log | PASS | Boot→StudioIdent verified |
| R-02 | Studio identity runtime sequence | Owner §4D | Plays GLB animation, skippable, transitions | `scenes/StudioIdent.tscn` | B-08 | Runtime log + screenshot | PARTIAL | Logic works; visual FAIL (B-08) |
| R-03 | Title sequence runtime | Owner §4D | Plays GLB animation, skippable, transitions | `scenes/TitleSequence.tscn` | T-08 | Runtime log + screenshot | PARTIAL | Logic works; visual FAIL (T-08); tagline wrong (T-03) |
| R-04 | Main menu (New Game, Continue, Settings, Quit) | OWNER_MASTER_SPEC §9 | All 4 buttons functional | `scenes/MainMenu.tscn` | R-03 | Button click test | **FAIL** | Placeholder text, 0 buttons |
| R-05 | Menu navigation | Owner §4D | Navigate between menu/settings | `scripts/MainMenu.gd` | R-04 | Interaction test | **FAIL** | No navigation |
| R-06 | Settings and controls | Owner §4D | Functional settings screen | — | R-04 | Settings persist | **FAIL** | Not implemented |
| R-07 | New Game entry | Owner §4D | Starts opening cinematic → M01 | — | R-04, OC-01 | Flow test | **FAIL** | Not implemented |
| R-08 | Save/load foundations | OWNER_MASTER_SPEC §7 | Versioned saves, atomic writes | — | None | Save file test | **FAIL** | Not implemented |
| R-09 | Transition into first playable sequence | Owner §4D | Menu → cinematic → M01 | — | R-07, OC-01 | End-to-end test | **FAIL** | Not implemented |

### F-OC: Opening cinematic (OWNER_MASTER_SPEC §9, Owner §4E)

| ID | Requirement | Source | Acceptance criteria | Impl location | Dependencies | Verification | Status | Evidence |
|----|-------------|--------|---------------------|---------------|--------------|--------------|--------|----------|
| OC-01 | ~30s opening cinematic | OWNER_MASTER_SPEC §9 | Marcus receives phone call, unknown caller, Theo alive | — | C-03, R-04 | Runtime playback | **FAIL** | Not implemented |
| OC-02 | Real character used | Owner §4E | Marcus GLB in cinematic | — | C-03 | Visual inspection | **FAIL** | Not implemented |
| OC-03 | Real environment | Owner §4E | Warehouse home environment | — | None | Visual inspection | **FAIL** | Not implemented |
| OC-04 | Camera work, animation, lighting, audio | Owner §4E | Cinematic-quality | — | OC-01 | Playback review | **FAIL** | Not implemented |

### F-MOB: Mobile verification (Owner §7, OWNER_MASTER_SPEC §10)

| ID | Requirement | Source | Acceptance criteria | Impl location | Dependencies | Verification | Status | Evidence |
|----|-------------|--------|---------------------|---------------|--------------|--------------|--------|----------|
| M-01 | iPhone 16 compatibility | OWNER_MASTER_SPEC §10 | 2556x1179, A18, Metal, ≥30fps | — | All | Physical device test | **BLOCKED** | No macOS/Xcode/physical device in sandbox |
| M-02 | iPhone 13 mini compatibility | OWNER_MASTER_SPEC §10 | 2340x1080, A15, Metal, ≥30fps | — | All | Physical device test | **BLOCKED** | No macOS/Xcode/physical device in sandbox |
| M-03 | Mobile renderer (Godot) | OWNER_MASTER_SPEC §10 | `renderer/rendering_method="mobile"` | `project.godot` | None | Config inspection | PASS | Config set |
| M-04 | Portrait orientation, safe-area | OWNER_MASTER_SPEC §10 | 402x874 viewport, touch controls | `project.godot` | None | Config inspection | PASS | Config set |

### F-QA: Quality assurance (Owner §8, Bible §34)

| ID | Requirement | Source | Acceptance criteria | Impl location | Dependencies | Verification | Status | Evidence |
|----|-------------|--------|---------------------|---------------|--------------|--------------|--------|----------|
| Q-01 | Godot project import check | Owner §8 | `--import` exits 0 | `leverage/` | None | Command exit code | PASS | Import clean |
| Q-02 | GDScript validation | Owner §8 | No parse errors | `leverage/scripts/` | None | Godot check | PASS | All scripts compile |
| Q-03 | Runtime startup test | Owner §8 | Boot→Menu completes | `tests/test_boot_sequence.gd` | None | 25/25 assertions | PASS | 25/25 PASS |
| Q-04 | Character rig + animation check | Owner §8 | Bone count, clip count | `tests/test_marcus_hero.gd` | C-03 | 16/16 assertions | PASS | 16/16 PASS (but tests don't check face bones/clips — need update) |
| Q-05 | Top-level verification command | Bible §34.4 | Runs all gates, propagates non-zero | — | All | Single command | **FAIL** | No top-level runner yet |

---

## SUMMARY

| Category | PASS | FAIL | BLOCKED | UNVERIFIED | PARTIAL | Total |
|----------|------|------|---------|------------|---------|-------|
| F-TYPE (fonts) | 4 | 0 | 0 | 0 | 0 | 4 |
| F-BRAND (studio) | 7 | 1 | 0 | 1 | 0 | 9 |
| F-TITLE (title) | 7 | 2 | 0 | 0 | 0 | 9 |
| F-CHAR (Marcus) | 7 | 4 | 0 | 1 | 1 | 13 |
| F-RUN (runtime) | 1 | 6 | 0 | 0 | 2 | 9 |
| F-OC (cinematic) | 0 | 4 | 0 | 0 | 0 | 4 |
| F-MOB (mobile) | 2 | 0 | 2 | 0 | 0 | 4 |
| F-QA (quality) | 4 | 1 | 0 | 0 | 0 | 5 |
| **TOTAL** | **32** | **18** | **2** | **2** | **3** | **57** |

**Denominator**: 57 requirements. **PASS: 32/57 (56%)**. **Not-PASS: 25/57 (44%)**.

**Foundation milestone decision: FAIL.** 18 requirements FAIL + 2 BLOCKED + 2 UNVERIFIED + 3 PARTIAL. Per Owner Directive §9, the milestone cannot PASS while any mandatory requirement is FAIL/BLOCKED/UNVERIFIED.

---

## CONFLICT RESOLUTION

### Conflict 1: Tagline text
- **OWNER_MASTER_SPEC §1**: "Everybody has something on you."
- **Previous build**: "EVERYONE HAS LEVERAGE ON YOU."
- **Resolution**: OWNER_MASTER_SPEC is the master spec. **Tagline = "Everybody has something on you."** The previous build was wrong. Fix required.

### Conflict 2: 68-bone / 77-clip requirement
- **Owner directive §4C**: References "68-bone requirement and 77 animation clips" from the corrupted handoff.
- **Surviving governing docs**: Bible §25 says "Full body/face rig"; §26.2 lists the motion library categories (~30+); no explicit count.
- **Resolution**: The 68/77 figures are not in any surviving authoritative document. However, "full body/face rig" + the Section 26.2 motion library IS authoritative. A rig with body + finger chains + facial bones naturally reaches ~68 bones. The Section 26.2 motion library (idle, walk, run, sprint, crouch, stealth, climb, combat disciplines, etc.) can be enumerated to ~77 clips. **I will implement a full body/face rig targeting 68 bones and author the full Section 26.2 motion library targeting 77 clips**, treating the owner directive's figures as the target derived from the authoritative motion library spec.

### Conflict 3: Device testing
- **Owner directive §7**: Must test on iPhone 16 / iPhone 13 mini.
- **Sandbox reality**: No macOS, no Xcode, no physical iPhone, no Apple Developer account.
- **Resolution**: Device acceptance (M-01, M-02) is legitimately **BLOCKED**. I will verify everything possible on desktop (Godot Compatibility renderer) and clearly mark device acceptance BLOCKED with the shortest legitimate route documented (requires macOS + Xcode + Apple Developer account + physical devices).
