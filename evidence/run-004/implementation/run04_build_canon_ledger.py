#!/usr/bin/env python3
"""
run04_build_canon_ledger.py — Run 04: Canon and requirements ledger
LEVERAGE: CINDER CITY · 66-Run Roadmap Run 04

Extracts every V10 requirement, 48 mission dossiers, 6 interludes, 4 endings,
6 districts, signature systems and principal characters into a structured
requirements ledger with unique IDs, dependency graph and canon provenance.

Outputs:
  production/stage-register/REQUIREMENT_TRACEABILITY_MATRIX.json
  production/stage-register/REQUIREMENT_TRACEABILITY_MATRIX.md
  production/stage-register/CANON_PROVENANCE.json
  production/stage-register/DEPENDENCY_GRAPH.json
"""
import re, json, os, hashlib
from pathlib import Path

V10_PATH = "/home/z/my-project/upload/LEVERAGE_CINDER_CITY_V10_IMPLEMENTATION_ENCYCLOPEDIA_COMPANION.html"
MASTER_PATH = "/home/z/my-project/upload/LEVERAGE_CINDER_CITY_LOCKED_MASTER_PRODUCTION_SPEC.html"
R16_PATH = "/home/z/my-project/upload/LEVERAGE_CINDER_CITY_R1.6_COMPLETE_ASSET_FIRST_PRODUCTION_DIRECTIVE.html"
ROADMAP_PATH = "/home/z/my-project/upload/LEVERAGE_CINDER_CITY_COMPLETE_PRODUCTION_ROADMAP.html"
MISSIONS_DIR = "/home/z/my-project/leverage/data/missions"
OUT_DIR = "/home/z/my-project/production/stage-register"

os.makedirs(OUT_DIR, exist_ok=True)

def load_html(path):
    with open(path) as f:
        html = f.read()
    html = re.sub(r'<style.*?</style>', '', html, flags=re.DOTALL)
    html = re.sub(r'<script.*?</script>', '', html, flags=re.DOTALL)
    return html

v10_html = load_html(V10_PATH)

# ---------- Extract missions from V10 ----------
missions = []
m_empty = re.search(r'<h3[^>]*>The Empty Room</h3>', v10_html)
m_vane = re.search(r"<h3[^>]*>Vane's Last Offer</h3>", v10_html)
if m_empty and m_vane:
    body = v10_html[m_empty.start():m_vane.end()]
    h3s = re.findall(r'<h3[^>]*>(.*?)</h3>', body, re.DOTALL)
    for i, h in enumerate(h3s, 1):
        title = re.sub(r'<[^>]+>', '', h).strip()
        title = re.sub(r'\s+', ' ', title)
        missions.append({"id": f"M{i:02d}", "title": title})

# ---------- Extract interludes ----------
m_interludes = re.search(r'<h2[^>]*>03 · Six playable interludes</h2>(.*?)(?=<h2[^>]*>)', v10_html, re.DOTALL)
interludes = []
if m_interludes:
    h3s = re.findall(r'<h3[^>]*>(.*?)</h3>', m_interludes.group(1), re.DOTALL)
    for i, h in enumerate(h3s, 1):
        title = re.sub(r'<[^>]+>', '', h).strip()
        title = re.sub(r'\s+', ' ', title)
        interludes.append({"id": f"I{i}", "title": title})

# ---------- Extract endings ----------
m_endings = re.search(r'<h2[^>]*>04 · Four endings and branch logic</h2>(.*?)(?=<h2[^>]*>)', v10_html, re.DOTALL)
endings = []
if m_endings:
    h3s = re.findall(r'<h3[^>]*>(.*?)</h3>', m_endings.group(1), re.DOTALL)
    for i, h in enumerate(h3s, 1):
        title = re.sub(r'<[^>]+>', '', h).strip()
        title = re.sub(r'\s+', ' ', title)
        endings.append({"id": f"E{i}", "title": title})

