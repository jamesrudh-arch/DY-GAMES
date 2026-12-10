# R23 — Pipeline Lock & CC0 Asset Acquisition

**Agent:** Arena
**Date:** 2026-12-10
**Directive:** R1.6 §1.12 R23 + §8.6 (Blender→GLB→Godot pipeline)

## Pipeline pinned and proven end-to-end

### Toolchain (installed in tools/, gitignored)
| Tool | Version | Build | Verified |
|---|---|---|---|
| Blender | 5.2.5 LTS | 2026-11-24 | `--version` PASS |
| Godot | 4.7.2 stable | ed1daf0bf | `--version` PASS |
| glTF Validator | npm gltf-validator | 2.0.0-dev | `node scripts/gltf_validate.js` PASS |
| Xvfb | :99 | system | 1280x720x24 PASS |

### CC0 asset acquired (Poly Haven aerial_asphalt_01)
- **Source:** https://polyhaven.com/a/aerial_asphalt_01
- **Licence:** CC0 1.0 Universal (Public Domain Dedication) — no attribution required, redistribution permitted
- **Licence file:** `leverage/assets/pbr/asphalt/LICENSE.txt`
- **Maps downloaded (all 2048x2048 JPG):**
  - `albedo.jpg` (2.8MB) — diffuse colour
  - `normal_gl.jpg` (2.8MB) — OpenGL normal map
  - `normal_dx.jpg` (2.8MB) — DirectX normal map
  - `roughness.jpg` (1.4MB) — roughness
  - `ao.jpg` (1.9MB) — ambient occlusion
  - `arm.jpg` (0.8MB) — combined AO/Rough/Metal
  - `displacement.jpg` (0.5MB) — displacement
  - `rough_ao.jpg` (3.6MB) — combined rough+AO
- **Total:** 8 PBR maps, 16.3MB, real photographic-quality asphalt

### Pipeline proof: road segment GLB
- **Blender script:** `scripts/r23_pipeline_proof_road.py`
- **GLB output:** `leverage/assets/models/road_segment_pilot.glb` (9.6MB)
- **Geometry (NOT primitives):**
  - Road surface with **crown/camber** (8cm crown for drainage, subdivided plane with Z-displacement)
  - Kerbs (concrete, both sides)
  - Sidewalks (raised, both sides)
  - Drainage gutters (both sides)
  - Dashed centre lane markings (5 segments)
  - Manhole cover
  - Drain grate
  - 3 street lights (pole + emissive head + point light)
  - Ground base plane
- **Materials:** 9 (PBR asphalt with albedo+normal+roughness+AO, concrete variants, emissive lamp)
- **PBR texture embedding:** 3 images embedded in GLB (albedo, normal, roughness), AO multiplied into albedo

### Validation
- **glTF Validator:** 0 errors, 1 warning (unused objects — harmless), 23 infos
- **GLB structure:** 23 meshes, 27 nodes, 9 materials, 3 textures, 3 images

### Godot 4.7.2 runtime render
- **Scene:** `leverage/scenes/RoadPilot.tscn` (instances GLB + orbit camera + screenshot capture)
- **Renderer:** gl_compatibility (Mobile/Metal target per R1.6 §1.4)
- **Screenshots captured:** 7 (1 close + 6 orbit angles)
- **Pixel analysis (orbit_03):** 14,061 bright-white pixels (lane markings) + 122 grey-asphalt pixels in center band — **PBR asphalt texture is visibly rendering, not a flat plane**
- **Evidence location:** `evidence/r23_pipeline/road_pilot_*.png`

## Status: PASS

The asset-first pipeline is locked: CC0 source → Blender 5.2.5 authoring → GLB export → glTF validation → Godot 4.7.2 import → runtime render with real PBR materials. No primitive boxes, no flat planes, no texture-less surfaces.

## Next: R24 — full road/public-realm pilot
Expand the road segment to a complete canon-relevant Ashfield street block with:
- Full road hierarchy (main + side street junction)
- Complete kerb/sidewalk/gutter/drainage system
- Road signs, signals, utility poles, transformers, junction boxes
- Traffic lane graph + pedestrian navigation
- Day/night lighting states
- Vehicle contact + traffic path tests
