extends Node
# Trans.gd — Scene transition management for LEVERAGE: CINDER CITY
# Autoload singleton. Handles scene changes with optional fade.

var _fade: ColorRect
var _fading: bool = false


func _ready() -> void:
	# Create a fullscreen fade rect as a canvas layer overlay
	_fade = ColorRect.new()
	_fade.color = Color(0, 0, 0, 0)
	_fade.set_anchors_preset(Control.PRESET_FULL_RECT)
	_fade.mouse_filter = Control.MOUSE_FILTER_IGNORE
	var canvas := CanvasLayer.new()
	canvas.layer = 100
	canvas.add_child(_fade)
	add_child(canvas)


func load_scene(scene_path: String, fade_duration: float = 0.5) -> void:
	if _fading:
		return
	_fading = true
	Log.info("Transition: -> %s" % scene_path)
	# Fade out
	var tw := create_tween()
	tw.tween_property(_fade, "color:a", 1.0, fade_duration)
	await tw.finished
	# Change scene
	get_tree().change_scene_to_file(scene_path)
	# Fade in
	var tw2 := create_tween()
	tw2.tween_property(_fade, "color:a", 0.0, fade_duration)
	await tw2.finished
	_fading = false


func fade_to_black(duration: float = 0.5) -> void:
	var tw := create_tween()
	tw.tween_property(_fade, "color:a", 1.0, duration)
	await tw.finished


func fade_from_black(duration: float = 0.5) -> void:
	var tw := create_tween()
	tw.tween_property(_fade, "color:a", 0.0, duration)
	await tw.finished
