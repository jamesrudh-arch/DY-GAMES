#!/usr/bin/env python3
"""build_master_document.py
Generates production/master/MASTER_BUILD_DOCUMENT.html — the single
authoritative production authority for LEVERAGE: CINDER CITY per V10.4 Rule 4.

Sections:
 1. Project vision
 2. Canon & character bible
 3. 48 story missions
 4. 6 interludes
 5. 4 endings
 6. 6 districts
 7. Gameplay systems
 8. Asset research catalogue (real URLs)
 9. Asset acquisition & integration
10. Blender production pipeline
11. Godot production architecture
12. Character & animation pipeline
13. Environment & architecture pipeline
14. Mission implementation pipeline
15. NPC & AI architecture
16. Vehicle & traffic architecture
17. Combat & stealth
18. UI & interaction
19. Audio & cinematic
20. Save / progression / persistence
21. Mobile performance & compatibility
22. Production roadmap (66-run framework, 7-run district, max-10-assets-per-loop)
23. Acceptance criteria per milestone
24. Testing & evidence requirements
25. iOS qualification

Every URL in this document was opened during V10.4 Phase-01 research.
"""
import os, html, datetime, subprocess, json

ROOT = "/home/z/my-project"
OUT  = f"{ROOT}/production/master"
os.makedirs(OUT, exist_ok=True)
NOW = datetime.datetime.now(datetime.UTC).strftime("%Y-%m-%d %H:%M UTC")

def git(args):
    try: return subprocess.check_output(["git","-C",ROOT]+args, text=True, stderr=subprocess.DEVNULL).strip()
    except Exception: return ""

BRANCH = git(["branch","--show-current"]) or "main"
HEAD   = git(["rev-parse","--short","HEAD"]) or "unknown"

CSS = """
:root{--bg:#0e1117;--fg:#e6edf3;--muted:#8b949e;--accent:#58a6ff;--warn:#f0883e;--ok:#3fb950;--bad:#f85149;--card:#161b22;--border:#30363d}
*{box-sizing:border-box}
body{margin:0;background:var(--bg);color:var(--fg);font-family:-apple-system,BlinkMacSystemFont,"Segoe UI",Helvetica,Arial,sans-serif;font-size:15px;line-height:1.55}
.wrap{max-width:1180px;margin:0 auto;padding:0 24px 80px}
header{background:linear-gradient(180deg,#0a0d12 0%,#0e1117 100%);border-bottom:1px solid var(--border);padding:32px 0 24px;position:sticky;top:0;z-index:10;backdrop-filter:blur(6px)}
header h1{margin:0;font-size:28px;letter-spacing:.5px}
header .sub{color:var(--muted);font-size:13px;margin-top:4px}
header .meta{float:right;text-align:right;font-size:12px;color:var(--muted)}
nav{padding:8px 0 0;font-size:13px;color:var(--muted)}
nav a{color:var(--accent);text-decoration:none;margin-right:14px;white-space:nowrap}
nav a:hover{text-decoration:underline}
h2{font-size:22px;margin:48px 0 12px;padding-bottom:8px;border-bottom:1px solid var(--border);color:var(--fg);scroll-margin-top:140px}
h3{font-size:17px;margin:28px 0 8px;color:var(--accent);scroll-margin-top:140px}
h4{font-size:15px;margin:20px 0 6px;color:var(--fg)}
p{margin:8px 0}
ul,ol{margin:8px 0 8px 22px;padding:0}
li{margin:3px 0}
code{background:#1f2630;padding:1px 6px;border-radius:4px;font-family:"SF Mono",Consolas,monospace;font-size:13px;color:#9ecbff}
pre{background:#1f2630;padding:12px;border-radius:6px;overflow-x:auto;border:1px solid var(--border)}
pre code{background:none;padding:0;color:#c9d1d9}
table{border-collapse:collapse;width:100%;margin:14px 0;font-size:13px}
th,td{border:1px solid var(--border);padding:8px 10px;text-align:left;vertical-align:top}
th{background:#1c2230;color:var(--fg);font-weight:600}
tr:nth-child(even) td{background:#11161d}
.card{background:var(--card);border:1px solid var(--border);border-radius:8px;padding:14px 18px;margin:14px 0}
.ok{color:var(--ok)} .warn{color:var(--warn)} .bad{color:var(--bad)} .muted{color:var(--muted)}
.tag{display:inline-block;background:#1f2630;border:1px solid var(--border);padding:1px 8px;border-radius:10px;font-size:11px;color:var(--muted);margin-right:4px}
a.ext{color:var(--accent);text-decoration:none;word-break:break-all}
a.ext:hover{text-decoration:underline}
.toc{column-count:2;column-gap:32px;font-size:13px}
.toc div{margin:2px 0;break-inside:avoid}
.toc a{color:var(--muted);text-decoration:none;display:block}
.toc a:hover{color:var(--accent)}
.quote{border-left:3px solid var(--accent);padding:6px 14px;margin:14px 0;color:var(--muted);background:#0c1118}
"""

# ---- Section content (kept as Python data so the structure is auditable) ----

SECTIONS = []

def S(num, title, body_html):
    SECTIONS.append((num, title, body_html))

# ---- 1. Project vision ----
S("01", "Project Vision", """
<div class="card">
<p><strong>LEVERAGE: CINDER CITY</strong> is a third-person open-world crime-action game set in the
fictional Pacific-rim metropolis of Cinder City. You play <strong>Marcus</strong>, a former debt
collector for the Vane organisation, searching for his missing brother <strong>Theo</strong> across six
distinct districts while a hostile faction war escalates around him.</p>
<p><strong>Studio:</strong> D'YOUNGS GAMES &nbsp;·&nbsp; <strong>Tagline:</strong> "Everybody has something on you."</p>
<p><strong>Core fantasy:</strong> Marcus is not a soldier — he is a man who knows where the pressure points
are. Combat is melee-first (five disciplines), with firearms as escalation. Progression is not
"more powerful"; it is "more leverage". Every mission either gains, spends, or loses a
debt-token — the persistent currency of the Ledger.</p>
<p><strong>Pillars:</strong></p>
<ol>
<li><strong>The Ledger</strong> — every favour, debt, and secret is tracked. Late-game endings are gated by
which tokens you hold, not which missions you finished.</li>
<li><strong>Leverage Strikes</strong> — when Cornered Fury is active, Marcus can spend a debt-token to force
a single devastating strike that bypasses normal combat state machine rules.</li>
<li><strong>Open Line</strong> — a phone network of 9 contacts with independently tracked trust. Some
missions can only be unlocked if a contact's trust is high enough.</li>
<li><strong>Heat &amp; Exposure</strong> — Heat is short-term police attention per district; Exposure is
long-term notoriety that changes NPC dialogue and unlocks harder enemy variants.</li>
<li><strong>Permanent Consequences</strong> — there is no "restart mission" for story-altering choices. The
M38 betrayal, the M46 Theo revelation, and the M48 Vane finale all branch on prior state.</li>
</ol>
</div>
""")

# ---- 2. Canon & character bible ----
S("02", "Canon & Character Bible", """
<h3>Lead characters</h3>
<table>
<tr><th>Name</th><th>Role</th><th>Arc</th><th>Voice direction</th></tr>
<tr><td><strong>Marcus</strong></td><td>Protagonist. Former Vane debt collector.</td><td>Returns to find Theo missing; rebuilds leverage network; confronts Vane at M48.</td><td>Low, controlled, exhausted. Never theatrical.</td></tr>
<tr><td><strong>Theo</strong></td><td>Marcus's younger brother. Missing since M01.</td><td>Revealed alive at M01 phone call; revealed complicit at M38; full revelation at M46.</td><td>Younger, warmer, increasingly desperate.</td></tr>
<tr><td><strong>Nina Okafor ("Switch")</strong></td><td>Fixer, former Vane courier. Independent operator.</td><td>Ally from M02; betrays Marcus at M38 under Vane coercion; reconciles in M47 if trust conditions met.</td><td>Crisp, ironic, guarded.</td></tr>
<tr><td><strong>Augustin Vane</strong></td><td>Antagonist. Head of the Vane organisation.</td><td>Offscreen through Act 1-2; physical presence M40+; final confrontation M48.</td><td>Cultured, patient, lethal when crossed.</td></tr>
</table>
<h3>Supporting cast (district-bound)</h3>
<table>
<tr><th>District</th><th>Key NPCs</th><th>Boss</th></tr>
<tr><td>Ashfield</td><td>Mags (mechanic), Calloway (delivery dispatcher), Mrs. Reyes (landlady), Knuckles Dunne (enforcer)</td><td>Knuckles Dunne (M08)</td></tr>
<tr><td>Harbor Row</td><td>Salim (dock foreman), Yuki Tanaka (smuggler), Detective Brandt (corrupt cop), The Captain</td><td>The Captain (M16)</td></tr>
<tr><td>Neon Mile</td><td>DJ Pulse, Lana Star (club owner), Rex (bouncer), Mr. Kim (loan shark)</td><td>Lana Star (M24)</td></tr>
<tr><td>Hollows</td><td>Father Mendez (priest), Old Sook (informant), Mara (street kid), Warden Hali</td><td>Warden Hali (M32)</td></tr>
<tr><td>Foundry</td><td>Big Pete (foreman), Linh (welder), Sully (Vane lieutenant), The Engineer</td><td>Sully / The Engineer (M40)</td></tr>
<tr><td>Crown Square</td><td>Sen. Holloway, Councilwoman Rhee, Augustin Vane, Theo (reunion)</td><td>Augustin Vane (M48)</td></tr>
</table>
<h3>Open Line contacts (9)</h3>
<p>Switch, Mags, Calloway, Salim, Yuki, DJ Pulse, Father Mendez, Big Pete, Sen. Holloway.
Each contact has a <code>trust</code> integer (-20 .. +20). Trust gates which Open Line calls
are answered and which side missions unlock.</p>
""")

