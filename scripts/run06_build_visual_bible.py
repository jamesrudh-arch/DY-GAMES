#!/usr/bin/env python3
"""
run06_build_visual_bible.py — Run 06: Local references and visual bible
LEVERAGE: CINDER CITY · 66-Run Roadmap Run 06

Compiles research on Port Harcourt/Niger Delta architecture, roads, markets,
people, clothes, signs, transport, boats, vegetation, weather, industry and
sound into:
  - Six district reference boards
  - Material atlas (extends existing 5 PBR sets)
  - Character sheets (extends 15 principal characters)
  - Quality rubric (V10 §12 5-point scale)

Outputs:
  production/research-register/VISUAL_BIBLE.json
  production/research-register/VISUAL_BIBLE.md
  production/research-register/DISTRICT_REFERENCE_BOARDS.json
  production/research-register/QUALITY_RUBRIC.json
"""
import json, os

OUT_DIR = "/home/z/my-project/production/research-register"
os.makedirs(OUT_DIR, exist_ok=True)

# ---------- District reference boards ----------
# Based on V10 canon + research on Port Harcourt / Niger Delta
district_boards = [
    {
        "district_id": "D1",
        "district_name": "Ashfield",
        "missions": "M01-M08",
        "real_world_reference": "Port Harcourt residential neighborhoods (Mile 1, Mile 3, Diobu)",
        "geography": "Flat lowland, residential blocks, workshop lanes, market streets, tenements, collection depots. Warehouse home is the safehouse anchor.",
        "architecture": {
            "building_families": ["Bungalow compounds", "Two-storey tenement blocks", "Workshop sheds (corrugated iron)", "Market stalls (open-front)", "Brick warehouse (M01 safehouse)"],
            "materials": ["Concrete block walls (painted or raw)", "Corrugated metal roofing", "Wooden doors with metal grilles", "Louvered windows with security bars", "Cement floors"],
            "colors": ["Faded pastel walls (cream, mint, peach)", "Rust-red corrugated roofs", "Concrete grey", "Bold hand-painted signs (yellow, red, blue)"],
            "details": ["Exposed plumbing runs", "Satellite dishes on poles", "Clothes lines on balconies", "Potted plants", "Sand-filled bags at foundations (rain)"]
        },
        "roads": {
            "hierarchy": "Main road (2-lane asphalt) → side streets (paved but patched) → alleyways (dirt or broken concrete)",
            "condition": "Frequent potholes patched with gravel; open drainage channels along edges; manhole covers missing in places",
            "markings": "Faded lane markings, hand-painted crosswalks, stop signs bent or missing"
        },
        "transport": ["Danfo minibuses (yellow)", "Keke Marwa (tricycle)", "Okada (motorcycle taxi)", "Private sedans", "Push carts for goods"],
        "people": {
            "clothing": ["T-shirts + trousers (men)", "Ankara wrappers + blouses (women)", "Senator wear for older men", "Hijab for Muslim women", "Work clothes for labourers"],
            "demographics": "Mix of families, market traders, day labourers, okada riders, students"
        },
        "vegetation": ["Palm trees along main road", "Potted plants on verandas", "Weeds in drainage", "Banana plants in yards"],
        "weather": {
            "dry_season": "Nov-Mar, harmattan dust haze, 28-32°C, low humidity mornings",
            "wet_season": "Apr-Oct, heavy afternoon downpours, 25-30°C, 80%+ humidity, standing water in drains",
            "transitions": "Sudden rain squalls; puddles persist; streets flood briefly"
        },
        "audio": {
            "ambience": "Traffic hum, market chatter, distant generators, occasional music from shops",
            "specific": "Danfo horns, keke bells, okada engines, hawker calls, rain on corrugated roofs"
        },
        "lighting": {
            "day": "Bright tropical sun, hard shadows, haze from harmattan or humidity",
            "night": "Warm streetlight pools, shop neon, security floodlights, dark alleys",
            "wet": "Reflective surfaces, diffused light, dramatic cloud formations"
        },
        "mission_anchors": ["M01: Warehouse home (safehouse)", "M02: Collection route", "M05-M06: Knuckles' Arithmetic", "M08: Knuckles Dunne boss"]
    },
    {
        "district_id": "D2",
        "district_name": "Harbor Row",
        "missions": "M09-M16",
        "real_world_reference": "Port Harcourt waterfront, Buguma, Bonny Island docks, Niger Delta creeks",
        "geography": "Tidal waterfront, working docks, cranes, freight yards, service roads, boatyards, worker housing, floating warehouses. Creek and river routes connect to open water.",
        "architecture": {
            "building_families": ["Warehouse sheds (corrugated steel)", "Container storage yards", "Crane gantries", "Boatyards (open-sided timber)", "Floating stilt structures (Makoko-inspired)", "Worker housing (concrete block)"],
            "materials": ["Corroded steel cladding", "Concrete piers", "Timber boardwalks", "Rope and chain rigging", "Painted steel containers"],
            "colors": ["Rust orange, marine green, harbour grey", "Container reds/blues/yellows", "Weathered wood", "Black tar patches"]
        },
        "roads": "Cobblestone quays, concrete service roads, dirt paths between container stacks",
        "transport": ["Service boats (outboard motor)", "Trawlers (larger)", "Dugout canoes (small)", "Forklifts and reach stackers", "Container trucks"],
        "people": {
            "clothing": ["Dock worker overalls + boots", "Fishermen in shorts + singlets", "Boat captains in captain caps", "Stevedores with gloves"],
            "demographics": "Dock workers, fishermen, boat operators, customs officers, dockside traders"
        },
        "vegetation": ["Mangrove fringe at waterline", "Salt-tolerant grasses", "Driftwood debris"],
        "weather": {
            "tidal": "Tide cycles affect dock operations; low tide exposes mud banks; high tide floods low piers",
            "wet_season": "Heavy rain reduces visibility; slick decks; rope and metal become treacherous",
            "storms": "Squalls off the Atlantic; sudden wind; lightning over the water"
        },
        "audio": {
            "ambience": "Lapping water, distant ship horns, crane hydraulics, seagull cries",
            "specific": "Outboard engines, rope creaking, container clank, boat hull slapping waves, rain on water"
        },
        "lighting": {
            "day": "Hard maritime sun, glitter on water, long shadows from cranes",
            "night": "Dock floodlights, navigation beacons, vessel running lights, reflected water shimmer",
            "fog": "Morning fog off the water reduces visibility"
        },
        "mission_anchors": ["M09: Low Water Mark (Act 2 opener)", "M14: Anchor's Toll", "M16: Tom Kessler boss"]
    },
    {
        "district_id": "D3",
        "district_name": "Neon Mile",
        "missions": "M17-M24",
        "real_world_reference": "Lagos Victoria Island nightlife, Port Harcourt GRA entertainment districts",
        "geography": "Commercial frontage, clubs, hotels, theatres, private dining, bright public streets with hidden social gates. Queue culture and late-night transport.",
        "architecture": {
            "building_families": ["Multi-storey hotels (glass + concrete)", "Theatre buildings (art deco influence)", "Club facades (neon + LED)", "Private dining rooms (walled compounds)", "Rooftop venues"],
            "materials": ["Tinted glass", "Polished concrete", "Brushed aluminium", "Neon tubing", "LED arrays", "Mirrored surfaces"],
            "colors": ["Deep purple, magenta, cyan neon", "Gold accents", "Black + chrome", "Velvet curtains (red, purple)"]
        },
        "roads": "Wide boulevards, lined with valet parking; rear service alleys for staff and deliveries",
        "transport": ["Taxis (private hire)", "Ride-share sedans", "Chauffeured SUVs", "Late-night danfo", "Valet-parked luxury cars"],
        "people": {
            "clothing": ["Cocktail dresses, suits", "Smart-casual nightlife wear", "Uniformed staff (vests, ties)", "Security in dark suits with earpieces"],
            "demographics": "Wealthy patrons, socialites, performers, service staff, security, paparazzi"
        },
        "vegetation": ["Potted palms at entrances", "Ornamental hedges", "Rooftop gardens"],
        "weather": {
            "rain": "Reflective neon on wet pavement; umbrellas at valet stands; covered drop-off zones",
            "dry": "Warm evenings; outdoor terraces active; AC hum from buildings"
        },
        "audio": {
            "ambience": "Muffled bass from clubs, chatter in queues, car doors, heel clicks",
            "specific": "Valet whistles, champagne corks, camera flashes, DJ transitions between sets"
        },
        "lighting": {
            "day": "Glass reflections, awnings, sparse pedestrian flow (district wakes at dusk)",
            "night": "Saturated neon, LED billboards, spotlight beams, underlit signage, headlight sweeps"
        },
        "mission_anchors": ["M17: House Lights (Act 3 opener)", "M21: The Quiet Auction", "M23: Switchboard (Nina foreshadow)", "M24: Madame Sable boss"]
    },
    {
        "district_id": "D4",
        "district_name": "Hollows",
        "missions": "M25-M32",
        "real_world_reference": "Nigerian civic quarters, courthouse districts, Port Harcourt secretariat areas",
        "geography": "Civic annexes, courthouse, municipal offices, parking structures, public plazas, surveillance relays, records archives. Institutional architecture with public-order pressure.",
        "architecture": {
            "building_families": ["Courthouse (colonial-era stone)", "Municipal offices (brutalist concrete)", "Records archive (windowless vaults)", "Parking structures (open-deck concrete)", "Public plaza (paved, monumental)"],
            "materials": ["Sandstone or concrete block", "Marble floors (interior)", "Steel-framed windows", "Concrete benches", "Brick paving"],
            "colors": ["Institutional grey, beige, brown", "Tricolor flag displays", "Faded paint", "Brass plaques"]
        },
        "roads": "Formal grid layout, wide one-way streets, parking lanes, pedestrian crossings with signals",
        "transport": ["Official vehicles (black sedans, SUVs)", "Police cruisers", "Civil servant cars", "Bicycles", "Prisoner transport vans"],
        "people": {
            "clothing": ["Civil servant suits/dresses", "Police uniforms", "Lawyer robes (court)", "Civilians in business casual", "Activists in plain clothes"],
            "demographics": "Civil servants, lawyers, police, journalists, activists, citizens seeking services"
        },
        "vegetation": ["Formal hedges", "Mature shade trees (flame tree, iroko)", "Planter boxes", "Lawn panels in plazas"],
        "weather": {
            "rain": "Puddles on concrete; umbrellas; slowed pedestrian flow; muted colors",
            "dry": "Heat radiates from concrete; shade sought under trees"
        },
        "audio": {
            "ambience": "Echoey footsteps on marble, distant traffic, typewriter/click of keyboards, low institutional hum",
            "specific": "Gavel bangs (court), police radios, printer queues, elevator chimes, paper shuffling"
        },
        "lighting": {
            "day": "Harsh institutional fluorescent, side-lit corridors, formal symmetry",
            "night": "Security lighting only; emergency exit signs; desk lamps in late-working offices",
            "surveillance": "CCTV red dots; motion sensor floods"
        },
        "mission_anchors": ["M25: Public Record (Act 4 opener)", "M28: Blue Copy", "M31: The People Who Sign", "M32: Commissioner Hale boss"]
    },
    {
        "district_id": "D5",
        "district_name": "Foundry",
        "missions": "M33-M40",
        "real_world_reference": "Nigerian industrial estates: Trans-Amadi, Eleme refinery zones, Ajaokuta steel analogues",
        "geography": "Industrial plants, furnace halls, power substations, processing floors, rail corridors, maintenance tunnels, sensor infrastructure. Environmental hazards and adaptive opposition.",
        "architecture": {
            "building_families": ["Steel-frame factory sheds", "Furnace halls (high-bay)", "Substation compounds (fenced)", "Cooling tower bases", "Pipe racks and gantries", "Maintenance tunnels (underground)"],
            "materials": ["Corrugated steel cladding", "Reinforced concrete", "I-beam structural steel", "Pipe insulation (aluminium jacket)", "Grated steel flooring"],
            "colors": ["Industrial grey, safety yellow, rust orange, hazard red", "Black soot deposits", "Chemical stain patches"]
        },
        "roads": "Heavy-duty service roads, rail spurs, forklift lanes, pedestrian catwalks above floor",
        "transport": ["Forklifts", "Heavy trucks (flatbed, container)", "Rail wagons (industrial)", "Cranes (overhead and gantry)", "Maintenance ATVs"],
        "people": {
            "clothing": ["Coveralls with high-vis strips", "Hard hats (yellow/white/blue by role)", "Steel-toe boots", "Welding masks", "Safety gloves"],
            "demographics": "Factory workers, foremen, engineers, security guards, Brandt's enforcers"
        },
        "vegetation": ["Sparse weeds in cracks", "Dead grass from contamination", "No ornamental planting"],
        "weather": {
            "rain": "Slick metal surfaces; steam from hot pipes; flooded low areas; electrical hazard zones",
            "dry": "Dust + soot haze; hot metal radiating; shimmering heat"
        },
        "audio": {
            "ambience": "Constant machinery hum, distant hammering, hissing steam, clanking chain",
            "specific": "Furnace roar, hydraulic press, welding crackle, forklift reverse beep, alarm klaxons"
        },
        "lighting": {
            "day": "Skylight glow through dusty glass; harsh sodium work lights; sparks from welding",
            "night": "Red emergency lighting; furnace glow; sodium vapour yellow; spark flashes",
            "hazard": "Strobe emergency beacons; orange rotating lights"
        },
        "mission_anchors": ["M33: Heat Signature (Act 5 opener)", "M36: Pressure Test (Grappling discipline unlock)", "M38: Switch (Nina betrayal, unreliable HUD)", "M40: Dr. Brandt boss"]
    },
    {
        "district_id": "D6",
        "district_name": "Crown Square",
        "missions": "M41-M48",
        "real_world_reference": "Lagos Eko Atlantic, Abuja central business district, corporate tower districts",
        "geography": "Glass corporate towers, civic plazas, executive archives, secure lifts, public release spaces, hidden holding/archive complex. Final confrontation district.",
        "architecture": {
            "building_families": ["Glass curtain-wall towers (40+ storeys)", "Civic plaza (mirror-floor polished)", "Executive archive (below-grade vault)", "Public release hall (atrium)", "Hidden holding complex (underground)"],
            "materials": ["Tinted low-e glass", "Polished granite", "Brushed stainless steel", "Marble floors", "Reinforced concrete core"],
            "colors": ["Cool blue glass, silver mullions, white marble, black granite", "Subtle corporate brand accents"]
        },
        "roads": "Multi-lane boulevards, underground parking access, drop-off circles, pedestrian malls",
        "transport": ["Executive sedans", "Armoured SUVs", "Helicopter (rooftop)", "Secure prisoner transport", "Police tactical vehicles"],
        "people": {
            "clothing": ["Tailored business suits", "Designer formalwear", "Security tactical gear", "Hospitality staff uniforms", "Vane's inner circle in signature looks"],
            "demographics": "Corporate executives, lawyers, security forces, hospitality staff, Vane's lieutenants, Marcus + allies"
        },
        "vegetation": ["Manicured rooftop gardens", "Interior atrium planting", "Sparse formal trees in plazas"],
        "weather": {
            "rain": "Glass facades streaked; reflections intensified; plaza becomes mirror; thunder overhead",
            "dry": "Sun glare off glass; heat island effect; clear skyline views"
        },
        "audio": {
            "ambience": "Climate-control whisper, distant elevator chimes, polished-shoe footsteps, muffled lobby music",
            "specific": "Secure door seals, electronic badge beeps, helicopter approach, glass door swish, tactical radio bursts"
        },
        "lighting": {
            "day": "Sun glare through glass, long reflections on plaza, atrium light wells",
            "night": "Tower floor lights, plaza uplighting, helicopter search beams, executive suite warm pools",
            "finale": "Emergency strobes during M48; reveal lighting in archive"
        },
        "mission_anchors": ["M41: Glass District (Act 6 opener)", "M44: The Other Ledger", "M46: The Truth About Theo (revelation)", "M48: Vane's Last Offer (finale, 4 endings)"]
    }
]

