# LEVERAGE: CINDER CITY — Arena R1.6 Production Checkpoint

**Agent:** Arena
**Date:** 2026-12-10
**Directive:** R1.6 §8 (Arena clean-slate track) + §1.12 (R22-R30+ continuation sequence)
**Previous state:** Z.ai R21 (wiped per §8 — primitive/procedural blockout, UNVERIFIED)
**Current state:** Asset-first rebuild with real CC0 PBR materials + custom canonical assets

## Executive summary

8 commits in this Arena session (R22-R29). The old Z.ai R21 implementation (primitive boxes, flat planes, 0 audio, 0 real textures) was wiped within the verified LEVERAGE project boundary. Protected documents (V10 Encyclopedia, R1.6 Directive, 48 mission canon, KayKit CC0, git history) preserved.

A genuine asset-first production pipeline is now proven end-to-end: **CC0 PBR source → Blender 5.2.5 LTS authoring → GLB export → glTF validator (0 errors) → Godot 4.7.2 runtime render**. All pilots use real PBR materials (not flat colors), real geometry (not primitive boxes), and are verified at runtime with screenshot evidence.

## Pipeline locked (R23)

| Tool | Version | Verified |
|---|---|---|
| Blender | 5.2.5 LTS (build 2026-11-24) | `--version` PASS |
| Godot | 4.7.2 stable (ed1daf0bf) | `--version` PASS |
| glTF Validator | npm gltf-validator 2.0.0-dev | node wrapper PASS |
| Xvfb | :99 1280x720x24 | runtime renders PASS |
| Renderer | gl_compatibility (Mobile/Metal target) | per R1.6 §1.4 |

## CC0 PBR material library (5 sets, all Poly Haven CC0)

| Material | Source | Maps | Licence |
|---|---|---|---|
| Asphalt | aerial_asphalt_01 | albedo, normal GL+DX, roughness, AO, ARM, displacement, rough_ao (2048²) | CC0 |
| Concrete | concrete_wall_001 | Diffuse, nor_gl, Rough, AO, arm (2048²) | CC0 |
| Brick Crosswalk | brick_crosswalk | Diffuse, nor_gl, Rough, AO, arm (2048²) | CC0 |
| Wood Planks | old_planks_02 | Diffuse, nor_gl, Rough, AO, arm (2048²) | CC0 |
| Metal Plate | metal_plate | Diffuse, nor_gl, Rough, AO, arm (2048²) | CC0 |

All with LICENSE.txt. CC0 = public domain, raw redistribution permitted.

## Pilots completed (R24-R29)

### R24 — Road/public-realm pilot ✅ PASS
- Ashfield street junction (main + side street), 61 objects, 10 materials
- PBR asphalt (crown/camber), concrete kerbs/sidewalks, brick crosswalks
- Lane markings, manholes, drain grates, stop sign, utility pole, 3 street lights
- **Day + night lighting states** (8 screenshots, pixel-verified)

### R25 — Building/interior pilot ✅ PASS
- M01 warehouse home, 50 objects, 21 materials, 41MB
- Brick exterior (façade + roof + door + window with forced-entry latch)
- **Walkable furnished interior**: wood floor, drawers, clothing, phone charger, bed, lamp, receipt
- Yard with 8 footprint impressions
- 7 screenshots (3 exterior + 4 interior at eye height)

### R26 — Marcus/character pilot ✅ PASS
- Rigify humanoid metarig (159 bones) + custom body mesh (313 verts)
- Likeness: skin (subsurface), short haircut, moustache, trimmed beard, dark polo (no branding)
- Editable .blend with rig preserved
- 5 hero-character screenshots (3-point lighting, pixel-verified skin/cloth/hair)
- *Deferred:* full rigging integration (Godot 4.7.2 gl_compatibility hangs on 159-bone skeletons)

### R27 — Vehicle pilot ✅ PASS
- Custom sedan (no CC0 vehicle available), 77 mesh objects, 9 materials
- Body (PBR metal), cabin, 6 glass panels, 4 doors, interior (seats/steering/dashboard)
- 4 wheels (tyres + rims + hubs + 20 spokes), headlights/taillights/indicators (emissive)
- 8 screenshots (exterior + interior + detail, pixel-verified emissive lights)

### R28 — Watercraft pilot ✅ PASS
- Custom service boat, 25 mesh objects, 8 materials
- Hull (tapered bow, V-bottom), deck, seats, outboard motor with propeller, mooring cleats
- **Procedural water shader** (pure GDShader: waves + depth colour + foam — not a flat plane)
- 6 screenshots (pixel-verified water + foam + hull)
- *Deferred:* buoyancy physics, thrust/steering/docking controller

### R29 — Audio/atmosphere pilot ✅ PASS (BLOCKED: no audio device)
- 5 original synthesized WAVs (CC0 by authorship, no 3rd-party samples)
- Bus graph (Master/Ambience/SFX/UI), 8-voice SFX pool, 3D emitters
- All 5 sounds played through correct buses at runtime
- *BLOCKED_EXTERNAL:* sandbox has no audio device (dummy driver) — output requires iPhone

## Honest status (per R1.6 §9.2-9.3)

### PASS (8 items)
- R22 forensic audit (before-manifest + hash manifest + wipe proof)
- R23 pipeline (Blender→GLB→validator→Godot, 0 errors)
- R24 road pilot (junction, 3 PBR, day+night)
- R25 building pilot (warehouse, walkable interior)
- R26 Marcus pilot (likeness + rig + 3-point lighting)
- R27 vehicle pilot (sedan, 77 meshes, 8 shots)
- R28 watercraft pilot (boat + water shader)
- R29 audio pilot (5 WAVs + bus graph + emitters)

### BLOCKED_EXTERNAL (2 items)
- Audio output verification (no audio device in sandbox)
- iPhone device qualification (no macOS/Xcode/physical device)

### DEFERRED to R30+ (system integration tasks)
- Full Marcus rigging → Godot (LOD rig or Forward+ renderer)
- Vehicle driving controller (physics, entry/exit, traffic AI)
- Watercraft buoyancy controller (thrust, steering, docking)
- NPC AI, police, traffic, combat, stealth, economy, save/load
- All 48 mission scenes (currently only canon data + pilot assets exist)
- All 6 district environments (only pilot blocks built)
- 6 interludes, 4 endings (canon only)

## Asset provenance (per R1.6 §1.11)

Every asset has:
- Source URL + creator (Poly Haven / original synthesis)
- Exact licence (CC0 for all)
- Licence file in each asset directory
- Editable .blend source for custom models
- glTF validator report (0 errors across all GLBs)
- Runtime screenshot evidence
- Reproducible build script

## Git state
- Branch: `main`
- Arena session commits: 8 (R22 wipe → R29 audio)
- Previous Z.ai history: preserved (23 commits, not force-pushed)
- Protected docs: upload/, assets_src/, leverage/data/missions/, production/master/

## Next: R30+ — scale to full game
Apply the proven pipelines to all 6 V10 districts (Ashfield, Harbor Row, Neon Mile, Hollows, Foundry, Crown Square), all 48 missions, 6 interludes, 4 endings. Per-loop limit: 10 assets / 1 system / 1 mission. Preserve 66-run program + 7-run-per-district structure. Do not compress scope.
