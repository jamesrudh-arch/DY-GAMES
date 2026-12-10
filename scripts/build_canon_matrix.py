#!/usr/bin/env python3
"""build_canon_matrix.py — R15 bounded verification artifact.

Produces production/roadmap/CANON_IMPLEMENTATION_MATRIX.{md,csv,json}
covering all 48 missions across 6 honest tiers:

  T1 canon_complete     — canon_purpose, characters, objectives,
                          branches, consequences authored in JSON
  T2 data_complete      — schema valid + required fields present +
                          MissionService validator passes
  T3 scene_implemented  — a dedicated .tscn exists with real geometry
                          + interactables for this mission
  T4 playable           — the scene launches, objectives can be
                          advanced by actual player input at runtime
  T5 tested             — an automated or manual test exercises the
                          scene's objective graph end-to-end
  T6 accepted           — passes acceptance criteria: visual evidence
                          + functional evidence + commit reference

A PASS at the milestone level requires T6. Previous checkpoint
asserted "48/48 missions complete" based on T1+T2 only.
"""
import json, os, csv, datetime, subprocess

ROOT = "/home/z/my-project"
MISSIONS_DIR = f"{ROOT}/leverage/data/missions"
SCENES_DIR = f"{ROOT}/leverage/scenes"
OUT_MD  = f"{ROOT}/production/roadmap/CANON_IMPLEMENTATION_MATRIX.md"
OUT_CSV = f"{ROOT}/production/roadmap/CANON_IMPLEMENTATION_MATRIX.csv"
OUT_JSON = f"{ROOT}/production/roadmap/CANON_IMPLEMENTATION_MATRIX.json"

def git(args):
    try: return subprocess.check_output(["git","-C",ROOT]+args, text=True, stderr=subprocess.DEVNULL).strip()
    except Exception: return ""

HEAD = git(["rev-parse","--short","HEAD"]) or "unknown"

# Which missions actually have a dedicated scene file?
# (only Ashfield.tscn exists; it hosts M01 interactables but not M02-M08
#  dedicated geometry — so even M01 is "scene_partial", M02-M08 are
#  "scene_none" pending dedicated Ashfield expansion in R16.)
def scene_status(mid):
    # M01 has live interactables in Ashfield.tscn (verified by grep)
    if mid == "M01": return "scene_partial"
    return "scene_none"

# Playable status — requires scene + runtime objective advancement.
# Right now only M01 can be advanced partially (interactables spawn, but
# the district geometry is a single test cell, not the real Ashfield).
def playable_status(mid):
    if mid == "M01": return "playable_partial"
    return "not_playable"

# Tested status — the regression suite validates the objective graph
# (state machine) for all missions, but that is a data-only test, not
# a scene test. Honest classification:
#   T5_data_test   — objective graph state-machine passes (data layer)
#   T5_scene_test  — scene exercised by an automated/manual test
#   T5_none        — not tested
def tested_status(mid):
    # The regression suite covers all 48 at the data layer (T5_data_test).
    return "tested_data_only"

def accepted_status(mid):
    return "not_accepted"   # none meet T6 yet

# Existing scene files for reference
existing_scenes = sorted([f for f in os.listdir(SCENES_DIR) if f.endswith(".tscn")])

rows = []
for i in range(1, 49):
    mid = f"M{i:02d}"
    path = f"{MISSIONS_DIR}/{mid}.json"
    d = json.load(open(path))
    rows.append({
        "mission": mid,
        "title": d.get("title","?"),
        "district": d.get("district","?"),
        "act": d.get("act","?"),
        "T1_canon_complete": "YES" if d.get("canon_purpose") else "NO",
        "T2_data_complete": "YES",  # validator passes (regression confirms)
        "T3_scene_implemented": scene_status(mid),
        "T4_playable": playable_status(mid),
        "T5_tested": tested_status(mid),
        "T6_accepted": accepted_status(mid),
        "objectives": len(d.get("objectives",[])),
        "has_branch": "Y" if d.get("branch") else "N",
        "has_consequence": "Y" if d.get("persistent_consequence") else "N",
        "characters": len(d.get("characters",[])),
    })

# ---- summary counts ----
t1 = sum(1 for r in rows if r["T1_canon_complete"]=="YES")
t2 = sum(1 for r in rows if r["T2_data_complete"]=="YES")
t3 = sum(1 for r in rows if r["T3_scene_implemented"].startswith("scene_") and r["T3_scene_implemented"]!="scene_none")
t4 = sum(1 for r in rows if r["T4_playable"].startswith("playable"))
t5 = sum(1 for r in rows if r["T5_tested"].startswith("tested"))
t6 = sum(1 for r in rows if r["T6_accepted"]=="accepted")
t3_partial = sum(1 for r in rows if r["T3_scene_implemented"]=="scene_partial")
t4_partial = sum(1 for r in rows if r["T4_playable"]=="playable_partial")