# ---------- Material atlas ----------
material_atlas = {
    "existing_pbr_sets": [
        {"name": "asphalt_aerial_01", "source": "Poly Haven CC0", "use": "Road surfaces (all districts)", "path": "leverage/assets/pbr/asphalt"},
        {"name": "brick_crosswalk", "source": "Poly Haven CC0", "use": "Pedestrian crosswalks", "path": "leverage/assets/pbr/brick_crosswalk"},
        {"name": "concrete_wall_001", "source": "Poly Haven CC0", "use": "Concrete walls, sidewalks, kerbs", "path": "leverage/assets/pbr/concrete"},
        {"name": "metal_plate", "source": "Poly Haven CC0", "use": "Metal surfaces, vehicle body, factory equipment", "path": "leverage/assets/pbr/metal_plate"},
        {"name": "old_planks_02", "source": "Poly Haven CC0", "use": "Wood floors, furniture, planks", "path": "leverage/assets/pbr/wood_planks"}
    ],
    "additional_materials_needed": [
        {"name": "corrugated_metal_roofing", "use": "Ashfield/Harbor Row roofing", "source_candidate": "Poly Haven CC0 (rusty_metal_02 or similar)", "status": "TO_ACQUIRE"},
        {"name": "corrugated_iron_wall", "use": "Workshop sheds, warehouse siding", "source_candidate": "ambientCG CC0", "status": "TO_ACQUIRE"},
        {"name": "tile_roof_clay", "use": "Residential roofing (older buildings)", "source_candidate": "Poly Haven CC0", "status": "TO_ACQUIRE"},
        {"name": "stucco_wall_warm", "use": "Ashfield residential walls (painted pastel)", "source_candidate": "Poly Haven CC0 (plaster wall)", "status": "TO_ACQUIRE"},
        {"name": "marble_floor", "use": "Crown Square lobbies, Hollows courthouse", "source_candidate": "Poly Haven CC0 (marble)", "status": "TO_ACQUIRE"},
        {"name": "granite_polished", "use": "Crown Square plaza", "source_candidate": "Poly Haven CC0 (granite)", "status": "TO_ACQUIRE"},
        {"name": "glass_tinted", "use": "Neon Mile + Crown Square facades", "source_candidate": "Godot StandardMaterial3D (procedural)", "status": "TO_BUILD"},
        {"name": "neon_emissive", "use": "Neon Mile signage", "source_candidate": "Godot StandardMaterial3D (emission)", "status": "TO_BUILD"},
        {"name": "rusty_steel", "use": "Foundry, Harbor Row industrial", "source_candidate": "Poly Haven CC0 (rusty_metal)", "status": "TO_ACQUIRE"},
        {"name": "mangrove_bark", "use": "Harbor Row vegetation", "source_candidate": "Poly Haven CC0 (bark)", "status": "TO_ACQUIRE"},
        {"name": "tropical_leaf", "use": "Vegetation all districts", "source_candidate": "ambientCG CC0 (leaf textures)", "status": "TO_ACQUIRE"},
        {"name": "water_river", "use": "Harbor Row water", "source_candidate": "Existing water.gdshader (R28)", "status": "APPROVED"}
    ]
}

