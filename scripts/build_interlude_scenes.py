#!/usr/bin/env python3
"""build_interlude_scenes.py — R15: author the 6 playable interlude scenes.

Each interlude is a .tscn that instances the shared Interlude.gd controller
and sets its exported content (title, narration beats, optional choice,
next scene/mission). Narration beats are drawn from canon: each interlude
bridges two districts and sets up the next act.

Interludes:
  I1 — Prologue: Marcus intro, before M01 (Ashfield)
  I2 — M08 -> M09: Harbor Row bus (Ashfield -> Harbor Row)
  I3 — M16 -> M17: Neon Mile (Harbor Row -> Neon Mile)
  I4 — M24 -> M25: Hollows (Neon Mile -> Hollows)
  I5 — M32 -> M33: Foundry (Hollows -> Foundry)
  I6 — M40 -> M41: Crown Square (Foundry -> Crown Square)
"""
import os

OUT_DIR = "/home/z/my-project/leverage/scenes/interludes"
os.makedirs(OUT_DIR, exist_ok=True)

INTERLUDES = [
    {
        "id": "I1",
        "title": "Homecoming",
        "next_scene": "res://scenes/Ashfield.tscn",
        "next_mission": "M01",
        "beats": [
            "Three years on the road. Three years of small towns and smaller jobs.",
            "Theo said he had a line on something clean. A warehouse in Ashfield. A fresh start.",
            "The bus drops you at the Ashfield stop. The street is quieter than you remember.",
            "The warehouse door is unlocked. That is the first wrong thing.",
        ],
        "choice_prompt": "Before you go in, do you call Theo?",
        "choice_options": [
            "Call Theo — straight to voicemail. The battery is dead on his end.",
            "Don't call. He hates when you check in. You go in cold.",
        ],
        "choice_consequence": "Marcus enters the warehouse quietly. Whatever happened here, Theo did not call for help.",
    },
    {
        "id": "I2",
        "title": "Salt Air",
        "next_scene": "res://scenes/Ashfield.tscn",  # Harbor Row scene built in R20; Ashfield placeholder for now
        "next_mission": "M09",
        "beats": [
            "Knuckles is done. The first ledger is yours. But Theo is still gone.",
            "A contact on the Open Line says the trail leads east — to the docks.",
            "You buy a bus ticket to Harbor Row. The salt air hits you before the doors open.",
            "Salim runs the night dock. He owes nobody and trusts less. But he pays fair.",
        ],
        "choice_prompt": "Salim's foreman asks why you came. What do you tell him?",
        "choice_options": [
            "Tell the truth — you are looking for someone who went missing.",
            "Lie — you are looking for dock work. The truth can wait.",
        ],
        "choice_consequence": "Salim's foreman puts you on the night rotation. The docks run on what people do not say.",
    },
    {
        "id": "I3",
        "title": "Neon",
        "next_scene": "res://scenes/Ashfield.tscn",  # Neon Mile scene built in R20
        "next_mission": "M17",
        "beats": [
            "Captain Hayes is finished. The Harbor Row books point up — to the clubs of Neon Mile.",
            "Lana Star runs the Velvet. Her name is on every shipping manifest you stole.",
            "The district never sleeps. The light here is its own kind of weapon.",
            "You will need a way in that is not the front door. Rex owes someone a favor.",
        ],
        "choice_prompt": "Rex offers two ways into the Velvet. Which do you take?",
        "choice_options": [
            "Go in as staff. Slow, quiet, you learn the layout.",
            "Go in as a guest. Fast, loud, you learn the people.",
        ],
        "choice_consequence": "Your cover story is set. The Velvet's security remembers a face either way.",
    },
    {
        "id": "I4",
        "title": "The Hollows",
        "next_scene": "res://scenes/Ashfield.tscn",  # Hollows scene built in R20
        "next_mission": "M25",
        "beats": [
            "Lana Star fell. The Neon Mile is yours on paper. But the shipments kept moving.",
            "Old Sook, in the Hollows, knows where the product goes. The ward does not welcome strangers.",
            "Warden Hali runs the place like a fief. The police do not come here.",
            "Sook's church is the only building with its lights on past curfew.",
        ],
        "choice_prompt": "Sook offers you shelter, but asks for something first. Do you agree?",
        "choice_options": [
            "Agree — owe Sook a favor. The Hollows runs on debts.",
            "Refuse — keep your debts your own. You sleep outside tonight.",
        ],
        "choice_consequence": "Your standing in the Hollows is set. Sook remembers either way.",
    },
    {
        "id": "I5",
        "title": "Iron",
        "next_scene": "res://scenes/Ashfield.tscn",  # Foundry scene built in R20
        "next_mission": "M33",
        "beats": [
            "Warden Hali is done. The Hollows gave up its secret — the shipments come from the Foundry.",
            "The Engineer runs the Foundry floor. Sully handles the books. Both answer to someone above.",
            "Nina Okafor — Switch — has been your ally since Harbor Row. She has a way in.",
            "The Foundry never stops. Three shifts. The night shift is when the real product moves.",
        ],
        "choice_prompt": "Switch asks if you trust her enough to let her run point. Do you?",
        "choice_options": [
            "Trust Switch — let her run point. She knows the Foundry.",
            "Stay point yourself. You have been burned before.",
        ],
        "choice_consequence": "Switch runs the entry. She does not yet know what Vane is holding over her. (Foreshadows M38.)",
    },
    {
        "id": "I6",
        "title": "Crown",
        "next_scene": "res://scenes/Ashfield.tscn",  # Crown Square scene built in R20
        "next_mission": "M41",
        "beats": [
            "The Engineer is done. The Foundry broke Nina and took your evidence. The trail ends at Crown Square.",
            "Augustin Vane lives in the penthouse above the old bank. He does not come down.",
            "Theo's ledger scraps point to an apartment in Crown Square. Not Vane's. Someone else's.",
            "You are tired. You have not slept in two districts. The end is close. So is the truth.",
        ],
        "choice_prompt": "Before Crown Square, do you reach out to anyone?",
        "choice_options": [
            "Call Switch — if she is free, she owes you. (Only if M44 forgive.)",
            "Go alone. You have done enough damage to the people around you.",
        ],
        "choice_consequence": "Your allies for the finale are set. Crown Square will not let you leave the same way you came.",
    },
]