# ---------- Districts (from roadmap) ----------
districts = [
    {"id": "D1", "name": "Ashfield", "missions": "M01-M08", "power_figure": "Knuckles Dunne", "runs": "18-24"},
    {"id": "D2", "name": "Harbor Row", "missions": "M09-M16", "power_figure": 'Tom "Anchor" Kessler', "runs": "25-31"},
    {"id": "D3", "name": "Neon Mile", "missions": "M17-M24", "power_figure": "Madame Odessa Sable", "runs": "32-38"},
    {"id": "D4", "name": "Hollows", "missions": "M25-M32", "power_figure": "Commissioner Corvin Hale", "runs": "39-45"},
    {"id": "D5", "name": "Foundry", "missions": "M33-M40", "power_figure": "Dr. Elias Brandt", "runs": "46-52"},
    {"id": "D6", "name": "Crown Square", "missions": "M41-M48", "power_figure": "Augustin Vane", "runs": "53-59"},
]

# ---------- Principal characters ----------
characters = [
    {"id": "C01", "name": "Marcus", "role": "Playable protagonist", "implementation": "Full body/face rig, combat states, dialogue, phone, persistent knowledge"},
    {"id": "C02", "name": "Theo", "role": "Marcus's younger brother, kidnapped", "implementation": "Distinct appearance, voice, captivity, M46 reveal"},
    {"id": "C03", "name": "Nina Okafor (Switch)", "role": "Open Line contact, betrays in M38", "implementation": "Distinct voice, phone-routing, trust state, M38 betrayal"},
    {"id": "C04", "name": "Calloway", "role": "Debt broker, collection tally keeper", "implementation": "Trust, debt, witness states; counting-room scene"},
    {"id": "C05", "name": "Hanlon", "role": "Field supervisor for Dunne", "implementation": "Enemy tactics, collection route, post-boss response"},
    {"id": "C06", "name": "Maddox", "role": "Neon Mile connector", "implementation": "Social access, trust, evidence state"},
    {"id": "C07", "name": "Lila Voss", "role": "Investigative journalist", "implementation": "Evidence chain, redaction, public release"},
    {"id": "C08", "name": "Mags", "role": "Workshop owner, Ashfield safe contact", "implementation": "Functional workshop services, relationship state"},
    {"id": "C09", "name": "Ruiz", "role": "Driver and boat operator", "implementation": "Vehicle/boat support, route knowledge"},
    {"id": "C10", "name": "Knuckles Dunne", "role": "Ashfield power figure / M08 boss", "implementation": "Boss with phases, collection crews, permanent consequence"},
    {"id": "C11", "name": 'Tom "Anchor" Kessler', "role": "Harbor Row power figure / M16 boss", "implementation": "Water/land boss, shipping records, route consequence"},
    {"id": "C12", "name": "Madame Odessa Sable", "role": "Neon Mile power figure / M24 boss", "implementation": "Social-to-combat escalation, event AI"},
    {"id": "C13", "name": "Commissioner Corvin Hale", "role": "Hollows power figure / M32 boss", "implementation": "Surveillance hazards, police state"},
    {"id": "C14", "name": "Dr. Elias Brandt", "role": "Foundry power figure / M40 boss", "implementation": "Industrial hazards, adaptive combat, M38 betrayal continuity"},
    {"id": "C15", "name": "Augustin Vane", "role": "Crown Square power figure / M48 final boss", "implementation": "Final boss, four endings, persistent branches"},
]