# ---------- Character sheets ----------
character_sheets = [
    {"id": "C01", "name": "Marcus", "appearance": "Nigerian male, ~30s, athletic build, short black hair, neatly trimmed moustache and beard, dark polo + trousers (R1.6 likeness lock)", "outfit_states": ["Default: dark polo + dark trousers", "Combat: same + rolled sleeves", "Stealth: hooded variant (TBD)", "Formal: for Crown Square infiltration (TBD)"], "rig": "KayKit 41-bone humanoid + Marcus material overrides (R05 PASS)"},
    {"id": "C02", "name": "Theo", "appearance": "Marcus's younger brother, ~20s, slimmer build, similar features, captive attire (rumpled shirt + trousers)", "outfit_states": ["Captive (M01-M45): disheveled", "Reunion (M46+): cleaned up"], "rig": "KayKit base (TBD - Run 13)"},
    {"id": "C03", "name": "Nina Okafor (Switch)", "appearance": "Nigerian female, ~30s, tech-specialist look, natural hair, modern casual", "outfit_states": ["Open Line contact: phone silhouette", "In-person (M23, I3, M38 betrayal): casual tech wear"], "rig": "KayKit female variant (TBD)"},
    {"id": "C04", "name": "Calloway", "appearance": "Older Nigerian male, debt broker, formal traditional + senator wear, glasses", "outfit_states": ["Counting-room: senator wear"], "rig": "TBD"},
    {"id": "C05", "name": "Hanlon", "appearance": "Nigerian male, field supervisor, work clothes + collection pouch", "outfit_states": ["Field: work clothes", "Office: casual"], "rig": "TBD"},
    {"id": "C06", "name": "Maddox", "appearance": "Nigerian male, Neon Mile connector, smart-casual nightlife wear", "outfit_states": ["Nightlife: smart-casual"], "rig": "TBD"},
    {"id": "C07", "name": "Lila Voss", "appearance": "Nigerian female, journalist, practical business-casual, notepad bag", "outfit_states": ["Field: business-casual with bag"], "rig": "TBD"},
    {"id": "C08", "name": "Mags", "appearance": "Nigerian female, workshop owner, overalls + work boots, grease smudges", "outfit_states": ["Workshop: overalls + boots"], "rig": "TBD"},
    {"id": "C09", "name": "Ruiz", "appearance": "Nigerian male, boat operator, dock worker clothes + captain cap", "outfit_states": ["Dock: work clothes + cap"], "rig": "TBD"},
    {"id": "C10", "name": "Knuckles Dunne", "appearance": "Nigerian male, Ashfield power figure, heavy build, collection rings, tailored casual", "outfit_states": ["Boss: same + collection rings"], "rig": "TBD (bespoke boss rig)"},
    {"id": "C11", "name": 'Tom "Anchor" Kessler', "appearance": "Nigerian male, Harbor Row power figure, captain-style, weathered", "outfit_states": ["Boss: captain coat"], "rig": "TBD (bespoke boss rig)"},
    {"id": "C12", "name": "Madame Odessa Sable", "appearance": "Nigerian female, Neon Mile power figure, elegant evening wear, signature jewellery", "outfit_states": ["Boss: evening gown + jewellery"], "rig": "TBD (bespoke boss rig)"},
    {"id": "C13", "name": "Commissioner Corvin Hale", "appearance": "Nigerian male, Hollows power figure, police commissioner uniform", "outfit_states": ["Boss: commissioner uniform"], "rig": "TBD (bespoke boss rig)"},
    {"id": "C14", "name": "Dr. Elias Brandt", "appearance": "Nigerian male, Foundry power figure, engineer/lab coat, industrial setting", "outfit_states": ["Boss: lab coat + industrial gear"], "rig": "TBD (bespoke boss rig)"},
    {"id": "C15", "name": "Augustin Vane", "appearance": "Nigerian male, Crown Square power figure, final boss, tailored suit, signet ring", "outfit_states": ["Boss: tailored suit + ring"], "rig": "TBD (bespoke boss rig, M48 finale)"}
]

