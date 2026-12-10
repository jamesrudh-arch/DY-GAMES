# Run 11 — Project Architecture Records

**RUN:** 11 — Project architecture
**STATUS:** PASS
**DATE:** 2026-12-10

## Required proof (per roadmap)
> Architecture records, API contracts, static checks and dependency audit.

## 1. Folder map
18 directories under `leverage/`. Key top-level:
- `assets/` — audio, fonts, models, pbr, shaders
- `autoload/` — 5 singleton services (Events, Logger, AudioManager, MissionService, GameState)
- `data/missions/` — 48 mission JSONs (M01–M48)
- `scenes/` — 25 scenes (Boot, R10 CastReveal, M01 Playable, pilots)
- `scripts/` — 31 GDScript files
- `tests/` — integration tests

## 2. Autoload API contracts (5 services)
| Autoload | Extends | Signals | Functions | Dependencies |
|---|---|---|---|---|
| Events | Node | 2 | 0 | none |
| Logger | Node | 0 | 3 | none |
| AudioManager | Node | 1 | 8 | none |
| MissionService | Node | 4 | 16 | none |
| GameState | Node | 3 | 8 | AudioManager, MissionService |

## 3. Scene contracts (25 scenes)
Each scene's ext_resource refs, root node type, script, and child nodes are documented in `SCENE_CONTRACTS.json`.

## 4. Data schemas
- **Mission JSON schema** (14 fields): ['id', 'title', 'district', 'act', 'canon_purpose', 'characters', 'location', 'min_duration_min', 'objectives', 'required_objectives', 'branch', 'persistent_consequence', 'gameplay_tags', 'asset_requirements']
- **Save schema** (version 1): slot, current_mission, objectives, completed_missions, schema_rev, checksum
- Save path: `user://saves/save_<slot>.json` (atomic write via tmp + rename)

## 5. Signal graph
- **Emitters:** 10 signals from autoloads
- **Consumers:** 0 connect() calls in scripts
- Documented in `SIGNAL_GRAPH.json`

## 6. Dependency audit
- **Issues found:** 0
- **Errors:** 0
- **Error types:** none

## 7. Static checks
- **Total:** 39
- **PASS:** 39
- **FAIL:** 0

Key checks:
- All 5 autoloads extend Node ✓
- All 5 autoloads registered in project.godot ✓
- Boot.tscn is main scene ✓
- Renderer is gl_compatibility (Mobile/Metal target) ✓
- 48 mission JSONs present ✓
- All scene files have valid [gd_scene syntax ✓

## 8. State authority
| Autoload | Owns | Persistence | Authority |
|---|---|---|---|
| Logger | log buffer (debug only) | in-memory only | diagnostic messages |
| Events | global notification bus | none | scene-request routing, UI notifications |
| AudioManager | audio bus graph, SFX voice pool, ambience player | none (rebuilt on ready) | all audio playback |
| MissionService | current mission id, objective states, completed missions list | via GameState (serialize/deserialize) | mission progression, objective completion, mission lifecycle signals |
| GameState | save slot, save version, autosave schedule | user://saves/ (atomic write + rename) | save/load, schema migration, integrity check |

## Architecture invariants
1. **Single source of truth for mission state:** MissionService (GameState only persists it)
2. **Single source of truth for save state:** GameState (atomic write + schema migration)
3. **All audio through AudioManager:** no direct AudioStreamPlayer nodes in scenes
4. **Boot flow:** Boot.tscn → R10 CastReveal → M01 Playable (cast reveal routes to first mission)
5. **Renderer:** gl_compatibility only (Mobile/Metal target per R1.6 §1.4)
6. **GDScript-only runtime:** no C# or GDExtension
7. **CC0-only assets:** all PBR, character, audio assets are CC0 or original synthesis
8. **48-mission canon:** M01.json through M48.json, titles verified against V10

## Output files
- `ARCHITECTURE_RECORDS.json` — full folder map + autoload + scene + state authority
- `AUTOLOAD_API_CONTRACTS.json` — per-autoload signals/constants/vars/functions
- `SCENE_CONTRACTS.json` — per-scene ext_resources/nodes/script
- `DATA_SCHEMAS.json` — mission + save schemas
- `SIGNAL_GRAPH.json` — emitter/consumer graph
- `DEPENDENCY_AUDIT.json` — missing refs, cycles, orphan scenes
- `STATIC_CHECKS.json` — automated pass/fail checks
- `STATE_AUTHORITY.json` — which autoload owns which state