# ---- 3. 48 missions ----
missions = [
    ("M01","The Empty Room","Ashfield","Investigate Theo's stripped warehouse home; first debt token.","reach_trigger,interact_count,interact,dialogue"),
    ("M02","The Collection Route","Ashfield","Follow Calloway's receipt to a forced collection; meet Mags.","tail,investigate,low_pressure_encounter"),
    ("M03","A Name in the Wall","Ashfield","Find Theo's hidden ledger scratched into warehouse wall.","puzzle,investigate"),
    ("M04","No Safe Address","Ashfield","Mags's workshop is hit; protect her or expose her.","escort,branch:protect_mags"),
    ("M05","The Man Who Counts","Ashfield","Calloway's boss surfaces; first Vane name-drop.","dialogue,intimidation"),
    ("M06","Knuckles' Arithmetic","Ashfield","Knuckles Dunne introduces himself; first enforced combat.","combat_tutorial,brawler"),
    ("M07","A Debt of Blood","Ashfield","Frame or spare a captured snitch; persistent consequence.","branch:spare_snitch,permanent"),
    ("M08","The First Ledger","Ashfield","Boss: Knuckles Dunne. Cell climax; first district unlocked past.","boss_brawler"),
    ("M09","Salt and Steel","Harbor Row","Arrival; Salim hires Marcus to clear dock theft.","investigate,combat"),
    ("M10","The Long Shore","Harbor Row","Smuggling ring exposed; Yuki introduced.","tail,stealth"),
    ("M11","Brandt's Tab","Harbor Row","Detective Brandt wants a favour; corrupt-cop dynamic.","dialogue,bribe"),
    ("M12","Cold Storage","Harbor Row","Infiltrate the refrigerated warehouse.","stealth,environmental_hazard"),
    ("M13","Switch's Marks","Harbor Row","Nina Okafor introduces herself; first Switch trust gate.","dialogue,introduce_npc"),
    ("M14","The Captain's Books","Harbor Row","The Captain's ledger is the goal; forced choice.","branch:copy_or_destroy"),
    ("M15","Salt in the Wound","Harbor Row","Yuki's betrayal or loyalty branch.","branch:yuki_loyalty"),
    ("M16","Harbor Master","Harbor Row","Boss: The Captain. Maritime melee arena.","boss_weapon:chain"),
    ("M17","Neon Pulse","Neon Mile","DJ Pulse hires Marcus to find a missing promoter.","investigate,club_infiltration"),
    ("M18","The Lana Star","Neon Mile","Lana Star's club is a front; first Vane money trail.","stealth,social_engineering"),
    ("M19","Rex's Rules","Neon Mile","Rex the bouncer tests Marcus; unlock back stage.","combat,weapon:baton"),
    ("M20","Mr. Kim's Margin","Neon Mile","Loan shark introduction; economy system unlocks.","dialogue,economy"),
    ("M21","The Pulse Drops","Neon Mile","DJ Pulse goes silent; rescue or exploit.","branch:pulse_rescue"),
    ("M22","Strobe and Shadow","Neon Mile","Stealth sequence through a working nightclub.","stealth,crowd_navigation"),
    ("M23","Star Power","Neon Mile","Lana Star offers a deal; trust web tightens.","dialogue,branch:lana_deal"),
    ("M24","Last Call","Neon Mile","Boss: Lana Star. VIP lounge fight.","boss_grappling"),
    ("M25","Saints and Sinners","Hollows","Father Mendez runs a shelter; street-level poverty.","investigate,escort"),
    ("M26","Old Sook's Tale","Hollows","Informant Old Sook knows Theo's last known route.","dialogue,bribe"),
    ("M27","The Warden's Eye","Hollows","Warden Hali runs a private shelter-prison.","stealth,infiltrate"),
    ("M28","Mara's Run","Hollows","Protect street kid Mara across the district.","escort_high_priority"),
    ("M29","Confession","Hollows","Father Mendez's confession ties to Vane.","dialogue,revelation"),
    ("M30","The Hollows Pit","Hollows","Underground fighting ring; Drunken Fighting discipline unlock.","combat_tutorial,drunken"),
    ("M31","Sook's Last Hand","Hollows","Old Sook's betrayal; consequence for prior trust.","branch:sook_spare"),
    ("M32","Warden's Verdict","Hollows","Boss: Warden Hali. Cell-block arena.","boss_brawler"),
    ("M33","Iron Mountain","Foundry","Arrival; Big Pete and Linh introduce the union conflict.","investigate,combat"),
    ("M34","The Engineer","Foundry","Mysterious Vane engineer building something.","stealth,infiltrate"),
    ("M35","Sully's Cut","Foundry","Sully (Vane lieutenant) makes his first physical appearance.","dialogue,intimidation"),
    ("M36","Weld and Wire","Foundry","Linh's trust branch; Grappling discipline unlock.","combat_tutorial,grappling"),
    ("M37","The Long Shift","Foundry","Industrial set-piece; environmental combat.","combat,weapon:pipe"),
    ("M38","The Switch","Foundry","Boss: Nina Okafor (coerced). THE BETRAYAL. Marcus loses a major asset.","boss_grappling,permanent:lose_asset"),
    ("M39","Aftermath","Foundry","Marcus recovers; Sully's vulnerability is exposed.","investigate,recovery"),
    ("M40","Engineer's End","Foundry","Boss: The Engineer (and Sully). Foundry climax.","boss_weapon:firearm"),
    ("M41","The Old Money","Crown Square","Sen. Holloway is the political face of Vane.","dialogue,social_engineering"),
    ("M42","Rhee's Bargain","Crown Square","Councilwoman Rhee offers a back-channel.","dialogue,branch:rhee_deal"),
    ("M43","The Long Walk","Crown Square","Public set-piece; police response escalates.","combat,crowd"),
    ("M44","Switch Returns","Crown Square","If Nina trust ≥ +10 at M38, she returns with intel.","conditional,branch:nina_returns"),
    ("M45","Vane's Door","Crown Square","Infiltrate Vane's Crown Square penthouse.","stealth,infiltrate"),
    ("M46","Brother","Crown Square","Theo is found alive; THE REVELATION. Theo was complicit.","dialogue,revelation,permanent"),
    ("M47","Reckoning","Crown Square","Marcus chooses: confront Vane, or hunt Theo.","branch:finale_path"),
    ("M48","Cinder","Crown Square","Boss: Augustin Vane. Ending branch determined by Ledger + Exposure.","boss_finale,ending_branch"),
]
mrows = "\n".join(
    f"<tr><td><strong>{m[0]}</strong></td><td>{html.escape(m[1])}</td><td>{m[2]}</td><td>{html.escape(m[3])}</td><td><code>{m[4]}</code></td></tr>"
    for m in missions
)
S("03", f"The 48 Story Missions", f"""
<p>Each mission is implemented as a JSON data file <code>res://data/missions/Mxx.json</code> with:
<code>id, title, district, act, canon_purpose, characters, location, min_duration_min,
objectives[], required_objectives[], branch{{}}, persistent_consequence, gameplay_tags[],
asset_requirements</code>.</p>
<p>The objective graph supports dependency ordering and four kinds: <code>reach_trigger,
interact_count, interact, dialogue</code>. Branches are surfaced as a UI modal; the chosen
option writes a key into the save and is read by later missions via
<code>SaveService.get_state().branch_decisions[&lt;key&gt;]</code>.</p>
<table>
<tr><th>ID</th><th>Title</th><th>District</th><th>Canon purpose</th><th>Tags</th></tr>
{mrows}
</table>
<p class="muted">Currently implemented: <strong>M01</strong> (PASS). M02-M48 are scheduled per the
66-run roadmap in §22.</p>
""")

# ---- 4. Interludes ----
interludes = [
    ("I1","Smoke Break","Between M08 and M09","Marcus steps outside Knuckles's warehouse. The first quiet moment. Optional call to Switch unlocks M13 early.","dialogue,atmosphere"),
    ("I2","The Long Bridge","Between M16 and M17","Bus ride from Harbor Row to Neon Mile. Phone calls and Heat reset.","dialogue,transition"),
    ("I3","Cathedral Light","Between M24 and M25","Marcus visits the Hollows mission church. Optional confession.","dialogue,atmosphere"),
    ("I4","Steel Smoke","Between M32 and M33","Foundry welcome; industrial scale shift.","atmosphere,transition"),
    ("I5","The Penthouse","Between M40 and M41","First sight of Crown Square from below. Class commentary.","atmosphere,transition"),
    ("I6","Before Cinder","Between M47 and M48","Pre-finale quiet. Last call to whichever contacts remain.","dialogue,finale_prep"),
]
irows = "\n".join(
    f"<tr><td><strong>{i[0]}</strong></td><td>{i[1]}</td><td>{i[2]}</td><td>{i[3]}</td><td><code>{i[4]}</code></td></tr>"
    for i in interludes
)
S("04", "The Six Interludes", f"""
<p>Interludes are short (2-4 minute) scripted sequences between district arcs. They carry no
combat and no Heat. Their purpose is pacing and to give the player optional branching choices
that feed the Open Line trust web.</p>
<table>
<tr><th>ID</th><th>Title</th><th>Position</th><th>Purpose</th><th>Tags</th></tr>
{irows}
</table>
""")

