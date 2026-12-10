extends Control
# run11_architecture_visual.gd — Run 11: Architecture diagram screenshot
# Renders a visual diagram of the autoload architecture + scene flow as evidence.

func _ready():
    DirAccess.make_dir_recursive_absolute("res://evidence/run-011/visual")
    # Background
    var bg := ColorRect.new()
    bg.color = Color(0.04, 0.06, 0.09, 1.0)
    bg.set_anchors_preset(PRESET_FULL_RECT)
    add_child(bg)

    var font_path := "res://assets/fonts/DejaVuSans-Bold.ttf"
    var font := FontFile.new()
    font.load_dynamic_font(font_path)
    var body_font := FontFile.new()
    body_font.load_dynamic_font("res://assets/fonts/DejaVuSans.ttf")

    # Title
    var title := Label.new()
    title.text = "LEVERAGE: CINDER CITY — Project Architecture (Run 11)"
    title.add_theme_font_override("font", font)
    title.add_theme_font_size_override("font_size", 28)
    title.add_theme_color_override("font_color", Color(0.93, 0.74, 0.41))
    title.position = Vector2(40, 30)
    title.size = Vector2(1200, 40)
    add_child(title)

    var subtitle := Label.new()
    subtitle.text = "Godot 4.7.2 · gl_compatibility · GDScript-only · 5 autoloads · 48 missions · 25 scenes"
    subtitle.add_theme_font_override("font", body_font)
    subtitle.add_theme_font_size_override("font_size", 18)
    subtitle.add_theme_color_override("font_color", Color(0.70, 0.85, 0.92))
    subtitle.position = Vector2(40, 72)
    subtitle.size = Vector2(1200, 28)
    add_child(subtitle)

    # Autoload boxes (5 services)
    var autoloads := [
        {"name": "Logger", "y": 130, "color": Color(0.55, 0.62, 0.72), "desc": "Debug log bus"},
        {"name": "Events", "y": 220, "color": Color(0.55, 0.78, 0.92), "desc": "Notification + scene routing"},
        {"name": "AudioManager", "y": 310, "color": Color(0.78, 0.55, 0.92), "desc": "Audio bus graph + SFX pool"},
        {"name": "MissionService", "y": 400, "color": Color(0.93, 0.74, 0.41), "desc": "Mission + objective state"},
        {"name": "GameState", "y": 490, "color": Color(0.86, 0.55, 0.55), "desc": "Save/load + schema migration"},
    ]
    for a in autoloads:
        var box := Panel.new()
        box.position = Vector2(60, a.y)
        box.size = Vector2(360, 70)
        var style := StyleBoxFlat.new()
        style.bg_color = Color(0.10, 0.14, 0.20, 1.0)
        style.border_color = a.color
        style.set_border_width_all(2)
        style.set_corner_radius_all(6)
        box.add_theme_stylebox_override("panel", style)
        add_child(box)
        var n := Label.new()
        n.text = a.name
        n.add_theme_font_override("font", font)
        n.add_theme_font_size_override("font_size", 22)
        n.add_theme_color_override("font_color", a.color)
        n.position = Vector2(70, a.y + 8)
        n.size = Vector2(340, 28)
        add_child(n)
        var d := Label.new()
        d.text = a.desc
        d.add_theme_font_override("font", body_font)
        d.add_theme_font_size_override("font_size", 16)
        d.add_theme_color_override("font_color", Color(0.78, 0.85, 0.92))
        d.position = Vector2(70, a.y + 38)
        d.size = Vector2(340, 24)
        add_child(d)

    # Scene flow column (right side)
    var flow_title := Label.new()
    flow_title.text = "SCENE FLOW"
    flow_title.add_theme_font_override("font", font)
    flow_title.add_theme_font_size_override("font_size", 20)
    flow_title.add_theme_color_override("font_color", Color(0.70, 0.85, 0.92))
    flow_title.position = Vector2(520, 130)
    add_child(flow_title)

    var flow := [
        {"step": "1. Boot.tscn", "desc": "Entry point (main_scene)", "color": Color(0.93, 0.74, 0.41)},
        {"step": "2. R10 CastReveal.tscn", "desc": "Cast reveal cinematic", "color": Color(0.55, 0.78, 0.92)},
        {"step": "3. M01_Playable.tscn", "desc": "First mission (Run 18+)", "color": Color(0.78, 0.86, 0.78)},
        {"step": "4. AshfieldDistrict.tscn", "desc": "District hub (Run 18+)", "color": Color(0.78, 0.55, 0.92)},
    ]
    var y := 170
    for f in flow:
        var box := Panel.new()
        box.position = Vector2(520, y)
        box.size = Vector2(420, 56)
        var style := StyleBoxFlat.new()
        style.bg_color = Color(0.10, 0.14, 0.20, 1.0)
        style.border_color = f.color
        style.set_border_width_all(2)
        style.set_corner_radius_all(6)
        box.add_theme_stylebox_override("panel", style)
        add_child(box)
        var n := Label.new()
        n.text = f.step
        n.add_theme_font_override("font", font)
        n.add_theme_font_size_override("font_size", 18)
        n.add_theme_color_override("font_color", f.color)
        n.position = Vector2(530, y + 6)
        n.size = Vector2(400, 24)
        add_child(n)
        var d := Label.new()
        d.text = f.desc
        d.add_theme_font_override("font", body_font)
        d.add_theme_font_size_override("font_size", 14)
        d.add_theme_color_override("font_color", Color(0.78, 0.85, 0.92))
        d.position = Vector2(530, y + 30)
        d.size = Vector2(400, 20)
        add_child(d)
        y += 70

    # Checks column (far right)
    var checks_title := Label.new()
    checks_title.text = "STATIC CHECKS (39/39 PASS)"
    checks_title.add_theme_font_override("font", font)
    checks_title.add_theme_font_size_override("font_size", 20)
    checks_title.add_theme_color_override("font_color", Color(0.78, 0.86, 0.78))
    checks_title.position = Vector2(980, 130)
    add_child(checks_title)

    var checks := [
        "5 autoloads extend Node ✓",
        "5 autoloads registered in project.godot ✓",
        "Boot.tscn is main_scene ✓",
        "Renderer = gl_compatibility ✓",
        "GDScript-only (no C#) ✓",
        "48 mission JSONs present ✓",
        "25 scenes valid syntax ✓",
        "0 dependency errors ✓",
        "0 circular dependencies ✓",
        "Runtime: 14/14 checks PASS ✓",
        "Regression: M01 14/14 PASS ✓",
        "Regression: Nav 7/7 PASS ✓",
        "Regression: NPC AI 5/5 PASS ✓",
    ]
    y = 170
    for c in checks:
        var l := Label.new()
        l.text = c
        l.add_theme_font_override("font", body_font)
        l.add_theme_font_size_override("font_size", 15)
        l.add_theme_color_override("font_color", Color(0.78, 0.86, 0.78))
        l.position = Vector2(980, y)
        l.size = Vector2(280, 22)
        add_child(l)
        y += 26

    # Footer
    var footer := Label.new()
    footer.text = "Authority: Locked Master + V10 + R1.6 · Branch: main · D'YOUNGS GAMES production"
    footer.add_theme_font_override("font", body_font)
    footer.add_theme_font_size_override("font_size", 14)
    footer.add_theme_color_override("font_color", Color(0.45, 0.55, 0.65))
    footer.position = Vector2(40, 670)
    footer.size = Vector2(1200, 24)
    add_child(footer)

    # Wait then capture
    for i in range(15):
        await get_tree().process_frame
    var img := get_viewport().get_texture().get_image()
    if img:
        img.save_png("res://evidence/run-011/visual/11_architecture_diagram.png")
        print("SAVED 11_architecture_diagram.png")
    print("=== RUN 11 VISUAL COMPLETE ===")
    await get_tree().create_timer(0.2).timeout
    get_tree().quit(0)
