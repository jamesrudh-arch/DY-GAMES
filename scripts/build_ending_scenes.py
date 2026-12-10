#!/usr/bin/env python3
"""build_ending_scenes.py — R21: author the 4 ending scenes.

Each ending is a .tscn that instances EndingController.gd and sets its
exported content (title, epilogue beats, consequence summary, credits).
The ending is chosen by M48's selector based on Ledger/Exposure/branches.

Endings:
  CLEAN_HANDS       — minimal bloodshed, low Exposure, Nina spared
  IRON_HAND         — ruled through violence, execute branches
  BURN_IT_DOWN      — destroyed network + public trust, max Exposure
  HIDDEN_DEBT_PAID  — Theo forgiven, Vane wins, org continues
"""
import os

OUT_DIR = "/home/z/my-project/leverage/scenes/endings"
os.makedirs(OUT_DIR, exist_ok=True)

ENDINGS = [
    {
        "id": "CLEAN_HANDS",
        "title": "Clean Hands",
        "beats": [
            "Vane is dead. The penthouse is quiet.",
            "You left the Blue Ledger with Rhee. The network unravels without a public trial.",
            "Mags reopens her workshop. Salim runs the docks clean. Mendez holds the union together.",
            "Switch visits her sister. She doesn't come back to the life.",
            "You stand on the Crown Square plaza. The fountain runs. Your hands are, for once, clean.",
        ],
        "summary": "CONSEQUENCES:\n• Vane's network dismantled quietly — no public exposure\n• Marcus's identity protected\n• Allies alive: Mags, Salim, Mendez, Switch\n• Theo's complicity buried with him\n• The debt is paid. The city never knew your name.",
        "credits": [
            "LEVERAGE: CINDER CITY",
            "",
            "CLEAN HANDS",
            "",
            "Marcus chose the quiet road.",
            "The city slept through the reckoning.",
            "",
            "D'YOUNGS GAMES",
            "Everybody has something on you.",
            "",
            "— End of Campaign —",
        ],
    },
    {
        "id": "IRON_HAND",
        "title": "Iron Hand",
        "beats": [
            "Vane is dead. So is everyone who stood in your way.",
            "The Blue Ledger is yours. You don't hand it over. You use it.",
            "Knuckles' old route runs through you now. Hayes' docks. Lana's clubs. Hali's shelter.",
            "Switch doesn't visit her sister. She disappears.",
            "You sit in Vane's chair. The city bends. Your hand is iron. Your hands are not clean.",
        ],
        "summary": "CONSEQUENCES:\n• Vane's network absorbed by Marcus\n• High body count: Diego, Theo, Hayes, Lana, Hali, Engineer, Vane\n• Switch gone. Mags afraid of you.\n• Exposure contained — the public sees a new boss, not a war\n• The debt is paid. You are the debt now.",
        "credits": [
            "LEVERAGE: CINDER CITY",
            "",
            "IRON HAND",
            "",
            "Marcus chose the fist.",
            "The city learned a new name.",
            "",
            "D'YOUNGS GAMES",
            "Everybody has something on you.",
            "",
            "— End of Campaign —",
        ],
    },
    {
        "id": "BURN_IT_DOWN",
        "title": "Burn It Down",
        "beats": [
            "Vane is dead. The Blue Ledger is on every screen in Cinder City.",
            "You gave it to the press. Every name. Every debt. Every cop on the take.",
            "The network burns. So does the trust that held the city together.",
            "Mags loses her workshop in the riots. Salim's docks close. Mendez's union breaks.",
            "You watch the city burn from Vane's window. You wanted them to know. Now they do.",
        ],
        "summary": "CONSEQUENCES:\n• Full public exposure — every debt published\n• Network destroyed, but city destabilised\n• Allies suffer: Mags robbed, Salim unemployed, Mendex disillusioned\n• Marcus is famous — and hunted\n• The debt is paid in fire. The city will take years to rebuild.",
        "credits": [
            "LEVERAGE: CINDER CITY",
            "",
            "BURN IT DOWN",
            "",
            "Marcus chose the flame.",
            "The city saw everything.",
            "",
            "D'YOUNGS GAMES",
            "Everybody has something on you.",
            "",
            "— End of Campaign —",
        ],
    },
    {
        "id": "HIDDEN_DEBT_PAID",
        "title": "Hidden Debt Paid",
        "beats": [
            "Theo is dead. The metro platform is empty.",
            "You forgave him. Then he reached for the ledger. You stopped him.",
            "Vane never even had to send men. Theo's debt broke him first.",
            "The organisation continues. New management. Same ledger.",
            "You ride the metro to the end of the line. Theo's debt is paid. Yours never will be.",
        ],
        "summary": "CONSEQUENCES:\n• Vane wins — organisation continues under new management\n• Theo dead (or gone) — his debt consumed him\n• Marcus walks away with nothing\n• The Blue Ledger stays hidden\n• This is the price of mercy. The debt is paid. It was never yours.",
        "credits": [
            "LEVERAGE: CINDER CITY",
            "",
            "HIDDEN DEBT PAID",
            "",
            "Marcus chose the truth.",
            "The truth chose Theo.",
            "",
            "D'YOUNGS GAMES",
            "Everybody has something on you.",
            "",
            "— End of Campaign —",
        ],
    },
]