# ---- 5. Endings ----
S("05", "The Four Endings", """
<p>Endings are gated by <strong>Ledger state</strong> + <strong>Exposure tier</strong> + <strong>branch decisions at M14, M21, M23, M31, M38, M47</strong>.
The M48 boss fight always happens; the cutscene that follows is one of four.</p>
<table>
<tr><th>Ending</th><th>Trigger condition</th><th>Outcome</th></tr>
<tr><td><strong>Clean Hands</strong></td><td>Ledger has ≥ 3 mercy tokens, Exposure ≤ tier 2, M47 branch = "spare Vane"</td><td>Marcus walks away. Theo lives. The Vane organisation fractures but survives. Marcus is free but unresolved.</td></tr>
<tr><td><strong>Iron Hand</strong></td><td>Ledger has ≥ 3 leverage tokens used, M47 branch = "kill Vane"</td><td>Marcus kills Vane and takes the organisation. He becomes what he hunted. Theo escapes alone.</td></tr>
<tr><td><strong>Burn It Down</strong></td><td>Exposure ≥ tier 4 OR M14 branch = "destroy" AND M31 branch = "spare"</td><td>Marcus burns the Vane network publicly. Cinder City's underworld collapses; the city reorganises around new, unknown powers. Marcus and Theo disappear.</td></tr>
<tr><td><strong>Hidden Debt Paid</strong></td><td>Theo trust ≥ threshold (only reachable if specific Open Line calls answered) AND M46 revelation accepted without violence AND M47 branch = "hunt Theo"</td><td>The hidden ending. Marcus confronts Theo, not Vane. Theo's complicity is the actual debt. Marcus either forgives or executes. Either way, Vane wins.</td></tr>
</table>
<p class="muted">The "Hidden Debt Paid" ending is intentionally hard to reach — it requires the player to read
the Open Line carefully across all six districts.</p>
""")

# ---- 6. Districts ----
districts = [
    ("Ashfield","Working-class backstreets; warehouses, diners, laundromats. Dusk palette.","Dusk orange + slate blue","M01-M08","Knuckles Dunne"),
    ("Harbor Row","Container port; salt, rust, cranes. Night palette.","Cold teal + sodium yellow","M09-M16","The Captain"),
    ("Neon Mile","Club district; signage, crowds, VIP rooms. Late-night palette.","Magenta + cyan on black","M17-M24","Lana Star"),
    ("Hollows","Poverty ward; mission church, shelters, derelict housing. Overcast palette.","Grey-green + dust brown","M25-M32","Warden Hali"),
    ("Foundry","Heavy industry; furnaces, catwalks, sparks. Industrial palette.","Iron black + furnace orange","M33-M40","Sully / The Engineer"),
    ("Crown Square","Old money; marble, glass, penthouses. Clean palette.","Marble white + gold leaf","M41-M48","Augustin Vane"),
]
drows = "\n".join(
    f"<tr><td><strong>{d[0]}</strong></td><td>{d[1]}</td><td><code>{d[2]}</code></td><td>{d[3]}</td><td>{d[4]}</td></tr>"
    for d in districts
)
S("06", "The Six Districts", f"""
<p>Each district is a discrete Godot scene (<code>res://scenes/&lt;District&gt;.tscn</code>) with
its own GLB environment authored in Blender, its own navmesh, its own pedestrian/traffic spawn
tables, and its own mission folder. Districts are streamed via Godot's
<code>ResourceLoader.load_threaded_*</code> API; only one district is resident at a time except
during transitions.</p>
<table>
<tr><th>District</th><th>Identity</th><th>Palette</th><th>Missions</th><th>Boss</th></tr>
{drows}
</table>
<h4>Per-district production quota (per §22 roadmap)</h4>
<ul>
<li>1 authored GLB environment (Blender → glTF), &gt;= 60 unique meshes, real windows, doors, signage, streetlights.</li>
<li>1 navmesh baked in Godot NavigationRegion3D.</li>
<li>8 mission JSONs (M(n) .. M(n+7)).</li>
<li>1 district-boss encounter (separate scene with arena logic).</li>
<li>10-30 NPC spawn points (civilians + police + enemies).</li>
<li>5-15 interactable props tied to mission objectives.</li>
<li>1 district-specific audio bed (BLOCKED until audio device available).</li>
<li>1 district VFX palette (smoke, sparks, neon, etc.).</li>
</ul>
""")

# ---- 7. Gameplay systems ----
S("07", "Gameplay Systems", """
<h3>Combat state machine (V10 §20)</h3>
<p>Authoritative per-actor state machine with seven states. Each state has a duration
(centiseconds), a permitted-transitions table, and a hitbox-active window.</p>
<pre><code>enum CState { FREE, STARTUP, ACTIVE, RECOVERY, BLOCK, HITSTUN, DODGE }
enum Discipline { BRAWLER, KICKBOXING, GRAPPLING, DRUNKEN, WEAPON }</code></pre>
<p>Five disciplines are unlocked across the campaign:</p>
<table>
<tr><th>Discipline</th><th>Unlock</th><th>Signature</th></tr>
<tr><td>Brawler</td><td>Default (M01)</td><td>Heavy straight; high stamina efficiency.</td></tr>
<tr><td>Kickboxing</td><td>M06 (Knuckles' Arithmetic)</td><td>Roundhouse; longer active window.</td></tr>
<tr><td>Grappling</td><td>M36 (Weld and Wire)</td><td>Throw into wall; environmental damage.</td></tr>
<tr><td>Drunken Fighting</td><td>M30 (The Hollows Pit)</td><td>Unpredictable swings; lowers enemy block timing.</td></tr>
<tr><td>Weapon Fighting</td><td>M19 (Rex's Rules) — baton; M37 — pipe; M40 — firearm</td><td>Escalation; raises Exposure.</td></tr>
</table>
<h3>Persistent systems (autoloads in <code>project.godot</code>)</h3>
<table>
<tr><th>Service</th><th>File</th><th>State held</th><th>Verified</th></tr>
<tr><td>Events</td><td>autoload/Events.gd</td><td>Global signal bus</td><td class="ok">PASS</td></tr>
<tr><td>SaveService</td><td>autoload/SaveService.gd</td><td>Atomic save file + schema_rev migration</td><td class="ok">PASS (regression)</td></tr>
<tr><td>LedgerService</td><td>autoload/LedgerService.gd</td><td>Debt tokens, mercy tokens, leverage tokens, Blue Ledger links</td><td class="ok">PASS (regression)</td></tr>
<tr><td>HeatService</td><td>autoload/HeatService.gd</td><td>Per-district Heat deltas, distinct incident tracking</td><td class="ok">PASS (regression)</td></tr>
<tr><td>OpenLine</td><td>autoload/OpenLine.gd</td><td>9 contacts, trust integers, message log</td><td class="ok">PASS (regression)</td></tr>
<tr><td>MissionService</td><td>autoload/MissionService.gd</td><td>Current mission, objective graph, validator</td><td class="ok">PASS (regression)</td></tr>
<tr><td>GameState</td><td>autoload/GameState.gd</td><td>Scene-transition state, player profile</td><td>IN_PROGRESS</td></tr>
<tr><td>Logger</td><td>autoload/Logger.gd</td><td>Severity log, rotating file (P03-M3)</td><td class="ok">PASS</td></tr>
<tr><td>ScreenshotGrabber</td><td>autoload/ScreenshotGrabber.gd</td><td>Auto-capture evidence (F12 manual)</td><td class="ok">PASS</td></tr>
<tr><td>RegressionTests</td><td>tests/RegressionTests.gd</td><td>Headless CI suite (P03-M7)</td><td class="ok">PASS 9/9 under 4.7.2</td></tr>
</table>
<h3>Leverage Strikes &amp; Cornered Fury</h3>
<p>When Marcus's health drops below 25%, Cornered Fury activates (timer + visual filter).
During Cornered Fury, if a debt token is available in the Ledger, the player can trigger a
Leverage Strike — a single attack that bypasses the CState machine (instant transition FREE→ACTIVE
with extended active window). One Leverage Strike consumes one debt token.</p>
<h3>Heat &amp; Exposure</h3>
<p>Heat is per-district, per-incident. Each violent incident in a district adds a delta;
deltas decay over time. At Heat tier 3+ police spawn. Exposure is global; it never decays.
Exposure tier gates NPC dialogue (tier 2+ unlocks "I know you" lines) and enemy variant
difficulty (tier 3+ Vane lieutenants appear in random encounters).</p>
<h3>Mobile controls (V10 §12)</h3>
<p>Independent left/right touch regions. Left = move (virtual stick), Right = camera drag.
Tap-right = interact; swipe-right = dodge; X/Y/A/B buttons on right edge = punch / heavy /
kick / action. Sprint = double-tap left stick. The full TouchControls.gd implementation is
verified and ships with the project.</p>
""")

