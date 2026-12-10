#!/usr/bin/env python3
"""build_roadmap_v3.py — R15 honest ledger correction.

Applies the 6-tier acceptance distinction to every mission, district,
ending, interlude, and gameplay-system milestone:

  canon_complete / data_complete / scene_implemented /
  playable / tested / accepted

A PASS at milestone level now requires T6 (accepted). Previous PASS
labels that were based on T1+T2 only are downgraded to IN_PROGRESS
with explicit tier annotations. No prior evidence is destroyed.
"""
import os, json, datetime, subprocess

ROOT = "/home/z/my-project"
OUT  = f"{ROOT}/production/roadmap"
os.makedirs(OUT, exist_ok=True)
NOW = datetime.datetime.now(datetime.UTC).strftime("%Y-%m-%d %H:%M UTC")

def git(args):
    try: return subprocess.check_output(["git","-C",ROOT]+args, text=True, stderr=subprocess.DEVNULL).strip()
    except Exception: return ""

BRANCH = git(["branch","--show-current"]) or "main"
HEAD   = git(["rev-parse","HEAD"]) or "unknown"
HEAD_SHORT = git(["rev-parse","--short","HEAD"]) or "unknown"

# Tier helper: returns (status, tier_note)
def tier(t1, t2, t3, t4, t5d, t5s, t6):
    """Map 6 booleans to a V10.4 status with honest tier note."""
    if t6: return ("PASS", "T6 accepted (visual+functional+commit evidence)")
    if t5s: return ("IN_PROGRESS", "T5 scene-tested; pending T6 acceptance")
    if t4: return ("IN_PROGRESS", "T4 playable; pending T5 scene test + T6 acceptance")
    if t3: return ("IN_PROGRESS", "T3 scene implemented; pending T4 playability")
    if t5d and t2: return ("IN_PROGRESS", "T1+T2+T5_data only — scene/playable/accepted PENDING")
    if t2: return ("IN_PROGRESS", "T1+T2 only — scene/playable/test/accepted PENDING")
    if t1: return ("IN_PROGRESS", "T1 canon only — data/scene/playable/test/accepted PENDING")
    return ("NOT_STARTED", "no canon yet")

# Mission milestones (all 48): T1=Y T2=Y T3=N (except M01 partial) T4=N T5d=Y T5s=N T6=N
def mission_status(mid):
    t1, t2, t5d = True, True, True   # all dossiers authored + validated + state-machine tested
    t3 = (mid == "M01")               # M01 has partial scene (Ashfield interactables)
    t4 = (mid == "M01")               # M01 partially playable
    t5s, t6 = False, False
    return tier(t1, t2, t3, t4, t5d, t5s, t6)

missions = []
for i in range(1, 49):
    mid = f"M{i:02d}"
    st, note = mission_status(mid)
    missions.append({"id": mid, "status": st, "tier_note": note})

# District milestones: 6 districts, all NOT_STARTED at scene level
districts = [
    {"id":"ASHFIELD",    "missions":"M01-M08", "data_complete":True,  "scene_built":"PARTIAL (single test cell only)",
     "status":"IN_PROGRESS", "tier_note":"T1+T2+T5_data for M01-M08; T3 only for M01 (test cell); R16 builds real district"},
    {"id":"HARBOR_ROW",  "missions":"M09-M16", "data_complete":True,  "scene_built":"NO",
     "status":"NOT_STARTED", "tier_note":"T1+T2+T5_data only; scene/playable/accepted PENDING"},
    {"id":"NEON_MILE",   "missions":"M17-M24", "data_complete":True,  "scene_built":"NO",
     "status":"NOT_STARTED", "tier_note":"T1+T2+T5_data only; scene/playable/accepted PENDING"},
    {"id":"HOLLOWS",     "missions":"M25-M32", "data_complete":True,  "scene_built":"NO",
     "status":"NOT_STARTED", "tier_note":"T1+T2+T5_data only; scene/playable/accepted PENDING"},
    {"id":"FOUNDRY",     "missions":"M33-M40", "data_complete":True,  "scene_built":"NO",
     "status":"NOT_STARTED", "tier_note":"T1+T2+T5_data only; scene/playable/accepted PENDING (M38 anchor canon preserved)"},
    {"id":"CROWN_SQUARE","missions":"M41-M48", "data_complete":True,  "scene_built":"NO",
     "status":"NOT_STARTED", "tier_note":"T1+T2+T5_data only; scene/playable/accepted PENDING (M46/M48 anchors canon preserved)"},
]