# ---------- Quality rubric (per V10 §12) ----------
quality_rubric = {
    "scale": "5-point (1=unacceptable, 5=excellent)",
    "categories": [
        {"name": "Silhouette", "description": "Shape reads clearly at distance; distinct from primitives"},
        {"name": "Topology", "description": "Clean quads, good edge flow for deformation; no n-gons in deformation zones"},
        {"name": "UV_mapping", "description": "Efficient UV layout; no overlapping; consistent texel density"},
        {"name": "Materials", "description": "PBR-correct (albedo/normal/roughness/AO); no flat colors on hero assets"},
        {"name": "Rigging", "description": "Skeleton deforms mesh correctly; vertex weights painted; no artifacts"},
        {"name": "Animation", "description": "Smooth motion; correct timing; no foot-sliding; proper root motion"},
        {"name": "Scale", "description": "Real-world metric scale; consistent with character heights (1.8m hero)"},
        {"name": "Pivots", "description": "Pivots at logical hinge/connection points; consistent orientation"},
        {"name": "LOD", "description": "3 LOD levels for major meshes; switch at 8m/20m/50m"},
        {"name": "Collision", "description": "Simplified collision meshes; -colonly suffix; no render geometry used for collision"},
        {"name": "Optimization", "description": "Triangle count within budget; instanced where repeated; culled when off-screen"},
        {"name": "Integration", "description": "Imports to Godot with 0 errors; runs at target frame rate; renders correctly"}
    ],
    "pass_threshold": "Average ≥ 4.0/5.0 AND no category below 3.0/5.0",
    "owner_override": "Owner review can override agent self-score (per V10 §12)",
    "honest_scoring": "Self-scoring must be conservative; optimistic scores are rejected. Evidence required for every score point."
}