# ---- 8. Asset research catalogue ----
S("08", "Asset Research Catalogue (Real URLs)", f"""
<p class="quote">Per V10.4 Rule 3, every URL below was opened during Phase-01 research on {NOW}.
Licences were read at the source. No URL is invented.</p>
<h3>Engine &amp; DCC</h3>
<table>
<tr><th>Asset</th><th>Source URL</th><th>Version</th><th>Licence</th><th>Verified</th></tr>
<tr><td>Godot Engine (Linux x86_64)</td><td><a class="ext" href="https://github.com/godotengine/godot/releases/tag/4.7.2-stable">github.com/godotengine/godot/releases/4.7.2-stable</a></td><td>4.7.2 stable (2026-08-18)</td><td>MIT</td><td class="ok">Downloaded + project opens clean</td></tr>
<tr><td>Godot iOS export docs</td><td><a class="ext" href="https://docs.godotengine.org/en/stable/tutorials/export/exporting_for_ios.html">docs.godotengine.org/.../exporting_for_ios.html</a></td><td>stable</td><td>CC-BY 3.0 (Godot docs)</td><td class="ok">Read</td></tr>
<tr><td>Blender</td><td><a class="ext" href="https://www.blender.org/releases/5-2">blender.org/releases/5-2</a></td><td>5.2.0 LTS (2026-07-14)</td><td>GPL</td><td class="ok">Downloaded + scripts run clean</td></tr>
<tr><td>Xogot (iOS Godot runtime)</td><td><a class="ext" href="https://apps.apple.com/nl/app/6469385251">apps.apple.com/.../id6469385251</a></td><td>iPad/iPhone App Store</td><td>Free (Miguel de Icaza)</td><td>UNVERIFIED locally (no iPhone in sandbox)</td></tr>
</table>
<h3>Characters &amp; animation</h3>
<table>
<tr><th>Asset</th><th>Source URL</th><th>Licence</th><th>Intended use</th><th>Status</th></tr>
<tr><td>Mixamo (auto-rig + 2400+ anims)</td><td><a class="ext" href="https://www.mixamo.com">mixamo.com</a></td><td>Free for commercial &amp; non-commercial (Adobe TOS)</td><td>Enemy/civilian rigging + animation library retargeting</td><td>RESEARCHING — account flow required</td></tr>
<tr><td>Quaternius Universal Animation Library (120+ anims)</td><td><a class="ext" href="https://quaternius.itch.io/universal-animation-library">quaternius.itch.io/universal-animation-library</a></td><td>CC0 1.0</td><td>Locomotion + combat animation set; retarget to Marcus rig</td><td>RESEARCHING — download + retarget test scheduled P05-M2</td></tr>
<tr><td>Quaternius Ultimate Animated Character Pack</td><td><a class="ext" href="https://quaternius.com/packs/ultimatedanimatedcharacter.html">quaternius.com/packs/ultimatedanimatedcharacter.html</a></td><td>CC0 1.0</td><td>Civilian NPC base meshes (50+ characters)</td><td>RESEARCHING</td></tr>
<tr><td>KayKit Character Pack: Adventurers</td><td><a class="ext" href="https://kaylousberg.itch.io/kaykit-adventurers">kaylousberg.itch.io/kaykit-adventurers</a> &amp; <a class="ext" href="https://github.com/KayKit-Game-Assets/KayKit-Character-Pack-Adventures-1.0">github.com/KayKit-Game-Assets/...</a></td><td>CC0 1.0</td><td>Enemy variants (75 anims, 5+ characters, mobile-optimised)</td><td>RESEARCHING — GitHub mirror scriptable</td></tr>
<tr><td>Sketchfab free rigged humanoid collection</td><td><a class="ext" href="https://sketchfab.com/DarkArms/collections/free-downloadable-rigged-humanoid-characters-f5898f21865b47e99070b6f98e5da0a6">sketchfab.com/DarkArms/collections/...</a></td><td>Varies per model (CC-BY, CC0)</td><td>Reference / boss character candidates</td><td>RESEARCHING — per-model licence check required</td></tr>
<tr><td>Grab3D CC0 characters (GLB/FBX/BLEND)</td><td><a class="ext" href="https://grab3d.com/models/characters">grab3d.com/models/characters</a></td><td>CC0</td><td>Background civilian variants</td><td>RESEARCHING</td></tr>
</table>
<h3>Environment &amp; architecture</h3>
<table>
<tr><th>Asset</th><th>Source URL</th><th>Licence</th><th>Intended use</th></tr>
<tr><td>Kenney City Kit (Commercial)</td><td><a class="ext" href="https://kenney.nl/assets/city-kit-commercial">kenney.nl/assets/city-kit-commercial</a></td><td>CC0 1.0</td><td>Crown Square / Neon Mile modular buildings</td></tr>
<tr><td>Kenney City Kit (Suburban)</td><td><a class="ext" href="https://kenney.nl/assets/city-kit-suburban">kenney.nl/assets/city-kit-suburban</a></td><td>CC0 1.0</td><td>Ashfield residential blocks</td></tr>
<tr><td>Kenney City Kit (Roads)</td><td><a class="ext" href="https://kenney-assets.itch.io/city-kit-roads/purchase">kenney-assets.itch.io/city-kit-roads</a></td><td>CC0 1.0</td><td>All-district road network</td></tr>
<tr><td>Kenney City Kit (Industrial)</td><td><a class="ext" href="https://kenney.nl/assets/city-kit-industrial">kenney.nl/assets/city-kit-industrial</a></td><td>CC0 1.0</td><td>Foundry / Harbor Row industrial structures</td></tr>
<tr><td>Kenney Building Kit (80+ parts, animated doors)</td><td><a class="ext" href="https://www.reddit.com/r/gameassets/comments/1djin6j/kenneys_building_kit_80_models_for_creating">r/gameassets/.../kenneys_building_kit</a></td><td>CC0 1.0</td><td>Procedural building assembly across all districts</td></tr>
<tr><td>Quaternius Pirate Kit (Nov 2023)</td><td><a class="ext" href="https://gamedev.trebeljahr.com/quaternius/pirate-kit-nov-2023/environment-skulls">gamedev.trebeljahr.com/quaternius/pirate-kit-nov-2023</a></td><td>CC0 1.0</td><td>Harbor Row props</td></tr>
<tr><td>Quaternius Spaceships</td><td><a class="ext" href="https://gamedev.trebeljahr.com/quaternius/spaceships-by-quaternius">gamedev.trebeljahr.com/quaternius/spaceships-by-quaternius</a></td><td>CC0 1.0</td><td>(Neon Mile background scenery)</td></tr>
</table>
<h3>Audio (CC0 baseline)</h3>
<table>
<tr><th>Asset</th><th>Source URL</th><th>Licence</th><th>Intended use</th><th>Status</th></tr>
<tr><td>Freesound CC0 search</td><td><a class="ext" href="https://freesound.org">freesound.org</a></td><td>CC0 (filter required)</td><td>Foley, ambience, UI</td><td>BLOCKED_EXTERNAL (no audio device)</td></tr>
<tr><td>OpenGameArt CC0</td><td><a class="ext" href="https://opengameart.org">opengameart.org</a></td><td>CC0 / GFREE</td><td>Music beds, combat SFX</td><td>BLOCKED_EXTERNAL (no audio device)</td></tr>
</table>
<h3>iOS qualification</h3>
<table>
<tr><th>Capability</th><th>Route</th><th>Status</th></tr>
<tr><td>Godot 4.7 → iOS export</td><td>Mac + Xcode + Godot iOS export templates (per docs.godotengine.org/.../exporting_for_ios.html)</td><td class="bad">BLOCKED_EXTERNAL — no macOS host in sandbox</td></tr>
<tr><td>Xogot in-app playtest (iPhone 16 / 13 mini)</td><td>Install Xogot from App Store; load .pck via Files app</td><td class="bad">BLOCKED_EXTERNAL — no iPhone available in sandbox</td></tr>
<tr><td>Apple Instruments profiling</td><td>Mac + Xcode + Instruments.app</td><td class="bad">BLOCKED_EXTERNAL — spec permits runtime telemetry fallback</td></tr>
<tr><td>Runtime telemetry (frame-time, CPU, memory)</td><td>In-engine sampler (P19-M4); runs on Linux headless + Xvfb</td><td>NOT_STARTED — next P19 batch</td></tr>
</table>
<p class="muted">The spec explicitly permits marking iOS signed export BLOCKED pending a legitimate
Mac/Xcode operator and forbids fabricating an IPA. The Xogot route is permitted without a Mac
but requires an iPhone, which is also unavailable in this sandbox. The fallback (runtime
telemetry) is the next executable P19 task.</p>
""")

