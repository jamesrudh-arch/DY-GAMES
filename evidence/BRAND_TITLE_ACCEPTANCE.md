# Acceptance Evidence — Studio Identity & Title (V1.1 Sections 19-22, 34)

## Date: 2026-12-13
## Commit: (to be filled after commit)
## Bible SHA-256: b383a978ffd95c9470510eeaa4547b9baa88755033c9367d20d3f4c9ae5efad6

## 1. Governing authority
- Read complete LEVERAGE_CINDER_CITY_COMPLETE_GAME_PRODUCTION_BIBLE_V1_1.html (V1.1 addendum sections 1-34 + embedded V10/R1.6 sources)
- Pristine copy preserved at governance/LEVERAGE_CINDER_CITY_COMPLETE_GAME_PRODUCTION_BIBLE_V1_1.html (read-only, SHA-256 recorded)
- Tools verified: Blender 5.2.5 LTS (exact Bible spec), Godot 4.7.2 stable (exact Bible spec)

## 2. OFL Font system (V1.1 Section 22) — PASS
Downloaded from Google Fonts gstatic CDN with OFL 1.1 licence notices:
- Barlow Condensed: 6 weights (ExtraLight 200, Regular 400, SemiBold 600, Bold 700, ExtraBold 800, Black 900)
- IBM Plex Sans: 5 weights (Light 300, Regular 400, Medium 500, SemiBold 600, Bold 700)
- IBM Plex Mono: 4 weights (Regular 400, Medium 500, SemiBold 600, Bold 700)
- Atkinson Hyperlegible: 2 weights (Regular 400, Bold 700)
- All 17 TTF files validated (PIL ImageFont load test)
- OFL licence.txt in each font subdirectory
- Source: scripts/download_fonts.py (reproducible)

## 3. D'YOUNGS GAMES studio identity (V1.1 Section 19) — PASS

### 3.1 3D geometry (Blender source)
- File: scripts/blender/dygames_identity.blend (editable)
- Build script: scripts/blender/build_dygames_identity.py (reproducible)
- 7 separate mesh components for independent animation:
  1. DYG_OuterRing (steel torus, structural seal frame)
  2. DYG_InnerCounter (dark recess torus)
  3. DYG_AccentRing (gold torus)
  4. DYG_EMBER_CORE (ember cylinder)
  5. DYG_D_Monogram (forged D letter, dark cutout on ember)
  6. DYG_Wordmark ("D'YOUNGS" Barlow Condensed Black, extruded+beveled)
  7. DYG_GAMES ("GAMES" Barlow Condensed SemiBold, tracked)

### 3.2 Materials (PBR, real variation)
- Steel_Machined: bright machined steel (0.62, 0.64, 0.68), metallic 1.0, roughness 0.28
- Dark_Recess: dark recessed metal (0.04, 0.045, 0.05), metallic 0.8, roughness 0.65
- Ember_Core: warm ember/copper (0.85, 0.32, 0.08) with emission strength 4.0
- Gold_Accent: bright brass-gold (0.92, 0.74, 0.32), metallic 1.0, roughness 0.28
- Wordmark_Gold: bright gold (1.0, 0.82, 0.38) with subtle emission 0.6

### 3.3 Animation (authored 3-5s studio-ident)
- 150 frames @ 30fps = 5.0s
- 7 animation clips (one per component): outer ring scale-in+rotation, counter/accent settle, ember core ignite+emission ramp, D monogram forge-in, wordmark resolve, GAMES appear, camera push-in
- Bezier easing (EASE_OUT)

### 3.4 2D masters (V1.1 Section 19.4)
- leverage/assets/brand/dygames_primary.svg (full colour, dark background)
- leverage/assets/brand/dygames_monochrome.svg (single tone)
- leverage/assets/brand/dygames_reversed.svg (light background)
- leverage/assets/brand/DYGAMES_BRAND_GUIDE.md (construction, clear space, min size, colours, typography, lockup variants, motion identity, misuse)

