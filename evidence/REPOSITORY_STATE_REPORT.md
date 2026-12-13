# LEVERAGE: CINDER CITY — Repository-State Report

**Date**: 2026-12-13
**Prepared by**: Production agent (per Owner Directive §2, §12)
**Purpose**: Establish exact repository state before any modifications.

---

## 1. Repository identity

| Field | Value |
|-------|-------|
| Remote URL | `https://github.com/jamesrudh-arch/DY-GAMES.git` |
| Active branch | `main` |
| Local HEAD | `8c8abe9` — "LEVERAGE: Marcus hero character — real CC0 human base (MPFB2), 54 bones, 112K verts" |
| Remote HEAD (`origin/main`) | `8c8abe9` (identical) |
| Tracking branch | `main` → `origin/main` (in sync) |
| Working tree status | **CLEAN** (0 uncommitted changes) |

**Conclusion**: Local and remote are in sync at `8c8abe9`. No force-push, reset, or branch deletion is required or justified.

---

## 2. Commit history (full, production-relevant)

```
8c8abe9  LEVERAGE: Marcus hero character — real CC0 human base (MPFB2), 54 bones, 112K verts
aa1a8b6  Remove environment skills/ from project repo (not project files)
ab9dbfc  LEVERAGE: V1.1 Bible compliance — studio identity, title, fonts, runtime sequence
33b2a90  LEVERAGE: CINDER CITY title identity — professional 3D title   [pre-session]
d741650  LEVERAGE: D'YOUNGS GAMES studio identity — professional 3D logo [pre-session]
14de3db  LEVERAGE: CINDER CITY — Clean rebuild baseline (orphan)         [baseline]
```

- The clean-rebuild baseline is `14de3db` (orphan commit).
- `8c8abe9` **does belong** to the active production history (it is the current HEAD of `main`).
- `d741650` and `33b2a90` are pre-session commits that established the initial studio identity and title (later superseded/rebuilt by `ab9dbfc`).
- Two stash commits (`9448432`, `40c44f9`) exist on the stash ref but are not part of `main`.

---

## 3. Surviving project artefacts (110 tracked files)

### 3.1 Governing documents (`upload/` + `governance/`)
- `upload/LEVERAGE_CINDER_CITY_COMPLETE_GAME_PRODUCTION_BIBLE_V1_1.html` — **V1.1 Bible** (governing authority, 2.0MB, contains embedded V10 + R1.6)
- `upload/LEVERAGE_CINDER_CITY_AGENT_EXECUTION_HANDOFF_V1_1.md` — Execution handoff (clean, 33 lines)
- `upload/LEVERAGE_CINDER_CITY_ARENA_ALL_IN_ONE_MASTER_DIRECTIVE_V10_IMPLEMENTATION_ENCYCLOPEDIA.html` — V10
- `upload/LEVERAGE_CINDER_CITY_R1.6_COMPLETE_ASSET_FIRST_PRODUCTION_DIRECTIVE.html` — R1.6
- `upload/LEVERAGE_CINDER_CITY_COMPLETE_PRODUCTION_ROADMAP.html` — Roadmap
- `upload/LEVERAGE_CINDER_CITY_LOCKED_MASTER_PRODUCTION_SPEC.html` — Locked spec
- `upload/LEVERAGE_CINDER_CITY_V10_IMPLEMENTATION_ENCYCLOPEDIA_COMPANION.html` — V10 companion
- `governance/LEVERAGE_CINDER_CITY_COMPLETE_GAME_PRODUCTION_BIBLE_V1_1.html` — Pristine read-only copy (SHA-256 `b383a978…`)
- `OWNER_MASTER_SPEC.md` — Owner master spec (275 lines)

### 3.2 Studio identity (D'YOUNGS GAMES)
- `scripts/blender/build_dygames_identity.py` — Build script (reproducible)
- `scripts/blender/dygames_identity.blend` — Blender source
- `leverage/assets/models/dygames_identity.glb` — Runtime GLB (1.99MB, 7 meshes, 5 materials, 7 anims)
- `leverage/assets/brand/dygames_primary.svg` / `_monochrome.svg` / `_reversed.svg` — 2D masters
- `leverage/assets/brand/DYGAMES_BRAND_GUIDE.md` — Brand guide
- `download/dygames_identity/dygames_hero.png` — Blender render

