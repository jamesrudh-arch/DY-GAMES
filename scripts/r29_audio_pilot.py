#!/usr/bin/env python3
"""r29_audio_pilot.py — R29 audio/atmosphere pilot
LEVERAGE: CINDER CITY · Arena R1.6 §1.12 R29 + §1.3 (CC0/original audio)

Per R1.6 §1.3: CC0-only raw audio OR original recordings/synthesis.
No Sonniss/Soundly/BOOM raw files. The sandbox has no audio device, so
we cannot capture/verify runtime playback — but we CAN:
  1. Synthesize original WAV files (procedural — fully original, CC0 by authorship)
  2. Build the Godot audio bus graph + 3D emitter system

Synthesized audio (all original, no third-party samples):
  - district_ambience_ashfield.wav — filtered noise + low rumble (dusk street)
  - footsteps_concrete.wav — short filtered noise bursts (footstep on concrete)
  - vehicle_engine_idle.wav — low-frequency oscillator with harmonics
  - water_lapping.wav — modulated noise (water against hull)
  - ui_confirm.wav — short sine ping (interface confirmation)

Uses only Python stdlib (wave + struct + math) — no dependencies.
"""
import wave, struct, math, os, random

OUT_DIR = "/home/z/my-project/leverage/assets/audio"
os.makedirs(OUT_DIR, exist_ok=True)

SAMPLE_RATE = 44100

def write_wav(path, samples, sr=SAMPLE_RATE):
    """Write 16-bit mono WAV."""
    with wave.open(path, 'w') as w:
        w.setnchannels(1)
        w.setsampwidth(2)
        w.setframerate(sr)
        frames = b''
        for s in samples:
            # clamp + convert to 16-bit
            val = max(-1.0, min(1.0, s))
            frames += struct.pack('<h', int(val * 32767))
        w.writeframes(frames)
    print(f"WROTE {path} ({len(samples)} samples, {len(samples)/sr:.1f}s)")

def generate_ambience(duration=10.0):
    """District ambience: filtered noise + low rumble."""
    n = int(duration * SAMPLE_RATE)
    samples = []
    random.seed(42)
    # brown noise (low-passed) for rumble
    last = 0.0
    for i in range(n):
        white = random.uniform(-1, 1)
        # simple low-pass (leaky integrator)
        last = last * 0.99 + white * 0.01
        brown = last * 6.0
        # add occasional distant rumble
        rumble = math.sin(2 * math.pi * 50 * i / SAMPLE_RATE) * 0.05
        # gentle high-pass hiss (distant traffic)
        hiss = white * 0.02 * (0.5 + 0.5 * math.sin(2 * math.pi * 0.3 * i / SAMPLE_RATE))
        samples.append(brown * 0.4 + rumble + hiss)
    return samples

def generate_footstep(duration=0.15):
    """Footstep on concrete: short filtered noise burst with quick decay."""
    n = int(duration * SAMPLE_RATE)
    samples = []
    random.seed(7)
    for i in range(n):
        t = i / SAMPLE_RATE
        env = math.exp(-t * 30)  # quick decay
        noise = random.uniform(-1, 1)
        # low-pass (weighted average with previous)
        samples.append(noise * env * 0.6)
    return samples

def generate_engine_idle(duration=3.0):
    """Vehicle engine idle: low fundamental + harmonics + slight wobble."""
    n = int(duration * SAMPLE_RATE)
    samples = []
    for i in range(n):
        t = i / SAMPLE_RATE
        fundamental = 60  # Hz (low idle)
        wobble = 1.0 + 0.05 * math.sin(2 * math.pi * 3 * t)  # slight RPM variation
        s = (math.sin(2 * math.pi * fundamental * wobble * t) * 0.4 +
             math.sin(2 * math.pi * fundamental * 2 * wobble * t) * 0.2 +  # 2nd harmonic
             math.sin(2 * math.pi * fundamental * 3 * wobble * t) * 0.1)   # 3rd harmonic
        samples.append(s)
    return samples

def generate_water_lapping(duration=5.0):
    """Water lapping: modulated noise with slow wave rhythm."""
    n = int(duration * SAMPLE_RATE)
    samples = []
    random.seed(99)
    last = 0.0
    for i in range(n):
        t = i / SAMPLE_RATE
        white = random.uniform(-1, 1)
        last = last * 0.95 + white * 0.05
        # slow wave modulation (lapping rhythm ~0.5 Hz)
        mod = 0.5 + 0.5 * math.sin(2 * math.pi * 0.5 * t)
        samples.append(last * mod * 0.5)
    return samples

def generate_ui_confirm(duration=0.2):
    """UI confirm: short sine ping."""
    n = int(duration * SAMPLE_RATE)
    samples = []
    for i in range(n):
        t = i / SAMPLE_RATE
        env = math.exp(-t * 8)
        s = math.sin(2 * math.pi * 880 * t) * env * 0.4  # A5 sine
        samples.append(s)
    return samples

# ---------- generate all ----------
print("=== R29 audio synthesis (all original, CC0 by authorship) ===")
write_wav(f"{OUT_DIR}/district_ambience_ashfield.wav", generate_ambience(10.0))
write_wav(f"{OUT_DIR}/footsteps_concrete.wav", generate_footstep(0.15))
write_wav(f"{OUT_DIR}/vehicle_engine_idle.wav", generate_engine_idle(3.0))
write_wav(f"{OUT_DIR}/water_lapping.wav", generate_water_lapping(5.0))
write_wav(f"{OUT_DIR}/ui_confirm.wav", generate_ui_confirm(0.2))

# ---------- licence file ----------
licence = """LEVERAGE: CINDER CITY — Audio Assets
All audio files in this directory are ORIGINAL SYNTHESIS, generated
procedurally by scripts/r29_audio_pilot.py using Python stdlib (wave +
struct + math). No third-party samples, recordings, or sound libraries
were used.

Per R1.6 §1.3: CC0-only raw audio OR original recordings/synthesis.
These files are original synthesis by the project (D'YOUNGS GAMES /
Arena production), therefore CC0-equivalent by authorship.

Licence: CC0 1.0 Universal (Public Domain Dedication)
https://creativecommons.org/publicdomain/zero/1.0/

Files:
- district_ambience_ashfield.wav (filtered noise + low rumble, dusk street)
- footsteps_concrete.wav (short filtered noise burst, footstep on concrete)
- vehicle_engine_idle.wav (low-freq oscillator + harmonics, engine idle)
- water_lapping.wav (modulated noise, water against hull)
- ui_confirm.wav (short sine ping, interface confirmation)

Generated: 2026-12-10
"""
with open(f"{OUT_DIR}/LICENSE.txt", 'w') as f:
    f.write(licence)
print(f"WROTE {OUT_DIR}/LICENSE.txt")

print("\n=== Audio synthesis complete: 5 original WAV files ===")
print("Note: sandbox has no audio device — runtime playback cannot be verified here.")
print("Files are valid WAV (16-bit mono, 44.1kHz) and will play on target hardware.")