### 3.5 GLB export
- leverage/assets/models/dygames_identity.glb (1,992,236 bytes)
- 7 meshes, 5 materials, 7 animations, 7 nodes
- Validated: loads as PackedScene in Godot 4.7.2, instantiates, AnimationPlayer present with 7 clips

### 3.6 Visual verification (Blender Cycles render)
- download/dygames_identity/dygames_hero.png (1280x720, 96 samples)
- VLM confirms: "circular emblem with bold black 'D' in center, concentric rings, 'D'YOUNGS' readable in gold, 'GAMES' below"
- Emblem recognisable WITHOUT glow/texture/animation (per Section 19.1)

## 4. LEVERAGE: CINDER CITY title (V1.1 Section 20) — PASS

### 4.1 3D geometry (Blender source)
- File: scripts/blender/leverage_title.blend (editable)
- Build script: scripts/blender/build_leverage_title.py (reproducible)
- 4 separate mesh components:
  1. LEV_Wordmark ("LEVERAGE" Barlow Condensed Black, size 0.65, tight tracking 0.92, extrude 0.08)
  2. LEV_Divider (thin gold bar, 1.6 wide)
  3. LEV_CinderCity ("CINDER CITY" Barlow Condensed SemiBold, size 0.22, wide tracking 2.5)
  4. LEV_Tagline ("EVERYONE HAS LEVERAGE ON YOU." IBM Plex Sans Medium, size 0.085)

### 4.2 Materials (dark forged steel + ember accent)
- Title_Steel: bright machined steel (0.78, 0.80, 0.84) with subtle emission 0.4
- Ember_Accent: warm copper-ember (0.90, 0.42, 0.14) with emission 0.8
- Divider_Gold: warm brass-gold (0.85, 0.68, 0.30)
- Tagline_Steel: lighter steel (0.82, 0.84, 0.88) with emission 0.3

### 4.3 Animation (authored title reveal)
- 150 frames @ 30fps = 5.0s
- 4 animation clips: LEVERAGE emerges in depth (scale+z-push), divider slides in, CINDER CITY locks below, tagline fades in, camera drift

### 4.4 2D masters
- leverage/assets/brand/leverage_title_primary.svg
- leverage/assets/brand/leverage_title_monochrome.svg
- leverage/assets/brand/leverage_title_reversed.svg
- leverage/assets/brand/LEVERAGE_TITLE_BRAND_GUIDE.md

### 4.5 GLB export
- leverage/assets/models/leverage_title.glb (2,550,868 bytes)
- 4 meshes, 4 materials, 4 animations
- Validated: loads as PackedScene in Godot 4.7.2, instantiates, AnimationPlayer with 4 clips

### 4.6 Visual verification
- download/leverage_title/leverage_title.png (1280x640, 96 samples)
- VLM confirms: "LEVERAGE clearly readable, large bold gray letters; CINDER CITY readable in orange/copper; tagline visible"
- Exact title preserved: LEVERAGE: CINDER CITY
- Tagline preserved: EVERYONE HAS LEVERAGE ON YOU.

## 5. Godot runtime integration (V1.1 Section 21.2) — PASS (logic), UNVERIFIED (visual fidelity on target hardware)

### 5.1 Project architecture
- leverage/project.godot: Godot 4.7.2, Mobile renderer, GDScript, portrait 402x874
- 5 autoloads: Log, Bus, State, Trans, Capture
- Input actions: advance, skip (for sequence skipping)

### 5.2 Runtime sequence (Boot → StudioIdent → TitleSequence → MainMenu)
- leverage/scenes/Boot.tscn + scripts/Boot.gd
- leverage/scenes/StudioIdent.tscn + scripts/StudioIdent.gd (loads dygames_identity.glb, plays AnimationPlayer, 5s duration, skippable)
- leverage/scenes/TitleSequence.tscn + scripts/TitleSequence.gd (loads leverage_title.glb, plays AnimationPlayer, 5s duration, skippable)
- leverage/scenes/MainMenu.tscn + scripts/MainMenu.gd (placeholder)

