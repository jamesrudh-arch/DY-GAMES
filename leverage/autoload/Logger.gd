extends Node
# Logger.gd — minimal logging service

func info(msg: String) -> void:
	print("[INFO] ", msg)

func warn(msg: String) -> void:
	print("[WARN] ", msg)

func error(msg: String) -> void:
	print("[ERROR] ", msg)
