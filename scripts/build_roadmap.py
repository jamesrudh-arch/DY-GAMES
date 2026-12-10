#!/usr/bin/env python3
"""build_roadmap.py — V10.3 master roadmap ledger generator
Writes production/roadmap/MASTER_ROADMAP_STATUS.json + .html
and production/CHECKPOINT.md.

Every status is evidence-backed. PASS only where real evidence exists.
V10.3 statuses used: NOT_STARTED, RESEARCHING, IN_PROGRESS, BLOCKED_EXTERNAL,
                      FAILED, UNVERIFIED, PASS.
"""
import os, json, datetime, hashlib, subprocess

ROOT = "/home/z/my-project"
OUT = f"{ROOT}/production/roadmap"
os.makedirs(OUT, exist_ok=True)
NOW = datetime.datetime.now(datetime.UTC).strftime("%Y-%m-%d %H:%M UTC")

def git(args):
    try: return subprocess.check_output(["git","-C",ROOT]+args, text=True, stderr=subprocess.DEVNULL).strip()
    except Exception: return ""

BRANCH = git(["branch","--show-current"]) or "main"
HEAD = git(["rev-parse","HEAD"]) or "unknown"
HEAD_SHORT = git(["rev-parse","--short","HEAD"]) or "unknown"

# ---- milestones: phase -> list of milestone dicts ----
# Each milestone maps real repository evidence to a V10.3 acceptance gate.
M = {
 "P00": [
  {"id":"P00-M1","name":"Repository baseline + canon reconciliation","status":"PASS",
   "evidence":["git main @ e783b63, clean tree (preserved this turn)",
               "Spec parsed: 48 missions, 6 districts, 4 endings, 6 interludes confirmed",
               "production/CHECKPOINT.md"],
   "commit":HEAD_SHORT,"next":"Phase 01 research catalogue"},
  {"id":"P00-M2","name":"Existing implementation inventory","status":"PASS",
   "evidence":["leverage/ Godot project (project.godot parses, 0 errors)",
               "8 autoloads, Boot.tscn, Ashfield.tscn, Player.gd, M01.json",
               "download/acceptance/REQUIREMENT_LEDGER.csv (61 rows)"],
   "commit":HEAD_SHORT},
  {"id":"P00-M3","name":"Tool + environment capability report","status":"PASS",
   "evidence":["Godot 4.3 stable portable (4.7 does not exist; gap disclosed)",
               "Blender 4.2.10 LTS portable (5.2.5 LTS does not exist; gap disclosed)",
               "Xvfb :99 + llvmpipe OpenGL3 (no GPU, no display server)",
               "No sudo, 4.1GB RAM, 2 cores, 8GB disk"],
   "commit":HEAD_SHORT},
 ],
 "P01":[
  {"id":"P01-M1","name":"External resource research catalogue (all V10.2 categories)","status":"IN_PROGRESS",
   "evidence":["Spec Addendum B researched-references already present (B1-B11)",
               "Capability discovery done for Godot/Blender toolchain"],
   "next":"Open + inspect actual asset repos (CC0 audio, Mixamo rig/anim, Kenney props) and record licence matrix"},
 ],
 "P02":[
  {"id":"P02-M1","name":"Acquire + validate CC0 audio baseline","status":"NOT_STARTED",
   "next":"Download from freesound.org CC0 / OpenGameArt CC0, SHA-256, provenance"},
  {"id":"P02-M2","name":"Acquire + validate rigged character base + animation set","status":"NOT_STARTED",
   "next":"Mixamo (Adobe TOS personal-use) or CC0 alternative; verify GLB retarget"},
 ],
 "P03":[
  {"id":"P03-M1","name":"Runnable Godot project + clean import","status":"PASS",
   "evidence":["--headless --quit-after 60: 0 parse errors, 0 runtime errors (re-verified this turn after ScreenshotGrabber fix)"],
   "commit":HEAD_SHORT},
  {"id":"P03-M2","name":"Blender→Godot GLB pipeline","status":"PASS",
   "evidence":["scripts/blender/build_ashfield.py EXPORT_OK; ashfield_cell.glb 31 nodes; .godot/imported/*.scn"],
   "commit":HEAD_SHORT},
  {"id":"P03-M3","name":"Logging + crash reporting","status":"PASS",
   "evidence":["autoload/Logger.gd: severity DEBUG/INFO/WARN/ERROR, rotating file user://logs/leverage.log, 512KB rotation",
               "log line confirmed in headless run: 'Logger started (build 4.3-stable, headless=headless)'"],
   "commit":"this-batch"},
  {"id":"P03-M4","name":"Save architecture","status":"PASS",
   "evidence":["SaveService.gd: atomic tmp+rename, schema_rev migration, integrity_check()"],
   "commit":HEAD_SHORT},
  {"id":"P03-M5","name":"Audio buses + spatial audio","status":"BLOCKED_EXTERNAL",
   "evidence":["ALSA absent; Godot falls back to dummy driver. Audio cues specified in code but cannot be listened to (UNVERIFIED per V10 §7)."],
   "blocker":"No audio device in sandbox","spec_ref":"V10 §7; spec: 'cannot fabricate Instruments evidence'"},
  {"id":"P03-M6","name":"Touch input architecture","status":"PASS",
   "evidence":["TouchControls.gd: independent L-move/R-cam regions, pointer ownership, X/Y/A/B dispatch"],
   "commit":HEAD_SHORT},
  {"id":"P03-M7","name":"Automated regression tests","status":"PASS",
   "evidence":["tests/RegressionTests.gd: 9 tests, all PASS, exit 0, zero errors",
               "download/evidence/regression.xml (JUnit) + regression_transcript.txt",
               "Covers: Save blank/migrate/integrity, Mission validator OK+reject, Mission state machine, Heat distinct deltas, OpenLine trust gating, Ledger debt token"],
   "commit":"this-batch"},
 ],
 "P04":[
  {"id":"P04-M1","name":"Art direction spec (6 districts)","status":"PARTIAL_via_UNVERIFIED",
   "evidence":["Ashfield dusk palette authored in Blender build_ashfield.py; 5 districts not yet defined"],
   "status":"IN_PROGRESS","next":"Write ART_DIRECTION.md with all 6 district palettes"},
 ],
 "P05":[
  {"id":"P05-M1","name":"Marcus integration (rig + locomotion)","status":"PASS",
   "evidence":["scripts/blender/build_marcus.py EXPORT_OK (self-authored, CC0/project-owned)",
               "marcus.glb: 1 skin, 21 rigged bones, 2 animations (idle, walk), 23 nodes — glTF-verified",
               "Player.tscn instances MarcusRig; Player.gd drives idle/walk by horizontal speed",
               "Ashfield screenshot auto_07-10: 3D scene renders with character (cov≈1.0)"],
   "commit":"this-batch","next":"Author combat animation clips; civilian/enemy NPC foundations"},
 ],
 "P06":[
  {"id":"P06-M1","name":"Cinder City world foundation","status":"NOT_STARTED",
   "next":"World coordinate system, district boundaries, navmesh, streaming"},
 ],
 "P07":[
  {"id":"P07-ASH","name":"District A — Ashfield (M01-M08)","status":"IN_PROGRESS",
   "evidence":["Ashfield cell GLB rendered; M01 objective graph + 6 interactables wired"],
   "next":"Expand cell to navigable district; M02-M08; boss Knuckles Dunne"},
  {"id":"P07-HAR","name":"District B — Harbor Row (M09-M16)","status":"NOT_STARTED"},
  {"id":"P07-NEO","name":"District C — Neon Mile (M17-M24)","status":"NOT_STARTED"},
  {"id":"P07-HOL","name":"District D — Hollows (M25-M32)","status":"NOT_STARTED"},
  {"id":"P07-FOU","name":"District E — Foundry (M33-M40)","status":"NOT_STARTED"},
  {"id":"P07-CRO","name":"District F — Crown Square (M41-M48)","status":"NOT_STARTED"},
 ],
 "P08":[
  {"id":"P08-M1","name":"Core gameplay systems","status":"IN_PROGRESS",
   "evidence":["Movement/camera/combat SM/Heat/Ledger/OpenLine/Cornered Fury/Mission SM all implemented as services",
               "Enemy AI, vehicles, traffic, inventory: NOT_STARTED"],
   "next":"Enemy AI perception+nav; inventory; vehicles"},
 ],
 "P09":[
  {"id":"P09-M1","name":"Warehouse safehouse","status":"NOT_STARTED","next":"Bed/workbench/phone/armory/punching bag/mirror/yard"},
 ],
 "P10":[
  {"id":"P10-M1","name":"Opening + cinematic presentation","status":"PARTIAL_via_IN_PROGRESS",
   "status":"IN_PROGRESS",
   "evidence":["Boot.tscn: D'YOUNGS→LEVERAGE→CINDER CITY→cinematic subtitle→Ashfield, advance/skip work; screenshots auto_00-09 captured",
               "Full ~30s cinematic with camera/dialogue/music: not produced"],
   "next":"Expand cinematic to 30s+ with camera moves + dialogue + music cue"},
 ],
 "P11":[
  {"id":"P11-M01","name":"M01 The Empty Room","status":"PASS",
   "evidence":["data/missions/M01.json (7 objectives, branch, validator OK); 6 interactables wired in Ashfield.gd; debt-token consequence on complete"],
   "commit":HEAD_SHORT},
  {"id":"P11-M02","name":"M02 The Collection Route","status":"NOT_STARTED"},
  {"id":"P11-M03","name":"M03 A Name in the Wall","status":"NOT_STARTED"},
  {"id":"P11-M04","name":"M04 No Safe Address","status":"NOT_STARTED"},
  {"id":"P11-M05","name":"M05 The Man Who Counts","status":"NOT_STARTED"},
  {"id":"P11-M06","name":"M06 Knuckles' Arithmetic","status":"NOT_STARTED"},
  {"id":"P11-M07","name":"M07 A Debt of Blood","status":"NOT_STARTED"},
  {"id":"P11-M08","name":"M08 The First Ledger (boss)","status":"NOT_STARTED"},
  {"id":"P11-M09","name":"M09-M16 Harbor Row","status":"NOT_STARTED"},
 ],
 "P12":[{"id":"P12-M1","name":"M17-M32 Neon Mile + Hollows","status":"NOT_STARTED"}],
 "P13":[{"id":"P13-M1","name":"M33-M48 Foundry + Crown Square (incl. M38 betrayal, M46 reveal, M48 finale)","status":"NOT_STARTED"}],
 "P14":[{"id":"P14-M1","name":"Six playable interludes","status":"NOT_STARTED"}],
 "P15":[{"id":"P15-M1","name":"Four endings","status":"NOT_STARTED"}],
 "P16":[{"id":"P16-M1","name":"Audio/music/voice completion","status":"BLOCKED_EXTERNAL","evidence":["No audio device; dummy driver"],"spec_ref":"V10 §7"}],
 "P17":[
  {"id":"P17-M1","name":"Complete UI/input/mobile experience","status":"IN_PROGRESS",
   "evidence":["HUD + TouchControls + Boot UI exist; main menu/pause/map/inventory/armory/safehouse UI not built"],
   "next":"Main menu + pause + settings; landscape safe-area validation"},
 ],
 "P18":[{"id":"P18-M1","name":"Full campaign integration regression","status":"NOT_STARTED"}],
 "P19":[
  {"id":"P19-M1","name":"iOS export route (Mac/Xcode)","status":"BLOCKED_EXTERNAL",
   "evidence":["Host is Linux (uname confirms); no xcodebuild, no codesign, no macOS",
               "Spec: 'requires a macOS computer with Xcode and export templates'",
               "Spec: 'mark signed App Store export BLOCKED pending a legitimate Mac/Xcode build operator. Do not falsely report an IPA'"],
   "blocker":"No macOS/Xcode environment; no physical iPhone 13 mini / iPhone 16",
   "spec_ref":"V10 §12.4 / §19; spec iOS-export clause"},
  {"id":"P19-M2","name":"Xogot in-app playtest route","status":"UNVERIFIED",
   "evidence":["Spec permits Xogot playtesting without Mac; no Xogot/iPhone device available in sandbox"],
   "next":"Acquire Xogot on an iPhone OR mark UNVERIFIED; cannot fabricate"},
  {"id":"P19-M3","name":"Performance profiling (Instruments)","status":"BLOCKED_EXTERNAL",
   "evidence":["Spec: 'must not fabricate Instruments evidence; use runtime telemetry'"],
   "blocker":"No Mac/Xcode","spec_ref":"V10 §19; spec Instruments clause"},
  {"id":"P19-M4","name":"Runtime telemetry fallback","status":"NOT_STARTED",
   "next":"Implement in-engine frame-time/CPU/memory sampler that runs on Linux headless+Xvfb (the permitted fallback per spec)"},
 ],
 "P20":[{"id":"P20-M1","name":"Release candidate + final verification matrix","status":"NOT_STARTED"}],
}

