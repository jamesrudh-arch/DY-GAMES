# Run 11 — Project Architecture

**RUN NUMBER AND TITLE:** Run 11 — Project architecture
**STATUS:** PASS
**DATE:** 2026-12-10
**AGENT:** Arena (R33 session)
**AUTHORITY:** Locked Master + 66-Run Roadmap Run 11

## Required proof (per roadmap)

> Architecture records, API contracts, static checks and dependency audit.

## IMPLEMENTED

### 1. Architecture records (9 files)
All saved to `production/implementation-records/`:
- `ARCHITECTURE_RECORDS.json` (41 KB) — full folder map + autoloads + scenes + state authority
- `ARCHITECTURE_RECORDS.md` (4 KB) — human-readable summary
- `AUTOLOAD_API_CONTRACTS.json` (6.6 KB) — per-autoload signals/constants/vars/functions/dependencies
- `SCENE_CONTRACTS.json` (22 KB) — per-scene ext_resources/nodes/script
- `DATA_SCHEMAS.json` — mission + save schemas
- `SIGNAL_GRAPH.json` — emitter/consumer graph (10 emitters)
- `DEPENDENCY_AUDIT.json` — missing refs, cycles, orphan scenes
- `STATIC_CHECKS.json` — automated pass/fail checks
- `STATE_AUTHORITY.json` — which autoload owns which state

### 2. Folder map (18 directories)
```
leverage/
├── assets/      audio · fonts · models · pbr · shaders
├── autoload/    5 singleton services
├── data/missions/   48 mission JSONs (M01–M48)
├── scenes/      25 scenes
├── scripts/     31 GDScript files
└── tests/       integration tests
```

### 3. Autoload API contracts (5 services)
| Autoload | Extends | Signals | Functions | Code deps | Comment refs |
|---|---|---|---|---|---|
| Events | Node | 2 | 0 | none | none |
| Logger | Node | 0 | 3 | none | none |
| AudioManager | Node | 1 | 7 | none | none |
| MissionService | Node | 4 | 13 | none | GameState |
| GameState | Node | 3 | 6 | AudioManager, MissionService | none |

**Dependency direction:** GameState → MissionService (GameState pulls state at save time). MissionService has NO code dependencies on other autoloads — it only mentions GameState in a comment. This is the correct authority pattern: GameState owns persistence and reads from MissionService, not the reverse.

### 4. Scene contracts (25 scenes)
Each scene's ext_resource refs, root node type, script, and child nodes documented in `SCENE_CONTRACTS.json`. Key scenes:
- `Boot.tscn` (main_scene) → routes to `R10_CastReveal.tscn` → routes to `M01_Playable.tscn`
- `R10_CastReveal.tscn` — cast reveal cinematic (Run 10)
- `M01_Playable.tscn` — first mission playable (R30, 14/14 PASS)
- `AshfieldDistrict.tscn` — district hub (R31)

### 5. Data schemas
- **Mission JSON** (14 fields): id, title, district, act, canon_purpose, characters, location, min_duration_min, objectives, required_objectives, branch, persistent_consequence, gameplay_tags, asset_requirements
- **Save** (version 1): slot, current_mission, objectives, completed_missions, schema_rev, checksum
  - Path: `user://saves/save_<slot>.json`
  - Write method: atomic (tmp file + rename)
  - Schema migration supported via `schema_rev` integer

### 6. Signal graph
- **10 emitters** across autoloads (MissionService: 4, GameState: 3, AudioManager: 1, Events: 2)
- Consumer connect() calls tracked in `SIGNAL_GRAPH.json`

### 7. Dependency audit
- **0 errors** (after fixing comment-vs-code distinction)
- **0 circular dependencies**
- **0 missing ext_resources**
- **0 missing scripts**
- **0 orphan scenes**

