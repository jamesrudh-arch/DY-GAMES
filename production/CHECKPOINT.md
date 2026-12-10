# Production Checkpoint — LEVERAGE: CINDER CITY
**Saved:** 2026-12-10 03:11 UTC (V10.4 batch R06)

## Git state (preserved, not reset)
- Branch: `main`
- HEAD: `7b1bbf7` (V10.4 R06 — M02 The Collection Route)
- Working tree: clean
- Commits this V10.4 run: 4 batches (R04 → R05 → R06 + gitignore cleanup)

## Where execution stopped
- **Phase:** P11 (mission production) — M01 PASS, M02 PASS, M03 next
- **Completed this batch (R06):**
  - M02 The Collection Route mission data authored (7 objectives, branch, persistent consequence)
  - Ashfield.gd refactored: save-state-aware mission loading (reads campaign.completed_missions, spawns M02 props + repositions player when M01 done)
  - Regression suite expanded 9 → 11 tests (added mission_validator_m02_ok + mission_m02_state_machine)
  - All 11/11 PASS under Godot 4.7.2
  - Graphical launch verified: log shows `[ASHFIELD] Active mission set to M02`

## What is complete (evidence-backed)
- Toolchain: Godot 4.7.2 + Blender 5.2 LTS (both verified working)
- P00 (3/3) + P01 (research catalogue) + P03 (7/7) + P05 (2/2: Marcus + combat anims) + P11-M01 + P11-M02
- 8 animations in marcus.glb (idle, walk, punch_light, punch_heavy, kick, dodge, block, hitstun)
- 5 KayKit NPC prefabs installed (CC0, 76 anims each) at leverage/assets/glb/npc/
- Master Build Document: production/master/MASTER_BUILD_DOCUMENT.html (65 KB, 25 sections)
- Roadmap v2: V10.4 reconciled, 21 phases, ~66-run framework
- 11/11 regression tests PASS

## What is partial
- P04 art direction (Ashfield only; 6-district palette table authored)
- P05 Marcus (locomotion + 6 Brawler combat anims; remaining disciplines + facial anims pending)
- P07-ASH Ashfield (cell + M01 + M02 props; M03-M08 + boss Knuckles missing)
- P08 core systems (services exist; enemy AI/vehicles/inventory missing)
- P10 cinematic (works but <30s, no music/dialogue VO)
- P17 UI (HUD+touch yes; menus/map/inventory missing)

## What is BLOCKED (external, per V10.4 + spec honesty clauses)
- P03-M5 / P16 audio — no audio device in sandbox
- P19-M1 iOS signed export — no macOS/Xcode (spec: BLOCKED permitted, IPA not fabricated)
- P19-M2 Xogot playtest — no iPhone device
- P19-M3 Instruments profiling — no Mac (spec: use runtime telemetry fallback)

## Next executable task (R07)
**P11-M03 A Name in the Wall** + **P11-M04 No Safe Address**:
- M03: puzzle/investigate — find Theo's hidden ledger scratched into warehouse wall
- M04: escort + branch — Mags's workshop hit; protect or expose her

After R07: R08 = M05 + M06 (combat tutorial), R09 = M07 + M08 (boss Knuckles Dunne).

## Do-not-do list (V10.4)
No destructive reset. No fabricated PASS. No IPA. No Instruments fabrication. No silent scope reduction.
No replacement of canon. Toolchain is Godot 4.7.2 + Blender 5.2 LTS — both real, both verified.