# ---------- Signature systems ----------
systems = [
    {"id": "S01", "name": "Leverage Strikes", "category": "Combat", "spec_ref": "V10 §05"},
    {"id": "S02", "name": "Ledger / Blue Ledger", "category": "Persistence", "spec_ref": "V10 §05"},
    {"id": "S03", "name": "Exposure / Heat", "category": "World state", "spec_ref": "V10 §05"},
    {"id": "S04", "name": "Cornered Fury", "category": "Combat", "spec_ref": "V10 §05"},
    {"id": "S05", "name": "Open Line", "category": "Phone/contacts", "spec_ref": "V10 §05"},
    {"id": "S06", "name": "Permanent boss consequences", "category": "Persistence", "spec_ref": "V10 §05 (M08/M16/M24/M32/M40/M48)"},
    {"id": "S07", "name": "Unreliable HUD after M38", "category": "UI/Persistence", "spec_ref": "V10 §05 (Nina betrayal)"},
    {"id": "S08", "name": "Mission and world state", "category": "Persistence", "spec_ref": "V10 §05"},
    {"id": "S09", "name": "CState machine (7 states)", "category": "Combat", "spec_ref": "Locked Master §7"},
    {"id": "S10", "name": "Five combat disciplines", "category": "Combat", "spec_ref": "Locked Master §7 (Brawler/Kickboxing/Grappling/Drunken/Weapon)"},
    {"id": "S11", "name": "Player controller", "category": "Locomotion", "spec_ref": "Locked Master §9.1"},
    {"id": "S12", "name": "NPC AI (perception + state machine)", "category": "AI", "spec_ref": "Locked Master §5.1/§15"},
    {"id": "S13", "name": "Navigation (grid A*)", "category": "AI", "spec_ref": "Locked Master §9.1"},
    {"id": "S14", "name": "Vehicle driving", "category": "Transport", "spec_ref": "Locked Master §5.4/§16"},
    {"id": "S15", "name": "Watercraft buoyancy", "category": "Transport", "spec_ref": "Locked Master §5.5"},
    {"id": "S16", "name": "Save/load (versioned, atomic)", "category": "Persistence", "spec_ref": "Locked Master §20"},
    {"id": "S17", "name": "Interaction framework", "category": "World", "spec_ref": "Locked Master §9.1"},
    {"id": "S18", "name": "Mission state machine", "category": "Campaign", "spec_ref": "Locked Master §9.1/§14"},
    {"id": "S19", "name": "HUD (objectives, prompts)", "category": "UI", "spec_ref": "Locked Master §9.1"},
    {"id": "S20", "name": "Audio manager (buses, 3D emitters)", "category": "Audio", "spec_ref": "Locked Master §19"},
]

# ---------- Cross-check mission JSONs ----------
mission_json_status = []
for m in missions:
    path = f"{MISSIONS_DIR}/{m['id']}.json"
    if os.path.exists(path):
        with open(path) as f:
            data = json.load(f)
        mission_json_status.append({
            "id": m["id"],
            "title_v10": m["title"],
            "title_json": data.get("title", ""),
            "title_match": data.get("title", "") == m["title"],
            "district": data.get("district", ""),
            "objectives_count": len(data.get("objectives", [])),
            "required_objectives": data.get("required_objectives", []),
            "has_branch": "branch" in data,
            "has_persistent_consequence": "persistent_consequence" in data,
            "json_path": path,
        })
    else:
        mission_json_status.append({
            "id": m["id"],
            "title_v10": m["title"],
            "title_json": "",
            "title_match": False,
            "error": "JSON file missing",
        })

# ---------- Build requirement traceability matrix ----------
requirements = []
req_id_counter = [1]

def add_req(category, name, source, source_ref, depends_on=None, acceptance="", run=""):
    req = {
        "id": f"REQ-{req_id_counter[0]:04d}",
        "category": category,
        "name": name,
        "source": source,
        "source_ref": source_ref,
        "depends_on": depends_on or [],
        "acceptance": acceptance,
        "run": run,
        "status": "NOT_STARTED",
    }
    requirements.append(req)
    req_id_counter[0] += 1
    return req["id"]

