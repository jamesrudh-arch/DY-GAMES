# LedgerService.gd — Autoload singleton
# LEVERAGE: CINDER CITY · V10 §10.1 (Blue Ledger / debt index: typed provenance graph)
#
# The Ledger is a persistent graph of debts, secrets, evidence and obligations.
# The Blue Ledger is the cross-reference index linking district records.
# Each entry carries provenance: who knows it, who believes it, who can act on it.
extends Node

enum Kind { DEBT, SECRET, EVIDENCE, OBLIGATION, WITNESS, TOKEN }

var _entries: Dictionary = {}     # id -> entry dict
var _blue_links: Array = []       # cross-reference edges [{from,to,reason}]

func _ready() -> void:
	_load_from_save()

func _load_from_save() -> void:
	var s: Dictionary = SaveService.get_state().get("ledger", {})
	_entries = {}
	for e in s.get("entries", []):
		if e is Dictionary and e.has("id"):
			_entries[e["id"]] = e
	_blue_links = s.get("blue_links", [])

func _persist() -> void:
	var st := SaveService.get_state()
	st["ledger"] = {"entries": _entries.values(), "blue_links": _blue_links}
	SaveService.mark_dirty()
	SaveService.commit()

func add(entry: Dictionary) -> String:
	# entry: {kind, subject, holder, source, value, note}
	var id: String = entry.get("id", "L%05d" % (_entries.size() + 1))
	entry["id"] = id
	if not entry.has("acquired_at"):
		entry["acquired_at"] = Time.get_ticks_msec()
	_entries[id] = entry
	Events.ledger_entry_added.emit(id, str(entry.get("kind", "")))
	_persist()
	return id

func remove(id: String) -> void:
	_entries.erase(id)
	Events.ledger_entry_removed.emit(id)
	_persist()

func get_entry(id: String) -> Dictionary:
	return _entries.get(id, {})

func all() -> Array: return _entries.values()

func count(kind: String = "") -> int:
	if kind.is_empty(): return _entries.size()
	var n := 0
	for e in _entries.values():
		if str(e.get("kind","")) == kind: n += 1
	return n

# Blue Ledger: explicit cross-reference edge. §10.1
func link_blue(from_id: String, to_id: String, reason: String) -> void:
	_blue_links.append({"from": from_id, "to": to_id, "reason": reason})
	_persist()

func blue_links() -> Array: return _blue_links

func has_evidence_named(name: String) -> bool:
	for e in _entries.values():
		if str(e.get("kind","")) == "EVIDENCE" and str(e.get("subject","")).findn(name) >= 0:
			return true
	return false

func add_debt_token(note: String = "") -> String:
	# First debt token gained in M01. §01 / M01 persistent consequence.
	var id := add({
		"kind": "TOKEN",
		"subject": "debt_token",
		"holder": "Marcus",
		"source": "M01",
		"value": 1,
		"note": note if note else "First debt token — Theo's disappearance tied to organised collection.",
	})
	var st := SaveService.get_state()
	st["inventory"]["debt_tokens"] = int(st["inventory"].get("debt_tokens", 0)) + 1
	SaveService.commit()
	return id