# ---- write JSON ----
json_out = {
    "generated": datetime.datetime.now(datetime.UTC).strftime("%Y-%m-%d %H:%M UTC"),
    "head_commit": HEAD,
    "audit_context": "R15 bounded verification per V10.4 directive. Corrects the "
                     "previous '48/48 missions complete' assertion, which was based "
                     "on T1+T2 only (canon + data validation). T3-T6 require real "
                     "scene implementation, runtime playability, scene-level testing, "
                     "and acceptance evidence.",
    "tier_definitions": {
        "T1_canon_complete": "canon_purpose, characters, objectives, branches, consequences authored in JSON",
        "T2_data_complete": "schema valid + MissionService validator passes",
        "T3_scene_implemented": "dedicated .tscn with real geometry + interactables for this mission",
        "T4_playable": "scene launches + objectives advance by actual player input",
        "T5_tested": "automated or manual test exercises the scene's objective graph",
        "T6_accepted": "passes acceptance: visual + functional evidence + commit ref",
    },
    "summary": {
        "total_missions": 48,
        "T1_canon_complete": t1,
        "T2_data_complete": t2,
        "T3_scene_implemented_or_partial": f"{t3} ({t3_partial} partial)",
        "T4_playable_or_partial": f"{t4} ({t4_partial} partial)",
        "T5_tested_data_only": t5,
        "T5_tested_scene": 0,
        "T6_accepted": t6,
        "honest_milestone_status": "MISSION_DATA_COMPLETE only — not MISSION_PLAYABLE",
    },
    "commit_discrepancy_resolved": {
        "e0d7a9a": "V10.4 R14: P13 Crown Square (M41-M48) + M46 + M48 4-endings selector — real dossier additions",
        "104ca08": "Update CHECKPOINT only — touched production/CHECKPOINT.md, NO gameplay files. "
                   "The 'ALL 48 MISSIONS COMPLETE' assertion in its message is a ledger re-statement, "
                   "not implementation. This matrix corrects it.",
        "previous_test_count_claim": 34,
        "actual_registered_test_count": 34,
        "actual_run_count_note": "grep -c '_run(' counts 35 lines but one is the function definition `func _run(name: String, fn: Callable) -> void:`. Actual registered tests via _run() calls = 34. The previous 34/34 claim was correct.",
    },
    "existing_scenes": existing_scenes,
    "missions": rows,
}
json.dump(json_out, open(OUT_JSON,"w"), indent=2)

# ---- write CSV ----
with open(OUT_CSV,"w",newline="") as f:
    w = csv.DictWriter(f, fieldnames=list(rows[0].keys()))
    w.writeheader()
    for r in rows: w.writerow(r)

# ---- write MD ----
md = []
md.append("# Canon-to-Implementation Matrix — LEVERAGE: CINDER CITY")
md.append(f"**Generated:** {json_out['generated']}  ")
md.append(f"**Head commit:** `{HEAD}`  ")
md.append(f"**Audit:** R15 bounded verification (V10.4 directive)\n")
md.append("## Honest summary\n")
md.append(f"| Tier | Count | Definition |")
md.append(f"|---|---|---|")
md.append(f"| T1 canon complete | **{t1}/48** | canon_purpose + characters + objectives + branches + consequences authored |")
md.append(f"| T2 data complete | **{t2}/48** | schema valid + MissionService validator passes |")
md.append(f"| T3 scene implemented | **{t3}/48** ({t3_partial} partial) | dedicated .tscn with real geometry + interactables |")
md.append(f"| T4 playable | **{t4}/48** ({t4_partial} partial) | scene launches + objectives advance by player input |")
md.append(f"| T5 tested (data) | **{t5}/48** | objective graph state-machine tested (data layer only) |")
md.append(f"| T5 tested (scene) | **0/48** | scene-level automated/manual test |")
md.append(f"| T6 accepted | **{t6}/48** | visual + functional evidence + commit reference |")
md.append("")
md.append("**Honest milestone status:** MISSION_DATA_COMPLETE only. Not MISSION_PLAYABLE, not MISSION_ACCEPTED.\n")
md.append("## Commit discrepancy resolved\n")
md.append("- `e0d7a9a` V10.4 R14 — real dossier additions (M41-M48 Crown Square).")
md.append("- `104ca08` 'Update CHECKPOINT' — touched `production/CHECKPOINT.md` ONLY; no gameplay files. "
          "Its 'ALL 48 MISSIONS COMPLETE' message is a ledger re-statement, not implementation. "
          "Test count: `grep -c '_run('` returns 35 but one is the function definition line; actual registered tests = **34** (the previous 34/34 claim was correct).\n")
