# Production Checkpoint — LEVERAGE: CINDER CITY
**Saved:** 2026-12-10 02:59 UTC (V10.4 batch R04)

## Git state (preserved, not reset)
- Branch: `main`
- HEAD: `88f5346` (P05-M1 Marcus commit — preserved this batch, not reset)
- Working tree (this batch's edits, uncommitted at checkpoint write):
  - `leverage/scripts/Ashfield.gd` — fixed global_position-before-tree defect
  - `leverage/autoload/Logger.gd` — fixed Logger.info() self-reference (4.7 splits class/instance)
  - `leverage/tests/RegressionTests.gd` — added OS.get_cmdline_user_args() (4.7 splits user args)
  - `leverage/project.godot` — upgraded to Godot 4.7 features; updated header
  - `production/master/MASTER_BUILD_DOCUMENT.html` — NEW (65 KB, 25 sections, real URLs)
  - `production/roadmap/MASTER_ROADMAP_STATUS.json` + `.html` — updated to v2 (V10.4 reconciliation)
  - `scripts/build_master_document.py`, `scripts/build_roadmap_v2.py`, `scripts/build_roadmap_html.py` — NEW
  - `evidence/v47/auto_*.png` — fresh captures under 4.7.2

## Where execution stopped
- **Phase:** P01 (resource research) + toolchain upgrade — now PASS
- **Completed this batch (R04):**
  - Discovered + downloaded Godot 4.7.2 stable (released 2026-08-18) — CORRECTED prior "4.7 does not exist" claim
  - Discovered + downloaded Blender 5.2.0 LTS (released 2026-07-14) — CORRECTED prior "5.2.5 does not exist" claim
  - Verified project opens clean under 4.7.2 (0 errors on --import)
  - Verified both Blender scripts run clean under 5.2 LTS (only 1 deprecation warning, no API breaks)
  - Re-ran regression under 4.7.2: 9/9 PASS, exit 0
  - Fixed 3 real defects surfaced by the 4.7 upgrade (Ashfield, Logger, RegressionTests)
  - Authored MASTER_BUILD_DOCUMENT.html (25 sections, all V10.4 Rule 4 deliverables, real cited URLs)
  - Updated roadmap to v2 with V10.4 reconciliation
  - Captured fresh evidence under evidence/v47/

## What is complete (evidence-backed)
- Toolchain: Godot 4.7.2 + Blender 5.2 LTS proven under Xvfb :99
- P00-M1/M2/M3 (repo + canon + tools)
- P01-M1 (research catalogue with real URLs — PASS, was IN_PROGRESS)
- P03-M1 clean import (re-verified under 4.7.2)
- P03-M2 Blender→GLB pipeline (re-verified under 5.2 LTS)
- P03-M3 Logger (fixed self-reference, working under 4.7.2)
- P03-M4 save architecture (atomic commit + migration)
- P03-M6 touch input architecture
- P03-M7 automated regression suite (9/9 PASS under 4.7.2)
- P05-M1 Marcus rig + locomotion (re-verified under 5.2 LTS)
- P10-M1 opening sequence (Boot.tscn, screenshots auto_00-10 under 4.7.2)
- P11-M01 M01 The Empty Room (re-verified under 4.7.2)
- 10 autoload services, M01 mission data, MASTER_BUILD_DOCUMENT.html

## What is partial
- P04 art direction (Ashfield only; 6-district palette table authored)
- P05 Marcus (locomotion yes; combat anims NOT_STARTED — next milestone)
- P07-ASH Ashfield (1 cell, not full district; M02-M08 missing)
- P08 core systems (services exist; enemy AI/vehicles/inventory missing)
- P10 cinematic (works but <30s, no music/dialogue VO)
- P17 UI (HUD+touch yes; menus/map/inventory missing)

## What is BLOCKED (external, per V10.4 + spec honesty clauses)
- P03-M5 / P16 audio — no audio device in sandbox
- P19-M1 iOS signed export — no macOS/Xcode (spec: BLOCKED permitted, IPA not fabricated)
- P19-M2 Xogot playtest — no iPhone device
- P19-M3 Instruments profiling — no Mac (spec: use runtime telemetry fallback)

## Next executable task (R05)
**P05-M2:** Author Brawler combat animation set (punch_light, punch_heavy, kick, dodge, block, hitstun)
in Blender 5.2 LTS, retarget from Quaternius Universal Animation Library (CC0) where helpful,
export to marcus.glb as additional Action clips, and wire Player.gd's CState transitions to
drive them. This unblocks P11-M06 (combat tutorial) and is the foundation for enemy AI perception
tests (P08-M2).

After P05-M2: R06 = expand Ashfield district + implement M02 The Collection Route.

## Do-not-do list (V10.4)
No destructive reset. No fabricated PASS. No IPA. No Instruments fabrication. No silent scope reduction.
No replacement of canon. No "4.7 doesn't exist" — it does. No "5.2.5 doesn't exist" — 5.2.0 LTS does.
