# Canon-to-Implementation Matrix — LEVERAGE: CINDER CITY
**Generated:** 2026-12-10 03:40 UTC  
**Head commit:** `104ca08`  
**Audit:** R15 bounded verification (V10.4 directive)

## Honest summary

| Tier | Count | Definition |
|---|---|---|
| T1 canon complete | **48/48** | canon_purpose + characters + objectives + branches + consequences authored |
| T2 data complete | **48/48** | schema valid + MissionService validator passes |
| T3 scene implemented | **1/48** (1 partial) | dedicated .tscn with real geometry + interactables |
| T4 playable | **1/48** (1 partial) | scene launches + objectives advance by player input |
| T5 tested (data) | **48/48** | objective graph state-machine tested (data layer only) |
| T5 tested (scene) | **0/48** | scene-level automated/manual test |
| T6 accepted | **0/48** | visual + functional evidence + commit reference |

**Honest milestone status:** MISSION_DATA_COMPLETE only. Not MISSION_PLAYABLE, not MISSION_ACCEPTED.

## Commit discrepancy resolved

- `e0d7a9a` V10.4 R14 — real dossier additions (M41-M48 Crown Square).
- `104ca08` 'Update CHECKPOINT' — touched `production/CHECKPOINT.md` ONLY; no gameplay files. Its 'ALL 48 MISSIONS COMPLETE' message is a ledger re-statement, not implementation. Test count: `grep -c '_run('` returns 35 but one is the function definition line; actual registered tests = **34** (the previous 34/34 claim was correct).

## Three anchors preserved

- **M38 The Switch (THE BETRAYAL)** — Nina coerced by Vane, Grappling fight, cannot kill, loses Blue Ledger. ✓ canon intact.
- **M46 Brother (THE REVELATION)** — Theo alive and complicit with Vane; plea/branch. ✓ canon intact.
- **M48 Cinder (4 endings)** — Vane finale / Theo finale; ending selector logic in objectives. ✓ canon intact, but endings are **selector logic only**, not playable ending sequences.

## Full matrix (all 48)