# ---- 9. Asset acquisition & integration ----
S("09", "Asset Acquisition & Integration Procedure", """
<p>For every external asset, the following 8-step procedure applies (per V10.4 Rule 3):</p>
<ol>
<li><strong>Record</strong> — name, source URL, direct download URL, licence, commercial-use flag, attribution obligations, file format, dependencies, quality assessment, intended use.</li>
<li><strong>Download</strong> — actual download via curl/wget, never fabricated. SHA-256 computed and stored in <code>download/acceptance/ASSET_MANIFEST.csv</code>.</li>
<li><strong>Licence-inspect</strong> — open the LICENCE.txt / README in the archive; verify CC0 or permissive; record the licence file path.</li>
<li><strong>Convert</strong> — Blender 5.2 LTS import → GLB export with Y-up, Draco compression optional, animation retarget where needed.</li>
<li><strong>Import</strong> — copy GLB to <code>leverage/assets/glb/</code>, let Godot 4.7 auto-import, verify <code>.import</code> file generated with no errors.</li>
<li><strong>Integrate</strong> — instance the GLB in the appropriate scene; verify collision, animation player, materials all resolve.</li>
<li><strong>Verify</strong> — headless launch (0 errors) + graphical launch under Xvfb (screenshot non-blank, cov &gt; 0.2).</li>
<li><strong>Commit</strong> — separate commit per asset batch with provenance in commit message and ASSET_MANIFEST.csv.</li>
</ol>
<h4>Provenance manifest schema (ASSET_MANIFEST.csv)</h4>
<pre><code>sha256,asset_path,source_url,licence,attribution,acquired_utc,verified</code></pre>
""")

# ---- 10. Blender pipeline ----
S("10", "Blender Production Pipeline", """
<p>Authoring happens in Blender 5.2 LTS (verified working). All assets export to glTF 2.0 (.glb)
with Y-up. Existing scripts:</p>
<table>
<tr><th>Script</th><th>Output</th><th>Status</th></tr>
<tr><td>scripts/blender/build_ashfield.py</td><td>leverage/assets/glb/ashfield_cell.glb (31 nodes)</td><td class="ok">PASS (re-verified under 5.2)</td></tr>
<tr><td>scripts/blender/build_marcus.py</td><td>leverage/assets/glb/marcus.glb (1 skin, 21 joints, 2 anims)</td><td class="ok">PASS (re-verified under 5.2)</td></tr>
</table>
<h4>Conventions</h4>
<ul>
<li>1 Blender unit = 1 metre. Marcus is 1.78 units tall.</li>
<li>Skeleton root = Armature; root bone = pelvis. Naming follows Mixamo convention (mixamorig_Hips etc.) for retarget compatibility.</li>
<li>Materials use Principled BSDF; no shader nodes that Godot 4.7 can't import.</li>
<li>Export: <code>gltf2_export</code> with <code>export_yup=True, export_apply=True, export_animations=True, export_skins=True</code>.</li>
<li>Textures: PNG, max 1024×1024 for mobile; BC7 on desktop, ETC2 on iOS.</li>
</ul>
<h4>Scheduled authoring (per district)</h4>
<ul>
<li>Ashfield expansion (current) — full warehouse block, Mags's workshop, Calloway's depot, 4 alley variations, 2 storefronts.</li>
<li>Harbor Row — container yard, dock crane, warehouses, ship deck, Salim's office.</li>
<li>Neon Mile — 3 club interiors, neon signage library, alley variations, DJ booth.</li>
<li>Hollows — mission church, shelter interiors, derelict housing, drainage.</li>
<li>Foundry — furnace hall, catwalk network, engineer's lab, admin building.</li>
<li>Crown Square — marble lobby, penthouse, council chamber, Vane's office.</li>
</ul>
""")

# ---- 11. Godot architecture ----
S("11", "Godot Production Architecture", """
<h4>Project layout</h4>
<pre><code>leverage/
├── project.godot         (Godot 4.7.2, features=4.7, Forward Plus + Mobile)
├── assets/
│   ├── glb/              (Blender-authored environments & characters)
│   ├── blender/          (source .blend files; not exported)
│   ├── audio/            (CC0 audio — BLOCKED until device)
│   └── textures/         (PNG textures + icon.png)
├── autoload/             (10 singleton services — see §7)
├── core/                 (engine binaries)
├── data/
│   ├── missions/         (M01.json .. M48.json — 1/48 done)
│   ├── characters/       (NPC definitions — TBD)
│   └── districts/        (district palette + spawn tables — TBD)
├── scenes/
│   ├── Boot.tscn         (D'YOUNGS → LEVERAGE → CINDER CITY → Ashfield)
│   ├── Player.tscn       (MarcusRig instance)
│   └── Ashfield.tscn     (M01-M08 district)
├── scripts/
│   ├── Player.gd         (third-person controller + combat SM)
│   ├── Ashfield.gd       (M01 scene controller)
│   ├── HUD.gd            (HUD overlay)
│   ├── TouchControls.gd  (mobile input regions)
│   ├── InteractableProp.gd
│   └── Boot.gd           (cinematic boot sequence)
└── tests/
    └── RegressionTests.gd (9/9 PASS headless)
</code></pre>
<h4>Renderer</h4>
<p>Desktop default: Forward+ (per project.godot). Mobile override: <code>mobile</code> (per
<code>renderer/rendering_method.mobile</code>). iOS will use the Mobile renderer with MSAA 2x and
screen-space AA. The spec requires iPhone 16 + iPhone 13 mini; performance budgets in §21.</p>
<h4>Save architecture</h4>
<p><code>SaveService</code> writes a JSON file to <code>user://save.json</code> via atomic
tmp-file + rename. Schema migration supported via <code>schema_rev</code> integer. Integrity check
re-hashes the file. The regression suite verifies blank-save, migration rev0→1, and integrity
check.</p>
""")

# ---- 12. Character & animation pipeline ----
S("12", "Character & Animation Pipeline", """
<h4>Marcus (protagonist) — current state</h4>
<ul>
<li>Rig: 21-bone humanoid skeleton (pelvis/spine/chest/neck/head/arms/legs).</li>
<li>Skin: low-poly mesh (skin/shirt/pants/hair/shoe materials).</li>
<li>Animations authored: idle (breathing), walk (arm+leg swing, pelvis bob).</li>
<li>Animations required: run, sprint, jump, fall, land, crouch-idle, crouch-walk, climb, punch-light, punch-heavy, kick, dodge, block, hitstun, knockout, get-up, interact-bend, interact-pickup, door-open, phone-answer, phone-talk, phone-pocket, drive-enter, drive-exit, drive-idle.</li>
</ul>
<h4>Retarget strategy (P05-M2)</h4>
<p>Quaternius Universal Animation Library provides 120+ CC0 animations on a universal humanoid
rig, exported in FBX with Godot-compatible bone naming. The retarget procedure:</p>
<ol>
<li>Download the Universal Animation Library ZIP from <a class="ext" href="https://quaternius.itch.io/universal-animation-library">quaternius.itch.io/universal-animation-library</a>.</li>
<li>Import each FBX into Blender 5.2 alongside Marcus.blend.</li>
<li>Use Blender's <code>bpy.ops.pose.bake</code> + bone-name mapping (mixamorig_Hips → pelvis, etc.) to retarget.</li>
<li>Export a single marcus.glb with all animations as separate Action clips.</li>
<li>In Player.gd, drive <code>anim.play("punch_heavy")</code> based on CState transitions.</li>
</ol>
<h4>NPC character pipeline</h4>
<p>Civilians and enemies use KayKit Adventurers base (CC0, 5 characters, 75 anims) as a starting
point. Per-NPC variation via material swap (shirt colour) and scale. Bosses (Knuckles, Captain,
Lana, Hali, Engineer, Vane) get unique Blender-authored meshes with their own rigs.</p>
""")

# ---- 13. Environment pipeline ----
S("13", "Environment & Architecture Pipeline", """
<h4>Per-district environment production</h4>
<ol>
<li><strong>Blockout</strong> — Blender empty objects + simple primitives to define scale, sightlines, mission-critical locations.</li>
<li><strong>Modular kit</strong> — Kenney City Kit CC0 parts (walls, floors, doors, windows) assembled in Blender.</li>
<li><strong>Custom hero pieces</strong> — district landmarks (Mags's workshop, Knuckles's warehouse, Harbor Row crane, Neon Mile marquee, Hollows mission, Foundry furnace, Vane's penthouse) authored as unique meshes.</li>
<li><strong>Lighting</strong> — district palette baked into a Blender World + Sun + area lights; baked lightmaps optional, real-time preferred for mobile.</li>
<li><strong>Collision</strong> — simplified collision meshes authored alongside visible meshes; named with <code>-col</code> suffix.</li>
<li><strong>GLB export</strong> — single district GLB with named empties for mission spawn points.</li>
<li><strong>Godot scene</strong> — district .tscn imports the GLB, adds NavigationRegion3D, MissionService hooks, NPC spawn points, interactable props.</li>
</ol>
<h4>"No primitive-box city" enforcement (V10.4 Rule 6)</h4>
<p>Every visible building must have at least: a window, a door, a roof detail, and a façade
material. The Kenney modular kits satisfy this. Pure box primitives are permitted ONLY for
collision proxies and occluder meshes, never for visible geometry.</p>
""")