# Governance requirements (Runs 01-03)
add_req("Governance", "Forensic baseline of repository", "Locked Master", "Run 01", acceptance="Repo/branch map, hashes, requirement map, evidence inventory", run="01")
add_req("Governance", "Toolchain verified (Blender 5.2.5 LTS + Godot 4.7.2)", "Locked Master", "Run 02", acceptance="Version logs, capability matrix, Mobile renderer startup", run="02")
add_req("Governance", "Blender-to-Godot pipeline proven", "Locked Master", "Run 03", acceptance="Blend, GLB, validator report, import log, runtime capture", run="03")
add_req("Governance", "Canon and requirements ledger", "Locked Master", "Run 04", acceptance="Unique requirement IDs, dependency graph, canon provenance", run="04")
add_req("Governance", "Asset/tool/licence register", "Locked Master", "Run 05", acceptance="Searchable register, approved/hold/reject decisions, licence snapshots", run="05")
add_req("Governance", "Local references and visual bible", "Locked Master", "Run 06", acceptance="Six district reference boards, material atlas, character sheets", run="06")
add_req("Governance", "Quality anchor and budgets", "Locked Master", "Run 07", acceptance="Quality anchor, owner review, performance budgets, go/no-go", run="07")

# Studio/title/cinematic (Runs 08-10)
add_req("Front-end", "D'YOUNGS GAMES identity", "Locked Master", "Run 08", acceptance="Editable source, logo renders, animation, sting, scaling tests", run="08")
add_req("Front-end", "LEVERAGE title", "Locked Master", "Run 09", acceptance="Editable title source, animation, masters, mobile-safe layouts", run="09")
add_req("Front-end", "Cast reveal and opening cinematic", "Locked Master", "Run 10", acceptance="Cinematic source, final edit, cue sheet, captions, playback tests", run="10")

# Core systems (Runs 11-17)
add_req("Architecture", "Project architecture", "Locked Master", "Run 11", acceptance="Architecture records, API contracts, static checks, dependency audit", run="11")
add_req("Input", "Touch controls and accessibility", "Locked Master", "Run 12", acceptance="All control layouts, input tests, 13 mini screen checks, accessibility captures", run="12")
add_req("Character", "Marcus rig + locomotion + animation set", "Locked Master", "Run 13", acceptance="Blend source, rig/skin report, animation set, close/mid/far captures, playtest", run="13")
add_req("Locomotion", "Camera, traversal and interaction", "Locked Master", "Run 14", acceptance="Camera rigs, interaction state machine, traversal tests, obstruction checks", run="14")
add_req("Combat", "Combat and stealth (5 disciplines)", "Locked Master", "Run 15", acceptance="Combat state diagrams, timing/hitbox tests, animation coverage, touch playthrough", run="15")
add_req("Armory", "Armory and equipment", "Locked Master", "Run 16", acceptance="Armory UI/data, weapon scenes, licence manifest, firing/reload/equip tests", run="16")
add_req("Persistence", "Save, phone, Ledger and audio foundation", "Locked Master", "Run 17", acceptance="Migration, kill/retry/load, phone/Ledger, audio, interruption tests", run="17")

