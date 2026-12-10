#!/usr/bin/env python3
"""build_district_scenes.py — R20: author the 5 remaining district scenes.

Each scene uses DistrictController.gd with:
  - district_id + glb path
  - mission_titles (M09-M16 etc.)
  - mission_interactables: for each mission, the first 2-3 objectives
    placed at coordinates matching the district GLB buildings.
  - civilian/enemy spawn data

The interactable coordinates match build_remaining_districts.py building
placements. Each mission gets at least its entry + key objective so the
mission can start and advance.
"""
import json, os

OUT_DIR = "/home/z/my-project/leverage/scenes/districts"
os.makedirs(OUT_DIR, exist_ok=True)

def load_mission(mid):
    return json.load(open(f"/home/z/my-project/leverage/data/missions/{mid}.json"))

# ---- HARBOR ROW (M09-M16) ----
# Buildings: dock_office(-20,-15), pier7_warehouse(10,-20), brandts_bar(25,-15),
# pier9_coldstorage(35,-20), switch_safehouse(-35,10), admin_building(15,15), captain_ship(55,0)
HARBOR_ROW = {
    "district_id": "HARBOR_ROW",
    "glb": "res://assets/glb/harbor_row_district.glb",
    "spawn": (0, 0.1, 10),
    "vehicle": (-5, 0.5, 0),
    "missions": {
        "M09": [
            {"name":"m09_arrive_bus","pos":(-30,0.1,5),"obj":"obj_arrive_bus","kind":"reach_trigger","prompt":"Arrive at Harbor Row bus depot","msg":"You step off the bus. Salt air. The docks stretch east."},
            {"name":"m09_meet_salim","pos":(-20,0.1,-12),"obj":"obj_meet_salim","kind":"interact","prompt":"Meet Salim at the dock office","msg":"Salim: 'Three containers gone in two weeks. Find out who.'"},
            {"name":"m09_walk_docks","pos":(10,0.1,-18),"obj":"obj_walk_docks_night","kind":"reach_trigger","prompt":"Walk the docks at night","msg":"The container yard. Puddles reflect the security light."},
        ],
        "M10": [
            {"name":"m10_container_yard","pos":(10,0.1,-20),"obj":"obj_container_yard","kind":"reach_trigger","prompt":"Enter the container yard","msg":"Yuki's territory. Stack after stack of steel boxes."},
            {"name":"m10_pier7","pos":(10,0.1,-22),"obj":"obj_pier7_warehouse","kind":"interact","prompt":"Investigate pier 7 warehouse","msg":"Inside: shifted manifests. Yuki Tanaka's signature."},
        ],
        "M11": [
            {"name":"m11_brandts_bar","pos":(25,0.1,-12),"obj":"obj_brandts_bar","kind":"reach_trigger","prompt":"Go to Brandt's Tab (dockside bar)","msg":"The bar is half-empty. Brandt is counting the till."},
            {"name":"m11_brandt_talk","pos":(25,0.1,-13),"obj":"obj_brandt_talk","kind":"dialogue","prompt":"Talk to Brandt","msg":"Brandt: 'Yuki ships through pier 9. Cold storage. Don't get caught.'"},
        ],
        "M12": [
            {"name":"m12_pier9","pos":(35,0.1,-20),"obj":"obj_pier9","kind":"reach_trigger","prompt":"Approach pier 9 cold storage","msg":"The refrigerated warehouse. Hum of compressors."},
            {"name":"m12_inside","pos":(35,0.1,-22),"obj":"obj_cold_storage_inside","kind":"interact","prompt":"Enter the cold storage","msg":"Bodies hang on hooks. Not all of them are fish."},
        ],
        "M13": [
            {"name":"m13_switch_safehouse","pos":(-35,0.1,8),"obj":"obj_switch_safehouse","kind":"reach_trigger","prompt":"Go to Switch's safehouse","msg":"Switch opens the door. 'You're the one Salim sent.'"},
            {"name":"m13_switch_talk","pos":(-35,0.1,10),"obj":"obj_switch_talk","kind":"dialogue","prompt":"Talk to Switch","msg":"Switch: 'Yuki has a second stash. I'll mark it. Don't ask how I know.'"},
        ],
        "M14": [
            {"name":"m14_admin","pos":(15,0.1,12),"obj":"obj_admin_building","kind":"reach_trigger","prompt":"Enter the admin building","msg":"The Captain's office. Brass and old wood."},
            {"name":"m14_captain_books","pos":(15,0.1,14),"obj":"obj_captain_books","kind":"interact","prompt":"Examine the Captain's books","msg":"The manifests are doctored. The Captain is in deep."},
        ],
        "M15": [
            {"name":"m15_yuki_office","pos":(10,0.1,-18),"obj":"obj_yuki_office","kind":"reach_trigger","prompt":"Go to Yuki's office (container yard)","msg":"Yuki's office: a converted container. She's expecting you."},
            {"name":"m15_confront_yuki","pos":(10,0.1,-19),"obj":"obj_confront_yuki","kind":"dialogue","prompt":"Confront Yuki","msg":"Yuki: 'You think Salim is clean? Ask him about the fourth container.'"},
        ],
        "M16": [
            {"name":"m16_captain_ship","pos":(50,0.1,0),"obj":"obj_captain_ship","kind":"reach_trigger","prompt":"Board the Captain's ship at anchor","msg":"The gangplank. The Captain is waiting on deck."},
            {"name":"m16_boss_fight","pos":(55,0.1,0),"obj":"obj_boss_hayes","kind":"combat","prompt":"Boss fight: Captain Hayes (chain weapon, 3 phases)","msg":"Hayes swings the chain. Phase 1: Brawler. Phase 2: chain sweeps. Phase 3: Cornered Fury."},
        ],
    }
}