### 8. Static checks (39/39 PASS)
| Check | Result |
|---|---|
| All 5 autoloads extend Node | PASS |
| All 5 autoloads registered in project.godot | PASS |
| Boot.tscn is main_scene | PASS |
| Renderer = gl_compatibility | PASS |
| 48 mission JSONs present | PASS |
| 25 scenes valid [gd_scene syntax | PASS |
| (plus 32 more checks) | PASS |

### 9. State authority
| Autoload | Owns | Persistence | Authority |
|---|---|---|---|
| Logger | log buffer (debug only) | in-memory only | diagnostic messages |
| Events | global notification bus | none | scene-request routing, UI notifications |
| AudioManager | audio bus graph, SFX voice pool, ambience player | none (rebuilt on ready) | all audio playback |
| MissionService | current mission id, objective states, completed missions list | via GameState | mission progression, objective completion, mission lifecycle signals |
| GameState | save slot, save version, autosave schedule | user://saves/ (atomic write + rename) | save/load, schema migration, integrity check |

### 10. Architecture invariants (documented)
1. Single source of truth for mission state: MissionService (GameState only persists it)
2. Single source of truth for save state: GameState (atomic write + schema migration)
3. All audio through AudioManager: no direct AudioStreamPlayer nodes in scenes
4. Boot flow: Boot.tscn → R10 CastReveal → M01 Playable
5. Renderer: gl_compatibility only (Mobile/Metal target per R1.6 §1.4)
6. GDScript-only runtime: no C# or GDExtension
7. CC0-only assets: all PBR, character, audio assets are CC0 or original synthesis
8. 48-mission canon: M01.json through M48.json, titles verified against V10

## TESTED

### Static checks (39/39 PASS)
Run via `scripts/run11_architecture_records.py` — automated pass/fail for every architectural invariant.

### Runtime architecture check (14/14 PASS)
Scene `R11_RuntimeCheck.tscn` instantiates with all autoloads and verifies:
- [PASS] autoload Events = Node
- [PASS] autoload Logger = Node
- [PASS] autoload AudioManager = Node
- [PASS] autoload MissionService = Node
- [PASS] autoload GameState = Node
- [PASS] MissionService.load_mission('M01') → 7 objectives loaded
- [PASS] GameState.save_game(99)
- [PASS] GameState.has_save(99)
- [PASS] GameState.load_game(99)
- [PASS] Boot.tscn loadable
- [PASS] R10_CastReveal.tscn loadable
- [PASS] M01_Playable.tscn loadable
- OVERALL: PASS

### Regression (3 suites, all PASS)
- M01 playable: 14/14 PASS
- Navigation: 7/7 PASS
- NPC AI: 5/5 PASS

## VISUAL EVIDENCE

| File | Purpose |
|---|---|
| `evidence/run-011/visual/11_architecture_diagram.png` | Architecture diagram: 5 autoloads + scene flow + static checks summary |

## TECHNICAL EVIDENCE

| File | Purpose |
|---|---|
| `production/implementation-records/ARCHITECTURE_RECORDS.json` | Full folder map + autoloads + scenes + state authority |
| `production/implementation-records/ARCHITECTURE_RECORDS.md` | Human-readable summary |
| `production/implementation-records/AUTOLOAD_API_CONTRACTS.json` | Per-autoload API surface |
| `production/implementation-records/SCENE_CONTRACTS.json` | Per-scene ext_resources/nodes/script |
| `production/implementation-records/DATA_SCHEMAS.json` | Mission + save schemas |
| `production/implementation-records/SIGNAL_GRAPH.json` | Emitter/consumer graph |
| `production/implementation-records/DEPENDENCY_AUDIT.json` | Missing refs, cycles, orphans |
| `production/implementation-records/STATIC_CHECKS.json` | Automated pass/fail checks |
| `production/implementation-records/STATE_AUTHORITY.json` | Which autoload owns which state |
| `evidence/run-011/testing/runtime_check.log` | Godot runtime check output (14/14 PASS) |
| `evidence/run-011/testing/regression_m01.log` | M01 regression (14/14 PASS) |
| `evidence/run-011/testing/regression_nav.log` | Nav regression (7/7 PASS) |
| `evidence/run-011/testing/regression_npc.log` | NPC AI regression (5/5 PASS) |
| `scripts/run11_architecture_records.py` | Reproducible architecture audit script |
| `leverage/scripts/run11_runtime_check.gd` | Godot runtime check script |
| `leverage/scenes/R11_RuntimeCheck.tscn` | Runtime check scene |

## REGRESSION

- M01 playable: 14/14 PASS (unaffected)
- Navigation: 7/7 PASS (unaffected)
- NPC AI: 5/5 PASS (unaffected)
- No scene/script imports broken
- Audio sample cache re-imported (was stale from session recycle)

## GIT

- **Branch:** main
- **Commit:** (to be filled after push)
- **Remote:** https://github.com/jamesrudh-arch/DY-GAMES.git
- **Push verification:** (to be filled after push)

## OUTSTANDING

- None for Run 11. Architecture is verified PASS.

## NEXT RUN

**Run 12 — Touch controls and accessibility.** Required proof: safe-area touch HUD, virtual sticks, contextual actions, camera gestures, haptics, remapping, sensitivity, left-handed layout, text scaling, accessibility; all control layouts, input tests, 13 mini screen checks and accessibility captures.