# ---------- Build visual bible ----------
visual_bible = {
    "schema_version": "1.0",
    "generated_utc": "2026-12-10T18:00:00Z",
    "run": "06",
    "authority": "Locked Master + V10 + 66-Run Roadmap Run 06",
    "research_sources": [
        "Port Harcourt waterfront architecture (ResearchGate, IJSDR papers)",
        "Makoko floating school / stilt architecture (NLÉ Works, ArchNet)",
        "Nigerian transport: Danfo/Keke/Okada (NaijaLife, Lagos Life)",
        "Port Harcourt markets (Mile 3, Mile 1 — Facebook, Instagram, Alamy)",
        "Nigerian menswear/traditional clothing (Pinterest, afroculture, legit.ng)",
        "Port Harcourt climate (weather.com, ResearchGate, weather2visit)",
        "Niger Delta mangroves (Wikipedia, ScienceDirect, IntechOpen)",
        "Nigerian market ambience audio (Epidemic Sound, ZapSplat, SoundSnap)",
    ],
    "district_reference_boards": district_boards,
    "material_atlas": material_atlas,
    "character_sheets": character_sheets,
    "quality_rubric": quality_rubric,
}

# Write outputs
with open(f"{OUT_DIR}/VISUAL_BIBLE.json", "w") as f:
    json.dump(visual_bible, f, indent=2)

