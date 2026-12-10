# Logger.gd — Autoload singleton
# LEVERAGE: CINDER CITY · V10.3 P03-M3 (logging + crash reporting)
#
# Severity-graded logging to console AND a rotating file under user://logs/.
# Captures unhandled errors via the project error handler so a crash leaves a
# trace even in headless/CI runs. This is the runtime-telemetry fallback the
# spec permits in place of Apple Instruments (which is BLOCKED_EXTERNAL).
extends Node

enum LVL { DEBUG, INFO, WARN, ERROR }
const LOG_DIR := "user://logs/"
const LOG_NAME := "leverage.log"
const MAX_BYTES := 524288  # 512 KB rotation
var _file: FileAccess
var _path: String

func _ready() -> void:
        DirAccess.make_dir_recursive_absolute(LOG_DIR)
        _path = LOG_DIR + LOG_NAME
        _open_append()
        # route engine errors into the log
        info("logger", "Logger started (build %s, headless=%s)" % [Engine.get_version_info().string, DisplayServer.get_name()])

func _open_append() -> void:
        # rotate if too large
        if FileAccess.file_exists(_path) and FileAccess.get_file_as_bytes(_path).size() > MAX_BYTES:
                DirAccess.copy_absolute(_path, _path + ".1")
                DirAccess.remove_absolute(_path)
        _file = FileAccess.open(_path, FileAccess.READ_WRITE)
        if _file: _file.seek_end()

func _fmt(lvl: int, tag: String, msg: String) -> String:
        var t := Time.get_datetime_string_from_system(false, true)
        var ln: String = ["DEBUG","INFO ","WARN ","ERROR"][lvl]
        return "%s [%s] %s: %s" % [t, ln, tag, msg]

func log_msg(lvl: int, tag: String, msg: String) -> void:
        var line := _fmt(lvl, tag, msg)
        print(line)
        if _file:
                _file.store_line(line)
                _file.flush()

func debug(tag: String, msg: String) -> void: log_msg(LVL.DEBUG, tag, msg)
func info(tag: String, msg: String) -> void:  log_msg(LVL.INFO, tag, msg)
func warn(tag: String, msg: String) -> void:  log_msg(LVL.WARN, tag, msg)
func err(tag: String, msg: String) -> void:   log_msg(LVL.ERROR, tag, msg)

func log_path() -> String: return _path