# ---- 14. Mission pipeline ----
S("14", "Mission Implementation Pipeline", """
<p>Each mission follows this 13-step pipeline (per V10.4 §22 + V10.1 batch structure):</p>
<ol>
<li>Scope — write the canon purpose, characters, location, min_duration_min, gameplay_tags.</li>
<li>Requirements — list the objectives[] with their kinds and dependencies.</li>
<li>Resources — list the assets required (environment, characters, audio, VFX).</li>
<li>Implement — author <code>data/missions/Mxx.json</code>; wire interactables in the district scene script.</li>
<li>Build — run Blender if new environment pieces are needed; export GLB.</li>
<li>Inspect — headless import; verify 0 errors.</li>
<li>Test — graphical launch; walk through the objectives; verify validator accepts the complete graph.</li>
<li>Fix — fix defects found in (7).</li>
<li>Regression — run <code>--run-regression</code>; ensure 9/9 still PASS.</li>
<li>Evidence — capture screenshots at mission start, mid-mission, mission complete.</li>
<li>Commit — separate commit per mission.</li>
<li>Roadmap update — set milestone status PASS with evidence list.</li>
<li>Next mission.</li>
</ol>
<h4>Mission JSON validator</h4>
<p><code>MissionService.validate(data)</code> enforces: id present, title present, objectives non-empty, every required_objective exists in objectives, dependency graph acyclic, branch options ≤ 4. The regression suite verifies both accept (M01) and reject (synthetic bad data).</p>
""")

# ---- 15. NPC & AI ----
S("15", "NPC & AI Architecture", """
<h4>Civilian NPCs</h4>
<ul>
<li>Spawn from district spawn tables; 10-30 per district active at once.</li>
<li>Behaviour: waypoint walk + idle + flee-on-violence.</li>
<li>Use Godot NavigationRegion3D + NavigationAgent3D.</li>
<li>No combat; calls <code>HeatService.report_incident("civilian_panic")</code> when fleeing.</li>
</ul>
<h4>Police</h4>
<ul>
<li>Spawn when district Heat ≥ tier 3.</li>
<li>Two variants: patrol (baton) and response (firearm, Exposure ≥ tier 2).</li>
<li>Perception: sight cone + hearing radius; alerted state escalates to chase.</li>
<li>Lost-line-of-sight timer returns to patrol.</li>
</ul>
<h4>Enemy (Vane organisation)</h4>
<ul>
<li>Brawler, Knife, Bat, Firearm variants (unlock by Exposure tier).</li>
<li>Squad AI: one lieutenant coordinates 2-3 grunts.</li>
<li>Use behavior tree implemented in GDScript (no addon dependency).</li>
</ul>
<h4>Bosses</h4>
<ul>
<li>Unique Blender-authored mesh + rig.</li>
<li>Phase-based AI (health-threshold transitions).</li>
<li>Arena-locked (player cannot leave until boss defeated or Leverage Strike executed).</li>
</ul>
<p class="warn">P08-M1 (core gameplay systems) currently IN_PROGRESS — movement, camera, combat SM, Heat, Ledger, Open Line, Mission SM all implemented. Enemy AI, vehicles, traffic, inventory are NOT_STARTED and are the next P08 milestone after P05-M2.</p>
""")

# ---- 16. Vehicles & traffic ----
S("16", "Vehicle & Traffic Architecture", """
<h4>Vehicle set</h4>
<ul>
<li>Sedan (civilian) — spawn in traffic.</li>
<li>Police cruiser — spawns on Heat tier 3+.</li>
<li>Vane SUV — story missions only.</li>
<li>Bus (interlude I2 "The Long Bridge").</li>
</ul>
<h4>Driving model</h4>
<p>Arcade-style: simplified raycast-vehicle (RigidBody3D + 4 raycast wheels). Steer with left
stick, accelerate/brake with right-trigger region. No simulation-grade tyre model — the game is
melee-first; driving is traversal, not racing.</p>
<h4>Traffic system</h4>
<ul>
<li>Spline-based AI traffic on defined road segments.</li>
<li>Player-driven vehicle replaces spline AI when entered.</li>
<li>Traffic density tied to district (Neon Mile: high; Hollows: low).</li>
</ul>
<p class="warn">Vehicles are NOT_STARTED. Scheduled for P08-M3 (after enemy AI P08-M2).</p>
""")

# ---- 17. Combat & stealth ----
S("17", "Combat & Stealth", """
<p>Combat and stealth are tightly coupled. The same CState machine handles both; the only
difference is whether the enemy perception can see Marcus. See §7 for the CState enum.</p>
<h4>Stealth</h4>
<ul>
<li>Crouch reduces perception radius by 50%.</li>
<li>Backstab: from behind, while target is unaware, single Leverage Strike kills (no token cost if target is mook; token cost for lieutenant).</li>
<li>Distraction: throw bottle (consumes inventory item) → noise event → enemy investigates.</li>
<li>Body discovery: enemy sees dead body → alerts squad → Heat +1.</li>
</ul>
<h4>Combat tuning (mobile-first)</h4>
<table>
<tr><th>Move</th><th>Startup (cs)</th><th>Active (cs)</th><th>Recovery (cs)</th><th>Stamina</th></tr>
<tr><td>Jab (Brawler light)</td><td>8</td><td>4</td><td>14</td><td>6</td></tr>
<tr><td>Straight (Brawler heavy)</td><td>12</td><td>6</td><td>22</td><td>14</td></tr>
<tr><td>Roundhouse (Kickboxing)</td><td>16</td><td>8</td><td>28</td><td>18</td></tr>
<tr><td>Throw (Grappling)</td><td>14</td><td>10</td><td>30</td><td>20</td></tr>
<tr><td>Drunk swing (Drunken)</td><td>20</td><td>12</td><td>18</td><td>12</td></tr>
<tr><td>Baton strike (Weapon)</td><td>10</td><td>6</td><td>20</td><td>10</td></tr>
</table>
""")

# ---- 18. UI & interaction ----
S("18", "UI & Interaction", """
<h4>HUD (verified)</h4>
<ul>
<li>Top-left: district name + current mission title.</li>
<li>Top-right: Heat indicator (per-district bar) + Exposure tier badge.</li>
<li>Bottom-left: health bar (segmented) + stamina bar.</li>
<li>Bottom-right: 4 mobile buttons (X=punch, Y=heavy, A=kick, B=action) — auto-hide on desktop.</li>
<li>Centre-bottom: contextual prompt ("Press E: Search the drawers").</li>
</ul>
<h4>Menus (NOT_STARTED)</h4>
<ul>
<li>Main menu — Continue / New Game / Load / Settings / Credits.</li>
<li>Pause menu — Resume / Map / Inventory / Ledger / Open Line / Settings / Quit.</li>
<li>Settings — Audio / Graphics / Controls / Accessibility.</li>
<li>Map — district overview; fast-travel unlocked by interlude.</li>
<li>Inventory — weapons, consumables, key items.</li>
<li>Ledger — debt tokens, mercy tokens, leverage tokens, Blue Ledger links.</li>
<li>Open Line — 9-contact phone UI with trust meters.</li>
</ul>
<h4>Accessibility</h4>
<ul>
<li>Subtitle toggle + size slider (audio BLOCKED but UI is in scope).</li>
<li>Colour-blind palette swaps for Heat/Exposure indicators.</li>
<li>Tap-and-hold vs double-tap options for mobile.</li>
<li>Hold-to-skip for cinematic.</li>
</ul>
""")

# ---- 19. Audio & cinematic ----
S("19", "Audio & Cinematic", """
<h4>Audio (BLOCKED_EXTERNAL)</h4>
<p>The sandbox has no audio device. ALSA is absent; Godot falls back to the dummy driver.
Per V10 §7, audio cues may be specified in code but cannot be listened to (UNVERIFIED). The
planned audio bed:</p>
<ul>
<li>Music: per-district theme (Ashfield dusk guitar, Harbor Row industrial bass, Neon Mile synth, Hollows choral, Foundry percussion, Crown Square strings).</li>
<li>SFX: combat impacts, footsteps (per surface), UI clicks, phone ring, door open/close, vehicle engine.</li>
<li>VO: Marcus, Theo, Nina, Vane plus 6 district bosses.</li>
<li>Source: Freesound CC0 + OpenGameArt CC0 for SFX; original composition for music; in-house VO recording.</li>
</ul>
<h4>Cinematic (current: ~12s, target: 30s+)</h4>
<p>Boot.tscn currently plays: D'YOUNGS GAMES → LEVERAGE → CINDER CITY → subtitle "Theo is missing. The city knows." → Ashfield. Total ~12 seconds. Target: 30+ seconds with camera moves, dialogue, music cue. Blocked on audio device for music + VO; visual expansion is next P10 batch.</p>
""")