### 5.3 Automated test (V1.1 Section 34.4)
- leverage/tests/test_boot_sequence.gd + TestBootSequence.tscn
- 25/25 assertions PASS:
  - GLBs load as PackedScene
  - GLBs instantiate as Node3D
  - Correct mesh counts (dygames: 7, leverage: 4)
  - AnimationPlayer present with correct clip counts (dygames: 7, leverage: 4)
  - Scene files load
  - Autoloads present (Log, Bus, State, Trans)
  - Fonts load (Barlow Condensed, IBM Plex Sans)
  - SVG masters exist
  - Brand guides exist
  - Font licences exist
- Non-zero exit on failure (exit 1 if any assertion fails)

### 5.4 Runtime evidence captures
- download/runtime_evidence/runtime_00_boot.png through runtime_07_main_menu.png
- Captured via Xvfb + OpenGL3 Compatibility renderer (llvmpipe software rasteriser)
- Sequence verified: Boot → StudioIdent (7 anims) → TitleSequence (4 anims) → MainMenu
- MainMenu VLM-confirmed: "LEVERAGE: CINDER CITY Main Menu (placeholder) Boot -> Studio Ident -> Title -> Menu flow verified"
- NOTE: Runtime visual fidelity on software renderer is limited (PBR emission/metallic materials need Metal/Vulkan). GLB geometry and animation load and play correctly. Full visual fidelity requires iPhone 16/iPhone 13 mini Metal target hardware.

## 6. Acceptance gate status

| Gate (V1.1 Section 34.2) | Status | Evidence |
|--------------------------|--------|----------|
| BRAND-01: 2D master (vector source + SVG/PNG + variants) | PASS | 3 SVGs per identity (primary/monochrome/reversed) |
| BRAND-02: 3D master (.blend with collections/materials/camera/lighting/animation) | PASS | dygames_identity.blend, leverage_title.blend |
| BRAND-03: Runtime asset (optimised GLB with geometry/materials/animation) | PASS | dygames_identity.glb (1.99MB), leverage_title.glb (2.55MB) |
| BRAND-04: Brand guide | PASS | DYGAMES_BRAND_GUIDE.md, LEVERAGE_TITLE_BRAND_GUIDE.md |
| BRAND-05: Runtime sequence (Godot scene + GDScript timing/skip/fade) | PASS | Boot/StudioIdent/TitleSequence/MainMenu scenes + scripts |
| BRAND-06: Proof (Blender source, GLB validation, Godot import, captures, hashes, licence) | PASS | All evidence captured |
| VIS-01: Studio emblem recognisable without effects | PASS | VLM confirms D emblem on dark BG |
| VIS-02: Title readable at small size | PASS | VLM confirms LEVERAGE + CINDER CITY readable |
| TYPE-01: Barlow Condensed (OFL) for title/display | PASS | 6 weights downloaded with licence |
| TYPE-02: IBM Plex Sans (OFL) for UI/body | PASS | 5 weights downloaded with licence |
| TYPE-03: IBM Plex Mono (OFL) for data | PASS | 4 weights downloaded with licence |
| TYPE-04: Atkinson Hyperlegible (OFL) for accessibility | PASS | 2 weights downloaded with licence |
| MOB-01: iPhone 16 visual fidelity | UNVERIFIED | Requires physical iPhone 16 + Metal target |
| MOB-02: iPhone 13 mini visual fidelity | UNVERIFIED | Requires physical iPhone 13 mini + Metal target |

## 7. Reproducibility
All assets reproducible from committed sources:
- scripts/download_fonts.py → leverage/assets/fonts/
- scripts/blender/build_dygames_identity.py → leverage/assets/models/dygames_identity.glb + leverage/assets/brand/dygames_*.svg + DYGAMES_BRAND_GUIDE.md
- scripts/blender/build_leverage_title.py → leverage/assets/models/leverage_title.glb + leverage/assets/brand/leverage_title_*.svg + LEVERAGE_TITLE_BRAND_GUIDE.md
- leverage/tests/test_boot_sequence.gd → 25/25 PASS automated verification