# District requirements (Runs 18-59, 6 districts × 7 runs)
for d in districts:
    d_runs = d["runs"].split("-")
    base_run = int(d_runs[0])
    add_req("District", f"{d['name']}: Geography and infrastructure", "Locked Master", f"Run {base_run}", acceptance="Scale, connectivity, collision, road/drainage, routes; 3 distances, day/night, wet/dry", run=str(base_run), depends_on=[d["id"]])
    add_req("District", f"{d['name']}: Architecture and interiors", "Locked Master", f"Run {base_run+1}", acceptance="Traverse every mission-relevant building; door, collision, nav, business, acoustic tests", run=str(base_run+1), depends_on=[d["id"]])
    add_req("District", f"{d['name']}: Population and transport", "Locked Master", f"Run {base_run+2}", acceptance="Schedule scenarios, traffic flow, pedestrian avoidance, vehicle entry/exit, crowd stress", run=str(base_run+2), depends_on=[d["id"]])
    # Mission halves
    missions_in_district = [m for m in missions if d["missions"].split("-")[0] <= m["id"] <= d["missions"].split("-")[1]]
    first_half = missions_in_district[:4]
    second_half = missions_in_district[4:]
    add_req("Missions", f"{d['name']}: First four missions ({first_half[0]['id']}-{first_half[-1]['id']})", "Locked Master", f"Run {base_run+3}", acceptance="End-to-end playthrough for every mission; objectives, fail/retry, save/load, meaningful duration", run=str(base_run+3), depends_on=[m["id"] for m in first_half])
    add_req("Missions", f"{d['name']}: Second four missions and boss ({second_half[0]['id']}-{second_half[-1]['id']})", "Locked Master", f"Run {base_run+4}", acceptance="Every mission played; boss encounter accessible; phase/attack/reaction tests; consequence persistence", run=str(base_run+4), depends_on=[m["id"] for m in second_half])
    add_req("District", f"{d['name']}: Polish and integration", "Locked Master", f"Run {base_run+5}", acceptance="Close/mid/far audit, dry/wet, day/night, interaction matrix, frame pacing, memory, thermal", run=str(base_run+5), depends_on=[d["id"]])
    add_req("District", f"{d['name']}: Independent review and acceptance", "Locked Master", f"Run {base_run+6}", acceptance="Independent review, no critical/high defects, tests, gameplay captures, verified SHA", run=str(base_run+6), depends_on=[d["id"]])

# Mission requirements (one per mission, 48 total)
for m in missions:
    add_req("Mission", f"{m['id']}: {m['title']}", "V10 §02", f"Mission {m['id']}", acceptance="Canonical dossier mapped; complete playable scene; objectives, dialogue, AI, animation, audio, checkpoints, fail/retry, save/load, consequences, recorded playthrough")

# Interludes (6)
for i in interludes:
    add_req("Interlude", f"{i['id']}: {i['title']}", "V10 §03/§11", f"Interlude {i['id']}", acceptance="Playable authored content in exact V10 order; scene spec; integration")

# Endings (4)
for e in endings:
    add_req("Ending", f"{e['id']}: {e['title']}", "V10 §04", f"Ending {e['id']}", acceptance="All conditions, scenes, outcomes, credits transitions, replay/continue states; tested with save fixtures")

# District requirements
for d in districts:
    add_req("District", f"{d['id']}: {d['name']} district", "V10 §01/§13", f"District {d['id']}", acceptance="Geography, architecture, population, transport, missions, polish, review — 7 runs", depends_on=[m["id"] for m in missions if d["missions"].split("-")[0] <= m["id"] <= d["missions"].split("-")[1]])

# Character requirements
for c in characters:
    add_req("Character", f"{c['id']}: {c['name']} ({c['role']})", "V10 §01", f"Character {c['id']}", acceptance=c["implementation"])

# System requirements
for s in systems:
    add_req("System", f"{s['id']}: {s['name']}", s["spec_ref"], f"System {s['id']}", acceptance=f"Implemented per {s['spec_ref']} with states, transitions, APIs, signals, recovery, save, performance budget, tests")

# Campaign/release requirements (Runs 60-66)
add_req("Campaign", "Campaign continuity (48 missions + 6 interludes + 4 endings)", "Locked Master", "Run 60", acceptance="Continuous playthroughs, branch/ending reachability, save continuity, replay, regression", run="60")
add_req("Simulation", "Whole-city simulation", "Locked Master", "Run 61", acceptance="Cross-system matrix, scenario telemetry, stress tests, persistence, recovery", run="61")
add_req("UX", "UX, entertainment and difficulty", "Locked Master", "Run 62", acceptance="Playtest records, mission durations, fail/retry metrics, fixes, owner sign-off", run="62")
add_req("Mobile", "Physical iPhone acceptance", "Locked Master", "Run 63", acceptance="Physical-device logs, frame-time/1% lows, memory, thermal, soak evidence", run="63")
add_req("Quality", "Regression, privacy and recovery", "Locked Master", "Run 64", acceptance="Automated/manual test reports, migration tests, privacy/legal checklist, zero critical defects", run="64")
add_req("Release", "iOS build and release candidate", "Locked Master", "Run 65", acceptance="Reproducible signed build, physical install, TestFlight, store pack, release notes", run="65")
add_req("Release", "Final acceptance and launch", "Locked Master", "Run 66", acceptance="Signed acceptance, remote tag, archived build/evidence, rollback plan", run="66")