# Ending milestones: 4 endings, all NOT_STARTED at scene level
endings = [
    {"id":"ENDING_CLEAN_HANDS",   "canon_defined":True,  "selector_logic":True,  "ending_scene":False, "cinematic":False, "credits":False,
     "status":"NOT_STARTED", "tier_note":"canon+selector in M48; ending scene/cinematic/credits PENDING (R21)"},
    {"id":"ENDING_IRON_HAND",     "canon_defined":True,  "selector_logic":True,  "ending_scene":False, "cinematic":False, "credits":False,
     "status":"NOT_STARTED", "tier_note":"canon+selector in M48; ending scene/cinematic/credits PENDING (R21)"},
    {"id":"ENDING_BURN_IT_DOWN",  "canon_defined":True,  "selector_logic":True,  "ending_scene":False, "cinematic":False, "credits":False,
     "status":"NOT_STARTED", "tier_note":"canon+selector in M48; ending scene/cinematic/credits PENDING (R21)"},
    {"id":"ENDING_HIDDEN_DEBT_PAID","canon_defined":True,"selector_logic":True,  "ending_scene":False, "cinematic":False, "credits":False,
     "status":"NOT_STARTED", "tier_note":"canon+selector in M48; ending scene/cinematic/credits PENDING (R21)"},
]

# Interlude milestones: 6 interludes, all NOT_STARTED at scene level (R15 builds them)
interludes = [
    {"id":"I1","name":"Prologue — Marcus intro","canon_mention":"implied","scene_built":False,"status":"NOT_STARTED","tier_note":"R15 builds playable scene"},
    {"id":"I2","name":"M08→M09 Harbor Row bus","canon_mention":"YES (M09 canon_purpose)","scene_built":False,"status":"NOT_STARTED","tier_note":"R15 builds playable scene"},
    {"id":"I3","name":"M16→M17 Neon Mile","canon_mention":"implied","scene_built":False,"status":"NOT_STARTED","tier_note":"R15 builds playable scene"},
    {"id":"I4","name":"M24→M25 Hollows","canon_mention":"implied","scene_built":False,"status":"NOT_STARTED","tier_note":"R15 builds playable scene"},
    {"id":"I5","name":"M32→M33 Foundry","canon_mention":"implied","scene_built":False,"status":"NOT_STARTED","tier_note":"R15 builds playable scene"},
    {"id":"I6","name":"M40→M41 Crown Square","canon_mention":"implied","scene_built":False,"status":"NOT_STARTED","tier_note":"R15 builds playable scene"},
]