### 3.3 Game title (LEVERAGE: CINDER CITY)
- `scripts/blender/build_leverage_title.py` — Build script
- `scripts/blender/leverage_title.blend` — Blender source
- `leverage/assets/models/leverage_title.glb` — Runtime GLB (2.55MB, 4 meshes, 4 materials, 4 anims)
- `leverage/assets/brand/leverage_title_primary.svg` / `_monochrome.svg` / `_reversed.svg`
- `leverage/assets/brand/LEVERAGE_TITLE_BRAND_GUIDE.md`
- `download/leverage_title/leverage_title.png` — Blender render

### 3.4 Fonts (OFL)
- `leverage/assets/fonts/barlow_condensed/` — 6 weights + LICENSE.txt
- `leverage/assets/fonts/ibm_plex_sans/` — 5 weights + LICENSE.txt
- `leverage/assets/fonts/ibm_plex_mono/` — 4 weights + LICENSE.txt
- `leverage/assets/fonts/atkinson_hyperlegible/` — 2 weights + LICENSE.txt
- `scripts/download_fonts.py` — Reproducible download script

### 3.5 Marcus character
- `scripts/blender/build_marcus_hero.py` — Build script
- `scripts/blender/marcus_hero.blend` — Blender source
- `leverage/assets/models/characters/marcus_hero.glb` — Runtime GLB (6.4MB, 4 meshes, 4 materials, **54 bones, 0 animations**)
- `leverage/assets/source/mpfb_cc0/` — CC0 source provenance (base.obj, rig.json, weights.json, morphs, PROVENANCE.md)
- `download/marcus_hero/marcus_01..12_*.png` — 12 acceptance view renders

### 3.6 Godot project (`leverage/`)
- `project.godot` — Godot 4.7.2, Mobile renderer, 5 autoloads (Log, Bus, State, Trans, Capture)
- `autoload/` — Logger.gd, Events.gd, GameState.gd, TransitionManager.gd, Capture.gd
- `scenes/` — Boot.tscn, StudioIdent.tscn, TitleSequence.tscn, MainMenu.tscn
- `scripts/` — Boot.gd, StudioIdent.gd, TitleSequence.gd, MainMenu.gd
- `tests/` — test_boot_sequence.gd (25/25 PASS), test_marcus_hero.gd (16/16 PASS)

### 3.7 Evidence
- `evidence/BRAND_TITLE_ACCEPTANCE.md`
- `evidence/MARCUS_ACCEPTANCE.md`
- `download/runtime_evidence/runtime_00..07_*.png` — 8 runtime screenshots

---

## 4. Discrepancies discovered (verified, not assumed)

### D-01: TAGLINE IS WRONG — FAIL
- **Owner Master Spec §1**: Approved tagline = **"Everybody has something on you."**
- **Current implementation**: Tagline = **"EVERYONE HAS LEVERAGE ON YOU."**
- **Affected files**: `scripts/blender/build_leverage_title.py` (lines 7, 201, 205), `leverage/assets/brand/leverage_title_primary.svg`, `leverage/assets/brand/LEVERAGE_TITLE_BRAND_GUIDE.md` (lines 6, 66), and the baked GLB.
- **Impact**: The title sequence, SVG masters, and brand guide all carry the wrong tagline. This is a canon violation.

### D-02: MARCUS RIG INCOMPLETE — FAIL
- **Bible §25 / V10**: "Full body/face rig"
- **Owner directive §4C**: 68-bone requirement, 77 animation clips (sourced from corrupted handoff; not in surviving docs, but "full body/face rig" + Section 26.2 motion library is authoritative)
- **Current GLB**: 54 bones (53 game-engine + 1 neutral), **0 face bones** (only `head`), **0 animation clips**
- **Gap**: Missing ~14 facial bones (jaw, eyes L/R, brows, lips) and the entire Section 26.2 motion library (idle, walk, run, sprint, crouch, stealth, climb, combat disciplines, etc.)

### D-03: MARCUS HAS NO HAIR / MOUSTACHE / BEARD — FAIL
- **Owner Master Spec §2**: "Short black hair, neatly trimmed moustache and beard"
- **Current GLB**: Bald base mesh, clean-shaven
- **Gap**: Hair cap, moustache, and beard geometry not yet created

