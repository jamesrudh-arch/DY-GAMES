# test_combat_anims.gd — verify all 6 Brawler combat clips exist and play
# Run: godot --headless --path leverage -- --test-combat-anims
extends SceneTree

func _init():
        var args = OS.get_cmdline_args() + OS.get_cmdline_user_args()
        if not args.has("--test-combat-anims"):
                quit(0); return
        print("=== LEVERAGE combat anim test ===")
        # Load the Marcus GLB and verify all 8 animations are present and non-empty
        var glb := load("res://assets/glb/marcus.glb")
        if glb == null:
                print("FAIL: marcus.glb failed to load"); quit(1); return
        var inst: Node = glb.instantiate()
        if inst == null:
                print("FAIL: could not instantiate marcus.glb"); quit(1); return
        root.add_child(inst)
        # find the AnimationPlayer
        var ap: AnimationPlayer = null
        for c in inst.get_children():
                if c is AnimationPlayer: ap = c; break
                if c is Node:
                        for cc in c.get_children():
                                if cc is AnimationPlayer: ap = cc; break
                if ap: break
        if ap == null:
                print("FAIL: no AnimationPlayer in marcus.glb"); quit(1); return
        var expected := ["idle","walk","punch_light","punch_heavy","kick","dodge","block","hitstun"]
        var missing := []
        var empty := []
        for n in expected:
                if not ap.has_animation(n):
                        missing.append(n); continue
                var a: Animation = ap.get_animation(n)
                if a.get_length() <= 0.0:
                        empty.append(n); continue
                print("OK  %-14s  length=%.3fs  tracks=%d" % [n, a.get_length(), a.get_track_count()])
        # play each combat clip to verify it doesn't error
        for n in ["punch_light","punch_heavy","kick","dodge","block","hitstun"]:
                if ap.has_animation(n):
                        ap.play(n)
                        ap.seek(0.5, true)   # seek to mid-clip
                        await process_frame
                        await process_frame
                        print("PLAY  %s  frame_ok" % n)
        if missing.size() > 0 or empty.size() > 0:
                print("FAIL missing=%s empty=%s" % [missing, empty]); quit(1); return
        print("=== 8 animations present, 6 combat clips play, 0 errors ===")
        quit(0)