# ---- NEON MILE (M17-M24) ----
# Buildings: club88(-20,-12), lana_star(0,-12), euphoria(25,-12), kim_loan(-35,12)
NEON_MILE = {
    "district_id": "NEON_MILE",
    "glb": "res://assets/glb/neon_mile_district.glb",
    "spawn": (0, 0.1, 10),
    "vehicle": (15, 0.5, 5),
    "missions": {
        "M17": [
            {"name":"m17_club88","pos":(-20,0.1,-8),"obj":"obj_club88","kind":"reach_trigger","prompt":"Enter Club 88","msg":"The bass hits your chest. Pulse runs this place."},
            {"name":"m17_pulse_office","pos":(-20,0.1,-10),"obj":"obj_pulse_office","kind":"interact","prompt":"Go up to Pulse's office","msg":"Pulse: 'You want Lana? She eats people like you. But I owe Rex.'"},
        ],
        "M18": [
            {"name":"m18_lana_star","pos":(0,0.1,-8),"obj":"obj_lana_star","kind":"reach_trigger","prompt":"Enter The Lana Star club","msg":"Velvet and gold. Lana Star holds court in the VIP lounge."},
            {"name":"m18_vip","pos":(0,0.1,-10),"obj":"obj_vip_lounge","kind":"interact","prompt":"Find the VIP lounge","msg":"Lana: 'Sit. You want my shipping manifests? Everyone does.'"},
        ],
        "M19": [
            {"name":"m19_club88_back","pos":(-20,0.1,-10),"obj":"obj_club88_back","kind":"reach_trigger","prompt":"Go to Club 88 back office","msg":"Rex is in the sparring room. He wants to test you first."},
            {"name":"m19_rex_rules","pos":(-20,0.1,-11),"obj":"obj_rex_rules","kind":"combat","prompt":"Spar with Rex (Weapon Fighting unlock)","msg":"Rex: 'You're fast. Lana's faster. Take this — the katana. WEAPON FIGHTING UNLOCKED.'"},
        ],
        "M20": [
            {"name":"m20_kim_loan","pos":(-35,0.1,10),"obj":"obj_kim_loan","kind":"reach_trigger","prompt":"Go to Mr Kim's loan office","msg":"Mr Kim counts money behind glass. 'Lana owes me. I owe Vane. We all owe someone.'"},
            {"name":"m20_kim_talk","pos":(-35,0.1,12),"obj":"obj_kim_talk","kind":"dialogue","prompt":"Talk to Mr Kim","msg":"Kim: 'Lana's books are in the manager's office at Euphoria. But the manager is dangerous.'"},
        ],
        "M21": [
            {"name":"m21_club88_trashed","pos":(-20,0.1,-8),"obj":"obj_club88_trashed","kind":"reach_trigger","prompt":"Return to Club 88 (trashed)","msg":"The club is wrecked. Pulse is gone. Blood on the DJ booth."},
            {"name":"m21_back_alley","pos":(-10,0.1,-6),"obj":"obj_back_alley","kind":"interact","prompt":"Search the back alley","msg":"A dropped earpiece. Lana's voice: 'Pulse dropped. You're next.'"},
        ],
        "M22": [
            {"name":"m22_euphoria","pos":(25,0.1,-8),"obj":"obj_euphoria","kind":"reach_trigger","prompt":"Enter Club Euphoria","msg":"Strobe and shadow. The manager watches from the booth."},
            {"name":"m22_manager_office","pos":(25,0.1,-10),"obj":"obj_manager_office","kind":"interact","prompt":"Find the manager's office","msg":"Lana's books. And a photo of you, taken last week."},
        ],
        "M23": [
            {"name":"m23_lana_return","pos":(0,0.1,-8),"obj":"obj_lana_return","kind":"reach_trigger","prompt":"Return to The Lana Star","msg":"Lana is waiting. 'You found my books. Now let's talk.'"},
            {"name":"m23_lana_deal","pos":(0,0.1,-10),"obj":"obj_lana_deal","kind":"dialogue","prompt":"Hear Lana's offer","msg":"Lana: 'Vane is coming for both of us. Help me, or burn it all.'"},
        ],
        "M24": [
            {"name":"m24_euphoria_after","pos":(25,0.1,-8),"obj":"obj_euphoria_after","kind":"reach_trigger","prompt":"Go to Club Euphoria (after-hours)","msg":"The club is closed. Lana is alone on the floor."},
            {"name":"m24_boss_lana","pos":(25,0.1,-10),"obj":"obj_boss_lana","kind":"combat","prompt":"Boss fight: Lana Star (Grappling, 3 phases)","msg":"Lana shifts to Grappling. Phase 1: throws. Phase 2: submission holds. Phase 3: Cornered Fury."},
        ],
    }
}