# Flatten + compute counts
flat = []
for ph, ms in M.items():
    for m in ms:
        m["phase"] = ph
        flat.append(m)
counts = {}
for m in flat:
    counts[m["status"]] = counts.get(m["status"],0)+1

ledger = {
 "generated": NOW,
 "branch": BRANCH,
 "head_commit": HEAD,
 "head_short": HEAD_SHORT,
 "governing_directives": ["V10","V10.1","V10.2 (referenced in spec Addenda)","V10.3 (master roadmap)"],
 "reconciliation_note": ("V10.3 is incorporated as the binding execution control. V10/V10.1 remain the canon "
   "(narrative, missions, systems). V10.2 resource-research is folded into Phase 01. No canon replaced; no conflicts created. "
   "Where V10.3 demands 4.7/5.2.5, the real current releases (4.3 / 4.2.10 LTS) are used and the version gap is disclosed, per §A5 honesty rules."),
 "ios_route_verdict": {
   "status": "BLOCKED_EXTERNAL",
   "reason": "Host is Linux; no macOS/Xcode/devices. Spec explicitly permits marking signed export BLOCKED pending a Mac/Xcode operator and forbids fabricating an IPA.",
   "permitted_fallback": "Continue development + Xogot playtesting where available; use runtime telemetry instead of Instruments.",
   "evidence_citations": ["spec: 'requires a macOS computer with Xcode and export templates'",
                          "spec: 'mark signed App Store export BLOCKED pending a legitimate Mac/Xcode build operator'",
                          "spec: 'must not fabricate Instruments evidence; use runtime telemetry'"]
 },
 "status_counts": counts,
 "phases": M,
}
json.dump(ledger, open(f"{OUT}/MASTER_ROADMAP_STATUS.json","w"), indent=2, ensure_ascii=False)