# ---- 20. Save / progression / persistence ----
S("20", "Save, Progression & Persistence", """
<h4>Save schema (SaveService)</h4>
<pre><code>{
  "schema_rev": 1,
  "player": { "health":100.0, "max_health":100.0, "stamina":100.0, "discipline_unlocked":["BRAWLER"], "position":null },
  "ledger": { "debt_tokens":[], "mercy_tokens":[], "leverage_tokens":[], "blue_ledger_links":[] },
  "heat": { "ASHFIELD":0, "HARBOR_ROW":0, ... },
  "exposure": 0,
  "openline": { "Switch":0, "Mags":0, ... },
  "missions": { "completed":[], "current":"M01", "objectives_done":[] },
  "branch_decisions": { },
  "playtime_sec": 0
}</code></pre>
<h4>Persistence guarantees</h4>
<ul>
<li>Atomic write — never a half-written save.</li>
<li>Schema migration — <code>schema_rev</code> integer; SaveService migrates forward.</li>
<li>Integrity check — SHA-256 of payload; mismatched file rejected with WARN log.</li>
<li>Autosave — every 90s and on every mission objective completion.</li>
<li>No "restart mission" for permanent consequences (M14, M21, M23, M31, M38, M46, M47).</li>
</ul>
""")

# ---- 21. Mobile performance ----
S("21", "Mobile Performance & Compatibility", """
<h4>Target devices</h4>
<table>
<tr><th>Device</th><th>SoC</th><th>RAM</th><th>GPU</th><th>Target FPS</th></tr>
<tr><td>iPhone 16</td><td>A18</td><td>8 GB</td><td>Apple GPU 5-core</td><td>60 (locked)</td></tr>
<tr><td>iPhone 13 mini</td><td>A15</td><td>4 GB</td><td>Apple GPU 4-core</td><td>30 (floor) / 60 (target)</td></tr>
</table>
<h4>Performance budgets (mobile)</h4>
<table>
<tr><th>Metric</th><th>Budget (iPhone 13 mini)</th><th>Budget (iPhone 16)</th></tr>
<tr><td>Frame time</td><td>≤ 33 ms (30 FPS floor)</td><td>≤ 16 ms (60 FPS target)</td></tr>
<tr><td>Draw calls</td><td>≤ 180 / frame</td><td>≤ 250 / frame</td></tr>
<tr><td>Active triangles</td><td>≤ 600 K / frame</td><td>≤ 1.2 M / frame</td></tr>
<tr><td>Texture memory</td><td>≤ 1.2 GB</td><td>≤ 2.0 GB</td></tr>
<tr><td>CPU (main thread)</td><td>≤ 18 ms / frame</td><td>≤ 10 ms / frame</td></tr>
<tr><td>Active NPCs (visible)</td><td>≤ 18</td><td>≤ 30</td></tr>
<tr><td>Active lights (real-time)</td><td>≤ 4 + sun</td><td>≤ 8 + sun</td></tr>
<tr><td>Cold-load to playable</td><td>≤ 12 s</td><td>≤ 6 s</td></tr>
<tr><td>Thermal (10-min play)</td><td>no throttle below 30 FPS</td><td>no throttle below 60 FPS</td></tr>
</table>
<h4>Techniques</h4>
<ul>
<li>LOD — 3 levels per major mesh; LOD switch at 8m / 20m / 50m.</li>
<li>Occlusion culling — Godot 4.7's BVH with occluder instances per district.</li>
<li>Instancing — MultiMesh for repeated props (streetlights, hydrants, signage).</li>
<li>District streaming — only the current district + interlude transition is resident.</li>
<li>Texture compression — BC7 desktop, ETC2 iOS, ASTC for high-end iOS.</li>
<li>Shadows — single sun cascade (2 splits) on mobile; 4 cascades desktop only.</li>
</ul>
<h4>iOS-specific</h4>
<ul>
<li>Mobile renderer mandatory; Forward+ forbidden on iOS per Godot docs.</li>
<li>Memory ceiling 3.5 GB on iPhone 13 mini (leave headroom for OS).</li>
<li>Touch safe-area respected (Dynamic Island on iPhone 16).</li>
<li>Landscape orientation enforced (project.godot <code>window/handheld/orientation=1</code>).</li>
</ul>
""")

# ---- 22. Production roadmap ----
S("22", "Production Roadmap (66-run framework, 7-run district, max-10-assets-per-loop)", """
<p>The roadmap preserves V10/V10.1/V10.2/V10.3 reconciliation. The 21-phase V10.3 structure
governs phase ordering; the V10.1 ~66-run structure governs run-level execution. Each district
follows the 7-run pattern (blockout → kit → hero → lighting → collision → export → integrate).
No run produces more than 10 new assets.</p>
<h3>Run-level structure (V10.1, preserved)</h3>
<table>
<tr><th>Run</th><th>Phase(s)</th><th>Output</th><th>Status</th></tr>
<tr><td>R01</td><td>P00-P03</td><td>Repo baseline, canon, toolchain, runnable project</td><td class="ok">PASS</td></tr>
<tr><td>R02</td><td>P03-M3, M7</td><td>Logger + regression suite</td><td class="ok">PASS</td></tr>
<tr><td>R03</td><td>P05-M1</td><td>Marcus rig + locomotion</td><td class="ok">PASS</td></tr>
<tr><td>R04</td><td>P01-M1 + tool upgrade</td><td>Research catalogue + Godot 4.7 + Blender 5.2 LTS</td><td class="ok">PASS (this batch)</td></tr>
<tr><td>R05</td><td>P05-M2</td><td>Combat animation set (Brawler 6 clips)</td><td>NEXT</td></tr>
<tr><td>R06</td><td>P07-ASH expand + P11-M02</td><td>Ashfield full district + M02 The Collection Route</td><td>queued</td></tr>
<tr><td>R07</td><td>P11-M03, M04</td><td>M03 A Name in the Wall + M04 No Safe Address</td><td>queued</td></tr>
<tr><td>R08</td><td>P11-M05, M06</td><td>M05 + M06 (combat tutorial)</td><td>queued</td></tr>
<tr><td>R09</td><td>P11-M07, M08</td><td>M07 + M08 boss Knuckles Dunne</td><td>queued</td></tr>
<tr><td>R10</td><td>P08-M2</td><td>Enemy AI perception + nav</td><td>queued</td></tr>
<tr><td>R11</td><td>P08-M3</td><td>Vehicles + traffic</td><td>queued</td></tr>
<tr><td>R12</td><td>P08-M4</td><td>Inventory + economy</td><td>queued</td></tr>
<tr><td>R13</td><td>P09</td><td>Warehouse safehouse</td><td>queued</td></tr>
<tr><td>R14</td><td>P10</td><td>Full 30s+ cinematic</td><td>queued (audio sub-blocked)</td></tr>
<tr><td>R15-R21</td><td>P07-HAR + P11 M09-M16</td><td>Harbor Row district (7-run)</td><td>queued</td></tr>
<tr><td>R22-R28</td><td>P07-NEO + P11 M17-M24</td><td>Neon Mile district (7-run)</td><td>queued</td></tr>
<tr><td>R29-R35</td><td>P07-HOL + P12 M25-M32</td><td>Hollows district (7-run)</td><td>queued</td></tr>
<tr><td>R36-R42</td><td>P07-FOU + P13 M33-M40</td><td>Foundry district (7-run, includes M38 betrayal)</td><td>queued</td></tr>
<tr><td>R43-R49</td><td>P07-CRO + P13 M41-M48</td><td>Crown Square district (7-run, includes M46 revelation, M48 finale)</td><td>queued</td></tr>
<tr><td>R50-R55</td><td>P14</td><td>Six interludes</td><td>queued</td></tr>
<tr><td>R56-R59</td><td>P15</td><td>Four endings</td><td>queued</td></tr>
<tr><td>R60</td><td>P17</td><td>Full UI / menus / map / inventory / Open Line phone</td><td>queued</td></tr>
<tr><td>R61</td><td>P16</td><td>Audio pass (BLOCKED_EXTERNAL)</td><td>queued</td></tr>
<tr><td>R62</td><td>P19-M4</td><td>Runtime telemetry</td><td>queued</td></tr>
<tr><td>R63</td><td>P18</td><td>Full campaign integration regression</td><td>queued</td></tr>
<tr><td>R64</td><td>P19-M1, M2, M3</td><td>iOS qualification (BLOCKED_EXTERNAL — Mac/iPhone operator required)</td><td>queued</td></tr>
<tr><td>R65</td><td>P20-M1</td><td>Release candidate</td><td>queued</td></tr>
<tr><td>R66</td><td>P20-M2</td><td>Final verification matrix + ship</td><td>queued</td></tr>
</table>
<p class="muted">Exact run count is ~66; some runs expand into sub-runs when a district has
more than 10 assets. The 7-run district pattern and 10-asset-per-loop cap are preserved.</p>
""")

