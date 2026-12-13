# MPFB2 / MakeHuman CC0 Asset Provenance

## Source
- **Project**: MPFB2 (MakeHuman for Blender) v2.0.18
- **URL**: https://extensions.blender.org/add-ons/mpfb/
- **Downloaded**: 2026-12-13 from extensions.blender.org
- **Release**: v2.0.18 (2026-10-10)

## Licence
- **CC0 (Creative Commons Public Domain Dedication)**
- Confirmed in base.obj header: "This asset was explicitly released as CC0 in september 2020."
- Confirmed in weights.default.json: "license": "CC0"
- CC0 permits: commercial use, closed-source games, modification, redistribution, no attribution required

## Assets used for Marcus
1. **base.obj** — CC0 human base mesh (19,158 vertices, 18,486 faces)
   - Full human anatomy: head with face topology (eyes, nose, lips, ears), hands with individual fingers, torso, limbs, feet
2. **rig.game_engine.json** — CC0 53-bone game engine rig
   - Root, pelvis, spine_01/02/03, neck_01, head
   - clavicle_l/r, upperarm_l/r, lowerarm_l/r, hand_l/r
   - thumb/index/middle/ring/pinky _01/02/03 _l/r (individual finger chains)
   - thigh_l/r, calf_l/r, foot_l/r, ball_l/r
3. **weights.default.json** — CC0 skin weights (163 vertex groups)
4. **african-male-young.target.gz** — CC0 morph target for Nigerian/African male ethnicity

## Build script
- scripts/blender/build_marcus_hero.py (reproducible)
- Imports base.obj, applies morphs, builds rig, applies weights, creates clothing, exports GLB