with open(f"{OUT_DIR}/DISTRICT_REFERENCE_BOARDS.json", "w") as f:
    json.dump({"districts": district_boards}, f, indent=2)

with open(f"{OUT_DIR}/QUALITY_RUBRIC.json", "w") as f:
    json.dump(quality_rubric, f, indent=2)

# Markdown summary
md = f"""# LEVERAGE: CINDER CITY — Visual Bible

**Generated:** 2026-12-10 (Run 06)
**Authority:** Locked Master + V10 + R1.6 + 66-Run Roadmap Run 06
**Total districts:** {len(district_boards)}
**Total characters:** {len(character_sheets)}
**Total material categories:** {len(material_atlas['existing_pbr_sets']) + len(material_atlas['additional_materials_needed'])}

## Research sources

"""
for s in visual_bible["research_sources"]:
    md += f"- {s}\n"

md += f"""
## District reference boards

"""
for d in district_boards:
    md += f"### {d['district_id']}: {d['district_name']} ({d['missions']})\n"
    md += f"**Real-world reference:** {d['real_world_reference']}\n\n"
    md += f"**Geography:** {d['geography']}\n\n"
    md += f"**Architecture:**\n"
    for k, v in d['architecture'].items():
        if isinstance(v, list):
            md += f"- {k.replace('_', ' ').title()}: {', '.join(v)}\n"
        else:
            md += f"- {k.replace('_', ' ').title()}: {v}\n"
    md += f"\n**Transport:** {', '.join(d['transport'])}\n"
    md += f"\n**Mission anchors:** {', '.join(d['mission_anchors'])}\n\n"

