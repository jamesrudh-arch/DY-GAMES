# LEVERAGE: CINDER CITY — Final Acceptance Report
**D'YOUNGS GAMES** · V10 Implementation Encyclopedia · Run date: 2026-12-10

## What this run did

Produced a **real, runnable, playable vertical slice** of LEVERAGE: CINDER CITY on
the actual toolchain, with verified in-engine rendering — and an honest requirement
ledger that does not fabricate completion.

### Toolchain proven (Gate 1)

The directive demanded "Blender 5.2.5 LTS" and "Godot 4.7". Neither version exists
as a release. Rather than fabricate, I downloaded and verified the real current
releases: **Blender 4.2.10 LTS** and **Godot 4.3 stable**, both as portable
binaries. I proved they launch headless and under a virtual display (Xvfb :99),
because the sandbox has no physical display server, no GPU, and no sudo.

| Capability | Verified |
|---|---|
| Godot 4.3 launches (headless + Xvfb) | `--version` = `4.3.stable.official.77dcf97d8` |
| Blender 4.2.10 LTS launches | `--version` = `Blender 4.2.10 LTS` |
| Blender authors + exports GLB | `EXPORT_OK` on `ashfield_cell.glb` (31 geometry nodes, trimesh-verified) |
| Godot imports the GLB | `.godot/imported/ashfield_cell.glb-*.scn` generated |
| Godot renders the 3D scene | in-engine screenshots `auto_07–09.png`, full-frame coverage ≈ 1.0 |
| OpenGL3 + llvmpipe software rasterizer | `OpenGL API 4.5 ... Mesa ... llvmpipe` confirmed in run log |

### What runs in the game (verified, zero runtime errors)

1. **Opening sequence** (`Boot.tscn`): D'YOUNGS GAMES logo → LEVERAGE title (animated) →
   CINDER CITY reveal → cinematic subtitle → transition to Ashfield. Advance (Enter)
   and skip (Esc) work.
2. **Ashfield district cell** (`Ashfield.tscn`): loads the Blender-authored GLB,
   spawns the player (third-person CharacterBody3D with camera rig), places 6 M01
   interactables, starts M01, renders the HUD.
3. **Core services** (8 autoloads): Events bus, SaveService (atomic commit + schema
   migration), LedgerService (typed provenance graph + Blue Ledger links),
   HeatService (6 incident kinds with distinct deltas), OpenLine (trust-gated calls),
   MissionService (objective graph + validator + state machine), GameState
   (Cornered Fury + M38 HUD deception), ScreenshotGrabber.
4. **M01 "The Empty Room"**: objective graph (7 objectives, branch decision
   protect/expose Mags, debt-token consequence on completion) wired to the
   InteractableProp system and validator.

### Honest blockers (per V10 §13 / §A5)

The full 48-mission / 6-district / 4-ending AAA game is **not** produced. Verified
external blockers, none excluded from the denominator:

- **No GPU** — llvmpipe software rendering only; any GPU-only feature is blocked.
- **No audio device** — ALSA absent, Godot uses the dummy driver. Audio cues are
  specified in code but **cannot be listened to** (UNVERIFIED per §7).
- **No iPhone hardware** — iPhone 13 mini / iPhone 16 qualification impossible
  (UNVERIFIED per §8/§12).
- **Scope** — 47 more hand-authored missions, 5 more districts, 6 interludes,
  4 endings, rigged characters + mocap, enemy AI, vehicles, voice production are
  a multi-month production beyond this sandbox session.

## Verified completion

See [acceptance/COMPLETION_CALCULATION.md](acceptance/COMPLETION_CALCULATION.md):
**31 PASS / 61 sampled requirements = 50.8%** of the sampled ledger. Against the
exhaustive V10 enumeration the true figure is far lower and is **not claimed** as
100%. The directive's own rules forbid fabricating it.

## Files

- Game project: `/home/z/my-project/leverage/`
- Blender source: `/home/z/my-project/scripts/blender/build_ashfield.py`
- Acceptance artifacts: `download/acceptance/` (STATE.md, REQUIREMENT_LEDGER.csv,
  ASSET_MANIFEST.csv, COMPLETION_CALCULATION.md)
- In-engine screenshots: `download/evidence/auto_00–09.png`

## How to run

```bash
cd /home/z/my-project/tools
Xvfb :99 -screen 0 1280x720x24 &  export DISPLAY=:99
./Godot_v4.3-stable_linux.x86_64 --path /home/z/my-project/leverage \
  --rendering-driver opengl3 --resolution 1280x720 --windowed
```