# ---- HOLLOWS (M25-M32) ----
# Buildings: mission_church(-25,-15), tenement_sook(5,-18), hali_shelter(30,-15),
# drainage(-10,10), hollows_pit(20,15)
HOLLOWS = {
    "district_id": "HOLLOWS",
    "glb": "res://assets/glb/hollows_district.glb",
    "spawn": (0, 0.1, 10),
    "vehicle": (-20, 0.5, 0),
    "missions": {
        "M25": [
            {"name":"m25_church","pos":(-25,0.1,-12),"obj":"obj_church","kind":"reach_trigger","prompt":"Enter the mission church","msg":"Sook runs the mission. Candles. Soup. Secrets."},
            {"name":"m25_sook_talk","pos":(-25,0.1,-14),"obj":"obj_sook_talk","kind":"dialogue","prompt":"Talk to Sook","msg":"Sook: 'The product moves through the drainage. Warden Hali takes a cut.'"},
        ],
        "M26": [
            {"name":"m26_tenement","pos":(5,0.1,-15),"obj":"obj_tenement","kind":"reach_trigger","prompt":"Go to Sook's apartment (tenement block)","msg":"Sook's place. Photos of a younger Sook. A daughter, gone."},
            {"name":"m26_sook_tale","pos":(5,0.1,-17),"obj":"obj_sook_tale","kind":"interact","prompt":"Hear Old Sook's tale","msg":"Sook: 'Hali took my daughter. Same way she takes everyone. Through the shelter.'"},
        ],
        "M27": [
            {"name":"m27_shelter","pos":(30,0.1,-12),"obj":"obj_shelter","kind":"reach_trigger","prompt":"Approach Hali's shelter-prison","msg":"The shelter looks like a hospital. It is not a hospital."},
            {"name":"m27_hali_eye","pos":(30,0.1,-14),"obj":"obj_hali_eye","kind":"interact","prompt":"See what Hali sees","msg":"Monitors. Every street in the Hollows. Hali watches everything."},
        ],
        "M28": [
            {"name":"m28_drainage","pos":(-10,0.1,8),"obj":"obj_drainage","kind":"reach_trigger","prompt":"Enter the drainage channel","msg":"Mara's route. The product flows here at night."},
            {"name":"m28_mara_run","pos":(-10,0.1,10),"obj":"obj_mara_run","kind":"interact","prompt":"Follow Mara's run","msg":"Mara: 'Hali's coming. I'll lead you out. Don't look back.'"},
        ],
        "M29": [
            {"name":"m29_confessional","pos":(-25,0.1,-13),"obj":"obj_confessional","kind":"reach_trigger","prompt":"Enter the confessional (Mendez's church)","msg":"The booth. Mendez on the other side. 'Forgive me, father.'"},
            {"name":"m29_mendez","pos":(-25,0.1,-14),"obj":"obj_mendez","kind":"dialogue","prompt":"Hear Mendez's confession","msg":"Mendez: 'I told Hali about Mara. I didn't know. God help me.'"},
        ],
        "M30": [
            {"name":"m30_pit","pos":(20,0.1,12),"obj":"obj_pit","kind":"reach_trigger","prompt":"Enter the Hollows Pit (underground fighting)","msg":"The Pit. Bodies and betting. The Warden's favourite place."},
            {"name":"m30_drunken_unlock","pos":(20,0.1,14),"obj":"obj_drunken_unlock","kind":"combat","prompt":"Win a Pit fight (Drunken Fighting unlock)","msg":"The old drunk teaches you. DRUNKEN FIGHTING UNLOCKED. 'Flow like water, hit like a rock.'"},
        ],
        "M31": [
            {"name":"m31_sook_return","pos":(5,0.1,-15),"obj":"obj_sook_return","kind":"reach_trigger","prompt":"Return to Sook's apartment","msg":"Sook has a plan. One last hand."},
            {"name":"m31_sook_hand","pos":(5,0.1,-17),"obj":"obj_sook_hand","kind":"dialogue","prompt":"Hear Sook's last hand","msg":"Sook: 'I'll bait Hali. You take the shelter. It's the only way.'"},
        ],
        "M32": [
            {"name":"m32_shelter_return","pos":(30,0.1,-12),"obj":"obj_shelter_return","kind":"reach_trigger","prompt":"Return to Hali's shelter","msg":"Hali is waiting. Sook's bait worked."},
            {"name":"m32_boss_hali","pos":(30,0.1,-14),"obj":"obj_boss_hali","kind":"combat","prompt":"Boss fight: Warden Hali (staff, 3 phases)","msg":"Hali's staff sweeps. Phase 1: staff strikes. Phase 2: sweeps + throws. Phase 3: Cornered Fury."},
        ],
    }
}

