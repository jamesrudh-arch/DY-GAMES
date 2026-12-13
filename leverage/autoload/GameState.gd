extends Node
# State.gd — Authoritative game state for LEVERAGE: CINDER CITY
# Autoload singleton. Single source of truth for progression.

var current_mission_id: String = ""
var current_district: String = ""
var current_act: int = 1
var completed_missions: Array[String] = []
var player_health: float = 100.0
var player_max_health: float = 100.0
var evidence: Dictionary = {}  # evidence_id -> {collected, verified, source}
var ledger_entries: Array = []
var unlocked_endings: Array[String] = []
var settings: Dictionary = {
	"master_volume": 1.0,
	"music_volume": 0.8,
	"dialogue_volume": 1.0,
	"sfx_volume": 1.0,
	"subtitles_enabled": true,
	"subtitle_size": "medium",
	"hud_reliable": true,  # becomes false after M38 (Nina betrayal)
}


func complete_mission(mission_id: String) -> void:
	if mission_id not in completed_missions:
		completed_missions.append(mission_id)
	Bus.mission_completed.emit(mission_id)
	Log.info("Mission completed: %s (total: %d)" % [mission_id, completed_missions.size()])


func collect_evidence(evidence_id: String, source: String = "") -> void:
	if evidence_id not in evidence:
		evidence[evidence_id] = {
			"collected": true,
			"verified": false,
			"source": source,
			"timestamp": Time.get_ticks_msec(),
		}
		Bus.evidence_collected.emit(evidence_id)
		Bus.ledger_updated.emit()
		Log.info("Evidence collected: %s (source: %s)" % [evidence_id, source])


func verify_evidence(evidence_id: String) -> void:
	if evidence_id in evidence:
		evidence[evidence_id]["verified"] = true
		Bus.ledger_updated.emit()
		Log.info("Evidence verified: %s" % evidence_id)


func set_hud_reliable(reliable: bool) -> void:
	settings["hud_reliable"] = reliable
	Log.info("HUD reliability set to: %s" % reliable)


func is_mission_completed(mission_id: String) -> bool:
	return mission_id in completed_missions


func get_progress() -> Dictionary:
	return {
		"current_mission": current_mission_id,
		"current_district": current_district,
		"current_act": current_act,
		"completed_count": completed_missions.size(),
		"evidence_count": evidence.size(),
		"verified_count": evidence.values().filter(func(e): return e.get("verified", false)).size(),
	}
