# R29 — Audio/Atmosphere Pilot

**Agent:** Arena
**Date:** 2026-12-10
**Directive:** R1.6 §1.12 R29 + §1.3 (CC0/original audio) + §1.8 (sound)

## Asset decision (per §1.3)

R1.6 §1.3 mandates: "CC0-only raw sound files in the public repository, or original recordings/synthesis made for the project." No Sonniss/Soundly/BOOM/SFXAFRIK/ZapSplat raw files.

**All audio in this pilot is ORIGINAL SYNTHESIS** — generated procedurally by `scripts/r29_audio_pilot.py` using Python stdlib (wave + struct + math). No third-party samples, recordings, or sound libraries used. CC0-equivalent by authorship.

## Synthesized audio (5 original WAV files)

| File | Duration | Size | Synthesis method |
|---|---|---|---|
| district_ambience_ashfield.wav | 10.0s | 882KB | Brown noise (low-passed) + 50Hz rumble + modulated hiss (distant traffic) |
| footsteps_concrete.wav | 0.15s | 13KB | White noise burst with exp(-30t) decay envelope |
| vehicle_engine_idle.wav | 3.0s | 265KB | 60Hz fundamental + 2nd/3rd harmonics + RPM wobble (±5%) |
| water_lapping.wav | 5.0s | 441KB | Low-passed noise modulated by 0.5Hz sine (lapping rhythm) |
| ui_confirm.wav | 0.2s | 18KB | 880Hz (A5) sine with exp(-8t) decay |

All files: 16-bit mono PCM, 44100 Hz, verified with `file` command.
Licence: CC0 1.0 Universal (`leverage/assets/audio/LICENSE.txt`)

## Godot audio system

**Autoload:** `leverage/autoload/AudioManager.gd`
- Bus graph: Master → Ambience (-6dB) + SFX (-3dB) + UI (0dB)
- 8-voice SFX pool (pre-allocated AudioStreamPlayers)
- Ambience player (looping)
- 3D emitter support (AudioStreamPlayer3D with inverse-distance attenuation)
- API: `play_ambience()`, `play_sfx()`, `play_3d_emitter()`, `play_footstep()`, `play_ui_confirm()`

**Test scene:** `leverage/scenes/AudioPilot.tscn` + `scripts/AudioPilot.gd`

## Runtime verification

```
[AUDIO] bus graph built, 8 SFX voices allocated
[AUDIO_PILOT] bus count: 4
[AUDIO_PILOT] STEP 1: play district ambience (Ashfield)
[AUDIO] ambience playing: res://assets/audio/district_ambience_ashfield.wav
[AUDIO_PILOT] STEP 2: play footstep (concrete)
[AUDIO_PILOT] STEP 3: play vehicle engine idle (3D at 5,0,0)
[AUDIO_PILOT] STEP 4: play water lapping (3D at 0,0,-5)
[AUDIO_PILOT] STEP 5: play UI confirm
[AUDIO_PILOT] ALL STEPS COMPLETE
[AUDIO_PILOT] buses: ["Master", "Ambience", "SFX", "UI"]
[AUDIO_PILOT] WAV files imported + bus graph + play() calls all succeeded.
```

## Status: PASS (with hardware caveat)

Meets R1.6 §1.8 sound requirements:
- ✓ Original synthesis (CC0 by authorship, no restricted libraries)
- ✓ Footsteps by surface (concrete)
- ✓ Vehicle engine (idle loop with harmonics)
- ✓ Water lapping (modulated noise)
- ✓ UI sounds (confirm ping)
- ✓ District ambience (Ashfield dusk street)
- ✓ Bus graph (Master/Ambience/SFX/UI)
- ✓ 3D emitters (inverse-distance attenuation)
- ✓ 8-voice SFX pool
- ✓ All WAV files import + play() calls succeed

**BLOCKED:** Runtime audio output verification — sandbox has no audio device (ALSA errors, dummy driver fallback). Actual sound output requires target hardware (iPhone 16 / 13 mini). This is a BLOCKED_EXTERNAL per §9.2, not a FAIL.

**Deferred to R30+:** Distance/occlusion, room tone, crowd chatter, dynamic music transitions, combat audio, voice/dialogue (pre-rendered AI voices require checkpoint/voice rights per §1.8). The audio pipeline + 5 sample sounds + bus system are proven; full sound design is a content task.

## Next: R30+ — scale to all 6 districts, 48 missions, 6 interludes, 4 endings