# ---- FOUNDRY (M33-M40) ----
# Buildings: foundry_gate(-30,-15), union_hall(-10,-18), foundry_main(15,-18),
# canteen(-30,12), catwalk(15,-18 @ 7.5m)
FOUNDRY = {
    "district_id": "FOUNDRY",
    "glb": "res://assets/glb/foundry_district.glb",
    "spawn": (-25, 0.1, 5),
    "vehicle": (-15, 0.5, 0),
    "missions": {
        "M33": [
            {"name":"m33_gate","pos":(-30,0.1,-12),"obj":"obj_gate","kind":"reach_trigger","prompt":"Approach the foundry main gate","msg":"The Engineer runs this place. The union is broken."},
            {"name":"m33_union_hall","pos":(-10,0.1,-15),"obj":"obj_union_hall","kind":"interact","prompt":"Enter the union hall","msg":"Mendez (rallied here). 'The Engineer took our contracts. Sully helps him. We help you.'"},
        ],
        "M34": [
            {"name":"m34_foundry_interior","pos":(15,0.1,-15),"obj":"obj_foundry_interior","kind":"reach_trigger","prompt":"Enter the foundry interior","msg":"Heat and noise. The main floor never stops."},
            {"name":"m34_basement_lab","pos":(20,0.1,-20),"obj":"obj_basement_lab","kind":"interact","prompt":"Find the basement engineering lab","msg":"The Engineer's lab. Blueprints for something worse than debt."},
        ],
        "M35": [
            {"name":"m35_canteen","pos":(-30,0.1,10),"obj":"obj_canteen","kind":"reach_trigger","prompt":"Go to the workers' canteen","msg":"Sully eats alone. He counts the Engineer's money."},
            {"name":"m35_sully_talk","pos":(-30,0.1,12),"obj":"obj_sully_talk","kind":"dialogue","prompt":"Talk to Sully","msg":"Sully: 'The Engineer isn't the top. Someone above. Someone clean.'"},
        ],
        "M36": [
            {"name":"m36_union_back","pos":(-10,0.1,-15),"obj":"obj_union_back","kind":"reach_trigger","prompt":"Go to the union hall back room","msg":"A training mat. Mendez teaches you Grappling."},
            {"name":"m36_grappling_unlock","pos":(-10,0.1,-17),"obj":"obj_grappling_unlock","kind":"combat","prompt":"Train with Mendez (Grappling unlock)","msg":"Mendez shows you the holds. GRAPPLING UNLOCKED."},
        ],
        "M37": [
            {"name":"m37_main_floor","pos":(15,0.1,-18),"obj":"obj_main_floor","kind":"reach_trigger","prompt":"Enter the foundry main floor (operational)","msg":"The night shift. The real product moves now."},
            {"name":"m37_long_shift","pos":(15,0.1,-20),"obj":"obj_long_shift","kind":"interact","prompt":"Work the long shift (observe the operation)","msg":"Containers marked 'machine parts'. They are not machine parts."},
        ],
        "M38": [
            {"name":"m38_nina_call","pos":(15,0.1,-18),"obj":"obj_nina_call","kind":"dialogue","prompt":"Answer Nina's Open Line","msg":"Nina, shaking: 'Meet me at the catwalk. Please. It's urgent.'"},
            {"name":"m38_catwalk","pos":(15,0.1,-18),"obj":"obj_catwalk","kind":"reach_trigger","prompt":"Go to the foundry catwalk","msg":"THE BETRAYAL. Nina is armed. Vane has her sister."},
            {"name":"m38_nina_fight","pos":(15,0.1,-18),"obj":"obj_nina_fight","kind":"combat","prompt":"Boss fight: Nina (Grappling — she cannot be killed)","msg":"Nina apologises throughout. At 0 health she surrenders. Vane's men take the Blue Ledger."},
        ],
        "M39": [
            {"name":"m39_aftermath","pos":(-10,0.1,-15),"obj":"obj_aftermath","kind":"reach_trigger","prompt":"Return to the union hall (aftermath)","msg":"The crew is here. The evidence is gone. But you're not done."},
            {"name":"m39_rally","pos":(-10,0.1,-17),"obj":"obj_rally","kind":"dialogue","prompt":"Rally the crew","msg":"Mendez: 'The Engineer is still here. End him. We'll hold the floor.'"},
        ],
        "M40": [
            {"name":"m40_basement_arena","pos":(20,0.1,-20),"obj":"obj_basement_arena","kind":"reach_trigger","prompt":"Enter the foundry basement (boss arena)","msg":"The Engineer + Sully. The arena locks behind you."},
            {"name":"m40_boss_engineer","pos":(20,0.1,-22),"obj":"obj_boss_engineer","kind":"combat","prompt":"Boss fight: The Engineer + Sully","msg":"Phase 1: Sully (Brawler). Phase 2: Engineer (Weapon). Phase 3: Cornered Fury (both)."},
        ],
    }
}