def esc(s):
    return s.replace('"', '\\"')

def beats_packed(beats):
    return "PackedStringArray(" + ", ".join('"%s"' % esc(b) for b in beats) + ")"

TEMPLATE = """[gd_scene load_steps=2 format=3 uid="uid://ending{id_lower}"]

[ext_resource type="Script" path="res://scripts/EndingController.gd" id="1"]

[node name="Ending{id}" type="Control"]
layout_mode = 3
anchors_preset = 15
anchor_right = 1.0
anchor_bottom = 1.0
grow_horizontal = 2
grow_vertical = 2
script = ExtResource("1")
ending_id = "{id}"
ending_title = "{title}"
epilogue_beats = {beats}
consequence_summary = "{summary}"
credits = {credits}

[node name="BG" type="ColorRect" parent="."]
layout_mode = 1
anchors_preset = 15
anchor_right = 1.0
anchor_bottom = 1.0
grow_horizontal = 2
grow_vertical = 2
color = Color(0.01, 0.01, 0.02, 1)

[node name="Center" type="CenterContainer" parent="."]
layout_mode = 1
anchors_preset = 15
anchor_right = 1.0
anchor_bottom = 1.0
grow_horizontal = 2
grow_vertical = 2

[node name="VBox" type="VBoxContainer" parent="Center"]
layout_mode = 2
alignment = 1
theme_override_constants/separation = 32

[node name="Title" type="Label" parent="Center/VBox"]
layout_mode = 2
theme_override_font_sizes/font_size = 64
theme_override_colors/font_color = Color(0.91, 0.76, 0.49, 1)
horizontal_alignment = 1

[node name="Beat" type="Label" parent="Center/VBox"]
layout_mode = 2
theme_override_font_sizes/font_size = 22
theme_override_colors/font_color = Color(0.85, 0.87, 0.9, 1)
horizontal_alignment = 1
autowrap_mode = 3
text = "…"

[node name="Summary" type="Label" parent="Center/VBox"]
layout_mode = 2
theme_override_font_sizes/font_size = 18
theme_override_colors/font_color = Color(0.7, 0.75, 0.8, 1)
horizontal_alignment = 1
autowrap_mode = 3

[node name="Credits" type="Label" parent="Center/VBox"]
layout_mode = 2
theme_override_font_sizes/font_size = 16
theme_override_colors/font_color = Color(0.6, 0.6, 0.65, 1)
horizontal_alignment = 1
autowrap_mode = 3

[node name="Hint" type="Label" parent="."]
layout_mode = 1
anchors_preset = 12
anchor_bottom = 1.0
grow_vertical = 0
theme_override_font_sizes/font_size = 14
theme_override_colors/font_color = Color(0.4, 0.45, 0.5, 1)
text = "Enter to advance · Esc to skip"
horizontal_alignment = 1
vertical_alignment = 2
"""

for e in ENDINGS:
    id_lower = e["id"].lower()
    content = TEMPLATE.format(
        id=e["id"],
        id_lower=id_lower,
        title=esc(e["title"]),
        beats=beats_packed(e["beats"]),
        summary=esc(e["summary"]),
        credits=beats_packed(e["credits"]),
    )
    path = f"{OUT_DIR}/Ending{e['id']}.tscn"
    open(path, "w").write(content)
    print(f"WROTE {path} ({len(content)} bytes)")

print(f"\n{len(ENDINGS)} ending scenes authored.")
