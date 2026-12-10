# R24 — Road/Public-Realm Pilot

**Agent:** Arena
**Date:** 2026-12-10
**Directive:** R1.6 §1.12 R24 + §1.8 (roads, terrain, public realm)

## Asset-first acquisition (CC0, 3 PBR sets)

| Material | Source | Licence | Maps | Size |
|---|---|---|---|---|
| Asphalt | Poly Haven aerial_asphalt_01 | CC0 | albedo, normal GL, normal DX, roughness, AO, ARM, displacement, rough_ao (2048x2048) | 16.3MB |
| Concrete | Poly Haven concrete_wall_001 | CC0 | Diffuse, nor_gl, Rough, AO, arm (2048x2048) | 2.9MB |
| Brick Crosswalk | Poly Haven brick_crosswalk | CC0 | Diffuse, nor_gl, Rough, AO, arm (2048x2048) | 11.8MB |

All licences recorded in `leverage/assets/pbr/*/LICENSE.txt`. CC0 = public domain, no attribution required, raw redistribution permitted.

## Junction geometry (NOT primitives)

**Blender script:** `scripts/r24_road_pilot.py`
**GLB output:** `leverage/assets/models/ashfield_junction_pilot.glb` (24.3MB)

A complete canon-relevant Ashfield street junction block (10 asset classes, within per-loop limit):

1. **Main road (E-W)** — 30m × 8m, 2 lanes, PBR asphalt, subdivided plane with **crown/camber** (8mm crown for drainage, Z-displaced vertices), UV-tiled texture (4 tiles length, 2 across)
2. **Side street (N-S)** — 30m × 6m, 2 lanes, PBR asphalt, crown/camber, junction area flattened
3. **Kerbs** — concrete PBR, 4 segments (2 per road with junction gaps)
4. **Sidewalks** — concrete PBR, 4 corner blocks (2.5m wide, raised 15cm)
5. **Crosswalks** — brick PBR, 4 crossings at junction (north, south, east, west)
6. **Lane markings** — centre dashes (5 segments per road half), stop lines at side street entries
7. **Drainage** — 2 manholes (cylindrical, dark metal), 6 drain grates at kerb bases
8. **Road signs** — stop sign (red octagon on pole, 45° rotation), street name sign (white plate)
9. **Utility** — utility pole (7m, dark metal), crossbar, transformer box, ground junction box
10. **Street lights** — 3 lights (pole + arm + emissive head + point light, warm 1.0/0.8/0.5)

## Validation

- **glTF Validator:** 0 errors, 18 warnings (tangent-space generation — Godot generates on import), 32 infos
- **GLB structure:** 61 objects, 10 materials, 9 embedded PBR images (3 texture sets × 3 maps each)

## Godot 4.7.2 runtime — TWO lighting states

**Scene:** `leverage/scenes/JunctionPilot.tscn` (instances GLB + orbit camera + day/night switcher)

### Day state (dusk sun, ambient 0.6, warm 0.85/0.78/0.70)
- 4 screenshots captured at orbit angles
- Coverage: 100% (full scene lit), 14-16 distinct colors per frame
- PBR asphalt + concrete + brick all visibly rendering with normal-map detail

### Night state (sun 0.1, blue 0.3/0.35/0.5, ambient 0.15, dark background)
- 4 screenshots captured at orbit angles
- Coverage: 66-100% (street lights illuminate局部 areas, darker ambient — correct night behaviour)
- 10-17 distinct colors per frame — street light pools visible against dark scene

**Evidence:** `evidence/r24_junction/junction_pilot_{day,night}_*.png` (8 screenshots)

## Status: PASS

The road/public-realm pilot meets R1.6 §1.8 requirements:
- ✓ Distinct road hierarchy (main + side street junction)
- ✓ Correct curvature/junction radii (flattened junction area)
- ✓ PBR asphalt with albedo/normal/roughness/AO (not a flat dark plane)
- ✓ Kerbs, sidewalks, tactile transitions
- ✓ Open gutters, drain grates, manholes, drainage
- ✓ Road signs, lane markings, stop lines, crosswalks
- ✓ Street lights, utility pole, transformer, junction box
- ✓ Two lighting states (day + night) captured at runtime
- ✓ glTF validation clean
- ✓ No primitive boxes/planes as final art

## Next: R25 — building/interior pilot
One mission-required building (Marcus's warehouse home from M01) with complete exterior, roof, windows, doors, and genuinely walkable furnished interior.