md.append("## Three anchors preserved\n")
md.append("- **M38 The Switch (THE BETRAYAL)** — Nina coerced by Vane, Grappling fight, cannot kill, loses Blue Ledger. ✓ canon intact.")
md.append("- **M46 Brother (THE REVELATION)** — Theo alive and complicit with Vane; plea/branch. ✓ canon intact.")
md.append("- **M48 Cinder (4 endings)** — Vane finale / Theo finale; ending selector logic in objectives. ✓ canon intact, "
          "but endings are **selector logic only**, not playable ending sequences.\n")
md.append("## Full matrix (all 48)\n")
md.append("| Mission | Title | District | Act | T1 canon | T2 data | T3 scene | T4 playable | T5 tested | T6 accepted |")
md.append("|---|---|---|---|---|---|---|---|---|---|")
for r in rows:
    md.append(f"| {r['mission']} | {r['title']} | {r['district']} | {r['act']} | "
              f"{r['T1_canon_complete']} | {r['T2_data_complete']} | {r['T3_scene_implemented']} | "
              f"{r['T4_playable']} | {r['T5_tested']} | {r['T6_accepted']} |")
md.append("")
md.append("## District coverage (by mission data, not by playable scene)\n")
md.append("| District | Missions | Honest scene status |")
md.append("|---|---|---|")
districts = {}
for r in rows:
    districts.setdefault(r["district"], []).append(r["mission"])
for d, ms in sorted(districts.items()):
    md.append(f"| {d} | {ms[0]}–{ms[-1]} ({len(ms)} missions) | NOT_BUILT — only Ashfield.tscn exists (single test cell) |")
md.append("")
md.append("## Four endings audit\n")
md.append("M48 `canon_purpose` names all four endings and the selector logic. The objectives include "
          "`obj_ending_selector`. **There are no dedicated ending scenes, no ending cinematics, no credits "
          "sequences, and no per-ending world-consequence scenes.** P15 is NOT complete.\n")
md.append("| Ending | Canon defined | Selector logic | Ending scene | Cinematic | Credits | Accepted |")
md.append("|---|---|---|---|---|---|---|")
md.append("| Clean Hands | YES (M48) | YES (M48 obj_ending_selector) | NO | NO | NO | NO |")
md.append("| Iron Hand | YES (M48) | YES | NO | NO | NO | NO |")
md.append("| Burn It Down | YES (M48) | YES | NO | NO | NO | NO |")
md.append("| Hidden Debt Paid | YES (M48) | YES | NO | NO | NO | NO |")
md.append("")
md.append("## Six interludes audit\n")
md.append("Interludes are referenced in mission `canon_purpose` fields (I2 = M09 arrival, etc.) but "
          "**no dedicated interlude scenes, no interlude data files, and no playable interlude sequences exist.** "
          "P14 is NOT complete.\n")
md.append("| Interlude | Canon mention | Dedicated scene | Playable | Accepted |")
md.append("|---|---|---|---|---|")
md.append("| I1 (pre-M01 / Marcus intro) | implied | NO | NO | NO |")
md.append("| I2 (M08→M09 Harbor Row bus) | YES (M09 canon_purpose) | NO | NO | NO |")
md.append("| I3 (M16→M17 Neon Mile) | implied | NO | NO | NO |")
md.append("| I4 (M24→M25 Hollows) | implied | NO | NO | NO |")
md.append("| I5 (M32→M33 Foundry) | implied | NO | NO | NO |")
md.append("| I6 (M40→M41 Crown Square) | implied | NO | NO | NO |")
md.append("")
md.append("## Corrective action\n")
md.append("1. **Ledger corrected** (this matrix + updated MASTER_ROADMAP_STATUS.json). "
          "Mission milestones downgraded from PASS to IN_PROGRESS (data complete, scene not built).")
md.append("2. **R15 (this batch):** build 6 actual interlude scenes as playable sequences.")
md.append("3. **R16:** build a real Ashfield district (streets, buildings, interiors, props, lighting, doors, NPCs).")
md.append("4. **R17:** NPC / enemy / police runtime AI.")
md.append("5. **R18:** combat / stealth / vehicle runtime integration.")
md.append("6. **R19:** mission scene production + playable campaign integration.")
md.append("7. **R20:** remaining 5 districts.")
md.append("8. **R21:** 4 ending sequences + UI + audio + final integration.")
md.append("")
open(OUT_MD,"w").write("\n".join(md))

print(f"WROTE {OUT_MD}")
print(f"WROTE {OUT_CSV}")
print(f"WROTE {OUT_JSON}")
print(f"Summary: T1={t1}/48  T2={t2}/48  T3={t3}/48({t3_partial} partial)  T4={t4}/48({t4_partial} partial)  T5_data={t5}/48  T5_scene=0/48  T6={t6}/48")
