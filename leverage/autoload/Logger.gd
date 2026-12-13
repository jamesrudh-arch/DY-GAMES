extends Node
# Log.gd — Centralised logging for LEVERAGE: CINDER CITY
# Autoload singleton (see project.godot)

signal log_emitted(level: String, message: String)

enum Level { DEBUG, INFO, WARN, ERROR }

var _log_file: FileAccess
var _verbose: bool = false


func _ready() -> void:
	var path := "user://leverage.log"
	_log_file = FileAccess.open(path, FileAccess.WRITE)
	if _log_file:
		_log_file.store_line("=== LEVERAGE: CINDER CITY — Log started %s ===" % Time.get_datetime_string_from_system())
	info("Logger ready. Log file: %s" % path)


func debug(msg: String) -> void:
	if _verbose:
		_emit(Level.DEBUG, msg)


func info(msg: String) -> void:
	_emit(Level.INFO, msg)


func warn(msg: String) -> void:
	_emit(Level.WARN, msg)


func error(msg: String) -> void:
	_emit(Level.ERROR, msg)


func _emit(level: Level, msg: String) -> void:
	var level_str: String = Level.keys()[level]
	var line := "[%s] %s" % [level_str, msg]
	print(line)
	if _log_file:
		_log_file.store_line(line)
		_log_file.flush()
	log_emitted.emit(level_str, msg)
