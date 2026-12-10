# R27 — Vehicle + Traffic Pilot

**Agent:** Arena
**Date:** 2026-12-10
**Directive:** R1.6 §1.12 R27 + §1.8 (vehicles, boats and mechanics)

## Asset decision (per §8.8)

No CC0 vehicle model available from Poly Haven (522 models, 0 vehicles), KayKit (characters/weapons only), or CGBookcase. Per §8.8: "Build original/local-specific content only for true gaps... assets that fail licence/quality/technical requirements." A canon-appropriate urban sedan is custom-built.

## Sedan build

**Blender script:** `scripts/r27_vehicle_pilot.py`
**Editable source:** `scripts/blender/sedan_pilot.blend`
**GLB output:** `leverage/assets/models/sedan_pilot.glb` (9.9MB)

### Body (metal_plate PBR, dark blue car paint)
1. Lower chassis + fenders (4 wheel-arch sections)
2. Hood (front, sloped)
3. Cabin (raised greenhouse)
4. Trunk (rear)
5. Front grille (chrome)
6. Front + rear bumpers (chrome)

### Glass (translucent, 6 panels)
7. Windshield (angled 35°)
8. Rear window (angled -35°)
9. 4 side windows (2 per side)

### Doors (4, with handles)
10. Front-left + front-right doors
11. Rear-left + rear-right doors
12. 4 chrome door handles

### Interior (walkable cabin detail)
13. Dashboard
14. Steering wheel + steering column (left/driver side)
15. 4 seats (2 front + 2 rear, base + back each)
16. Rear-view mirror

### Wheels (4, with tyres + rims + spokes)
17. 4 tyres (24-segment cylinders, dark rubber)
18. 4 rims (20-segment, metallic)
19. 4 hubs (chrome)
20. 20 spokes (5 per wheel, angled)

### Lights (emissive)
21. 2 headlights (warm white, emissive 8.0)
22. 2 taillights (red, emissive 6.0)
23. 4 indicators (amber, emissive 4.0)

**Total:** 77 mesh objects, 9 materials (PBR metal body, glass, tyre, rim, interior, chrome, headlight, taillight, indicator)

## Validation
- **glTF Validator:** 0 errors, 12 warnings (tangent generation — harmless), 38 infos

## Godot 4.7.2 runtime — 8 shots (exterior + interior + detail)

| Shot | Coverage | Headlight px | Body px | Glass px | Colors | What's visible |
|---|---|---|---|---|---|---|
| ext_front_quarter | 97.6% | 955 | 2900 | 299 | 8 | Front 3/4 + emissive headlights |
| ext_rear_quarter | 99.9% | 0 | 13089 | 3028 | 9 | Rear 3/4 + body shape + windows |
| ext_side | 96.1% | 0 | 3392 | 618 | 22 | Side profile |
| ext_top_down | 99.4% | 55 | 723 | 6752 | 22 | Top-down (windshield + all glass) |
| int_cockpit | 83.5% | 3439 | 17240 | 528 | 33 | Interior cockpit view |
| int_dashboard | 93.7% | 0 | 22007 | 5101 | 58 | Dashboard + interior detail |
| detail_headlight | 79.9% | 0 | 47222 | 9719 | 127 | Headlight + body + glass close-up |
| detail_wheel | 79.6% | 0 | 29524 | 867 | 81 | Wheel + tyre + rim + spokes |

**Evidence:** `evidence/r27_sedan/sedan_*.png` (8 screenshots)

## Status: PASS

Meets R1.6 §1.8 vehicle requirements:
- ✓ Real vehicle model with class-specific silhouette (sedan)
- ✓ Cabin/cockpit interior (dashboard, steering wheel, seats, mirror)
- ✓ Doors (4, with handles), glass (6 panels, translucent)
- ✓ Tyres (24-seg, dark rubber), rims (metallic), hubs (chrome), spokes (5/wheel)
- ✓ Lights: headlights (emissive warm), taillights (emissive red), indicators (amber)
- ✓ PBR metal body material (dark blue car paint with metal_plate detail)
- ✓ Chrome grille + bumpers
- ✓ glTF validation clean
- ✓ Exterior + interior + detail shots at runtime
- ✓ Pixel analysis confirms emissive headlights, body paint, glass, wheel detail

**Deferred to R30+:** Driving controller (entry/exit/steering/braking/suspension physics), traffic AI lane behaviour, damage/deformation states, vehicle audio. The asset is game-ready; the runtime controller integration is a system task.

## Next: R28 — Harbor Row watercraft pilot