# ---- CROWN SQUARE (M41-M48) ----
# Buildings: holloway_estate(-30,-20), municipal(25,-20), safehouse_crown(-35,15),
# vane_penthouse(30,15), theo_apartment(-15,20), metro(0,-20)
CROWN_SQUARE = {
    "district_id": "CROWN_SQUARE",
    "glb": "res://assets/glb/crown_square_district.glb",
    "spawn": (0, 0.1, 20),
    "vehicle": (10, 0.5, 25),
    "missions": {
        "M41": [
            {"name":"m41_estate","pos":(-30,0.1,-17),"obj":"obj_estate","kind":"reach_trigger","prompt":"Enter the Holloway estate (fundraiser)","msg":"Old money. Vane's donors. You don't belong here."},
            {"name":"m41_mingle","pos":(-30,0.1,-19),"obj":"obj_mingle","kind":"interact","prompt":"Mingle at the fundraiser","msg":"Rhee is here. The municipal fixer. He avoids your eye."},
        ],
        "M42": [
            {"name":"m42_municipal","pos":(25,0.1,-17),"obj":"obj_municipal","kind":"reach_trigger","prompt":"Enter the municipal building","msg":"Rhee's office. Bureaucracy as a weapon."},
            {"name":"m42_rhee_bargain","pos":(25,0.1,-19),"obj":"obj_rhee_bargain","kind":"dialogue","prompt":"Hear Rhee's bargain","msg":"Rhee: 'Vane's penthouse. Three floors. I'll get you in. But you owe me.'"},
        ],
        "M43": [
            {"name":"m43_plaza","pos":(0,0.1,0),"obj":"obj_plaza","kind":"reach_trigger","prompt":"Walk the Crown Square main plaza","msg":"The long walk. Vane's men watch from every corner."},
            {"name":"m43_safehouse_reach","pos":(-35,0.1,13),"obj":"obj_safehouse_reach","kind":"interact","prompt":"Reach your safehouse","msg":"You make it. Barely. Switch is waiting."},
        ],
        "M44": [
            {"name":"m44_safehouse","pos":(-35,0.1,13),"obj":"obj_safehouse","kind":"reach_trigger","prompt":"Enter your Crown Square safehouse","msg":"Switch is here. She's free. She came back."},
            {"name":"m44_switch_returns","pos":(-35,0.1,15),"obj":"obj_switch_returns","kind":"dialogue","prompt":"Talk to Switch (forgive/turn away)","msg":"Switch: 'I'm sorry. Vane still has my sister. Let me help you end this.'"},
        ],
        "M45": [
            {"name":"m45_vane_door","pos":(30,0.1,12),"obj":"obj_vane_door","kind":"reach_trigger","prompt":"Reach Vane's penthouse door","msg":"Three floors. Rhee's key works. The door opens."},
            {"name":"m45_vane floors","pos":(30,0.1,14),"obj":"obj_vane_floors","kind":"interact","prompt":"Ascend Vane's penthouse (3 floors)","msg":"Floor by floor. Vane's men. The Blue Ledger is here."},
        ],
        "M46": [
            {"name":"m46_theo_apartment","pos":(-15,0.1,18),"obj":"obj_theo_apartment","kind":"reach_trigger","prompt":"Go to the address from Vane's file","msg":"THE REVELATION. Theo opens the door. He's alive. He's not a prisoner."},
            {"name":"m46_theo_confession","pos":(-15,0.1,20),"obj":"obj_theo_confession","kind":"dialogue","prompt":"Hear Theo's confession","msg":"Theo partnered with Vane to 'minimise harm'. He pleads: take the deal."},
        ],
        "M47": [
            {"name":"m47_safehouse_return","pos":(-35,0.1,13),"obj":"obj_safehouse_return","kind":"reach_trigger","prompt":"Return to your safehouse (reckoning)","msg":"The choice: hunt Vane, or hunt Theo."},
            {"name":"m47_decide","pos":(-35,0.1,15),"obj":"obj_decide","kind":"dialogue","prompt":"DECIDE: Vane route or Theo route","msg":"The finale branches here. Vane route = assault. Theo route = metro confrontation."},
        ],
        "M48": [
            {"name":"m48_finale_start","pos":(30,0.1,15),"obj":"obj_finale_start","kind":"reach_trigger","prompt":"Begin the finale (Vane or Theo, per M47)","msg":"The end. Everything you've done comes to this."},
            {"name":"m48_vane_boss","pos":(30,0.1,15),"obj":"obj_vane_boss","kind":"combat","prompt":"[Vane route] Boss fight: Augustin Vane (4 phases, all disciplines)","msg":"Vane: Brawler→Kickboxing→Weapon→Cornered Fury. The organisation ends here."},
            {"name":"m48_theo_metro","pos":(0,0.1,-20),"obj":"obj_theo_metro","kind":"dialogue","prompt":"[Theo route] Confront Theo on the metro platform","msg":"Theo has the ledger. Forgive (Hidden Debt Paid) or execute (Iron Hand variant)."},
            {"name":"m48_ending_selector","pos":(0,0.1,0),"obj":"obj_ending_selector","kind":"dialogue","prompt":"Ending selector fires (Ledger + Exposure + branches)","msg":"The ending is chosen. Clean Hands / Iron Hand / Burn It Down / Hidden Debt Paid."},
        ],
    }
}