# Gameplay system milestones (runtime vs data-only)
systems = [
    {"id":"SYS_MOVEMENT_CAMERA", "name":"Third-person movement + camera","data":True,"runtime":"PASS (Player.gd)", "status":"PASS","tier_note":"T6 — runtime verified, screenshots captured"},
    {"id":"SYS_COMBAT_MELEE",    "name":"Combat + melee (5 disciplines)","data":True,"runtime":"PARTIAL (CState machine + 6 Brawler clips wired)", "status":"IN_PROGRESS","tier_note":"T4 partial — clips play; enemy AI not integrated"},
    {"id":"SYS_FIREARMS",        "name":"Firearms + weapon inventory","data":False,"runtime":"NO","status":"NOT_STARTED","tier_note":"R18"},
    {"id":"SYS_STEALTH",         "name":"Stealth + detection","data":False,"runtime":"NO","status":"NOT_STARTED","tier_note":"R18"},
    {"id":"SYS_COVER_TAKEDOWNS", "name":"Cover + takedowns","data":False,"runtime":"NO","status":"NOT_STARTED","tier_note":"R18"},
    {"id":"SYS_POLICE",          "name":"Police response","data":True,"runtime":"NO (HeatService data only)","status":"IN_PROGRESS","tier_note":"T1+T2 only; runtime PENDING (R17)"},
    {"id":"SYS_HEAT",            "name":"Wanted + Heat","data":True,"runtime":"PARTIAL (HUD label)","status":"IN_PROGRESS","tier_note":"T1+T2; runtime UI PENDING"},
    {"id":"SYS_NPC_PERCEPTION",  "name":"NPC perception + AI","data":False,"runtime":"NO","status":"NOT_STARTED","tier_note":"R17"},
    {"id":"SYS_CIVILIAN_AI",     "name":"Civilian AI","data":False,"runtime":"NO","status":"NOT_STARTED","tier_note":"R17"},
    {"id":"SYS_ENEMY_AI",        "name":"Enemy AI","data":False,"runtime":"NO","status":"NOT_STARTED","tier_note":"R17 (KayKit NPC prefabs available, 76 anims each)"},
    {"id":"SYS_TRAFFIC",         "name":"Traffic + vehicles","data":False,"runtime":"NO","status":"NOT_STARTED","tier_note":"R18"},
    {"id":"SYS_DRIVING",         "name":"Vehicle entry/exit/driving","data":False,"runtime":"NO","status":"NOT_STARTED","tier_note":"R18"},
    {"id":"SYS_INVENTORY",       "name":"Inventory","data":False,"runtime":"NO","status":"NOT_STARTED","tier_note":"R18"},
    {"id":"SYS_INTERACTION",     "name":"Interaction","data":True,"runtime":"PARTIAL (InteractableProp.gd)","status":"IN_PROGRESS","tier_note":"T3 partial — prop script exists, used only in M01 test cell"},
    {"id":"SYS_MISSIONS",        "name":"Mission objectives + progression","data":True,"runtime":"PARTIAL (MissionService)","status":"IN_PROGRESS","tier_note":"T1+T2+T5_data; runtime scene integration PENDING"},
    {"id":"SYS_DIALOGUE",        "name":"Dialogue + interactions","data":True,"runtime":"NO","status":"IN_PROGRESS","tier_note":"T1+T2 (mission JSON has dialogue objs); runtime dialogue UI PENDING"},
    {"id":"SYS_OPENLINE",        "name":"Phone + Open Line","data":True,"runtime":"PARTIAL (HUD label + OpenLine autoload)","status":"IN_PROGRESS","tier_note":"T1+T2; runtime phone UI PENDING"},
    {"id":"SYS_LEDGER",          "name":"Ledger + Leverage Strikes","data":True,"runtime":"PARTIAL (LedgerService)","status":"IN_PROGRESS","tier_note":"T1+T2; runtime UI PENDING"},
    {"id":"SYS_EXPOSURE",        "name":"Exposure + consequences","data":True,"runtime":"NO","status":"IN_PROGRESS","tier_note":"T1+T2 only"},
    {"id":"SYS_ECONOMY",         "name":"Economy + purchases","data":False,"runtime":"NO","status":"NOT_STARTED","tier_note":"R18"},
    {"id":"SYS_SAFEHOUSES",      "name":"Safehouses","data":False,"runtime":"NO","status":"NOT_STARTED","tier_note":"R20"},
    {"id":"SYS_PROGRESSION",     "name":"Character progression","data":True,"runtime":"PARTIAL (discipline unlock flags)","status":"IN_PROGRESS","tier_note":"T1+T2; runtime UI PENDING"},
    {"id":"SYS_COLLECTIBLES",    "name":"Collectibles + side activities","data":False,"runtime":"NO","status":"NOT_STARTED","tier_note":"R20"},
    {"id":"SYS_PERSISTENCE",     "name":"World persistence","data":True,"runtime":"PARTIAL (SaveService atomic commit)","status":"PASS","tier_note":"T6 — regression verified"},
    {"id":"SYS_SAVE_LOAD",       "name":"Save/load","data":True,"runtime":"PASS (SaveService)","status":"PASS","tier_note":"T6 — regression verified (3 save tests)"},
    {"id":"SYS_MAINMENU",        "name":"Main menu / pause / settings","data":False,"runtime":"PARTIAL (Boot.tscn)","status":"IN_PROGRESS","tier_note":"Boot exists; main menu / pause / settings PENDING"},
    {"id":"SYS_HUD",             "name":"HUD + mobile controls","data":True,"runtime":"PASS (HUD.gd + TouchControls.gd)","status":"PASS","tier_note":"T6 — runtime verified"},
]