| Mission | Title | District | Act | T1 canon | T2 data | T3 scene | T4 playable | T5 tested | T6 accepted |
|---|---|---|---|---|---|---|---|---|---|
| M01 | The Empty Room | ASHFIELD | 1 | YES | YES | scene_partial | playable_partial | tested_data_only | not_accepted |
| M02 | The Collection Route | ASHFIELD | 1 | YES | YES | scene_none | not_playable | tested_data_only | not_accepted |
| M03 | A Name in the Wall | ASHFIELD | 1 | YES | YES | scene_none | not_playable | tested_data_only | not_accepted |
| M04 | No Safe Address | ASHFIELD | 1 | YES | YES | scene_none | not_playable | tested_data_only | not_accepted |
| M05 | The Man Who Counts | ASHFIELD | 1 | YES | YES | scene_none | not_playable | tested_data_only | not_accepted |
| M06 | Knuckles' Arithmetic | ASHFIELD | 1 | YES | YES | scene_none | not_playable | tested_data_only | not_accepted |
| M07 | A Debt of Blood | ASHFIELD | 1 | YES | YES | scene_none | not_playable | tested_data_only | not_accepted |
| M08 | The First Ledger | ASHFIELD | 1 | YES | YES | scene_none | not_playable | tested_data_only | not_accepted |
| M09 | Salt and Steel | HARBOR_ROW | 2 | YES | YES | scene_none | not_playable | tested_data_only | not_accepted |
| M10 | The Long Shore | HARBOR_ROW | 2 | YES | YES | scene_none | not_playable | tested_data_only | not_accepted |
| M11 | Brandt's Tab | HARBOR_ROW | 2 | YES | YES | scene_none | not_playable | tested_data_only | not_accepted |
| M12 | Cold Storage | HARBOR_ROW | 2 | YES | YES | scene_none | not_playable | tested_data_only | not_accepted |
| M13 | Switch's Marks | HARBOR_ROW | 2 | YES | YES | scene_none | not_playable | tested_data_only | not_accepted |
| M14 | The Captain's Books | HARBOR_ROW | 2 | YES | YES | scene_none | not_playable | tested_data_only | not_accepted |
| M15 | Salt in the Wound | HARBOR_ROW | 2 | YES | YES | scene_none | not_playable | tested_data_only | not_accepted |
| M16 | Harbor Master | HARBOR_ROW | 2 | YES | YES | scene_none | not_playable | tested_data_only | not_accepted |
| M17 | Neon Pulse | NEON_MILE | 2 | YES | YES | scene_none | not_playable | tested_data_only | not_accepted |
| M18 | The Lana Star | NEON_MILE | 2 | YES | YES | scene_none | not_playable | tested_data_only | not_accepted |
| M19 | Rex's Rules | NEON_MILE | 2 | YES | YES | scene_none | not_playable | tested_data_only | not_accepted |
| M20 | Mr. Kim's Margin | NEON_MILE | 2 | YES | YES | scene_none | not_playable | tested_data_only | not_accepted |
| M21 | The Pulse Drops | NEON_MILE | 2 | YES | YES | scene_none | not_playable | tested_data_only | not_accepted |
| M22 | Strobe and Shadow | NEON_MILE | 2 | YES | YES | scene_none | not_playable | tested_data_only | not_accepted |
| M23 | Star Power | NEON_MILE | 2 | YES | YES | scene_none | not_playable | tested_data_only | not_accepted |
| M24 | Last Call | NEON_MILE | 2 | YES | YES | scene_none | not_playable | tested_data_only | not_accepted |
| M25 | Saints and Sinners | HOLLOWS | 2 | YES | YES | scene_none | not_playable | tested_data_only | not_accepted |
| M26 | Old Sook's Tale | HOLLOWS | 2 | YES | YES | scene_none | not_playable | tested_data_only | not_accepted |
| M27 | The Warden's Eye | HOLLOWS | 2 | YES | YES | scene_none | not_playable | tested_data_only | not_accepted |
| M28 | Mara's Run | HOLLOWS | 2 | YES | YES | scene_none | not_playable | tested_data_only | not_accepted |
| M29 | Confession | HOLLOWS | 2 | YES | YES | scene_none | not_playable | tested_data_only | not_accepted |
| M30 | The Hollows Pit | HOLLOWS | 2 | YES | YES | scene_none | not_playable | tested_data_only | not_accepted |
| M31 | Sook's Last Hand | HOLLOWS | 2 | YES | YES | scene_none | not_playable | tested_data_only | not_accepted |
| M32 | Warden's Verdict | HOLLOWS | 2 | YES | YES | scene_none | not_playable | tested_data_only | not_accepted |
| M33 | Iron Mountain | FOUNDRY | 3 | YES | YES | scene_none | not_playable | tested_data_only | not_accepted |
| M34 | The Engineer | FOUNDRY | 3 | YES | YES | scene_none | not_playable | tested_data_only | not_accepted |
| M35 | Sully's Cut | FOUNDRY | 3 | YES | YES | scene_none | not_playable | tested_data_only | not_accepted |
| M36 | Weld and Wire | FOUNDRY | 3 | YES | YES | scene_none | not_playable | tested_data_only | not_accepted |
| M37 | The Long Shift | FOUNDRY | 3 | YES | YES | scene_none | not_playable | tested_data_only | not_accepted |
| M38 | The Switch | FOUNDRY | 3 | YES | YES | scene_none | not_playable | tested_data_only | not_accepted |
| M39 | Aftermath | FOUNDRY | 3 | YES | YES | scene_none | not_playable | tested_data_only | not_accepted |
| M40 | Engineer's End | FOUNDRY | 3 | YES | YES | scene_none | not_playable | tested_data_only | not_accepted |
| M41 | The Old Money | CROWN_SQUARE | 3 | YES | YES | scene_none | not_playable | tested_data_only | not_accepted |
| M42 | Rhee's Bargain | CROWN_SQUARE | 3 | YES | YES | scene_none | not_playable | tested_data_only | not_accepted |
| M43 | The Long Walk | CROWN_SQUARE | 3 | YES | YES | scene_none | not_playable | tested_data_only | not_accepted |
| M44 | Switch Returns | CROWN_SQUARE | 3 | YES | YES | scene_none | not_playable | tested_data_only | not_accepted |
| M45 | Vane's Door | CROWN_SQUARE | 3 | YES | YES | scene_none | not_playable | tested_data_only | not_accepted |
| M46 | Brother | CROWN_SQUARE | 3 | YES | YES | scene_none | not_playable | tested_data_only | not_accepted |
| M47 | Reckoning | CROWN_SQUARE | 3 | YES | YES | scene_none | not_playable | tested_data_only | not_accepted |
| M48 | Cinder | CROWN_SQUARE | 3 | YES | YES | scene_none | not_playable | tested_data_only | not_accepted |

