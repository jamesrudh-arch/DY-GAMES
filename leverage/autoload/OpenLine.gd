# OpenLine.gd — Autoload singleton
# LEVERAGE: CINDER CITY · V10 §10.3 (Open Line is a communication protocol)
#
# Stateful comms: calls, contacts, message timing, missed calls, line quality,
# caller trust, interruptions and mission-state changes. Contacts do NOT answer
# automatically — there is a trust + availability check per contact.
extends Node

# Static contact metadata (immutable). Trust is held separately in _trust so it
# can be mutated and persisted.
const CONTACT_META := {
	"Mags":      {"reachable": true,  "role": "safe_contact", "base_trust": 50},
	"Calloway":  {"reachable": true,  "role": "debt_broker",  "base_trust": 20},
	"Nina":      {"reachable": true,  "role": "switch",       "base_trust": 40},
	"Lila":      {"reachable": false, "role": "journalist",  "base_trust": 30},
	"Unknown":   {"reachable": true,  "role": "unknown",     "base_trust": 0},
}

var _trust: Dictionary = {}    # contact -> int (mutable, persisted)

var _active_call: String = ""      # contact id, "" if none
var _missed: Array = []
var _messages: Array = []           # {from, body, time, read}

func _ready() -> void:
	_load_from_save()

func _load_from_save() -> void:
	var st: Dictionary = SaveService.get_state()
	var saved_trust: Dictionary = st.get("trust", {})
	_trust.clear()
	for c in CONTACT_META:
		_trust[c] = int(saved_trust.get(c, CONTACT_META[c]["base_trust"]))

func _persist() -> void:
	var st: Dictionary = SaveService.get_state()
	st["trust"] = _trust.duplicate()
	SaveService.mark_dirty()
	SaveService.commit()

# Try to place a call. Returns true if the contact picks up.
func place_call(contact: String) -> bool:
	if not CONTACT_META.has(contact): return false
	var c: Dictionary = CONTACT_META[contact]
	if not c.get("reachable", false):
		_missed.append(contact)
		return false
	# Trust-gated: low-trust contacts may not pick up on a mission-state hook.
	if int(_trust.get(contact, 0)) < 10 and c.get("role") != "unknown":
		_missed.append(contact)
		return false
	_active_call = contact
	Events.open_line_call_started.emit(contact)
	return true

func end_call() -> void:
	if _active_call != "":
		Events.open_line_call_ended.emit(_active_call)
		_active_call = ""

func in_call() -> bool: return _active_call != ""
func active_contact() -> String: return _active_call

func send_message(contact: String, body: String) -> void:
	_messages.append({"from": contact, "body": body, "time": Time.get_ticks_msec(), "read": false})
	Events.open_line_message_received.emit(contact, body)

func messages() -> Array: return _messages
func missed_calls() -> Array: return _missed

func adjust_trust(contact: String, delta: int) -> void:
	if not CONTACT_META.has(contact): return
	_trust[contact] = clampi(int(_trust.get(contact, 0)) + delta, 0, 100)
	_persist()

func trust_of(contact: String) -> int:
	return int(_trust.get(contact, 0))