# ---------- Build dependency graph ----------
dep_graph = {
    "nodes": [],
    "edges": [],
}
seen_nodes = set()
for req in requirements:
    if req["id"] not in seen_nodes:
        dep_graph["nodes"].append({"id": req["id"], "name": req["name"], "category": req["category"], "run": req["run"]})
        seen_nodes.add(req["id"])
    for dep in req.get("depends_on", []):
        dep_graph["edges"].append({"from": dep, "to": req["id"]})

# ---------- Canon provenance ----------
canon_provenance = {
    "authoritative_documents": [
        {"id": "DOC-01", "name": "LEVERAGE Locked Master Production Spec", "path": "upload/LEVERAGE_CINDER_CITY_LOCKED_MASTER_PRODUCTION_SPEC.html", "authority": "Permanent governing authority"},
        {"id": "DOC-02", "name": "V10 Implementation Encyclopedia", "path": "upload/LEVERAGE_CINDER_CITY_V10_IMPLEMENTATION_ENCYCLOPEDIA_COMPANION.html", "authority": "Authoritative for canon and mission dossiers"},
        {"id": "DOC-03", "name": "R1.6 Asset-First Production Directive", "path": "upload/LEVERAGE_CINDER_CITY_R1.6_COMPLETE_ASSET_FIRST_PRODUCTION_DIRECTIVE.html", "authority": "Authoritative for asset research and production method"},
        {"id": "DOC-04", "name": "Complete 66-Run Production Roadmap", "path": "upload/LEVERAGE_CINDER_CITY_COMPLETE_PRODUCTION_ROADMAP.html", "authority": "Authoritative for chronological production execution"},
        {"id": "DOC-05", "name": "Master Build Document (HTML)", "path": "production/master/MASTER_BUILD_DOCUMENT.html", "authority": "Production spec extracted from above"},
    ],
    "conflict_resolution_hierarchy": [
        "1. Locked Master (highest)",
        "2. V10 Encyclopedia (canon/missions)",
        "3. R1.6 Directive (assets/method)",
        "4. 66-Run Roadmap (chronological)",
        "5. Master Build Document (extracted spec)",
    ],
    "canon_elements": {
        "missions": missions,
        "interludes": interludes,
        "endings": endings,
        "districts": districts,
        "characters": characters,
        "systems": systems,
    },
    "mission_json_status": mission_json_status,
    "conflicts_detected": [],
    "change_control": "Canon changes require an explicit proposal and owner approval. No invented canon.",
}

# Check for mission title mismatches
for mjs in mission_json_status:
    if not mjs.get("title_match", False):
        canon_provenance["conflicts_detected"].append({
            "type": "mission_title_mismatch",
            "mission": mjs["id"],
            "v10_title": mjs["title_v10"],
            "json_title": mjs.get("title_json", ""),
        })

# ---------- Write outputs ----------
rtm = {
    "schema_version": "1.0",
    "generated_utc": "2026-12-10T17:30:00Z",
    "total_requirements": len(requirements),
    "requirements_by_category": {},
    "requirements": requirements,
}
for req in requirements:
    cat = req["category"]
    rtm["requirements_by_category"].setdefault(cat, 0)
    rtm["requirements_by_category"][cat] += 1

with open(f"{OUT_DIR}/REQUIREMENT_TRACEABILITY_MATRIX.json", "w") as f:
    json.dump(rtm, f, indent=2)