### D-04: MARCUS SKIN TONE UNVERIFIED IN GODOT — FAIL
- **Bible §25.4**: 14 acceptance views required, verified in Godot
- **Current**: 12 Blender renders exist; skin renders as medium tan in Cycles, **not verified in Godot runtime**
- **Gap**: Godot-side material verification missing

### D-05: MAIN MENU IS A PLACEHOLDER WITH DEAD CONTROLS — FAIL
- **Owner Master Spec §9**: Main menu must have New Game, Continue, Settings, Quit — all functional
- **Current `MainMenu.gd`**: Displays a static text label "Main Menu (placeholder)". No buttons, no navigation, no functionality.
- **Gap**: Entire menu system missing

### D-06: OPENING CINEMATIC MISSING — FAIL
- **Owner Master Spec §9**: ~30-second opening cinematic (Marcus receives phone call, unknown caller, Theo alive)
- **Current**: Not implemented. Title sequence transitions directly to placeholder menu.
- **Gap**: Entire cinematic missing

### D-07: RUNTIME EVIDENCE IS SOFTWARE-RENDERED — UNVERIFIED (device)
- **Owner directive §7**: Must verify on iPhone 16 / iPhone 13 mini
- **Current**: 8 runtime screenshots captured via Xvfb + OpenGL3/llvmpipe (software rasteriser)
- **Gap**: No physical iPhone testing. PBR materials (emission, metallic) do not render correctly in software rasteriser. Device acceptance is **BLOCKED** (no macOS/Xcode/physical device available in sandbox).

### D-08: RUNTIME VISUAL FIDELITY OF 3D LOGO/TITLE IN GODOT — FAIL
- **Owner directive §4A/B**: "Blender renders alone are not acceptance evidence. The actual Godot runtime MUST display the finished sequence correctly."
- **Current**: Runtime screenshots show the GLB geometry loads but materials render as flat/dark bands (software rasteriser cannot do PBR emission/metallic properly).
- **Gap**: Need either (a) Godot-side material/lighting setup that works in Compatibility renderer, or (b) device testing on Metal.

### D-09: NO SAVE/LOAD FOUNDATIONS — FAIL
- **Owner Master Spec §7**: Save system (versioned saves, atomic writes, backups, checkpoints)
- **Current**: `GameState.gd` autoload exists with in-memory state, but no save/load to disk.
- **Gap**: Save system not implemented

### D-10: NO FUNCTIONAL GAMEPLAY — FAIL
- **Owner directive §6**: First complete vertical slice (player movement, camera, NPC, interaction, mission objective, completion)
- **Current**: No gameplay scene, no player controller, no NPC, no interaction system
- **Gap**: Entire vertical slice missing (correctly — foundation must pass first)

---

## 5. What is valid and must be preserved

- ✅ Repository structure and git history (clean, in sync)
- ✅ Governing documents in `upload/` and `governance/`
- ✅ OFL font system (17 TTFs + licences)
- ✅ MPFB2 CC0 source provenance (`leverage/assets/source/mpfb_cc0/`)
- ✅ Blender build scripts (reproducible)
- ✅ Godot project skeleton (autoloads, scenes, tests)
- ✅ Automated test framework (25 + 16 assertions, both PASS)
- ✅ Studio identity Blender source + GLB (needs Godot-side fix, not rebuild)
- ✅ Title Blender source + GLB (needs tagline fix + Godot-side fix)
- ✅ Marcus CC0 base mesh + 53-bone rig + clothing (needs face rig + hair + animations)

---

## 6. Authorised next actions (per Owner Directive §11)

1. ✅ Repository-state reconciliation (this report)
2. ✅ Full governing-document recovery and review
3. → Build single authoritative requirements register
4. → Fix tagline + studio identity + title Godot integration
5. → Complete Marcus (face rig, hair, animations)
6. → Complete runtime + main menu (functional controls)
7. → Complete opening cinematic
8. → Integrate + test entire opening flow
9. → Quality + mobile verification (mark BLOCKED where legitimate)
10. → Submit foundation acceptance package

**No new districts, characters, or mission production until foundation passes.**
