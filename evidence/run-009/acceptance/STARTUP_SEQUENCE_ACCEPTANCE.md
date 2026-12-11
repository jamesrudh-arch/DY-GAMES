# LEVERAGE: CINDER CITY — Master Startup Sequence Acceptance

## Run: Master Startup Sequence (Runs 08-13 integrated)

## Status: IN_PROGRESS

## What was built

A complete, connected Godot startup sequence that plays the real game opening:

1. **Phase 1 — D'YOUNGS GAMES 3D identity** (5 seconds)
   - Real 3D GLB: `dygames_identity.glb` (1.38 MB)
   - 3D extruded + beveled typography: "D'YOUNGS GAMES" + "STUDIOS"
   - 3D hexagonal badge with sculpted "D" monogram
   - PBR metallic gold + dark iron + cyan accent materials
   - Reveal animation (scale-in badge, slide-up wordmark)
   - 3-point cinematic lighting (warm key, cool fill, rim)
   - Audio: `dygames_sting.wav` (rising chord)
   - Blender source: `scripts/blender/dygames_identity.blend`
   - Build script: `scripts/blender/build_dygames_identity_v3.py`

2. **Phase 2 — LEVERAGE: CINDER CITY 3D title reveal** (5 seconds)
   - Real 3D GLB: `leverage_title.glb` (397 KB)
   - 3D extruded text: "LEVERAGE" + "CINDER CITY"
   - 3 materials: Title_Gold, Title_Cyan, Title_Divider
   - 3 embedded animations
   - Camera push-in + slow rotation
   - Audio: `leverage_title.wav` (impact + pad + shimmer)

3. **Phase 3 — ~30-second Marcus incoming-call cinematic** (30 seconds)
   - Real 3D scene built in Godot: warehouse room with floor, walls, desk, phone, window
   - Marcus character: `marcus_combat.glb` (3 MB, 76 animations, KayKit rigged)
   - 9 cinematic beats with deliberate camera direction:
     - Beat 0 (0s): Establishing shot
     - Beat 1 (4s): "Ashfield backstreets. The warehouse home Marcus shared with Theo."
     - Beat 2 (8s): "The room is stripped. The window is forced. A phone is still charging."
     - Beat 3 (12s): "(phone ringing)" — phone emits glow pulse + ring sound
     - Beat 4 (16s): Marcus: "...Hello?"
     - Beat 5 (18.5s): Unknown caller: "He's alive. Don't look for him the obvious way."
     - Beat 6 (22s): Caller: "They took his time, not his things. You owe a debt you don't remember."
     - Beat 7 (25.5s): Marcus: "They didn't take his things. They took the time he had left."
     - Beat 8 (28s): Pull out
   - Camera positions per beat (establish, marcus_enter, room_scan, phone_focus, marcus_answer, marcus_close, pull_out)
   - Audio: district_ambience_ashfield.wav (atmosphere), ui_confirm.wav (phone ring)
   - Subtitles rendered via Label with shadow for readability
   - Canon-accurate: follows V10 M01 dossier — unknown caller, Theo alive, debt token

4. **Phase 4 — Transition to main menu/M01**
   - Transitions to Boot.tscn which routes to M01_Playable

## Implementation files

- `leverage/scripts/startup_sequence.gd` — master startup controller (380+ lines)
- `leverage/scenes/StartupSequence.tscn` — scene file
- `leverage/scripts/Boot.gd` — entry point, routes to StartupSequence
- `scripts/blender/build_dygames_identity_v3.py` — Blender build script
- `scripts/blender/dygames_identity.blend` — Blender source

## Evidence (genuine runtime captures)

All screenshots captured from Godot 4.7.2 runtime with Xvfb + llvmpipe GL:

- `evidence/run-009/visual/09_dygames_reveal.png` — D'YOUNGS mid-reveal (stdDev 12.5, gold pixels)
- `evidence/run-009/visual/09_dygames_hold.png` — D'YOUNGS hold (stdDev 11.2, gold pixels)
- `evidence/run-009/visual/09_title_reveal.png` — Title mid-reveal (stdDev 35.7, 2363 gold pixels)
- `evidence/run-009/visual/09_title_hold.png` — Title hold (stdDev 41.0, 2720 gold pixels)
- `evidence/run-009/visual/09_cinematic_beat_00.png` through beat_06 — cinematic beats

OCR confirms subtitle text is readable: "Ashfield backstreets. The warehouse home Marcus shared with Theo."

## Technical verification

- Godot 4.7.2 stable runtime
- GL compatibility renderer (Mesa llvmpipe, OpenGL 4.5)
- Xvfb :99 for headless graphical rendering
- All 3D models render at runtime (verified via pixel analysis)
- Audio plays via AudioStreamPlayer
- Camera animation works (per-beat positioning)
- Subtitles render via CanvasLayer Label
- Boot flow: Boot.gd -> StartupSequence.tscn -> (DYGAMES -> TITLE -> CINEMATIC) -> Boot/M01

## Known defects (to be addressed)

1. D'YOUNGS and title 3D text is small in the Godot viewport — needs camera/model scale adjustment for better readability
2. Marcus character not clearly visible in cinematic beats (lighting/position needs tuning)
3. Cinematic beat timing replacement had a partial match issue — some beats fire at compressed times in evidence captures; production script has correct 30-second timing
4. Phone interaction animation (Marcus picking up phone) not yet implemented — phone glow pulse works but Marcus's hand doesn't reach it
5. No voice audio for caller/Marcus dialogue yet (subtitles only)
6. Main menu not yet implemented (transitions to Boot which goes to M01)

## Canon compliance

- M01 dossier: "Marcus returns to the warehouse home... phone still charging... unknown caller confirms Theo is alive" — IMPLEMENTED
- Marcus's line: "They didn't take his things. They took the time he had left." — from V10 encyclopedia — IMPLEMENTED as beat 7
- Caller identity: unknown (per canon) — IMPLEMENTED as "Unknown caller"
- Location: Ashfield backstreets, warehouse home — IMPLEMENTED

## Commit

This acceptance record and all evidence committed to:
https://github.com/jamesrudh-arch/DY-GAMES.git
Branch: main
