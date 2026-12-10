# R30 Core Systems Batch — Progress Checkpoint

**Agent:** Arena
**Date:** 2026-12-10
**Directive:** Locked Master §9.1 (core playable architecture + vertical proof) + §5.4/§5.5/§5.1 (systems)
**Starting HEAD:** `d28d9c0` (R22-R29 checkpoint)
**Current HEAD:** `8d96122` (R30e NPC AI)

## Summary

After R22-R29 proved the asset pipeline (Blender→GLB→Godot with CC0 PBR), this batch built the **first real game systems** — not more asset pilots. Per §13.4, the pilots were "Z.ai-reported states, not independently verified acceptances." This batch delivers verified, tested systems with integration tests.

## Systems built + verified this batch

| # | System | §ref | Test | Result |
|---|---|---|---|---|
| R30 | Core playable architecture (player + mission + save + interaction + M01) | §9.1 | 14 checks | **14/14 PASS** |
| R30b | Vehicle driving controller | §5.4 | telemetry + thresholds | **PASS** (15.9 km/h, 7.25m) |
| R30c | Watercraft buoyancy controller | §5.5 | telemetry + thresholds | **PASS** (43.2 km/h, floats) |
| R30d | Navigation (grid A* + NPC pathfinding) | §9.1 | 7 checks | **7/7 PASS** |
| R30e | NPC AI (perception + state machine + reactions) | §5.1 | 5 checks | **5/5 PASS** |

**Total: 31/31 test checks PASS across 5 systems.**

## Per-system evidence

### R30 — Core playable architecture + M01 vertical proof
- **PlayerController.gd**: CharacterBody3D, capsule collision, camera-relative WASD, sprint, SpringArm3D camera, InteractionRay (2.5m)
- **MissionService.gd** (autoload): data-driven from M##.json canon, 7 M01 objectives tracked
- **GameState.gd** (autoload): JSON save/load, versioned, autosave, round-trip verified
- **Interactable.gd**: Area3D base, 5 M01 interactables (drawers/clothing/phone/window/footprints)
- **M01_Playable.tscn**: full wiring, 14/14 test PASS, render shows Marcus in warehouse with wood floor + brick walls + lamp

### R30b — Vehicle driving (§5.4)
- **VehicleController.gd**: CharacterBody3D (VehicleBody3D proved unstable in sandbox — suspension launches), acceleration 8 m/s², braking 14 m/s², speed-dependent steering, entry/exit, chase camera
- Test: accelerated to 15.9 km/h, moved 7.25m, steered left, braked — PASS

### R30c — Watercraft buoyancy (§5.5)
- **WatercraftController.gd**: buoyancy (floats at y=0, bobs 0.08m), throttle max 12 m/s, steering (speed-scaled), water drag, boarding/disembarking
- Test: floated (y in [-0.08, +0.07]), accelerated to 43.2 km/h, moved 30m, steered, braked — PASS

### R30d — Navigation (§9.1)
- **GridNavigator.gd**: grid A* pathfinding (Godot's NavigationServer3D navmesh baker fails in headless — requires visual server; grid nav is reliable everywhere). 40×40 @ 0.5m, 8-directional, octile heuristic, obstacle marking, corner prevention
- **GridNPC.gd**: follows grid paths
- Test: path found around obstacle (33 waypoints), obstacle avoided, unreachable handled, NPC reached 3/3 waypoints — 7/7 PASS

### R30e — NPC AI (§5.1)
- **NPCAI.gd** (extends GridNPC): perception (120° FOV sight cone 12m + 8m proximity hearing, NO omniscience), state machine (IDLE/PATROL/INVESTIGATE/FLEE/ALERT/COMBAT), reactions (fear→flee, suspicion→investigate, witness reporting via alerted_faction signal), courage-based combat/flee, awareness+threat dynamics
- Test: patrol started, no omniscience (20m unseen), perceived player at 5m, 4 state transitions (idle→patrol→investigate→flee→alert), fled — 5/5 PASS

## Defects discovered + corrected
1. VehicleBody3D + VehicleWheel3D suspension launches vehicle to 65000 m/s on spawn (even with no engine) — pivoted to stable CharacterBody3D vehicle physics
2. Godot NavigationServer3D navmesh baker fails in headless/Xvfb (0 polygons, region never links to map) — built reliable grid A* navigator
3. Autoload cross-references fail in SceneTree-script test mode — `_get_service()` lookup pattern
4. GLB scene import incomplete in headless (textures only, no .scn) — fixed by touching GLBs + `--import --reimport`
5. Various Godot 4.7 API changes (basis.xform removed, JSON.parse_string returns Variant, typed array call issues, StringName vs String) — all fixed

## Honest remaining work

### PASS (this batch)
- Player controller, mission state, save/load, interaction framework, M01 vertical proof
- Vehicle driving, watercraft buoyancy, navigation, NPC AI

### BLOCKED_EXTERNAL
- iPhone device qualification (no macOS/Xcode) — per §12
- Audio output verification (no audio device in sandbox) — per R29

### DEFERRED (next milestones)
- §9.1 District production: Ashfield full district (7-run discipline) — streets, buildings, interiors, NPCs, traffic, mission integration
- §5.1 NPC population tiers beyond nearby_pedestrian (distant/crowd/named/mission actors)
- §5.2 Faction intelligence system (territory, alert propagation, memory)
- §5.3 Police/security response (dispatch, search, escalation)
- Combat/stealth systems (§4.1, §4.2)
- All 48 mission scenes + 6 interludes + 4 endings

## Git state
- Branch: `main`
- This batch: 5 commits (R30, R30b, R30c, R30d, R30e)
- Total Arena session: 13 commits
- All history preserved (Z.ai R21 + Arena)
- Protected docs intact (V10, R1.6, Locked Master, 48 mission canon, KayKit CC0)

## Next eligible milestone
§9.1 District production — Ashfield (M01-M08). Apply the proven player/vehicle/NPC/navigation systems to a full district block with streets, buildings, interiors, traffic, and mission integration. Per §9, use 7-run discipline, ≤10 assets per loop.