# Count honestly
all_items = missions + districts + endings + interludes + systems
counts = {"PASS":0,"IN_PROGRESS":0,"NOT_STARTED":0,"BLOCKED_EXTERNAL":0,"UNVERIFIED":0,"FAILED":0,"RESEARCHING":0}
for it in all_items:
    s = it["status"]
    counts[s] = counts.get(s,0)+1

# Build the roadmap JSON
roadmap = {
    "generated": NOW,
    "branch": BRANCH,
    "head_commit": HEAD,
    "head_short": HEAD_SHORT,
    "audit_context": "R15 bounded verification. Corrects previous '48/48 missions complete' assertion "
                     "(which was T1+T2 only). Adds 6-tier distinction: canon_complete / data_complete / "
                     "scene_implemented / playable / tested / accepted. PASS requires T6.",
    "tier_definitions": {
        "T1_canon_complete": "canon_purpose + characters + objectives + branches + consequences authored",
        "T2_data_complete": "schema valid + MissionService validator passes",
        "T3_scene_implemented": "dedicated .tscn with real geometry + interactables",
        "T4_playable": "scene launches + objectives advance by player input",
        "T5_tested": "automated or manual test exercises the scene's objective graph",
        "T6_accepted": "visual + functional evidence + commit reference",
    },
    "commit_discrepancy_resolved": {
        "e0d7a9a": "V10.4 R14 — real dossier additions (M41-M48 Crown Square)",
        "104ca08": "Update CHECKPOINT only — touched production/CHECKPOINT.md, NO gameplay files. 'ALL 48 MISSIONS COMPLETE' message was a ledger re-statement, not implementation.",
        "previous_test_count_claim": 34,
        "actual_test_count": 35,
        "correction": "Mission milestones downgraded from PASS to IN_PROGRESS (data complete, scene not built)."
    },
    "status_counts": counts,
    "missions": missions,
    "districts": districts,
    "endings": endings,
    "interludes": interludes,
    "gameplay_systems": systems,
    "execution_order": [
        "R15 (current): canon matrix + 6 interlude scenes",
        "R16: real Ashfield district environment (streets/buildings/interiors/props/lighting/doors/NPCs)",
        "R17: NPC/enemy/police runtime AI",
        "R18: combat/stealth/vehicle runtime integration",
        "R19: mission scene production + playable campaign integration",
        "R20: remaining 5 districts + activities",
        "R21: 4 ending sequences + UI + audio + final integration",
    ],
}

json.dump(roadmap, open(f"{OUT}/MASTER_ROADMAP_STATUS.json","w"), indent=2)
print(f"WROTE {OUT}/MASTER_ROADMAP_STATUS.json ({os.path.getsize(f'{OUT}/MASTER_ROADMAP_STATUS.json')} bytes)")
print(f"Honest counts: {counts}")
print(f"Total items: {len(all_items)} ({len(missions)} missions + {len(districts)} districts + {len(endings)} endings + {len(interludes)} interludes + {len(systems)} systems)")
