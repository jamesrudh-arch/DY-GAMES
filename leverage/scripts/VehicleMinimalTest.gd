extends Node3D
# VehicleMinimalTest.gd — isolate VehicleBody3D physics with NO script, NO engine

@onready var _vehicle: VehicleBody3D = $Vehicle
var _t := 0.0

func _physics_process(delta: float) -> void:
	_t += delta
	if int(_t * 2) != int((_t - delta) * 2):
		var lv = _vehicle.linear_velocity
		print("[MIN] t=%.1f pos=%s linvel=%s engine=%.1f brake=%.1f" % [
			_t, str(_vehicle.global_position.round()), str(lv.round()),
			_vehicle.engine_force, _vehicle.brake])
	if _t > 3.0:
		print("[MIN] DONE — vehicle should have settled on road")
		get_tree().quit(0)