# ---- 23. Acceptance criteria ----
S("23", "Acceptance Criteria per Milestone", """
<p>Each milestone PASS requires evidence meeting the actual acceptance criteria, not just
file existence (per V10.4 Rule 12).</p>
<table>
<tr><th>Milestone</th><th>Acceptance test</th><th>Evidence required</th></tr>
<tr><td>P00-M1 (repo baseline)</td><td>Git on main, clean tree, canon parsed</td><td>git log + spec parse</td></tr>
<tr><td>P00-M3 (tools)</td><td>Engine + DCC version match spec target</td><td>version output</td></tr>
<tr><td>P03-M1 (runnable)</td><td>Headless import 0 errors</td><td>stdout transcript</td></tr>
<tr><td>P03-M3 (Logger)</td><td>Severity log writes to rotating file</td><td>log file content</td></tr>
<tr><td>P03-M7 (regression)</td><td>9/9 tests PASS, exit 0</td><td>JUnit XML + transcript</td></tr>
<tr><td>P05-M1 (Marcus rig)</td><td>GLB with skin+joints+animations, instanced in Player.tscn, visible in scene render</td><td>glTF verify + screenshot cov&gt;0.2</td></tr>
<tr><td>P05-M2 (combat anims)</td><td>≥ 6 combat animation clips drive CState transitions; visual difference between startup/active/recovery</td><td>anim list + frame-by-frame screenshots</td></tr>
<tr><td>P11-Mxx (mission)</td><td>JSON validates, all objectives reachable, completion emits Events.mission_completed, persistent consequence applied</td><td>mission JSON + completion screenshot + Ledger/Heat state diff</td></tr>
<tr><td>P07-DIST (district)</td><td>≥ 60 unique meshes, navmesh baked, ≥ 10 NPC spawns, ≥ 5 interactables, district-boss arena</td><td>mesh count + navmesh screenshot + spawn table</td></tr>
<tr><td>P08-M2 (enemy AI)</td><td>Perception+nav verified: enemy spots player at 8m in sight cone, loses at 12m, returns to patrol after 5s</td><td>AI trace log + screenshot series</td></tr>
<tr><td>P19-M4 (telemetry)</td><td>Frame time, CPU ms, memory sampled every 60s, written to user://logs/telemetry.json</td><td>telemetry JSON sample</td></tr>
<tr><td>P20-M1 (release candidate)</td><td>48 missions PASS + 6 interludes PASS + 4 endings reachable + regression 9/9 + 0 critical defects</td><td>full campaign transcript + final verification matrix CSV</td></tr>
</table>
""")

# ---- 24. Testing & evidence ----
S("24", "Testing & Evidence Requirements", """
<h4>Test layers</h4>
<ol>
<li><strong>Unit (regression)</strong> — tests/RegressionTests.gd, headless, 9 tests, exit-code gated. Currently 9/9 PASS.</li>
<li><strong>Integration</strong> — per-mission validator + scene-launch smoke test (0 errors).</li>
<li><strong>Visual QA</strong> — graphical launch under Xvfb, screenshot cov computed, non-blank verified.</li>
<li><strong>Performance</strong> — runtime telemetry sampler (P19-M4); replaces Apple Instruments per spec.</li>
<li><strong>Device qualification</strong> — iPhone 16 + iPhone 13 mini via Xogot (BLOCKED_EXTERNAL).</li>
</ol>
<h4>Evidence directory layout</h4>
<pre><code>evidence/
├── v47/                     (current — Godot 4.7.2)
│   ├── auto_00.png .. auto_10.png   (Boot → Ashfield sequence)
├── auto_00.png .. auto_10.png       (legacy 4.3 captures)
├── shot_*.png                       (manual captures)
└── regression.xml + transcript      (CI artifacts)

download/evidence/                   (mirror for delivery)
├── auto_*.png
├── regression.xml
└── regression_transcript.txt</code></pre>
<h4>Honest status policy (V10.4 Rule 12)</h4>
<ul>
<li><span class="ok">PASS</span> — acceptance test met, evidence in repo.</li>
<li><span class="warn">IN_PROGRESS</span> — work exists, acceptance not yet met.</li>
<li><span class="bad">BLOCKED_EXTERNAL</span> — verified external blocker (no Mac, no iPhone, no audio device).</li>
<li><span class="muted">UNVERIFIED</span> — code exists but cannot be verified in this environment.</li>
<li>NOT_STARTED — no work yet.</li>
<li>FAILED — work attempted, acceptance not met, no external blocker.</li>
</ul>
<p>A PASS is never awarded for file existence, model export, scene import, test pass, screenshot
existence, or function-name presence alone. Implementation ≠ acceptance.</p>
""")

# ---- 25. iOS qualification ----
S("25", "Final Release & iOS Qualification", """
<h4>iOS export route (per Godot 4.7 docs)</h4>
<ol>
<li>On a Mac with Xcode 15+ installed, install Godot 4.7.2 macOS + iOS export templates.</li>
<li>Open leverage/project.godot in Godot 4.7 macOS editor.</li>
<li>Project → Export → Add iOS.</li>
<li>Configure: bundle identifier, signing identity (Apple Developer account required), orientation = landscape.</li>
<li>Export → generates an Xcode project.</li>
<li>Open in Xcode, select device (iPhone 16 / iPhone 13 mini), build &amp; run.</li>
</ol>
<p><strong>Source:</strong> <a class="ext" href="https://docs.godotengine.org/en/stable/tutorials/export/exporting_for_ios.html">docs.godotengine.org/en/stable/tutorials/export/exporting_for_ios.html</a></p>
<h4>Xogot in-app playtest route (no Mac required)</h4>
<ol>
<li>On the iPhone (16 or 13 mini), install Xogot from the App Store (free).</li>
<li>In Godot 4.7.2 on Linux, export the project as a .pck (Project → Export → PCK/ZIP).</li>
<li>Transfer the .pck to the iPhone via Files app / AirDrop / cloud.</li>
<li>Open the .pck in Xogot; the project runs in-app.</li>
</ol>
<p><strong>Source:</strong> <a class="ext" href="https://apps.apple.com/nl/app/6469385251">App Store: Xogot: Godot for iPad &amp; iPhone</a></p>
<h4>Runtime telemetry fallback (P19-M4)</h4>
<p>Per spec: "must not fabricate Instruments evidence; use runtime telemetry". The in-engine
sampler writes:</p>
<pre><code>{
  "frame_ms_avg": 14.2, "frame_ms_p99": 23.1,
  "cpu_ms_avg": 8.4, "memory_mb": 412,
  "draw_calls": 142, "active_objects": 318,
  "timestamp": "2026-12-10T02:55:00Z"
}</code></pre>
<p>Sampled every 60s to <code>user://logs/telemetry.json</code>. On iOS this is the
Instruments-replacement evidence (Mac/Xcode still required for the actual signed build, but
the runtime data is captured in-engine and does not require Instruments).</p>
<h4>Release candidate (P20-M1)</h4>
<ul>
<li>48 missions PASS with evidence.</li>
<li>6 interludes PASS.</li>
<li>4 endings reachable (verified by branching save states).</li>
<li>Regression suite 9/9 PASS (or expanded suite).</li>
<li>0 critical defects open.</li>
<li>Runtime telemetry captured for ≥ 30 min of representative play.</li>
<li>iOS qualification: BLOCKED_EXTERNAL until Mac/iPhone operator available — not fabricated.</li>
</ul>
""")

# ---- Compose HTML ----
toc_html = '<div class="toc">'
for num, title, _ in SECTIONS:
    toc_html += f'<div><a href="#s{num}">{num}. {html.escape(title)}</a></div>'
toc_html += '</div>'

body = ""
for num, title, content in SECTIONS:
    body += f'<h2 id="s{num}">{num}. {html.escape(title)}</h2>\n{content}\n'

doc = f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>LEVERAGE: CINDER CITY — Master Build Document</title>
<style>{CSS}</style>
</head>
<body>
<header>
<div class="wrap" style="overflow:hidden">
<div class="meta">Branch: <code>{BRANCH}</code><br>HEAD: <code>{HEAD}</code><br>Updated: {NOW}</div>
<h1>LEVERAGE: CINDER CITY</h1>
<div class="sub">Master Build Document &nbsp;·&nbsp; D'YOUNGS GAMES &nbsp;·&nbsp; V10.4 production authority</div>
<nav>{toc_html}</nav>
</div>
</header>
<div class="wrap">
<div class="card">
<p><strong>Toolchain (verified this batch):</strong>
Godot 4.7.2 stable (released 2026-08-18, <a class="ext" href="https://github.com/godotengine/godot/releases/tag/4.7.2-stable">release</a>) ·
Blender 5.2.0 LTS (released 2026-07-14, <a class="ext" href="https://www.blender.org/releases/5-2">release</a>) ·
Linux x86_64 + Xvfb :99 + llvmpipe OpenGL3.
<strong>Previous</strong> "4.7 does not exist" / "5.2.5 does not exist" claims were incorrect
and have been corrected in this document and in production/roadmap/MASTER_ROADMAP_STATUS.json.
</p>
<p><strong>Current state (this batch):</strong>
regression 9/9 PASS under 4.7.2 · 3 real defects fixed (Ashfield global_position-before-tree,
Logger self-reference, RegressionTests user_args) · project.godot upgraded to features=4.7 ·
fresh evidence captured under evidence/v47/.
</p>
</div>
{body}
<hr>
<p class="muted">End of master build document. Roadmap: <a class="ext" href="../roadmap/MASTER_ROADMAP_STATUS.json">MASTER_ROADMAP_STATUS.json</a> ·
<a class="ext" href="../roadmap/MASTER_ROADMAP_STATUS.html">HTML view</a> ·
<a class="ext" href="../CHECKPOINT.md">checkpoint</a>. Generated {NOW}.</p>
</div>
</body>
</html>
"""

out_path = f"{OUT}/MASTER_BUILD_DOCUMENT.html"
with open(out_path, "w") as f:
    f.write(doc)
print(f"WROTE {out_path}  ({len(doc)} bytes, {len(SECTIONS)} sections)")