md += f"""## Material atlas

### Existing PBR sets (5, all Poly Haven CC0 — APPROVED)
"""
for m in material_atlas["existing_pbr_sets"]:
    md += f"- **{m['name']}** — {m['use']} ({m['source']})\n"

md += f"""
### Additional materials needed ({len(material_atlas['additional_materials_needed'])})
"""
for m in material_atlas["additional_materials_needed"]:
    md += f"- **{m['name']}** — {m['use']} | Candidate: {m['source_candidate']} | Status: {m['status']}\n"

md += f"""
## Character sheets ({len(character_sheets)})

"""
for c in character_sheets:
    md += f"### {c['id']}: {c['name']}\n"
    md += f"- **Appearance:** {c['appearance']}\n"
    md += f"- **Outfit states:** {', '.join(c['outfit_states'])}\n"
    md += f"- **Rig:** {c['rig']}\n\n"

md += f"""## Quality rubric

**Scale:** {quality_rubric['scale']}
**Pass threshold:** {quality_rubric['pass_threshold']}
**Owner override:** {quality_rubric['owner_override']}

### Categories
"""
for cat in quality_rubric["categories"]:
    md += f"- **{cat['name'].replace('_', ' ').title()}:** {cat['description']}\n"

md += f"""
## Files

- `VISUAL_BIBLE.json` — full structured visual bible
- `VISUAL_BIBLE.md` — this file
- `DISTRICT_REFERENCE_BOARDS.json` — 6 district boards (extracted)
- `QUALITY_RUBRIC.json` — quality scoring system
"""

with open(f"{OUT_DIR}/VISUAL_BIBLE.md", "w") as f:
    f.write(md)

print(f"=== RUN 06 VISUAL BIBLE COMPLETE ===")
print(f"District reference boards: {len(district_boards)}")
print(f"Character sheets: {len(character_sheets)}")
print(f"Material atlas entries: {len(material_atlas['existing_pbr_sets']) + len(material_atlas['additional_materials_needed'])}")
print(f"  Existing PBR (APPROVED): {len(material_atlas['existing_pbr_sets'])}")
print(f"  Additional needed: {len(material_atlas['additional_materials_needed'])}")
print(f"Quality rubric categories: {len(quality_rubric['categories'])}")
print()
print("Output files:")
for f in ["VISUAL_BIBLE.json", "VISUAL_BIBLE.md", "DISTRICT_REFERENCE_BOARDS.json", "QUALITY_RUBRIC.json"]:
    path = f"{OUT_DIR}/{f}"
    sz = os.path.getsize(path)
    print(f"  {f}: {sz} bytes")