DISTRICTS = [HARBOR_ROW, NEON_MILE, HOLLOWS, FOUNDRY, CROWN_SQUARE]

def make_scene(d):
    district_id = d["district_id"]
    glb = d["glb"]
    spawn = d["spawn"]
    vehicle = d["vehicle"]
    missions = d["missions"]
    # build mission_titles + interactables arrays
    titles = {}
    interactables = {}
    for mid, specs in missions.items():
        mjson = load_mission(mid)
        titles[mid] = mjson.get("title", "")
        interactables[mid] = specs

    # GDScript Dictionary + Array literals
    def vec_str(v): return f"Vector3({v[0]}, {v[1]}, {v[2]})"
    def interactable_str(spec):
        return ('{"name":"%s","pos":%s,"obj":"%s","kind":"%s","prompt":"%s","msg":"%s"}'
                % (spec["name"], vec_str(spec["pos"]), spec["obj"], spec["kind"],
                   spec["prompt"].replace('"','\\"'), spec["msg"].replace('"','\\"')))

    # Build the mission_interactables Dictionary literal
    mi_lines = []
    for mid, specs in interactables.items():
        arr_str = "[" + ", ".join(interactable_str(s) for s in specs) + "]"
        mi_lines.append('"%s": %s' % (mid, arr_str))
    mi_dict = "{\n\t" + ",\n\t".join(mi_lines) + "\n}"

    # Build mission_titles Dictionary literal
    mt_lines = []
    for mid, t in titles.items():
        mt_lines.append('"%s": "%s"' % (mid, t.replace('"','\\"')))
    mt_dict = "{\n\t" + ",\n\t".join(mt_lines) + "\n}"

    scene = f'''[gd_scene load_steps=3 format=3 uid="uid://dist{district_id.lower()}"]

[ext_resource type="Script" path="res://scripts/DistrictController.gd" id="1"]
[ext_resource type="PackedScene" path="res://scenes/UIOverlay.tscn" id="2"]

[sub_resource type="Environment" id="Env"]
background_mode = 1
background_color = Color(0.04, 0.05, 0.07, 1)
ambient_light_source = 2
ambient_light_color = Color(0.12, 0.13, 0.16, 1)
ambient_light_energy = 0.6

[node name="{district_id.title().replace("_","")}" type="Node3D"]
script = ExtResource("1")
district_id = "{district_id}"
district_glb = "{glb}"
player_spawn_pos = {vec_str(spawn)}
vehicle_spawn_pos = {vec_str(vehicle)}
mission_interactables = {mi_dict}
mission_titles = {mt_dict}

[node name="WorldEnvironment" type="WorldEnvironment" parent="."]
environment = SubResource("Env")

[node name="DirectionalLight3D" type="DirectionalLight3D" parent="."]
transform = Transform3D(1, 0, 0, 0, 0.707, 0.707, 0, -0.707, 0.707, 0, 20, 0)
light_energy = 0.8

[node name="PlayerSpawn" type="Node3D" parent="."]
transform = Transform3D(1, 0, 0, 0, 1, 0, 0, 0, 1, {spawn[0]}, {spawn[1]}, {spawn[2]})

[node name="UIOverlay" parent="." instance=ExtResource("2")]
'''
    fname = f"{district_id.lower()}.tscn"
    path = f"{OUT_DIR}/{fname}"
    open(path, "w").write(scene)
    print(f"WROTE {path} ({len(scene)} bytes, {len(interactables)} missions)")

for d in DISTRICTS:
    make_scene(d)
print(f"\n{len(DISTRICTS)} district scenes authored.")