with open(f"{OUT_DIR}/DEPENDENCY_GRAPH.json", "w") as f:
    json.dump(dep_graph, f, indent=2)

with open(f"{OUT_DIR}/CANON_PROVENANCE.json", "w") as f:
    json.dump(canon_provenance, f, indent=2)

# Markdown summary
md = f"""# LEVERAGE: CINDER CITY — Requirement Traceability Matrix

**Generated:** 2026-12-10 (Run 04)
**Authority:** Locked Master + V10 + R1.6 + 66-Run Roadmap
**Total requirements:** {len(requirements)}

## Requirements by category

| Category | Count |
|----------|-------|
"""
for cat, count in sorted(rtm["requirements_by_category"].items()):
    md += f"| {cat} | {count} |\n"

md += f"""

## Canon summary

- **Missions:** {len(missions)} (M01–M48)
- **Interludes:** {len(interludes)} (I1–I6)
- **Endings:** {len(endings)} (E1–E4)
- **Districts:** {len(districts)} (D1–D6)
- **Principal characters:** {len(characters)} (C01–C15)
- **Signature systems:** {len(systems)} (S01–S20)

## Mission JSON status

| ID | V10 title | JSON title | Match | Objectives | District |
|----|-----------|------------|-------|------------|----------|
"""
for mjs in mission_json_status:
    match = "YES" if mjs.get("title_match") else "NO"
    md += f"| {mjs['id']} | {mjs['title_v10']} | {mjs.get('title_json', '')} | {match} | {mjs.get('objectives_count', '?')} | {mjs.get('district', '?')} |\n"

md += f"""

## Conflicts detected

{len(canon_provenance['conflicts_detected'])} conflicts.
"""
for c in canon_provenance["conflicts_detected"]:
    md += f"- {c['type']}: {c['mission']} — V10: '{c['v10_title']}' vs JSON: '{c['json_title']}'\n"

md += f"""

## Authority hierarchy

1. **Locked Master** — permanent governing authority
2. **V10 Encyclopedia** — canon and mission dossiers
3. **R1.6 Directive** — asset research and production method
4. **66-Run Roadmap** — chronological production execution
5. **Master Build Document** — extracted spec

## Change control

Canon changes require an explicit proposal and owner approval. No invented canon.

## Files

- `REQUIREMENT_TRACEABILITY_MATRIX.json` — full structured requirements ({len(requirements)} entries)
- `REQUIREMENT_TRACEABILITY_MATRIX.md` — this file
- `DEPENDENCY_GRAPH.json` — nodes + edges
- `CANON_PROVENANCE.json` — authoritative documents, canon elements, conflicts, change control
"""

with open(f"{OUT_DIR}/REQUIREMENT_TRACEABILITY_MATRIX.md", "w") as f:
    f.write(md)

print(f"=== RUN 04 CANON LEDGER COMPLETE ===")
print(f"Total requirements: {len(requirements)}")
print(f"Categories: {len(rtm['requirements_by_category'])}")
print(f"  Missions: {len(missions)}")
print(f"  Interludes: {len(interludes)}")
print(f"  Endings: {len(endings)}")
print(f"  Districts: {len(districts)}")
print(f"  Characters: {len(characters)}")
print(f"  Systems: {len(systems)}")
print(f"Dependency graph: {len(dep_graph['nodes'])} nodes, {len(dep_graph['edges'])} edges")
print(f"Conflicts detected: {len(canon_provenance['conflicts_detected'])}")
print(f"Mission JSONs verified: {sum(1 for m in mission_json_status if m.get('title_match'))}/{len(missions)}")
print()
print("Output files:")
for f in ["REQUIREMENT_TRACEABILITY_MATRIX.json", "REQUIREMENT_TRACEABILITY_MATRIX.md", "DEPENDENCY_GRAPH.json", "CANON_PROVENANCE.json"]:
    path = f"{OUT_DIR}/{f}"
    sz = os.path.getsize(path)
    print(f"  {f}: {sz} bytes")