## District coverage (by mission data, not by playable scene)

| District | Missions | Honest scene status |
|---|---|---|
| ASHFIELD | M01–M08 (8 missions) | NOT_BUILT — only Ashfield.tscn exists (single test cell) |
| CROWN_SQUARE | M41–M48 (8 missions) | NOT_BUILT — only Ashfield.tscn exists (single test cell) |
| FOUNDRY | M33–M40 (8 missions) | NOT_BUILT — only Ashfield.tscn exists (single test cell) |
| HARBOR_ROW | M09–M16 (8 missions) | NOT_BUILT — only Ashfield.tscn exists (single test cell) |
| HOLLOWS | M25–M32 (8 missions) | NOT_BUILT — only Ashfield.tscn exists (single test cell) |
| NEON_MILE | M17–M24 (8 missions) | NOT_BUILT — only Ashfield.tscn exists (single test cell) |

## Four endings audit

M48 `canon_purpose` names all four endings and the selector logic. The objectives include `obj_ending_selector`. **There are no dedicated ending scenes, no ending cinematics, no credits sequences, and no per-ending world-consequence scenes.** P15 is NOT complete.

| Ending | Canon defined | Selector logic | Ending scene | Cinematic | Credits | Accepted |
|---|---|---|---|---|---|---|
| Clean Hands | YES (M48) | YES (M48 obj_ending_selector) | NO | NO | NO | NO |
| Iron Hand | YES (M48) | YES | NO | NO | NO | NO |
| Burn It Down | YES (M48) | YES | NO | NO | NO | NO |
| Hidden Debt Paid | YES (M48) | YES | NO | NO | NO | NO |

## Six interludes audit

Interludes are referenced in mission `canon_purpose` fields (I2 = M09 arrival, etc.) but **no dedicated interlude scenes, no interlude data files, and no playable interlude sequences exist.** P14 is NOT complete.

| Interlude | Canon mention | Dedicated scene | Playable | Accepted |
|---|---|---|---|---|
| I1 (pre-M01 / Marcus intro) | implied | NO | NO | NO |
| I2 (M08→M09 Harbor Row bus) | YES (M09 canon_purpose) | NO | NO | NO |
| I3 (M16→M17 Neon Mile) | implied | NO | NO | NO |
| I4 (M24→M25 Hollows) | implied | NO | NO | NO |
| I5 (M32→M33 Foundry) | implied | NO | NO | NO |
| I6 (M40→M41 Crown Square) | implied | NO | NO | NO |

## Corrective action

1. **Ledger corrected** (this matrix + updated MASTER_ROADMAP_STATUS.json). Mission milestones downgraded from PASS to IN_PROGRESS (data complete, scene not built).
2. **R15 (this batch):** build 6 actual interlude scenes as playable sequences.
3. **R16:** build a real Ashfield district (streets, buildings, interiors, props, lighting, doors, NPCs).
4. **R17:** NPC / enemy / police runtime AI.
5. **R18:** combat / stealth / vehicle runtime integration.
6. **R19:** mission scene production + playable campaign integration.
7. **R20:** remaining 5 districts.
8. **R21:** 4 ending sequences + UI + audio + final integration.