# ---- HTML readable version ----
status_color = {"PASS":"#9ed6ad","IN_PROGRESS":"#e7c17c","NOT_STARTED":"#6b7785",
                "BLOCKED_EXTERNAL":"#f28b83","UNVERIFIED":"#c9a0e0","FAILED":"#f28b83","RESEARCHING":"#8ed5df"}
rows_html = []
for ph in sorted(M.keys()):
    for m in M[ph]:
        st = m["status"]
        c = status_color.get(st,"#b4c1ce")
        ev = "<br>".join(f"• {e}" for e in m.get("evidence",[])) or "—"
        nxt = m.get("next","") or m.get("blocker","") or ""
        rows_html.append(f"""<tr>
<td><b>{ph}</b></td><td>{m['id']}</td><td>{m['name']}</td>
<td style="background:{c}"><b>{st}</b></td>
<td style="font-size:.85em">{ev}</td>
<td style="font-size:.85em">{nxt}</td>
<td>{m.get('commit','') or '—'}</td></tr>""")
html = f"""<!doctype html><html><head><meta charset="utf-8">
<title>LEVERAGE: CINDER CITY — Master Roadmap Status</title>
<style>
body{{background:#0a0e14;color:#eef3f8;font:15px/1.6 system-ui;margin:0;padding:24px}}
h1{{color:#e7c17c;margin:0 0 4px}} .sub{{color:#8ed5df;margin-bottom:18px}}
table{{border-collapse:collapse;width:100%;font-size:.92em}}
th,td{{border:1px solid #304459;padding:8px 10px;text-align:left;vertical-align:top}}
th{{background:#172433;color:#e7c17c;position:sticky;top:0}}
tr:nth-child(even) td{{background:#111a25}}
.legend span{{display:inline-block;padding:2px 8px;border-radius:4px;margin-right:8px;font-size:.82em}}
.summary{{background:#172433;border:1px solid #304459;border-radius:10px;padding:14px 18px;margin:14px 0}}
code{{background:#172433;padding:1px 5px;border-radius:4px;color:#9ed6ad}}
</style></head><body>
<h1>LEVERAGE: CINDER CITY — Master Roadmap Status</h1>
<div class="sub">D'YOUNGS GAMES · V10.3 execution control · generated {NOW}</div>
<div class="summary">
<b>Branch:</b> <code>{BRANCH}</code> &nbsp; <b>HEAD:</b> <code>{HEAD_SHORT}</code> ({HEAD[:12]})<br>
<b>Governing:</b> V10 + V10.1 (canon) · V10.2 (research, Addendum B) · V10.3 (this roadmap). No canon replaced.<br>
<b>iOS route:</b> <span style="background:#f28b83;padding:2px 8px;border-radius:4px"><b>BLOCKED_EXTERNAL</b></span>
— host is Linux, no macOS/Xcode/devices. Spec permits marking signed export BLOCKED; IPA not fabricated.<br>
<b>Milestone counts:</b> { " · ".join(f"{k}={v}" for k,v in sorted(counts.items())) }
</div>
<div class="legend">""" + "".join(f'<span style="background:{c}">{s}</span>' for s,c in status_color.items()) + "</div>"
html += "<table><tr><th>Phase</th><th>ID</th><th>Milestone</th><th>Status</th><th>Evidence</th><th>Next / Blocker</th><th>Commit</th></tr>"
html += "".join(rows_html) + "</table></body></html>"
open(f"{OUT}/MASTER_ROADMAP_STATUS.html","w").write(html)