def esc(s: str) -> str:
    return s.replace('"', '\\"')

def beats_to_packed(beats):
    # PackedStringArray literal
    inner = ", ".join('"%s"' % esc(b) for b in beats)
    return "PackedStringArray(%s)" % inner

TEMPLATE = """[gd_scene load_steps=3 format=3 uid="uid://interlude{id_lower}"]

[ext_resource type="Script" path="res://scripts/Interlude.gd" id="1"]

[sub_resource type="LabelSettings" id="LL"]
font_size = 56
font_color = Color(0.91, 0.76, 0.49, 1)

[node name="Interlude{id}" type="Control"]
layout_mode = 3
anchors_preset = 15
anchor_right = 1.0
anchor_bottom = 1.0
grow_horizontal = 2
grow_vertical = 2
script = ExtResource("1")
interlude_id = "{id}"
interlude_title = "{title}"
next_scene_path = "{next_scene}"
next_mission_id = "{next_mission}"
narration_beats = {beats}
choice_prompt = "{choice_prompt}"
choice_options = {options}
choice_consequence = "{consequence}"

[node name="BG" type="ColorRect" parent="."]
layout_mode = 1
anchors_preset = 15
anchor_right = 1.0
anchor_bottom = 1.0
grow_horizontal = 2
grow_vertical = 2
color = Color(0.02, 0.02, 0.03, 1)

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
theme_override_font_sizes/font_size = 56
theme_override_colors/font_color = Color(0.91, 0.76, 0.49, 1)
horizontal_alignment = 1

[node name="Sub" type="Label" parent="Center/VBox"]
layout_mode = 2
theme_override_font_sizes/font_size = 24
theme_override_colors/font_color = Color(0.56, 0.76, 0.81, 1)
horizontal_alignment = 1

[node name="Beat" type="Label" parent="Center/VBox"]
layout_mode = 2
theme_override_font_sizes/font_size = 22
theme_override_colors/font_color = Color(0.85, 0.87, 0.9, 1)
horizontal_alignment = 1
autowrap_mode = 3
text = "…"

[node name="Choice" type="Label" parent="Center/VBox"]
layout_mode = 2
theme_override_font_sizes/font_size = 20
theme_override_colors/font_color = Color(0.95, 0.85, 0.55, 1)
horizontal_alignment = 1
autowrap_mode = 3

[node name="Anim" type="AnimationPlayer" parent="."]

[node name="Hint" type="Label" parent="."]
layout_mode = 1
anchors_preset = 12
anchor_bottom = 1.0
grow_vertical = 0
theme_override_font_sizes/font_size = 16
theme_override_colors/font_color = Color(0.4, 0.45, 0.5, 1)
text = "Enter to advance · Esc to skip"
horizontal_alignment = 1
vertical_alignment = 2
"""

for il in INTERLUDES:
    id_lower = il["id"].lower()
    content = TEMPLATE.format(
        id=il["id"],
        id_lower=id_lower,
        title=esc(il["title"]),
        next_scene=il["next_scene"],
        next_mission=il["next_mission"],
        beats=beats_to_packed(il["beats"]),
        choice_prompt=esc(il["choice_prompt"]),
        options=beats_to_packed(il["choice_options"]),
        consequence=esc(il["choice_consequence"]),
    )
    path = f"{OUT_DIR}/Interlude{il['id']}.tscn"
    open(path, "w").write(content)
    print(f"WROTE {path} ({len(content)} bytes)")

print(f"\n{len(INTERLUDES)} interlude scenes authored.")