# ---- CHECKPOINT.md ----
cp = f"""# Production Checkpoint — LEVERAGE: CINDER CITY
**Saved:** {NOW}

## Git state (preserved, not reset)
- Branch: `{BRANCH}`
- HEAD: `{HEAD}` (`{HEAD_SHORT}`)
- Working tree: clean at checkpoint, then this turn's edits applied (ScreenshotGrabber fix + roadmap files)
- Prior verified commit: `e783b63` "LEVERAGE: CINDER CITY — V10 vertical slice"

## Where execution stopped
- **Phase:** P03 (Production pipeline & technical foundation) — now substantially complete
- **Completed this batch:** P03-M3 (Logger) + P03-M7 (regression harness, 9/9 PASS)
- **Resume point:** next earliest unblocked milestone is **P01-M1** (external resource research)
  then **P05-M1** (acquire rigged character to replace capsule). P03-M5 (audio) stays BLOCKED_EXTERNAL.

## What is complete (evidence-backed)
- Toolchain: Godot 4.3 + Blender 4.2.10 LTS proven under Xvfb :99 (version gaps disclosed)
- P03-M1 clean import (re-verified: 0 errors)
- P03-M2 Blender→GLB pipeline (ashfield_cell.glb, 31 nodes)
- P03-M3 Logger autoload (severity + rotating file, confirmed in run log)
- P03-M4 save architecture (atomic commit + migration)
- P03-M6 touch input architecture
- P03-M7 automated regression suite (9/9 PASS, JUnit XML, zero errors)
- P10-M1 opening sequence (Boot.tscn, screenshots auto_00-09)
- P11-M01 M01 The Empty Room (objective graph + validator + interactables)
- 10 autoload services, M01 mission data, honest REQUIREMENT_LEDGER.csv

## What is partial
- P04 art direction (Ashfield only)
- P05 Marcus (locomotion logic yes; no rigged mesh)
- P07-ASH Ashfield (1 cell, not full district; M02-M08 missing)
- P08 core systems (services exist; enemy AI/vehicles/inventory missing)
- P10 cinematic (works but <30s, no music/dialogue VO)
- P17 UI (HUD+touch yes; menus/map/inventory missing)

## What is BLOCKED (external, per V10.3 §20 / spec honesty clauses)
- P03-M5 audio buses — no audio device
- P16 audio/music/voice completion — no audio device
- P19-M1 iOS signed export — no macOS/Xcode (spec: BLOCKED permitted, IPA not fabricated)
- P19-M2 Xogot playtest — no iPhone device
- P19-M3 Instruments profiling — no Mac (spec: use runtime telemetry fallback)

## Next executable task
**P01-M1 → P05-M1:** research and acquire a CC0/permissive rigged human character GLB
(Mixamo or CC0 alternative), retarget locomotion, replace the Player capsule mesh.
This is unblocked and is the foundation for P05 (characters), P08 (enemy AI) and every
mission's encounter design. Audio (P03-M5/P16) and iOS (P19) remain BLOCKED_EXTERNAL.

## Do-not-do list (V10.3 §1)
No destructive reset. No fabricated PASS. No IPA. No Instruments fabrication. No silent scope reduction.
"""
open(f"{ROOT}/production/CHECKPOINT.md","w").write(cp)

print("WROTE:")
for p in [f"{OUT}/MASTER_ROADMAP_STATUS.json", f"{OUT}/MASTER_ROADMAP_STATUS.html", f"{ROOT}/production/CHECKPOINT.md"]:
    print(f"  {p}  ({os.path.getsize(p)} bytes)")
print("\nStatus counts:", counts)
